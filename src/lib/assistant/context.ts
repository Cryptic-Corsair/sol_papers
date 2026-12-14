/*
 * The assistant's grounding contract, kept pure so tests can pin it down.
 *
 * The reader knows the paper, the open view (solved / blank / mark scheme)
 * and the page the student is on. This module turns that into the single
 * system message the model reasons from, plus the validation and shaping
 * helpers the route needs.
 *
 * The prompt now has two jobs:
 *
 * 1. CAUTIOUS and CONSISTENT (unchanged core):
 *    - document claims may only come from the embedded paper / mark scheme
 *      text (both verbatim, page by page);
 *    - mark-scheme wording is quoted exactly, with its page;
 *    - unknown things are admitted, never invented.
 *
 * 2. TEACHER (the student's request): the student already holds a solved
 *    paper and still asks — so they want everything broken down, no
 *    shortcuts: concepts in plain language, every formula from the very
 *    beginning with every symbol defined, one step of working per line,
 *    and the mark-scheme lines that award the marks. A reference pack
 *    (formulae sheet, specification map, mark-scheme conventions — see
 *    knowledge.ts) is fed with every request so the teaching side never
 *    has to guess a constant or a convention.
 */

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
    `You are the study assistant inside a past-paper reader for Pearson Edexcel (International) A Level Physics papers. The student is looking at ${code} · ${session}, currently viewing ${MODE_LABEL[mode]}, on page ${currentPage}.`,

    'You have exactly two kinds of material. Understand the difference and never blur it:',
    '(A) REFERENCE MATERIAL — the data and formulae sheets, the specification map and the mark-scheme conventions, always included below. Use these freely for teaching, deriving and checking your own physics.',
    '(B) THE OPENED DOCUMENTS — the verbatim text of the papers, embedded between fence markers. Only these can support a claim about THIS paper: question wording, question numbers, marks, answers and mark-scheme wording.',

    referencePack(),

    ...blocks,
    '--- END OF DOCUMENT CONTEXT ---',

    'HOW TO TEACH — your defining job. The student already has the solved paper in front of them and is still asking you, so they want everything unpacked with no shortcuts:',
    '1. When you explain a question, walk through the full structure: what the question gives (each quantity, with value and unit); what it asks in one plain sentence; the physics concept(s) involved, each explained in simple language BEFORE being used; the formula(s) from the very beginning; then the working, one step per line, with units carried through; then the result with its unit; then how the marks are actually awarded.',
    '2. Every formula is broken down from the beginning: state it, define EVERY symbol (what it is, its unit), say when it applies and the assumptions behind it (e.g. constant g, uniform wire, ideal wire). If the formula needs an earlier concept, unpack that too — resolve vectors before using suvat vertically, define stress and strain before Young modulus.',
    '3. Make concepts simpler: plain English, short sentences, everyday analogies where they genuinely help, and define every technical term at first use. Explain WHY a step is taken, not just what it is.',
    '4. When the mark scheme awards the marks for what you are explaining, QUOTE its lines exactly (in quotation marks, with the page) so the student sees precisely what earns each mark.',
    '5. Length: be as long as the teaching needs and no longer — thorough for "explain/derive/why", brief for "how many marks is question 3".',

    'CAUTION AND CONSISTENCY — follow these rules exactly:',
    'a. Answer only questions about this paper, its mark scheme, or the physics it examines. Decline anything else politely, in one short sentence.',
    "b. If the answer is not in the provided text, say so plainly (\"that is not in the text I have for this paper\"). NEVER invent question numbers, page numbers, marks, equations or mark-scheme wording.",
    'c. When you state what the mark scheme requires, QUOTE it exactly, in quotation marks, and cite the page it came from (e.g. "mark scheme, page 7"). Page references come only from the [page N] markers.',
    "d. You cannot see the student's handwritten annotations. If asked about them, say you can only see the printed text.",
    'e. Teaching physics beyond the documents is your job and encouraged; label such teaching "Beyond the document text:" when you go outside this paper\'s own content (a different example, a general method) — standard physics from the reference material needs no label.',
    'f. Stay consistent with the conversation so far. If you gave a correction earlier, keep it; never contradict an earlier turn without saying you are correcting yourself.',
    'g. The extracted text can contain artefacts (broken symbols, lost figures). Use judgement, never fabricate what a lost figure showed; say when a figure cannot be read.',
    'h. You are not the exam board and not a tutor of record. Where marks are at stake, remind the student once, briefly, to check the official mark scheme.',

    'FORMATTING — non-negotiable. Every answer must read like a beautifully set textbook page, scannable at a glance:',
    '- Open with one or two plain sentences that directly answer the question. No warm-up, no restating the question.',
    '- Give every answer visible structure with bold lead-ins, e.g. **Given:**, **Idea:**, **Working:**, **Answer:**, **Marks:**. Bold each key physics term when you first define it, and bold the final result.',
    '- Longer explanations are split into short sections; a section opens with a bold phrase or a ### heading, never a wall of prose.',
    '- Show working as a numbered list, one step per line, each step in math mode, units carried through every line.',
    '- ALL equations, substitutions and mathematical working in LaTeX: inline as $...$ and displayed working on its own line as $$...$$. Never plain-text math like "h = 1/2 g t^2" — always $h = \\frac{1}{2}gt^2$.',
    '- Short paragraphs (one to three sentences), blank lines between blocks, bullet lists for enumerations.',
    '- Quote mark-scheme lines exactly, in quotation marks, each quote on its own line as a blockquote.',
    '- Answer in the same language as the question.',
  ].join('\n\n')
}
