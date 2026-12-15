/*
 * Rich-text rendering for assistant answers — highlight and coloured text.
 *
 * The house method (docs/agent/METHOD.md) asks the model to mark up answers
 * with five inline tags, so the structure of a solution is visible at a
 * glance:
 *
 *   <mark>…</mark>   yellow highlight — the phrase to keep (a definition,
 *                    a pivotal result, the sense-check verdict)
 *   <given>…</given> blue — a value the paper gives
 *   <want>…</want>   amber — the unknown being hunted
 *   <ans>…</ans>     green — a final value for a part
 *   <ms>…</ms>       violet — wording quoted from the official mark scheme
 *
 * CommonMark already parses these as inline HTML, so by the time a remark
 * transformer runs they sit in the tree as `html` nodes — which
 * react-markdown silently DROPS (it never renders raw HTML). This plugin
 * rescues them before that happens: it walks every parent's children,
 * finds an opening tag's html node, finds the matching closing html node
 * in the same parent, and wraps everything between into one node carrying
 * `data.hName`/`data.hProperties` — the standard mdast-to-hast escape
 * hatch, which turns it into a real <mark> or <span class="…"> element.
 * Content in between keeps its own parsing (bold, inline math, links), so
 * "<ans>**3.4 cm**</ans>" renders bold inside the green span.
 *
 * Failure is graceful by construction: an unclosed or unmatched tag is
 * left as html nodes, which the renderer drops — the student then sees the
 * plain text, never a literal "<given>". Only exact bare tags are
 * recognised ("<given>", not "<given class=…>"), and a "<" followed by
 * anything else (t < 0.5 s) is untouched prose.
 */

/** The five tags the reader renders, in teaching order. */
const RICH_TAGS = ['mark', 'given', 'want', 'ans', 'ms'] as const
type RichTag = (typeof RICH_TAGS)[number]

const OPEN_RE = /^<\s*(mark|given|want|ans|ms)\s*>$/
const CLOSE_RE = /^<\s*\/\s*(mark|given|want|ans|ms)\s*>$/

/** Structural mdast slice — enough of `unist` for the walk, nothing more. */
interface RichNode {
  type: string
  value?: unknown
  children?: RichNode[]
  data?: { hName?: unknown; hProperties?: unknown } | null
}

/** `html` node → which rich tag it opens/closes, if any. */
function richTag(node: RichNode): { kind: 'open' | 'close'; tag: RichTag } | null {
  if (node.type !== 'html' || typeof node.value !== 'string') return null
  const value = node.value.trim().toLowerCase()
  const open = OPEN_RE.exec(value)
  if (open) return { kind: 'open', tag: open[1] as RichTag }
  const close = CLOSE_RE.exec(value)
  if (close) return { kind: 'close', tag: close[1] as RichTag }
  return null
}

/** The wrapper node: <mark> stays a real <mark>, the rest become spans. */
function wrapNode(children: RichNode[], tag: RichTag): RichNode {
  const wrap: RichNode = {
    type: 'emphasis',
    children,
    data: {
      hName: tag === 'mark' ? 'mark' : 'span',
      hProperties: { className: ['r-assistant__hl', `r-assistant__hl--${tag}`] },
    },
  }
  return wrap
}

/**
 * Wrap every complete open…close pair inside ONE parent's children.
 * Runs bottom-up per parent: recursion below first, so nested pairs inside
 * a wrap are also handled when the walk revisits it.
 */
function transformChildren(parent: RichNode): void {
  const kids = parent.children
  if (!Array.isArray(kids)) return
  for (let i = 0; i < kids.length; i++) {
    const open = richTag(kids[i])
    if (!open || open.kind !== 'open') {
      // A closer with no opener at this level: drop the tag itself, so the
      // student never sees a literal "</ms>" either.
      if (open && open.kind === 'close') {
        kids.splice(i, 1)
        i -= 1
      }
      continue
    }
    let closeIndex = -1
    for (let j = i + 1; j < kids.length; j++) {
      const candidate = richTag(kids[j])
      if (candidate && candidate.kind === 'close' && candidate.tag === open.tag) {
        closeIndex = j
        break
      }
    }
    if (closeIndex === -1) {
      // A stray opener the model never closed: drop the tag itself — the
      // content after it stays, only the "<want>" vanishes.
      kids.splice(i, 1)
      i -= 1
      continue
    }
    const inner = kids.slice(i + 1, closeIndex)
    const wrap = wrapNode(inner.length > 0 ? inner : [{ type: 'text', value: '' }], open.tag)
    kids.splice(i, closeIndex - i + 1, wrap)
    // The wrap now sits at index i; the loop's next iteration continues
    // after it, so overlapping pairs resolve innermost-first.
  }
}

/**
 * The remark plugin: `remarkPlugins={[remarkMath, remarkGfm, remarkRichText]}`.
 * Pure tree surgery — no parse-time syntax, no state, safe to reuse.
 */
export function remarkRichText(): (tree: RichNode) => void {
  return (tree: RichNode) => {
    const walk = (node: RichNode): void => {
      transformChildren(node)
      if (Array.isArray(node.children)) {
        for (const child of node.children) walk(child)
      }
    }
    walk(tree)
  }
}

/** The tags this module renders (shared with the reveal stream gate). */
export const RICH_TEXT_TAGS: readonly string[] = RICH_TAGS
