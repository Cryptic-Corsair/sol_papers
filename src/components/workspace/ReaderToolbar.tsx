'use client'

/*
 * Reader controls and a separate floating annotation dock.
 *
 * The permanent reader row keeps Blank/Solved, page navigation, search,
 * settings and zoom. While annotating, a single capsule dock floats above the
 * paper. Its first five tools are always present; expanding reveals the
 * secondary tools in the same horizontally-scrollable rail.
 *
 * The four-dot grip moves the dock. The orientation control changes it
 * between horizontal and vertical layouts; the dock snaps beneath the reader
 * rows when brought to the top, or to a screen edge in vertical mode.
 *
 * Hand reuses the reader's stylus-only input mode, so fingers pan the paper
 * while a stylus can continue to write. Tool settings stay in anchored
 * drawers, and the existing annotation engine remains unchanged.
 */

import { memo, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { createPortal } from 'react-dom'
import {
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  Download,
  Eraser,
  Hand,
  Highlighter,
  Loader2,
  Lasso,
  Minus,
  MoreHorizontal,
  Pen as PenIcon,
  Pencil,
  PenLine,
  Plus,
  Printer,
  Redo2,
  Ruler,
  RotateCw,
  Search,
  Settings,
  Shapes,
  Trash2,
  Type,
  Undo2,
  X,
  Check,
} from 'lucide-react'
import type { InkEngine } from '@/lib/annotate/engine'
import {
  HL_COLORS,
  HL_SIZES,
  PEN_COLORS,
  PEN_SIZES,
  SHAPE_SIZES,
  SHAPE_KINDS,
  TEXT_SIZES,
  ZOOM_STEPS,
  type InkPrefs,
  type ToolId,
} from '@/lib/annotate/types'
import type { ViewerMode } from './PdfViewer'
import { ShapeGlyph } from './ShapeGlyph'
import type { SaveState } from './annotate/useAnnotationSession'

export type ToolDrawer = 'pen' | 'highlighter' | 'eraser' | 'shapes' | 'text' | 'clear' | null

const PEN_NAMES = ['Fine', 'Medium', 'Thick']
const HL_NAMES = ['Thin', 'Medium', 'Thick']
const SHAPE_SIZE_NAMES = ['Thin', 'Medium', 'Thick']

const COLOR_NAMES: Record<string, string> = {
  '#1f1d1a': 'Ink black',
  '#1d4ed8': 'Blue',
  '#dc2626': 'Red',
  '#0f766e': 'Teal',
  '#ea580c': 'Orange',
  '#7c3aed': 'Purple',
}

/** Drawer widths, so the anchor can center each drawer under its button. */
const DRAWER_WIDTH: Record<Exclude<ToolDrawer, null>, number> = {
  pen: 258,
  highlighter: 252,
  eraser: 244,
  shapes: 322,
  text: 244,
  clear: 244,
}

const STRIP_KEY = 'sp-extra-row'
const DOCK_KEY = 'sp-annotation-dock-v2'

type DockOrientation = 'horizontal' | 'vertical'
interface DockLayout {
  x: number
  y: number
  orientation: DockOrientation
  dockedTop: boolean
}

const SAVE_DOT: Record<SaveState, string> = {
  idle: 'bg-emerald-400/80',
  pending: 'bg-amber-400 animate-pulse',
  saved: 'bg-emerald-400',
  error: 'bg-red-400',
}

const SAVE_TEXT: Record<SaveState, string> = {
  idle: 'Saved on this device',
  pending: 'Saving…',
  saved: 'Saved on this device',
  error: 'Storage blocked — ink kept for this session',
}

interface ReaderToolbarProps {
  mode: ViewerMode
  blankReady: boolean
  onModeChange: (mode: ViewerMode) => void
  annotating: boolean
  onAnnotatingChange: (v: boolean) => void
  engine: InkEngine
  prefs: InkPrefs
  setPrefs: (patch: Partial<InkPrefs>) => void
  saveState: SaveState
  /** The page the reader currently shows — "clear this page" needs it. */
  currentPage: number
  numPages: number
  goToPage: (page: number) => void
  stepPage: (delta: number) => void
  zoomIndex: number
  zoomPct: number
  onZoomStep: (delta: number) => void
  onZoomReset: () => void
  searchOpen: boolean
  onSearchToggle: () => void
  settingsOpen: boolean
  onSettingsToggle: () => void
  drawer: ToolDrawer
  setDrawer: (d: ToolDrawer) => void
  onDownload: () => void
  onPrint: () => void
  printBusy: boolean
}

const ReaderToolbar = memo(function ReaderToolbar({
  mode,
  blankReady,
  onModeChange,
  annotating,
  onAnnotatingChange,
  engine,
  prefs,
  setPrefs,
  saveState,
  currentPage,
  numPages,
  goToPage,
  stepPage,
  zoomIndex,
  zoomPct,
  onZoomStep,
  onZoomReset,
  searchOpen,
  onSearchToggle,
  settingsOpen,
  onSettingsToggle,
  drawer,
  setDrawer,
  onDownload,
  onPrint,
  printBusy,
}: ReaderToolbarProps) {
  useSyncExternalStore(engine.subscribe, engine.getSnapshot)
  const [confirmClearAll, setConfirmClearAll] = useState(false)
  // extraOpen is the expanded state. Retracting the dock keeps the five
  // primary instruments visible and hides only the secondary tools.
  const [extraOpen, setExtraOpen] = useState(() => {
    try {
      const saved = window.localStorage.getItem(STRIP_KEY)
      return saved === null ? true : saved === 'open'
    } catch {
      return true
    }
  })
  const [moreOpen, setMoreOpen] = useState(false)
  const [dockLayout, setDockLayout] = useState<DockLayout>(() => {
    const width = typeof window === 'undefined' ? 560 : Math.min(560, window.innerWidth - 24)
    const fallback: DockLayout = {
      x: typeof window === 'undefined' ? 12 : Math.max(12, (window.innerWidth - width) / 2),
      y: 166,
      orientation: 'horizontal',
      dockedTop: true,
    }
    try {
      const saved = JSON.parse(window.localStorage.getItem(DOCK_KEY) || 'null') as Partial<DockLayout> | null
      if (!saved) return fallback
      return {
        x: Number.isFinite(saved.x) ? Number(saved.x) : fallback.x,
        y: Number.isFinite(saved.y) ? Number(saved.y) : fallback.y,
        orientation: saved.orientation === 'vertical' ? 'vertical' : 'horizontal',
        dockedTop: saved.dockedTop === true,
      }
    } catch {
      return fallback
    }
  })
  const confirmTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const dragRef = useRef<{
    pointerId: number
    startX: number
    startY: number
    originX: number
    originY: number
  } | null>(null)
  // Which pen the pen drawer edits; fixed the moment the drawer opens.
  const [penTab, setPenTab] = useState<1 | 2>(prefs.tool === 'pen2' ? 2 : 1)
  // Page-jump state lives with the page counter, like the original reader.
  const [jumping, setJumping] = useState(false)
  const [jumpValue, setJumpValue] = useState('')

  // The dock and its drawers use viewport coordinates, allowing the dock to
  // float freely while the PDF itself scrolls underneath it.
  const dockRef = useRef<HTMLDivElement>(null)
  const toolbarRootRef = useRef<HTMLDivElement>(null)
  const [portalRoot, setPortalRoot] = useState<Element | null>(null)
  const [dockThemeStyle, setDockThemeStyle] = useState<React.CSSProperties>({})
  const stripRef = useRef<HTMLDivElement>(null)
  const [drawerAnchor, setDrawerAnchor] = useState({ left: 8, top: 156 })

  // A drawer opened from a tool that disappears must not linger.
  useEffect(() => {
    if (
      !annotating ||
      (!extraOpen && (drawer === 'shapes' || drawer === 'text' || drawer === 'highlighter' || drawer === 'clear'))
    ) {
      setDrawer(null)
    }
  }, [annotating, extraOpen, drawer, setDrawer])

  useEffect(() => {
    const resolvePortalRoot = () => setPortalRoot(document.fullscreenElement ?? document.body)
    resolvePortalRoot()
    document.addEventListener('fullscreenchange', resolvePortalRoot)
    return () => document.removeEventListener('fullscreenchange', resolvePortalRoot)
  }, [])

  useEffect(() => {
    const reader = toolbarRootRef.current?.closest('.paper-reader')
    if (!reader) return
    const syncTheme = () => {
      const computed = window.getComputedStyle(reader)
      const names = ['--r-chrome', '--r-border-hi', '--r-panel-hi', '--r-text', '--r-muted', '--r-faint', '--r-accent', '--r-accent-ink', '--r-border']
      const next: React.CSSProperties = {}
      for (const name of names) (next as Record<string, string>)[name] = computed.getPropertyValue(name).trim()
      setDockThemeStyle(next)
    }
    syncTheme()
    const observer = new MutationObserver(syncTheme)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme', 'class', 'style'] })
    return () => observer.disconnect()
  }, [annotating])

  useEffect(() => {
    try {
      window.localStorage.setItem(DOCK_KEY, JSON.stringify(dockLayout))
    } catch {
      /* best effort */
    }
  }, [dockLayout])

  useEffect(() => {
    const onResize = () => {
      setDockLayout((current) => {
        const width = current.orientation === 'horizontal' ? Math.min(560, window.innerWidth - 24) : 64
        const height = current.orientation === 'horizontal' ? 58 : Math.min(640, window.innerHeight * 0.78)
        return {
          ...current,
          x: current.dockedTop && current.orientation === 'horizontal'
            ? 0
            : Math.max(12, Math.min(current.x, window.innerWidth - width - 12)),
          y: current.dockedTop && current.orientation === 'horizontal'
            ? 166
            : Math.max(12, Math.min(current.y, window.innerHeight - height - 12)),
        }
      })
    }
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  const toggleExtra = () => {
    setExtraOpen((v) => {
      try {
        window.localStorage.setItem(STRIP_KEY, v ? 'closed' : 'open')
      } catch {
        /* best effort */
      }
      return !v
    })
  }

  /** Position a drawer under its anchor, clamped to the visible viewport. */
  const anchorFor = (key: string, w: number) => {
    const btn = stripRef.current?.querySelector<HTMLButtonElement>(`[data-anchor="${key}"]`)
    if (!btn) return { left: 8, top: 156 }
    const rect = btn.getBoundingClientRect()
    const width = Math.min(w, window.innerWidth - 16)
    const left = Math.min(
      Math.max(8, rect.left + rect.width / 2 - width / 2),
      Math.max(8, window.innerWidth - width - 8),
    )
    const drawerMaxHeight = Math.min(520, window.innerHeight * 0.7)
    const top = Math.min(rect.bottom + 8, Math.max(8, window.innerHeight - drawerMaxHeight - 8))
    return { left, top }
  }

  const showDrawer = (
    d: Exclude<ToolDrawer, null>,
    anchorKey = d,
    penIndex?: 1 | 2,
  ) => {
    if (d === 'pen') setPenTab(penIndex ?? (prefs.tool === 'pen2' ? 2 : 1))
    if (d === 'clear') setConfirmClearAll(false)
    setDrawerAnchor(anchorFor(anchorKey, DRAWER_WIDTH[d]))
    setDrawer(d)
  }

  const openDrawer = (d: Exclude<ToolDrawer, null>) => {
    if (drawer === d) {
      setDrawer(null)
      return
    }
    const key = d === 'pen' && prefs.tool === 'pen2' ? 'pen2' : d
    showDrawer(d, key)
  }

  const reanchor = () => {
    if (!drawer) return
    const key = drawer === 'pen' && prefs.tool === 'pen2' ? 'pen2' : drawer
    setDrawerAnchor(anchorFor(key, DRAWER_WIDTH[drawer]))
  }

  const pickTool = (tool: ToolId) => {
    setPrefs({ tool, inputMode: 'any' })
    setDrawer(null)
  }

  /** Selecting a drawing instrument exits Hand mode; tapping the same tool
   *  again opens its settings drawer. */
  const toolTap = (tool: ToolId, itsDrawer: Exclude<ToolDrawer, null>) => {
    if (prefs.inputMode === 'stylus') {
      pickTool(tool)
      return
    }
    if (prefs.tool === tool) openDrawer(itsDrawer)
    else pickTool(tool)
  }

  const toolDoubleTap = (itsDrawer: Exclude<ToolDrawer, null>, tool: ToolId) => {
    setPrefs({ tool, inputMode: 'any' })
    const key = itsDrawer === 'pen' ? (tool === 'pen2' ? 'pen2' : 'pen') : itsDrawer
    showDrawer(itsDrawer, key, itsDrawer === 'pen' ? (tool === 'pen2' ? 2 : 1) : undefined)
  }

  const dockSize = () => dockLayout.orientation === 'horizontal'
    ? { width: Math.min(560, window.innerWidth - 24), height: 58 }
    : { width: 64, height: Math.min(640, window.innerHeight * 0.78) }

  const startDockDrag = (e: React.PointerEvent<HTMLButtonElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setDrawer(null)
    setMoreOpen(false)
    const rect = dockRef.current?.getBoundingClientRect()
    e.currentTarget.setPointerCapture(e.pointerId)
    dragRef.current = {
      pointerId: e.pointerId,
      startX: e.clientX,
      startY: e.clientY,
      originX: rect?.left ?? dockLayout.x,
      originY: rect?.top ?? dockLayout.y,
    }
  }

  const moveDockDrag = (e: React.PointerEvent<HTMLButtonElement>) => {
    const drag = dragRef.current
    if (!drag || drag.pointerId !== e.pointerId) return
    const { width, height } = dockSize()
    const x = Math.max(12, Math.min(drag.originX + e.clientX - drag.startX, window.innerWidth - width - 12))
    const y = Math.max(12, Math.min(drag.originY + e.clientY - drag.startY, window.innerHeight - height - 12))
    setDockLayout((current) => ({ ...current, x, y, dockedTop: false }))
  }

  const endDockDrag = (e: React.PointerEvent<HTMLButtonElement>) => {
    const drag = dragRef.current
    if (!drag || drag.pointerId !== e.pointerId) return
    const finalX = drag.originX + e.clientX - drag.startX
    const finalY = drag.originY + e.clientY - drag.startY
    dragRef.current = null
    const { width } = dockSize()
    let next = { ...dockLayout }
    const readerBottom = toolbarRootRef.current?.getBoundingClientRect().bottom ?? 166
    if (dockLayout.orientation === 'horizontal' && finalY <= readerBottom + 48) {
      next = { ...next, x: 0, y: readerBottom, dockedTop: true }
    } else if (dockLayout.orientation === 'vertical') {
      const nearLeft = finalX < 120
      const nearRight = finalX > window.innerWidth - 120
      next.x = nearLeft ? 12 : nearRight ? window.innerWidth - width - 12 : Math.max(12, Math.min(finalX, window.innerWidth - width - 12))
      next.y = Math.max(12, Math.min(finalY, window.innerHeight - dockSize().height - 12))
      next.dockedTop = false
    } else {
      next.x = Math.max(12, Math.min(finalX, window.innerWidth - width - 12))
      next.y = Math.max(12, Math.min(finalY, window.innerHeight - 58 - 12))
      next.dockedTop = false
    }
    setDockLayout(next)
    try {
      e.currentTarget.releasePointerCapture(e.pointerId)
    } catch {
      /* pointer capture may already have been released */
    }
  }

  const toggleDockOrientation = () => {
    setDrawer(null)
    setMoreOpen(false)
    setDockLayout((current) => {
      if (current.orientation === 'horizontal') {
        return {
          ...current,
          orientation: 'vertical',
          x: Math.max(12, window.innerWidth - 100),
          y: Math.max(12, Math.min(current.y, window.innerHeight - Math.min(640, window.innerHeight * 0.78) - 12)),
          dockedTop: false,
        }
      }
      const width = Math.min(560, window.innerWidth - 24)
      return {
        ...current,
        orientation: 'horizontal',
        x: Math.max(12, (window.innerWidth - width) / 2),
        y: Math.max(12, Math.min(current.y, window.innerHeight - 70)),
        dockedTop: false,
      }
    })
  }

  const commitJump = () => {
    const n = Number.parseInt(jumpValue, 10)
    setJumping(false)
    if (!Number.isNaN(n)) goToPage(n)
  }

  return (
    <div ref={toolbarRootRef} className="relative z-40 shrink-0 bg-[var(--r-chrome-2)]">
      {/* ================================================ row 2 — permanent */}
      <div
        className="rail-scroll relative flex h-[46px] items-center gap-1.5 overflow-x-auto border-b border-[var(--r-border)] px-2 sm:px-3"
      >
        <span
          className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] bg-[var(--r-panel)]/70 p-0.5"
          role="group"
          aria-label="Switch between the blank question paper and the solved paper"
        >
          <ModePill
            active={mode === 'blank'}
            disabled={!blankReady}
            loading={!blankReady}
            onClick={() => onModeChange('blank')}
            label="Blank"
          />
          <ModePill active={mode === 'solved'} onClick={() => onModeChange('solved')} label="Solved" />
        </span>

        <button
          type="button"
          onClick={() => onAnnotatingChange(!annotating)}
          aria-pressed={annotating}
          aria-label={annotating ? 'Leave annotate mode' : 'Enter annotate mode'}
          title={annotating ? 'Leave annotate mode (A)' : 'Annotate this paper (A)'}
          className="r-ibtn !h-[34px] !shrink-0 !rounded-full !px-2.5 font-display text-[12px] font-semibold sm:!px-3.5"
          data-active={annotating ? 'true' : 'false'}
        >
          <PenLine size={16} aria-hidden="true" />
          <span className="hidden sm:inline">{annotating ? 'Annotating' : 'Annotate'}</span>
        </button>

        {/* page navigation — centred, exactly like the original toolbar */}
        <span className="mx-auto flex shrink-0 items-center gap-0.5 sm:gap-1">
          <button
            type="button"
            onClick={() => stepPage(-1)}
            disabled={currentPage <= 1}
            aria-label="Previous page"
            title="Previous page (←)"
            className="r-ibtn !h-8 !min-w-8 !rounded-full !px-0"
          >
            <ChevronLeft size={16} aria-hidden="true" />
          </button>
          {jumping ? (
            <input
              className="h-7 w-12 rounded-md border border-[var(--r-border-hi)] bg-transparent text-center font-mono text-xs text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
              value={jumpValue}
              inputMode="numeric"
              aria-label="Jump to page"
              placeholder={`1-${numPages}`}
              onChange={(e) => setJumpValue(e.target.value.replace(/[^0-9]/g, ''))}
              onKeyDown={(e) => {
                if (e.key === 'Enter') commitJump()
                else if (e.key === 'Escape') {
                  e.preventDefault()
                  e.stopPropagation()
                  setJumping(false)
                }
              }}
              onBlur={commitJump}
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
              className="min-w-[3.4rem] px-1 text-center font-mono text-[11.5px] tabular-nums text-[var(--r-muted)] transition hover:text-[var(--r-text)] sm:text-xs"
            >
              {numPages > 0 ? `${currentPage} / ${numPages}` : '…'}
            </button>
          )}
          <button
            type="button"
            onClick={() => stepPage(1)}
            disabled={numPages === 0 || currentPage >= numPages}
            aria-label="Next page"
            title="Next page (→)"
            className="r-ibtn !h-8 !min-w-8 !rounded-full !px-0"
          >
            <ChevronRight size={16} aria-hidden="true" />
          </button>
        </span>

        <button
          type="button"
          onClick={onSearchToggle}
          aria-pressed={searchOpen}
          aria-label="Search in document"
          title="Search (Ctrl/Cmd+F)"
          className="r-ibtn !shrink-0"
          data-active={searchOpen ? 'true' : 'false'}
        >
          <Search size={17} aria-hidden="true" />
        </button>
        <button
          type="button"
          onClick={onSettingsToggle}
          aria-pressed={settingsOpen}
          aria-haspopup="dialog"
          aria-label="Reader settings"
          title="Settings"
          className="r-ibtn !shrink-0"
          data-active={settingsOpen ? 'true' : 'false'}
        >
          <Settings size={17} aria-hidden="true" />
        </button>

        {/* zoom — back in the bar, like the original */}
        <span className="r-divider mx-0.5 hidden sm:block" aria-hidden="true" />
        <span className="flex shrink-0 items-center">
          <button
            type="button"
            onClick={() => onZoomStep(-1)}
            disabled={zoomIndex === 0}
            aria-label="Zoom out"
            title="Zoom out (−)"
            className="r-ibtn !h-8 !min-w-8 !px-0"
          >
            <Minus size={15} aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={onZoomReset}
            aria-label="Reset zoom"
            title="Reset zoom (0)"
            className="w-10 text-center font-mono text-[11.5px] tabular-nums text-[var(--r-muted)] transition hover:text-[var(--r-text)] sm:w-11 sm:text-xs"
          >
            {zoomPct}%
          </button>
          <button
            type="button"
            onClick={() => onZoomStep(1)}
            disabled={zoomIndex >= ZOOM_STEPS.length - 1}
            aria-label="Zoom in"
            title="Zoom in (+)"
            className="r-ibtn !h-8 !min-w-8 !px-0"
          >
            <Plus size={15} aria-hidden="true" />
          </button>
        </span>
      </div>

      {/* The dock is portalled to the document body so fixed viewport coordinates
          are not offset by transformed reader/page ancestors. */}
      {annotating && portalRoot && createPortal((
        <div
          ref={dockRef}
          data-orientation={dockLayout.orientation}
          data-docked-top={dockLayout.dockedTop ? 'true' : 'false'}
          className={`fixed z-[110] flex items-center border border-[var(--r-border-hi)] bg-[var(--r-chrome)] shadow-[0_10px_30px_rgba(0,0,0,0.2)] transition-[border-radius,width,height] duration-200 ${dockLayout.orientation === 'vertical' ? 'max-h-[78dvh] w-[64px] flex-col rounded-[22px] p-1' : dockLayout.dockedTop ? 'h-[58px] w-screen flex-row rounded-b-[14px] border-x-0 border-t-0 px-3 py-1' : 'h-[58px] w-[min(560px,calc(100vw-24px))] flex-row rounded-full px-2 py-1'}`}
          style={{ ...dockThemeStyle, left: dockLayout.dockedTop && dockLayout.orientation === 'horizontal' ? 0 : dockLayout.x, top: dockLayout.dockedTop && dockLayout.orientation === 'horizontal' ? (toolbarRootRef.current?.getBoundingClientRect().bottom ?? dockLayout.y) : dockLayout.y }}
        >
          <button
            type="button"
            aria-label="Drag annotation toolbar"
            title="Drag to move the toolbar"
            onPointerDown={startDockDrag}
            onPointerMove={moveDockDrag}
            onPointerUp={endDockDrag}
            onPointerCancel={endDockDrag}
            className={`group flex shrink-0 items-center justify-center rounded-full text-[var(--r-faint)] transition-colors hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] active:cursor-grabbing ${dockLayout.orientation === 'vertical' ? 'h-8 w-full' : 'h-9 w-8'}`}
            style={{ touchAction: 'none', cursor: 'grab' }}
          >
            <span className="grid grid-cols-2 gap-[4px]" aria-hidden="true">
              <span className="h-[4px] w-[4px] rounded-full bg-current" />
              <span className="h-[4px] w-[4px] rounded-full bg-current" />
              <span className="h-[4px] w-[4px] rounded-full bg-current" />
              <span className="h-[4px] w-[4px] rounded-full bg-current" />
            </span>
          </button>

          <div
            ref={stripRef}
            onScroll={reanchor}
            className={`rail-scroll flex min-w-0 flex-1 gap-1 ${dockLayout.orientation === 'vertical' ? 'max-h-[min(66dvh,560px)] flex-col items-center overflow-x-hidden overflow-y-auto' : 'flex-row items-center overflow-x-auto overflow-y-hidden'}`}
          >
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'pen' && prefs.inputMode !== 'stylus'}
              anchor="pen"
              onClick={() => toolTap('pen', 'pen')}
              onDoubleClick={() => toolDoubleTap('pen', 'pen')}
              title="Pen 1 (P) — tap again for color and nib"
              label="Pen 1"
            >
              <Pencil size={18} aria-hidden="true" />
              <span className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]" style={{ background: prefs.penColor }} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'pen2' && prefs.inputMode !== 'stylus'}
              anchor="pen2"
              onClick={() => {
                setPenTab(2)
                toolTap('pen2', 'pen')
              }}
              onDoubleClick={() => toolDoubleTap('pen', 'pen2')}
              title="Pen 2 (B) — your second favourite nib"
              label="Pen 2"
            >
              <PenIcon size={18} aria-hidden="true" />
              <span className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]" style={{ background: prefs.pen2Color }} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'eraser' && prefs.inputMode !== 'stylus'}
              anchor="eraser"
              onClick={() => toolTap('eraser', 'eraser')}
              onDoubleClick={() => toolDoubleTap('eraser', 'eraser')}
              title="Eraser (E) — tap again for eraser mode"
              label="Eraser"
            >
              <Eraser size={18} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={(prefs.tool === 'lasso' || prefs.tool === 'select') && prefs.inputMode !== 'stylus'}
              anchor="lasso"
              onClick={() => pickTool('lasso')}
              title="Lasso (L) — select and move annotations"
              label="Lasso"
            >
              <Lasso size={18} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.inputMode === 'stylus'}
              anchor="hand"
              onClick={() => {
                setPrefs({ inputMode: prefs.inputMode === 'stylus' ? 'any' : 'stylus' })
                setDrawer(null)
              }}
              title="Hand — use fingers to scroll without drawing"
              label="Hand"
            >
              <Hand size={18} aria-hidden="true" />
            </ToolButton>

            {extraOpen && (
              <>
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'highlighter' && prefs.inputMode !== 'stylus'}
                  anchor="highlighter"
                  onClick={() => toolTap('highlighter', 'highlighter')}
                  onDoubleClick={() => toolDoubleTap('highlighter', 'highlighter')}
                  title="Highlighter (H) — tap again for color and width"
                  label="Highlight"
                >
                  <Highlighter size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'shapes' && prefs.shape !== 'line' && prefs.inputMode !== 'stylus'}
                  anchor="shapes"
                  onClick={() => {
                    setPrefs({ tool: 'shapes', inputMode: 'any' })
                    openDrawer('shapes')
                  }}
                  onDoubleClick={() => {
                    setPrefs({ tool: 'shapes', inputMode: 'any' })
                    showDrawer('shapes')
                  }}
                  title="Shapes — lines, arrows and geometry"
                  label="Shapes"
                  chevron
                >
                  <Shapes size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'text' && prefs.inputMode !== 'stylus'}
                  anchor="text"
                  onClick={() => toolTap('text', 'text')}
                  onDoubleClick={() => toolDoubleTap('text', 'text')}
                  title="Text — add and edit notes"
                  label="Text"
                >
                  <Type size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'shapes' && prefs.shape === 'line' && prefs.inputMode !== 'stylus'}
                  anchor="ruler"
                  onClick={() => {
                    setPrefs({ tool: 'shapes', shape: 'line', inputMode: 'any' })
                    setDrawer(null)
                  }}
                  title="Ruler — draw straight lines"
                  label="Ruler"
                >
                  <Ruler size={18} aria-hidden="true" />
                </ToolButton>
                <span className={dockLayout.orientation === 'vertical' ? 'my-1 h-px w-9 shrink-0 bg-[var(--r-border)]' : 'mx-1 h-8 w-px shrink-0 bg-[var(--r-border)]'} aria-hidden="true" />
                <ToolButton orientation={dockLayout.orientation} disabled={!engine.canUndo} onClick={() => engine.undo()} title="Undo (Ctrl/Cmd+Z)" label="Undo">
                  <Undo2 size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton orientation={dockLayout.orientation} disabled={!engine.canRedo} onClick={() => engine.redo()} title="Redo (Ctrl/Cmd+Shift+Z)" label="Redo">
                  <Redo2 size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton
                  orientation={dockLayout.orientation}
                  onClick={() => openDrawer('clear')}
                  title="Clear annotations"
                  label="Clear"
                  activeOverride={drawer === 'clear' ? true : undefined}
                  anchor="clear"
                >
                  <Trash2 size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton orientation={dockLayout.orientation} disabled={printBusy} onClick={onPrint} title="Print this paper" label="Print">
                  {printBusy ? <Loader2 size={18} className="animate-spin" aria-hidden="true" /> : <Printer size={18} aria-hidden="true" />}
                </ToolButton>
                <ToolButton orientation={dockLayout.orientation} onClick={onDownload} title="Download this document" label="Download">
                  <Download size={18} aria-hidden="true" />
                </ToolButton>
                <span className="mx-2 flex shrink-0 items-center gap-1.5 px-1" title={SAVE_TEXT[saveState]}>
                  <span className={`h-2 w-2 rounded-full ${SAVE_DOT[saveState]}`} aria-hidden="true" />
                  <span className="hidden whitespace-nowrap font-mono text-[9px] text-[var(--r-faint)] sm:inline">{SAVE_TEXT[saveState]}</span>
                </span>
              </>
            )}
          </div>

          <div className={`relative flex shrink-0 items-center justify-center ${dockLayout.orientation === 'vertical' ? 'w-full flex-col pt-1' : 'h-full flex-row pl-1'}`}>
            <button
              type="button"
              data-dock-control="more"
              onClick={() => setMoreOpen((v) => !v)}
              aria-expanded={moreOpen}
              aria-label="More annotation toolbar controls"
              title="More controls"
              className="grid h-9 w-9 shrink-0 place-items-center rounded-full text-[var(--r-muted)] transition-colors hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]"
            >
              <MoreHorizontal size={19} aria-hidden="true" />
            </button>
            {moreOpen && (
              <div className={`absolute z-[95] flex min-w-[190px] flex-col gap-1 rounded-2xl border border-[var(--r-border-hi)] bg-[var(--r-chrome)] p-2 shadow-[0_12px_32px_rgba(0,0,0,0.24)] ${dockLayout.orientation === 'vertical' ? 'left-[calc(100%+8px)] bottom-0' : 'right-0 top-[calc(100%+9px)]'}`}>
                <button type="button" onClick={() => { toggleDockOrientation(); setMoreOpen(false) }} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                  <RotateCw size={16} /> {dockLayout.orientation === 'horizontal' ? 'Move to vertical edge' : 'Make horizontal'}
                </button>
                <button type="button" onClick={() => { toggleExtra(); setMoreOpen(false) }} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                  <ChevronUp size={16} /> {extraOpen ? 'Show main tools only' : 'Show all tools'}
                </button>
                <button type="button" onClick={() => { setDockLayout((v) => ({ ...v, dockedTop: false, x: Math.max(12, (window.innerWidth - 560) / 2), y: Math.max(180, v.y) })); setMoreOpen(false) }} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                  <Hand size={16} /> Detach from top
                </button>
              </div>
            )}
          </div>
        </div>
      ), portalRoot)}

      {/* ======================================================== drawers */}
      {drawer === 'pen' && (
        <Drawer width={DRAWER_WIDTH.pen} left={drawerAnchor.left} top={drawerAnchor.top} title="Pens" onClose={() => setDrawer(null)}>
          <div className="mb-3 flex items-center gap-1 rounded-lg border border-[var(--r-border)] p-0.5">
            {([1, 2] as const).map((n) => (
              <button
                key={n}
                type="button"
                className="r-tab"
                data-active={penTab === n ? 'true' : 'false'}
                onClick={() => setPrefs({ tool: n === 1 ? 'pen' : 'pen2' })}
              >
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ background: n === 1 ? prefs.penColor : prefs.pen2Color }}
                  aria-hidden="true"
                />
                Pen {n}
              </button>
            ))}
          </div>
          <ColorRow
            colors={PEN_COLORS}
            active={penTab === 1 ? prefs.penColor : prefs.pen2Color}
            onPick={(c) => setPrefs(penTab === 1 ? { penColor: c, tool: 'pen' } : { pen2Color: c, tool: 'pen2' })}
          />
          <p className="r-sec">Nib size</p>
          <div className="flex items-center gap-1.5 px-0.5">
            {PEN_SIZES.map((s, i) => (
              <button
                key={s}
                type="button"
                className="r-chip"
                data-active={(penTab === 1 ? prefs.penSize : prefs.pen2Size) === s ? 'true' : 'false'}
                onClick={() => setPrefs(penTab === 1 ? { penSize: s, tool: 'pen' } : { pen2Size: s, tool: 'pen2' })}
                aria-label={`Nib ${PEN_NAMES[i]}`}
              >
                {PEN_NAMES[i]}
              </button>
            ))}
          </div>
          <StrokePreview color={penTab === 1 ? prefs.penColor : prefs.pen2Color} size={penTab === 1 ? prefs.penSize : prefs.pen2Size} />
        </Drawer>
      )}
      {drawer === 'eraser' && (
        <Drawer width={DRAWER_WIDTH.eraser} left={drawerAnchor.left} top={drawerAnchor.top} title="Eraser" onClose={() => setDrawer(null)}>
          <div className="flex flex-col gap-1.5">
            <button
              type="button"
              className="r-mode-card"
              data-active={prefs.eraserMode === 'stroke' ? 'true' : 'false'}
              onClick={() => setPrefs({ eraserMode: 'stroke' })}
              title="One rub removes the whole mark"
            >
              <Eraser size={17} aria-hidden="true" />
              <span className="flex flex-col items-start">
                <span className="text-[12.5px] font-semibold">Stroke eraser</span>
                <span className="text-[11px] font-normal text-[var(--r-faint)]">One rub removes the whole mark</span>
              </span>
              {prefs.eraserMode === 'stroke' && <Check size={16} aria-hidden="true" />}
            </button>
            <button
              type="button"
              className="r-mode-card"
              data-active={prefs.eraserMode === 'precision' ? 'true' : 'false'}
              onClick={() => setPrefs({ eraserMode: 'precision' })}
              title="A fine tip for detail work"
            >
              <Pencil size={17} aria-hidden="true" />
              <span className="flex flex-col items-start">
                <span className="text-[12.5px] font-semibold">Precision tip</span>
                <span className="text-[11px] font-normal text-[var(--r-faint)]">A fine point for detail work</span>
              </span>
              {prefs.eraserMode === 'precision' && <Check size={16} aria-hidden="true" />}
            </button>
          </div>
          <p className="mt-2.5 px-0.5 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
            Right-drag always erases, whatever the tool.
          </p>
        </Drawer>
      )}
      {drawer === 'clear' && (
        <Drawer width={DRAWER_WIDTH.clear} left={drawerAnchor.left} top={drawerAnchor.top} title="Clear annotations" onClose={() => setDrawer(null)}>
          <div className="flex flex-col gap-1.5">
            <button
              type="button"
              className="r-chip w-full justify-start gap-2"
              disabled={!engine.hasPageInk(currentPage)}
              onClick={() => {
                engine.clearPage(currentPage)
                setDrawer(null)
              }}
            >
              <Eraser size={14} aria-hidden="true" />
              Clear this page
            </button>
            <button
              type="button"
              className="r-chip w-full justify-start gap-2"
              style={
                confirmClearAll
                  ? { background: '#dc2626', borderColor: '#dc2626', color: '#fff' }
                  : undefined
              }
              disabled={engine.isEmpty()}
              onClick={() => {
                if (!confirmClearAll) {
                  setConfirmClearAll(true)
                  if (confirmTimer.current) clearTimeout(confirmTimer.current)
                  confirmTimer.current = setTimeout(() => setConfirmClearAll(false), 4000)
                  return
                }
                if (confirmTimer.current) clearTimeout(confirmTimer.current)
                engine.clearAll()
                setDrawer(null)
              }}
            >
              <Trash2 size={14} aria-hidden="true" />
              {confirmClearAll ? 'Tap again — erase all pages' : 'Clear all pages'}
            </button>
          </div>
        </Drawer>
      )}
      {drawer === 'shapes' && (
        <Drawer width={DRAWER_WIDTH.shapes} left={drawerAnchor.left} top={drawerAnchor.top} title="Shapes" onClose={() => setDrawer(null)}>
          <div className="grid grid-cols-5 gap-1.5">
            {SHAPE_KINDS.map(({ kind, label }) => (
              <button
                key={kind}
                type="button"
                className="r-shape-opt"
                data-active={prefs.shape === kind ? 'true' : 'false'}
                onClick={() => setPrefs({ shape: kind, tool: 'shapes' })}
                aria-label={label}
                title={label}
              >
                <ShapeGlyph kind={kind} size={18} />
                <span className="leading-tight">{label}</span>
              </button>
            ))}
          </div>
          <p className="r-sec">Color</p>
          <div className="flex flex-wrap items-center gap-2 px-0.5 pb-1">
            {PEN_COLORS.map((c) => (
              <button
                key={c}
                type="button"
                className="r-swatch"
                style={{ background: c }}
                data-active={prefs.shapeColor === c ? 'true' : 'false'}
                onClick={() => setPrefs({ shapeColor: c, tool: 'shapes' })}
                aria-label={`Shape color ${COLOR_NAMES[c] ?? c}`}
                title={COLOR_NAMES[c] ?? c}
              />
            ))}
          </div>
          <p className="r-sec">Line style</p>
          <div className="flex flex-wrap items-center gap-1.5 px-0.5">
            <button
              type="button"
              className="r-chip"
              data-active={prefs.shapeStyle === 'solid' ? 'true' : 'false'}
              onClick={() => setPrefs({ shapeStyle: 'solid' })}
            >
              Solid
            </button>
            <button
              type="button"
              className="r-chip"
              data-active={prefs.shapeStyle === 'dashed' ? 'true' : 'false'}
              onClick={() => setPrefs({ shapeStyle: 'dashed' })}
            >
              Dashed
            </button>
            <button
              type="button"
              className="r-chip"
              data-active={prefs.shapeFill ? 'true' : 'false'}
              onClick={() => setPrefs({ shapeFill: !prefs.shapeFill })}
              title="Fill closed shapes with a translucent wash"
            >
              Fill
            </button>
          </div>
          <p className="r-sec">Line weight</p>
          <div className="flex items-center gap-1.5 px-0.5">
            {SHAPE_SIZES.map((s, i) => (
              <button
                key={s}
                type="button"
                className="r-chip"
                data-active={prefs.shapeSize === s ? 'true' : 'false'}
                onClick={() => setPrefs({ shapeSize: s, tool: 'shapes' })}
                aria-label={`Weight ${SHAPE_SIZE_NAMES[i]}`}
              >
                {SHAPE_SIZE_NAMES[i]}
              </button>
            ))}
          </div>
          <p className="r-sec">Drawing aids</p>
          <div className="flex items-center gap-1.5 px-0.5">
            <button
              type="button"
              className="r-chip"
              data-active={prefs.shapeSnap ? 'true' : 'false'}
              onClick={() => setPrefs({ shapeSnap: !prefs.shapeSnap })}
              title="Lines and arrows settle onto 15° angles when the drag lands close to one"
            >
              Angle snap 15°
            </button>
          </div>
          <p className="mt-2.5 px-0.5 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
            Hold Shift for a perfect square or circle. Lines keep the direction you drew.
          </p>
        </Drawer>
      )}
      {drawer === 'text' && (
        <Drawer width={DRAWER_WIDTH.text} left={drawerAnchor.left} top={drawerAnchor.top} title="Text box" onClose={() => setDrawer(null)}>
          <p className="r-sec">Size</p>
          <div className="flex items-center gap-1.5 px-0.5">
            {TEXT_SIZES.map((s, i) => (
              <button
                key={s}
                type="button"
                className="r-chip"
                data-active={prefs.textSize === s ? 'true' : 'false'}
                onClick={() => setPrefs({ textSize: s })}
                aria-label={`Text size ${['small', 'medium', 'large'][i]}`}
              >
                {['Small', 'Medium', 'Large'][i]}
              </button>
            ))}
          </div>
          <p className="mt-2.5 px-0.5 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
            Tap the paper to type — the note takes pen 1's color. Tap a note again to edit it. Esc or
            clicking away saves.
          </p>
        </Drawer>
      )}
      {drawer === 'highlighter' && (
        <Drawer width={DRAWER_WIDTH.highlighter} left={drawerAnchor.left} top={drawerAnchor.top} title="Highlighter" onClose={() => setDrawer(null)}>
          <ColorRow
            colors={HL_COLORS}
            active={prefs.hlColor}
            onPick={(c) => setPrefs({ hlColor: c, tool: 'highlighter' })}
          />
          <p className="r-sec">Width</p>
          <div className="flex items-center gap-1.5 px-0.5">
            {HL_SIZES.map((s, i) => (
              <button
                key={s}
                type="button"
                className="r-chip"
                data-active={prefs.hlSize === s ? 'true' : 'false'}
                onClick={() => setPrefs({ hlSize: s, tool: 'highlighter' })}
                aria-label={`Width ${HL_NAMES[i]}`}
              >
                {HL_NAMES[i]}
              </button>
            ))}
          </div>
        </Drawer>
      )}
    </div>
  )
})

