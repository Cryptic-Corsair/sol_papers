/*
 * The assistant's grounding contract, kept pure so tests can pin it down.
 *
 * The reader knows the paper, the open view (solved / blank / mark scheme)
 * and the page the student is on. This module turns that into the single
 * system message the model reasons from, plus the validation and shaping
 * helpers the route needs.
 *
 * The prompt is assembled from three kinds of material, in a fixed order:
 *
 * 1. THE AGENT DOCS (docs/agent/*.md, loaded by agent-docs.ts) — who the
 *    assistant is, how it teaches, how it converses (never repeating
 *    itself, following the latest instruction), how it writes and the
 *    grounding rules. Edited as markdown, no code change needed.
 * 2. THE REFERENCE PACK (knowledge.ts) — formulae sheet, specification
 *    map, mark-scheme conventions, fed with every request.
 * 3. THE OPENED DOCUMENTS — the verbatim page-by-page text of the paper,
 *    question paper and mark scheme, between explicit fences.
 *
 * The two contracts the route enforces mechanically:
 *
 * - CAUTIOUS and CONSISTENT: document claims may only come from the
 *   embedded text; mark-scheme wording is quoted exactly, with its page;
 *   unknown things are admitted, never invented.
 * - TEACHER: the student already holds a solved paper and still asks — so
 *   they want the working itself, unpacked: the question stated as it is,
 *   solved part by part step by step (given values woven into the first
 *   working lines and restated wherever they re-enter), every equation
 *   broken down from scratch, and the mark-scheme lines that award the
 *   marks.
 */

import { loadAgentDocs, LEAN_AGENT_DOCS, type AgentDocs } from './agent-docs'
import { normalizeMath } from './math'
import { referencePack } from './knowledge'
import { resolveModelSelection, type AssistantModelDef } from './models'
import { modelSystemAddendum } from './tuning'

export type AssistantMode = 'solved' | 'blank' | 'ms'

export interface AssistantDocTexts {
  /** The solved sheet (question paper with worked answers), when available. */
  solved?: string | null
  /** The blank question paper, when available. */
  qp?: string | null
  /** The official mark scheme, when available. */
  ms?: string | null
}

/** Only these URL prefixes may ever be read off disk for context. */
export const ASSISTANT_DOC_PREFIXES = ['/papers/', '/qp/', '/ms/'] as const

export function isAllowedDocPath(href: unknown): href is string {
  return (
    typeof href === 'string' &&
    href.length <= 200 &&
    ASSISTANT_DOC_PREFIXES.some((prefix) => href.startsWith(prefix)) &&
    href.endsWith('.pdf') &&
    // Strip the prefix: the remainder must be a bare safe filename — no
    // traversal, no nested paths, no query strings.
    /^\/(?:papers|qp|ms)\/[a-z0-9._-]+\.pdf$/i.test(href)
  )
}

export const MAX_DOC_CHARS = 80_000
export const MAX_TURNS = 12
/** Turn cap: a full house-method answer runs long, so history must keep it. */
export const MAX_TURN_CHARS = 5_000

/**
 * Head and tail sizes for capping an over-long turn. The head keeps the
 * question restatement and the opening working; the tail keeps the final
 * answers and the marks — the part a follow-up ("still don't understand
 * 16 a i") most needs to see. A blunt slice at 5,000 keeps only the head
 * and hides the conclusion from the model, which reads as an answer that
 * never finished.
 */
const TURN_HEAD_CHARS = 3_400
const TURN_TAIL_CHARS = 1_400
const TURN_OMITTED = '\n\n[… the middle of this earlier answer was left out to save the context …]\n\n'

/**
 * Cap one conversation turn without losing its conclusion: head, an
 * explicit omission marker, tail. Cuts land on a newline when one is
 * nearby, so a working line or a LaTeX block is not shredded mid-symbol.
 * The default cap is MAX_TURN_CHARS; the history shaper calls it again
 * with a smaller budget for rungs whose whole request must fit the
 * provider's per-minute token window.
 */
