/*
 * Pure geometry for ink hit-testing. No DOM, no state — fully unit-testable.
 *
 * All functions work in normalized page space (see types.ts) so they are
 * independent of zoom and of which document layer is underneath.
 */

import type { ShapeKind, Stroke } from './types'

export type BBox = [number, number, number, number]

/** Squared distance from point P to segment AB. */
export function distToSegmentSq(
  px: number,
  py: number,
  ax: number,
  ay: number,
  bx: number,
  by: number,
): number {
  const dx = bx - ax
  const dy = by - ay
  if (dx === 0 && dy === 0) {
    const ex = px - ax
    const ey = py - ay
    return ex * ex + ey * ey
  }
  // Projection of P onto the infinite line AB, clamped to the segment.
  let t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
  t = t < 0 ? 0 : t > 1 ? 1 : t
  const ex = px - (ax + t * dx)
  const ey = py - (ay + t * dy)
  return ex * ex + ey * ey
}

/** Point-in-bbox with padding (touch-friendly hit slop). */
export function pointInBBox(x: number, y: number, b: BBox, pad = 0): boolean {
  return x >= b[0] - pad && x <= b[2] + pad && y >= b[1] - pad && y <= b[3] + pad
}

/** True when two boxes overlap (with optional padding on the first). */
export function bboxesIntersect(a: BBox, b: BBox): boolean {
  return a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1]
}

/** Bounds of a point list, padded by half the stroke's diameter. */
export function strokeBBox(pts: number[][], size: number): BBox {
  let x0 = Infinity
  let y0 = Infinity
  let x1 = -Infinity
  let y1 = -Infinity
  for (const p of pts) {
    if (p[0] < x0) x0 = p[0]
    if (p[0] > x1) x1 = p[0]
    if (p[1] < y0) y0 = p[1]
    if (p[1] > y1) y1 = p[1]
  }
  const pad = Math.max(size / 2, 0.002)
  return [x0 - pad, y0 - pad, x1 + pad, y1 + pad]
}

/* --------------------------------------------------------------- shapes -- */

/**
 * Sampled outline of a shape stroke in page space — the exact polyline the
 * renderer strokes. Used for hit-testing (eraser/tap/lasso) and for bounds,
 * so what you hit is what you see. Arrowheads contribute their two barb
 * segments; closed shapes return their vertex loops.
 *
 * Direction matters: open shapes (line / arrow / double arrow) keep the
 * drawn endpoints EXACTLY as drawn — a line sketched bottom-left → top-right
 * renders going up, never mirrored into the other diagonal. Closed shapes
 * are anchored to the normalized drag box, so any drag direction yields the
 * same upright figure.
 */