/* ---------------------------------------------------------------- bits */

function ColorRow({
  colors,
  active,
  onPick,
}: {
  colors: readonly string[]
  active: string
  onPick: (c: string) => void
}) {
  return (
    <div>
      <p className="r-sec">Color</p>
      <div className="flex flex-wrap items-center gap-2 px-0.5 pb-1">
        {colors.map((c) => (
          <button
            key={c}
            type="button"
            className="r-swatch"
            style={{ background: c }}
            data-active={active === c ? 'true' : 'false'}
            onClick={() => onPick(c)}
            aria-label={`Color ${COLOR_NAMES[c] ?? c}`}
            title={COLOR_NAMES[c] ?? c}
          />
        ))}
      </div>
    </div>
  )
}

/** A live squiggle preview of the chosen nib. */
function StrokePreview({ color, size }: { color: string; size: number }) {
  const w = Math.min(9, Math.max(1.5, size * 900))
  return (
    <div className="mt-3 overflow-hidden rounded-lg border border-[var(--r-border)] bg-[var(--r-panel-hi)] px-2 py-1.5">
      <svg viewBox="0 0 200 22" width="100%" height="22" aria-hidden="true">
        <path
          d="M4 12 C 34 2, 56 22, 88 12 S 150 3, 196 12"
          fill="none"
          stroke={color}
          strokeWidth={w}
          strokeLinecap="round"
        />
      </svg>
    </div>
  )
}