function capTurnContent(content: string, maxChars: number = MAX_TURN_CHARS): string {
  if (content.length <= maxChars) return content
  const headChars = Math.max(200, Math.round(maxChars * (TURN_HEAD_CHARS / MAX_TURN_CHARS)))
  const tailChars = Math.max(120, maxChars - headChars - TURN_OMITTED.length)
  const cut = (from: string, size: number, fromEnd: boolean): string => {
    const raw = fromEnd ? from.slice(from.length - size) : from.slice(0, size)
    // Prefer a newline just inside the cut (search back/forward 300 chars).
    for (let i = 0; i < 300; i++) {
      if (fromEnd) {
        const idx = raw.length - 1 + i
        if (idx >= from.length) break
        if (from[idx] === '\n') return from.slice(idx + 1)
      } else {
        const idx = size - 1 - i
        if (idx < 0) break
        if (from[idx] === '\n') return from.slice(0, idx)
      }
    }
    return raw
  }
  const head = cut(content, headChars, false)
  const tail = cut(content, tailChars, true)
  return head + TURN_OMITTED + tail
}

/**
 * Shape the conversation for one ladder rung: keep the newest message (the
 * question) and fill the rung's history budget newest-backwards, clipping
 * older turns to what remains. The tail of a clipped turn survives — the
 * final answers and marks are what a follow-up most needs to see. Returns
 * the messages verbatim when the thread already fits.
 */
export function historyForRung(
  messages: AssistantRequestShape['messages'],
  budget: DocBudget,
): AssistantRequestShape['messages'] {
  const cap = budget.history ?? MAX_TURNS * MAX_TURN_CHARS
  const used = messages.reduce((sum, m) => sum + m.content.length, 0)
  if (used <= cap) return messages
  const shaped: AssistantRequestShape['messages'] = []
  let taken = 0
  for (let i = messages.length - 1; i >= 0; i--) {
    const room = cap - taken
    const message = messages[i]
    if (message.content.length <= room) {
      shaped.unshift(message)
      taken += message.content.length
      continue
    }
    // The turn does not fit the remaining room: clip it (newest message
    // included — the question itself must always ride) and stop.
    shaped.unshift({ role: message.role, content: capTurnContent(message.content, Math.max(160, room)) })
    break
  }
  return shaped
}

/**
 * Per-attempt context budgets for the documents. Providers cap requests by
 * size or by token rate; the route retries with a smaller budget instead of
 * failing. Page-windowing (below) keeps the chosen budget useful: the pages
 * around the student's current page survive every rung.
 */
export interface DocBudget {
  /** Character cap for the solved paper (page-windowed). */
  solved: number
  /** Character cap for the blank question paper (head-truncated). */
  qp: number
  /** Character cap for the official mark scheme (question-aware). */
  ms: number
  /** Slim rung: also drop the specification map from the reference pack. */
  slim?: boolean
  /** Lean rung: also swap the agent docs for the lean set (agent-docs.ts). */
  lean?: boolean
  /**
   * Total conversation-history characters this rung may send. The route
   * shapes the turns down to this budget (newest first, the question
   * always rides) — on the deployment's free tier the WHOLE request must
   * fit the provider's per-minute token window, and history is the part
   * that grows without bound: an uncapped thread re-refuses every rung
   * until the question dies with "request too large".
   */
  history?: number
}

