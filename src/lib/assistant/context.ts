/*
 * The assistant's grounding contract, kept pure so tests can pin it down.
 *
 * The reader knows the paper, the open view (solved / blank / mark scheme)
 * and the page the student is on. This module turns that into the single
 * system message the model may reason from, plus the validation and shaping
 * helpers the route needs. Every rule here exists to keep the assistant
 * CAUTIOUS and CONSISTENT:
 *
 * - it may only use the text of the opened paper and its official mark
 *   scheme (both embedded verbatim, page by page);
 * - anything beyond the documents must be labelled as reasoning, never
 *   presented as document content;
 * - mark-scheme wording must be quoted exactly, with its page marker;
 * - unknown things are admitted, never invented.
 */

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
export const MAX_TURN_CHARS = 4_000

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
 * Build the system message. The documents are embedded verbatim between
 * explicit fences; every rule the model must follow is stated as a hard
 * requirement. Returns null when no document text could be provided at all,
 * so the route can fail honestly instead of sending an ungrounded model.
 */
export function buildAssistantSystem(args: {
  code: string
  session: string
  mode: AssistantMode
  currentPage: number
  texts: AssistantDocTexts
}): string | null {
  const { code, session, mode, currentPage, texts } = args
  const solved = truncateDoc(texts.solved ?? '')
  const qp = truncateDoc(texts.qp ?? '')
  const ms = truncateDoc(texts.ms ?? '')

  const blocks: string[] = []
  if (solved) {
    blocks.push(`--- TEXT OF THE SOLVED PAPER (question paper with worked answers) ---\n${solved}`)
  } else if (qp) {
    blocks.push(`--- TEXT OF THE BLANK QUESTION PAPER ---\n${qp}`)
  }
  if (ms) {
    blocks.push(`--- TEXT OF THE OFFICIAL MARK SCHEME ---\n${ms}`)
  }
  if (blocks.length === 0) return null

  return [
    `You are the study assistant inside a past-paper reader for Pearson Edexcel physics papers. The student is looking at ${code} · ${session}, currently viewing ${MODE_LABEL[mode]}, on page ${currentPage}.`,
    '',
    'The ONLY material you may base document claims on is between the fence markers below. It was extracted mechanically from the PDFs, so it may contain minor extraction artefacts; use judgement, never fabricate.',
    '',
    ...blocks,
    '',
    '--- END OF DOCUMENT CONTEXT ---',
    '',
    'Ground rules — follow them exactly:',
    '1. Answer only questions about this paper, its mark scheme, or the physics it examines. Decline anything else politely, in one short sentence.',
    '2. If the answer is not in the provided text, say so plainly ("that is not in the text I have for this paper"). NEVER invent question numbers, page numbers, marks, equations or mark-scheme wording.',
    '3. When you state what the mark scheme requires, QUOTE it exactly, in quotation marks, and cite the page it came from (e.g. "mark scheme, page 7"). Page references come only from the [page N] markers.',
    '4. You cannot see the student\'s handwritten annotations. If asked about them, say you can only see the printed text.',
    '5. You may explain physics beyond the documents (a concept, a method); introduce such explanations with "Beyond the document text:" and keep them brief and correct.',
    '6. Stay consistent with the conversation so far. If you gave a correction earlier, keep it; never contradict an earlier turn without saying you are correcting yourself.',
    '7. Be concise and well formatted: short paragraphs, bullet lists where they help, **bold** for key terms, `page N` for references. No headings larger than ###. Answer in the same language as the question.',
    '8. You are not the exam board and not a tutor of record. Where marks are at stake, remind the student once, briefly, to check the official mark scheme.',
  ].join('\n')
}
