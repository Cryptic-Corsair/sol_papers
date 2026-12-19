/*
 * POST /api/assistant — the reader's grounded AI study assistant.
 *
 * The client sends the open paper's identity, the current view and page,
 * and the recent conversation. The route:
 *
 *   1. validates everything (path allowlist, turn caps — see context.ts);
 *   2. loads the extracted text of the opened documents (cached per paper);
 *   3. builds the cautious grounding system message;
 *   4. streams the model's answer back as plain text deltas.
 *
 * Cautiousness contract: the model may only ground document claims in the
 * provided text, must quote mark-scheme wording exactly and admit anything
 * it cannot find. The route enforces the mechanical part (allowlists, caps,
 * same-origin, rate limit); the prompt enforces the intellectual part.
 */

import {
  buildAssistantSystem,
  DOC_BUDGETS,
  historyForRung,
  parseAssistantRequest,
  type AssistantMode,
} from '@/lib/assistant/context'
import { getDocText } from '@/lib/assistant/extract'
import {
  AssistantNotConfiguredError,
  assistantConfigStatus,
  describeProviderFailure,
  getProviderClient,
  isModelUnavailable,
  isParamRejection,
  isPayloadTooLarge,
  missingCredentialMessage,
  parseProviderRetrySeconds,
} from '@/lib/assistant/zai'
import { modelRequestFields, completionBudgetFields } from '@/lib/assistant/tuning'
import { TailHoldback, stripForeignTail } from '@/lib/assistant/language'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'
/** Serverless hosts cap function time; streaming answers fit inside this. */
export const maxDuration = 60

/** The answer stream gives up after this long with no first byte. */
const FIRST_BYTE_TIMEOUT_MS = 45_000
/** Safety cap on the streamed answer length (chars). */
const MAX_ANSWER_CHARS = 20_000

/**
 * The ladder rung each provider's instance starts from, keyed by provider:
 * a Groq tier that refuses big contexts and an OpenRouter tier that
 * carries 1M-token contexts must never share one memory, or a cheap
 * OpenRouter answer would drag the next Groq question back up to a rung
 * its 8K-token minute window cannot carry (and pay a refusal per question).
 * A provider tier that refuses big contexts (a free tier's per-request
 * token cap answers HTTP 413 before generation starts) teaches the
 * instance where its ceiling is: after one question has walked the ladder,
 * later questions start where the last one succeeded — the rich-context
 * rungs stay available to tiers that can carry them, and a capped tier
 * stops re-paying a round trip per oversized rung on every question.
 * Instance-lifetime memory with a TTL: serverless instances are ephemeral
 * anyway, and a redeploy (the only way the tier changes) starts fresh
 * instances.
 */
const startRungs = new Map<string, { rung: number; at: number }>()
const START_RUNG_TTL_MS = 10 * 60_000

/* ------------------------------------------------------------ same-origin */

function sameOrigin(request: Request): boolean {
  const site = request.headers.get('sec-fetch-site')
  if (site === 'same-origin' || site === 'same-site') return true
  const referer = request.headers.get('referer')
  if (!referer) return false
  try {
    return new URL(referer).host === request.headers.get('host')
  } catch {
    return false
  }
}

/* -------------------------------------------------------------- rate limit */

const RATE_LIMIT_MAX = 24
const RATE_LIMIT_WINDOW_MS = 5 * 60_000
const rateBuckets = new Map<string, number[]>()

function rateLimited(request: Request): boolean {
  const forwarded = request.headers.get('x-forwarded-for') ?? ''
  const ip = forwarded.split(',')[0]?.trim() || 'local'
  const now = Date.now()
  const bucket = (rateBuckets.get(ip) ?? []).filter((t) => now - t < RATE_LIMIT_WINDOW_MS)
  if (bucket.length >= RATE_LIMIT_MAX) {
    rateBuckets.set(ip, bucket)
    return true
  }
  bucket.push(now)
  rateBuckets.set(ip, bucket)
  if (rateBuckets.size > 1000) {
    for (const [key, times] of rateBuckets) {
      if (times.every((t) => now - t >= RATE_LIMIT_WINDOW_MS)) rateBuckets.delete(key)
    }
  }
  return false
}

function jsonError(status: number, error: string): Response {
  return Response.json({ ok: false, error }, { status, headers: { 'Cache-Control': 'no-store' } })
}