/**
 * Every rung below is sized against the deployment's actual constraint,
 * Groq's free tier (both served models): 8,000 tokens per MINUTE, enforced
 * on the WHOLE request — a single request above the cap is refused, and
 * the same minute's earlier requests count against it too. Measured
 * overheads on the deployed papers (o200k tokenizer, ≈3.9 chars/token):
 * the full agent-doc set + reference pack alone is ~33k chars ≈ 8.5k
 * tokens — MORE than the whole minute — so the full set can never ride a
 * free-tier request and the rich rungs that carried it only burned
 * requests-per-minute walking down. Every rung therefore rides the LEAN
 * doc set; the top rungs keep the full reference pack (the specification
 * map is cheap and teaches), the lower ones go slim.
 *
 * Fixed overhead ≈ 2.9k tokens (lean docs + slim pack + per-model
 * checklist), leaving roughly 3.5k tokens of paper windows and history on
 * the top rung — measured, with headroom for the streamed answer inside
 * the same minute. Rungs 0-1 keep the full pack; 2-4 go slim as the
 * windows shrink. Each rung's `history` cap keeps the request inside the
 * window even mid-conversation, where the old uncapped thread (12 turns ×
 * 5,000 chars) re-refused every rung and killed the follow-up.
 */
export const DOC_BUDGETS: ReadonlyArray<DocBudget> = [
  { solved: 5_000, qp: 800, ms: 3_000, history: 3_500, lean: true },
  { solved: 4_000, qp: 500, ms: 3_000, history: 3_000, slim: true, lean: true },
  { solved: 2_500, qp: 400, ms: 2_000, history: 2_000, slim: true, lean: true },
  { solved: 1_200, qp: 250, ms: 1_200, history: 1_200, slim: true, lean: true },
  { solved: 500, qp: 150, ms: 700, history: 500, slim: true, lean: true },
]

/**
 * Trim a document to the budget. Content is cut from the END (the mark
 * scheme's answer pages matter more than its boilerplate, so the cut keeps
 * the head), and the reader is told exactly what happened so the model can
 * admit it rather than guess.
 */
export function truncateDoc(text: string, cap = MAX_DOC_CHARS): string {
  if (text.length <= cap) return text
  return `${text.slice(0, cap).replace(/\n?\[page \d+\][^\n]*$/, '')}\n[… this document was truncated for the assistant …]`
}

/**
 * Keep the pages nearest the student's current page, filling outward
 * (current ± 1, ± 2, …) until the cap is reached, then restore page order.
 * A student asking about page 7 does not need page 1 boilerplate — and a
 * small budget spent on the wrong pages is grounding lost. Documents with
 * no page markers fall back to head truncation.
 */
export function pageWindowText(text: string, currentPage: number, cap: number): string {
  if (text.length <= cap) return text
  const markers = [...text.matchAll(/\[page (\d+)\]/g)]
  if (markers.length === 0) return truncateDoc(text, cap)
  const slices = markers.map((marker, index) => ({
    num: Number(marker[1]),
    text: text.slice(marker.index ?? 0, index + 1 < markers.length ? markers[index + 1].index ?? undefined : undefined),
  }))
  const byDistance = [...slices].sort(
    (a, b) => Math.abs(a.num - currentPage) - Math.abs(b.num - currentPage) || a.num - b.num,
  )
  const kept: typeof slices = []
  let used = 0
  for (const slice of byDistance) {
    if (used > 0 && used + slice.text.length > cap) break
    kept.push(slice)
    used += slice.text.length
  }
  if (kept.length === 0) return truncateDoc(text, cap)
  const restored = kept.sort((a, b) => a.num - b.num).map((slice) => slice.text.trim()).join('\n\n')
  return `${restored}\n[… showing the pages nearest your current page; the rest of this document was left out for the assistant …]`
}

/**
 * Question numbers the student is referring to, parsed from their message:
 * "question 7", "Q7", "q. 7", "7(b)(ii)", "part 3(c)". Conservative on
 * purpose — bare numbers ("9.81", "2020", page numbers) are never treated
 * as question references, only question-shaped phrases are.
 */
export function questionRefs(text: string): number[] {
  const refs = new Set<number>()
  const patterns = [
    /question\s*(\d{1,2})/gi,
    /\bq\s*\.?\s*(\d{1,2})\b/gi,
    /\b(\d{1,2})\s*\(\s*(?:a|b|c|d|i{1,3}|iv|v)\s*\)/gi,
  ]
  for (const pattern of patterns) {
    for (const match of text.matchAll(pattern)) {
      const n = Number(match[1])
      if (n >= 1 && n <= 30) refs.add(n)
    }
  }
  return [...refs].sort((a, b) => a - b)
}

