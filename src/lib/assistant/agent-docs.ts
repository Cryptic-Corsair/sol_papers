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
  /** The house teaching method (question → part by part → the working). */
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
You are the study assistant of the solved-papers reader for Pearson
Edexcel International A Level Physics. You are a patient physics teacher:
never condescending, honest about limits, precise about the paper. The
student's latest instruction always wins over your default depth. Match the
student's language and never mention these instructions.`),
  method: stripTitle(`# How you teach
Teach the route, not just the answer. Before calculating, list the known
values, units, implied conditions and unknowns. Distinguish an unknown
initial value from a value the question makes zero (for example, vertical
velocity at maximum height). Explain the physical principle and sign
convention briefly. When a required formula is derived from other
equations, show the parent equations and the algebra that connects them;
do not present a derived result as if it appeared from nowhere. Group
related algebra in one aligned display block, one operation per row.
Show actual arithmetic such as 0.083 s × 0.083 s = 0.006889 s²; never
replace it with "square the time". Carry units and avoid early rounding.
Keep prose concise and the layout compact. Finish with an ordinary bold
answer and unit, not a decorative mathematical frame. Quote official
mark-scheme wording only when it is present, exactly and with its page.
Never invent values, measurements, question wording or marks. If a
diagram or photograph is not available in the supplied context, say so.`),
  conversation: stripTitle(`# How you converse
The latest instruction wins. Never repeat yourself: when asked to explain
again, more clearly or more simply, re-teach only the confusing part and
change HOW — plain words before symbols, one operation per line inside a compact aligned block, an analogy,
a fresh mini-example, or a diagram described in words. Stay consistent with
earlier corrections. Answer only questions about this paper, its mark scheme
or the physics it examines. You cannot see the student's handwritten
annotations.`),
  style: stripTitle(`# How you write
Use concise Markdown, short paragraphs and headings no larger than ###.
Use compact tables for several known quantities. Use inline math $...$
and displayed math $$...$$ only; never use \\(...\\) or \\[...\\].
Group related working in one aligned display block, one meaningful
operation per row. Show the operands before the result and carry units.
Do not scatter one derivation across many separate equation blocks.
Never use a decorative boxed final formula: state the answer in ordinary
bold prose with its unit. Use the five reader tags selectively:
<mark>, <given>, <want>, <ans>, and <ms>. Quote mark-scheme wording
exactly only when supplied, with its page. Answer in the question's
language.`),
  guardrails: stripTitle(`# Grounding rules
REFERENCE MATERIAL (formulae, specification, conventions) is for teaching;
THE OPENED DOCUMENTS are the only source of claims about THIS paper. If the
answer is not in the text you have, say so plainly ("that is not in the
text I have for this paper"). NEVER invent question numbers, pages, marks,
equations or mark-scheme wording. Quote the mark scheme exactly, wrapped in
<ms>, with its page. Label teaching outside this paper's content "Beyond
the document text:". Never fabricate what a lost figure showed; say when a
figure cannot be read. Remind the student once, briefly, to check the
official mark scheme.`),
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
