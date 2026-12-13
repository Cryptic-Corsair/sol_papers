/*
 * Core data model for on-paper ink.
 *
 * Every finished mark is a Stroke: a short array of sampled points plus the
 * tool settings that produced it. Strokes are VECTOR data (not pixels), which
 * is what makes undo/redo, the eraser, selection and persistence all cheap
 * and exact — a raster layer could not survive a zoom change or an erase
 * without quality loss.
 *
 * Coordinates live in normalized page space: one unit equals the width of a
 * page, x grows right, y grows down from the page top (so x is roughly [0,1]
 * and y roughly [0,aspect]). Rendering multiplies by the current page width
 * in CSS pixels. Because the space is relative to the page — not to the PDF's
 * internal units, the zoom level or the viewport — ink drawn on the blank
 * question paper lands pixel-identically on the solved sheet (the two
 * documents share page geometry) and survives every zoom change.
 *
 * Stroke kinds:
 * - 'pen' / 'highlighter' — freehand ink; pts is the sampled point stream
 *   ([x, y, pressure] per sample).
 * - 'shape' — a crisp geometric primitive (ruler line, vector arrow, X-Y
 *   axes …) drawn between two points; pts = [start, end]. `shape` names the
 *   primitive, `dashed`/`fill` the style.
 * - 'text' — a typed note; pts = [anchor] (top-left of the first line),
 *   `text` holds the string and `fontSize` the page-width-relative size.
 */

/** Freehand ink tools. */
export type InkTool = 'pen' | 'highlighter'

/** Shape primitives the shapes drawer offers (physics-first set). */
export type ShapeKind =
  | 'line'
  | 'arrow'
  | 'doubleArrow'
  | 'rect'
  | 'ellipse'
  | 'triangle'
  | 'rightTriangle'
  | 'axes'
  | 'star'
  | 'diamond'

export type ShapeStyle = 'solid' | 'dashed'

/** Whether a shape drag with Shift held constrains to a perfect square (or circle). */
export function shapeIsSquareable(kind: ShapeKind): boolean {
  return kind === 'rect' || kind === 'ellipse' || kind === 'triangle' || kind === 'rightTriangle' || kind === 'star' || kind === 'diamond'
}

/**
 * Everything the toolbar can select. 'select' is kept only so prefs saved
 * by an older build still load; it maps onto 'lasso' at read time.
 * 'hand' is the grab-and-pan tool: every pointer type drags the paper.
 */
export type ToolId = InkTool | 'pen2' | 'eraser' | 'lasso' | 'shapes' | 'text' | 'select' | 'hand'

/**
 * Which hardware may draw.
 * - 'any': finger, stylus and mouse all draw (two-finger touch = pan/zoom).
 *   Large-contact touches (palms) are always ignored.
 * - 'stylus': only the stylus and the mouse draw; a finger scrolls and pans
 *   (palm rejection — resting a hand on the screen never leaves a mark).
 */
export type InputMode = 'any' | 'stylus'

/** One finished mark, ready to render and persist. */
export interface Stroke {
  id: string
  /** 1-based page number the stroke belongs to. */
  page: number
  tool: InkTool | 'shape' | 'text'
  /** Hex color. */
  color: string
  /** Base diameter in page-width units (pen nib / shape line weight). */
  size: number
  /**
   * Whether perfect-freehand should synthesize pressure from velocity. Real
   * stylus pressure reads as `pressure > 0` in the pointer stream; finger and
   * mouse events carry a constant value, so they get velocity-based pressure.
   * Stored per stroke so a re-render reproduces the exact same outline.
   * (Freehand strokes only.)
   */
  sim: boolean
  /** Flat [x, y, pressure] samples in page space, values rounded to 4 dp. */
  pts: number[][]
  /** Padded bounds [x0, y0, x1, y1] in page space (precomputed hit box). */
  bbox: [number, number, number, number]
  /** tool === 'shape': which primitive, and its line style. */
  shape?: ShapeKind
  dashed?: boolean
  fill?: boolean
  /** tool === 'text': the note body and its page-width-relative font size. */
  text?: string
  fontSize?: number
}

