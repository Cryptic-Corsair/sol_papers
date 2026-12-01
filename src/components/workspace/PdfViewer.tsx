'use client'

/*
 * In-site PDF reader built on pdf.js — the full-screen annotation
 * environment.
 *
 * Rendering: every page lands on its own canvas, lazily as it approaches
 * the viewport and released again once far off screen, so even 32-page
 * papers stay light on memory. Pages are letterboxed into fixed slots, so
 * layout never shifts while canvases stream in.
 *
 * Practice: a solved paper is its blank question paper plus an ink layer,
 * page for page, with identical geometry. Both documents are loaded up
 * front and every page slot keeps the two canvases stacked; switching mode
 * only flips which layer is opaque. Scroll position, zoom and page number
 * are pixel-identical in both modes — the swap is instant, and the ink on
 * top is shared, so annotations survive every switch.
 *
 * Chrome layout (spacious by design):
 * - Top row (always): library menu, paper identity, Blank/Solved, page
 *   navigation, zoom (fixed until changed in its menu), the utility-row
 *   arrow, the Annotate gate and close.
 * - Utility row (arrow-revealed): search, print, theme, full screen, page
 *   display, shortcuts, about, settings.
 * - Tool rail (Annotate-gated): the ink tools with their drawers.
 *
 * Zoom is fixed at fit width by default; pinch and (Ctrl+)wheel gestures
 * additionally wait for "pinch & wheel zoom" in the zoom menu.
 *
 * Page display: continuous (all pages in one scroll) or single page at a
 * time (the slot stack swaps with the page).
 *
 * The library sidebar swaps papers in place; the shell remounts per paper.
 */

import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { FileWarning, Loader2 } from 'lucide-react'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import type { Paper } from '@/lib/papers'
import {
  ZOOM_STEPS,
  defaultZoomIndex,
  type ReaderPrefs,
} from '@/lib/annotate/types'
import { AnnotationSurface } from './annotate/AnnotationSurface'
import { InkLayer } from './annotate/InkLayer'
import { useAnnotationSession } from './annotate/useAnnotationSession'
import ReaderToolbar, { type ToolDrawer } from './ReaderToolbar'
import { ReaderTopBar } from './ReaderTopBar'
import { ReaderSidebar } from './ReaderSidebar'
import { ReaderSettings, type SettingsPanel } from './ReaderSettings'
import { ReaderSearch } from './ReaderSearch'
import { IconChevronDown, IconChevronLeft, IconChevronRight } from './icons'

const RENDER_MARGIN = '1400px 0px'

export type ViewerMode = 'solved' | 'blank'

type Status = 'loading' | 'error' | 'ready'

/** Reading position captured before a zoom change, restored right after. */
interface ZoomAnchor {
  mode: 'line' | 'point'
  pageNumber: number
  pageTop: number
  pageHeight: number
  mark: number
  scrollTop: number
  scrollHeight: number
  pageEl: HTMLElement | null
  fracX: number
  fracY: number
  clientX: number
  clientY: number
}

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
  engine: ReturnType<typeof useAnnotationSession>['engine']
}

/**
 * One page slot. Fixed height from the page geometry, so the layout never
 * shifts while canvases stream in; both sheets render inside the same slot.
 */