export function shapeOutlinePts(kind: ShapeKind, pts: number[][]): number[][] {
  const [a, b] = [pts[0] ?? [0, 0], pts[1] ?? pts[0] ?? [0, 0]]
  const box = normalizeBox(a, b)
  const { x0, y0, x1, y1 } = box
  const w = x1 - x0
  const h = y1 - y0

  const seg = (ax: number, ay: number, bx: number, by: number, n: number): number[][] => {
    const out: number[][] = []
    for (let i = 0; i <= n; i++) {
      const t = i / n
      out.push([ax + (bx - ax) * t, ay + (by - ay) * t])
    }
    return out
  }

  switch (kind) {
    case 'line':
      return seg(a[0], a[1], b[0], b[1], 8)
    case 'arrow':
    case 'doubleArrow': {
      const out = seg(a[0], a[1], b[0], b[1], 8)
      out.push(...arrowHead(a[0], a[1], b[0], b[1]))
      if (kind === 'doubleArrow') out.push(...arrowHead(b[0], b[1], a[0], a[1]))
      return out
    }
    case 'rect': {
      const out = seg(x0, y0, x1, y0, 4)
      out.push(...seg(x1, y0, x1, y1, 4).slice(1))
      out.push(...seg(x1, y1, x0, y1, 4).slice(1))
      out.push(...seg(x0, y1, x0, y0, 4).slice(1))
      return out
    }
    case 'ellipse': {
      const cx = (x0 + x1) / 2
      const cy = (y0 + y1) / 2
      const rx = Math.max(w / 2, 0.0001)
      const ry = Math.max(h / 2, 0.0001)
      const out: number[][] = []
      for (let i = 0; i <= 64; i++) {
        const t = (i / 64) * Math.PI * 2
        out.push([cx + Math.cos(t) * rx, cy + Math.sin(t) * ry])
      }
      return out
    }
    case 'triangle':
      return [
        [x0 + w / 2, y0],
        [x1, y1],
        [x0, y1],
        [x0 + w / 2, y0],
      ]
    case 'rightTriangle': {
      // Legs on the left and bottom, plus the little right-angle marker.
      const m = Math.min(w, h) * 0.18
      return [
        [x0, y0],
        [x0, y1],
        [x1, y1],
        [x0, y0],
        [x0 + m, y1 - m],
        [x0 + m, y1],
      ]
    }
    case 'axes': {
      // Origin at the bottom-left corner: horizontal arm → right, vertical
      // arm → up, each with an arrowhead. Like drawing graph axes.
      const out = seg(x0, y1, x1, y1, 8)
      out.push(...arrowHead(x0, y1, x1, y1))
      out.push(...seg(x0, y1, x0, y0, 8))
      out.push(...arrowHead(x0, y1, x0, y0))
      return out
    }
    case 'star': {
      const cx = (x0 + x1) / 2
      const cy = (y0 + y1) / 2
      const R = Math.max(Math.min(w, h) / 2, 0.0001)
      const r = R * 0.42
      const out: number[][] = []
      for (let i = 0; i <= 10; i++) {
        const rad = i % 2 === 0 ? R : r
        const t = -Math.PI / 2 + (i / 10) * Math.PI * 2
        out.push([cx + Math.cos(t) * rad, cy + Math.sin(t) * rad])
      }
      return out
    }
    case 'diamond':
      return [
        [x0 + w / 2, y0],
        [x1, y0 + h / 2],
        [x0 + w / 2, y1],
        [x0, y0 + h / 2],
        [x0 + w / 2, y0],
      ]
  }
}

/** A drag box normalized so x0<x1 and y0<y1 (closed shapes anchor to it). */
function normalizeBox(a: number[], b: number[]) {
  let x0 = a[0]
  let y0 = a[1]
  let x1 = b[0]
  let y1 = b[1]
  if (x1 < x0) [x0, x1] = [x1, x0]
  if (y1 < y0) [y0, y1] = [y1, y0]
  return { x0, y0, x1, y1 }
}

/**
 * Snap the free end of a line/arrow drag onto the nearest multiple of 15°
 * when it already sits within 6° of one, preserving the drag length. Makes
 * straight connectors and parallel marks effortless without fighting
 * deliberately slanted strokes.
 */
export function snapShapeEnd(
  ax: number,
  ay: number,
  bx: number,
  by: number,
): [number, number] {
  const dx = bx - ax
  const dy = by - ay
  const len = Math.hypot(dx, dy)
  if (len === 0) return [bx, by]
  const STEP = Math.PI / 12 // 15°
  const TOL = (6 * Math.PI) / 180
  const raw = Math.atan2(dy, dx)
  const snapped = Math.round(raw / STEP) * STEP
  // Shortest angular difference, wrapped to [-π, π].
  let diff = (raw - snapped) % (2 * Math.PI)
  if (diff > Math.PI) diff -= 2 * Math.PI
  if (diff < -Math.PI) diff += 2 * Math.PI
  if (Math.abs(diff) > TOL) return [bx, by]
  return [ax + Math.cos(snapped) * len, ay + Math.sin(snapped) * len]
}

/** The two barb segments of an arrowhead pointing from (bx,by) → (tx,ty). */
function arrowHead(bx: number, by: number, tx: number, ty: number): number[][] {
  const len = Math.hypot(tx - bx, ty - by) || 0.0001
  const ux = (tx - bx) / len
  const uy = (ty - by) / len
  const size = Math.min(0.035, len * 0.3)
  const ax = tx - ux * size
  const ay = ty - uy * size
  const px = -uy
  const py = ux
  const spread = size * 0.42
  return [
    [ax + px * spread, ay + py * spread],
    [tx, ty],
    [ax - px * spread, ay - py * spread],
  ]
}

/** Closed shapes that a fill style can paint. */
export function shapeIsClosed(kind: ShapeKind): boolean {
  return kind !== 'line' && kind !== 'arrow' && kind !== 'doubleArrow' && kind !== 'axes'
}