/** The persisted record for one paper's ink. */
export interface PaperInk {
  /** Paper href — the stable key across sessions. */
  id: string
  /** Human label, e.g. 'WPH11/01 · October 2023'. */
  label: string
  updatedAt: number
  /** Page number (as string, an IndexedDB-friendly key) → strokes. */
  pages: Record<string, Stroke[]>
}

/** Tool settings the session keeps between visits. */
export interface InkPrefs {
  tool: ToolId
  /** Pen 1 — the primary ink. */
  penColor: string
  penSize: number
  /** Pen 2 — a second favourite nib (its own color and weight). */
  pen2Color: string
  pen2Size: number
  hlColor: string
  hlSize: number
  inputMode: InputMode
  /** Shapes: which primitive, its color, line style, weight, fill and snap. */
  shape: ShapeKind
  shapeColor: string
  shapeStyle: ShapeStyle
  shapeSize: number
  shapeFill: boolean
  /** Snap line/arrow drags to 15° angles when the drag lands close to one. */
  shapeSnap: boolean
  /** Text notes: page-width-relative font size. */
  textSize: number
  /** Eraser: whole-stroke sweep ('stroke') or a fine tip ('precision'). */
  eraserMode: 'stroke' | 'precision'
}

/* ------------------------------------------------------------------ palettes */

export const PEN_COLORS = [
  '#1f1d1a', // ink black
  '#1d4ed8', // blue
  '#dc2626', // red (corrections)
  '#0f766e', // teal
  '#ea580c', // orange
  '#7c3aed', // purple
] as const

export const HL_COLORS = [
  '#ffd83d', // yellow
  '#7ef0a2', // green
  '#7fc7ff', // blue
  '#ff9ecb', // pink
  '#fdba74', // orange
] as const

export const PEN_SIZES = [0.0035, 0.005, 0.008] as const
export const HL_SIZES = [0.028, 0.042, 0.058] as const
/** Shape line weights (thin / medium / thick, page-width units). */
export const SHAPE_SIZES = [0.003, 0.005, 0.008] as const
export const TEXT_SIZES = [0.014, 0.02, 0.028] as const
/** Eraser hit radius in page-width units (stroke mode / precision mode). */
export const ERASER_RADIUS = 0.016
export const ERASER_RADIUS_FINE = 0.007
/** How many papers' ink to keep on the device (LRU). */
export const KEEP_PAPERS = 3

/**
 * Zoom steps (relative to fit width). 1 = the page exactly fills the pane
 * width; 0.7 = the spacious 70% default on tablets and larger screens.
 */
export const ZOOM_STEPS = [0.55, 0.7, 0.85, 1, 1.2, 1.45, 1.75, 2.1, 2.5] as const
/** Fit width — the default on phones, where the page must fill the pane. */
export const FIT_ZOOM_INDEX = 3
/** The 70% step — the default on tablets (landscape) and desktops. */
export const TABLET_DEFAULT_ZOOM_INDEX = 1

/**
 * The zoom a reader opens with before the user ever picks one: 70% on
 * tablets and larger screens, fit width on phones. Once the user changes
 * zoom in settings the choice persists everywhere.
 */
export function defaultZoomIndex(): number {
  if (typeof window === 'undefined') return TABLET_DEFAULT_ZOOM_INDEX
  return window.innerWidth >= 768 ? TABLET_DEFAULT_ZOOM_INDEX : FIT_ZOOM_INDEX
}

