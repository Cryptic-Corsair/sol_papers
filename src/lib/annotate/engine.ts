/*
 * InkEngine — the annotation document model. Framework-agnostic, no DOM:
 * it holds the strokes, the undo/redo history and the selection, and bumps a
 * revision number whenever anything changes so React layers can re-render
 * exactly when needed.
 *
 * Undo model: every mutation is an operation object carrying everything
 * needed to invert it (full stroke objects and original array indexes, so
 * undo restores the exact stacking order, not just membership). An eraser
 * sweep opened with beginBatch()/endBatch() merges into one undo step, the
 * way a single pencil rub-out should feel. Editing a text note replaces the
 * old stroke with the new one as a single undoable step.
 *
 * Two revision counters:
 * - rev        bumps on every change, including selection-only changes;
 * - contentRev bumps only when ink actually changes (add/erase/move/clear/
 *   load), which is what triggers persistence. Moving the selection
 *   around must not rewrite storage.
 */

import type { PaperInk, Stroke } from './types'
import { asShapeKind } from './types'
import { shapeOutlinePts, strokeBBox, textBBox } from './geometry'

const MAX_HISTORY = 100
const MAX_TEXT_CHARS = 2000

type Op =
  | { kind: 'add'; stroke: Stroke }
  | { kind: 'addMany'; strokes: Stroke[] }
  | { kind: 'erase'; items: Array<{ stroke: Stroke; page: number; index: number }> }
  | { kind: 'move'; strokes: Stroke[]; dx: number; dy: number }
  | { kind: 'clear'; page: number; items: Array<{ stroke: Stroke; index: number }> }
  | {
      kind: 'clearAll'
      pages: Array<{ page: number; items: Array<{ stroke: Stroke; index: number }> }>
    }
  | { kind: 'replace'; oldStroke: Stroke; newStroke: Stroke; index: number }
  | { kind: 'editMany'; before: Stroke[]; after: Stroke[] }

const EMPTY: Stroke[] = []

/**
 * Defensive validation for marks coming back from storage. Old records
 * (freehand-only builds) load unchanged; shape and text fields are
 * validated, repaired where possible, and dropped when unfixable.
 */
export function sanitizeStroke(raw: unknown, fallbackPage: number): Stroke | null {
  if (!raw || typeof raw !== 'object') return null
  const s = raw as Partial<Stroke>
  const page = Number.isInteger(s.page) && (s.page as number) >= 1 ? (s.page as number) : fallbackPage
  if (!Array.isArray(s.pts) || s.pts.length === 0) return null
  const pts: number[][] = []
  for (const p of s.pts) {
    if (!Array.isArray(p) || p.length < 2) continue
    const x = Number(p[0])
    const y = Number(p[1])
    const pr = p.length > 2 ? Number(p[2]) : 0.5
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue
    pts.push([
      Math.round(x * 10000) / 10000,
      Math.round(y * 10000) / 10000,
      Math.min(1, Math.max(0, Number.isFinite(pr) ? Math.round(pr * 100) / 100 : 0.5)),
    ])
  }
  if (pts.length === 0) return null

  const color = typeof s.color === 'string' && /^#[0-9a-f]{3,8}$/i.test(s.color) ? s.color : '#1f1d1a'
  const rawSize = Number(s.size)
  const size = Number.isFinite(rawSize) && rawSize > 0 && rawSize < 0.5 ? rawSize : 0.005
  const id = typeof s.id === 'string' && s.id ? s.id : `ink-${page}-${Math.random().toString(36).slice(2)}`

  if (s.tool === 'shape') {
    const kind = asShapeKind(s.shape)
    if (pts.length < 2) return null
    const shapePts = [pts[0], pts[pts.length - 1]]
    // Bounds come from the full outline, so arrowhead barbs stay hittable
    // even though they can poke past the drag box.
    const w = size > 0.002 ? size : 0.004
    const stroke: Stroke = {
      id,
      page,
      tool: 'shape',
      color,
      size: w,
      sim: false,
      pts: shapePts,
      bbox: strokeBBox(shapeOutlinePts(kind, shapePts), w),
      shape: kind,
      dashed: s.dashed === true,
      fill: s.fill === true,
    }
    return stroke
  }

  if (s.tool === 'text') {
    const text = typeof s.text === 'string' ? s.text.trim().slice(0, MAX_TEXT_CHARS) : ''
    if (!text) return null
    const fontSize =
      Number.isFinite(s.fontSize as number) && (s.fontSize as number) > 0.004 && (s.fontSize as number) < 0.2
        ? (s.fontSize as number)
        : 0.02
    const anchor = [pts[0][0], pts[0][1]]
    return {
      id,
      page,
      tool: 'text',
      color,
      size: 0.002,
      sim: false,
      pts: [anchor],
      bbox: textBBox(anchor, text, fontSize),
      text,
      fontSize,
    }
  }

  // Freehand: pen (default) or highlighter.
  const tool = s.tool === 'highlighter' ? 'highlighter' : 'pen'
  return {
    id,
    page,
    tool,
    color,
    size: Number.isFinite(rawSize) && rawSize > 0 && rawSize < 0.5 ? rawSize : tool === 'pen' ? 0.005 : 0.04,
    sim: s.sim !== false,
    pts,
    bbox: strokeBBox(pts, Number.isFinite(rawSize) && rawSize > 0 ? rawSize : 0.005),
  }
}

