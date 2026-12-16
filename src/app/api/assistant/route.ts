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
  isPayloadTooLarge,
} from '@/lib/assistant/zai'
import { modelRequestFields } from '@/lib/assistant/tuning'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'
/** Serverless hosts cap function time; streaming answers fit inside this. */
export const maxDuration = 60

/** The answer stream gives up after this long with no first byte. */
const FIRST_BYTE_TIMEOUT_MS = 45_000
/** Safety cap on the streamed answer length (chars). */
const MAX_ANSWER_CHARS = 20_000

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
  // The on-device fallback has a small context window, but it follows
  // the same compact teaching standard as the cloud Qwen tutor.
  return [
    'You are a patient Edexcel International A Level Physics study assistant.',
    'For a full answer, state the question or relevant subpart as a blockquote when its exact wording is available. Answer only the requested parts.',
    'Start with a compact WHAT WE KNOW inventory: list supplied values, implied conditions, unknowns, symbols, meanings and units. Never silently assume an unknown is zero.',
    'Explain the physical principle and sign convention briefly before the equations. Explain why a value is zero or why an acceleration has its chosen sign.',
    'When using a derived equation, show the parent equations and the algebra that connects them. Group related steps in one aligned display block, one meaningful operation per row.',
    'Show the actual arithmetic, including operands (for example 0.083 s × 0.083 s = 0.006889 s²). Carry units, avoid premature rounding, and state the final answer in ordinary bold prose with its unit. Do not use a boxed final formula.',
    'Use Markdown and only $...$ or $$...$$ for mathematics. The reader renders <mark>, <given>, <want>, <ans> and <ms>; use them selectively.',
    'Quote official mark-scheme wording exactly only when it is present in the source. Never invent values, measurements, marks, diagrams or quotations. If the text does not contain an answer, say so.',
    'Answer in the same language as the student.',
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
function deltaFromChunk(buffer: string, final: boolean): { text: string; rest: string } {
  const sep = buffer.indexOf('\n\n')
  const rawEvent = sep === -1 ? (final ? buffer : null) : buffer.slice(0, sep)
  const rest = sep === -1 ? '' : buffer.slice(sep + 2)
  if (rawEvent === null) return { text: '', rest: buffer }
  let text = ''
  for (const line of rawEvent.split('\n')) {
    if (!line.startsWith('data:')) continue
    const payload = line.slice(5).trim()
    if (!payload || payload === '[DONE]') continue
    try {
      const parsed = JSON.parse(payload) as {
        choices?: Array<{ delta?: { content?: string }; message?: { content?: string } }>
      }
      const choice = parsed.choices?.[0]
      text += choice?.delta?.content ?? choice?.message?.content ?? ''
    } catch {
      /* skip malformed chunk */
    }
  }
  return { text, rest }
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
  // This deployment uses one cloud tutor model. Provider failures are
  // surfaced honestly; the request is never silently routed to another model.
  //
  // The first-byte watchdog arms here, before the ladder: if the provider
  // accepts the request but takes too long to start answering (a thinking
  // model at its default effort, a tier under load), the fetch is aborted
  // and the reader gets an honest "took too long" error instead of the
  // serverless platform's raw invocation timeout.
  const abort = new AbortController()
  const firstByteTimer = setTimeout(() => abort.abort(), FIRST_BYTE_TIMEOUT_MS)
  let upstream: ReadableStream<Uint8Array> | null = null
  let lastError: unknown = null
  try {
    // The registry's provider decides where the request goes: Groq rides
    // the existing ZAI_* credentials (or the local SDK fallback, which
    // keeps choosing its own model — GLM locally). It speaks the OpenAI
    // protocol, so the ladder and the SSE pipeline below are shared
    // verbatim — no second assistant implementation.
    const { client, wantsExplicitModel } = await getProviderClient(model.provider)
    for (const budget of DOC_BUDGETS) {
      const system = buildAssistantSystem({
        code,
        session,
        mode,
        currentPage,
        texts,
        budget,
        latestQuestion: messages[messages.length - 1]?.content,
        model,
      })
      if (!system) {
        clearTimeout(firstByteTimer)
        return jsonError(503, 'No readable document text for this paper')
      }
      try {
        const completion = await client.chat.completions.create(
          {
            ...(wantsExplicitModel ? { model: model.apiModel } : {}),
            messages: [
              { role: 'system', content: system },
              ...messages,
            ],
            thinking: { type: 'disabled' },
            // Qwen reasoning-mode parameters are centralised in tuning.ts.
            // The client strips the Z.ai-only `thinking` field for Groq.
            ...modelRequestFields(model),
            stream: true,
            // Low but not frozen: grounded enough to stay honest, loose enough to
            // rephrase instead of repeating when the student asks for a clearer pass.
            temperature: 1.0,
          },
          { signal: abort.signal },
        ) as ReadableStream<Uint8Array> | Record<string, unknown>
        if (completion && typeof (completion as ReadableStream).getReader === 'function') {
          upstream = completion as ReadableStream<Uint8Array>
        } else {
          // A non-streaming shape came back: emit the whole answer at once.
          clearTimeout(firstByteTimer)
          const content =
            (completion as { choices?: Array<{ message?: { content?: string } }> })?.choices?.[0]?.message?.content ?? ''
          return new Response(content || '', {
            status: 200,
            headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' },
          })
        }
        break
      } catch (err) {
        lastError = err
        const providerMessage = err instanceof Error ? err.message : String(err)
        if (isPayloadTooLarge(providerMessage)) {
          if (budget === DOC_BUDGETS[DOC_BUDGETS.length - 1]) {
            // Even the smallest rung was refused for size — reported below,
            // with the model's name; the model is not swapped.
            break
          }
          console.warn('[assistant] provider rejected the context as too large, retrying with a smaller budget', budget)
          continue
        }
        throw err
      }
    }
  } catch (err) {
    clearTimeout(firstByteTimer)
    // The watchdog fired: the provider accepted the request but produced no
    // streamed token inside the window. Honest, actionable — never a raw
    // platform timeout.
    if (err instanceof Error && (err.name === 'AbortError' || /aborted/i.test(err.message))) {
      return jsonError(504, model.label + ' took too long to start answering — its provider is thinking slowly or under load right now. Try again, or pick a faster model in the selector.')
    }
    if (err instanceof AssistantNotConfiguredError) {
      console.error('[assistant] no AI credentials: set ZAI_BASE_URL and ZAI_API_KEY (or ZAI_CONFIG) in the environment')
      return jsonError(502, 'The assistant is not configured on this deployment — add ZAI_BASE_URL and ZAI_API_KEY to the environment settings (a free Groq key from console.groq.com works), or pick another model in the selector.')
    }
    const providerMessage = err instanceof Error ? err.message : String(err)
    console.error('[assistant] model request failed', err)
    if (/status 429|insufficient balance|no resource package/i.test(providerMessage)) {
      return jsonError(503, model.label + ' just hit its provider\'s short-term limit (a few questions per minute). Wait a few seconds and ask again — switch models in the selector, or use the on-device fallback below, which runs in this browser without a provider API account.')
    }
    // A provider rejection must say WHICH variable is wrong — a bare "try
    // again" turns every mis-set environment variable into silent breakage.
    if (isModelUnavailable(providerMessage)) {
      const failure = describeProviderFailure(providerMessage)
      return jsonError(502, failure ?? 'The selected model is not available right now — pick another model in the selector.')
    }
    const failure = describeProviderFailure(providerMessage)
    if (failure) return jsonError(502, failure)
    return jsonError(502, 'The assistant could not be reached — try again')
  }
  if (!upstream && lastError) {
    // Every budget rung failed with a size rejection. Name the model and
    // offer the selector — never a silent swap to another model.
    clearTimeout(firstByteTimer)
    const providerMessage = lastError instanceof Error ? lastError.message : String(lastError)
    const failure = describeProviderFailure(providerMessage)
    const detail = failure ?? 'the request was refused as too large'
    return jsonError(502, model.label + ' could not carry this paper\'s context on its provider tier — ' + detail + ' Pick another model in the selector, or ask again later.')
  }

  const decoder = new TextDecoder()
  const encoder = new TextEncoder()

  const stream = new ReadableStream<Uint8Array>({
    async start(controller) {
      const reader = upstream!.getReader()
      let buffer = ''
      let sent = 0
      let firstByte = true
      try {
        for (;;) {
          const { done, value } = await reader.read()
          if (done) break
          if (firstByte) {
            firstByte = false
            clearTimeout(firstByteTimer)
          }
          if (request.signal.aborted) break
          buffer += decoder.decode(value, { stream: true })
          for (;;) {
            const { text, rest } = deltaFromChunk(buffer, false)
            if (!text && rest === buffer) break
            buffer = rest
            if (text) {
              sent += text.length
              if (sent <= MAX_ANSWER_CHARS) controller.enqueue(encoder.encode(text))
              else break
            }
          }
          if (sent > MAX_ANSWER_CHARS) {
            controller.enqueue(encoder.encode('\n\n[… answer stopped: length limit …]'))
            break
          }
        }
        // Flush any trailing event that lacks its separator.
        const { text } = deltaFromChunk(buffer, true)
        if (text && sent <= MAX_ANSWER_CHARS) controller.enqueue(encoder.encode(text))
        if (sent === 0) {
          controller.enqueue(encoder.encode('The assistant returned an empty answer — please try again.'))
        }
      } catch {
        // Upstream died mid-answer: say so instead of ending silently.
        if (sent > 0) {
          controller.enqueue(encoder.encode('\n\n[… the answer was interrupted — please ask again …]'))
        } else {
          controller.enqueue(encoder.encode('The assistant could not be reached — please try again.'))
        }
      } finally {
        clearTimeout(firstByteTimer)
        try {
          await reader.cancel()
        } catch {
          /* already closed */
        }
        controller.close()
      }
    },
    cancel() {
      clearTimeout(firstByteTimer)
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
