'use client'

/*
 * AnnotationSurface — pointer routing for the whole pages column.
 *
 * One wrapper around every page slot owns all pointer events; the per-page
 * ink layers are pure display (pointer-events:none). Central routing is what
 * makes the input rules coherent:
 *
 *  - Stylus + mouse always ink; a finger inks only in "any input" mode. In
 *    stylus mode a finger pans (single) or pans+zooms (two) — palm rejection.
 *  - Large-contact touches (palms, knuckles — width or height over 64 px)
 *    are ignored even in "any" mode; no resting hand can leave a mark.
 *  - A pen always preempts a finger: putting pen to paper mid-finger-stroke
 *    aborts the finger stroke; a palm landing during a pen stroke is ignored.
 *  - While a finger draws (any-input mode), a second finger aborts the stroke
 *    and the pair becomes a pan/zoom gesture — the standard note-app model.
 *  - A two-finger pinch maps onto the reader's zoom steps with hysteresis
 *    (20% distance change per step) and a cooldown, anchored at the fingers'
 *    midpoint. Single-finger panning gets a small fling with exponential
 *    decay.
 *  - The right mouse button (or pen barrel button) is always the eraser,
 *    like every desktop PDF annotator; holding Space turns a drag into a pan;
 *    the hand tool makes every pointer pan — the grab-and-scroll hand.
 *
 * Tool sessions:
 *  - lasso: drag anywhere to throw a freehand rope loop — it closes into an
 *    animated marching-ants ring, everything captured is tinted, and a small
 *    floating action bar (delete · duplicate · deselect) rides the selection.
 *    Dragging inside the loop moves the captured marks; tap picks a single
 *    mark; tap outside drops the selection. Touch lassos too (second finger
 *    still pans/zooms).
 *  - pen / highlighter: freehand streams (coalesced events, capped length).
 *  - shapes: drag between two corners; the primitive previews live; Shift
 *    squares the drag (perfect squares and circles).
 *  - text: a tap opens the inline editor (drag does nothing).
 *  - eraser: sweep removes whole marks (stroke mode) or fine details.
 *
 * Everything runs on refs — no React state updates at input frequency; the
 * live canvas receives gesture visuals through the per-page registry.
 */

import {
  memo,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
  type ReactNode,
  type RefObject,
} from 'react'
import { createPortal } from 'react-dom'
import type { InkEngine } from '@/lib/annotate/engine'
import { newStrokeId } from '@/lib/annotate/engine'
import {
  ERASER_RADIUS,
  ERASER_RADIUS_FINE,
  shapeIsSquareable,
  type InkPrefs,
  type ShapeKind,
  type Stroke,
} from '@/lib/annotate/types'
import {
  isLassoTap,
  lassoSelect,
  simplifyPath,
  pointInBBox,
  pointInPolygon,
  shapeOutlinePts,
  snapShapeEnd,
  strokeBBox,
  strokeHit,
} from '@/lib/annotate/geometry'
import { InkRegistryContext, type InkHandle } from './ink-registry'
import { TextEditor, type TextEditorState } from './TextEditor'
import { ClipboardCopy, ClipboardPaste, Copy, Scissors, Trash2, X, Palette, Minus, Plus } from 'lucide-react'

const PINCH_UP = 1.2 // distance must grow 20% for one zoom-in step
const PINCH_DOWN = 1 / PINCH_UP
const ZOOM_COOLDOWN_MS = 150
const FLING_FRICTION = 0.94
const FLING_MIN_V = 0.04 // px/ms
const MAX_POINTS = 3000 // safety cap for one pathological scribble
const LASSO_TAP_PX = 7
const LASSO_SAMPLE_PX = 1.75
const MAX_LASSO_POINTS = 4000
const TAP_HIT_R = 0.008
const TOUCH_TAP_PX = 7 // a touch drag shorter than this is a tap
const PALM_CONTACT_PX = 64 // contacts wider than this are palms, not fingers
const MIN_SHAPE_LEN = 0.004 // drags shorter than this discard the shape
/** Open, direction-carrying shapes that benefit from angle snapping. */
const SNAP_KINDS = new Set(['line', 'arrow', 'doubleArrow'])

/**
 * Where a shape drag currently ends. Open direction-carrying shapes (line,
 * arrows) snap their free end onto a 15° angle while the drag stays close
 * to one — enabled in the shapes drawer or forced with Shift on desktop.
 * Whether the current drag snaps was fixed at pointerdown (shapeSnapRef).
 */
function shapeDragEnd(
  kind: ShapeKind | undefined,
  start: number[],
  u: number,
  v: number,
  snap: boolean,
  square: boolean,
): [number, number] {
  let end: [number, number] = [u, v]
  if (kind && SNAP_KINDS.has(kind) && snap) {
    end = snapShapeEnd(start[0], start[1], u, v)
  }
  // Shift squares the drag box: perfect squares, circles, upright stars.
  if (square && kind && shapeIsSquareable(kind)) {
    return squareBoxEnd(start, end[0], end[1])
  }
  return end
}

/** Grow the drag box from its start corner to a square (dominant axis wins). */
function squareBoxEnd(a: number[], u: number, v: number): [number, number] {
  const dx = u - a[0]
  const dy = v - a[1]
  const s = Math.max(Math.abs(dx), Math.abs(dy))
  return [a[0] + Math.sign(dx || 1) * s, a[1] + Math.sign(dy || 1) * s]
}

interface PointerInfo {
  x: number
  y: number
  type: string
  page: number | null
  pageEl: HTMLElement | null
  passive: boolean
}

type Session =
  | {
      kind: 'draw'
      pointerId: number
      page: number
      pageEl: HTMLElement
      type: string
      stroke: Stroke
    }
  | { kind: 'erase'; pointerId: number; page: number; pageEl: HTMLElement; type: string }
  | {
      kind: 'lasso'
      pointerId: number
      page: number
      pageEl: HTMLElement
      type: string
      path: number[][]
      startClientX: number
      startClientY: number
      additive: boolean
    }
  | {
      kind: 'moveSel'
      pointerId: number
      page: number
      pageEl: HTMLElement
      type: string
      start: { u: number; v: number }
      strokes: Stroke[]
      dx: number
      dy: number
      moved: boolean
    }
  | {
      kind: 'pan'
      pointerId: number
      type: string
      lastX: number
      lastY: number
      vx: number
      vy: number
      lastT: number
      /** select-tool touch pans remember their start for tap detection. */
      tap?: { page: number; x: number; y: number }
    }
  | { kind: 'gesture' }