/**
 * Exact vertex runs of a shape for the crisp render path (render.ts) — no
 * intermediate sampling, no rounding of corners. Returns null for the one
 * curved primitive (ellipse), which the renderer paints with a native arc.
 * Every run is drawn as an independent polyline in list order.
 */
export function shapeVertexRuns(kind: ShapeKind, pts: number[][]): number[][][] | null {
  const [a, b] = [pts[0] ?? [0, 0], pts[1] ?? pts[0] ?? [0, 0]]
  const { x0, y0, x1, y1 } = normalizeBox(a, b)
  const w = x1 - x0
  const h = y1 - y0

  switch (kind) {
    case 'line':
      return [
        [
          [a[0], a[1]],
          [b[0], b[1]],
        ],
      ]
    case 'arrow': {
      const head = arrowHead(a[0], a[1], b[0], b[1])
      return [
        [
          [a[0], a[1]],
          [b[0], b[1]],
        ],
        [head[0], head[1], head[2]],
      ]
    }
    case 'doubleArrow': {
      const headA = arrowHead(a[0], a[1], b[0], b[1])
      const headB = arrowHead(b[0], b[1], a[0], a[1])
      return [
        [
          [a[0], a[1]],
          [b[0], b[1]],
        ],
        [headA[0], headA[1], headA[2]],
        [headB[0], headB[1], headB[2]],
      ]
    }
    case 'rect':
      return [
        [
          [x0, y0],
          [x1, y0],
          [x1, y1],
          [x0, y1],
          [x0, y0],
        ],
      ]
    case 'ellipse':
      return null
    case 'triangle':
      return [
        [
          [x0 + w / 2, y0],
          [x1, y1],
          [x0, y1],
          [x0 + w / 2, y0],
        ],
      ]
    case 'rightTriangle': {
      const m = Math.min(w, h) * 0.18
      return [
        [
          [x0, y0],
          [x0, y1],
          [x1, y1],
          [x0, y0],
        ],
        [
          [x0 + m, y1 - m],
          [x0 + m, y1],
        ],
      ]
    }
    case 'axes': {
      const headX = arrowHead(x0, y1, x1, y1)
      const headY = arrowHead(x0, y1, x0, y0)
      return [
        [
          [x0, y1],
          [x1, y1],
        ],
        [headX[0], headX[1], headX[2]],
        [
          [x0, y1],
          [x0, y0],
        ],
        [headY[0], headY[1], headY[2]],
      ]
    }
    case 'star': {
      const cx = (x0 + x1) / 2
      const cy = (y0 + y1) / 2
      const R = Math.max(Math.min(w, h) / 2, 0.0001)
      const r = R * 0.42
      const loop: number[][] = []
      for (let i = 0; i <= 10; i++) {
        const rad = i % 2 === 0 ? R : r
        const t = -Math.PI / 2 + (i / 10) * Math.PI * 2
        loop.push([cx + Math.cos(t) * rad, cy + Math.sin(t) * rad])
      }
      return [loop]
    }
    case 'diamond':
      return [
        [
          [x0 + w / 2, y0],
          [x1, y0 + h / 2],
          [x0 + w / 2, y1],
          [x0, y0 + h / 2],
          [x0 + w / 2, y0],
        ],
      ]
  }
}

/* ------------------------------------------------------------ hit-testing -- */

function hitPts(stroke: Stroke): number[][] {
  if (stroke.tool === 'shape' && stroke.shape) return shapeOutlinePts(stroke.shape, stroke.pts)
  if (stroke.tool === 'text' && stroke.pts.length > 0) {
    const b = stroke.bbox
    return [
      [b[0], b[1]],
      [b[2], b[1]],
      [b[2], b[3]],
      [b[0], b[3]],
    ]
  }
  return stroke.pts
}

/**
 * Whether an eraser circle at (x, y) touches the mark. The mark's own
 * half-width is added to the radius, so the eraser removes it when it
 * reaches its visual edge, not just its centerline.
 */
export function strokeHit(stroke: Stroke, x: number, y: number, radius: number): boolean {
  if (!pointInBBox(x, y, stroke.bbox, radius)) return false
  const r = radius + stroke.size / 2
  const pts = hitPts(stroke)
  if (pts.length === 1) {
    const dx = x - pts[0][0]
    const dy = y - pts[0][1]
    return dx * dx + dy * dy <= r * r
  }
  const rSq = r * r
  for (let i = 1; i < pts.length; i++) {
    if (distToSegmentSq(x, y, pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]) <= rSq) {
      return true
    }
  }
  return false
}