export class InkEngine {
  private pages = new Map<number, Stroke[]>()
  private byId = new Map<string, Stroke>()
  private undoStack: Op[] = []
  private redoStack: Op[] = []
  private batch: Extract<Op, { kind: 'erase' }> | null = null
  private selection = new Set<string>()
  /** In-memory clipboard for copied annotation marks. */
  private clipboard: Stroke[] = []
  private pasteCount = 0
  /**
   * The closed polygon the current selection was lassoed with, in page
   * space. Pure session UI state: it rides on the engine so the per-page
   * ink layers can paint the marching ants without extra plumbing, but it
   * is never persisted and never enters the undo history.
   */
  private selectionLoop: number[][] | null = null
  private listeners = new Set<() => void>()

  /** Bumped on every change (content or selection). */
  rev = 0
  /** Bumped only when persisted ink changes. */
  contentRev = 0

  subscribe = (fn: () => void): (() => void) => {
    this.listeners.add(fn)
    return () => {
      this.listeners.delete(fn)
    }
  }

  getSnapshot = (): number => this.rev

  private emit(content: boolean) {
    this.rev++
    if (content) this.contentRev++
    for (const fn of this.listeners) fn()
  }

  // ---------------------------------------------------------------- reading

  pageStrokes(page: number): Stroke[] {
    return this.pages.get(page) ?? EMPTY
  }

  allStrokes(): Stroke[] {
    const out: Stroke[] = []
    for (const list of this.pages.values()) out.push(...list)
    return out
  }

  strokeCount(): number {
    let n = 0
    for (const list of this.pages.values()) n += list.length
    return n
  }

  isEmpty(): boolean {
    return this.strokeCount() === 0
  }

  hasPageInk(page: number): boolean {
    return (this.pages.get(page)?.length ?? 0) > 0
  }

  get canUndo(): boolean {
    return this.undoStack.length > 0
  }

  get canRedo(): boolean {
    return this.redoStack.length > 0
  }

  /** Whether copied annotation marks are ready to paste. */
  get hasClipboard(): boolean {
    return this.clipboard.length > 0
  }

  // -------------------------------------------------------------- mutation

  private pageList(page: number): Stroke[] {
    let list = this.pages.get(page)
    if (!list) {
      list = []
      this.pages.set(page, list)
    }
    return list
  }

  private removeStrokeRef(stroke: Stroke) {
    const list = this.pages.get(stroke.page)
    if (!list) return
    const i = list.indexOf(stroke)
    if (i >= 0) list.splice(i, 1)
    if (list.length === 0) this.pages.delete(stroke.page)
    this.byId.delete(stroke.id)
    this.selection.delete(stroke.id)
  }

