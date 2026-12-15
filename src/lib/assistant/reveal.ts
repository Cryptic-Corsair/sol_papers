/*
 * Reveal helpers for the streaming assistant answer.
 *
 * Both functions here are pure string utilities so they can be unit-tested
 * in isolation; AssistantPane only wires them into its rAF paint loop.
 *
 * - safeReveal decides HOW MUCH of the network's text may be shown when
 *   the typewriter has reached character n: never half of a math span.
 * - splitStableTail decides how that text is RENDERED while it streams:
 *   everything up to the latest safe block boundary is a "stable" prefix
 *   that React can keep untouched (memoised by its identical string), and
 *   only the small tail after it is re-parsed each frame. Re-parsing the
 *   whole growing document — remark, rehype and every KaTeX span — tens
 *   of times a second was the main-thread churn that made paper scrolling
 *   stutter while the pane was open.
 */

/**
 * The text that may be shown when the model has produced `n` characters.
 * A stream cut mid-equation would render a flash of red KaTeX errors, and a
 * stream cut mid-tag would flash a literal "<ans" or "<given" at the
 * student — so the reveal stops at the last complete span: an unclosed
 * $$…$$, $…$, \[…\] or \(…\) region stays hidden until its closing
 * delimiter arrives (the bracket forms are normalised to dollars at render
 * time, but they must be tracked here too or half a bracket span would
 * flash as raw text), and an unclosed rich-text tag (<mark>, <given>,
 * <want>, <ans>, <ms> — see rich.ts) is held back the same way. Only the
 * five exact tags are tracked, so a comparison in prose ("t < 0.5 s") is
 * never mistaken for one. A pathological unclosed span cannot wedge the
 * stream forever (long stale spans are shown raw rather than hiding half
 * an answer).
 */
const RICH_TAG_RE = /^<\/?(?:mark|given|want|ans|ms)>/i

export function safeReveal(text: string, n: number): string {
  const lim = Math.min(n, text.length)
  let i = 0
  let open = -1
  let kind: 'none' | 'dollar' | 'display' | 'bracket' | 'paren' = 'none'
  let richOpen = -1
  let richTag: string | null = null
  while (i < lim) {
    const c = text[i]
    if (c === '\\') {
      const next = text[i + 1]
      if (next === '[' && kind === 'none') {
        open = i
        kind = 'bracket'
      } else if (next === ']' && kind === 'bracket') {
        open = -1
        kind = 'none'
      } else if (next === '(' && kind === 'none') {
        open = i
        kind = 'paren'
      } else if (next === ')' && kind === 'paren') {
        open = -1
        kind = 'none'
      }
      i += 2
      continue
    }
    if (c === '$' && kind !== 'bracket' && kind !== 'paren') {
      if (text[i + 1] === '$') {
        if (kind === 'none') {
          open = i
          kind = 'display'
        } else if (kind === 'display') {
          open = -1
          kind = 'none'
        }
        i += 2
        continue
      }
      if (kind === 'none') {
        open = i
        kind = 'dollar'
      } else if (kind === 'dollar') {
        open = -1
        kind = 'none'
      }
      i += 1
      continue
    }
    if (c === '<' && kind === 'none') {
      const match = RICH_TAG_RE.exec(text.slice(i, i + 8))
      if (match) {
        const token = match[0]
        const closing = token.startsWith('</')
        const name = token.replace(/^<\/?|>$/g, '').toLowerCase()
        if (!closing && richOpen === -1) {
          richOpen = i
          richTag = name
        } else if (closing && richOpen !== -1 && name === richTag) {
          richOpen = -1
          richTag = null
        }
        i += token.length
        continue
      }
    }
    i += 1
  }
  const cut = Math.min(open === -1 ? Infinity : open, richOpen === -1 ? Infinity : richOpen)
  if (!Number.isFinite(cut)) return text.slice(0, lim)
  if (lim - cut > 600) return text.slice(0, lim)
  return text.slice(0, cut)
}

/**
 * A line that CONTINUES a construct across a blank line: list items in a
 * loose list (blank line between items keeps one list — splitting there
 * would restart the numbering), blockquotes, and indented continuations
 * or code blocks. A boundary followed by such a line is not safe.
 */
const CONTINUES_BLOCK = /^\s*(?:[-*+]\s|\d+[.)]\s|>\s?)/
const CONTINUES_INDENT = /^(?:\s{4}|\t)\S?/

/**
 * Split the revealed text into a stable prefix and a live tail at the
 * LATEST safe block boundary. "Safe" means a blank line that:
 * - sits outside a fenced code block (``` toggles),
 * - sits outside an open math span ($…$ and $$…$$ are tracked across
 *   lines, so display environments with blank lines inside are left
 *   whole),
 * - and is followed by a line that starts a fresh block rather than
 *   continuing one (list item, quote, indented code / continuation).
 *
 * At such a boundary markdown composes trivially: rendering `stable` and
 * `tail` as two sibling blocks renders exactly like rendering the whole
 * text at once, so the seam is invisible and the final single-document
 * render lands without a jump. Without a safe boundary the whole text is
 * the tail (exactly the old behaviour).
 */
export function splitStableTail(text: string): { stable: string; tail: string } {
  const lines = text.split('\n')
  /** 0 = outside math, 1 = inside $…$, 2 = inside $$…$$, 3 = \[…\], 4 = \(…\) (carries across lines). */
  let math: 0 | 1 | 2 | 3 | 4 = 0
  let fence = false
  /** Char index where the best boundary's next block starts (−1 = none). */
  let best = -1
  /** Char offset of the current line's first character. */
  let offset = 0

  for (let li = 0; li < lines.length; li++) {
    const line = lines[li]
    if (fence) {
      if (/^\s{0,3}```/.test(line)) fence = false
    } else if (/^\s{0,3}```/.test(line)) {
      fence = true
    } else {
      let j = 0
      while (j < line.length) {
        const c = line[j]
        if (c === '\\') {
          const next = line[j + 1]
          if (next === '[' && math === 0) math = 3
          else if (next === ']' && math === 3) math = 0
          else if (next === '(' && math === 0) math = 4
          else if (next === ')' && math === 4) math = 0
          j += 2
          continue
        }
        if (c === '$' && math !== 3 && math !== 4) {
          const dbl = line[j + 1] === '$'
          if (math === 0) math = dbl ? 2 : 1
          else if (math === 1) math = dbl ? 2 : 0
          else if (dbl) math = 0
          j += dbl ? 2 : 1
          continue
        }
        j += 1
      }
    }

    // Boundary candidate: this line ends, the next line is blank, we are
    // outside every construct, and the next NON-blank line starts a fresh
    // block. The split point is that non-blank line's start, so the blank
    // separator stays with the stable prefix.
    const next = lines[li + 1]
    if (next !== undefined && next === '' && !fence && math === 0) {
      let k = li + 1
      while (k < lines.length && lines[k] === '') k += 1
      const after = k < lines.length ? lines[k] : ''
      if (after !== '' && !CONTINUES_BLOCK.test(after) && !CONTINUES_INDENT.test(after)) {
        // Start of line k = offset + (this line + newlines up to k).
        let start = offset + line.length + 1
        for (let b = li + 1; b < k; b++) start += lines[b].length + 1
        best = start
      }
    }
    offset += line.length + 1
  }

  if (best <= 0 || best >= text.length) return { stable: '', tail: text }
  return { stable: text.slice(0, best), tail: text.slice(best) }
}
