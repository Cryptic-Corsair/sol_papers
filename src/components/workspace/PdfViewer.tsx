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
 * top is shared, so annotations survive every switch. The mark scheme is a
 * third document with its own page count: switching to it (and back) keeps
 * each side's page and place — the first look carries the reader's current
 * page across, and the mark scheme then remembers where it was left.
 *
 * Side by side: the reader can split into this practice pane plus a
 * reference pane showing any two of blank, solved and the mark scheme,
 * each scrolling on its own.
 *
 * Chrome layout:
 * - Row 1 — the document: library, paper identity, search, settings,
 *   full screen and exit.
 * - Row 2 — paper identity, Blank/Solved/MS, the side-by-side toggle,
 *   Annotate and zoom. There is no page indicator or page navigator in
 *   this control row.
 * - Annotation tools live in their own movable dock.
 *
 * Zoom opens at the responsive default (70% on tablets and larger
 * screens, fit width on phones); pinch and (Ctrl+)wheel gestures
 * additionally wait for "pinch & wheel zoom" in settings.
 *
 * Page display: continuous (all pages in one scroll) or single page at a
 * time (the slot stack swaps with the page).
 *
 * The library sidebar swaps papers in place; the shell remounts per paper.
 */

import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { FileWarning, Loader2 } from 'lucide-react'
import type { PDFDocumentProxy } from 'pdfjs-dist'
import { versionedPaperUrl, type Paper } from '@/lib/papers'
import {
  ZOOM_STEPS,
  defaultZoomIndex,
  type ReaderPrefs,
} from '@/lib/annotate/types'
import { AnnotationSurface } from './annotate/AnnotationSurface'
import { useAnnotationSession } from './annotate/useAnnotationSession'
import { type DocEntry, PageSlot } from './PageSlot'
import { SplitPane } from './SplitPane'
import ReaderToolbar, { type ToolDrawer } from './ReaderToolbar'
import { ReaderTopBar } from './ReaderTopBar'
import { ReaderSidebar } from './ReaderSidebar'
import { ReaderSettings, type SettingsPanel } from './ReaderSettings'
import { ReaderSearch } from './ReaderSearch'
import { AssistantPane } from './AssistantPane'

export type ViewerMode = 'solved' | 'blank' | 'ms'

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