  addStroke(stroke: Stroke) {
    this.pageList(stroke.page).push(stroke)
    this.byId.set(stroke.id, stroke)
    this.undoStack.push({ kind: 'add', stroke })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  /** Add several strokes (a duplicated selection) as ONE undoable step. */
  addStrokes(strokes: Stroke[]) {
    if (strokes.length === 0) return
    for (const stroke of strokes) {
      this.pageList(stroke.page).push(stroke)
      this.byId.set(stroke.id, stroke)
    }
    this.undoStack.push({ kind: 'addMany', strokes: [...strokes] })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  /**
   * Duplicate the current selection: deep copies nudged down-right, selected
   * in place of the originals, undoable as one step.
   */
  duplicateSelection(): void {
    const strokes = this.selectedStrokes()
    if (strokes.length === 0) return
    const clones = strokes.map((s) => this.cloneStroke(s, 0.012, 0.012))
    this.addStrokes(clones)
    this.selectionLoop = null
    this.selection = new Set(clones.map((s) => s.id))
    this.emit(false)
  }

  /** Copy a stroke for undo history without sharing its mutable geometry. */
  private snapshotStroke(stroke: Stroke): Stroke {
    return {
      ...stroke,
      pts: stroke.pts.map((point) => [...point]),
      bbox: [stroke.bbox[0], stroke.bbox[1], stroke.bbox[2], stroke.bbox[3]],
    }
  }

  /** Restore an edited snapshot while preserving the live stroke object. */
  private restoreStrokeSnapshots(snapshots: Stroke[]) {
    for (const snapshot of snapshots) {
      const current = this.byId.get(snapshot.id)
      if (!current) continue
      Object.assign(current, this.snapshotStroke(snapshot))
    }
  }

  /** Record a selection edit as one atomic undoable operation. */
  private editSelection(edit: (stroke: Stroke) => void) {
    const selected = this.selectedStrokes()
    if (selected.length === 0) return
    const before = selected.map((stroke) => this.snapshotStroke(stroke))
    selected.forEach(edit)
    const after = selected.map((stroke) => this.snapshotStroke(stroke))
    this.undoStack.push({ kind: 'editMany', before, after })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  /** Uniformly resize the selected group around its visual centre. */
  scaleSelection(factor: number): void {
    if (!Number.isFinite(factor) || factor <= 0 || Math.abs(factor - 1) < 0.0001) return
    const selected = this.selectedStrokes()
    if (selected.length === 0) return
    let x0 = Infinity
    let y0 = Infinity
    let x1 = -Infinity
    let y1 = -Infinity
    for (const stroke of selected) {
      x0 = Math.min(x0, stroke.bbox[0])
      y0 = Math.min(y0, stroke.bbox[1])
      x1 = Math.max(x1, stroke.bbox[2])
      y1 = Math.max(y1, stroke.bbox[3])
    }
    const cx = (x0 + x1) / 2
    const cy = (y0 + y1) / 2
    const safeFactor = Math.max(0.7, Math.min(1.3, factor))

    this.editSelection((stroke) => {
      for (const point of stroke.pts) {
        point[0] = Math.round((cx + (point[0] - cx) * safeFactor) * 10000) / 10000
        point[1] = Math.round((cy + (point[1] - cy) * safeFactor) * 10000) / 10000
      }
      stroke.size = Math.max(0.001, Math.min(0.3, stroke.size * safeFactor))
      if (stroke.tool === 'shape') {
        stroke.bbox = strokeBBox(shapeOutlinePts(stroke.shape ?? 'rect', stroke.pts), stroke.size)
      } else if (stroke.tool === 'text') {
        stroke.fontSize = Math.max(0.006, Math.min(0.18, (stroke.fontSize ?? 0.02) * safeFactor))
        stroke.bbox = textBBox(stroke.pts[0], stroke.text ?? '', stroke.fontSize)
      } else {
        stroke.bbox = strokeBBox(stroke.pts, stroke.size)
      }
    })
  }

  /** Change the colour of every selected mark as one undoable operation. */
  recolorSelection(color: string): void {
    if (!/^#[0-9a-f]{3,8}$/i.test(color)) return
    this.editSelection((stroke) => {
      stroke.color = color
    })
  }

  /** Snapshot the current selection into the reader's in-memory clipboard. */
  copySelection(): boolean {
    const selected = this.selectedStrokes()
    if (selected.length === 0) return false
    this.clipboard = selected.map((s) => ({
      ...s,
      pts: s.pts.map((p) => [...p]),
      bbox: [s.bbox[0], s.bbox[1], s.bbox[2], s.bbox[3]] as Stroke['bbox'],
    }))
    this.pasteCount = 0
    this.emit(false)
    return true
  }

  /** Cut is a copy followed by one grouped, undoable removal. */
  cutSelection(): boolean {
    if (!this.copySelection()) return false
    this.deleteSelection()
    return true
  }

  /** Paste copied marks as one undoable group; repeated pastes step diagonally. */
  pasteSelection(page?: number): boolean {
    if (this.clipboard.length === 0) return false
    const targetPage = page ?? this.selectedStrokes()[0]?.page ?? this.clipboard[0].page
    this.pasteCount += 1
    const offset = 0.018 * this.pasteCount
    const clones = this.clipboard.map((s) => this.cloneStroke(s, offset, offset, targetPage))
    this.addStrokes(clones)
    this.selectionLoop = null
    this.selection = new Set(clones.map((s) => s.id))
    this.emit(false)
    return true
  }

  private cloneStroke(stroke: Stroke, dx: number, dy: number, page = stroke.page): Stroke {
    const round = (value: number) => Math.round(value * 10000) / 10000
    return {
      ...stroke,
      id: newStrokeId(),
      page,
      pts: stroke.pts.map((p) => [round(p[0] + dx), round(p[1] + dy), ...p.slice(2)]),
      bbox: [
        round(stroke.bbox[0] + dx),
        round(stroke.bbox[1] + dy),
        round(stroke.bbox[2] + dx),
        round(stroke.bbox[3] + dy),
      ],
    }
  }

  /** Open a merged undo batch for an eraser sweep (pointerdown → pointerup). */
  beginEraseBatch() {
    this.batch = { kind: 'erase', items: [] }
  }

  /** Close the batch; erases collected inside become one undo step. */
  endEraseBatch() {
    const b = this.batch
    this.batch = null
    if (!b || b.items.length === 0) return
    this.undoStack.push(b)
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
  }

  /** Remove one stroke now (merged into the open erase batch if any). */
  eraseStroke(stroke: Stroke) {
    const list = this.pages.get(stroke.page)
    if (!list) return
    const index = list.indexOf(stroke)
    if (index < 0) return
    list.splice(index, 1)
    if (list.length === 0) this.pages.delete(stroke.page)
    this.byId.delete(stroke.id)
    this.selection.delete(stroke.id)
    const item = { stroke, page: stroke.page, index }
    if (this.batch) {
      this.batch.items.push(item)
    } else {
      this.undoStack.push({ kind: 'erase', items: [item] })
      if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    }
    this.redoStack.length = 0
    this.emit(true)
  }

  /**
   * Swap an edited mark (a re-typed text note) for its new version in one
   * undoable step, keeping its stacking position.
   */
  replaceStroke(oldStroke: Stroke, newStroke: Stroke) {
    const list = this.pages.get(oldStroke.page)
    if (!list) return
    const index = list.indexOf(oldStroke)
    if (index < 0) return
    list[index] = newStroke
    this.byId.delete(oldStroke.id)
    this.selection.delete(oldStroke.id)
    this.byId.set(newStroke.id, newStroke)
    this.undoStack.push({ kind: 'replace', oldStroke, newStroke, index })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  /** Translate strokes by (dx, dy) page units; strokes are mutated in place. */
  moveStrokes(strokes: Stroke[], dx: number, dy: number) {
    if (strokes.length === 0 || (dx === 0 && dy === 0)) return
    this.moveStrokesQuiet(strokes, dx, dy)
    this.undoStack.push({ kind: 'move', strokes: [...strokes], dx, dy })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  clearPage(page: number) {
    const list = this.pages.get(page)
    if (!list || list.length === 0) return
    // Recorded in REMOVAL order (descending index) so undo can replay the
    // removals backwards, exactly like sequential erases.
    const items = list.map((stroke, index) => ({ stroke, index })).reverse()
    for (const s of list) {
      this.byId.delete(s.id)
      this.selection.delete(s.id)
    }
    this.pages.delete(page)
    this.undoStack.push({ kind: 'clear', page, items })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  /** Erase every page's ink as ONE undoable step. */
  clearAll() {
    const touched = [...this.pages.keys()].sort((a, b) => a - b)
    if (touched.length === 0) return
    const pages = touched.map((page) => {
      const list = this.pages.get(page)!
      const items = list.map((stroke, index) => ({ stroke, index })).reverse()
      for (const s of list) {
        this.byId.delete(s.id)
        this.selection.delete(s.id)
      }
      return { page, items }
    })
    this.pages.clear()
    this.undoStack.push({ kind: 'clearAll', pages })
    if (this.undoStack.length > MAX_HISTORY) {
      this.undoStack.splice(0, this.undoStack.length - MAX_HISTORY)
    }
    this.redoStack.length = 0
    this.emit(true)
  }

  // ------------------------------------------------------------- undo/redo

  undo() {
    const op = this.undoStack.pop()
    if (!op) return
    switch (op.kind) {
      case 'add':
        this.removeStrokeRef(op.stroke)
        break
      case 'addMany':
        for (const s of op.strokes) this.removeStrokeRef(s)
        break
      case 'erase':
        // Replay the removals backwards: each recorded index was exact at
        // its removal moment, so reverse-chronological splicing restores
        // the original stacking order precisely.
        for (const item of [...op.items].reverse()) {
          const list = this.pageList(item.page)
          const at = Math.min(item.index, list.length)
          list.splice(at, 0, item.stroke)
          this.byId.set(item.stroke.id, item.stroke)
        }
        break
      case 'editMany':
        this.restoreStrokeSnapshots(op.before)
        break
      case 'move':
        for (const s of op.strokes) {
          for (const p of s.pts) {
            p[0] = Math.round((p[0] - op.dx) * 10000) / 10000
            p[1] = Math.round((p[1] - op.dy) * 10000) / 10000
          }
          s.bbox = [s.bbox[0] - op.dx, s.bbox[1] - op.dy, s.bbox[2] - op.dx, s.bbox[3] - op.dy]
        }
        break
      case 'clear':
        for (const item of [...op.items].reverse()) {
          const list = this.pageList(op.page)
          const at = Math.min(item.index, list.length)
          list.splice(at, 0, item.stroke)
          this.byId.set(item.stroke.id, item.stroke)
        }
        break
      case 'clearAll':
        for (const { page, items } of [...op.pages].reverse()) {
          for (const item of [...items].reverse()) {
            const list = this.pageList(page)
            const at = Math.min(item.index, list.length)
            list.splice(at, 0, item.stroke)
            this.byId.set(item.stroke.id, item.stroke)
          }
        }
        break
      case 'replace': {
        const list = this.pageList(op.oldStroke.page)
        const at = Math.min(op.index, list.length)
        const currentIdx = list.indexOf(op.newStroke)
        if (currentIdx >= 0) list.splice(currentIdx, 1)
        list.splice(at, 0, op.oldStroke)
        this.byId.delete(op.newStroke.id)
        this.byId.set(op.oldStroke.id, op.oldStroke)
        break
      }
    }
    this.redoStack.push(op)
    this.emit(true)
  }

  redo() {
    const op = this.redoStack.pop()
    if (!op) return
    switch (op.kind) {
      case 'add': {
        const list = this.pageList(op.stroke.page)
        list.push(op.stroke)
        this.byId.set(op.stroke.id, op.stroke)
        break
      }
      case 'addMany': {
        for (const s of op.strokes) {
          const list = this.pageList(s.page)
          list.push(s)
          this.byId.set(s.id, s)
        }
        break
      }
      case 'erase':
        for (const item of op.items) this.removeStrokeRef(item.stroke)
        break
      case 'editMany':
        this.restoreStrokeSnapshots(op.after)
        break
      case 'move':
        this.moveStrokesQuiet(op.strokes, op.dx, op.dy)
        break
      case 'clear': {
        const list = this.pageList(op.page)
        for (const item of op.items) {
          const i = list.indexOf(item.stroke)
          if (i >= 0) list.splice(i, 1)
        }
        if (list.length === 0) this.pages.delete(op.page)
        break
      }
      case 'clearAll': {
        for (const { page, items } of op.pages) {
          const list = this.pages.get(page)
          if (!list) continue
          for (const item of items) {
            const i = list.indexOf(item.stroke)
            if (i >= 0) list.splice(i, 1)
            this.byId.delete(item.stroke.id)
            this.selection.delete(item.stroke.id)
          }
          if (list.length === 0) this.pages.delete(page)
        }
        break
      }
      case 'replace': {
        const list = this.pageList(op.newStroke.page)
        const currentIdx = list.indexOf(op.oldStroke)
        if (currentIdx >= 0) list.splice(currentIdx, 1)
        const at = Math.min(op.index, list.length)
        list.splice(at, 0, op.newStroke)
        this.byId.delete(op.oldStroke.id)
        this.byId.set(op.newStroke.id, op.newStroke)
        break
      }
    }
    this.undoStack.push(op)
    this.emit(true)
  }

  private moveStrokesQuiet(strokes: Stroke[], dx: number, dy: number) {
    for (const s of strokes) {
      for (const p of s.pts) {
        p[0] = Math.round((p[0] + dx) * 10000) / 10000
        p[1] = Math.round((p[1] + dy) * 10000) / 10000
      }
      s.bbox = [s.bbox[0] + dx, s.bbox[1] + dy, s.bbox[2] + dx, s.bbox[3] + dy]
    }
  }

  // ------------------------------------------------------------- selection

  selectedStrokes(): Stroke[] {
    const out: Stroke[] = []
    for (const id of this.selection) {
      const s = this.byId.get(id)
      if (s) out.push(s)
    }
    return out
  }

  /** The closed lasso polygon around the selection, or null. */
  selectionLoopPts(): number[][] | null {
    return this.selectionLoop
  }

  isSelected(stroke: Stroke): boolean {
    return this.selection.has(stroke.id)
  }

  setSelection(strokes: Stroke[]) {
    this.selection = new Set(strokes.map((s) => s.id))
    this.selectionLoop = null
    this.emit(false)
  }

  /** Select every annotation on one page (Ctrl/Cmd+A in annotate mode). */
  selectPage(page: number): void {
    this.setSelection(this.pageStrokes(page))
  }

  /** Attach (or drop) the lasso polygon for the current selection. */
  setSelectionLoop(loop: number[][] | null) {
    this.selectionLoop = loop
    this.emit(false)
  }

  /** Move the lasso polygon with the selection it encircles. */
  translateSelectionLoop(dx: number, dy: number) {
    if (!this.selectionLoop) return
    for (const p of this.selectionLoop) {
      p[0] = Math.round((p[0] + dx) * 10000) / 10000
      p[1] = Math.round((p[1] + dy) * 10000) / 10000
    }
    this.emit(false)
  }

  clearSelection() {
    if (this.selection.size === 0 && !this.selectionLoop) return
    this.selection = new Set()
    this.selectionLoop = null
    this.emit(false)
  }

  deleteSelection(): void {
    const selected = this.selectedStrokes()
    if (selected.length === 0) return

    // Remove from the end of each page so recorded indexes remain exact.
    const ordered = [...selected].sort((a, b) => {
      if (a.page !== b.page) return a.page - b.page
      return (this.pages.get(b.page)?.indexOf(b) ?? -1) - (this.pages.get(a.page)?.indexOf(a) ?? -1)
    })
    const items: Array<{ stroke: Stroke; page: number; index: number }> = []
    for (const stroke of ordered) {
      const list = this.pages.get(stroke.page)
      if (!list) continue
      const index = list.indexOf(stroke)
      if (index < 0) continue
      list.splice(index, 1)
      if (list.length === 0) this.pages.delete(stroke.page)
      this.byId.delete(stroke.id)
      this.selection.delete(stroke.id)
      items.push({ stroke, page: stroke.page, index })
    }
    if (items.length === 0) return

    this.selectionLoop = null
    this.undoStack.push({ kind: 'erase', items })
    if (this.undoStack.length > MAX_HISTORY) this.undoStack.shift()
    this.redoStack.length = 0
    this.emit(true)
  }

  // ------------------------------------------------------------------- i/o

  /**
   * Load a persisted record. Session strokes already on the board (drawn
   * before storage answered, a ~millisecond race) are kept and stacked on
   * top; the undo history stays valid because no existing stroke object is
   * replaced.
   */
  loadFrom(record: PaperInk | null) {
    const sessionStrokes = this.allStrokes()
    this.pages.clear()
    this.byId.clear()
    this.selectionLoop = null
    if (record) {
      for (const key of Object.keys(record.pages ?? {})) {
        const page = Number.parseInt(key, 10)
        if (!Number.isInteger(page) || page < 1) continue
        for (const raw of record.pages[key] ?? []) {
          const s = sanitizeStroke(raw, page)
          if (!s) continue
          s.page = page
          this.pageList(page).push(s)
          this.byId.set(s.id, s)
        }
      }
    }
    for (const s of sessionStrokes) {
      this.pageList(s.page).push(s)
      this.byId.set(s.id, s)
    }
    this.selection = new Set()
    this.emit(true)
  }

  toRecord(id: string, label: string): PaperInk {
    const pages: Record<string, Stroke[]> = {}
    for (const [page, list] of this.pages) {
      if (list.length > 0) pages[String(page)] = list
    }
    return { id, label, updatedAt: Date.now(), pages }
  }
}

/** Fresh id for a new stroke. */
export function newStrokeId(): string {
  const c = typeof crypto !== 'undefined' ? crypto : undefined
  if (c && typeof c.randomUUID === 'function') return c.randomUUID()
  return `ink-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}
