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
 *   they want everything broken down, no shortcuts: concepts in plain
 *   language, every formula from the very beginning with every symbol
 *   defined, one step of working per line, and the mark-scheme lines that
 *   award the marks.
 */

import { loadAgentDocs, type AgentDocs } from './agent-docs'
import { referencePack } from './knowledge'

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
 * Per-attempt context budgets for the documents. Some providers cap the
 * request payload well below what three full papers need, and reject it
 * with HTTP 413 — so the route retries with a smaller budget instead of
 * failing. Page-windowing (below) keeps the chosen budget useful: the
 * pages around the student's current page survive every rung.
 */
export interface DocBudget {
  /** Character cap for the document matching the open view. */
  primary: number
  /** Character cap for each of the other documents. */
  secondary: number
}

export const DOC_BUDGETS: ReadonlyArray<DocBudget> = [
  { primary: 24_000, secondary: 12_000 },
  { primary: 12_000, secondary: 6_000 },
  { primary: 5_000, secondary: 2_500 },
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
    messages.push({ role: msg.role, content: msg.content.slice(0, MAX_TURN_CHARS) })
  }
  if (messages[messages.length - 1]?.role !== 'user') {
    return { ok: false, error: 'The last turn must be the question' }
  }

  return { ok: true, value: { href, qpHref, msHref, code, session, mode, currentPage: page, messages } }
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
  /** Injectable for tests; defaults to the docs on disk. */
  docs?: AgentDocs
  /** Document caps; defaults to the full MAX_DOC_CHARS budget. */
  budget?: DocBudget
}): string | null {
  const { code, session, mode, currentPage, texts } = args
  const docs = args.docs ?? loadAgentDocs()
  const budget = args.budget ?? { primary: MAX_DOC_CHARS, secondary: MAX_DOC_CHARS }
  // The opened document (solved sheet, else the qp/ms the student views)
  // gets the primary cap and page-windowing; the supporting documents get
  // the secondary cap with head truncation.
  const solvedText = texts.solved ? pageWindowText(texts.solved, currentPage, budget.primary) : ''
  const qpText = texts.qp ? truncateDoc(texts.qp, texts.solved ? budget.secondary : budget.primary) : ''
  const msText = texts.ms ? truncateDoc(texts.ms, texts.solved ? budget.secondary : budget.primary) : ''

  const blocks: string[] = []
  if (solvedText) {
    blocks.push(`--- TEXT OF THE SOLVED PAPER (question paper with worked answers) ---\n${solvedText}`)
  } else if (qpText) {
    blocks.push(`--- TEXT OF THE BLANK QUESTION PAPER ---\n${qpText}`)
  }
  if (msText) {
    blocks.push(`--- TEXT OF THE OFFICIAL MARK SCHEME ---\n${msText}`)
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

    referencePack(),

    ...blocks,
    '--- END OF DOCUMENT CONTEXT ---',

    `Situation reminder: paper ${code} · ${session}, view ${MODE_LABEL[mode]}, page ${currentPage}. Answer the newest message now, following WHO YOU ARE, HOW YOU TEACH, HOW YOU CONVERSE, HOW YOU WRITE and GROUNDING RULES exactly.`,
  ].join('\n\n')
}
