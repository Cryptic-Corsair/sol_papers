/*
 * Geometry-aware PDF text joining — the layer that turns pdf.js text items
 * into readable page text for the assistant.
 *
 * The naive join (every item glued with a space) had two failures that fed
 * the models mush and made their answers fumble:
 *
 *   1. Ruled answer lines. The papers are drawn with dotted answer rules:
 *      more than half of a solved paper's characters were dots, so the
 *      context budget paid for noise ("…" now stands in for them).
 *   2. Letter-spaced and stacked layout. The handwritten working is set
 *      with wide letter spacing (every glyph its own item, real spaces as
 *      separate items) and maths is built from raised and lowered rows
 *      (powers, stacked fractions). Glued with spaces this reads as
 *      "T h e 8 3 m s" and "0 . 910 9 . 81" — a model cannot reliably tell
 *      0.910/9.81 from 0.910981.
 *
 * This module rebuilds the page from item geometry instead:
 *
 *   - items are clustered into visual LINES (a raised or lowered item
 *     within half its parent's height rides with its line);
 *   - raised/lowered runs pair up into stacked fractions "(top)/(bottom)";
 *   - unpaired raised items become powers "t^2", unpaired lowered ones
 *     subscripts "v_h";
 *   - a space item, or a horizontal gap beyond ~0.22 of the text height,
 *     becomes a space — letter spacing never does;
 *   - runs of 4+ dots collapse to one ellipsis "…";
 *   - lines join with newlines, so the model sees the paper's structure.
 *
 * Pure and unit-tested (tests/pdftext.test.ts); extract.ts feeds it the
 * raw pdf.js items of each page.
 */

/** The slice of a pdf.js text item this module needs. */
export interface PdfTextPiece {
  str: string
  x: number
  y: number
  w: number
  h: number
}

/** How close two items' baselines must be to share a line (× taller height). */
const LINE_TOLERANCE = 0.45
/** Baseline offset (units) above which an item counts as raised/lowered. */
const SHIFT_THRESHOLD = 2
/** A raised/lowered item must be smaller than its parent but not tiny:
 *  real powers and fraction rows sit at 0.5-0.9 of the line's dominant
 *  height. Below the floor it is just mixed-size text on one row (bold
 *  words beside a tall bullet glyph, small print under it) — never a
 *  script shift. */
const SHIFT_HEIGHT_MAX = 0.9
const SHIFT_HEIGHT_MIN = 0.5
/** Horizontal gap (× the text's own height) beyond which a space is inserted. */
const GAP_THRESHOLD = 0.15
/** x-overlap fraction for two runs to count as one stacked fraction. */
const FRACTION_OVERLAP = 0.4
/** x-gap (units) below which two neighbouring items form one run. */
const RUN_GAP = 2.5
/** Dot runs of this length or longer collapse to a single ellipsis. */
const DOT_RUN = 4
/** Items taller than this multiple of the page's median height are
 *  watermark/stamp lettering ("DRAFT exemplar" diagonals), not content. */
const WATERMARK_HEIGHT_RATIO = 3.5

interface OutPiece {
  str: string
  x: number
  w: number
  /** Piece height in PDF units (0 for space marks) — sizes the gap rule. */
  h?: number
  /** Force a space before this piece (a real space item sat here). */
  space?: boolean
}

/** Accept the raw pdf.js items (TextItem | TextMarkedContent) of one page. */
export function piecesFromItems(items: ReadonlyArray<unknown>): PdfTextPiece[] {
  const pieces: PdfTextPiece[] = []
  for (const raw of items) {
    if (typeof raw !== 'object' || raw === null) continue
    const it = raw as { str?: unknown; transform?: unknown; width?: unknown; height?: unknown }
    if (typeof it.str !== 'string' || it.str === '' || !Array.isArray(it.transform)) continue
    pieces.push({
      str: it.str,
      x: Number(it.transform[4]) || 0,
      y: Number(it.transform[5]) || 0,
      w: typeof it.width === 'number' ? it.width : 0,
      h: typeof it.height === 'number' ? it.height : 0,
    })
  }
  return pieces
}

