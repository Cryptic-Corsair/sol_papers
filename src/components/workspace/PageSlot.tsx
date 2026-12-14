'use client'

/*
 * PageSlot — one page of any reader pane.
 *
 * A slot is a fixed-height letterbox (height derived from the page
 * geometry, so the layout never shifts while canvases stream in). The
 * question-paper slot stacks the blank sheet, the solved sheet and the ink
 * layer on top of each other — a solved paper is its blank question paper
 * plus an ink layer, page for page, with identical geometry — so switching
 * between blank and solved only flips which layer is opaque and the
 * scroll never moves. The mark-scheme slot renders the mark scheme page
 * alone: no solved sheet underneath and no ink, which belongs to the
 * question paper only.
 *
 * Each layer lands on its own canvas, lazily rendered as the slot
 * approaches the viewport and released again once far off screen, so even
 * 32-page papers stay light on memory — and a slot without an engine
 * (the side-by-side reference pane) simply renders without ink.
 *
 * Rendering and releasing are deliberately asymmetric (hysteresis). A
 * single boundary makes scroll jitter around it thrash canvases: every
 * crossing clears and re-rasterises a page — white flashes and main-thread
 * churn, worst when pages are small (narrow reader, assistant pane open)
 * so a scroll crosses the boundary constantly. Pages now start rendering
 * well before they are needed and are only released far off screen, so a
 * normal scroll never crosses both boundaries and a page scrolled back
 * into view is usually still there. A re-render (new render width) keeps
 * the old canvas on screen until the new one is ready — no white flash.
 */

import { memo, useEffect, useRef, useState } from 'react'
import { Loader2 } from 'lucide-react'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import type { InkEngine } from '@/lib/annotate/engine'
import type { ViewerMode } from './PdfViewer'
import { InkLayer } from './annotate/InkLayer'

/** Layers start rendering this close to the viewport. */
const RENDER_MARGIN = '1400px 0px'
/** Layers survive until they drift beyond this — release lags render. */
const RELEASE_MARGIN = '2800px 0px'

/**
 * The slot's two-range visibility: `render` when the slot is close enough
 * to deserve a canvas, `released` only once it is genuinely far away. The
 * band in between keeps whatever is on screen alive, so scroll jitter
 * cannot toggle canvases on and off.
 */
function useRenderRange(hostRef: { current: HTMLElement | null }) {
  const [render, setRender] = useState(false)
  const [released, setReleased] = useState(true)
  useEffect(() => {
    const host = hostRef.current
    if (!host) return
    const renderIo = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) setRender(entry.isIntersecting)
      },
      { rootMargin: RENDER_MARGIN },
    )
    const releaseIo = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) setReleased(!entry.isIntersecting)
      },
      { rootMargin: RELEASE_MARGIN },
    )
    renderIo.observe(host)
    releaseIo.observe(host)
    return () => {
      renderIo.disconnect()
      releaseIo.disconnect()
    }
  }, [hostRef])
  return { render, released }
}

export interface DocEntry {
  doc: PDFDocumentProxy
  numPages: number
  ratio: number
}

interface LayerProps {
  pdf: PDFDocumentProxy
  pageNumber: number
  renderWidth: number
  visible: boolean
}

/**
 * One canvas layer of a page slot (the solved sheet, the blank sheet or
 * the mark scheme page). Mounts when its slot is inside the release range
 * and rasterises once inside the render range; the slot is unmounted (and
 * the canvas goes with it) only when the page is released far off screen.
 * Visibility is CSS-only, and a re-render keeps the previous canvas on
 * screen until the new one completes — the page never flashes white.
 */