function ModePill({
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
      className={`inline-flex items-center rounded-full px-2.5 py-1.5 font-display text-[10.5px] font-semibold uppercase tracking-wide transition-all sm:px-3.5 sm:text-[11px] ${
        disabled
          ? 'cursor-not-allowed text-[var(--r-faint)]'
          : active
            ? 'bg-[var(--r-accent)] text-[var(--r-accent-ink)] shadow-sm'
            : 'text-[var(--r-muted)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]'
      }`}
    >
      {label}
      {loading && <Loader2 className="ml-1.5 h-3 w-3 animate-spin" aria-hidden="true" />}
    </button>
  )
}

function Drawer({
  width,
  left,
  top,
  title,
  onClose,
  children,
}: {
  width: number
  left: number
  top: number
  title: string
  onClose: () => void
  children: React.ReactNode
}) {
  const glyph =
    title === 'Shapes' ? (
      <Shapes size={14} aria-hidden="true" />
    ) : title === 'Text box' ? (
      <Type size={14} aria-hidden="true" />
    ) : title === 'Highlighter' ? (
      <Highlighter size={14} aria-hidden="true" />
    ) : title === 'Eraser' ? (
      <Eraser size={14} aria-hidden="true" />
    ) : title === 'Pens' ? (
      <PenIcon size={14} aria-hidden="true" />
    ) : (
      <Trash2 size={14} aria-hidden="true" />
    )
  return (
    <div
      className="r-drawer !fixed !z-[90] !max-w-[calc(100vw-16px)] !max-h-[min(70dvh,520px)] !overflow-y-auto"
      style={{ width: Math.min(width, window.innerWidth - 16), left, top, position: 'fixed' }}
      role="dialog"
      aria-label={`${title} settings`}
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <p className="flex items-center gap-2 font-display text-[13px] font-bold">
          <span className="grid h-6 w-6 place-items-center rounded-md bg-[var(--r-panel-hi)] text-[var(--r-muted)]">
            {glyph}
          </span>
          {title}
        </p>
        <button
          type="button"
          onClick={onClose}
          aria-label={`Close ${title} settings`}
          title="Close"
          className="r-ibtn !h-7 !min-w-7 !px-1"
        >
          <X size={14} aria-hidden="true" />
        </button>
      </div>
      {children}
    </div>
  )
}