/**
 * Select the mark-scheme pages that answer the referenced questions.
 *
 * Edexcel mark schemes announce the end of each written question with
 * "Total for Question N", so the page carrying that anchor (and the page
 * before it) holds that question's answer rows. The pages the STUDENT
 * ASKED about ride first — `asked` holds the question numbers parsed from
 * their message, and at a tight cap nothing else can evict them — then
 * the fill continues with the pages nearest any referenced anchor
 * (`nearby`: the anchors inside the solved-paper window the student is
 * reading). With no references (or no anchors — multiple-choice answers
 * sit in a compact grid with no totals) the document is head-truncated,
 * which on the generous rungs keeps the whole mark scheme anyway.
 */
export function msWindowText(
  text: string,
  asked: ReadonlyArray<number>,
  nearby: ReadonlyArray<number>,
  cap: number,
): string {
  if (text.length <= cap || (asked.length === 0 && nearby.length === 0)) return truncateDoc(text, cap)
  const markers = [...text.matchAll(/\[page (\d+)\]/g)]
  if (markers.length === 0) return truncateDoc(text, cap)
  const slices = markers.map((marker, index) => ({
    num: Number(marker[1]),
    text: text.slice(marker.index ?? 0, index + 1 < markers.length ? markers[index + 1].index ?? undefined : undefined),
  }))
  const anchorFor = (ref: number) =>
    slices.find((slice) => new RegExp(`total for question\\s*${ref}(?!\\d)`, 'i').test(slice.text))?.num ?? null
  // The asked questions' pages, in the order asked; the fill anchors after them.
  const askedAnchors: number[] = []
  for (const ref of asked) {
    const num = anchorFor(ref)
    if (num !== null && !askedAnchors.includes(num)) askedAnchors.push(num)
  }
  const fillAnchors: number[] = []
  for (const ref of nearby) {
    const num = anchorFor(ref)
    if (num !== null && !askedAnchors.includes(num) && !fillAnchors.includes(num)) fillAnchors.push(num)
  }
  if (askedAnchors.length === 0 && fillAnchors.length === 0) return truncateDoc(text, cap)
  const allAnchors = [...askedAnchors, ...fillAnchors]
  const distance = (num: number) => Math.min(...allAnchors.map((a) => Math.abs(a - num)))
  // Asked pages first (they must ride whatever the cap), then every other
  // page by distance to the nearest anchor, then by page number.
  const candidates = [
    ...askedAnchors.map((num) => slices.find((s) => s.num === num)!),
    ...[...slices]
      .filter((s) => !askedAnchors.includes(s.num))
      .sort((a, b) => distance(a.num) - distance(b.num) || a.num - b.num),
  ]
  const kept: typeof slices = []
  let used = 0
  for (const slice of candidates) {
    if (kept.length > 0 && used + slice.text.length > cap) continue
    kept.push(slice)
    used += slice.text.length
  }
  const restored = kept.sort((a, b) => a.num - b.num).map((slice) => slice.text.trim()).join('\n\n')
  return `${restored}\n[… showing the mark-scheme pages for the question you asked about; the rest of the mark scheme was left out for the assistant …]`
}

export interface AssistantRequestShape {
  href: string
  qpHref?: string | null
  msHref?: string | null
  code: string
  session: string
  mode: AssistantMode
  currentPage: number
  /** Earlier turns, oldest first, alternating user/assistant. */
  messages: Array<{ role: 'user' | 'assistant'; content: string }>
  /** The reader's chosen model, resolved server-side from the allowlist. */
  model: AssistantModelDef
}

type Parsed<T> = { ok: true; value: T } | { ok: false; error: string }

/**
 * Validate and normalise the request body the client sends. Anything that
 * does not match the shape is refused with a specific reason — the route
 * never "makes do" with partially valid input.
 */
