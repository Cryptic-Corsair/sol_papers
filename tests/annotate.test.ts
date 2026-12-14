/*
 * Unit tests for the annotation core (bun test).
 *
 * These cover the parts a browser click-through cannot prove: exact geometry
 * (eraser hit radius, point-in-polygon for the lasso), the engine's undo/redo
 * contract (stacking order restored, erase sweeps merged into one step), the
 * load-merge race (strokes drawn before storage answers are kept), and the
 * LRU eviction rule (current paper always kept, exactly 3 survive).
 */

import { describe, expect, test } from 'bun:test'
import {
  distToSegmentSq,
  isLassoTap,
  lassoSelect,
  pathLength,
  simplifyPath,
  pointInBBox,
  pointInPolygon,
  strokeBBox,
  strokeHit,
} from '../src/lib/annotate/geometry'
import { InkEngine, newStrokeId, sanitizeStroke } from '../src/lib/annotate/engine'
import { pickEvictions } from '../src/lib/annotate/store'
import type { Stroke } from '../src/lib/annotate/types'

function mkStroke(page: number, pts: number[][], size = 0.005, color = '#000000'): Stroke {
  return { id: newStrokeId(), page, tool: 'pen', color, size, sim: true, pts, bbox: strokeBBox(pts, size) }
}

// ---------------------------------------------------------------- geometry

