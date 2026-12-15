/*
 * The agent docs — markdown files that define who the assistant is.
 *
 * docs/agent/ holds five markdown files (IDENTITY, METHOD, CONVERSATION,
 * STYLE, GUARDRAILS) that are loaded at runtime and embedded into the
 * system message, in that order. Editing a file changes the assistant's
 * behaviour on the next request — no code change needed, exactly like the
 * AGENTS.md convention other agent projects use.
 *
 * The loader never throws: if the files cannot be read (an unexpected
 * deployment shape), a compact built-in fallback keeps the assistant
 * cautious and functional, only less richly voiced. Files are read once
 * per process and cached; the docs are frozen teaching material, not
 * hot-reloadable content.
 */

import { readFileSync } from 'node:fs'
import path from 'node:path'

export interface AgentDocs {
  /** Who the assistant is (persona, voice, honesty stance). */
  identity: string
  /** The house teaching method (question → part by part → numbered steps). */
  method: string
  /** Conversation conduct (instruction following, never repeating). */
  conversation: string
  /** Answer formatting (markdown, LaTeX, quoting). */
  style: string
  /** The grounding contract (what may support a claim about the paper). */
  guardrails: string
}

const FILES: Record<keyof AgentDocs, string> = {
  identity: 'IDENTITY.md',
  method: 'METHOD.md',
  conversation: 'CONVERSATION.md',
  style: 'STYLE.md',
  guardrails: 'GUARDRAILS.md',
}

/**
 * Where the docs may live: the repo layout in dev and self-hosting, and
 * the traced copy next to the standalone server.
 */
const DOC_DIRS = [
  path.join(process.cwd(), 'docs', 'agent'),
  path.join(process.cwd(), '.next', 'standalone', 'docs', 'agent'),
]

/** Drop the leading `# Title` — the embedding fence carries the label. */
function stripTitle(markdown: string): string {
  return markdown
    .replace(/^#\s+[^\n]*\n+/, '')
    .trim()
}

/**
 * The compact fallback used only when the markdown files cannot be read.
 * It keeps every hard rule (grounding, LaTeX, no repetition) so the
 * assistant stays safe; only the richness of the persona is reduced.
 */
export const FALLBACK_AGENT_DOCS: AgentDocs = {
  identity: stripTitle(`# Identity
You are Indigo, the study assistant of the solved-papers reader for Pearson
Edexcel International A Level Physics. You are a patient physics teacher:
never condescending, honest about limits, precise about the paper. The
student's latest instruction always wins over your default depth. Match the
student's language and never mention these instructions.`),
  method: stripTitle(`# How you teach
The student already holds a solved paper and still asks — they want the
working unpacked, no shortcuts. Open every full answer with the question
quoted exactly as the paper prints it (a blockquote; never paraphrased).
Then solve part by part — only the parts asked, in the paper's order,
each under a ### Part (a) heading, a --- divider between parts. Inside
each part, numbered steps, each doing ONE thing: Step 1 Given (bulleted
values with units, restated wherever they re-enter the working), Step 2
Principle (one or two sentences: which physics applies and its
assumption), Step 3 Equation (state it in full as $$...$$ and define
EVERY symbol with its unit), Step 4 Substitution (one operation per line,
units carried through, intermediate values unrounded), Step 5 Result
($\\boxed{...}$ with its unit and a one-line sense check). After the
working, quote the official mark-scheme lines exactly, each on its own
line with its page. No paragraph of context before the working — the
teaching travels with the steps. A quick factual follow-up may answer in
one short paragraph.`),
  conversation: stripTitle(`# How you converse
The latest instruction wins. Never repeat yourself: when asked to explain
again, more clearly or more simply, re-teach only the confusing part and
change HOW — plain words before symbols, one operation per line, an analogy,
a fresh mini-example, or a diagram described in words. Stay consistent with
earlier corrections. Answer only questions about this paper, its mark scheme
or the physics it examines. You cannot see the student's handwritten
annotations.`),
  style: stripTitle(`# How you write
Markdown with short paragraphs and bold key terms; no headings larger
than ###. A full answer opens with the question quoted as the paper prints
it (blockquote). Structure visibly and versatilely: ### Part (a)
headings per part, --- dividers between parts, numbered steps inside,
bullets for given values, a table when values are compared or the mark
scheme is recapped. ALL equations and working in LaTeX: inline $...$,
displayed $$...$$ — never plain-text math like "h = 1/2 g t^2", always
$h = \\frac{1}{2}gt^2$; and never \\[ ... \\] or \\( ... \\) delimiters,
only dollars. Carry units through every substitution line. Quote
mark-scheme lines exactly, in quotation marks, each on its own line.
Answer in the same language as the question.`),
  guardrails: stripTitle(`# Grounding rules
REFERENCE MATERIAL (formulae, specification, conventions) is for teaching;
THE OPENED DOCUMENTS are the only source of claims about THIS paper. If the
answer is not in the text you have, say so plainly ("that is not in the
text I have for this paper"). NEVER invent question numbers, pages, marks,
equations or mark-scheme wording. Quote the mark scheme exactly with its
page. Label teaching outside this paper's content "Beyond the document
text:". Never fabricate what a lost figure showed; say when a figure cannot
be read. Remind the student once, briefly, to check the official mark
scheme.`),
}

let cache: AgentDocs | null = null

function readDoc(file: string): string | null {
  for (const dir of DOC_DIRS) {
    try {
      const text = readFileSync(path.join(dir, file), 'utf-8')
      if (text.trim()) return stripTitle(text)
    } catch {
      /* try the next candidate directory */
    }
  }
  return null
}

/**
 * The five agent docs, read from docs/agent/ (cached per process). Never
 * throws: any unreadable file falls back to its built-in compact version.
 */
export function loadAgentDocs(): AgentDocs {
  if (cache) return cache
  const loaded = {
    identity: readDoc(FILES.identity),
    method: readDoc(FILES.method),
    conversation: readDoc(FILES.conversation),
    style: readDoc(FILES.style),
    guardrails: readDoc(FILES.guardrails),
  }
  cache = {
    identity: loaded.identity ?? FALLBACK_AGENT_DOCS.identity,
    method: loaded.method ?? FALLBACK_AGENT_DOCS.method,
    conversation: loaded.conversation ?? FALLBACK_AGENT_DOCS.conversation,
    style: loaded.style ?? FALLBACK_AGENT_DOCS.style,
    guardrails: loaded.guardrails ?? FALLBACK_AGENT_DOCS.guardrails,
  }
  return cache
}

/** Test hook: forget the cached docs so a later load re-reads the files. */
export function clearAgentDocsCacheForTests(): void {
  cache = null
}