const PageSlot = function PageSlot({ pageNumber, primary, blank, renderWidth, ratio, mode, engine }: SlotProps) {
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
      className="relative mx-auto overflow-hidden bg-white shadow-[var(--r-page-shadow)]"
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
          {/* Ink sits above both sheets — present in blank AND solved view,
              so switching never disturbs what the user has written. */}
          <InkLayer page={pageNumber} renderWidth={renderWidth} ratio={ratio} engine={engine} near={near} />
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
  readerPrefs,
  onReaderPrefs,
  annotating,
  onAnnotatingChange,
  focus,
  onToggleFocus,
  onClose,
  onSwitchPaper,
}: {
  paper: Paper
  mode?: ViewerMode
  onModeChange?: (mode: ViewerMode) => void
  /** Reports when the blank counterpart is loaded and toggling is safe. */
  onBlankReadyChange?: (ready: boolean) => void
  readerPrefs: ReaderPrefs
  onReaderPrefs: (patch: Partial<ReaderPrefs>) => void
  /** Annotate gate: ink tools exist only while this is on. */
  annotating: boolean
  onAnnotatingChange: (v: boolean) => void
  focus: boolean
  onToggleFocus: () => void
  onClose: () => void
  /** Library sidebar: swap to another paper in place. */
  onSwitchPaper: (paper: Paper) => void
}) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const [status, setStatus] = useState<Status>('loading')
  const [primary, setPrimary] = useState<DocEntry | null>(null)
  const [blank, setBlank] = useState<DocEntry | null>(null)
  const [containerWidth, setContainerWidth] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const pageRef = useRef(1)
  const zoomAnchor = useRef<ZoomAnchor | null>(null)
  const lastRenderWidth = useRef(0)

  // Reader chrome panels (tool drawers are owned by the tool rows).
  const [drawer, setDrawer] = useState<ToolDrawer>(null)
  const [settingsPanel, setSettingsPanel] = useState<SettingsPanel>(null)
  const [searchOpen, setSearchOpen] = useState(false)
  const [libOpen, setLibOpen] = useState(false)
  const [printBusy, setPrintBusy] = useState(false)
  const [jumping, setJumping] = useState(false)
  const [jumpValue, setJumpValue] = useState('')
  const [docProxy, setDocProxy] = useState<PDFDocumentProxy | null>(null)
  // The tool rail's collapse wrapper must clip while it animates (so the
  // rail slides in cleanly) but must NOT clip once settled — the tool
  // drawers hang below the rail and would be cut off otherwise.
  const [railClipping, setRailClipping] = useState(false)

  // Annotation session: engine per paper, tool prefs, save pipeline.
  const ink = useAnnotationSession(paper)
  const textEditingRef = useRef(false)
  const onEditorOpenChange = useCallback((open: boolean) => {
    textEditingRef.current = open
  }, [])

  // Latest reader prefs for gesture handlers (handlers only run after commit).
  const prefsRef = useRef(readerPrefs)
  prefsRef.current = readerPrefs

  const zoomIndex = readerPrefs.zoomIndex
  const zoom = ZOOM_STEPS[Math.min(ZOOM_STEPS.length - 1, Math.max(0, zoomIndex))]
  const renderWidth = Math.round(containerWidth * zoom)
  const numPages = primary?.numPages ?? 0
  const ratio = primary?.ratio ?? 842 / 595
  const blankReady = !!blank
  const single = readerPrefs.pageDisplay === 'single'
  const url = mode === 'blank' && paper.qp ? paper.qp : paper.href

  const closePanels = useCallback(() => {
    setDrawer(null)
    setSettingsPanel((p) => (p === 'shortcuts' || p === 'about' ? p : p === 'drawer' ? null : p))
    setSearchOpen(false)
    setLibOpen(false)
  }, [])

  // Lift readiness so the shell can guard the S shortcut against toggling
  // to a document that has not finished loading yet.
  useEffect(() => {
    onBlankReadyChange?.(blankReady)
  }, [blankReady, onBlankReadyChange])

  // Expose the live proxy for the search panel (solved doc preferred: it
  // contains everything the blank one does, plus the worked text).
  useEffect(() => {
    setDocProxy(primary?.doc ?? null)
  }, [primary])

  // Load both documents once per paper. The solved paper activates as soon
  // as it arrives; the blank one keeps loading in the background so the
  // toggle later is instant.
  useEffect(() => {
    let cancelled = false
    const loaded: PDFDocumentProxy[] = []
    setStatus('loading')
    setPrimary(null)
    setBlank(null)
    setDocProxy(null)
    setCurrentPage(1)
    pageRef.current = 1
    setDrawer(null)
    setSettingsPanel(null)
    setSearchOpen(false)

    const load = async (docUrl: string, role: 'primary' | 'blank') => {
      try {
        const pdfjs = await import('pdfjs-dist')
        pdfjs.GlobalWorkerOptions.workerSrc = '/pdf.worker.min.mjs'
        // Standard-14 fonts are frequently NOT embedded in past-paper PDFs
        // (e.g. Oct 2023 QPs reference TimesNewRomanPSMT directly). Without
        // these assets pdf.js cannot substitute a metric-compatible font and
        // falls back to a generic face, which visibly changes the type.
        const doc = await pdfjs.getDocument({
          url: docUrl,
          cMapUrl: '/pdfjs/cmaps/',
          cMapPacked: true,
          standardFontDataUrl: '/pdfjs/standard_fonts/',
          wasmUrl: '/pdfjs/wasm/',
          useSystemFonts: false,
          useWorkerFetch: false,
        }).promise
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

  // Highlight the page currently centred in the pane (continuous mode only;
  // in single-page mode the page number is the state, not the scroll).
  useEffect(() => {
    if (single) return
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
  }, [status, numPages, single])

  const goToPage = useCallback(
    (page: number) => {
      const target = Math.min(numPages, Math.max(1, page))
      pageRef.current = target
      setCurrentPage(target)
      if (single) return
      const host = scrollRef.current
      if (!host) return
      const el = host.querySelector<HTMLElement>(`[data-page="${target}"]`)
      if (el) host.scrollTo({ top: Math.max(0, el.offsetTop - 16), behavior: 'smooth' })
    },
    [numPages, single],
  )

  // One step forward or back from the page the reader currently shows.
  // Writes pageRef synchronously so rapid key repeats never race the
  // scroll-event tracker.
  const stepPage = useCallback(
    (delta: number) => {
      if (numPages === 0) return
      goToPage(pageRef.current + delta)
    },
    [numPages, goToPage],
  )

  // Freeze the reading position so a zoom change can restore it after the
  // new slot geometry is committed (see the layout effect below).
  // With `at`, the anchor is instead one exact content point (pinch zoom
  // between two fingers): that point stays under that screen position.
  const captureAnchor = useCallback((at?: { x: number; y: number }) => {
    const host = scrollRef.current
    if (!host) return
    const hostRect = host.getBoundingClientRect()
    if (at) {
      const pages = host.querySelectorAll<HTMLElement>('[data-page]')
      for (const el of pages) {
        const r = el.getBoundingClientRect()
        if (at.x >= r.left && at.x <= r.right && at.y >= r.top && at.y <= r.bottom) {
          zoomAnchor.current = {
            mode: 'point',
            pageNumber: Number(el.dataset.page),
            pageTop: el.offsetTop,
            pageHeight: el.offsetHeight,
            mark: 0,
            pageEl: el,
            fracX: (at.x - r.left) / r.width,
            fracY: (at.y - r.top) / r.height,
            clientX: at.x,
            clientY: at.y,
            scrollTop: host.scrollTop,
            scrollHeight: host.scrollHeight,
          }
          return
        }
      }
    }
    const el = host.querySelector<HTMLElement>(`[data-page="${pageRef.current}"]`)
    zoomAnchor.current = {
      mode: 'line',
      pageNumber: el ? pageRef.current : 0,
      pageTop: el?.offsetTop ?? 0,
      pageHeight: el?.offsetHeight ?? 0,
      mark: host.scrollTop + host.clientHeight * 0.35,
      pageEl: null,
      fracX: 0,
      fracY: 0,
      clientX: 0,
      clientY: 0,
      scrollTop: host.scrollTop,
      scrollHeight: host.scrollHeight,
    }
  }, [])

  /** Pinch zoom: one step anchored at the fingers' midpoint. Gated by the
   *  zoom-gestures switch — the paper stays fixed until it is enabled. */
  const zoomAtClient = useCallback(
    (clientX: number, clientY: number, dir: 1 | -1) => {
      if (!prefsRef.current.zoomGestures) return
      const i = prefsRef.current.zoomIndex
      const next = Math.min(ZOOM_STEPS.length - 1, Math.max(0, i + dir))
      if (next === i) return
      captureAnchor({ x: clientX, y: clientY })
      onReaderPrefs({ zoomIndex: next })
    },
    [captureAnchor, onReaderPrefs],
  )

  const stepZoom = useCallback(
    (delta: number) => {
      const i = prefsRef.current.zoomIndex
      const next = Math.min(ZOOM_STEPS.length - 1, Math.max(0, i + delta))
      if (next === i) return
      captureAnchor()
      onReaderPrefs({ zoomIndex: next })
    },
    [captureAnchor, onReaderPrefs],
  )

  const resetZoom = useCallback(() => {
    const dflt = defaultZoomIndex()
    if (prefsRef.current.zoomIndex === dflt) return
    captureAnchor()
    onReaderPrefs({ zoomIndex: dflt })
  }, [captureAnchor, onReaderPrefs])

  const setZoomIndex = useCallback(
    (i: number) => {
      const next = Math.min(ZOOM_STEPS.length - 1, Math.max(0, i))
      if (next === prefsRef.current.zoomIndex) return
      captureAnchor()
      onReaderPrefs({ zoomIndex: next })
    },
    [captureAnchor, onReaderPrefs],
  )

  // Keep the content under the reading line stationary across zoom changes:
  // restore the captured anchor after React has committed the new slot
  // heights, before the browser paints. Point anchors (pinch) keep one exact
  // content point under one exact screen position on both axes.
  useLayoutEffect(() => {
    const host = scrollRef.current
    const anchor = zoomAnchor.current
    zoomAnchor.current = null
    if (!host || !anchor || status !== 'ready' || lastRenderWidth.current === renderWidth) return
    lastRenderWidth.current = renderWidth
    const hostRect = host.getBoundingClientRect()
    if (anchor.mode === 'point' && anchor.pageEl?.isConnected) {
      const r = anchor.pageEl.getBoundingClientRect()
      if (r.width > 0 && r.height > 0) {
        const contentX = host.scrollLeft + (r.left - hostRect.left) + anchor.fracX * r.width
        const contentY = host.scrollTop + (r.top - hostRect.top) + anchor.fracY * r.height
        host.scrollLeft = contentX - (anchor.clientX - hostRect.left)
        host.scrollTop = contentY - (anchor.clientY - hostRect.top)
        return
      }
    }
    const max = Math.max(0, host.scrollHeight - host.clientHeight)
    const el =
      anchor.pageNumber > 0
        ? host.querySelector<HTMLElement>(`[data-page="${anchor.pageNumber}"]`)
        : null
    if (el && anchor.pageHeight > 0) {
      const fraction = (anchor.mark - anchor.pageTop) / anchor.pageHeight
      const newMark = el.offsetTop + fraction * el.offsetHeight
      host.scrollTop = Math.min(max, Math.max(0, newMark - host.clientHeight * 0.35))
    } else if (anchor.scrollHeight > host.clientHeight) {
      const progress = anchor.scrollTop / (anchor.scrollHeight - host.clientHeight)
      host.scrollTop = progress * max
    }
  }, [renderWidth, status])

  // Keyboard model of the reader. Tool shortcuts mirror the reference
  // readers; Escape has an ordered ladder (selection → panels → annotate →
  // shell) and undo/redo/delete run in the capture phase so they beat the
  // shell. Tool keys first enable annotate mode, then pick the tool.
  const inkPrefsRef = useRef(ink.prefs)
  inkPrefsRef.current = ink.prefs
  const setPrefsRef = useRef(ink.setPrefs)
  setPrefsRef.current = ink.setPrefs
  const annotatingRef = useRef(annotating)
  annotatingRef.current = annotating
  const onAnnotatingChangeRef = useRef(onAnnotatingChange)
  onAnnotatingChangeRef.current = onAnnotatingChange

  useEffect(() => {
    if (status !== 'ready') return
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement | null
      const typing =
        el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable)

      // Capture-phase cluster: selection edits and undo/redo always win.
      const engine = ink.engine
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') {
        e.preventDefault()
        if (e.shiftKey) engine.redo()
        else engine.undo()
        return
      }
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'y') {
        e.preventDefault()
        engine.redo()
        return
      }
      if (e.key === 'Escape') {
        if (engine.selectedStrokes().length > 0) {
          e.preventDefault()
          e.stopImmediatePropagation()
          engine.clearSelection()
          return
        }
        // The inline text editor commits on its own Escape (its handler runs
        // after this capture handler returns without stopping propagation).
        if (textEditingRef.current) return
        if (settingsPanel || drawer || searchOpen || libOpen) {
          e.preventDefault()
          e.stopImmediatePropagation()
          if (settingsPanel === 'shortcuts' || settingsPanel === 'about') setSettingsPanel('drawer')
          else {
            setSettingsPanel(null)
            setDrawer(null)
            setSearchOpen(false)
            setLibOpen(false)
          }
          return
        }
        // Annotate exits before the whole reader does.
        if (annotatingRef.current) {
          e.preventDefault()
          e.stopImmediatePropagation()
          onAnnotatingChangeRef.current(false)
          return
        }
        // Otherwise the shell's own Escape handler closes the reader.
        return
      }
      // While typing (page jump, search, a text note) the keys below must
      // never hijack the caret — except Ctrl+F which re-focuses search.
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'f') {
        e.preventDefault()
        setSearchOpen(true)
        return
      }
      if (typing) return
      if ((e.key === 'Delete' || e.key === 'Backspace') && engine.selectedStrokes().length > 0) {
        e.preventDefault()
        engine.deleteSelection()
        return
      }
      if (e.metaKey || e.ctrlKey || e.altKey) return

      switch (e.key) {
        case 'ArrowLeft':
        case 'PageUp':
          e.preventDefault()
          stepPage(-1)
          break
        case 'ArrowRight':
        case 'PageDown':
          e.preventDefault()
          stepPage(1)
          break
        case 'Home':
          e.preventDefault()
          goToPage(1)
          break
        case 'End':
          e.preventDefault()
          goToPage(numPages)
          break
        case '+':
        case '=':
          stepZoom(1)
          break
        case '-':
        case '_':
          stepZoom(-1)
          break
        case '0':
          resetZoom()
          break
        case ' ':
          // Space-pan is handled by the surface; nothing to do here.
          break
        default: {
          const k = e.key.toLowerCase()
          if (k === 'a') {
            e.preventDefault()
            onAnnotatingChangeRef.current(!annotatingRef.current)
            break
          }
          const tools: Record<string, Parameters<typeof setPrefsRef.current>[0]> = {
            l: { tool: 'lasso' },
            v: { tool: 'lasso' }, // the old select key keeps working
            p: { tool: 'pen' },
            b: { tool: 'pen2' },
            h: { tool: 'highlighter' },
            e: { tool: 'eraser' },
            x: { tool: 'eraser' },
            t: { tool: 'text' },
            u: { tool: 'shapes' },
          }
          const patch = tools[k]
          if (patch) {
            // A tool key implies wanting to annotate: turn the gate on.
            if (!annotatingRef.current) onAnnotatingChangeRef.current(true)
            setPrefsRef.current(patch)
            setDrawer(null)
          }
        }
      }
    }
    document.addEventListener('keydown', onKey, true)
    return () => document.removeEventListener('keydown', onKey, true)
  }, [status, numPages, stepPage, goToPage, stepZoom, resetZoom, ink, settingsPanel, drawer, searchOpen, libOpen])

  // Wheel zoom is a deliberate gesture: Ctrl/cmd + wheel, and only while
  // "pinch & wheel zoom" is enabled in the zoom menu. A plain wheel always
  // scrolls. A short cooldown keeps one trackpad gesture from skimming
  // through every step.
  useEffect(() => {
    const host = scrollRef.current
    if (!host || status !== 'ready') return
    let last = 0
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return
      e.preventDefault()
      if (!prefsRef.current.zoomGestures) return
      const now = performance.now()
      if (now - last < 120) return
      last = now
      if (e.deltaY < 0) stepZoom(1)
      else if (e.deltaY > 0) stepZoom(-1)
    }
    host.addEventListener('wheel', onWheel, { passive: false })
    return () => host.removeEventListener('wheel', onWheel)
  }, [status, stepZoom])

  /** Print the active document through a hidden iframe (no download). */
  const printDoc = useCallback(() => {
    setPrintBusy(true)
    const frame = document.createElement('iframe')
    frame.style.position = 'fixed'
    frame.style.right = '0'
    frame.style.bottom = '0'
    frame.style.width = '0'
    frame.style.height = '0'
    frame.style.border = '0'
    frame.setAttribute('aria-hidden', 'true')
    let done = false
    const cleanup = () => {
      if (done) return
      done = true
      frame.remove()
      setPrintBusy(false)
    }
    frame.onload = () => {
      try {
        frame.contentWindow?.focus()
        frame.contentWindow?.print()
      } catch {
        // Some browsers refuse iframe printing; open the raw PDF instead.
        window.open(url, '_blank', 'noopener')
      }
      setTimeout(cleanup, 1500)
    }
    frame.onerror = cleanup
    frame.src = url
    document.body.appendChild(frame)
    // Safety net: never leave the spinner stuck if load never completes.
    setTimeout(cleanup, 25000)
  }, [url])

  /** Save the active document to the browser's downloads. */
  const downloadDoc = useCallback(() => {
    const a = document.createElement('a')
    a.href = url
    a.download = url.split('/').pop() || 'paper.pdf'
    document.body.appendChild(a)
    a.click()
    a.remove()
  }, [url])

  const pagesToShow = useMemo(() => {
    if (single) return [pageRef.current]
    return Array.from({ length: numPages }, (_, i) => i + 1)
  }, [single, numPages, currentPage, status])

  const topBar = (
    <ReaderTopBar
      paper={paper}
      mode={mode}
      blankReady={blankReady}
      onModeChange={onModeChange ?? (() => {})}
      annotating={annotating}
      onAnnotatingChange={onAnnotatingChange}
      focus={focus}
      onToggleFocus={onToggleFocus}
      searchOpen={searchOpen}
      onSearchToggle={() => setSearchOpen((v) => !v)}
      settingsOpen={settingsPanel === 'drawer'}
      onSettingsToggle={() => setSettingsPanel((p) => (p === 'drawer' ? null : 'drawer'))}
      onOpenLibrary={() => {
        setDrawer(null)
        setSettingsPanel(null)
        setLibOpen(true)
      }}
    />
  )

  if (status === 'error') {
    return (
      <div className="relative flex min-h-0 flex-1 flex-col bg-[var(--r-bg)]">
        {topBar}
        <div className="flex min-h-0 flex-1 flex-col items-center justify-center gap-4 px-6 text-center">
          <FileWarning className="h-10 w-10 text-[var(--r-faint)]" aria-hidden="true" />
          <p className="max-w-sm text-sm leading-relaxed text-[var(--r-muted)]">
            This PDF could not be displayed here. It is still available in the archive, exactly as
            frozen.
          </p>
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="rounded-full bg-[var(--r-accent)] px-6 py-3 font-display text-sm font-semibold text-[var(--r-accent-ink)] transition hover:brightness-105"
          >
            Open in a new tab
          </a>
        </div>
        <ReaderSidebar
          open={libOpen}
          paper={paper}
          onSwitch={(p) => {
            setLibOpen(false)
            onSwitchPaper(p)
          }}
          onClose={() => setLibOpen(false)}
          onCloseReader={onClose}
        />
      </div>
    )
  }

  return (
    <div className="relative flex min-h-0 flex-1 flex-col bg-[var(--r-bg)]">
      {topBar}

      {/* tool rows — exist only while Annotate is on (ink tools + the
          arrow-revealed third row live inside ReaderToolbar) */}
      <AnimatePresence initial={false}>
        {annotating && (
          <motion.div
            key="tool-rail"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.18, ease: 'easeOut' }}
            onAnimationStart={() => setRailClipping(true)}
            onAnimationComplete={() => setRailClipping(false)}
            className={railClipping ? 'overflow-hidden' : 'overflow-visible'}
          >
            <ReaderToolbar
              engine={ink.engine}
              prefs={ink.prefs}
              setPrefs={ink.setPrefs}
              saveState={ink.saveState}
              currentPage={currentPage}
              drawer={drawer}
              setDrawer={setDrawer}
              onDownload={downloadDoc}
              onPrint={printDoc}
              printBusy={printBusy}
            />
          </motion.div>
        )}
      </AnimatePresence>

      {/* pages — the annotation surface owns pointer routing (drawing, palm
          rejection, pan/zoom gestures) for everything inside it; it goes
          inert the moment Annotate is off, so the paper is just paper */}
      <div
        ref={scrollRef}
        className={`min-h-0 flex-1 px-4 py-6 sm:px-10 sm:py-8 ${single ? 'overflow-hidden' : 'scroll-thin overflow-auto'}`}
        onPointerDownCapture={() => {
          // Touching the paper closes any open tool drawer or settings
          // drawer, like every annotator does.
          setDrawer(null)
          setSettingsPanel((p) => (p === 'drawer' ? null : p))
        }}
      >
        {status === 'loading' && (
          <div className="grid h-full place-items-center">
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="h-8 w-8 animate-spin text-[var(--r-muted)]" aria-hidden="true" />
              <p className="font-mono text-xs tracking-wide text-[var(--r-muted)]">Opening document…</p>
            </div>
          </div>
        )}
        {status === 'ready' && primary && (
          <div className={single ? 'flex h-full items-start justify-center' : ''}>
            <AnnotationSurface
              engine={ink.engine}
              prefs={ink.prefs}
              active={annotating}
              renderWidth={renderWidth}
              scrollHostRef={scrollRef}
              onZoomAt={zoomAtClient}
              onEditorOpenChange={onEditorOpenChange}
            >
              {pagesToShow.map((n) => (
                <PageSlot
                  key={n}
                  pageNumber={n}
                  primary={primary}
                  blank={blank}
                  renderWidth={renderWidth}
                  ratio={ratio}
                  mode={mode}
                  engine={ink.engine}
                />
              ))}
            </AnnotationSurface>
          </div>
        )}
      </div>

      {/* the floating page pill — page navigation lives over the paper,
          not in the chrome, so both rows stay clean */}
      {status === 'ready' && numPages > 0 && (
        <div className="pointer-events-none absolute bottom-5 right-4 z-40 sm:bottom-6 sm:right-6">
          <div
            className="pointer-events-auto flex h-9 items-center rounded-full border border-[var(--r-border)] bg-[var(--r-panel)]/92 shadow-[0_6px_24px_rgba(0,0,0,0.35)] backdrop-blur"
            role="group"
            aria-label="Page navigation"
          >
            <button
              type="button"
              onClick={() => stepPage(-1)}
              disabled={currentPage <= 1}
              aria-label="Previous page"
              title="Previous page (←)"
              className="r-ibtn !h-8 !min-w-8 !rounded-full"
            >
              <IconChevronLeft size={15} />
            </button>
            {jumping ? (
              <input
                className="h-6 w-10 rounded-md border border-[var(--r-border-hi)] bg-transparent text-center font-mono text-[11px] text-[var(--r-text)] focus:outline-none"
                value={jumpValue}
                inputMode="numeric"
                aria-label="Jump to page"
                onChange={(e) => setJumpValue(e.target.value.replace(/[^0-9]/g, ''))}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    const n = Number.parseInt(jumpValue, 10)
                    setJumping(false)
                    if (!Number.isNaN(n)) goToPage(n)
                  } else if (e.key === 'Escape') {
                    e.preventDefault()
                    e.stopPropagation()
                    setJumping(false)
                  }
                }}
                onBlur={() => {
                  const n = Number.parseInt(jumpValue, 10)
                  setJumping(false)
                  if (!Number.isNaN(n)) goToPage(n)
                }}
                onFocus={(e) => e.currentTarget.select()}
                autoFocus
              />
            ) : (
              <button
                type="button"
                onClick={() => {
                  setJumpValue(String(currentPage))
                  setJumping(true)
                }}
                aria-label="Jump to page"
                title="Jump to page"
                className="min-w-[3.4rem] px-1 text-center font-mono text-[11.5px] tabular-nums text-[var(--r-muted)] transition hover:text-[var(--r-text)]"
              >
                {currentPage} / {numPages}
              </button>
            )}
            <button
              type="button"
              onClick={() => stepPage(1)}
              disabled={currentPage >= numPages}
              aria-label="Next page"
              title="Next page (→)"
              className="r-ibtn !h-8 !min-w-8 !rounded-full"
            >
              <IconChevronRight size={15} />
            </button>
          </div>
        </div>
      )}

      {/* search panel + settings drawer hang off the chrome */}
      <ReaderSearch
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        doc={docProxy}
        numPages={numPages}
        onJump={goToPage}
      />
      <ReaderSettings
        prefs={readerPrefs}
        setPrefs={onReaderPrefs}
        inputMode={ink.prefs.inputMode}
        onInputMode={(m) => ink.setPrefs({ inputMode: m })}
        panel={settingsPanel}
        setPanel={setSettingsPanel}
      />

      {/* the library: every paper across units, one click away */}
      <ReaderSidebar
        open={libOpen}
        paper={paper}
        onSwitch={(p) => {
          setLibOpen(false)
          onSwitchPaper(p)
        }}
        onClose={() => setLibOpen(false)}
        onCloseReader={onClose}
      />
    </div>
  )
}