describe('geometry', () => {
  test('distance to segment', () => {
    // Point on the segment is at distance 0.
    expect(distToSegmentSq(0.5, 0, 0, 0, 1, 0)).toBe(0)
    expect(distToSegmentSq(0.5, 0.5, 0, 0, 1, 0)).toBe(0.25)
    expect(distToSegmentSq(0.5, 0.1, 0, 0, 1, 0)).toBeCloseTo(0.01, 10)
    // Beyond the ends clamps to the endpoints.
    expect(distToSegmentSq(2, 0, 0, 0, 1, 0)).toBe(1)
    // Degenerate segment (single point).
    expect(distToSegmentSq(3, 4, 3, 3, 3, 3)).toBe(1)
  })

  test('point in bbox with padding', () => {
    const b: [number, number, number, number] = [0.2, 0.2, 0.4, 0.4]
    expect(pointInBBox(0.3, 0.3, b)).toBe(true)
    expect(pointInBBox(0.19, 0.3, b)).toBe(false)
    expect(pointInBBox(0.19, 0.3, b, 0.02)).toBe(true)
  })

  test('point in polygon (ray casting)', () => {
    const square = [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ]
    expect(pointInPolygon(0.5, 0.5, square)).toBe(true)
    expect(pointInPolygon(1.5, 0.5, square)).toBe(false)
    expect(pointInPolygon(-0.5, 0.5, square)).toBe(false)
    const triangle = [
      [0, 0],
      [1, 0],
      [0.5, 1],
    ]
    expect(pointInPolygon(0.5, 0.3, triangle)).toBe(true)
    expect(pointInPolygon(0.9, 0.9, triangle)).toBe(false)
  })

  test('stroke bbox pads by half width', () => {
    const b = strokeBBox([[0.5, 0.5]], 0.01)
    expect(b[0]).toBeCloseTo(0.5 - 0.005, 10)
    expect(b[2]).toBeCloseTo(0.5 + 0.005, 10)
  })

  test('stroke hit includes the stroke half-width', () => {
    const s = mkStroke(1, [[0, 0], [1, 0]], 0.01)
    // Centerline always hits.
    expect(strokeHit(s, 0.5, 0, 0)).toBe(true)
    // Inside the visual stroke: 0.004 < size/2 = 0.005.
    expect(strokeHit(s, 0.5, 0.004, 0)).toBe(true)
    // Outside both stroke and radius.
    expect(strokeHit(s, 0.5, 0.02, 0.005)).toBe(false)
    // Outside the stroke but inside eraser radius: 0.008 < 0.005+0.005.
    expect(strokeHit(s, 0.5, 0.008, 0.005)).toBe(true)
    // A quick bbox pre-check reject far away.
    expect(strokeHit(s, 0.5, 0.5, 0.02)).toBe(false)
    // Single-point stroke (a dot) hits by radius.
    const dot = mkStroke(1, [[0.5, 0.5]], 0.01)
    expect(strokeHit(dot, 0.51, 0.5, 0.02)).toBe(true)
    expect(strokeHit(dot, 0.9, 0.5, 0.02)).toBe(false)
  })

  test('lasso selects strokes with any sampled point inside', () => {
    const inside = mkStroke(1, [[0.2, 0.2], [0.3, 0.3]])
    const outside = mkStroke(1, [[0.8, 0.8], [0.85, 0.85]])
    const crossing = mkStroke(1, [[0.5, 0.5], [0.95, 0.5]])
    const loop = [
      [0.1, 0.1],
      [0.6, 0.1],
      [0.6, 0.6],
      [0.1, 0.6],
    ]
    const picked = lassoSelect([inside, outside, crossing], loop)
    expect(picked.map((s) => s.id).sort()).toEqual([crossing.id, inside.id].sort())
    // Degenerate paths select nothing.
    expect(lassoSelect([inside], [[0.2, 0.2], [0.3, 0.3]])).toEqual([])
  })

  test('lasso catches a stroke segment crossing the loop with no sample inside', () => {
    const crossing = mkStroke(1, [[0.05, 0.35], [0.95, 0.35]])
    const outside = mkStroke(1, [[0.05, 0.8], [0.95, 0.8]])
    const loop = [[0.3, 0.2], [0.7, 0.2], [0.7, 0.5], [0.3, 0.5]]
    expect(lassoSelect([crossing, outside], loop).map((s) => s.id)).toEqual([crossing.id])
  })

  test('lasso selects text when its box overlaps with no corner inside', () => {
    const text = sanitizeStroke(
      { tool: 'text', text: 'a fairly long note', pts: [[0.2, 0.2]], fontSize: 0.03 },
      1,
    )!
    const loop = [[0.42, 0.205], [0.48, 0.205], [0.48, 0.23], [0.42, 0.23]]
    expect(lassoSelect([text], loop).map((s) => s.id)).toEqual([text.id])
  })

  test('filled shapes can be selected from their filled area', () => {
    const filled = mkShape(1, 'rect', [0.2, 0.2], [0.8, 0.8])
    filled.fill = true
    const interiorLoop = [[0.4, 0.4], [0.6, 0.4], [0.6, 0.6], [0.4, 0.6]]
    expect(lassoSelect([filled], interiorLoop).map((s) => s.id)).toEqual([filled.id])
    filled.fill = false
    expect(lassoSelect([filled], interiorLoop)).toEqual([])
  })

  test('simplifyPath keeps endpoints and meaningful bends', () => {
    const simplified = simplifyPath(
      [[0, 0], [0.01, 0.001], [0.02, 0], [0.5, 0.5], [0.51, 0.5], [1, 0]],
      0.01,
    )
    expect(simplified[0]).toEqual([0, 0])
    expect(simplified[simplified.length - 1]).toEqual([1, 0])
    expect(simplified.some((p) => p[0] === 0.5 && p[1] === 0.5)).toBe(true)
  })

  test('path length', () => {
    expect(pathLength([[0, 0], [0.3, 0.4]])).toBeCloseTo(0.5, 10)
    expect(pathLength([[0, 0], [0.1, 0], [0.1, 0.1]])).toBeCloseTo(0.2, 10)
  })

  test('a closed lasso loop is a capture, not a tap', () => {
    // 840 px page: 0.1 page units = 84 px per side, so this square loop has a
    // 336 px rope even though it ends exactly where it started. Judging taps
    // by endpoint displacement once threw this capture away.
    const square = [[0.3, 0.3], [0.4, 0.3], [0.4, 0.4], [0.3, 0.4], [0.3, 0.3]]
    expect(isLassoTap(square, 840, 7)).toBe(false)
    // A real tap: one or two samples a couple of pixels apart.
    expect(isLassoTap([[0.3, 0.3], [0.302, 0.302]], 840, 7)).toBe(true)
    expect(isLassoTap([[0.3, 0.3]], 840, 7)).toBe(true)
  })
})

// ------------------------------------------------------------------ engine