/** Even-odd ray casting: is (x, y) inside a closed polygon? */
export function pointInPolygon(x: number, y: number, poly: number[][]): boolean {
  let inside = false
  const n = poly.length
  for (let i = 0, j = n - 1; i < n; j = i++) {
    const xi = poly[i][0]
    const yi = poly[i][1]
    const xj = poly[j][0]
    const yj = poly[j][1]
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) {
      inside = !inside
    }
  }
  return inside
}

/** Bounds of a polygon path (unpadded). */
export function pathBBox(poly: number[][]): BBox {
  let x0 = Infinity
  let y0 = Infinity
  let x1 = -Infinity
  let y1 = -Infinity
  for (const p of poly) {
    if (p[0] < x0) x0 = p[0]
    if (p[0] > x1) x1 = p[0]
    if (p[1] < y0) y0 = p[1]
    if (p[1] > y1) y1 = p[1]
  }
  return [x0, y0, x1, y1]
}

function orientation(a: number[], b: number[], c: number[]): number {
  return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
}

function onSegment(a: number[], b: number[], p: number[]): boolean {
  const eps = 1e-10
  return Math.abs(orientation(a, b, p)) <= eps &&
    p[0] >= Math.min(a[0], b[0]) - eps && p[0] <= Math.max(a[0], b[0]) + eps &&
    p[1] >= Math.min(a[1], b[1]) - eps && p[1] <= Math.max(a[1], b[1]) + eps
}

/** Inclusive segment intersection, including collinear and endpoint contact. */
function segmentsIntersect(a: number[], b: number[], c: number[], d: number[]): boolean {
  const o1 = orientation(a, b, c), o2 = orientation(a, b, d)
  const o3 = orientation(c, d, a), o4 = orientation(c, d, b)
  if (((o1 > 0 && o2 < 0) || (o1 < 0 && o2 > 0)) &&
      ((o3 > 0 && o4 < 0) || (o3 < 0 && o4 > 0))) return true
  return (Math.abs(o1) <= 1e-10 && onSegment(a, b, c)) ||
    (Math.abs(o2) <= 1e-10 && onSegment(a, b, d)) ||
    (Math.abs(o3) <= 1e-10 && onSegment(c, d, a)) ||
    (Math.abs(o4) <= 1e-10 && onSegment(c, d, b))
}

function segmentSegmentDistanceSq(a: number[], b: number[], c: number[], d: number[]): number {
  if (segmentsIntersect(a, b, c, d)) return 0
  return Math.min(
    distToSegmentSq(a[0], a[1], c[0], c[1], d[0], d[1]),
    distToSegmentSq(b[0], b[1], c[0], c[1], d[0], d[1]),
    distToSegmentSq(c[0], c[1], a[0], a[1], b[0], b[1]),
    distToSegmentSq(d[0], d[1], a[0], a[1], b[0], b[1]),
  )
}

function polygonEdges(poly: number[][]): Array<[number[], number[]]> {
  return poly.map((point, i): [number[], number[]] => [point, poly[(i + 1) % poly.length]])
}

function pathTouchesPolygon(points: number[][], poly: number[][], radius = 0): boolean {
  if (points.length === 0) return false
  if (points.some((p) => pointInPolygon(p[0], p[1], poly))) return true
  const edges = polygonEdges(poly)
  const rSq = radius * radius
  if (points.length === 1) {
    return edges.some(([a, b]) =>
      distToSegmentSq(points[0][0], points[0][1], a[0], a[1], b[0], b[1]) <= rSq,
    )
  }
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1], b = points[i]
    for (const [c, d] of edges) {
      if (segmentsIntersect(a, b, c, d)) return true
      if (radius > 0 && segmentSegmentDistanceSq(a, b, c, d) <= rSq) return true
    }
  }
  return false
}

