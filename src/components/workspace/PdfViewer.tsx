'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import {
  ChevronLeft,
  ChevronRight,
  FileWarning,
  Loader2,
  Minus,
  Plus,
} from 'lucide-react'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import type { Paper } from '@/lib/papers'

/*
 * In-site PDF reader built on pdf.js.
 *
 * Native iframe PDF embedding is unreliable: iOS Safari and Android Chrome
 * never render PDFs inside iframes, and some browsers disable the built-in
 * viewer entirely. Rendering every page onto a canvas works everywhere, so
 * the archive can be read without leaving the site.
 *
 * Pages render lazily as they approach the viewport and are released again
 * once far off screen, so even 32 page papers stay light on memory.
 *
 * Practice mode: a solved paper is its blank question paper plus an ink
 * layer, page for page, with identical geometry. Both documents are loaded
 * up front and every page slot keeps the two canvases stacked; switching
 * mode only flips which layer is opaque. Scroll position, zoom and page
 * number are therefore pixel-identical in both modes — there is nothing to
 * re-align, and the swap is instant with no spinner flash.
 */

const ZOOM_STEPS = [0.55, 0.7, 0.85, 1, 1.2, 1.45, 1.75, 2.1, 2.5]
const DEFAULT_ZOOM_INDEX = 3
const RENDER_MARGIN = '1400px 0px'

export type ViewerMode = 'solved' | 'blank'

type Status = 'loading' | 'error' | 'ready'

interface DocEntry {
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
 * One canvas layer of a page slot (the solved sheet or the blank sheet).
 * Renders when the slot nears the viewport and releases its canvas once it
 * drifts far away, so memory stays bounded even with two layers per page.
 * Visibility is CSS-only: toggling never cancels a render or clears a canvas.
 */
const LayerCanvas = function LayerCanvas({ pdf, pageNumber, renderWidth, visible }: LayerProps) {
  const hostRef = useRef<HTMLDivElement>(null)
  const slotRef = useRef<HTMLDivElement>(null)
  const [near, setNear] = useState(false)
  const [placed, setPlaced] = useState(false)

  useEffect(() => {
    const host = hostRef.current
    if (!host) return
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) setNear(entry.isIntersecting)
      },
      { rootMargin: RENDER_MARGIN },
    )
    io.observe(host)
    return () => io.disconnect()
  }, [])

  // Release the canvas once the page is far off screen again. The slot is
  // never given React children, so imperative clear/unmount stays safe.
  useEffect(() => {
    if (!near) {
      slotRef.current?.replaceChildren()
      setPlaced(false)
    }
  }, [near])

  useEffect(() => {
    if (!near || renderWidth <= 0) return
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
        // both layers land on exactly the same rectangle.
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
      // Drop any canvas from a previous document so a paper switch never
      // leaves the stale page image on screen.
      slotRef.current?.replaceChildren()
      setPlaced(false)
    }
  }, [near, renderWidth, pdf, pageNumber])

  return (
    <div
      ref={hostRef}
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
  renderWidth: number
  ratio: number
  mode: ViewerMode
}

/**
 * One page slot. Fixed height from the page geometry, so the layout never
 * shifts while canvases stream in; both sheets render inside the same slot.
 */
const PageSlot = function PageSlot({ pageNumber, primary, blank, renderWidth, ratio, mode }: SlotProps) {
  const outerRef = useRef<HTMLDivElement>(null)
  const [near, setNear] = useState(false)

  useEffect(() => {
    const host = outerRef.current
    if (!host) return
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) setNear(entry.isIntersecting)
      },
      { rootMargin: RENDER_MARGIN },
    )
    io.observe(host)
    return () => io.disconnect()
  }, [])

  // Until the blank document has actually arrived the solved sheet stays on
  // screen, so a mode switch can never reveal an empty slot.
  const showBlank = mode === 'blank' && !!blank

  return (
    <div
      ref={outerRef}
      data-page={pageNumber}
      className="relative mx-auto overflow-hidden bg-white shadow-[0_2px_14px_rgba(0,0,0,0.35)]"
      style={{
        width: renderWidth || '100%',
        height: renderWidth ? Math.round(renderWidth * ratio) : undefined,
      }}
    >
      {near && (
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
        </>
      )}
    </div>
  )
}