export function PdfViewer({
  paper,
  mode = 'solved',
  onModeChange,
  onBlankReadyChange,
  onMsReadyChange,
  readerPrefs,
  onReaderPrefs,
  annotating,
  onAnnotatingChange,
  focus,
  onToggleFocus,
  onClose,
  onSwitchPaper,
  assistantOpen,
  onAssistantOpenChange,
}: {
  paper: Paper
  mode?: ViewerMode
  onModeChange?: (mode: ViewerMode) => void
  /** Reports when the blank counterpart is loaded and toggling is safe. */
  onBlankReadyChange?: (ready: boolean) => void
  /** Reports when the mark scheme document is loaded and viewing is safe. */
  onMsReadyChange?: (ready: boolean) => void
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
  /** The assistant pane lives above this shell (in PaperReader) so it
   *  survives paper switches and never gets closed by opening something
   *  else — a docked pane, not a popup. */
  assistantOpen: boolean
  onAssistantOpenChange: (open: boolean) => void
}) {
  const scrollRef = useRef<HTMLDivElement>(null)
  // The empty alignment strip above the practice pane in split view — the
  // annotation dock's parking spot. It exists whether or not annotating is
  // on: it is the space that keeps both panes' toolbars at the same height.
  const splitStripRef = useRef<HTMLDivElement | null>(null)
  const [status, setStatus] = useState<Status>('loading')
  const [primary, setPrimary] = useState<DocEntry | null>(null)
  const [blank, setBlank] = useState<DocEntry | null>(null)
  const [msDoc, setMsDoc] = useState<DocEntry | null>(null)
  const [containerWidth, setContainerWidth] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const pageRef = useRef(1)
  // Live reading position — the page under the 35% reading line plus the
  // depth into it — updated on every scroll and every page turn, so it is
  // always current whenever a view switch needs it.
  const livePosRef = useRef<{ page: number; frac: number }>({ page: 1, frac: 0 })
  // Per-view memory: solved and blank are the same pages and share one
  // entry; the mark scheme is its own document and keeps its own.
  const viewPosRef = useRef<{
    qp: { page: number; frac: number } | null
    ms: { page: number; frac: number } | null
  }>({ qp: null, ms: null })
  const pendingRestoreRef = useRef<{ page: number; frac: number } | null>(null)
  const zoomAnchor = useRef<ZoomAnchor | null>(null)
  const lastRenderWidth = useRef(0)

  // Reader chrome panels (tool drawers are owned by row 2 / the strip).
  const [drawer, setDrawer] = useState<ToolDrawer>(null)
  const [settingsPanel, setSettingsPanel] = useState<SettingsPanel>(null)
  const [searchOpen, setSearchOpen] = useState(false)
  const settingsButtonRef = useRef<HTMLButtonElement>(null)
  const searchButtonRef = useRef<HTMLButtonElement>(null)
  // The open/close state lives in PaperReader so the pane survives paper
  // switches; this shell only mirrors it and captures anchors on close.
  const setAssistantOpen = onAssistantOpenChange
  const [assistantDragging, setAssistantDragging] = useState(false)
  const assistantButtonRef = useRef<HTMLButtonElement>(null)
  const [libOpen, setLibOpen] = useState(false)
  const [printBusy, setPrintBusy] = useState(false)
  const [docProxy, setDocProxy] = useState<PDFDocumentProxy | null>(null)

  // Keep chrome-only interactions from rebuilding the PDF page tree. The
  // assistant is deliberately absent from this list: it is a docked pane,
  // and opening the library, search or settings never closes it.
  const closeChromePanels = useCallback(() => {
    setDrawer(null)
    setSettingsPanel(null)
    setSearchOpen(false)
    setLibOpen(false)
  }, [])
  const openLibrary = useCallback(() => {
    closeChromePanels()
    setLibOpen(true)
  }, [closeChromePanels])
  const closeLibrary = useCallback(() => setLibOpen(false), [])
  const switchFromLibrary = useCallback((nextPaper: Paper) => {
    setLibOpen(false)
    onSwitchPaper(nextPaper)
  }, [onSwitchPaper])

  // Side-by-side view: pane A is this scroll host (the practice pane, with
  // the ink); pane B is the reference pane, which can show any of the
  // three documents. The split flag, the side's document choice and its
  // last scroll offset live here, so closing and reopening the split keeps
  // them.
  const [split, setSplit] = useState(false)
  const [sideView, setSideView] = useState<ViewerMode>(() =>
    paper.ms ? 'ms' : paper.qp ? 'blank' : 'solved',
  )
  const sideScrollRef = useRef(0)
  const onSideScroll = useCallback((top: number) => {
    sideScrollRef.current = top
  }, [])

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
  const liveRenderWidth = Math.round(containerWidth * zoom)
  // While the assistant's divider is dragged the paper keeps its exact
  // pixels: the committed render width is frozen for the gesture and the
  // pages reflow once, on release — no mid-drag re-rasterisation churn.
  const dragFreezeRef = useRef(liveRenderWidth)
  useLayoutEffect(() => {
    if (!assistantDragging) dragFreezeRef.current = liveRenderWidth
  }, [assistantDragging, liveRenderWidth])
  const renderWidth = assistantDragging ? dragFreezeRef.current : liveRenderWidth
  // The mark scheme is a different document with a different page count and
  // (in principle) page geometry, so everything page-related reads from the
  // document the mode actually shows.
  const activeDoc = mode === 'ms' ? msDoc : primary
  const numPages = activeDoc?.numPages ?? 0
  const ratio = activeDoc?.ratio ?? 842 / 595
  const blankReady = !!blank
  const msReady = !!msDoc
  const single = readerPrefs.pageDisplay === 'single'
  const url =
    mode === 'blank' && paper.qp
      ? versionedPaperUrl(paper.qp)
      : mode === 'ms' && paper.ms
        ? versionedPaperUrl(paper.ms)
        : versionedPaperUrl(paper.href)

  // Lift readiness so the shell can guard the S shortcut against toggling
  // to a document that has not finished loading yet, and the MS pill
  // against a mark scheme that has not arrived yet.
  useEffect(() => {
    onBlankReadyChange?.(blankReady)
  }, [blankReady, onBlankReadyChange])
  useEffect(() => {
    onMsReadyChange?.(msReady)
  }, [msReady, onMsReadyChange])

  // Switching views never throws the reader back to page one. Solved and
  // blank are the same pages in the same slots, so their switch touches
  // nothing at all — the scroll simply stays. The mark scheme is a
  // different document: each side remembers the page and place it was left
  // at, and the first look at the mark scheme carries the reader's current
  // page across, clamped to the mark scheme's own length.
  const modeRef = useRef(mode)
  useLayoutEffect(() => {
    if (modeRef.current === mode) return
    const from = modeRef.current
    modeRef.current = mode
    const captured = { ...livePosRef.current }
    if (from === 'ms') viewPosRef.current.ms = captured
    else viewPosRef.current.qp = captured
    // Solved↔blank: same document, same slots — leave the paper exactly
    // where it is.
    if (from !== 'ms' && mode !== 'ms') return
    pendingRestoreRef.current =
      (mode === 'ms' ? viewPosRef.current.ms : viewPosRef.current.qp) ?? captured
  }, [mode])

  // Land the restore once the target document's slots are committed —
  // switching to the mark scheme before its document has finished loading
  // waits here until its pages exist. Single-page display swaps the slot
  // and the freshly-swapped-page effect completes the move.
  useLayoutEffect(() => {
    const target = pendingRestoreRef.current
    if (!target || numPages <= 0) return
    pendingRestoreRef.current = null
    const page = Math.min(numPages, Math.max(1, target.page))
    livePosRef.current = { page, frac: single ? 0 : target.frac }
    pageRef.current = page
    setCurrentPage(page)
    if (single) return
    const host = scrollRef.current
    const el = host?.querySelector<HTMLElement>(`[data-page="${page}"]`)
    if (host && el) {
      const mark = el.offsetTop + target.frac * el.offsetHeight
      host.scrollTop = Math.max(0, mark - host.clientHeight * 0.35)
    }
  }, [mode, numPages, single, status])

  // Annotate mode belongs to the question paper — the mark scheme is
  // reference material, never a canvas. Leaving annotate mode behind when
  // the user switches to the mark scheme keeps the ink tools honest.
  useEffect(() => {
    if (mode === 'ms' && annotating) onAnnotatingChange(false)
  }, [mode, annotating, onAnnotatingChange])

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
    setMsDoc(null)
    setDocProxy(null)
    setCurrentPage(1)
    pageRef.current = 1
    livePosRef.current = { page: 1, frac: 0 }
    pendingRestoreRef.current = null
    viewPosRef.current = { qp: null, ms: null }
    setDrawer(null)
    setSettingsPanel(null)
    setSearchOpen(false)

    const load = async (docUrl: string, role: 'primary' | 'blank' | 'ms') => {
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
        } else if (role === 'ms') {
          setMsDoc(entry)
        } else {
          setBlank(entry)
        }
      } catch (err) {
        console.error(`pdf load failed (${role})`, err)
        if (!cancelled && role === 'primary') setStatus('error')
      }
    }
    void load(versionedPaperUrl(paper.href), 'primary')
    if (paper.qp) void load(versionedPaperUrl(paper.qp), 'blank')
    if (paper.ms) void load(versionedPaperUrl(paper.ms), 'ms')

    return () => {
      cancelled = true
      loaded.forEach((d) => void d.destroy())
    }
  }, [paper.href, paper.qp, paper.ms])

  // Track the available width so pages fit the pane exactly. The padding is
  // read from the computed style (px-4 on phones, px-10 on larger screens) —
  // a hardcoded guess here is what once pushed every page off-centre to the
  // right, bleeding past the screen edge.
  useEffect(() => {
    const host = scrollRef.current
    if (!host) return
    let lastWidth = Number.NaN
    const measure = () => {
      const cs = window.getComputedStyle(host)
      const padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight)
      const nextWidth = Math.max(0, host.clientWidth - padX)
      // ResizeObserver also fires for height-only changes. Do not schedule
      // a React update unless the available page width really changed.
      if (Math.abs(nextWidth - lastWidth) < 0.5) return
      lastWidth = nextWidth
      setContainerWidth(nextWidth)
    }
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
    // The page nodes are stable between mode/document changes. Cache the
    // node list once per document instead of querying the whole pane on every
    // scroll frame, then binary-search the reading line's page.
    const pages = Array.from(host.querySelectorAll<HTMLElement>('[data-page]'))
    let raf = 0
    const onScroll = () => {
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        const mark = host.scrollTop + host.clientHeight * 0.35
        let low = 0
        let high = pages.length - 1
        let index = 0
        while (low <= high) {
          const mid = (low + high) >> 1
          if (pages[mid].offsetTop <= mark) {
            index = mid
            low = mid + 1
          } else {
            high = mid - 1
          }
        }
        const el = pages[index]
        const current = el ? Number(el.dataset.page) || 1 : 1
        const top = el?.offsetTop ?? 0
        const height = el?.offsetHeight ?? 0
        const frac = height > 0 ? Math.min(1, Math.max(0, (mark - top) / height)) : 0
        if (current !== pageRef.current) {
          pageRef.current = current
          setCurrentPage(current)
        }
        livePosRef.current = { page: current, frac }
      })
    }
    host.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      host.removeEventListener('scroll', onScroll)
      cancelAnimationFrame(raf)
    }
  }, [status, numPages, single, mode])

  // Single-page mode: a freshly swapped page always starts at the top. The
  // pane scrolls when a zoom step makes the page larger than it, so without
  // this the next page would open at the previous one's scroll position.
  useEffect(() => {
    if (!single) return
    const host = scrollRef.current
    if (host) host.scrollTo({ top: 0 })
  }, [currentPage, single])

  const goToPage = useCallback(
    (page: number) => {
      const target = Math.min(numPages, Math.max(1, page))
      pageRef.current = target
      livePosRef.current = { page: target, frac: 0 }
      setCurrentPage(target)
      if (single) return
      const host = scrollRef.current
      if (!host) return
      const el = host.querySelector<HTMLElement>(`[data-page="${target}"]`)
      if (el) host.scrollTo({ top: Math.max(0, el.offsetTop - 16), behavior: 'smooth' })
    },
    [numPages, single],
  )

  // Search always runs over the solved paper (it contains every page of the
  // blank one, plus the worked text). A jump from the mark scheme view first
  // returns to the solved paper, then lands on the hit once its slots exist.
  const pendingJumpRef = useRef<number | null>(null)
  const jumpSearch = useCallback(
    (page: number) => {
      if (mode === 'ms') {
        pendingJumpRef.current = page
        onModeChange?.('solved')
        return
      }
      goToPage(page)
    },
    [mode, goToPage, onModeChange],
  )
  useEffect(() => {
    if (mode === 'ms') return
    const pending = pendingJumpRef.current
    if (pending === null) return
    pendingJumpRef.current = null
    const raf = requestAnimationFrame(() => goToPage(pending))
    return () => cancelAnimationFrame(raf)
  }, [mode, goToPage])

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

  /** Side by side: open (or close) the reference pane. Pane A's width
   *  changes with the split, so its reading line is frozen first and the
   *  anchor machinery puts it back once the new width commits. */
  const toggleSplit = useCallback(() => {
    captureAnchor()
    setSplit((v) => !v)
  }, [captureAnchor])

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
        // The assistant is a docked pane, not a popup: Escape clears the
        // floating panels but never dismisses the conversation. When the
        // pane is the only thing open, Escape is simply swallowed here.
        if (settingsPanel || drawer || searchOpen || libOpen || assistantOpen) {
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
      // Ctrl/Cmd+K inside the reader toggles the paper library (the home
      // page's paper index), so one shortcut means "switch paper" both on
      // the archive and mid-paper. Halt here so the home handler never also
      // opens the modal on top of the reader.
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        e.stopImmediatePropagation()
        setDrawer(null)
        setSettingsPanel(null)
        setSearchOpen(false)
        setLibOpen((open) => !open)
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
            // Annotate belongs to the question paper; the mark scheme view
            // is read-only reference, so the shortcut is a no-op there.
            if (modeRef.current === 'ms') break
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
            g: { tool: 'hand' },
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
  }, [status, numPages, stepPage, goToPage, stepZoom, resetZoom, ink, settingsPanel, drawer, searchOpen, libOpen, assistantOpen])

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

  /** Download the active question paper. Solved papers intentionally have no download action. */
  const downloadDoc = useCallback(() => {
    const a = document.createElement('a')
    a.href = url
    a.download = url.split('/').pop() || 'question-paper.pdf'
    document.body.appendChild(a)
    a.click()
    a.remove()
  }, [url])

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

  // The continuous document's page list does not change as the reader
  // scrolls. Keeping this array stable lets memoized PageSlots and ink layers
  // ignore chrome-only state changes (opening the library, search or settings).
  const continuousPages = useMemo(
    () => Array.from({ length: numPages }, (_, i) => i + 1),
    [numPages, status],
  )
  const pagesToShow = single ? [pageRef.current] : continuousPages
  const pageSlots = useMemo(() => pagesToShow.map((n) => (
    <PageSlot
      key={n}
      pageNumber={n}
      primary={primary!}
      blank={blank}
      ms={msDoc}
      renderWidth={renderWidth}
      ratio={ratio}
      mode={mode}
      engine={ink.engine}
    />
  )), [pagesToShow, primary, blank, msDoc, renderWidth, ratio, mode, ink.engine])

  const topBar = (
    <ReaderTopBar
      paper={paper}
      focus={focus}
      onToggleFocus={onToggleFocus}
      onClose={onClose}
      onOpenLibrary={openLibrary}
      searchOpen={searchOpen}
      onSearchToggle={() => {
        // A click on the panel's own button closes it; opening one panel
        // always closes the others, exactly like the search/settings pair.
        if (searchOpen) {
          setSearchOpen(false)
          return
        }
        closeChromePanels()
        setSearchOpen(true)
      }}
      settingsOpen={settingsPanel === 'drawer'}
      settingsButtonRef={settingsButtonRef}
      searchButtonRef={searchButtonRef}
      assistantOpen={assistantOpen}
      assistantButtonRef={assistantButtonRef}
      onAssistantToggle={() => {
        if (assistantOpen) {
          captureAnchor()
          setAssistantOpen(false)
          return
        }
        closeChromePanels()
        // The practice pane is about to give up its width to the assistant
        // pane — freeze the reading line first, like the split toggle does,
        // so the reflow puts it back once the new width commits.
        captureAnchor()
        setAssistantOpen(true)
      }}
      onSettingsToggle={() => {
        if (settingsPanel === 'drawer') {
          setSettingsPanel(null)
          return
        }
        closeChromePanels()
        setSettingsPanel('drawer')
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
          {/* The blank question paper and the official mark scheme are public
              documents, so a new-tab escape hatch is fine there. The solved
              sheet may only ever be viewed inside this reader — a raw tab
              hands the file to the browser's PDF viewer and its download
              button. */}
          {(mode === 'blank' && paper.qp) || (mode === 'ms' && paper.ms) ? (
            <a
              href={url}
              target="_blank"
              rel="noreferrer"
              className="rounded-full bg-[var(--r-accent)] px-6 py-3 font-display text-sm font-semibold text-[var(--r-accent-ink)] transition hover:brightness-105"
            >
              Open in a new tab
            </a>
          ) : (
            <p className="font-mono text-xs tracking-wide text-[var(--r-faint)]">
              Solved papers open in this reader only.
            </p>
          )}
        </div>
        <ReaderSidebar
          open={libOpen}
          paper={paper}
          onSwitch={switchFromLibrary}
          onClose={closeLibrary}
          onCloseReader={onClose}
          theme={readerPrefs.theme}
        />
      </div>
    )
  }

  return (
    <div className="relative flex min-h-0 flex-1 flex-col bg-[var(--r-bg)]">
      {topBar}

      {/* row 2 — paper mode, zoom and the Annotate gate. Search and
          reader settings live in the document top bar. */}
      <ReaderToolbar
        paperLabel={`${paper.code} · ${paper.session}`}
        mode={mode}
        blankReady={blankReady}
        hasMs={!!paper.ms}
        msReady={msReady}
        onModeChange={onModeChange ?? (() => {})}
        split={split}
        onToggleSplit={toggleSplit}
        splitStripRef={splitStripRef}
        annotating={annotating}
        onAnnotatingChange={onAnnotatingChange}
        engine={ink.engine}
        prefs={ink.prefs}
        setPrefs={ink.setPrefs}
        saveState={ink.saveState}
        currentPage={currentPage}
        zoomIndex={zoomIndex}
        zoomPct={Math.round(zoom * 100)}
        onZoomStep={stepZoom}
        onZoomReset={resetZoom}
        drawer={drawer}
        setDrawer={(nextDrawer) => {
          setDrawer(nextDrawer)
          if (nextDrawer) {
            setSearchOpen(false)
            setSettingsPanel(null)
            setLibOpen(false)
          }
        }}
        onPrint={printDoc}
        onDownload={downloadDoc}
        printBusy={printBusy}
      />

      {/* pages — pane A (the practice pane) is the scroll host below; the
          annotation surface owns pointer routing (drawing, palm rejection,
          pan/zoom gestures) for everything inside it and goes inert the
          moment Annotate is off, so the paper is just paper. In the
          side-by-side view the reference pane joins it on the right and
          scrolls on its own.

          In split view the practice pane carries an empty alignment strip
          above its pages, the exact counterpart of the reference pane's own
          toolbar strip — so both panes' pages start level. The strip is not
          dead space: the annotation dock parks inside it while annotating
          (see ReaderToolbar), keeping the tools inside this pane. */}
      <div className="flex min-h-0 min-w-0 flex-1">
        <div
          className={
            split && !assistantOpen
              ? 'flex min-h-0 min-w-0 w-1/2 flex-none flex-col'
              : 'flex min-h-0 min-w-0 flex-1 basis-0 flex-col'
          }
        >
          {split && (
            <div
              ref={splitStripRef}
              className="flex h-[52px] shrink-0 items-center border-b border-[var(--r-border)] bg-[var(--r-chrome-2)] px-2"
              aria-hidden="true"
            />
          )}
          <div
            ref={scrollRef}
            className={`scroll-thin min-h-0 min-w-0 flex-1 overflow-auto px-4 py-6 ${split ? 'sm:px-5' : 'sm:px-10 sm:py-8'}`}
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
            // mx-auto + w-fit + min-w-full: the column always centres while it
            // fits, and once a zoom step makes it wider than the pane it grows
            // symmetrically and stays fully reachable by pan — never pinned to
            // one edge.
            <div className="mx-auto w-fit min-w-full">
              <AnnotationSurface
                engine={ink.engine}
                prefs={ink.prefs}
                active={annotating && mode !== 'ms'}
                renderWidth={renderWidth}
                scrollHostRef={scrollRef}
                onZoomAt={zoomAtClient}
                onEditorOpenChange={onEditorOpenChange}
              >
                {pageSlots}
              </AnnotationSurface>
            </div>
          )}
          </div>
        </div>

        {split && status === 'ready' && primary && (
          <SplitPane
            paper={paper}
            primary={primary}
            blank={blank}
            msDoc={msDoc}
            zoom={zoom}
            view={sideView}
            onViewChange={setSideView}
            initialScroll={sideScrollRef.current}
            onScrollPos={onSideScroll}
            onClose={toggleSplit}
            flexFill={assistantOpen}
            layoutSuspended={assistantDragging}
          />
        )}

        {/* the study assistant as a dual pane: draggable divider on its left
            edge, session-persistent conversation, markdown + math. It mounts
            whenever the reader is showing documents — including while they
            stream in — because its history and its answers come from the
            frozen files, not the live canvases. */}
        <AssistantPane
          open={assistantOpen}
          onClose={() => {
            captureAnchor()
            setAssistantOpen(false)
          }}
          paper={paper}
          mode={mode}
          currentPage={currentPage}
          onDragChange={setAssistantDragging}
          onSwitchPaper={onSwitchPaper}
        />
      </div>

      {/* search panel + settings drawer hang off the chrome. Jumping to a
          hit keeps the panel open so Enter can cycle through results. */}
      <ReaderSearch
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        doc={docProxy}
        numPages={primary?.numPages ?? 0}
        currentPage={currentPage}
        onJump={jumpSearch}
        anchorRef={searchButtonRef}
      />

      <ReaderSettings
        prefs={readerPrefs}
        setPrefs={onReaderPrefs}
        inputMode={ink.prefs.inputMode}
        onInputMode={(m) => ink.setPrefs({ inputMode: m })}
        panel={settingsPanel}
        setPanel={setSettingsPanel}
        anchorRef={settingsButtonRef}
      />

      {/* the library: every paper across units, one click away */}
      <ReaderSidebar
        open={libOpen}
        paper={paper}
        onSwitch={switchFromLibrary}
        onClose={closeLibrary}
        onCloseReader={onClose}
        theme={readerPrefs.theme}
      />
    </div>
  )
}