interface AnnotationSurfaceProps {
  engine: InkEngine
  prefs: InkPrefs
  active: boolean
  renderWidth: number
  scrollHostRef: RefObject<HTMLDivElement | null>
  onZoomAt: (clientX: number, clientY: number, dir: 1 | -1) => void
  /** Tells the reader whether the inline text editor is open, so Escape
   *  can commit the note instead of closing panels or the reader. */
  onEditorOpenChange?: (open: boolean) => void
  children: ReactNode
}

export const AnnotationSurface = memo(function AnnotationSurface({
  engine,
  prefs,
  active,
  renderWidth,
  scrollHostRef,
  onZoomAt,
  onEditorOpenChange,
  children,
}: AnnotationSurfaceProps) {
  const wrapRef = useRef<HTMLDivElement>(null)
  const ringRef = useRef<HTMLDivElement>(null)
  const pointersRef = useRef(new Map<number, PointerInfo>())
  const sessionRef = useRef<Session | null>(null)
  const gestureIdsRef = useRef(new Set<number>())
  const gestureMidRef = useRef({ x: 0, y: 0 })
  const gestureDistRef = useRef(0)
  const lastZoomRef = useRef(0)
  const flingRef = useRef(0)
  const prefsRef = useRef(prefs)
  const activeRef = useRef(active)
  const engineRef = useRef(engine)
  const activePageRef = useRef<number | null>(null)
  const spacePanRef = useRef(false)
  /** Whether the in-flight shape drag snaps (fixed at pointerdown). */
  const shapeSnapRef = useRef(false)
  /** Whether the in-flight shape drag squares to a perfect box (Shift). */
  const shapeSquareRef = useRef(false)
  // Latest values for the event handlers (handlers only run after commit).
  useEffect(() => {
    prefsRef.current = prefs
    activeRef.current = active
    engineRef.current = engine
  }, [prefs, active, engine])

  // ---- inline text editor --------------------------------------------------
  const [editor, setEditor] = useState<TextEditorState | null>(null)
  const editorRef = useRef<TextEditorState | null>(null)
  editorRef.current = editor
  const commitEditorRef = useRef<((commit: boolean) => void) | null>(null)

  useEffect(() => {
    onEditorOpenChange?.(editor !== null)
    return () => onEditorOpenChange?.(false)
  }, [editor, onEditorOpenChange])

  const openEditor = useCallback((state: TextEditorState) => {
    setEditor(state)
  }, [])
  const closeEditor = useCallback(() => {
    setEditor(null)
  }, [])

  // ---- per-page ink layer registry --------------------------------------
  const handlesRef = useRef(new Map<number, InkHandle>())
  const register = useCallback((page: number, handle: InkHandle | null) => {
    if (handle) handlesRef.current.set(page, handle)
    else handlesRef.current.delete(page)
  }, [])
  const registryValue = useMemo(() => ({ register }), [register])

  const handleFor = (page: number): InkHandle | null => handlesRef.current.get(page) ?? null

  // ---- fling --------------------------------------------------------------
  const stopFling = () => {
    if (flingRef.current) {
      cancelAnimationFrame(flingRef.current)
      flingRef.current = 0
    }
  }

  const startFling = (vx: number, vy: number) => {
    stopFling()
    if (Math.hypot(vx, vy) < FLING_MIN_V) return
    const host = scrollHostRef.current
    if (!host) return
    let last = performance.now()
    const step = (now: number) => {
      const dt = Math.min(now - last, 64)
      last = now
      host.scrollBy(-vx * dt, -vy * dt)
      const decay = Math.pow(FLING_FRICTION, dt / 16)
      vx *= decay
      vy *= decay
      if (Math.hypot(vx, vy) >= FLING_MIN_V) {
        flingRef.current = requestAnimationFrame(step)
      } else {
        flingRef.current = 0
      }
    }
    flingRef.current = requestAnimationFrame(step)
  }

  // A fling is a transient animation, not a session. Cancel it on unmount as
  // well as on the next pointer-down or when annotate mode is left.
  useEffect(() => () => {
    if (flingRef.current) cancelAnimationFrame(flingRef.current)
    flingRef.current = 0
  }, [])

  // ---- session lifecycle ----------------------------------------------------
  const commitDraw = (s: Extract<Session, { kind: 'draw' }>) => {
    const stroke = s.stroke
    if (stroke.pts.length === 0) return
    if (stroke.tool === 'shape') {
      if (stroke.pts.length < 2) return
      const end = stroke.pts[stroke.pts.length - 1]
      const dx = end[0] - stroke.pts[0][0]
      const dy = end[1] - stroke.pts[0][1]
      if (Math.hypot(dx, dy) < MIN_SHAPE_LEN) return
      stroke.pts = [stroke.pts[0], end]
      stroke.bbox = strokeBBox(shapeOutlinePts(stroke.shape ?? 'rect', stroke.pts), stroke.size)
    } else {
      stroke.bbox = strokeBBox(stroke.pts, stroke.size)
    }
    engineRef.current.addStroke(stroke)
  }

  const abortSession = () => {
    const s = sessionRef.current
    sessionRef.current = null
    if (!s) return
    if (s.kind === 'erase') engineRef.current.endEraseBatch()
    if (s.kind === 'moveSel' || s.kind === 'draw' || s.kind === 'lasso') {
      handleFor(s.page)?.setHidden(null)
      handleFor(s.page)?.renderLive(null)
    }
    if (s.kind === 'gesture') gestureIdsRef.current = new Set()
  }

  // ---- gesture helpers -------------------------------------------------------
  const gestureMembers = (): Array<{ id: number; info: PointerInfo }> => {
    const out: Array<{ id: number; info: PointerInfo }> = []
    for (const id of gestureIdsRef.current) {
      const info = pointersRef.current.get(id)
      if (info) out.push({ id, info })
    }
    return out
  }

  const updateGestureBaseline = () => {
    const members = gestureMembers()
    if (members.length < 2) return
    const { info: a } = members[0]
    const { info: b } = members[1]
    gestureMidRef.current = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }
    gestureDistRef.current = Math.hypot(a.x - b.x, a.y - b.y)
  }

  const enterGesture = (firstId: number, secondId: number) => {
    abortSession()
    gestureIdsRef.current = new Set([firstId, secondId])
    sessionRef.current = { kind: 'gesture' }
    updateGestureBaseline()
  }

  // ---- session start ---------------------------------------------------------
  const startPan = (
    e: React.PointerEvent<HTMLDivElement>,
    tap?: { page: number; x: number; y: number },
  ) => {
    sessionRef.current = {
      kind: 'pan',
      pointerId: e.pointerId,
      type: e.pointerType,
      lastX: e.clientX,
      lastY: e.clientY,
      vx: 0,
      vy: 0,
      lastT: performance.now(),
      tap,
    }
  }

  /** Topmost mark under a point (stacking order = insertion order). */
  const topHit = (page: number, u: number, v: number, radius: number): Stroke | null => {
    const list = engineRef.current.pageStrokes(page)
    for (let i = list.length - 1; i >= 0; i--) {
      if (strokeHit(list[i], u, v, radius)) return list[i]
    }
    return null
  }

  const startNewSession = (e: React.PointerEvent<HTMLDivElement>, pageEl: HTMLElement | null, page: number | null) => {
    const { tool, inputMode } = prefsRef.current
    const type = e.pointerType

    // Right mouse button / pen barrel = the eraser, whatever the tool.
    if (type === 'mouse' && (e.button === 2 || e.button === 5)) {
      if (page == null || !pageEl) return
      sessionRef.current = { kind: 'erase', pointerId: e.pointerId, page, pageEl, type }
      engineRef.current.beginEraseBatch()
      eraseAt(e)
      return
    }

    // Space held: mouse/pen drags pan instead of inking.
    if (spacePanRef.current && (type === 'mouse' || type === 'pen') && e.button === 0) {
      startPan(e)
      return
    }

    // Touch input never inks in stylus mode; huge contacts are palms even
    // in "any" mode. Fingers pan (single) / pinch-zoom (pair) and tap-select.
    if (type === 'touch') {
      const contact = Math.max(e.width || 0, e.height || 0)
      if (contact > PALM_CONTACT_PX) {
        const info = pointersRef.current.get(e.pointerId)
        if (info) info.passive = true
        return
      }
      if (inputMode !== 'any') {
        startPan(e, page != null ? { page, x: e.clientX, y: e.clientY } : undefined)
        return
      }
      // Finger drawing is allowed ("any" mode): fall through to the tools.
    }
    if (page == null || !pageEl) {
      // Off-paper (the gaps between pages): a finger pans, others do nothing.
      if (type === 'touch') startPan(e)
      return
    }

    // The hand tool: any pointer grabs and pans the paper — the classic
    // grab-and-scroll hand, never an inking device.
    if (tool === 'hand') {
      startPan(e)
      return
    }

    if (tool === 'pen' || tool === 'pen2' || tool === 'highlighter') {
      const sim = !(type === 'pen' && e.pressure > 0)
      const { penColor, penSize, pen2Color, pen2Size, hlColor, hlSize } = prefsRef.current
      const isPen2 = tool === 'pen2'
      const isHighlighter = tool === 'highlighter'
      const stroke: Stroke = {
        id: newStrokeId(),
        page,
        // Pen 2 renders exactly like pen 1 — only the nib differs. The
        // highlighter is its own stroke kind: constant width, translucent
        // marker paint (see render.ts).
        tool: isHighlighter ? 'highlighter' : 'pen',
        color: isHighlighter ? hlColor : isPen2 ? pen2Color : penColor,
        size: isHighlighter ? hlSize : isPen2 ? pen2Size : penSize,
        sim,
        pts: [],
        bbox: [0, 0, 0, 0],
      }
      sessionRef.current = { kind: 'draw', pointerId: e.pointerId, page, pageEl, type, stroke }
      appendDrawPoint(e)
      return
    }
    if (tool === 'shapes') {
      const { shape, shapeStyle, shapeFill, shapeSize, shapeSnap, shapeColor } = prefsRef.current
      const handle = handleFor(page)
      const pt = handle?.clientToPage(e.clientX, e.clientY)
      if (!pt) return
      shapeSnapRef.current = shapeSnap || !!e.shiftKey
      shapeSquareRef.current = !!e.shiftKey
      const p = [Math.round(pt.u * 10000) / 10000, Math.round(pt.v * 10000) / 10000, 0.5]
      const stroke: Stroke = {
        id: newStrokeId(),
        page,
        tool: 'shape',
        color: shapeColor,
        size: shapeSize,
        sim: false,
        pts: [p, [...p]],
        bbox: [p[0], p[1], p[0], p[1]],
        shape,
        dashed: shapeStyle === 'dashed',
        fill: shapeFill,
      }
      sessionRef.current = { kind: 'draw', pointerId: e.pointerId, page, pageEl, type, stroke }
      handle?.renderLive({ stroke })
      return
    }
    if (tool === 'eraser') {
      sessionRef.current = { kind: 'erase', pointerId: e.pointerId, page, pageEl, type }
      engineRef.current.beginEraseBatch()
      eraseAt(e)
      return
    }
    if (tool === 'text') {
      // Text placement happens on release; drags do nothing.
      const handle = handleFor(page)
      const pt = handle?.clientToPage(e.clientX, e.clientY)
      if (!pt) return
      sessionRef.current = {
        kind: 'pan',
        pointerId: e.pointerId,
        type,
        lastX: e.clientX,
        lastY: e.clientY,
        vx: 0,
        vy: 0,
        lastT: performance.now(),
        tap: { page, x: e.clientX, y: e.clientY },
      }
      return
    }
    // Lasso tool. Dragging throws a freehand rope loop (pen, mouse AND
    // finger — the lasso is a capture gesture, not ink); dragging inside an
    // existing loop moves the capture; tapping picks one mark; tapping
    // empty paper drops the selection.
    const handle = handleFor(page)
    const pt = handle ? handle.clientToPage(e.clientX, e.clientY) : null
    if (!pt) return
    const sel = engineRef.current.selectedStrokes()
    const loop = engineRef.current.selectionLoopPts()
    // Inside the marching-ants loop the drag MOVES the group. Only when the
    // selection has no rope (tap pick, Select All) does the group box act as
    // the grab zone. The old union-bbox test also fired for looped
    // selections, which turned most of the page into a move zone and made
    // throwing a new rope over a big selection impossible.
    const insideGrabZone =
      sel.length > 0 &&
      sel[0].page === page &&
      (loop && loop.length > 2
        ? pointInPolygon(pt.u, pt.v, loop)
        : pointInBBox(pt.u, pt.v, unionBBox(sel), 0.008))
    if (!e.shiftKey && insideGrabZone) {
      sessionRef.current = {
        kind: 'moveSel',
        pointerId: e.pointerId,
        page,
        pageEl,
        type,
        start: pt,
        strokes: sel,
        dx: 0,
        dy: 0,
        moved: false,
      }
      handle?.setHidden(new Set(sel.map((s) => s.id)))
      return
    }
    const hit = topHit(page, pt.u, pt.v, TAP_HIT_R)
    if (hit && e.shiftKey) {
      const current = engineRef.current.selectedStrokes().filter((stroke) => stroke.page === page)
      const alreadySelected = current.some((stroke) => stroke.id === hit.id)
      engineRef.current.setSelection(
        alreadySelected ? current.filter((stroke) => stroke.id !== hit.id) : [...current, hit],
      )
      return
    }
    if (hit) {
      engineRef.current.setSelection([hit])
      sessionRef.current = {
        kind: 'moveSel',
        pointerId: e.pointerId,
        page,
        pageEl,
        type,
        start: pt,
        strokes: [hit],
        dx: 0,
        dy: 0,
        moved: false,
      }
      handle?.setHidden(new Set([hit.id]))
      return
    }
    // Keep the previous selection until this gesture commits. A pinch
    // interruption or pointer-cancel must not destroy an existing selection.
    sessionRef.current = {
      kind: 'lasso', pointerId: e.pointerId, page, pageEl, type,
      path: [[pt.u, pt.v]], startClientX: e.clientX, startClientY: e.clientY,
      additive: e.shiftKey,
    }
    handle?.renderLive({ lasso: [[pt.u, pt.v]] })
  }

  // ---- ink helpers ------------------------------------------------------------
  const coalesced = (e: React.PointerEvent<HTMLDivElement>): React.PointerEvent<HTMLDivElement>[] => {
    const native = e.nativeEvent as PointerEvent & { getCoalescedEvents?: () => PointerEvent[] }
    if (typeof native.getCoalescedEvents === 'function') {
      const events = native.getCoalescedEvents()
      if (events && events.length > 0) {
        return events as unknown as React.PointerEvent<HTMLDivElement>[]
      }
    }
    return [e]
  }

  const appendDrawPoint = (e: React.PointerEvent<HTMLDivElement>) => {
    const s = sessionRef.current
    if (!s || s.kind !== 'draw') return
    const handle = handleFor(s.page)
    if (!handle) return
    if (s.stroke.tool === 'shape') {
      const pt = handle.clientToPage(e.clientX, e.clientY)
      if (!pt) return
      const start = s.stroke.pts[0]
      const end = shapeDragEnd(s.stroke.shape, start, pt.u, pt.v, shapeSnapRef.current, shapeSquareRef.current || !!e.shiftKey)
      s.stroke.pts = [
        start,
        [Math.round(end[0] * 10000) / 10000, Math.round(end[1] * 10000) / 10000, 0.5],
      ]
      handle.renderLive({ stroke: s.stroke })
      return
    }
    for (const ev of coalesced(e)) {
      const pt = handle.clientToPage(ev.clientX, ev.clientY)
      if (!pt) continue
      const pressure = ev.pressure > 0 ? ev.pressure : 0.5
      const last = s.stroke.pts[s.stroke.pts.length - 1]
      if (last) {
        const dx = pt.u - last[0]
        const dy = pt.v - last[1]
        // Skip jitter that would render as nothing (sub-pixel in page units).
        if (dx * dx + dy * dy < 1e-8) continue
      }
      if (s.stroke.pts.length >= MAX_POINTS) break
      s.stroke.pts.push([
        Math.round(pt.u * 10000) / 10000,
        Math.round(pt.v * 10000) / 10000,
        Math.round(pressure * 100) / 100,
      ])
    }
    handle.renderLive({ stroke: s.stroke })
  }

  const eraseAt = (e: React.PointerEvent<HTMLDivElement>) => {
    const s = sessionRef.current
    if (!s || s.kind !== 'erase') return
    const handle = handleFor(s.page)
    if (!handle) return
    const radius = prefsRef.current.eraserMode === 'precision' ? ERASER_RADIUS_FINE : ERASER_RADIUS
    for (const ev of coalesced(e)) {
      const pt = handle.clientToPage(ev.clientX, ev.clientY)
      if (!pt) continue
      for (const stroke of engineRef.current.pageStrokes(s.page)) {
        if (strokeHit(stroke, pt.u, pt.v, radius)) {
          engineRef.current.eraseStroke(stroke)
        }
      }
    }
  }

  const appendLassoSample = (
    session: Extract<Session, { kind: 'lasso' }>,
    clientX: number,
    clientY: number,
    force = false,
  ): boolean => {
    const pt = handleFor(session.page)?.clientToPage(clientX, clientY)
    if (!pt) return false
    const last = session.path[session.path.length - 1]
    const pageWidth = Math.max(1, session.pageEl.getBoundingClientRect().width)
    if (!force && Math.hypot(pt.u - last[0], pt.v - last[1]) * pageWidth < LASSO_SAMPLE_PX) return false
    const next = [Math.round(pt.u * 10000) / 10000, Math.round(pt.v * 10000) / 10000]
    if (session.path.length < MAX_LASSO_POINTS) session.path.push(next)
    else if (force) session.path[session.path.length - 1] = next
    return true
  }

  // ---- pointer handlers ----------------------------------------------------------
  const onPointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!activeRef.current) return
    // Only the primary mouse button inks; middle stays browser-native.
    // (Right button is handled inside startNewSession as the eraser.)
    if (e.pointerType === 'mouse' && e.button === 1) return
    e.preventDefault()
    stopFling()
    // An open text editor commits before anything else happens on the paper.
    commitEditorRef.current?.(true)
    const wrap = wrapRef.current
    if (wrap) {
      try {
        wrap.setPointerCapture(e.pointerId)
      } catch {
        /* capture is best-effort */
      }
    }
    const target = e.target as Element | null
    const pageEl = (target?.closest?.('[data-page]') as HTMLElement | null) ?? null
    const page = pageEl ? Number(pageEl.dataset.page) : null
    if (page != null && Number.isInteger(page)) activePageRef.current = page
    pointersRef.current.set(e.pointerId, {
      x: e.clientX,
      y: e.clientY,
      type: e.pointerType,
      page,
      pageEl,
      passive: false,
    })

    // An ongoing two-finger gesture: another finger simply joins it.
    if (sessionRef.current?.kind === 'gesture') {
      if (e.pointerType === 'touch') gestureIdsRef.current.add(e.pointerId)
      updateGestureBaseline()
      return
    }

    const session = sessionRef.current
    if (session) {
      if (session.type === 'touch' && e.pointerType === 'touch') {
        // Second finger during a finger gesture: abort and pan/zoom.
        enterGesture(session.pointerId, e.pointerId)
        return
      }
      if (e.pointerType === 'pen' && session.type === 'touch') {
        // The pen always preempts finger input.
        abortSession()
        startNewSession(e, pageEl, page)
        return
      }
      // Anything else (a palm while the pen works, a second mouse) is noise.
      const info = pointersRef.current.get(e.pointerId)
      if (info) info.passive = true
      return
    }

    startNewSession(e, pageEl, page)
  }

  const onPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!activeRef.current) return
    // Eraser cursor ring (follows any pointer while the eraser is selected).
    const ring = ringRef.current
    if (ring && prefsRef.current.tool === 'eraser') {
      const wrapRect = wrapRef.current?.getBoundingClientRect()
      if (wrapRect) {
        ring.style.opacity = '1'
        ring.style.transform = `translate(${e.clientX - wrapRect.left}px, ${e.clientY - wrapRect.top}px)`
      }
    }
    const info = pointersRef.current.get(e.pointerId)
    if (!info) return
    e.preventDefault()
    info.x = e.clientX
    info.y = e.clientY

    const session = sessionRef.current
    if (session?.kind === 'gesture') {
      const members = gestureMembers()
      if (members.length < 2) return
      const { info: a } = members[0]
      const { info: b } = members[1]
      const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }
      const host = scrollHostRef.current
      host?.scrollBy(-(mid.x - gestureMidRef.current.x), -(mid.y - gestureMidRef.current.y))
      gestureMidRef.current = mid
      const dist = Math.hypot(a.x - b.x, a.y - b.y)
      if (gestureDistRef.current > 0 && dist > 0) {
        const ratio = dist / gestureDistRef.current
        const now = performance.now()
        if (now - lastZoomRef.current >= ZOOM_COOLDOWN_MS) {
          if (ratio >= PINCH_UP) {
            onZoomAt(mid.x, mid.y, 1)
            lastZoomRef.current = now
            gestureDistRef.current = dist
          } else if (ratio <= PINCH_DOWN) {
            onZoomAt(mid.x, mid.y, -1)
            lastZoomRef.current = now
            gestureDistRef.current = dist
          }
        }
      }
      return
    }

    if (!session || info.passive || session.pointerId !== e.pointerId) return

    // Right-button erase continues while buttons 2/5 stay held.
    if (session.kind === 'erase' && e.pointerType === 'mouse' && e.buttons & 34) {
      eraseAt(e)
      return
    }

    switch (session.kind) {
      case 'draw':
        appendDrawPoint(e)
        break
      case 'erase':
        eraseAt(e)
        break
      case 'lasso': {
        const native = e.nativeEvent as PointerEvent & { getCoalescedEvents?: () => PointerEvent[] }
        let samples: PointerEvent[] = [native]
        try {
          const coalesced = native.getCoalescedEvents?.()
          if (coalesced && coalesced.length > 0) samples = coalesced
        } catch {
          // Some browser implementations expose but do not support this API.
        }
        let changed = false
        for (const sample of samples) {
          changed = appendLassoSample(session, sample.clientX, sample.clientY) || changed
        }
        if (changed) handleFor(session.page)?.renderLive({ lasso: session.path })
        break
      }
      case 'moveSel': {
        const handle = handleFor(session.page)
        if (!handle) return
        const pt = handle.clientToPage(e.clientX, e.clientY)
        if (!pt) return
        session.dx = pt.u - session.start.u
        session.dy = pt.v - session.start.v
        if (Math.hypot(session.dx, session.dy) > 0.002) session.moved = true
        handle.renderLive({ ghost: { strokes: session.strokes, dx: session.dx, dy: session.dy } })
        break
      }
      case 'pan': {
        const host = scrollHostRef.current
        const dx = e.clientX - session.lastX
        const dy = e.clientY - session.lastY
        const now = performance.now()
        const dt = Math.max(1, now - session.lastT)
        session.vx = session.vx * 0.75 + (dx / dt) * 0.25
        session.vy = session.vy * 0.75 + (dy / dt) * 0.25
        session.lastX = e.clientX
        session.lastY = e.clientY
        session.lastT = now
        host?.scrollBy(-dx, -dy)
        break
      }
    }
  }

  const finishPointer = (e: React.PointerEvent<HTMLDivElement>, cancelled: boolean) => {
    pointersRef.current.delete(e.pointerId)
    const wrap = wrapRef.current
    if (wrap?.hasPointerCapture?.(e.pointerId)) {
      try {
        wrap.releasePointerCapture(e.pointerId)
      } catch {
        /* already released */
      }
    }

    // A running gesture loses one finger.
    if (sessionRef.current?.kind === 'gesture') {
      gestureIdsRef.current.delete(e.pointerId)
      const members = gestureMembers()
      if (members.length >= 2) {
        updateGestureBaseline()
        return
      }
      sessionRef.current = null
      gestureIdsRef.current = new Set()
      if (members.length === 1) {
        // One finger remains: keep scrolling from here, no fling kick.
        const { id, info } = members[0]
        sessionRef.current = {
          kind: 'pan',
          pointerId: id,
          type: info.type,
          lastX: info.x,
          lastY: info.y,
          vx: 0,
          vy: 0,
          lastT: performance.now(),
        }
      }
      return
    }

    const session = sessionRef.current
    if (!session || session.pointerId !== e.pointerId) return

    switch (session.kind) {
      case 'draw': {
        sessionRef.current = null
        if (cancelled && session.stroke.tool !== 'shape' && session.stroke.pts.length < 2) {
          handleFor(session.page)?.renderLive(null)
          break
        }
        commitDraw(session)
        handleFor(session.page)?.renderLive(null)
        break
      }
      case 'erase': {
        sessionRef.current = null
        engineRef.current.endEraseBatch()
        break
      }
      case 'lasso': {
        sessionRef.current = null
        const handle = handleFor(session.page)
        if (cancelled) {
          // Cancellation is not a selection gesture (e.g. second-finger pinch).
          handle?.renderLive(null)
          break
        }
        appendLassoSample(session, e.clientX, e.clientY, true)
        // A tap is a rope too short to be a capture — see isLassoTap for why
        // the rope's length, not its endpoint displacement, is the test.
        const pageWidth = Math.max(1, session.pageEl.getBoundingClientRect().width)
        if (isLassoTap(session.path, pageWidth, LASSO_TAP_PX)) {
          const pt = handle?.clientToPage(e.clientX, e.clientY)
          if (pt) {
            const hit = topHit(session.page, pt.u, pt.v, TAP_HIT_R)
            if (hit) engineRef.current.setSelection([hit])
            else if (!session.additive) engineRef.current.clearSelection()
          } else if (!session.additive) {
            engineRef.current.clearSelection()
          }
        } else {
          const pageWidth = Math.max(1, session.pageEl.getBoundingClientRect().width)
          const path = simplifyPath(session.path, 1.1 / pageWidth)
          const captured = lassoSelect(engineRef.current.pageStrokes(session.page), path)
          const previous = session.additive
            ? engineRef.current.selectedStrokes().filter((stroke) => stroke.page === session.page)
            : []
          const merged = new Map([...previous, ...captured].map((stroke) => [stroke.id, stroke]))
          engineRef.current.setSelection([...merged.values()])
          if (!session.additive && captured.length > 0) {
            engineRef.current.setSelectionLoop([...path, [...path[0]]])
          }
        }
        handle?.renderLive(null)
        break
      }
      case 'moveSel': {
        sessionRef.current = null
        const handle = handleFor(session.page)
        handle?.setHidden(null)
        if (session.moved && !cancelled) {
          engineRef.current.moveStrokes(session.strokes, session.dx, session.dy)
          engineRef.current.translateSelectionLoop(session.dx, session.dy)
        }
        handle?.renderLive(null)
        break
      }
      case 'pan': {
        sessionRef.current = null
        if (
          !cancelled &&
          session.tap &&
          prefsRef.current.tool === 'text' &&
          Math.hypot(e.clientX - session.tap.x, e.clientY - session.tap.y) < TOUCH_TAP_PX
        ) {
          placeText(session.tap.page, e.clientX, e.clientY)
          break
        }
        if (!cancelled && Math.hypot(session.vx, session.vy) > FLING_MIN_V / 2) {
          startFling(session.vx, session.vy)
        }
        break
      }
    }
  }

  /** Open the inline text editor at a tap point (new note or re-edit). */
  const placeText = (page: number, clientX: number, clientY: number) => {
    if (editorRef.current) return
    const handle = handleFor(page)
    const pt = handle?.clientToPage(clientX, clientY)
    if (!pt) return
    const { textSize, penColor } = prefsRef.current
    const existing = topHit(page, pt.u, pt.v, 0.012)
    const target =
      existing && existing.tool === 'text' ? existing : null
    setEditor({
      page,
      u: target ? target.pts[0][0] : pt.u,
      v: target ? target.pts[0][1] : pt.v,
      initial: target?.text ?? '',
      color: target?.color ?? penColor,
      fontSize: target?.fontSize ?? textSize,
      existingId: target?.id ?? null,
      pageEl: (document.querySelector<HTMLElement>(`[data-page="${page}"]`) ?? null),
    })
  }

  // Text editor commits itself through this ref (pointerdown anywhere, zoom
  // changes, reader teardown).
  const commitFnRef = useRef<((commit: boolean) => void) | null>(null)
  commitEditorRef.current = (commit: boolean) => {
    if (!editorRef.current) return
    const fn = commitFnRef.current
    if (fn) fn(commit)
    setEditor(null)
  }

  // A zoom change while editing would detach the caret from the paper.
  useEffect(() => {
    commitEditorRef.current?.(true)
  }, [renderWidth])

  // Window blur mid-stroke must not strand a half-drawn stroke.
  useEffect(() => {
    const onBlur = () => {
      const s = sessionRef.current
      if (s && s.kind === 'draw' && (s.stroke.tool === 'shape' || s.stroke.pts.length > 1)) {
        sessionRef.current = null
        commitDraw(s)
        handleFor(s.page)?.renderLive(null)
      } else if (s) {
        abortSession()
      }
    }
    window.addEventListener('blur', onBlur)
    return () => window.removeEventListener('blur', onBlur)
  }, [])

  // Leaving annotate mode: commit anything in flight, release all pointers,
  // and drop the selection — the paper is just paper again.
  useEffect(() => {
    if (active) return
    const s = sessionRef.current
    if (s && s.kind === 'draw' && (s.stroke.tool === 'shape' || s.stroke.pts.length > 1)) {
      sessionRef.current = null
      commitDraw(s)
      handleFor(s.page)?.renderLive(null)
    } else if (s) {
      abortSession()
    }
    pointersRef.current.clear()
    gestureIdsRef.current = new Set()
    stopFling()
    engineRef.current.clearSelection()
    if (ringRef.current) ringRef.current.style.opacity = '0'
  }, [active])

  // Space pans (desktop): held Space + drag = scroll, like Photoshop readers.
  useEffect(() => {
    const isTypingTarget = (el: EventTarget | null) => {
      const n = el as HTMLElement | null
      return !!n && (n.tagName === 'INPUT' || n.tagName === 'TEXTAREA' || n.isContentEditable)
    }
    const onDown = (e: KeyboardEvent) => {
      if (e.code !== 'Space' || e.repeat || isTypingTarget(e.target)) return
      e.preventDefault()
      spacePanRef.current = true
    }
    const onUp = (e: KeyboardEvent) => {
      if (e.code !== 'Space') return
      spacePanRef.current = false
    }
    window.addEventListener('keydown', onDown)
    window.addEventListener('keyup', onUp)
    return () => {
      window.removeEventListener('keydown', onDown)
      window.removeEventListener('keyup', onUp)
      spacePanRef.current = false
    }
  }, [])

  // Selection editing shortcuts work across tools while annotate mode is active.
  useEffect(() => {
    if (!active) return
    const isTypingTarget = (target: EventTarget | null) => {
      const node = target as HTMLElement | null
      return !!node && (
        node.tagName === 'INPUT' ||
        node.tagName === 'TEXTAREA' ||
        node.isContentEditable
      )
    }
    const onKeyDown = (e: KeyboardEvent) => {
      if (isTypingTarget(e.target)) return
      const currentEngine = engineRef.current
      const selected = currentEngine.selectedStrokes()
      const key = e.key.toLowerCase()
      const mod = e.metaKey || e.ctrlKey

      if (mod && key === 'a') {
        const page = activePageRef.current ?? selected[0]?.page
        if (page != null) {
          e.preventDefault()
          currentEngine.selectPage(page)
        }
        return
      }
      if (mod && key === 'c' && selected.length > 0) {
        e.preventDefault()
        currentEngine.copySelection()
        return
      }
      if (mod && key === 'x' && selected.length > 0) {
        e.preventDefault()
        currentEngine.cutSelection()
        return
      }
      if (mod && key === 'v' && currentEngine.hasClipboard) {
        e.preventDefault()
        currentEngine.pasteSelection(activePageRef.current ?? selected[0]?.page)
        return
      }
      if ((e.key === 'Delete' || e.key === 'Backspace') && selected.length > 0) {
        e.preventDefault()
        currentEngine.deleteSelection()
        return
      }
      if (e.key === 'Escape' && selected.length > 0) {
        e.preventDefault()
        currentEngine.clearSelection()
        return
      }
      if (selected.length > 0 && ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
        const page = selected[0].page
        const pageEl = document.querySelector<HTMLElement>(`[data-page="${page}"]`)
        const pageWidth = pageEl?.getBoundingClientRect().width ?? 0
        if (pageWidth <= 0) return
        const step = (e.shiftKey ? 10 : 1) / pageWidth
        const dx = e.key === 'ArrowLeft' ? -step : e.key === 'ArrowRight' ? step : 0
        const dy = e.key === 'ArrowUp' ? -step : e.key === 'ArrowDown' ? step : 0
        e.preventDefault()
        currentEngine.moveStrokes(selected, dx, dy)
        currentEngine.translateSelectionLoop(dx, dy)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [active, engine])

  const cursor =
    prefs.tool === 'eraser'
      ? 'none'
      : prefs.tool === 'text'
        ? 'text'
        : 'crosshair'
  const eraserRadius =
    prefs.eraserMode === 'precision' ? ERASER_RADIUS_FINE : ERASER_RADIUS
  const ringSize = Math.max(18, Math.round(eraserRadius * 2 * renderWidth))

  return (
    <InkRegistryContext.Provider value={registryValue}>
      <div
        ref={wrapRef}
        className={`relative flex flex-col gap-5 ${active ? 'ink-surface-active select-none' : ''}`}
        style={active ? { cursor } : undefined}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={(e) => finishPointer(e, false)}
        onPointerCancel={(e) => finishPointer(e, true)}
        onPointerLeave={() => {
          if (ringRef.current) ringRef.current.style.opacity = '0'
        }}
        onContextMenu={(e) => {
          if (activeRef.current) e.preventDefault()
        }}
      >
        {children}
        {active && prefs.tool === 'eraser' && (
          <div
            ref={ringRef}
            aria-hidden="true"
            className="pointer-events-none absolute left-0 top-0 z-20 rounded-full border-2 border-blue-600/80 bg-blue-500/10 opacity-0"
            style={{
              width: ringSize,
              height: ringSize,
              marginLeft: -ringSize / 2,
              marginTop: -ringSize / 2,
            }}
          />
        )}
        {editor && editor.pageEl && (
          <TextEditorPortal pageEl={editor.pageEl}>
            <TextEditor
              state={editor}
              engine={engine}
              onCommitRegister={(fn) => {
                commitFnRef.current = fn
              }}
              onDone={closeEditor}
            />
          </TextEditorPortal>
        )}
        {active && <SelectionBar engine={engine} renderWidth={renderWidth} scrollHostRef={scrollHostRef} />}
      </div>
    </InkRegistryContext.Provider>
  )
})

const SELECTION_COLORS = ['#20242a', '#ffffff', '#e14d45', '#e58a32', '#e5c34b', '#3e9a73', '#3e7ed0', '#8c65c6'] as const

/**
 * Floating selection action bar — the lasso toolkit.
 *
 *   Move       drag the selected group (the ants loop, or the group box for
 *              tap/Select-All selections, is the grab zone)
 *   Copy/Cut   clipboard for the group; Paste works after cutting — Ctrl/Cmd+V
 *   /Paste     anywhere in annotate mode, or the dock's "Paste annotations"
 *   Duplicate  an offset copy of the group
 *   Smaller    resize the group around its centre
 *   /Larger
 *   Colour     recolour the group from a palette
 *   Delete     remove the group (one undo step)
 *   Done       deselect
 *
 * The bar owns the engine subscription so it — and only it — re-renders per
 * revision; the page tree never does. Theme variables are harvested once per
 * reader theme and cached module-level (getComputedStyle per revision was
 * measurable during erase sweeps). Positioning rides a rAF-coalesced
 * viewport listener plus the bar's MEASURED height, so the palette row can
 * open and close without ever overlapping the selection or the viewport edge.
 */

/** Reader theme variables the bar needs, harvested from the paper element. */
const THEME_VAR_NAMES = [
  '--r-chrome', '--r-panel', '--r-panel-hi', '--r-border', '--r-border-hi',
  '--r-text', '--r-muted', '--r-faint', '--r-accent', '--r-accent-ink',
] as const

const themeVarCache = new Map<string, React.CSSProperties>()

function themeStyleFor(pageEl: HTMLElement, themeName: string): React.CSSProperties {
  const hit = themeVarCache.get(themeName)
  if (hit) return hit
  const computed = getComputedStyle(pageEl)
  const style = Object.fromEntries(
    THEME_VAR_NAMES.map((name) => [name, computed.getPropertyValue(name).trim()]).filter(
      (entry) => entry[1],
    ),
  ) as React.CSSProperties
  themeVarCache.set(themeName, style)
  return style
}

function SelectionBar({
  engine,
  renderWidth,
  scrollHostRef,
}: {
  engine: InkEngine
  renderWidth: number
  scrollHostRef: RefObject<HTMLDivElement | null>
}) {
  useSyncExternalStore(engine.subscribe, engine.getSnapshot)
  const [colorsOpen, setColorsOpen] = useState(false)
  const [viewportRev, setViewportRev] = useState(0)
  const [barHeight, setBarHeight] = useState(0)
  const barRef = useRef<HTMLDivElement | null>(null)

  const selected = engine.selectedStrokes()
  const n = selected.length

  // Selection emptied (delete, cut, Done, a fresh lasso on empty paper):
  // drop the palette row during render — the React-approved way to adjust
  // state when a tracked value changes underneath us.
  const [prevCount, setPrevCount] = useState(0)
  if (prevCount !== n) {
    setPrevCount(n)
    if (n === 0 && colorsOpen) setColorsOpen(false)
  }

  // Reposition while the paper scrolls/zooms/resizes. The listeners live
  // only while a selection exists and every callback is rAF-coalesced.
  useEffect(() => {
    if (n === 0) return
    let frame = 0
    const schedule = () => {
      if (frame) return
      frame = requestAnimationFrame(() => {
        frame = 0
        setViewportRev((value) => value + 1)
      })
    }
    const host = scrollHostRef.current
    host?.addEventListener('scroll', schedule, { passive: true })
    document.addEventListener('scroll', schedule, true)
    window.addEventListener('resize', schedule, { passive: true })
    window.visualViewport?.addEventListener('resize', schedule, { passive: true })
    window.visualViewport?.addEventListener('scroll', schedule, { passive: true })
    return () => {
      if (frame) cancelAnimationFrame(frame)
      host?.removeEventListener('scroll', schedule)
      document.removeEventListener('scroll', schedule, true)
      window.removeEventListener('resize', schedule)
      window.visualViewport?.removeEventListener('resize', schedule)
      window.visualViewport?.removeEventListener('scroll', schedule)
    }
  }, [engine, n > 0, renderWidth, scrollHostRef])

  // Geometry is computed per render on purpose: this component re-renders
  // exactly when the bar must move (engine revision, scroll/zoom rAF tick,
  // measured height, selection size). A plain read is cheaper than fighting
  // the memoizer, and every render is already event-coalesced.
  const geometry = (() => {
    if (n === 0) return null
    const page = selected[0].page
    const pageEl = document.querySelector<HTMLElement>(`[data-page="${page}"]`)
    if (!pageEl) return null
    const rect = pageEl.getBoundingClientRect()
    const w = rect.width
    if (w <= 0) return null
    const bbox = unionBBox(selected)
    const panelWidth = Math.min(420, Math.max(176, window.innerWidth - 24))
    const half = panelWidth / 2 + 12
    const centerX = rect.left + ((bbox[0] + bbox[2]) / 2) * w
    const left = Math.max(half, Math.min(window.innerWidth - half, centerX))
    const selectionTop = rect.top + bbox[1] * w
    const selectionBottom = rect.top + bbox[3] * w
    const height = barHeight || 120
    let top = selectionTop - height - 10
    if (top < 10) top = selectionBottom + 10
    top = Math.max(10, Math.min(window.innerHeight - height - 10, top))
    const readerEl = pageEl.closest<HTMLElement>('.paper-reader')
    return {
      page,
      left,
      top,
      n,
      themeStyle: themeStyleFor(pageEl, readerEl?.getAttribute('data-rtheme') ?? 'dune'),
      themeName: readerEl?.getAttribute('data-rtheme') ?? 'dune',
    }
  })()

  // Track the bar's real height so the palette row opening/closing moves
  // the bar instead of leaving hardcoded guesses to overlap the selection.
  // Re-attached whenever the bar actually mounts (geometry appears).
  const barMounted = geometry !== null
  useEffect(() => {
    const el = barRef.current
    if (!barMounted || !el) return
    const observer = new ResizeObserver(() => {
      setBarHeight(el.getBoundingClientRect().height)
    })
    observer.observe(el)
    return () => observer.disconnect()
  }, [barMounted])

  if (!geometry || n === 0) return null

  // The group's dominant colour, so the palette can flag what is live.
  const colourCounts = new Map<string, number>()
  for (const stroke of selected) {
    colourCounts.set(stroke.color, (colourCounts.get(stroke.color) ?? 0) + 1)
  }
  const currentColour = [...colourCounts.entries()].sort((a, b) => b[1] - a[1])[0]?.[0]

  return (
    <SelectionPortal>
      <div
        ref={barRef}
        className="r-selection-bar"
        data-rtheme={geometry.themeName}
        style={{
          ...geometry.themeStyle,
          left: geometry.left,
          top: geometry.top,
          width: 'min(420px, calc(100vw - 24px))',
        }}
        role="toolbar"
        aria-label="Selected annotation actions"
        onPointerDown={(e) => e.stopPropagation()}
        onPointerUp={(e) => e.stopPropagation()}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="r-selection-bar__meta">
          <span className="r-selection-bar__count">
            {geometry.n} {geometry.n === 1 ? 'mark' : 'marks'}
          </span>
          <span className="r-selection-bar__hint">Drag the selection to move it</span>
        </div>
        <div className="r-selection-bar__actions">
          <SelectionAction label="Copy" title="Copy — Ctrl/Cmd+C" onClick={() => engine.copySelection()}>
            <ClipboardCopy size={16} />
          </SelectionAction>
          <SelectionAction label="Cut" title="Cut — Ctrl/Cmd+X" onClick={() => engine.cutSelection()}>
            <Scissors size={16} />
          </SelectionAction>
          <SelectionAction
            label="Paste"
            title="Paste — Ctrl/Cmd+V (works after cut too)"
            disabled={!engine.hasClipboard}
            onClick={() => engine.pasteSelection(geometry.page)}
          >
            <ClipboardPaste size={16} />
          </SelectionAction>
          <span className="r-selection-bar__divider" aria-hidden="true" />
          <SelectionAction label="Duplicate" title="Duplicate — offset copy" onClick={() => engine.duplicateSelection()}>
            <Copy size={16} />
          </SelectionAction>
          <span className="r-selection-bar__divider" aria-hidden="true" />
          <SelectionAction label="Smaller" title="Smaller — resize the group down" onClick={() => engine.scaleSelection(0.9)}>
            <Minus size={16} />
          </SelectionAction>
          <SelectionAction label="Larger" title="Larger — resize the group up" onClick={() => engine.scaleSelection(1.1)}>
            <Plus size={16} />
          </SelectionAction>
          <span className="r-selection-bar__divider" aria-hidden="true" />
          <SelectionAction
            label="Colour"
            title="Colour — recolour the group"
            active={colorsOpen}
            onClick={() => setColorsOpen((open) => !open)}
          >
            <Palette size={16} />
          </SelectionAction>
          <span className="r-selection-bar__divider" aria-hidden="true" />
          <SelectionAction label="Delete" title="Delete — remove the group (Delete)" danger onClick={() => engine.deleteSelection()}>
            <Trash2 size={16} />
          </SelectionAction>
          <SelectionAction
            label="Done"
            title="Done — deselect (Escape)"
            onClick={() => engine.clearSelection()}
          >
            <X size={16} />
          </SelectionAction>
        </div>
        {colorsOpen && (
          <div className="r-selection-bar__palette" role="group" aria-label="Selection colours">
            {SELECTION_COLORS.map((color) => (
              <button
                key={color}
                type="button"
                className="r-selection-bar__swatch"
                style={{ background: color }}
                data-current={color.toLowerCase() === currentColour?.toLowerCase() ? 'true' : 'false'}
                aria-label={`Recolour the selection ${color === currentColour ? '(current colour)' : ''}`}
                title={color.toLowerCase() === currentColour?.toLowerCase() ? 'Current colour' : `Recolour to ${color}`}
                onClick={() => engine.recolorSelection(color)}
              />
            ))}
          </div>
        )}
      </div>
    </SelectionPortal>
  )
}

function SelectionAction({
  label,
  title,
  onClick,
  children,
  disabled = false,
  active = false,
  danger = false,
}: {
  label: string
  title: string
  onClick: () => void
  children: ReactNode
  disabled?: boolean
  active?: boolean
  danger?: boolean
}) {
  return (
    <button
      type="button"
      className="r-selection-bar__action"
      data-active={active ? 'true' : 'false'}
      data-danger={danger ? 'true' : 'false'}
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      aria-keyshortcuts={title}
      title={title}
    >
      {children}
    </button>
  )
}

function TextEditorPortal({ pageEl, children }: { pageEl: HTMLElement; children: ReactNode }) {
  // The portal lives inside the page slot, so the editor scrolls (and until
  // the next zoom, stays put) with the paper exactly like real ink.
  return createPortal(children, pageEl)
}

function SelectionPortal({ children }: { children: ReactNode }) {
  return createPortal(children, document.body)
}

/** Union bounding box of strokes (page units). */
function unionBBox(strokes: Stroke[]): [number, number, number, number] {
  let x0 = Infinity
  let y0 = Infinity
  let x1 = -Infinity
  let y1 = -Infinity
  for (const s of strokes) {
    x0 = Math.min(x0, s.bbox[0])
    y0 = Math.min(y0, s.bbox[1])
    x1 = Math.max(x1, s.bbox[2])
    y1 = Math.max(y1, s.bbox[3])
  }
  return [x0, y0, x1, y1]
}