export function PdfViewer({
  paper,
  mode = 'solved',
  onModeChange,
  onBlankReadyChange,
}: {
  paper: Paper
  mode?: ViewerMode
  onModeChange?: (mode: ViewerMode) => void
  /** Reports when the blank counterpart is loaded and toggling is safe. */
  onBlankReadyChange?: (ready: boolean) => void
}) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const [status, setStatus] = useState<Status>('loading')
  const [primary, setPrimary] = useState<DocEntry | null>(null)
  const [blank, setBlank] = useState<DocEntry | null>(null)
  const [zoomIndex, setZoomIndex] = useState(DEFAULT_ZOOM_INDEX)
  const [containerWidth, setContainerWidth] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const pageRef = useRef(1)
  const zoom = ZOOM_STEPS[zoomIndex]
  const renderWidth = Math.round(containerWidth * zoom)
  const numPages = primary?.numPages ?? 0
  const ratio = primary?.ratio ?? 842 / 595
  const blankReady = !!blank
  const url = mode === 'blank' && paper.qp ? paper.qp : paper.href

  // Lift readiness so the dialog can guard the S shortcut against toggling
  // to a document that has not finished loading yet.
  useEffect(() => {
    onBlankReadyChange?.(blankReady)
  }, [blankReady, onBlankReadyChange])

  // Load both documents once per paper. The solved paper activates as soon
  // as it arrives; the blank one keeps loading in the background so the
  // toggle later is instant.
  useEffect(() => {
    let cancelled = false
    const loaded: PDFDocumentProxy[] = []
    setStatus('loading')
    setPrimary(null)
    setBlank(null)
    setCurrentPage(1)
    pageRef.current = 1
    setZoomIndex(DEFAULT_ZOOM_INDEX)

    const load = async (docUrl: string, role: 'primary' | 'blank') => {
      try {
        const pdfjs = await import('pdfjs-dist')
        pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.min.mjs'
        const doc = await pdfjs.getDocument({ url: docUrl }).promise
        if (cancelled) {
          void doc.destroy()
          return
        }
        loaded.push(doc)
        const first = await doc.getPage(1)
        if (cancelled) return
        const base = first.getViewport({ scale: 1 })
        const entry: DocEntry = {
          doc,
          numPages: doc.numPages,
          ratio: base.height / base.width,
        }
        if (role === 'primary') {
          setPrimary(entry)
          setStatus('ready')
        } else {
          setBlank(entry)
        }
      } catch (err) {
        console.error(`pdf load failed (${role})`, err)
        if (!cancelled && role === 'primary') setStatus('error')
      }
    }
    void load(paper.href, 'primary')
    if (paper.qp) void load(paper.qp, 'blank')

    return () => {
      cancelled = true
      loaded.forEach((d) => void d.destroy())
    }
  }, [paper.href, paper.qp])

  // Track the available width so pages fit the pane exactly.
  useEffect(() => {
    const host = scrollRef.current
    if (!host) return
    const measure = () => setContainerWidth(Math.max(0, host.clientWidth - 32))
    measure()
    const ro = new ResizeObserver(measure)
    ro.observe(host)
    return () => ro.disconnect()
  }, [status])

  // Highlight the page currently centred in the pane.
  useEffect(() => {
    const host = scrollRef.current
    if (!host || status !== 'ready') return
    let raf = 0
    const onScroll = () => {
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        const pages = host.querySelectorAll<HTMLElement>('[data-page]')
        const mark = host.scrollTop + host.clientHeight * 0.35
        let current = 1
        for (const el of pages) {
          if (el.offsetTop <= mark) current = Number(el.dataset.page)
        }
        setCurrentPage(current)
        pageRef.current = current
      })
    }
    host.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      host.removeEventListener('scroll', onScroll)
      cancelAnimationFrame(raf)
    }
  }, [status, numPages])

  const goToPage = useCallback(
    (page: number) => {
      const host = scrollRef.current
      if (!host) return
      const target = host.querySelector<HTMLElement>(`[data-page="${page}"]`)
      if (target) host.scrollTo({ top: Math.max(0, target.offsetTop - 16), behavior: 'smooth' })
    },
    [],
  )

  const stepZoom = useCallback((delta: number) => {
    setZoomIndex((i) => Math.min(ZOOM_STEPS.length - 1, Math.max(0, i + delta)))
  }, [])

  if (status === 'error') {
    return (
      <div className="flex min-h-0 flex-1 flex-col items-center justify-center gap-4 bg-[#26211d] px-6 text-center">
        <FileWarning className="h-10 w-10 text-white/40" aria-hidden="true" />
        <p className="max-w-sm text-sm leading-relaxed text-white/70">
          This PDF could not be displayed here. It is still available below, exactly as frozen in
          the archive.
        </p>
        <a
          href={url}
          target="_blank"
          rel="noreferrer"
          className="rounded-full bg-white/90 px-6 py-3 font-display text-sm font-semibold text-[#26211d] transition hover:bg-white"
        >
          Open in a new tab
        </a>
      </div>
    )
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col bg-[#26211d]">
      {/* reader toolbar */}
      <div className="flex shrink-0 items-center gap-1.5 border-b border-white/10 px-3 py-2 sm:gap-2 sm:px-4">
        <span
          className={`mr-1 truncate font-mono text-[11px] tracking-wide text-white/45 ${
            paper.qp ? 'hidden md:inline' : ''
          }`}
        >
          {paper.code} · {paper.session}
        </span>
        {paper.qp && onModeChange && (
          <span
            className="flex shrink-0 items-center rounded-full border border-white/15 p-0.5"
            role="group"
            aria-label="Switch between solved and blank paper"
          >
            <TogglePill
              active={mode === 'blank'}
              disabled={!blankReady}
              loading={!blankReady}
              onClick={() => onModeChange('blank')}
              label="Blank"
            />
            <TogglePill
              active={mode === 'solved'}
              onClick={() => onModeChange('solved')}
              label="Solved"
            />
          </span>
        )}
        <span className="mx-auto flex items-center gap-1.5 sm:gap-2">
          <button
            type="button"
            onClick={() => goToPage(Math.max(1, currentPage - 1))}
            disabled={currentPage <= 1}
            aria-label="Previous page"
            className="grid h-8 w-8 place-items-center rounded-full text-white/70 transition hover:bg-white/10 hover:text-white disabled:opacity-30 disabled:hover:bg-transparent"
          >
            <ChevronLeft className="h-4.5 w-4.5" aria-hidden="true" />
          </button>
          <span className="min-w-[4.5rem] text-center font-mono text-xs text-white/80">
            {numPages > 0 ? `${currentPage} / ${numPages}` : '…'}
          </span>
          <button
            type="button"
            onClick={() => goToPage(Math.min(numPages, currentPage + 1))}
            disabled={numPages === 0 || currentPage >= numPages}
            aria-label="Next page"
            className="grid h-8 w-8 place-items-center rounded-full text-white/70 transition hover:bg-white/10 hover:text-white disabled:opacity-30 disabled:hover:bg-transparent"
          >
            <ChevronRight className="h-4.5 w-4.5" aria-hidden="true" />
          </button>
        </span>
        <span className="ml-auto flex items-center gap-1 sm:gap-1.5">
          <button
            type="button"
            onClick={() => stepZoom(-1)}
            disabled={zoomIndex === 0}
            aria-label="Zoom out"
            className="grid h-8 w-8 place-items-center rounded-full text-white/70 transition hover:bg-white/10 hover:text-white disabled:opacity-30 disabled:hover:bg-transparent"
          >
            <Minus className="h-4 w-4" aria-hidden="true" />
          </button>
          <span className="w-11 text-center font-mono text-xs text-white/80">
            {Math.round(zoom * 100)}%
          </span>
          <button
            type="button"
            onClick={() => stepZoom(1)}
            disabled={zoomIndex === ZOOM_STEPS.length - 1}
            aria-label="Zoom in"
            className="grid h-8 w-8 place-items-center rounded-full text-white/70 transition hover:bg-white/10 hover:text-white disabled:opacity-30 disabled:hover:bg-transparent"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
          </button>
        </span>
      </div>

      {/* pages */}
      <div ref={scrollRef} className="scroll-thin min-h-0 flex-1 overflow-auto px-4 py-4">
        {status === 'loading' && (
          <div className="grid h-full place-items-center">
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="h-8 w-8 animate-spin text-white/50" aria-hidden="true" />
              <p className="font-mono text-xs tracking-wide text-white/45">Opening document…</p>
            </div>
          </div>
        )}
        {status === 'ready' && primary && (
          <div className="flex flex-col gap-4">
            {Array.from({ length: numPages }, (_, i) => (
              <PageSlot
                key={i}
                pageNumber={i + 1}
                primary={primary}
                blank={blank}
                renderWidth={renderWidth}
                ratio={ratio}
                mode={mode}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function TogglePill({
  active,
  onClick,
  label,
  disabled = false,
  loading = false,
}: {
  active: boolean
  onClick: () => void
  label: string
  disabled?: boolean
  loading?: boolean
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-pressed={active}
      className={`inline-flex items-center rounded-full px-3 py-1.5 font-display text-[11px] font-semibold uppercase tracking-wide transition-all sm:px-3.5 ${
        disabled
          ? 'cursor-not-allowed text-white/35'
          : active
            ? 'bg-white/90 text-[#26211d] shadow-sm'
            : 'text-white/60 hover:bg-white/10 hover:text-white'
      }`}
    >
      {label}
      {loading && <Loader2 className="ml-1.5 h-3 w-3 animate-spin" aria-hidden="true" />}
    </button>
  )
}