describe('InkEngine', () => {
  test('add / count / record round trip', () => {
    const e = new InkEngine()
    e.addStroke(mkStroke(1, [[0.1, 0.1], [0.2, 0.2]]))
    e.addStroke(mkStroke(2, [[0.1, 0.1]]))
    expect(e.strokeCount()).toBe(2)
    expect(e.hasPageInk(1)).toBe(true)
    expect(e.hasPageInk(3)).toBe(false)
    const rec = e.toRecord('paper-a', 'WPH11 · test')
    expect(rec.pages['1'].length).toBe(1)
    expect(rec.pages['2'].length).toBe(1)
    expect(rec.id).toBe('paper-a')
  })

  test('undo/redo of add restores exactly', () => {
    const e = new InkEngine()
    const s = mkStroke(1, [[0.1, 0.1], [0.2, 0.2]])
    e.addStroke(s)
    e.undo()
    expect(e.strokeCount()).toBe(0)
    expect(e.canUndo).toBe(false)
    e.redo()
    expect(e.strokeCount()).toBe(1)
    expect(e.pageStrokes(1)[0]).toBe(s)
  })

  test('erase sweep batches into one undo step', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1], [0.2, 0.2]])
    const b = mkStroke(1, [[0.5, 0.5], [0.6, 0.6]])
    e.addStroke(a)
    e.addStroke(b)
    e.beginEraseBatch()
    e.eraseStroke(a)
    e.eraseStroke(b)
    e.endEraseBatch()
    expect(e.strokeCount()).toBe(0)
    expect(e.canUndo).toBe(true)
    e.undo()
    // Both strokes come back, in stacking order.
    expect(e.pageStrokes(1)).toEqual([a, b])
    e.redo()
    expect(e.strokeCount()).toBe(0)
  })

  test('erase of a single stroke (no batch) is one undo step', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1]])
    e.addStroke(a)
    e.eraseStroke(a)
    expect(e.strokeCount()).toBe(0)
    e.undo()
    expect(e.strokeCount()).toBe(1)
  })

  test('move mutates points and bbox; undo reverses', () => {
    const e = new InkEngine()
    const s = mkStroke(1, [[0.2, 0.2], [0.4, 0.4]], 0.01)
    e.addStroke(s)
    e.moveStrokes([s], 0.1, -0.05)
    expect(s.pts[0][0]).toBeCloseTo(0.3, 6)
    expect(s.pts[0][1]).toBeCloseTo(0.15, 6)
    expect(s.bbox[0]).toBeCloseTo(0.3 - 0.005, 6)
    e.undo()
    expect(s.pts[0][0]).toBeCloseTo(0.2, 6)
    expect(s.bbox[0]).toBeCloseTo(0.2 - 0.005, 6)
    e.redo()
    expect(s.pts[0][0]).toBeCloseTo(0.3, 6)
  })

  test('clear page and undo restore order', () => {
    const e = new InkEngine()
    const a = mkStroke(2, [[0.1, 0.1]])
    const b = mkStroke(2, [[0.2, 0.2]])
    e.addStroke(a)
    e.addStroke(b)
    e.clearPage(2)
    expect(e.hasPageInk(2)).toBe(false)
    e.undo()
    expect(e.pageStrokes(2)).toEqual([a, b])
  })

  test('selection: set, filter after erase, delete', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1]])
    const b = mkStroke(1, [[0.5, 0.5]])
    e.addStroke(a)
    e.addStroke(b)
    e.setSelection([a, b])
    expect(e.selectedStrokes().length).toBe(2)
    e.eraseStroke(a)
    // Erased stroke leaves the selection silently.
    expect(e.selectedStrokes()).toEqual([b])
    e.deleteSelection()
    expect(e.strokeCount()).toBe(0)
  })

  test('copy and paste selection creates a new undoable group on another page', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1], [0.2, 0.2]])
    const b = mkStroke(1, [[0.3, 0.3], [0.4, 0.4]])
    e.addStroke(a)
    e.addStroke(b)
    e.setSelection([a, b])
    expect(e.copySelection()).toBe(true)
    expect(e.hasClipboard).toBe(true)
    e.clearSelection()
    expect(e.pasteSelection(2)).toBe(true)
    expect(e.pageStrokes(2).length).toBe(2)
    expect(e.selectedStrokes().every((stroke) => stroke.page === 2)).toBe(true)
    expect(e.selectedStrokes()[0].id).not.toBe(a.id)
    expect(e.selectedStrokes()[0].pts[0][0]).toBeCloseTo(0.118, 4)
    e.undo()
    expect(e.pageStrokes(2)).toEqual([])
    expect(e.hasClipboard).toBe(true)
  })

  test('cut preserves clipboard and removes a group in one undo step', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1]])
    const b = mkStroke(1, [[0.2, 0.2]])
    const c = mkStroke(1, [[0.3, 0.3]])
    e.addStroke(a)
    e.addStroke(b)
    e.addStroke(c)
    e.setSelection([a, c])
    expect(e.cutSelection()).toBe(true)
    expect(e.pageStrokes(1)).toEqual([b])
    expect(e.hasClipboard).toBe(true)
    e.undo()
    expect(e.pageStrokes(1)).toEqual([a, b, c])
  })

  test('deleting a group is a single undo step and restores the original order', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1]])
    const b = mkStroke(1, [[0.2, 0.2]])
    const c = mkStroke(1, [[0.3, 0.3]])
    e.addStroke(a)
    e.addStroke(b)
    e.addStroke(c)
    e.setSelection([c, a])
    e.deleteSelection()
    expect(e.pageStrokes(1)).toEqual([b])
    e.undo()
    expect(e.pageStrokes(1)).toEqual([a, b, c])
    e.redo()
    expect(e.pageStrokes(1)).toEqual([b])
  })

  test('duplicate selection copies strokes, one undo step restores', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1], [0.2, 0.2]])
    e.addStroke(a)
    e.setSelection([a])
    e.duplicateSelection()
    // Two strokes now; the clone is selected, not the original.
    expect(e.strokeCount()).toBe(2)
    const sel = e.selectedStrokes()
    expect(sel.length).toBe(1)
    expect(sel[0].id).not.toBe(a.id)
    expect(sel[0].pts[0][0]).toBeCloseTo(0.1 + 0.012, 6)
    // One undo removes BOTH copies of the duplicate event (the clone).
    e.undo()
    expect(e.strokeCount()).toBe(1)
    expect(e.pageStrokes(1)[0]).toBe(a)
  })

  test('selection resize and recolour are atomic undoable edits', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.2, 0.2], [0.4, 0.4]], 0.01, '#111111')
    const b = mkStroke(1, [[0.5, 0.5], [0.6, 0.6]], 0.01, '#111111')
    e.addStroke(a)
    e.addStroke(b)
    e.setSelection([a, b])

    const originalFirstPoint = [...a.pts[0]]
    const originalSize = a.size
    e.scaleSelection(1.1)
    expect(a.pts[0][0]).toBeLessThan(originalFirstPoint[0])
    expect(a.size).toBeGreaterThan(originalSize)
    expect(e.contentRev).toBe(3)

    e.recolorSelection('#e14d45')
    expect(a.color).toBe('#e14d45')
    expect(b.color).toBe('#e14d45')

    e.undo()
    expect(a.color).toBe('#111111')
    expect(b.color).toBe('#111111')
    e.undo()
    expect(a.pts[0][0]).toBeCloseTo(originalFirstPoint[0], 6)
    expect(a.size).toBeCloseTo(originalSize, 6)

    e.redo()
    expect(a.pts[0][0]).toBeLessThan(originalFirstPoint[0])
    e.redo()
    expect(a.color).toBe('#e14d45')
    expect(e.selectedStrokes()).toEqual([a, b])
  })

  test('lasso loop rides the selection and moves with it', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.2, 0.2], [0.3, 0.3]])
    e.addStroke(a)
    e.setSelection([a])
    expect(e.selectionLoopPts()).toBeNull()
    const loop = [[0.1, 0.1], [0.5, 0.1], [0.5, 0.5], [0.1, 0.5], [0.1, 0.1]]
    e.setSelectionLoop(loop)
    expect(e.selectionLoopPts()!.length).toBe(5)
    // contentRev untouched by selection-only UI state
    const before = e.contentRev
    e.translateSelectionLoop(0.02, -0.01)
    expect(e.contentRev).toBe(before)
    expect(e.selectionLoopPts()![0][0]).toBeCloseTo(0.12, 6)
    expect(e.selectionLoopPts()![0][1]).toBeCloseTo(0.09, 6)
    // A fresh selection drops the old loop.
    e.setSelection([a])
    expect(e.selectionLoopPts()).toBeNull()
    e.clearSelection()
    expect(e.selectionLoopPts()).toBeNull()
  })

  test('loadFrom merges session strokes drawn before the record arrives', () => {
    const e = new InkEngine()
    const early = mkStroke(1, [[0.9, 0.9]])
    e.addStroke(early)
    const stored = mkStroke(1, [[0.1, 0.1], [0.2, 0.2]])
    const storedPage2 = mkStroke(2, [[0.3, 0.3]])
    e.loadFrom({
      id: 'p',
      label: 'l',
      updatedAt: 1,
      pages: { '1': [stored], '2': [storedPage2] },
    })
    const page1 = e.pageStrokes(1)
    expect(page1.length).toBe(2)
    // Sanitized copies of stored strokes land below session ink.
    expect(page1[0].id).toBe(stored.id)
    expect(page1[1].id).toBe(early.id)
    expect(e.pageStrokes(2).map((s) => s.id)).toEqual([storedPage2.id])
    expect(e.strokeCount()).toBe(3)
  })

  test('contentRev only moves when ink changes', () => {
    const e = new InkEngine()
    const before = e.contentRev
    e.clearSelection() // no-op on empty selection: no emit at all
    expect(e.contentRev).toBe(before)
    const s = mkStroke(1, [[0.1, 0.1]])
    e.addStroke(s)
    expect(e.contentRev).toBe(before + 1)
    const afterAdd = e.contentRev
    e.setSelection([s]) // selection-only change
    expect(e.contentRev).toBe(afterAdd)
    expect(e.rev).toBeGreaterThan(afterAdd === before + 1 ? 0 : 0)
  })

  test('undo history is capped', () => {
    const e = new InkEngine()
    for (let i = 0; i < 120; i++) e.addStroke(mkStroke(1, [[0.01 * i, 0.1]]))
    let undos = 0
    while (e.canUndo) {
      e.undo()
      undos++
    }
    expect(undos).toBe(100)
    expect(e.strokeCount()).toBe(20)
  })
})

