/*
 * Ink rendering on 2D canvas, on top of perfect-freehand.
 *
 * perfect-freehand (MIT, steveruizok — the engine behind tldraw/Excalidraw
 * ink) turns a point stream into a pressure-sensitive variable-width OUTLINE
 * polygon. We fill that polygon on a canvas: no stroke-by-stroke compositing
 * tricks, so results are identical on every browser.
 *
 * Units: the library's heuristics are hardwired to pixel scale (it culls
 * points less than 3 units from the stroke end, for one), so strokes are
 * converted from page space to CSS pixels (points and size by the same
 * pxPerUnit factor) right before getStroke. Because everything scales by the
 * same factor, the shape is zoom-invariant — ink stays constant relative to
 * the paper, like a real pen.
 *
 * Cost control: getStroke() is the only expensive step, and its output only
 * depends on the stroke data and the pixels-per-unit scale. Finished strokes
 * get their Path2D cached (WeakMap keyed by the stroke object) — full
 * repaints of a page become N cheap fills even with hundreds of marks.
 *
 * The pen tapers at both ends and thins with pressure (real stylus pressure
 * when the hardware reports it, velocity-synthesized pressure otherwise).
 * The highlighter keeps a constant width so it reads as a marker, and paints
 * at reduced alpha so the printed text stays legible underneath.
 *
 * Shapes are crisp stroked primitives (not freehand outlines) with round
 * joins, optional dash and fill; texts paint with the system sans stack at
 * the note's page-relative size, one fillText call per line.
 */

import { getStroke } from 'perfect-freehand'
import type { Stroke } from './types'
import { shapeIsClosed, shapeVertexRuns } from './geometry'

const PEN_OPTS = { thinning: 0.55, smoothing: 0.52, streamline: 0.45 } as const
const HL_OPTS = { thinning: 0, smoothing: 0.6, streamline: 0.32 } as const

const TEXT_FONT_STACK =
  "'Inter', 'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"

/** The sans stack text notes paint with (the inline editor must match). */
export const TEXT_FONT = TEXT_FONT_STACK

/**
 * Outline polygon in CSS pixels for a freehand stroke at the given page
 * scale. `last=false` while the stroke is still being drawn so the tail
 * does not taper mid-gesture.
 */
export function strokeOutline(stroke: Stroke, pxPerUnit: number, last: boolean): number[][] {
  const px = pxPerUnit
  const pts = stroke.pts.map((p) => [p[0] * px, p[1] * px, p[2]])
  const sizePx = Math.max(1, stroke.size * px)
  const pen = stroke.tool === 'pen'
  const taperPx = Math.min(sizePx * 1.6, 0.02 * px)
  return getStroke(pts, {
    size: sizePx,
    ...(pen ? PEN_OPTS : HL_OPTS),
    simulatePressure: stroke.sim,
    last,
    start: pen
      ? { taper: taperPx, cap: true }
      : { taper: 0, cap: true },
    end: pen
      ? { taper: taperPx, cap: true }
      : { taper: 0, cap: true },
  })
}

/** Build a fillable Path2D from an outline already in CSS pixels. */
export function outlinePath(outline: number[][]): Path2D {
  const path = new Path2D()
  const n = outline.length
  if (n === 0) return path
  if (n < 3) {
    // Degenerate outline (a very quick tap) — fall back to a round dot.
    const r = Math.max(0.75, outline[0][0] >= 0 ? 1.2 : 1.2)
    path.arc(outline[0][0], outline[0][1], r, 0, Math.PI * 2)
    return path
  }
  path.moveTo(outline[0][0], outline[0][1])
  for (let i = 1; i < n; i++) {
    const [x0, y0] = outline[i - 1]
    const [x1, y1] = outline[i]
    path.quadraticCurveTo(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2)
  }
  const lastPt = outline[n - 1]
  path.lineTo(lastPt[0], lastPt[1])
  path.closePath()
  return path
}

/** Per-canvas painter with a Path2D cache keyed by stroke object. */
export class InkPainter {
  private ctx: CanvasRenderingContext2D
  private cache = new WeakMap<Stroke, { key: string; path: Path2D; kind: 'freehand' | 'shape' }>()

  constructor(canvas: HTMLCanvasElement) {
    const ctx = canvas.getContext('2d')
    if (!ctx) throw new Error('2d context unavailable')
    this.ctx = ctx
  }