/**
 * Select one extracted PDF page for the browser-only fallback. The local
 * model has a 4K context window, so sending the entire paper would be
 * wasteful and would crowd out the student's question.
 */
function localPageText(documentText: string, pageNumber: number): string | null {
  const block = documentText
    .split('\n\n')
    .find((part) => part.startsWith('[page ' + pageNumber + ']'))
  if (!block) return null
  return block.slice(0, 4_500).trim()
}

function localSystemPrompt(args: {
  code: string
  session: string
  mode: AssistantMode
  currentPage: number
  pageText: string
}): string {
  const view = args.mode === 'solved' ? 'solved paper' : args.mode === 'blank' ? 'blank question paper' : 'official mark scheme'
  // The on-device model has a tiny context and modest instruction-following,
  // so the house method is spelled out in its most compact form — the
  // knowns listed first with the reader's colour tags, the principle in
  // words, every equation derived step by step, the arithmetic one
  // operation per line — the same shape the cloud assistant teaches with,
  // so even the fallback answers are structured.
  return [
    'You are a patient International A Level Physics study assistant.',
    'Teach every full answer in this shape:',
    '1. Quote the question exactly as the paper prints it, as a blockquote. Never paraphrase it.',
    '2. Solve part by part — only the parts the student asked about, in order, each under a "### Part (a)" heading, a --- divider between parts.',
    '3. Open the working with WHAT WE KNOW: one line per fact, values wrapped in <given> tags with units and conversions done right there (83 ms = 0.083 s), the unknown wrapped in <want> — a quantity not given is listed as not given, never silently assumed.',
    '4. One or two plain-word sentences of the physics principle before any symbols.',
    '5. Derive every equation you use from more basic ones (the suvat set, definitions, Newton\'s laws), one algebra step per line, saying what each line did — never quote a formula cold. When the scheme says "Use of ...", that equation is the one the working follows, and the values its route names are used exactly — never halved or doubled.',
    '6. Substitute one operation per line with units carried through: convert, square, then multiply, one at a time; round only at the end; the final value wrapped in <ans>, bold, with its unit, then a one-line sense check.',
    '7. Marks after each part: quote the mark-scheme lines exactly, wrapped in <ms>, with the page.',
    'The reader renders these tags with colour: <mark> highlight, <given> givens, <want> unknown, <ans> answer, <ms> scheme quotes.',
    'Use Markdown and LaTeX: inline $...$, displayed $$...$$ with the opening and closing $$ each on their own line — never plain-text math and never \\[ ... \\] or \\( ... \\) delimiters (they do not render).',
    'The source below is the ONLY evidence for claims about this particular paper. Never invent question numbers, marks, mark-scheme wording, diagrams, or values — a measurement the text does not carry does not exist: say the student must take it with a ruler and use the scheme\'s alternate route. If the source does not contain the answer, say that this page does not show it. You may explain general physics, but label it as general explanation rather than a claim about the paper.',
    'Answer in the same language as the student, ONE language from the first word to the last — never drift into another language mid-answer and never close in one.',
    'Paper: ' + args.code + ' · ' + args.session + '. View: ' + view + '. PDF page: ' + args.currentPage + '.',
    '--- SOURCE PAGE ---',
    args.pageText,
    '--- END SOURCE PAGE ---',
  ].join('\n\n')
}

/* -------------------------------------------------------------- SSE parse */

/**
 * Pull assistant-visible text deltas out of the upstream SSE stream. Returns
 * null for keep-alives and anything that carries no text. Tolerant by
 * design: a malformed chunk is skipped, never fatal.
 */
function deltaFromChunk(buffer: string, final: boolean): { text: string; rest: string; finish: string | null } {
  const sep = buffer.indexOf('\n\n')
  const rawEvent = sep === -1 ? (final ? buffer : null) : buffer.slice(0, sep)
  const rest = sep === -1 ? '' : buffer.slice(sep + 2)
  if (rawEvent === null) return { text: '', rest: buffer, finish: null }
  let text = ''
  let finish: string | null = null
  for (const line of rawEvent.split('\n')) {
    if (!line.startsWith('data:')) continue
    const payload = line.slice(5).trim()
    if (!payload || payload === '[DONE]') continue
    try {
      const parsed = JSON.parse(payload) as {
        choices?: Array<{ delta?: { content?: string }; message?: { content?: string }; finish_reason?: string | null }>
      }
      const choice = parsed.choices?.[0]
      text += choice?.delta?.content ?? choice?.message?.content ?? ''
      if (choice?.finish_reason) finish = choice.finish_reason
    } catch {
      /* skip malformed chunk */
    }
  }
  return { text, rest, finish }
}