// ------------------------------------------------------------- sanitize

describe('sanitizeStroke', () => {
  test('rejects garbage, repairs fixable data', () => {
    expect(sanitizeStroke(null, 1)).toBeNull()
    expect(sanitizeStroke({ pts: [] }, 1)).toBeNull()
    expect(sanitizeStroke({ pts: [[0.1]] }, 1)).toBeNull()
    expect(sanitizeStroke({ pts: [[NaN, 0.1]] }, 1)).toBeNull()
    const ok = sanitizeStroke({ pts: [[0.1, 0.2], [0.3, 'x']] }, 1)
    expect(ok).not.toBeNull()
    expect(ok!.pts.length).toBe(1)
    expect(ok!.page).toBe(1)
    // Clamps pressure and falls back to safe defaults.
    const weird = sanitizeStroke(
      { pts: [[0.1, 0.2, 7]], tool: 'weird', color: 'nope', size: -1, sim: 'x' },
      3,
    )
    expect(weird!.tool).toBe('pen')
    expect(weird!.color).toBe('#1f1d1a')
    expect(weird!.size).toBe(0.005)
    expect(weird!.sim).toBe(true)
    expect(weird!.pts[0][2]).toBe(1)
  })
})

// --------------------------------------------------------------- store LRU

describe('pickEvictions (keep last 3)', () => {
  test('keeps current + two newest others', () => {
    const records = [
      { id: 'a', updatedAt: 1 },
      { id: 'b', updatedAt: 2 },
      { id: 'c', updatedAt: 3 },
      { id: 'd', updatedAt: 4 },
      { id: 'e', updatedAt: 5 },
    ]
    // Keep c (current) + e + d; b and a are older than the last three.
    expect(pickEvictions(records, 'c')).toEqual(['b', 'a'])
  })

  test('current is never evicted even if stale', () => {
    const records = [
      { id: 'current', updatedAt: 1 },
      { id: 'b', updatedAt: 9 },
      { id: 'c', updatedAt: 8 },
      { id: 'd', updatedAt: 7 },
      { id: 'e', updatedAt: 6 },
    ]
    const evict = pickEvictions(records, 'current')
    expect(evict).toContain('d')
    expect(evict).toContain('e')
    expect(evict).not.toContain('current')
    expect(evict).not.toContain('b')
    expect(evict).not.toContain('c')
  })

  test('fewer than three papers: nothing to evict', () => {
    const records = [
      { id: 'a', updatedAt: 1 },
      { id: 'b', updatedAt: 2 },
    ]
    expect(pickEvictions(records, 'a')).toEqual([])
    expect(pickEvictions([], 'a')).toEqual([])
  })

  test('exactly four: oldest other goes', () => {
    const records = [
      { id: 'a', updatedAt: 1 },
      { id: 'b', updatedAt: 2 },
      { id: 'c', updatedAt: 3 },
      { id: 'd', updatedAt: 4 },
    ]
    expect(pickEvictions(records, 'b')).toEqual(['a'])
  })
})