/** One visual line, in reading order. */
interface Line {
  baseY: number
  /** Height of the tallest real-text piece so far (the line's body size). */
  anchorH: number
  pieces: PdfTextPiece[]
}

/**
 * Bullet and dash glyphs are drawn from huge decorative boxes (a "•" box
 * towers over its 12-unit row), so they never size or anchor a line —
 * only real text does. Without this the bullet's box inflates the row
 * tolerance and glues neighbouring small-print rows into one line.
 */
const BULLET_DASH = /^[•·‣◦▪○●◄►\-–—*]\s*$/u

function isBulletDash(piece: PdfTextPiece): boolean {
  return BULLET_DASH.test(piece.str)
}

/** Cluster pieces into visual lines, arrival order, superscripts riding along. */
function clusterLines(pieces: PdfTextPiece[]): Line[] {
  const lines: Line[] = []
  let current: Line | null = null
  for (const piece of pieces) {
    if (!current) {
      current = { baseY: piece.y, anchorH: isBulletDash(piece) ? 0 : piece.h, pieces: [piece] }
      lines.push(current)
      continue
    }
    // The line's reference height: its tallest real-text piece so far
    // (bullets and dashes excluded — their boxes are oversized).
    let refH = 0
    for (const p of current.pieces) if (!isBulletDash(p) && p.h > refH) refH = p.h
    const tolerance = LINE_TOLERANCE * Math.max(refH, piece.h, 1)
    if (Math.abs(piece.y - current.baseY) > tolerance) {
      current = { baseY: piece.y, anchorH: isBulletDash(piece) ? 0 : piece.h, pieces: [piece] }
      lines.push(current)
      continue
    }
    current.pieces.push(piece)
    // Taller real text re-anchors the line: its baseline becomes the
    // line's (a dotted rule arriving just above its answer text must not
    // drag the anchor down to itself).
    if (!isBulletDash(piece) && piece.h > current.anchorH) {
      current.baseY = piece.y
      current.anchorH = piece.h
    }
  }
  return lines
}

/** Merge horizontally-adjacent pieces of one row into runs ("9", ".", "81" → "9.81"). */
function runsOf(row: PdfTextPiece[]): OutPiece[] {
  const ordered = [...row].sort((a, b) => a.x - b.x)
  const runs: OutPiece[] = []
  let str = ''
  let x = 0
  let end = 0
  let h = 0
  for (const piece of ordered) {
    if (str === '') {
      str = piece.str
      x = piece.x
      end = piece.x + piece.w
      h = piece.h
      continue
    }
    const gap = piece.x - end
    if (gap <= RUN_GAP) {
      str += (gap > GAP_THRESHOLD * Math.max(h, piece.h, 1) ? ' ' : '') + piece.str
      h = Math.max(h, piece.h)
    } else {
      runs.push({ str, x, w: end - x, h })
      str = piece.str
      x = piece.x
      h = piece.h
    }
    end = Math.max(end, piece.x + piece.w)
  }
  if (str !== '') runs.push({ str, x, w: end - x, h })
  return runs
}