function rectangleTouchesPolygon(box: BBox, poly: number[][]): boolean {
  const corners = [[box[0], box[1]], [box[2], box[1]], [box[2], box[3]], [box[0], box[3]]]
  if (corners.some((p) => pointInPolygon(p[0], p[1], poly))) return true
  if (poly.some((p) => pointInBBox(p[0], p[1], box))) return true
  const rectEdges = polygonEdges(corners), lassoEdges = polygonEdges(poly)
  return rectEdges.some(([a, b]) => lassoEdges.some(([c, d]) => segmentsIntersect(a, b, c, d)))
}

/**
 * Selects visible marks touched by the lasso. Crossing segments, text bounds,
 * stroke thickness and filled closed shapes are all accounted for.
 */
export function lassoSelect(strokes: Stroke[], poly: number[][]): Stroke[] {
  if (poly.length < 3) return []
  const pb = pathBBox(poly)
  if (![...pb].every(Number.isFinite)) return []
  const picked: Stroke[] = []
  for (const s of strokes) {
    const radius = s.tool === 'text' ? 0 : Math.max(s.size / 2, 0.001)
    const bounds: BBox = [s.bbox[0] - radius, s.bbox[1] - radius, s.bbox[2] + radius, s.bbox[3] + radius]
    if (!bboxesIntersect(bounds, pb)) continue
    if (s.tool === 'text') {
      if (rectangleTouchesPolygon(s.bbox, poly)) picked.push(s)
      continue
    }
    const outline = hitPts(s)
    const outlineHit = pathTouchesPolygon(outline, poly, radius)
    const fillHit = s.tool === 'shape' && s.fill === true && !!s.shape &&
      shapeIsClosed(s.shape) && outline.length >= 3 &&
      poly.some((p) => pointInPolygon(p[0], p[1], outline))
    if (outlineHit || fillHit) picked.push(s)
  }
  return picked
}

/** Ramer–Douglas–Peucker simplification with a page-space tolerance. */
export function simplifyPath(points: number[][], tolerance: number): number[][] {
  if (points.length <= 2 || tolerance <= 0) return points.map((p) => [...p])
  const keep = new Uint8Array(points.length)
  keep[0] = 1
  keep[points.length - 1] = 1
  const stack: Array<[number, number]> = [[0, points.length - 1]]
  const limitSq = tolerance * tolerance
  while (stack.length) {
    const [start, end] = stack.pop()!
    let bestIndex = -1, bestDistance = limitSq
    for (let i = start + 1; i < end; i++) {
      const p = points[i]
      const distance = distToSegmentSq(p[0], p[1], points[start][0], points[start][1], points[end][0], points[end][1])
      if (distance > bestDistance) { bestDistance = distance; bestIndex = i }
    }
    if (bestIndex !== -1) {
      keep[bestIndex] = 1
      stack.push([start, bestIndex], [bestIndex, end])
    }
  }
  return points.filter((_, i) => keep[i] === 1).map((p) => [...p])
}

/** Total path length of a polyline (page units). */
export function pathLength(poly: number[][]): number {
  let len = 0
  for (let i = 1; i < poly.length; i++) {
    const dx = poly[i][0] - poly[i - 1][0]
    const dy = poly[i][1] - poly[i - 1][1]
    len += Math.sqrt(dx * dx + dy * dy)
  }
  return len
}

/**
 * Whether a traced lasso rope is really just a tap.
 *
 * The test is the rope's total length in CSS pixels — deliberately NOT the
 * distance between its endpoints. Circling a mark and closing the loop back
 * where it started is the most natural lasso gesture, and its endpoint
 * displacement is zero; judging that as a tap discarded the capture and
 * cleared the selection instead. `pageWidth` is the page's rendered width in
 * CSS pixels, used to convert page units to screen pixels.
 */
export function isLassoTap(path: number[][], pageWidth: number, tapPx: number): boolean {
  return pathLength(path) * Math.max(1, pageWidth) < tapPx
}

/**
 * Bounds of a text stroke: estimated from the line count and the longest
 * line (rough 0.62 em average glyph advance for the sans font we paint
 * with), which is precise enough for hit-testing and selection boxes.
 */
export function textBBox(anchor: number[], text: string, fontSize: number): BBox {
  const lines = (text || ' ').split('\n')
  let maxLen = 1
  for (const l of lines) maxLen = Math.max(maxLen, l.length)
  const w = maxLen * fontSize * 0.62
  const h = lines.length * fontSize * 1.3
  return [anchor[0], anchor[1], anchor[0] + w, anchor[1] + h]
}