// ------------------------------------------------------------ shapes & text

import { shapeOutlinePts, shapeVertexRuns, snapShapeEnd, textBBox, shapeIsClosed } from '../src/lib/annotate/geometry'
import type { ShapeKind } from '../src/lib/annotate/types'

function mkShape(page: number, kind: ShapeKind, a: number[], b: number[], size = 0.004): Stroke {
  const pts = [a, b]
  return {
    id: newStrokeId(),
    page,
    tool: 'shape',
    color: '#000000',
    size,
    sim: false,
    pts,
    bbox: strokeBBox(shapeOutlinePts(kind, pts), size),
    shape: kind,
    dashed: false,
    fill: false,
  }
}

describe('shape geometry', () => {
  test('outline stays inside the two-corner box', () => {
    for (const kind of [
      'line', 'arrow', 'doubleArrow', 'rect', 'ellipse', 'triangle',
      'rightTriangle', 'axes', 'star', 'diamond',
    ] as ShapeKind[]) {
      const pts = shapeOutlinePts(kind, [[0.2, 0.3], [0.6, 0.8]])
      expect(pts.length).toBeGreaterThan(2)
      for (const p of pts) {
        // Arrowheads may extend slightly, but never by more than the cap.
        expect(p[0]).toBeGreaterThan(0.15)
        expect(p[0]).toBeLessThan(0.65)
        expect(p[1]).toBeGreaterThan(0.25)
        expect(p[1]).toBeLessThan(0.85)
      }
    }
  })

  test('hit-testing: eraser reaches the drawn edge, not just the corners', () => {
    const s = mkShape(1, 'rect', [0.2, 0.2], [0.6, 0.6])
    // Center of the rectangle: outside the outline, no hit for stroke eraser.
    expect(strokeHit(s, 0.4, 0.4, 0.005)).toBe(false)
    // On the left edge: hit.
    expect(strokeHit(s, 0.2, 0.4, 0.005)).toBe(true)
    // Just outside the bottom edge but inside radius + half width.
    expect(strokeHit(s, 0.4, 0.605, 0.005)).toBe(true)
    // Far away: no.
    expect(strokeHit(s, 0.9, 0.9, 0.005)).toBe(false)
  })

  test('arrow outline includes the head barbs', () => {
    const pts = shapeOutlinePts('arrow', [[0.1, 0.5], [0.5, 0.5]])
    // The tip itself is a sample, and the two barbs sit behind it.
    const hasTip = pts.some((p) => Math.abs(p[0] - 0.5) < 1e-6 && Math.abs(p[1] - 0.5) < 1e-6)
    expect(hasTip).toBe(true)
  })

  test('axes draw from the bottom-left origin', () => {
    const pts = shapeOutlinePts('axes', [[0.1, 0.2], [0.5, 0.6]])
    // Both arms share the origin corner.
    const originish = pts.filter((p) => Math.abs(p[0] - 0.1) < 0.01 || Math.abs(p[1] - 0.6) < 0.01)
    expect(originish.length).toBeGreaterThan(4)
  })

  test('closed shapes report closable (fillable)', () => {
    expect(shapeIsClosed('rect')).toBe(true)
    expect(shapeIsClosed('ellipse')).toBe(true)
    expect(shapeIsClosed('line')).toBe(false)
    expect(shapeIsClosed('arrow')).toBe(false)
    expect(shapeIsClosed('axes')).toBe(false)
  })

  test('open shapes keep the direction they were drawn (no diagonal mirroring)', () => {
    // A line dragged from bottom-left to top-right must render going UP.
    const up = shapeOutlinePts('line', [[0.1, 0.8], [0.6, 0.2]])
    expect(up[0][0]).toBeCloseTo(0.1, 10)
    expect(up[0][1]).toBeCloseTo(0.8, 10)
    expect(up[up.length - 1][0]).toBeCloseTo(0.6, 10)
    expect(up[up.length - 1][1]).toBeCloseTo(0.2, 10)
    // Same for arrows: the head belongs at the drawn END.
    const arrow = shapeOutlinePts('arrow', [[0.1, 0.8], [0.6, 0.2]])
    const tip = arrow[arrow.length - 2] // the head run ends at the tip
    expect(tip[0]).toBeCloseTo(0.6, 6)
    expect(tip[1]).toBeCloseTo(0.2, 6)
    // A vertical line drawn upward never flips downward.
    const vertical = shapeOutlinePts('line', [[0.5, 0.9], [0.5, 0.1]])
    expect(vertical[0][1]).toBeCloseTo(0.9, 10)
    expect(vertical[vertical.length - 1][1]).toBeCloseTo(0.1, 10)
    // Closed shapes stay anchored to the normalized box regardless of drag
    // direction — both corners produce the same upright rectangle.
    const a = shapeOutlinePts('rect', [[0.2, 0.2], [0.6, 0.6]])
    const b = shapeOutlinePts('rect', [[0.6, 0.6], [0.2, 0.2]])
    expect(a[0][0]).toBeCloseTo(b[0][0], 10)
    expect(a[0][1]).toBeCloseTo(b[0][1], 10)
  })

  test('snapShapeEnd settles near 15° multiples and leaves other angles alone', () => {
    // 2° off horizontal snaps onto it, drag length preserved.
    const len = Math.hypot(1, Math.sin((2 * Math.PI) / 180))
    const [sx, sy] = snapShapeEnd(0, 0, 1, Math.sin((2 * Math.PI) / 180))
    expect(sy).toBeCloseTo(0, 10)
    expect(Math.hypot(sx, sy)).toBeCloseTo(len, 10)
    // Exactly 45° stays exactly there.
    const [fx, fy] = snapShapeEnd(0, 0, 1, 1)
    expect(fx).toBeCloseTo(fy, 12)
    // 6° tolerance boundary: 8° off does NOT snap.
    const [nx, ny] = snapShapeEnd(0, 0, 1, Math.sin((8 * Math.PI) / 180))
    expect(ny).toBeCloseTo(Math.sin((8 * Math.PI) / 180), 12)
    // Vertical (90°) snaps from a small wobble.
    const [vx] = snapShapeEnd(0, 0, Math.sin((3 * Math.PI) / 180), 1)
    expect(vx).toBeCloseTo(0, 10)
  })

  test('vertex runs give exact render geometry, ellipse defers to a curve', () => {
    expect(shapeVertexRuns('ellipse', [[0.2, 0.2], [0.6, 0.6]])).toBeNull()
    const rect = shapeVertexRuns('rect', [[0.2, 0.2], [0.6, 0.6]])!
    expect(rect.length).toBe(1)
    expect(rect[0]).toEqual([
      [0.2, 0.2],
      [0.6, 0.2],
      [0.6, 0.6],
      [0.2, 0.6],
      [0.2, 0.2],
    ])
    // A drawn line's vertex run is exactly its two endpoints.
    const line = shapeVertexRuns('line', [[0.1, 0.8], [0.6, 0.2]])!
    expect(line[0]).toEqual([
      [0.1, 0.8],
      [0.6, 0.2],
    ])
  })

  test('lasso captures shapes by outline points', () => {
    const rect = mkShape(1, 'rect', [0.2, 0.2], [0.6, 0.6])
    const loop = [
      [0.1, 0.1],
      [0.7, 0.1],
      [0.7, 0.7],
      [0.1, 0.7],
    ]
    expect(lassoSelect([rect], loop).map((s) => s.id)).toEqual([rect.id])
    // A lasso that misses the outline (only encloses empty interior... for a
    // closed shape the outline runs along the loop, so use a shifted box).
    const tight = [
      [0.3, 0.3],
      [0.5, 0.3],
      [0.5, 0.5],
      [0.3, 0.5],
    ]
    expect(lassoSelect([rect], tight)).toEqual([])
  })
})

