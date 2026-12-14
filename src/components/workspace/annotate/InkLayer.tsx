'use client'

/*
 * One page's ink: two stacked canvases above both document layers.
 *
 * - committed canvas: every finished stroke on this page. Repainted on
 *   geometry changes and on engine mutations; strokes being drawn live are
 *   never touched here until they finish.
 * - live canvas: in-progress visuals only — the stroke currently under the
 *   pointer, the lasso being traced, the selection box / drag ghost. Cleared
 *   and repainted inside one animation frame, at most once per frame.
 *
 * The layer is mounted for every page slot whenever the slot is near the
 * viewport (same IntersectionObserver gating as the document layers), so
 * saved ink is always visible — with or without annotate mode active, on the
 * blank sheet and on the solved sheet alike.
 *
 * Painting scales page units by the current page width in CSS pixels, so ink
 * stays pixel-identical at every zoom level and across zoom changes.
 *
 * The InkHandle registered with the surface is created once per instance
 * (state initializer) and touches only refs inside its methods, so it stays
 * referentially stable; the engine is reached through a ref for the same
 * reason.
 */

import { useContext, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { InkPainter } from '@/lib/annotate/render'
import type { InkEngine } from '@/lib/annotate/engine'
import type { Stroke } from '@/lib/annotate/types'
import { InkRegistryContext, type InkHandle, type LiveScene } from './ink-registry'

interface InkLayerProps {
  page: number
  renderWidth: number
  ratio: number
  engine: InkEngine
  near: boolean
}

export function InkLayer({ page, renderWidth, ratio, engine, near }: InkLayerProps) {
  const hostRef = useRef<HTMLDivElement>(null)
  const committedSlotRef = useRef<HTMLDivElement>(null)
  const liveSlotRef = useRef<HTMLDivElement>(null)
  const paintersRef = useRef<{ committed: InkPainter; live: InkPainter } | null>(null)
  const hiddenRef = useRef<Set<string> | null>(null)
  const sceneRef = useRef<LiveScene | null>(null)
  const rafRef = useRef(0)
  /** Marching-ants animation: rAF id + advancing dash phase. */
  const antsRafRef = useRef(0)
  const antsPhaseRef = useRef(0)
  const antsLastRef = useRef(0)
  const sizeRef = useRef({ w: 0, h: 0 })
  const engineRef = useRef(engine)
  const pageRef = useRef(page)
  /**
   * Offscreen copy of the selection tint for static scenes (no gesture).
   * The marching-ants loop repaints ~30 times a second; repainting the
   * translucent wash over every captured stroke each frame lagged on large
   * selections (Select All on a dense page). The tint only changes when the
   * engine revision or the canvas size does, so it is painted once into an
   * offscreen canvas and blitted per frame.
   */
  const tintCacheRef = useRef<{ canvas: HTMLCanvasElement; painter: InkPainter; key: string } | null>(null)

  // Keep the paint callbacks pointed at the latest page and engine before
  // the browser paints. Ref writes happen outside render so the React hooks
  // purity checks stay enabled.
  useLayoutEffect(() => {
    engineRef.current = engine
    pageRef.current = page
  }, [engine, page])

  // The layer paints imperatively through its subscription below. It does
  // not render any React state from the engine, so subscribing through
  // useSyncExternalStore here only made every nearby page re-render for
  // strokes and selection changes on unrelated pages.
  const hasPageSelection = () => engineRef.current.selectedStrokes().some(
    (stroke) => stroke.page === pageRef.current,
  )

  function repaintCommitted() {
    const painters = paintersRef.current
    if (!painters) return
    const { w, h } = sizeRef.current
    painters.committed.resize(w, h)
    const hidden = hiddenRef.current
    for (const s of engineRef.current.pageStrokes(pageRef.current)) {
      if (hidden?.has(s.id)) continue
      painters.committed.paintStroke(s, w)
    }
  }

  /**
   * Full committed repaints are coalesced to one per animation frame. The
   * eraser emits a revision for every stroke it removes — often several per
   * pointer event — and repainting every mark of a dense page per revision
   * was the dominant input-path lag. `setHidden` still repaints
   * synchronously: it runs twice per move gesture and must not lag a frame
   * behind the ghost.
   */
  const commitRafRef = useRef(0)
  function scheduleCommitted() {
    if (commitRafRef.current) return
    commitRafRef.current = requestAnimationFrame(() => {
      commitRafRef.current = 0
      repaintCommitted()
      scheduleLive()
    })
  }

  function paintLiveNow() {
    const painters = paintersRef.current
    if (!painters) return
    const { w, h } = sizeRef.current
    // resize() sizes the backing store, sets the dpr transform and clears —
    // it must run on EVERY live paint, because the live canvas is cleared
    // and repainted from scratch each frame.
    painters.live.resize(w, h)
    const scene = sceneRef.current
    // Persistent selection overlay (independent of any active gesture):
    // captured marks get a translucent wash, the lasso loop runs its
    // marching ants; while dragging, both follow the ghost offset.
    const sel = engineRef.current.selectedStrokes().filter((s) => s.page === pageRef.current)
    // A "static" scene is pure selection display — the marching-ants case.
    // Anything gesture-shaped (ghost drag, live stroke, traced rope) paints
    // directly; those frames are pointer-frequency, not animation-frequency.
    const staticScene = !scene?.ghost && !scene?.stroke && !scene?.lasso
    if (sel.length > 0 && !scene?.ghost) {
      if (staticScene) {
        let cache = tintCacheRef.current
        const key = `${engineRef.current.rev}|${w}x${h}`
        if (!cache) {
          const canvas = document.createElement('canvas')
          cache = { canvas, painter: new InkPainter(canvas), key: '' }
          tintCacheRef.current = cache
        }
        if (cache.key !== key) {
          cache.key = key
          cache.painter.resize(w, h)
          cache.painter.paintSelectionTint(sel, w)
        }
        painters.live.blit(cache.canvas, w, h)
      } else {
        painters.live.paintSelectionTint(sel, w)
      }
    }
    // The engine stores one active lasso loop globally. It belongs only
    // to the page containing the selected strokes — never paint the same
    // page-space loop over every nearby page layer.
    const loop = sel.length > 0 ? engineRef.current.selectionLoopPts() : null
    if (loop && loop.length > 1) {
      painters.live.paintLassoLoop(loop, w, antsPhaseRef.current, {
        dx: scene?.ghost?.dx ?? 0,
        dy: scene?.ghost?.dy ?? 0,
        fill: !!scene?.lasso,
      })
    } else if (sel.length > 0 && !scene?.ghost) {
      // Tap selections and Select All have no lasso boundary, so show a
      // crisp group box instead of leaving the selected marks unframed.
      painters.live.paintSelectionBox(unionBBox(sel), w)
    }
    if (!scene) return
    if (scene.ghost) {
      painters.live.paintGhost(scene.ghost.strokes, scene.ghost.dx, scene.ghost.dy, w)
      const movedSel = engineRef.current
        .selectedStrokes()
        .filter((s) => s.page === pageRef.current && !scene.ghost!.strokes.includes(s))
      if (movedSel.length > 0) painters.live.paintSelectionTint(movedSel, w)
      if (!loop) {
        painters.live.paintSelectionBox(
          unionBBox(scene.ghost.strokes),
          w,
          scene.ghost.dx,
          scene.ghost.dy,
        )
      }
    }
    if (scene.stroke) painters.live.paintLiveStroke(scene.stroke, w)
    if (scene.lasso && scene.lasso.length > 1) painters.live.paintLassoPath(scene.lasso, w)
  }

  function scheduleLive() {
    if (rafRef.current) return
    rafRef.current = requestAnimationFrame(() => {
      rafRef.current = 0
      paintLiveNow()
    })
  }

  /**
   * The marching ants: while anything on THIS page is selected, the dash
   * phase creeps forward ~30 times a second and the live canvas repaints.
   * Selection cleared (on any page) stops the loop.
   */
  useEffect(() => {
    const stop = () => {
      if (antsRafRef.current) {
        cancelAnimationFrame(antsRafRef.current)
        antsRafRef.current = 0
      }
    }
    const tick = (now: number) => {
      const selectionOnThisPage = hasPageSelection()
      if (!selectionOnThisPage) {
        antsRafRef.current = 0
        return
      }
      if (now - antsLastRef.current >= 33) {
        antsPhaseRef.current = (antsPhaseRef.current + (now - antsLastRef.current) * 0.018) % 24
        antsLastRef.current = now
        scheduleLive()
      }
      antsRafRef.current = requestAnimationFrame(tick)
    }
    const update = () => {
      if (!near || renderWidth <= 0) {
        stop()
        return
      }
      if (hasPageSelection()) {
        if (!antsRafRef.current) {
          antsLastRef.current = performance.now()
          antsRafRef.current = requestAnimationFrame(tick)
        }
      } else {
        stop()
      }
    }
    update()
    const unsubscribe = engine.subscribe(update)
    return () => {
      unsubscribe()
      stop()
    }
  }, [engine, near, renderWidth])

  // Set up / tear down canvases when nearness or geometry changes.
  useEffect(() => {
    if (!near || renderWidth <= 0) return
    const w = renderWidth
    const h = Math.round(renderWidth * ratio)
    sizeRef.current = { w, h }

    const make = (slot: HTMLDivElement) => {
      const canvas = document.createElement('canvas')
      canvas.style.width = '100%'
      canvas.style.height = '100%'
      canvas.style.display = 'block'
      canvas.style.position = 'absolute'
      canvas.style.inset = '0'
      slot.replaceChildren(canvas)
      return new InkPainter(canvas)
    }
    const committedSlot = committedSlotRef.current
    const liveSlot = liveSlotRef.current
    if (!committedSlot || !liveSlot) return
    paintersRef.current = { committed: make(committedSlot), live: make(liveSlot) }
    repaintCommitted()
    paintLiveNow()
    return () => {
      cancelAnimationFrame(rafRef.current)
      rafRef.current = 0
      if (commitRafRef.current) {
        cancelAnimationFrame(commitRafRef.current)
        commitRafRef.current = 0
      }
      tintCacheRef.current = null
      paintersRef.current = null
      committedSlot.replaceChildren()
      liveSlot.replaceChildren()
    }
  }, [near, renderWidth, ratio, page])

  // Repaint when the engine changes (stroke added/erased/moved, undo/redo,
  // selection changed) and whenever the geometry forces a fresh subscription.
  useEffect(() => {
    let lastContentRev = engine.contentRev
    const update = () => {
      // Selection/lasso changes touch only the live canvas. Repainting every
      // committed stroke on every selection move was expensive, especially
      // because each nearby page listens to the same engine.
      if (engine.contentRev !== lastContentRev) {
        lastContentRev = engine.contentRev
        // Coalesced: an erase sweep bumps contentRev many times inside one
        // frame; one repaint covers them all.
        scheduleCommitted()
        return
      }
      scheduleLive()
    }
    update()
    return engine.subscribe(update)
  }, [engine, page, renderWidth, ratio, near])

  // Stable handle for the surface: created once per instance via the state
  // initializer, touching only refs (and ref-only helpers) inside its methods.
  const [handle] = useState<InkHandle>(() => ({
    clientToPage: (clientX, clientY) => {
      const el = hostRef.current
      if (!el) return null
      const r = el.getBoundingClientRect()
      if (r.width === 0 || r.height === 0) return null
      // Both axes are in units of the page WIDTH (v spans 0..aspect at the
      // page bottom) — see types.ts; that is what painting and hit-testing
      // expect.
      return { u: (clientX - r.left) / r.width, v: (clientY - r.top) / r.width }
    },
    renderLive: (scene) => {
      sceneRef.current = scene
      scheduleLive()
    },
    setHidden: (ids) => {
      hiddenRef.current = ids
      repaintCommitted()
    },
  }))

  const registry = useContext(InkRegistryContext)
  useEffect(() => {
    if (!registry) return
    registry.register(page, handle)
    return () => registry.register(page, null)
  }, [registry, page, handle])

  return (
    <div ref={hostRef} className="pointer-events-none absolute inset-0 z-10" aria-hidden="true">
      <div ref={committedSlotRef} className="absolute inset-0" />
      <div ref={liveSlotRef} className="absolute inset-0" />
    </div>
  )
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