function ToolButton({
  active,
  disabled,
  onClick,
  onDoubleClick,
  title,
  label,
  children,
  chevron = false,
  activeOverride,
  anchor,
  orientation = 'horizontal',
}: {
  active?: boolean
  disabled?: boolean
  onClick: () => void
  onDoubleClick?: () => void
  title: string
  label: string
  children: React.ReactNode
  chevron?: boolean
  activeOverride?: boolean
  anchor?: string
  orientation?: DockOrientation
}) {
  const isActive = activeOverride ?? active
  return (
    <button
      type="button"
      onClick={onClick}
      onDoubleClick={onDoubleClick}
      disabled={disabled}
      aria-pressed={isActive}
      aria-label={label}
      title={title}
      className="group flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-[var(--r-muted)] transition-colors hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--r-accent)] disabled:cursor-not-allowed disabled:opacity-30"
      data-active={isActive ? 'true' : 'false'}
      data-anchor={anchor}
      data-orientation={orientation}
    >
      <span className={`relative flex h-9 w-9 items-center justify-center rounded-full transition-colors ${isActive ? 'bg-[var(--r-accent)] text-[var(--r-accent-ink)]' : 'text-[var(--r-text)] group-hover:bg-[var(--r-panel-hi)]'}`}>
        {children}
        {chevron && <ChevronUp size={9} className="absolute -right-1 -top-0.5 opacity-55" aria-hidden="true" />}
      </span>
    </button>
  )
}

export default ReaderToolbar
