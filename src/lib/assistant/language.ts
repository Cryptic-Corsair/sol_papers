/*
 * The one-language guard — the mechanical half of the language rule.
 *
 * The house rule (docs/agent/GUARDRAILS.md rule f) says an answer is ONE
 * language from its first word to its final period: the student's. Models
 * — Qwen most visibly, others under long context or provider load —
 * sometimes drift at the very END of an otherwise-English answer into a
 * closing sentence or two of Spanish ("Espero que esto ayude.",
 * "¿Alguna otra duda?"). The prompt layer forbids the drift; this module
 * is the safety net that catches whatever slips past it, so no reader
 * ever sees a broken-looking tail.
 *
 * Two pieces live here, both pure and unit-tested:
 *
 * - stripForeignTail(text)  removes a trailing run of drifted foreign
 *                           sentences from an otherwise-English answer.
 *                           Conservative by design: it only acts when the
 *                           BODY reads as English and the TAIL reads as
 *                           foreign, and it never touches an answer that
 *                           is foreign throughout (the student may simply
 *                           be working in that language).
 * - TailHoldback            a small streaming buffer the route runs the
 *                           answer's last characters through, so the strip
 *                           can see the tail BEFORE it is emitted — the
 *                           cleanup stays invisible and the stream live.
 */

/** Characters received but not yet emitted, kept back for the end-of-stream cleanup. */
export const TAIL_GUARD_HOLDBACK = 900

/**
 * Phrases that mark a sentence as drifted Spanish closing chatter on their
 * own — the register models reach for when they drift. None of them occur
 * in English physics writing, so a single hit is already a signal.
 * Accent-insensitive so a dehydrated model output still matches.
 */
const STRONG_PHRASES: readonly RegExp[] = [
  /espero que/i,
  /no dudes/i,
  /si tienes/i,
  /si necesitas/i,
  /cualquier cosa/i,
  /avi[sz]ame/i,
  /dejam?e saber/i,
  /buena suerte/i,
  /que tengas/i,
  /hasta luego/i,
  /gracias por/i,
  /por supuesto/i,
  /claro que/i,
  /con gusto/i,
  /te sirva/i,
  /te ayude/i,
  /te sea de ayuda/i,
  /esta explicaci[oó]n/i,
  /alguna otra (pregunta|duda)/i,
  /puedo ayudarte/i,
  /ayudarte/i,
  /estoy aqu[ií] para/i,
  /me avisas/i,
  /cuanto quieras/i,
  /m[aá]ndame/i,
  /suerte en (tu|el|la|los|las)/i,
  /saludos/i,
  /cuenta conmigo/i,
]

/** Softer phrases that only signal drift with an accent to corroborate. */
const WEAK_PHRASES: readonly RegExp[] = [
  /nos vemos/i,
  /tu pregunta/i,
  /tus estudios/i,
  /tu examen/i,
]

/** Inverted marks and Spanish-style accents — near-absent from English physics writing. */
const ACCENTS = /[áàâäéèêëíìîïóòôöúùûüñç]/i

/** A segment is foreign when it scores at least this many signals. */
const SEGMENT_THRESHOLD = 2

interface Segment {
  text: string
}

/**
 * Split text into sentence-ish segments: a sentence ends at [.!?…] followed
 * by whitespace (decimals like 0.0946 never split — that period is not
 * followed by a space) or at a newline. Markdown structure lines (tables,
 * dividers, tags) survive as their own segments and simply score low.
 */
function segmentize(text: string): Segment[] {
  const segments: Segment[] = []
  let start = 0
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (c === '\n') {
      if (i > start) segments.push({ text: text.slice(start, i) })
      segments.push({ text: '\n' })
      start = i + 1
      continue
    }
    if (c === '.' || c === '!' || c === '?' || c === '…') {
      const next = text[i + 1]
      if (next === undefined || /\s/.test(next)) {
        // The next non-space character must not be a digit (0.0154, 9.2 …).
        let k = i + 1
        while (k < text.length && /\s/.test(text[k])) k++
        if (k < text.length && /\d/.test(text[k])) continue
        const end = i + 1
        if (end > start) segments.push({ text: text.slice(start, end) })
        start = end
      }
    }
  }
  if (start < text.length) segments.push({ text: text.slice(start) })
  return segments
}

/** Signals that a segment reads as drifted foreign closing chatter. */
function foreignSignals(segment: string): number {
  let signals = 0
  if (/[¿¡]/.test(segment)) signals += 2
  for (const phrase of STRONG_PHRASES) {
    if (phrase.test(segment)) {
      signals += 2
      break
    }
  }
  if (signals >= SEGMENT_THRESHOLD) return signals
  let weak = 0
  for (const phrase of WEAK_PHRASES) if (phrase.test(segment)) weak++
  if (weak >= 2) signals += 2
  else if (weak >= 1 && ACCENTS.test(segment)) signals += 2
  const accents = (segment.match(new RegExp(ACCENTS.source, 'gi')) ?? []).length
  if (accents >= 4 && segment.trim().length >= 10) signals += 2
  return signals
}