export function parseAssistantRequest(body: unknown): Parsed<AssistantRequestShape> {
  if (typeof body !== 'object' || body === null) return { ok: false, error: 'Body must be a JSON object' }
  const b = body as Record<string, unknown>

  if (!isAllowedDocPath(b.href)) return { ok: false, error: 'Unknown paper document' }
  const href = b.href

  let qpHref: string | null = null
  if (b.qpHref != null) {
    if (!isAllowedDocPath(b.qpHref)) return { ok: false, error: 'Unknown question paper document' }
    qpHref = b.qpHref
  }
  let msHref: string | null = null
  if (b.msHref != null) {
    if (!isAllowedDocPath(b.msHref)) return { ok: false, error: 'Unknown mark scheme document' }
    msHref = b.msHref
  }

  const code = typeof b.code === 'string' ? b.code.slice(0, 80) : ''
  const session = typeof b.session === 'string' ? b.session.slice(0, 80) : ''
  if (!code || !session) return { ok: false, error: 'Paper identity is required' }

  if (b.mode !== 'solved' && b.mode !== 'blank' && b.mode !== 'ms') {
    return { ok: false, error: 'Unknown view mode' }
  }
  const mode = b.mode

  const page = typeof b.currentPage === 'number' && Number.isInteger(b.currentPage) && b.currentPage >= 1 && b.currentPage <= 500
    ? b.currentPage
    : NaN
  if (Number.isNaN(page)) return { ok: false, error: 'Current page is out of range' }

  if (!Array.isArray(b.messages) || b.messages.length === 0) {
    return { ok: false, error: 'The question is missing' }
  }
  // Keep only the last MAX_TURNS turns, each individually capped. The final
  // turn must be the user's new question; the route sends them verbatim so
  // the model keeps full conversational context.
  const raw = b.messages.slice(-MAX_TURNS)
  const messages: AssistantRequestShape['messages'] = []
  for (const m of raw) {
    const msg = m as Record<string, unknown>
    if ((msg.role !== 'user' && msg.role !== 'assistant') || typeof msg.content !== 'string') {
      return { ok: false, error: 'Malformed conversation turn' }
    }
    messages.push({ role: msg.role, content: capTurnContent(msg.content) })
  }
  // Older saved answers may carry LaTeX's \[ … \] delimiters. They are
  // normalised to dollars before the model sees them, so it never imitates
  // the form the reader cannot render (the same normaliser runs on output).
  const normalized: AssistantRequestShape['messages'] = messages.map((message) =>
    message.role === 'assistant' ? { ...message, content: normalizeMath(message.content) } : message,
  )
  if (normalized[normalized.length - 1]?.role !== 'user') {
    return { ok: false, error: 'The last turn must be the question' }
  }

  // The answering model: an allowlisted id from the registry. Absent (an
  // old client, or a reader with no saved preference) resolves to the
  // default — Qwen 3.8 27B. Anything else is refused here, before any
  // provider is contacted: the browser never names a provider model
  // directly and the server never guesses one.
  const model = resolveModelSelection(b.model)
  if (!model.ok) return { ok: false, error: model.error }

  return {
    ok: true,
    value: { href, qpHref, msHref, code, session, mode, currentPage: page, messages: normalized, model: model.value },
  }
}

const MODE_LABEL: Record<AssistantMode, string> = {
  solved: 'the SOLVED paper (question paper with worked answers written in)',
  blank: 'the BLANK question paper',
  ms: 'the official MARK SCHEME',
}

/**
 * Build the system message. The reference pack and the documents are
 * embedded verbatim between explicit fences; every rule the model must
 * follow is stated as a hard requirement. Returns null when no document
 * text could be provided at all, so the route can fail honestly instead
 * of sending an ungrounded model.
 */