/* ------------------------------------------------------------------ GET */

/**
 * Health check for the deployment's AI wiring. Returns whether credentials
 * are present and which host/model they select — never the key itself — so
 * a mis-set variable is diagnosable with a plain browser visit or curl.
 */
export async function GET() {
  const status = assistantConfigStatus()
  return Response.json({ ok: true, assistant: status }, { headers: { 'Cache-Control': 'no-store' } })
}

/* ------------------------------------------------------------------ POST */

export async function POST(request: Request) {
  if (!sameOrigin(request)) return jsonError(403, 'This assistant only answers from the reader')
  if (rateLimited(request)) {
    return jsonError(429, 'Too many questions in a short while — give it a moment')
  }

  let body: unknown
  try {
    body = await request.json()
  } catch {
    return jsonError(400, 'Body must be JSON')
  }
  const parsed = parseAssistantRequest(body)
  if (!parsed.ok) return jsonError(400, parsed.error)
  const { href, qpHref, msHref, code, session, mode, currentPage, messages, model } = parsed.value

  // Local mode returns only the current PDF page as context. The model itself
  // runs in the student's browser; this branch never contacts the AI provider.
  const localOnly = typeof body === 'object' && body !== null && (body as Record<string, unknown>).localOnly === true
  if (localOnly) {
    const selectedHref = mode === 'blank' ? (qpHref ?? href) : mode === 'ms' ? (msHref ?? href) : href
    try {
      const documentText = await getDocText(selectedHref)
      const pageText = localPageText(documentText, currentPage)
      if (!pageText) return jsonError(422, 'Could not isolate the current PDF page for on-device mode.')
      const system = localSystemPrompt({ code, session, mode, currentPage, pageText })
      return Response.json({ ok: true, system }, { headers: { 'Cache-Control': 'no-store' } })
    } catch (err) {
      console.error('[assistant] local context extraction failed', selectedHref, err)
      return jsonError(502, 'The current PDF page could not be prepared for on-device mode.')
    }
  }

  // Load the documents' text. A missing mark scheme is fine (old papers);
  // a missing primary document is not — fail honestly rather than send an
  // ungrounded model.
  const texts: { solved: string | null; qp: string | null; ms: string | null } = {
    solved: null,
    qp: null,
    ms: null,
  }
  try {
    texts.solved = href.startsWith('/papers/') ? await getDocText(href) : null
    texts.qp = qpHref ? await getDocText(qpHref) : null
    texts.ms = msHref ? await getDocText(msHref) : null
  } catch (err) {
    console.error('[assistant] extraction failed', href, err)
    return jsonError(502, 'The paper text could not be read — try again')
  }
  if (!texts.solved && !texts.qp && !texts.ms) {
    return jsonError(503, 'No readable document text for this paper')
  }

  // The model call is wrapped in a context-budget ladder: if the provider
  // rejects the request as too large (HTTP 413), the same context is rebuilt
  // smaller — pages nearest the student's current page survive every rung —
  // and retried on the SAME model.
  //
  // The chosen model itself is never swapped silently. A provider refusal
  // (model unavailable, credentials, quota, downtime) surfaces with the
  // model's name and an honest reason, and the reader picks another model
  // in the pane's selector. No automatic substitution, no double requests.
  //
  // The first-byte watchdog arms here, before the ladder: if the provider
  // accepts the request but takes too long to start answering (a thinking
  // model at its default effort, a tier under load), the fetch is aborted
  // and the reader gets an honest "took too long" error instead of the
  // serverless platform's raw invocation timeout.
  const abort = new AbortController()
  /** The first-byte watchdog, re-armable: a provider-mandated pause
   *  disarms it while the route waits and re-arms it for the retry. */
  let firstByteTimer: ReturnType<typeof setTimeout> | undefined
  const armFirstByteWatch = () => {
    disarmFirstByteWatch()
    firstByteTimer = setTimeout(() => abort.abort(), FIRST_BYTE_TIMEOUT_MS)
  }
  const disarmFirstByteWatch = () => {
    if (firstByteTimer !== undefined) {
      clearTimeout(firstByteTimer)
      firstByteTimer = undefined
    }
  }
  armFirstByteWatch()
  let upstream: ReadableStream<Uint8Array> | null = null
  let lastError: unknown = null
  /** Rungs whose per-minute window the route has already waited out once. */
  const retriedRungs = new Set<number>()
  try {
    // The registry's provider decides where the request goes: Groq rides
    // the existing ZAI_* credentials (or the local SDK fallback, which
    // keeps choosing its own model — GLM locally). It speaks the OpenAI
    // protocol, so the ladder and the SSE pipeline below are shared
    // verbatim — no second assistant implementation.
    const { client, wantsExplicitModel } = await getProviderClient(model.provider)
    const remembered = startRungs.get(model.provider)
    const startAt = remembered && Date.now() - remembered.at < START_RUNG_TTL_MS ? Math.min(remembered.rung, DOC_BUDGETS.length - 1) : 0
    for (let index = startAt; index < DOC_BUDGETS.length; index++) {
      const budget = DOC_BUDGETS[index]
      // This rung's slice of the conversation: the provider's per-minute
      // token window must carry the prompt AND the answer, so the history
      // is shaped to the rung's budget — newest message first, the thread
      // clipped backwards, the tails (final answers and marks) surviving.
      const rungMessages = historyForRung(messages, budget)
      const system = buildAssistantSystem({
        code,
        session,
        mode,
        currentPage,
        texts,
        budget,
        latestQuestion: rungMessages[rungMessages.length - 1]?.content,
        model,
      })
      if (!system) {
        disarmFirstByteWatch()
        return jsonError(503, 'No readable document text for this paper')
      }
      // The exact prompt size this request sends; the completion budget is
      // clamped so prompt + answer stay inside the provider's per-minute
      // token window (see tuning.ts — Groq's 8K TPM window; OpenRouter's
      // request-count limits need no such clamp). The cap rides separately
      // from the tuning knobs so a knob rejection cannot silently strip it:
      // without the cap the provider's ~1,024-token default cuts every long
      // answer short. A provider that rejects the CAP itself gets one retry
      // without it (an honest degraded answer beats a failed question).
      const promptChars = system.length + rungMessages.reduce((sum, m) => sum + m.content.length, 0)
      const capFields = completionBudgetFields(model, wantsExplicitModel, promptChars)
      const sendCompletion = (withTuning: boolean, withCap: boolean) =>
        client.chat.completions.create(
          {
            ...(wantsExplicitModel ? { model: model.apiModel } : {}),
            messages: [
              { role: 'system', content: system },
              ...rungMessages,
            ],
            thinking: { type: 'disabled' },
            // Low but not frozen: grounded enough to stay honest, loose enough to
            // rephrase instead of repeating when the student asks for a clearer pass.
            temperature: 0.35,
            // Per-model shaping (GPT-OSS: bounded reasoning effort, its own
            // sampling; see tuning.ts). The client strips the Z.ai-only
            // `thinking` field for non-Z.ai hosts. Optional: dropped on a
            // param rejection.
            ...(withTuning ? modelRequestFields(model) : {}),
            ...(withCap ? capFields : {}),
            stream: true,
          },
          { signal: abort.signal },
        )

      try {
        let completion: ReadableStream<Uint8Array> | Record<string, unknown>
        try {
          completion = (await sendCompletion(true, true)) as ReadableStream<Uint8Array> | Record<string, unknown>
        } catch (err) {
          const providerMessage = err instanceof Error ? err.message : String(err)
          if (!isParamRejection(providerMessage) || Object.keys(modelRequestFields(model)).length === 0) throw err
          console.warn('[assistant] provider rejected a generation parameter — retrying without the tuning knobs', providerMessage)
          try {
            completion = (await sendCompletion(false, true)) as ReadableStream<Uint8Array> | Record<string, unknown>
          } catch (err2) {
            const message2 = err2 instanceof Error ? err2.message : String(err2)
            if (!isParamRejection(message2) || !/max_(completion_)?tokens/i.test(message2)) throw err2
            console.warn('[assistant] provider rejected the completion budget — retrying without it', message2)
            completion = (await sendCompletion(false, false)) as ReadableStream<Uint8Array> | Record<string, unknown>
          }
        }
        if (completion && typeof (completion as ReadableStream).getReader === 'function') {
          upstream = completion as ReadableStream<Uint8Array>
        } else {
          // A non-streaming shape came back: emit the whole answer at once.
          disarmFirstByteWatch()
          const content =
            (completion as { choices?: Array<{ message?: { content?: string } }> })?.choices?.[0]?.message?.content ?? ''
          return new Response(stripForeignTail(content) || '', {
            status: 200,
            headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' },
          })
        }
        // This rung was carried: the provider's instance starts here next question.
        startRungs.set(model.provider, { rung: index, at: Date.now() })
        break
      } catch (err) {
        lastError = err
        const providerMessage = err instanceof Error ? err.message : String(err)
        // The free tier's per-minute token window refuses with its own
        // waiting time ("… try again in 7.31s"). A short wait is spent
        // ONCE per rung: the question pauses instead of failing, and the
        // ladder neither loses its rung nor burns another request.
        const retrySeconds = parseProviderRetrySeconds(providerMessage)
        if (retrySeconds !== null && retrySeconds <= 20 && !retriedRungs.has(index)) {
          retriedRungs.add(index)
          const waitMs = Math.ceil(retrySeconds * 1000) + 750
          console.warn('[assistant] provider minute window is full — waiting', waitMs + 'ms before retrying rung', index)
          disarmFirstByteWatch()
          await new Promise((resolve) => setTimeout(resolve, waitMs))
          armFirstByteWatch()
          index--
          continue
        }
        if (isPayloadTooLarge(providerMessage)) {
          // This rung (and every larger one) cannot fit the tier: next
          // question starts below it.
          startRungs.set(model.provider, { rung: index + 1, at: Date.now() })
          if (index === DOC_BUDGETS.length - 1) {
            // Even the smallest rung was refused for size — reported below,
            // with the model's name; the model is not swapped.
            break
          }
          console.warn('[assistant] provider rejected the context as too large, retrying with a smaller budget', index, budget)
          continue
        }
        throw err
      }
    }
  } catch (err) {
    disarmFirstByteWatch()
    // The watchdog fired: the provider accepted the request but produced no
    // streamed token inside the window. Honest, actionable — never a raw
    // platform timeout.
    if (err instanceof Error && (err.name === 'AbortError' || /aborted/i.test(err.message))) {
      return jsonError(504, model.label + ' took too long to start answering — its provider is thinking slowly or under load right now. Try again, or pick a faster model in the selector.')
    }
    if (err instanceof AssistantNotConfiguredError) {
      const hint = missingCredentialMessage(err.provider ?? model.provider)
      console.error('[assistant] no AI credentials:', hint)
      return jsonError(502, hint)
    }
    const providerMessage = err instanceof Error ? err.message : String(err)
    console.error('[assistant] model request failed', err)
    if (/status 429|insufficient balance|no resource package/i.test(providerMessage)) {
      // The provider names its own reset time ("try again in 8.2s" — or in
      // hours, when the FREE TIER's daily request allowance is spent —
      // OpenRouter phrases its daily pool as "free-models-per-day"). A
      // "wait a few seconds" message for a quota that resets tomorrow is a
      // lie; tell the reader honestly which one it is.
      const retrySeconds = parseProviderRetrySeconds(providerMessage)
      const daily = /requests per day|per-day|\bRPD\b|daily/i.test(providerMessage) || (retrySeconds !== null && retrySeconds > 600)
      if (daily) {
        const reset = retrySeconds
          ? retrySeconds >= 3600
            ? `about ${(retrySeconds / 3600).toFixed(1)} hours`
            : `about ${Math.round(retrySeconds / 60)} minutes`
          : 'when the provider\'s daily quota resets'
        return jsonError(503, model.label + ' has used up its provider\'s free daily allowance for this model — it resets ' + reset + '. Until then, use the on-device fallback below (it runs in this browser without any provider account) or switch models in the selector.')
      }
      return jsonError(503, model.label + ' just hit its provider\'s short-term limit (a few questions per minute). Wait a few seconds and ask again — switch models in the selector, or use the on-device fallback below, which runs in this browser without a provider API account.')
    }
    // A provider rejection must say WHICH variable is wrong — a bare "try
    // again" turns every mis-set environment variable into silent breakage.
    if (isModelUnavailable(providerMessage)) {
      const failure = describeProviderFailure(providerMessage, model.provider)
      return jsonError(502, failure ?? 'The selected model is not available right now — pick another model in the selector.')
    }
    const failure = describeProviderFailure(providerMessage, model.provider)
    if (failure) return jsonError(502, failure)
    return jsonError(502, 'The assistant could not be reached — try again')
  }
  if (!upstream && lastError) {
    // Every budget rung failed with a size rejection. Name the model and
    // offer the selector — never a silent swap to another model. The
    // provider's own wording rides along (sanitized excerpt, no key) so a
    // mis-sized request is diagnosable from the reader instead of only
    // from the server logs.
    disarmFirstByteWatch()
    const providerMessage = lastError instanceof Error ? lastError.message : String(lastError)
    const quoted = providerMessage.match(/"message"\s*:\s*"([^"]{1,240})"/)
    const excerpt = quoted ? ' The provider said: “' + quoted[1].trim() + '”.' : ''
    return jsonError(502, model.label + ' could not carry this paper\'s context on its provider tier — every context size was refused.' + excerpt + ' Pick another model in the selector, or ask again in a minute.')
  }

  const decoder = new TextDecoder()
  const encoder = new TextEncoder()

  const stream = new ReadableStream<Uint8Array>({
    async start(controller) {
      const reader = upstream!.getReader()
      let buffer = ''
      let sent = 0
      let overflowed = false
      let finishReason: string | null = null
      let firstByte = true
      // The one-language guard: the last TAIL_GUARD_HOLDBACK characters stay
      // unemitted until the stream ends, so a drifted foreign tail ("Espero
      // que esto ayude…") is stripped BEFORE the reader ever sees it. The
      // stream stays live — only the final characters wait (see language.ts).
      const guard = new TailHoldback((chunk) => {
        const room = Math.max(0, MAX_ANSWER_CHARS - sent)
        if (room === 0) {
          overflowed = true
          return
        }
        const piece = chunk.length <= room ? chunk : chunk.slice(0, room)
        sent += piece.length
        controller.enqueue(encoder.encode(piece))
        if (piece.length < chunk.length) overflowed = true
      })
      try {
        for (;;) {
          const { done, value } = await reader.read()
          if (done) break
          if (firstByte) {
            firstByte = false
            disarmFirstByteWatch()
          }
          if (request.signal.aborted) break
          buffer += decoder.decode(value, { stream: true })
          for (;;) {
            const { text, rest, finish } = deltaFromChunk(buffer, false)
            if (!text && rest === buffer) break
            buffer = rest
            if (finish) finishReason = finish
            if (text) {
              guard.push(text)
              if (overflowed) break
            }
          }
          if (overflowed) break
        }
        if (!overflowed) {
          // Flush any trailing event that lacks its separator.
          const { text, finish } = deltaFromChunk(buffer, true)
          if (finish) finishReason = finish
          if (text) guard.push(text)
          // Land the cleaned tail, then any honest end marker.
          const tail = guard.end()
          if (tail && sent < MAX_ANSWER_CHARS) {
            const room = MAX_ANSWER_CHARS - sent
            const piece = tail.length <= room ? tail : tail.slice(0, room)
            sent += piece.length
            controller.enqueue(encoder.encode(piece))
          }
          // A provider-side cut (finish_reason "length") must never read as
          // a shaky ending — name it and offer the continuation.
          if (finishReason === 'length') {
            controller.enqueue(
              encoder.encode(
                '\n\n[… the provider stopped this answer at its length limit — say "continue" and it will pick up where this stopped …]',
              ),
            )
          }
        } else {
          guard.drop()
          controller.enqueue(encoder.encode('\n\n[… answer stopped: length limit …]'))
        }
        if (sent === 0 && !overflowed) {
          controller.enqueue(encoder.encode('The assistant returned an empty answer — please try again.'))
        }
      } catch {
        // Upstream died mid-answer: land the cleaned tail, then say so
        // instead of ending silently.
        if (sent > 0) {
          const tail = guard.end()
          if (tail) controller.enqueue(encoder.encode(tail))
          controller.enqueue(encoder.encode('\n\n[… the answer was interrupted — please ask again …]'))
        } else {
          controller.enqueue(encoder.encode('The assistant could not be reached — please try again.'))
        }
      } finally {
        disarmFirstByteWatch()
        try {
          await reader.cancel()
        } catch {
          /* already closed */
        }
        controller.close()
      }
    },
    cancel() {
      disarmFirstByteWatch()
      void upstream?.cancel()
    },
  })

  return new Response(stream, {
    status: 200,
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Accel-Buffering': 'no',
    },
  })
}