/**
 * The span at the end of the answer that the guard inspects. Deliberately
 * small: the drift the models produce is closing chatter — a sentence or
 * three — never half an answer.
 */
const TAIL_WINDOW = 600

/**
 * Remove a trailing run of drifted foreign sentences from an otherwise-
 * English answer. Returns the text unchanged when:
 * - there is no foreign run at the tail;
 * - the answer carries foreign material through its body too (the student
 *   may simply be working in that language — never strip those);
 * - the cut would leave a stub (under 120 chars, or under 40% of the
 *   original) — an answer that is mostly drift is a different failure,
 *   and silently gutting it is worse than leaving it.
 */
export function stripForeignTail(text: string): string {
  if (text.length < 40) return text

  const cutIndex = Math.max(0, text.length - TAIL_WINDOW)
  const body = text.slice(0, cutIndex)
  const tail = text.slice(cutIndex)

  // The body's accent/phrase load decides whether this answer is genuinely
  // foreign (the student's language) or English with a drifted tail.
  let bodySignals = (body.match(new RegExp(ACCENTS.source, 'gi')) ?? []).length
  for (const phrase of STRONG_PHRASES) {
    const matches = body.match(new RegExp(phrase.source, 'gi'))
    if (matches) bodySignals += matches.length
  }
  if (bodySignals >= 5) return text // foreign throughout — leave it alone

  const segments = segmentize(tail)
  let end = segments.length
  while (end > 0 && segments[end - 1].text.trim() === '') end--
  if (end === 0) return text

  // Phase A — trailing glue: short segments at the very end that carry no
  // signals ("Solo dime.", "Bye.") travel with the drift that sits before
  // them. Absorption never reaches past the last foreign segment, so real
  // content is never consumed here.
  while (end > 0) {
    const segment = segments[end - 1]
    if (segment.text.trim() === '') {
      end--
      continue
    }
    if (foreignSignals(segment.text) < SEGMENT_THRESHOLD && segment.text.trim().length <= 80) {
      end--
      continue
    }
    break
  }
  if (end === 0) return text

  // Phase B — the drift run: walk backwards over foreign segments (blank
  // glue between them rides along) until the first non-foreign segment.
  // Every substantive segment in the run must itself read foreign — short
  // English lines (working rows, marks tables) stop the walk, never vanish.
  let start = end
  while (start > 0) {
    const segment = segments[start - 1]
    if (segment.text.trim() === '') {
      start--
      continue
    }
    if (foreignSignals(segment.text) >= SEGMENT_THRESHOLD) {
      start--
      continue
    }
    break
  }
  if (start >= end) return text

  // Char offset where the foreign run begins.
  let removeAt = cutIndex
  for (let i = 0; i < start; i++) removeAt += segments[i].text.length

  const cleaned = text.slice(0, removeAt).replace(/\s+$/, '')
  const keptRatio = cleaned.length / text.length
  if (cleaned.length < 120 || keptRatio < 0.4) return text

  // A cut can strand a dangling markdown divider as the last line — drop a
  // trailing '---' rule together with the blank line above it, so the
  // answer ends on content, not on an orphaned rule.
  return cleaned.replace(/\s*(?:-{3,}|\*{3,})\s*$/, '')
}

/**
 * The streaming half of the guard. The route pushes every text delta
 * through this buffer; it emits everything except the last `holdback`
 * characters immediately (the stream stays live) and holds the tail back
 * so `end()` can run the cleanup on it before the final flush.
 */
export class TailHoldback {
  private pending = ''

  constructor(
    private readonly sink: (chunk: string) => void,
    private readonly holdback: number = TAIL_GUARD_HOLDBACK,
  ) {}

  /** Queue a delta; emit whatever now sits further back than the holdback. */
  push(text: string): void {
    if (!text) return
    this.pending += text
    const flushable = this.pending.length - this.holdback
    if (flushable > 0) {
      this.sink(this.pending.slice(0, flushable))
      this.pending = this.pending.slice(flushable)
    }
  }

  /**
   * The stream is finished: clean the held-back tail and return it for the
   * final emit. The buffer is drained either way.
   */
  end(): string {
    const cleaned = stripForeignTail(this.pending)
    this.pending = ''
    return cleaned
  }

  /** Drop everything held back (the length-limit path discards the tail). */
  drop(): void {
    this.pending = ''
  }

  /** Characters currently held back. */
  get size(): number {
    return this.pending.length
  }
}