  /** Size the backing store to CSS size × devicePixelRatio and reset the
   *  transform so drawing code can work in CSS pixels. */
  resize(cssW: number, cssH: number) {
    const dpr = Math.min(typeof window === 'undefined' ? 1 : window.devicePixelRatio || 1, 2)
    const canvas = this.ctx.canvas
    const w = Math.max(1, Math.round(cssW * dpr))
    const h = Math.max(1, Math.round(cssH * dpr))
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w
      canvas.height = h
    }
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    this.ctx.clearRect(0, 0, cssW, cssH)
  }

  clear() {
    const canvas = this.ctx.canvas
    this.ctx.clearRect(0, 0, canvas.width, canvas.height)
  }

  private freehandPathFor(stroke: Stroke, pxPerUnit: number): Path2D {
    const key = String(pxPerUnit)
    const hit = this.cache.get(stroke)
    if (hit && hit.key === key && hit.kind === 'freehand') return hit.path
    const path = outlinePath(strokeOutline(stroke, pxPerUnit, true))
    this.cache.set(stroke, { key, path, kind: 'freehand' })
    return path
  }

  /**
   * Crisp vector paths for a shape stroke, in CSS pixels. Open runs use the
   * EXACT vertices (no sampling polylines) and the ellipse paints as a real
   * curve, so shapes stay razor sharp at every zoom. `fill` covers only the
   * closed loop (never the arrowhead barbs or the right-angle marker).
   */
  private shapePathsFor(stroke: Stroke, pxPerUnit: number): { stroke: Path2D; fill: Path2D | null } {
    const key = String(pxPerUnit)
    const hit = this.cache.get(stroke)
    if (hit && hit.key === key && hit.kind === 'shape') {
      const built = hit.path as Path2D & { __fill?: Path2D | null }
      return { stroke: built, fill: built.__fill ?? null }
    }
    const px = pxPerUnit
    const kind = stroke.shape ?? 'rect'
    const path = new Path2D()
    let fill: Path2D | null = null

    if (kind === 'ellipse') {
      const [a, b] = [stroke.pts[0] ?? [0, 0], stroke.pts[1] ?? stroke.pts[0] ?? [0, 0]]
      let x0 = a[0]
      let y0 = a[1]
      let x1 = b[0]
      let y1 = b[1]
      if (x1 < x0) [x0, x1] = [x1, x0]
      if (y1 < y0) [y0, y1] = [y1, y0]
      const cx = ((x0 + x1) / 2) * px
      const cy = ((y0 + y1) / 2) * px
      const rx = Math.max(((x1 - x0) / 2) * px, 0.01)
      const ry = Math.max(((y1 - y0) / 2) * px, 0.01)
      path.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2)
      fill = path
    } else {
      const runs = shapeVertexRuns(kind, stroke.pts) ?? []
      for (const run of runs) {
        if (run.length === 0) continue
        path.moveTo(run[0][0] * px, run[0][1] * px)
        for (let i = 1; i < run.length; i++) path.lineTo(run[i][0] * px, run[i][1] * px)
      }
      if (runs.length > 0 && shapeIsClosed(kind)) {
        const loop = runs[0]
        fill = new Path2D()
        fill.moveTo(loop[0][0] * px, loop[0][1] * px)
        for (let i = 1; i < loop.length; i++) fill.lineTo(loop[i][0] * px, loop[i][1] * px)
        fill.closePath()
      }
    }
    const tagged = path as Path2D & { __fill?: Path2D | null }
    tagged.__fill = fill
    this.cache.set(stroke, { key, path, kind: 'shape' })
    return { stroke: path, fill }
  }

  private dashFor(stroke: Stroke, pxPerUnit: number): number[] {
    if (!stroke.dashed) return []
    const unit = Math.max(2.5, stroke.size * pxPerUnit * 1.6)
    return [unit * 2.4, unit * 1.8]
  }

  paintStroke(stroke: Stroke, pxPerUnit: number, alpha = 1) {
    const ctx = this.ctx
    ctx.save()
    if (stroke.tool === 'highlighter') {
      ctx.globalAlpha = 0.38 * alpha
    } else if (alpha !== 1) {
      ctx.globalAlpha = alpha
    }
    if (stroke.tool === 'shape') {
      const { stroke: path, fill } = this.shapePathsFor(stroke, pxPerUnit)
      const lineW = Math.max(1, stroke.size * pxPerUnit)
      if (stroke.fill && fill) {
        ctx.globalAlpha = alpha * 0.24
        ctx.fillStyle = stroke.color
        ctx.fill(fill)
        ctx.globalAlpha = alpha
      }
      ctx.strokeStyle = stroke.color
      ctx.lineWidth = lineW
      ctx.lineJoin = 'round'
      ctx.lineCap = 'round'
      ctx.setLineDash(this.dashFor(stroke, pxPerUnit))
      ctx.stroke(path)
      ctx.setLineDash([])
    } else if (stroke.tool === 'text') {
      this.paintText(stroke, pxPerUnit, ctx.globalAlpha)
    } else {
      ctx.fillStyle = stroke.color
      ctx.fill(this.freehandPathFor(stroke, pxPerUnit))
    }
    ctx.restore()
  }

  private paintText(stroke: Stroke, pxPerUnit: number, alpha: number) {
    const ctx = this.ctx
    const text = stroke.text ?? ''
    if (!text) return
    const fs = Math.max(6, (stroke.fontSize ?? 0.02) * pxPerUnit)
    ctx.globalAlpha = alpha
    ctx.fillStyle = stroke.color
    ctx.font = `${fs}px ${TEXT_FONT_STACK}`
    ctx.textBaseline = 'top'
    ctx.textAlign = 'left'
    const lines = text.split('\n')
    const lh = fs * 1.3
    const x = stroke.pts[0][0] * pxPerUnit
    let y = stroke.pts[0][1] * pxPerUnit
    for (const line of lines) {
      ctx.fillText(line, x, y)
      y += lh
    }
  }

  /** A live (still-growing) stroke: fresh outline each frame, no cache. */
  paintLiveStroke(stroke: Stroke, pxPerUnit: number) {
    const ctx = this.ctx
    ctx.save()
    if (stroke.tool === 'shape') {
      const live: Stroke = { ...stroke, pts: [stroke.pts[0], stroke.pts[stroke.pts.length - 1]] }
      const { stroke: path, fill } = this.shapePathsFor(live, pxPerUnit)
      const lineW = Math.max(1, stroke.size * pxPerUnit)
      if (stroke.fill && fill) {
        ctx.globalAlpha = 0.24
        ctx.fillStyle = stroke.color
        ctx.fill(fill)
        ctx.globalAlpha = 1
      }
      ctx.strokeStyle = stroke.color
      ctx.lineWidth = lineW
      ctx.lineJoin = 'round'
      ctx.lineCap = 'round'
      ctx.setLineDash(this.dashFor(stroke, pxPerUnit))
      ctx.stroke(path)
      ctx.setLineDash([])
    } else {
      if (stroke.tool === 'highlighter') ctx.globalAlpha = 0.38
      ctx.fillStyle = stroke.color
      ctx.fill(outlinePath(strokeOutline(stroke, pxPerUnit, false)))
    }
    ctx.restore()
  }

  paintSelectionBox(
    box: [number, number, number, number],
    pxPerUnit: number,
    dx = 0,
    dy = 0,
  ) {
    const ctx = this.ctx
    ctx.save()
    ctx.translate(dx * pxPerUnit, dy * pxPerUnit)
    ctx.strokeStyle = '#2563eb'
    ctx.lineWidth = 1.5
    ctx.setLineDash([6, 5])
    const pad = 0.004 * pxPerUnit
    ctx.strokeRect(
      box[0] * pxPerUnit - pad,
      box[1] * pxPerUnit - pad,
      (box[2] - box[0]) * pxPerUnit + pad * 2,
      (box[3] - box[1]) * pxPerUnit + pad * 2,
    )
    ctx.setLineDash([])
    ctx.fillStyle = '#2563eb'
    const hs = 3.5
    const corners: Array<[number, number]> = [
      [box[0] * pxPerUnit - pad, box[1] * pxPerUnit - pad],
      [box[2] * pxPerUnit + pad, box[1] * pxPerUnit - pad],
      [box[0] * pxPerUnit - pad, box[3] * pxPerUnit + pad],
      [box[2] * pxPerUnit + pad, box[3] * pxPerUnit + pad],
    ]
    for (const [cx, cy] of corners) {
      ctx.fillRect(cx - hs, cy - hs, hs * 2, hs * 2)
    }
    ctx.restore()
  }

  paintLassoPath(poly: number[][], pxPerUnit: number) {
    const ctx = this.ctx
    ctx.save()
    ctx.strokeStyle = '#2563eb'
    ctx.lineWidth = 1.5
    ctx.setLineDash([6, 5])
    ctx.beginPath()
    ctx.moveTo(poly[0][0] * pxPerUnit, poly[0][1] * pxPerUnit)
    for (let i = 1; i < poly.length; i++) {
      ctx.lineTo(poly[i][0] * pxPerUnit, poly[i][1] * pxPerUnit)
    }
    // Auto-close hint while dragging.
    ctx.lineTo(poly[0][0] * pxPerUnit, poly[0][1] * pxPerUnit)
    ctx.stroke()
    ctx.restore()
  }

  /** Paint a translated copy of hidden strokes while a selection is dragged. */
  paintGhost(strokes: Stroke[], dx: number, dy: number, pxPerUnit: number) {
    const ctx = this.ctx
    ctx.save()
    ctx.translate(dx * pxPerUnit, dy * pxPerUnit)
    for (const s of strokes) {
      ctx.save()
      if (s.tool === 'highlighter') ctx.globalAlpha = 0.38 * 0.85
      else ctx.globalAlpha = 0.85
      if (s.tool === 'shape') {
        const { stroke: path, fill } = this.shapePathsFor(s, pxPerUnit)
        const lineW = Math.max(1, s.size * pxPerUnit)
        if (s.fill && fill) {
          ctx.globalAlpha = 0.85 * 0.24
          ctx.fillStyle = s.color
          ctx.fill(fill)
          ctx.globalAlpha = 0.85
        }
        ctx.strokeStyle = s.color
        ctx.lineWidth = lineW
        ctx.lineJoin = 'round'
        ctx.lineCap = 'round'
        ctx.setLineDash(this.dashFor(s, pxPerUnit))
        ctx.stroke(path)
        ctx.setLineDash([])
      } else if (s.tool === 'text') {
        this.paintText(s, pxPerUnit, ctx.globalAlpha)
      } else {
        ctx.fillStyle = s.color
        ctx.fill(this.freehandPathFor(s, pxPerUnit))
      }
      ctx.restore()
    }
    ctx.restore()
  }
}
