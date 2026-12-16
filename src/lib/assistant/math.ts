/*
 * Math delimiter normalisation for assistant answers.
 *
 * remark-math — the plugin that turns mathematics into KaTeX — understands
 * only $...$ and $$...$$. Models nevertheless love LaTeX's native \[ ... \]
 * and \( ... \) delimiters, and CommonMark then eats the backslashes: the
 * student sees literal brackets around raw LaTeX ("[ 9.81\ \frac{\text{m}}
 * {\text{s}^{2}} ... ]" or "((1\ \text{m}=100\ \text{cm}))") instead of a
 * typeset equation. That is unreadable and it makes a correct answer look
 * broken.
 *
 * So every answer is normalised to dollar delimiters BEFORE it reaches the
 * markdown parser:
 *
 *   \[ ... \]   ->  $$ ... $$   (display working, on its own block)
 *   \( ... \)   ->  $ ... $     (inline symbols and units)
 *
 * and the already-mangled forms — a bracket or parenthesis pair whose
 * content carries LaTeX commands, left behind in older saved conversations
 * — are repaired the same way. The repair only ever touches text OUTSIDE a
 * real math span, so a parenthesis inside a display equation (a unit, a
 * function argument) is never mistaken for a lost delimiter. Fenced code
 * blocks are left untouched, and a markdown link is never mistaken for
 * mathematics.
 *
 * The function is pure and idempotent: running it twice changes nothing the
 * second time, so it is safe at every layer (history, stream, final render).
 */

/** Split on fenced code blocks; transform only the parts outside them. */
function mapOutsideFences(text: string, transform: (s: string) => string): string {
  const parts = text.split(/(```[\s\S]*?(?:```|$))/g)
  return parts.map((part, index) => (index % 2 === 0 ? transform(part) : part)).join('')
}

/**
 * Split a segment into math spans ($…$, $$…$$) and the prose between them;
 * transform only the prose. A parenthesis or bracket inside a math span is
 * part of the equation, never a lost delimiter.
 */
function mapOutsideMath(segment: string, transform: (s: string) => string): string {
  let out = ''
  let prose = ''
  let math: 'none' | 'dollar' | 'display' = 'none'
  let i = 0
  while (i < segment.length) {
    const c = segment[i]
    if (c === '\\' && math === 'none') {
      prose += segment.slice(i, i + 2)
      i += 2
      continue
    }
    if (c === '$') {
      const dbl = segment[i + 1] === '$'
      if (math === 'none') {
        out += transform(prose)
        prose = ''
        math = dbl ? 'display' : 'dollar'
      } else if (math === 'dollar' && !dbl) {
        math = 'none'
      } else if (math === 'display' && dbl) {
        math = 'none'
      }
      out += segment.slice(i, i + (dbl ? 2 : 1))
      i += dbl ? 2 : 1
      continue
    }
    if (math === 'none') prose += c
    else out += c
    i += 1
  }
  return out + transform(prose)
}

/** A LaTeX command (\frac, \times, \text, \, …) — the sign that a bracket
 *  group is mathematics whose delimiters were eaten, not prose. */
const LATEX_COMMAND = /\\[a-zA-Z]{2,}/

/**
 * Reshape display math into FLOW form: the opening $$ and the closing $$
 * each on their own line.
 *
 * remark-math parses a $$…$$ pair that shares its line with the content
 * (or that spans a newline inside a paragraph) as TEXT math — inline — and
 * a multi-line one (an aligned rearrangement, the house method's core
 * shape) comes out mangled: KaTeX receives a body with the alignment
 * markers outside their environment and the whole rest of the answer is
 * swallowed into one broken span. The flow form parses as a real display
 * block and renders centered, the way "displayed equation" is meant.
 *
 * Every $$ span that either starts a line or spans lines is reshaped —
 * that is exactly the block shape the house method writes. A $$…$$ kept
 * strictly mid-sentence stays inline (it renders fine there). Idempotent:
 * an already-flow block is re-emitted unchanged.
 */
function flowMathBlocks(text: string): string {
  let out = ''
  let i = 0
  while (i < text.length) {
    const c = text[i]
    // An escaped dollar or any backslash command is never a fence: pass
    // both characters through untouched.
    if (c === '\\') {
      out += text.slice(i, i + 2)
      i += 2
      continue
    }
    if (c === '$' && text[i + 1] === '$') {
      const close = text.indexOf('$$', i + 2)
      if (close === -1) {
        // Unclosed opener (a stream mid-answer): leave the rest untouched.
        out += text.slice(i)
        break
      }
      const content = text.slice(i + 2, close)
      const atLineStart = i === 0 || text[i - 1] === '\n'
      if (content.includes('\n') || atLineStart) {
        const body = content.trim()
        out += body ? `$$\n${body}\n$$` : '$$$$'
        // A display block ends its line — trailing text moves below it.
        const after = text[close + 2]
        if (after !== undefined && after !== '\n' && after !== '\r') out += '\n'
        i = close + 2
        continue
      }
      // Mid-sentence single-line math stays inline, verbatim.
      out += text.slice(i, close + 2)
      i = close + 2
      continue
    }
    out += c
    i += 1
  }
  return out
}

/**
 * Normalize every math delimiter the model might emit to the dollar form
 * remark-math and KaTeX actually render.
 */
export function normalizeMath(text: string): string {
  if (!text) return text
  return mapOutsideFences(text, (segment) => {
    let out = segment

    // Display math first: an inline \(...\) inside a \[...\] body must not
    // become $...$ nested inside $$...$$ (KaTeX refuses that).
    out = out.replace(/\\\[\s*([\s\S]*?)\s*\\\]/g, (match, body: string) => {
      const trimmed = body.trim()
      if (!trimmed) return match
      return `\n$$\n${trimmed}\n$$\n`
    })

    // Inline math.
    out = out.replace(/\\\(\s*([\s\S]*?)\s*\\\)/g, (match, body: string) => {
      const trimmed = body.trim()
      if (!trimmed) return match
      return `$${trimmed}$`
    })

    // The mangled legacy forms: "[ … ]" or "( … )" whose content carries a
    // LaTeX command. Markdown had already eaten the backslashes by the time
    // such an answer was saved, so the brackets are all that is left to
    // recognise. Only prose is repaired (mapOutsideMath keeps real math
    // spans intact); a markdown link's "]" is followed by "(", so links are
    // excluded by the lookahead.
    out = mapOutsideMath(out, (prose) => {
      let fixed = prose.replace(/\[([^\[\]\n]{0,600}?)\](?!\()/g, (match, body: string) => {
        const trimmed = body.trim()
        if (!trimmed || !LATEX_COMMAND.test(trimmed)) return match
        return `\n$$\n${trimmed}\n$$\n`
      })
      fixed = fixed.replace(/\(([^()\n]{0,600}?)\)/g, (match, body: string) => {
        const trimmed = body.trim()
        if (!trimmed || !LATEX_COMMAND.test(trimmed)) return match
        return `$${trimmed}$`
      })
      return fixed
    })

    // Display math is reshaped into flow blocks LAST, so every earlier
    // pass's $$ output — and the model's own one-line $$…$$ display
    // equations — reaches the parser in the form it renders as a real
    // display block rather than inline text math.
    out = flowMathBlocks(out)

    return out
  })
}