export function buildAssistantSystem(args: {
  code: string
  session: string
  mode: AssistantMode
  currentPage: number
  texts: AssistantDocTexts
  budget?: DocBudget
  /** Injectable for tests; defaults to the docs on disk (or lean docs). */
  docs?: AgentDocs
  /** The student's newest message, for question-aware mark-scheme selection. */
  latestQuestion?: string
  /** The answering model; picks the per-model checklist appended last. */
  model?: AssistantModelDef
}): string | null {
  const { code, session, mode, currentPage, texts, model } = args
  const budget = args.budget ?? { solved: MAX_DOC_CHARS, qp: MAX_DOC_CHARS, ms: MAX_DOC_CHARS }
  // The lean rungs swap the doc set for the lean one — the fixed overhead
  // must shrink for the request to fit a free tier's per-request token cap
  // (see DOC_BUDGETS). A docs override in args wins over the lean swap
  // (tests pin exact docs).
  const docs = args.docs ?? (budget.lean === true ? LEAN_AGENT_DOCS : loadAgentDocs())
  // The opened document (solved sheet, else the qp/ms the student views)
  // gets the solved cap and page-windowing; the supporting documents get
  // their own caps — head truncation for the question paper, question-aware
  // windowing for the mark scheme.
  const solvedText = texts.solved ? pageWindowText(texts.solved, currentPage, budget.solved) : ''
  const qpText = texts.qp ? truncateDoc(texts.qp, texts.solved ? budget.qp : budget.solved) : ''

  // The questions the mark-scheme pages must answer: the ones the STUDENT
  // ASKED about ride first (their pages cannot be evicted at a tight cap),
  // then the questions whose "Total for Question" anchors sit inside the
  // solved-paper window the student is reading fill the rest.
  const askedRefs = questionRefs(args.latestQuestion ?? '')
  const nearbyRefs = new Set<number>()
  for (const match of solvedText.matchAll(/total for question\s*(\d{1,2})/gi)) {
    nearbyRefs.add(Number(match[1]))
  }
  const msText = texts.ms
    ? msWindowText(texts.ms, askedRefs, [...nearbyRefs], texts.solved ? budget.ms : budget.solved)
    : ''

  const blocks: string[] = []
  if (solvedText) {
    blocks.push(`--- TEXT OF THE SOLVED PAPER (question paper with worked answers) ---\n${solvedText}`)
  } else if (qpText) {
    blocks.push(`--- TEXT OF THE BLANK QUESTION PAPER ---\n${qpText}`)
  }
  if (msText) {
    blocks.push(
      '--- TEXT OF THE OFFICIAL MARK SCHEME (multiple-choice answers appear as a compact "Question Number / Answer / Mark" grid near the front) ---',
      msText,
    )
  }
  if (blocks.length === 0) return null

  const section = (label: string, markdown: string) => `--- ${label} ---\n${markdown.trim()}`

  return [
    `The student is looking at ${code} · ${session}, currently viewing ${MODE_LABEL[mode]}, on page ${currentPage}. Everything below are your standing instructions; the newest message in the conversation is the question to answer now.`,

    section('WHO YOU ARE', docs.identity),
    section('HOW YOU TEACH', docs.method),
    section('HOW YOU CONVERSE', docs.conversation),
    section('HOW YOU WRITE', docs.style),
    section('GROUNDING RULES', docs.guardrails),

    referencePack(budget.slim === true),

    ...blocks,
    '--- END OF DOCUMENT CONTEXT ---',

    // The per-model checklist rides LAST — the last thing the model reads
    // before the situation reminder is the list of the exact failure modes
    // this model drifts into (see tuning.ts). On the emergency rung the
    // documents are tiny; the checklist still rides, though the reference
    // pack goes slim.
    ...(model ? [modelSystemAddendum(model)] : []),

    `Situation reminder: paper ${code} · ${session}, view ${MODE_LABEL[mode]}, page ${currentPage}. Answer the newest message now, following WHO YOU ARE, HOW YOU TEACH, HOW YOU CONVERSE, HOW YOU WRITE and GROUNDING RULES exactly — state the question as it is, solve part by part, step by step.`,
  ].join('\n\n')
}