const LayerCanvas = function LayerCanvas({ pdf, pageNumber, renderWidth, visible }: LayerProps) {
  const slotRef = useRef<HTMLDivElement>(null)
  const [placed, setPlaced] = useState(false)

  useEffect(() => {
    if (renderWidth <= 0) return
    let cancelled = false
    let task: RenderTask | null = null
    void (async () => {
      try {
        const page = await pdf.getPage(pageNumber)
        if (cancelled) return
        const slot = slotRef.current
        if (!slot) return
        const base = page.getViewport({ scale: 1 })
        const dpr = Math.min(window.devicePixelRatio || 1, 2)
        const viewport = page.getViewport({ scale: (renderWidth / base.width) * dpr })
        const canvas = document.createElement('canvas')
        canvas.width = Math.floor(viewport.width)
        canvas.height = Math.floor(viewport.height)
        const ctx = canvas.getContext('2d')
        if (!ctx) throw new Error('canvas unavailable')
        task = page.render({ canvas, canvasContext: ctx, viewport })
        await task.promise
        if (cancelled) return
        // Letterbox into the fixed slot: no distortion, no clipping, and
        // both layers land on exactly the same rectangle. Replacing — not
        // clearing first — keeps an old-canvas page visible throughout.
        canvas.style.width = '100%'
        canvas.style.height = '100%'
        canvas.style.objectFit = 'contain'
        canvas.style.display = 'block'
        slot.replaceChildren(canvas)
        setPlaced(true)
      } catch (err) {
        // Rendering cancelled on purpose is not a failure.
        if (!cancelled && (err as { name?: string })?.name !== 'RenderingCancelledException') {
          console.error(`pdf page ${pageNumber} failed`, err)
        }
      }
    })()
    return () => {
      cancelled = true
      task?.cancel()
    }
  }, [renderWidth, pdf, pageNumber])

  return (
    <div
      className={`absolute inset-0 transition-opacity duration-150 ${
        visible ? 'opacity-100' : 'pointer-events-none opacity-0'
      }`}
      aria-hidden={!visible}
    >
      <div ref={slotRef} className="h-full w-full" />
      {visible && !placed && (
        <div className="absolute inset-0 grid place-items-center">
          <Loader2 className="h-6 w-6 animate-spin text-black/25" aria-hidden="true" />
        </div>
      )}
    </div>
  )
}

interface SlotProps {
  pageNumber: number
  primary: DocEntry
  blank: DocEntry | null
  ms: DocEntry | null
  renderWidth: number
  ratio: number
  mode: ViewerMode
  /** The ink engine — absent in panes that show documents without ink. */
  engine?: InkEngine
}

/**
 * One page slot. Fixed height from the page geometry, so the layout never
 * shifts while canvases stream in; the question-paper sheets render inside
 * the same slot, one atop the other.
 */
export const PageSlot = memo(function PageSlot({ pageNumber, primary, blank, ms, renderWidth, ratio, mode, engine }: SlotProps) {
  const outerRef = useRef<HTMLDivElement>(null)
  const { render, released } = useRenderRange(outerRef)
  // Layers stay mounted across the hysteresis band, so a page that drifted
  // out of render range still shows its canvas when scrolled straight back.
  const active = render && !released

  // Until the blank document has actually arrived the solved sheet stays on
  // screen, so a mode switch can never reveal an empty slot.
  const showBlank = mode === 'blank' && !!blank

  // The mark scheme is its own document with its own page count, so a mark
  // scheme slot renders nothing but the mark scheme page — no solved sheet
  // underneath and no ink, which belongs to the question paper only.
  if (mode === 'ms') {
    return (
      <div
        ref={outerRef}
        data-page={pageNumber}
        className="relative mx-auto overflow-hidden bg-white shadow-[var(--r-page-shadow)]"
        style={{
          width: renderWidth || '100%',
          height: renderWidth ? Math.round(renderWidth * ratio) : undefined,
        }}
      >
        {active && ms && (
          <LayerCanvas
            key="ms"
            pdf={ms.doc}
            pageNumber={pageNumber}
            renderWidth={renderWidth}
            visible
          />
        )}
      </div>
    )
  }

  return (
    <div
      ref={outerRef}
      data-page={pageNumber}
      className="relative mx-auto overflow-hidden bg-white shadow-[var(--r-page-shadow)]"
      style={{
        width: renderWidth || '100%',
        height: renderWidth ? Math.round(renderWidth * ratio) : undefined,
      }}
    >
      {active && (
        <>
          {blank && (
            <LayerCanvas
              key="blank"
              pdf={blank.doc}
              pageNumber={pageNumber}
              renderWidth={renderWidth}
              visible={showBlank}
            />
          )}
          <LayerCanvas
            key="solved"
            pdf={primary.doc}
            pageNumber={pageNumber}
            renderWidth={renderWidth}
            visible={!showBlank}
          />
          {/* Ink sits above both sheets — present in blank AND solved view,
              so switching never disturbs what the user has written. Panes
              without an engine (the reference side) skip it. */}
          {engine && (
            <InkLayer page={pageNumber} renderWidth={renderWidth} ratio={ratio} engine={engine} near={render} />
          )}
        </>
      )}
    </div>
  )
})