/** All shape kinds in drawer order (physics-first, like the reference). */
export const SHAPE_KINDS: Array<{ kind: ShapeKind; label: string }> = [
  { kind: 'line', label: 'Line' },
  { kind: 'arrow', label: 'Arrow' },
  { kind: 'doubleArrow', label: 'Double arrow' },
  { kind: 'rect', label: 'Rectangle' },
  { kind: 'ellipse', label: 'Circle' },
  { kind: 'triangle', label: 'Triangle' },
  { kind: 'rightTriangle', label: 'Right triangle' },
  { kind: 'axes', label: 'X-Y axes' },
  { kind: 'star', label: 'Star' },
  { kind: 'diamond', label: 'Diamond' },
]

const SHAPES = new Set(SHAPE_KINDS.map((s) => s.kind))

/** Narrow an unknown value to a ShapeKind ('rect' fallback). */
export function asShapeKind(v: unknown): ShapeKind {
  return typeof v === 'string' && SHAPES.has(v as ShapeKind) ? (v as ShapeKind) : 'rect'
}

/* ------------------------------------------------------- reader preferences */

/** Look-and-feel of the reader itself (separate from tool prefs). */
export type ReaderTheme = 'dune' | 'strata' | 'plum' | 'nocturne'

export interface ReaderPrefs {
  /** Reader chrome theme — the paper itself always stays white. */
  theme: ReaderTheme
  /** 'continuous' scrolls all pages; 'single' shows one page at a time. */
  pageDisplay: 'continuous' | 'single'
  /**
   * Zoom level, an index into the reader's zoom steps. Fixed at the default
   * (fit width) until the user deliberately picks one in the zoom menu —
   * pinch and wheel gestures stay off until "zoom gestures" is enabled.
   */
  zoomIndex: number
  /** Allow pinch and (Ctrl+)wheel zoom gestures on the paper. */
  zoomGestures: boolean
}

export const READER_PREFS_KEY = 'sp-reader-prefs'

export function loadReaderPrefs(): ReaderPrefs {
  // Zoom is FIXED at the responsive default until the user deliberately
  // picks a level in settings — 70% on tablets and bigger screens, fit
  // width on phones. A saved choice always wins afterwards.
  const fallback: ReaderPrefs = {
    theme: 'strata',
    pageDisplay: 'continuous',
    zoomIndex: defaultZoomIndex(),
    zoomGestures: false,
  }
  try {
    const raw = window.localStorage.getItem(READER_PREFS_KEY)
    if (!raw) return fallback
    const p = JSON.parse(raw) as Partial<ReaderPrefs>
    const savedTheme = p.theme as string | undefined
    const legacyThemeMap: Record<string, ReaderTheme> = {
      light: 'strata',
      system: 'strata',
      dark: 'nocturne',
      graphite: 'nocturne',
      midnight: 'nocturne',
      ocean: 'nocturne',
      mono: 'nocturne',
    }
    const theme: ReaderTheme =
      savedTheme === 'dune' || savedTheme === 'strata' || savedTheme === 'plum' || savedTheme === 'nocturne'
        ? savedTheme
        : legacyThemeMap[savedTheme ?? ''] ?? fallback.theme
    return {
      theme,
      pageDisplay: p.pageDisplay === 'single' ? 'single' : 'continuous',
      // A saved index from an older build must land inside the step table.
      zoomIndex: Number.isInteger(p.zoomIndex) && (p.zoomIndex as number) >= 0 && (p.zoomIndex as number) <= 8
        ? (p.zoomIndex as number)
        : fallback.zoomIndex,
      // Older builds called this "zoom on scroll"; the behaviour merged into
      // the zoom-gestures switch.
      zoomGestures: p.zoomGestures === true || (p as { zoomOnScroll?: boolean }).zoomOnScroll === true,
    }
  } catch {
    return fallback
  }
}

export function saveReaderPrefs(prefs: ReaderPrefs): void {
  try {
    window.localStorage.setItem(READER_PREFS_KEY, JSON.stringify(prefs))
  } catch {
    /* preferences are best-effort */
  }
}