/** Render one visual line. */
function renderLine(line: Line): string {
  const { baseY } = line
  // The parent height for shift detection: the tallest real-text piece
  // sitting ON the line's own baseline — the body the scripts decorate.
  let parentH = 0
  for (const p of line.pieces) {
    if (Math.abs(p.y - baseY) <= SHIFT_THRESHOLD && !isBulletDash(p) && p.h > parentH) parentH = p.h
  }
  const refH = Math.max(parentH, 1)
  const main: PdfTextPiece[] = []
  const raised: PdfTextPiece[] = []
  const lowered: PdfTextPiece[] = []
  const out: OutPiece[] = []
  for (const piece of line.pieces) {
    if (piece.str.trim() === '') {
      // A real space item: an ordered marker that forces one space.
      out.push({ str: '', x: piece.x, w: piece.w, space: true })
      continue
    }
    const dy = piece.y - baseY
    const heightRatio = piece.h / Math.max(refH, 1)
    if (
      Math.abs(dy) > SHIFT_THRESHOLD &&
      heightRatio >= SHIFT_HEIGHT_MIN &&
      heightRatio <= SHIFT_HEIGHT_MAX
    ) {
      if (dy > 0) raised.push(piece)
      else lowered.push(piece)
    } else {
      main.push(piece)
    }
  }

  const raisedRuns = runsOf(raised)
  const loweredRuns = runsOf(lowered)
  const overlaps = (a: OutPiece, b: OutPiece): number => {
    const left = Math.max(a.x, b.x)
    const right = Math.min(a.x + a.w, b.x + b.w)
    return Math.max(0, right - left) / Math.max(1, Math.min(a.w, b.w))
  }
  const usedLowered = new Set<number>()
  for (const run of raisedRuns) {
    let best = -1
    let bestOverlap = 0
    loweredRuns.forEach((other, i) => {
      if (usedLowered.has(i)) return
      const overlap = overlaps(run, other)
      if (overlap >= FRACTION_OVERLAP && overlap > bestOverlap) {
        best = i
        bestOverlap = overlap
      }
    })
    if (best >= 0) {
      usedLowered.add(best)
      out.push({ str: `(${run.str})/(${loweredRuns[best].str})`, x: run.x, w: run.w, h: refH })
    } else {
      out.push({ str: `^${run.str}`, x: run.x, w: run.w, h: run.h })
    }
  }
  loweredRuns.forEach((run, i) => {
    if (!usedLowered.has(i)) out.push({ str: `_${run.str}`, x: run.x, w: run.w, h: run.h })
  })

  // Assemble in x order. Rows are separated by the clustering above (the
  // bullet-dash rule keeps neighbouring small-print rows apart), so within
  // one line x IS the reading order — and some generators emit items in
  // reverse or shuffled x order, where arrival order would weld words
  // together ("range)thehalf(using"). Shifted pieces (powers, fraction
  // composites, space marks) share the same x ordering.
  const ordered: OutPiece[] = main
    .map((p) => ({ str: p.str, x: p.x, w: p.w, h: p.h }) as OutPiece)
    .sort((a, b) => a.x - b.x)
  const shifted = [...out].sort((a, b) => a.x - b.x)
  for (const piece of shifted) {
    const at = ordered.findIndex((p) => p.x > piece.x)
    if (at === -1) ordered.push(piece)
    else ordered.splice(at, 0, piece)
  }

  let text = ''
  let prev: OutPiece | null = null
  for (const piece of ordered) {
    if (piece.space) {
      // A real space item on the paper: one space, never doubled.
      if (text !== '' && !text.endsWith(' ')) text += ' '
      prev = piece
      continue
    }
    if (prev) {
      const gap = piece.x - (prev.x + prev.w)
      const localH = Math.max(prev.h ?? 0, piece.h ?? 0, 1)
      const wide = gap > GAP_THRESHOLD * localH && !text.endsWith(' ')
      // Powers and subscripts hug their base ("t^2"); a wide gap still
      // separates them from whatever went before ("= (0.910)/(9.81)").
      text += (wide ? ' ' : '') + piece.str
    } else {
      text = piece.str
    }
    prev = piece
  }
  // Dot-leader rules become a single ellipsis — the model reads layout, not noise.
  return text.replace(new RegExp(`\\.{${DOT_RUN},}`, 'g'), '…').trim()
}

/** The page's text: visual lines joined with newlines. */
export function joinPageText(items: ReadonlyArray<unknown>): string {
  const pieces = piecesFromItems(items)
  // Watermarks and stamps ("DRAFT exemplar" set diagonally at ten times
  // body height) overlap real text in x and y, so clustering glues their
  // words into neighbours. Real content never reaches several times the
  // page's median text height, so anything beyond this ratio is dropped.
  const heights = pieces.filter((p) => p.h > 0 && p.str.trim() !== '').map((p) => p.h).sort((a, b) => a - b)
  const median = heights.length > 0 ? heights[Math.floor(heights.length / 2)] : 0
  const content = median > 0 ? pieces.filter((p) => p.h <= WATERMARK_HEIGHT_RATIO * median) : pieces
  const lines = clusterLines(content)
  return lines
    .map(renderLine)
    .filter((line) => line.length > 0)
    .join('\n')
}