describe('text geometry', () => {
  test('bbox covers every line and is padded by the anchor', () => {
    const b = textBBox([0.2, 0.3], 'F = ma', 0.02)
    expect(b[0]).toBeCloseTo(0.2, 10)
    expect(b[1]).toBeCloseTo(0.3, 10)
    // 6 chars * 0.02 * 0.62 wide, one line * 1.3 * 0.02 tall.
    expect(b[2]).toBeCloseTo(0.2 + 6 * 0.02 * 0.62, 5)
    expect(b[3]).toBeCloseTo(0.3 + 1 * 0.02 * 1.3, 5)
    const two = textBBox([0.2, 0.3], 'line one\nlonger line two', 0.02)
    expect(two[3] - two[1]).toBeCloseTo(2 * 0.02 * 1.3, 5)
  })

  test('sanitize keeps shapes and texts, repairs bad fields', () => {
    const shape = sanitizeStroke(
      { tool: 'shape', shape: 'nope', pts: [[0.1, 0.1], [0.4, 0.4]], color: '#ff0000', size: 0.004 },
      1,
    )
    expect(shape?.tool).toBe('shape')
    expect(shape?.shape).toBe('rect') // repaired to the fallback
    expect(shape?.pts.length).toBe(2)
    expect(shape?.fill).toBe(false)

    const text = sanitizeStroke(
      { tool: 'text', text: '  hello  ', pts: [[0.2, 0.3]], fontSize: 99 },
      2,
    )
    expect(text?.tool).toBe('text')
    expect(text?.text).toBe('hello')
    expect(text?.fontSize).toBe(0.02) // out-of-range size repaired
    expect(text?.bbox[0]).toBeCloseTo(0.2, 5)

    // A text without usable content is dropped entirely.
    expect(sanitizeStroke({ tool: 'text', text: '   ', pts: [[0.2, 0.3]] }, 1)).toBeNull()
  })

  test('replaceStroke swaps edited text in place, undo restores the old note', () => {
    const e = new InkEngine()
    const before = sanitizeStroke({ tool: 'text', text: 'first', pts: [[0.2, 0.2]], fontSize: 0.02 }, 1)!
    const after = sanitizeStroke({ tool: 'text', text: 'second', pts: [[0.2, 0.2]], fontSize: 0.02 }, 1)!
    e.addStroke(before)
    e.replaceStroke(before, after)
    expect(e.pageStrokes(1)).toEqual([after])
    expect(e.canUndo).toBe(true)
    e.undo()
    expect(e.pageStrokes(1)).toEqual([before])
    e.redo()
    expect(e.pageStrokes(1)).toEqual([after])
  })

  test('clearAll wipes every page as one undo step', () => {
    const e = new InkEngine()
    const a = mkStroke(1, [[0.1, 0.1]])
    const b = mkStroke(2, [[0.2, 0.2]])
    const c = mkStroke(5, [[0.3, 0.3]])
    e.addStroke(a)
    e.addStroke(b)
    e.addStroke(c)
    e.clearAll()
    expect(e.strokeCount()).toBe(0)
    e.undo()
    expect(e.pageStrokes(1)).toEqual([a])
    expect(e.pageStrokes(2)).toEqual([b])
    expect(e.pageStrokes(5)).toEqual([c])
  })
})
