'use client'

/*
 * Reader controls and a separate floating annotation dock.
 *
 * The permanent reader row keeps Blank/Solved, zoom and Annotate.
 * Search and settings live in the document top bar. While annotating,
 * a single capsule dock floats above the
 * paper. Its first five tools are always present; expanding reveals the
 * secondary tools in the same horizontally-scrollable rail.
 *
 * The four-dot grip moves the dock. The orientation control changes it
 * between horizontal and vertical layouts; the dock snaps beneath the reader
 * rows when brought to the top, or to a screen edge in vertical mode. In the
 * side-by-side view the empty strip above the practice pane is the dock's
 * parking spot — the dock parks inside it, sized to fit it exactly, so the
 * annotation tools never bleed into the reference pane.
 *
 * Hand is a plain tool like the rest: selecting it makes every pointer
 * grab-and-pan the paper, and picking any other tool re-arms inking at
 * once. Tool settings stay in anchored
 * drawers, and the existing annotation engine remains unchanged.
 */

import { memo, useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore, type RefObject } from 'react'
import { createPortal } from 'react-dom'
import {
  ArrowUpToLine,
  ChevronUp,
  ClipboardPaste,
  Columns2,
  Download,
  Eraser,
  Hand,
  Highlighter,
  Loader2,
  Lasso,
  Minus,
  MoreHorizontal,
  Move,
  Pen as PenIcon,
  Pencil,
  PenLine,
  Plus,
  Printer,
  Redo2,
  RotateCw,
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
  pen: 340,
  highlighter: 320,
  eraser: 320,
  shapes: 360,
  text: 320,
  clear: 320,
}

const STRIP_KEY = 'sp-extra-row'
const DOCK_KEY = 'sp-annotation-dock-v2'

function persistDockLayout(layout: DockLayout) {
  try {
    window.localStorage.setItem(DOCK_KEY, JSON.stringify(layout))
  } catch {
    /* best effort */
  }
}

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
  paperLabel: string
  mode: ViewerMode
  blankReady: boolean
  onModeChange: (mode: ViewerMode) => void
  /** The paper ships an official mark scheme (MS pill is offered). */
  hasMs: boolean
  /** The mark scheme document has loaded (MS pill is clickable). */
  msReady: boolean
  /** Side-by-side view is open (a reference pane shows next to the paper). */
  split: boolean
  /** Opens or closes the side-by-side reference pane. */
  onToggleSplit: () => void
  /** The empty alignment strip above the practice pane while the split is
   *  open — the docked annotation dock parks inside it. */
  splitStripRef: RefObject<HTMLDivElement | null>
  annotating: boolean
  onAnnotatingChange: (v: boolean) => void
  engine: InkEngine
  prefs: InkPrefs
  setPrefs: (patch: Partial<InkPrefs>) => void
  saveState: SaveState
  /** The page the reader currently shows — "clear this page" needs it. */
  currentPage: number
  zoomIndex: number
  zoomPct: number
  onZoomStep: (delta: number) => void
  onZoomReset: () => void
  drawer: ToolDrawer
  setDrawer: (d: ToolDrawer) => void
  onPrint: () => void
  onDownload: () => void
  printBusy: boolean
}

export const ReaderToolbar = memo(function ReaderToolbar({
  paperLabel,
  mode,
  blankReady,
  hasMs,
  msReady,
  split,
  onToggleSplit,
  splitStripRef,
  onModeChange,
  annotating,
  onAnnotatingChange,
  engine,
  prefs,
  setPrefs,
  saveState,
  currentPage,
  zoomIndex,
  zoomPct,
  onZoomStep,
  onZoomReset,
  drawer,
  setDrawer,
  onPrint,
  onDownload,
  printBusy,
}: ReaderToolbarProps) {
  // The dock re-renders only when the engine state it DISPLAYS changes:
  // undo/redo availability and whether the clipboard holds marks. A full
  // revision subscription re-rendered the entire dock on every stroke tick
  // (draw/erase/selection) even though nothing visible changed.
  const dockSig = useSyncExternalStore(
    engine.subscribe,
    () =>
      `${engine.canUndo ? 1 : 0}${engine.canRedo ? 1 : 0}${engine.hasClipboard ? 1 : 0}`,
  )
  void dockSig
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
  // Which way the More menu unfolds — decided at open time from the room the
  // viewport actually has, so the menu can never be clipped off-screen.
  const [moreDir, setMoreDir] = useState<'down' | 'up'>('down')
  const moreBtnRef = useRef<HTMLButtonElement>(null)
  const moreMenuRef = useRef<HTMLDivElement>(null)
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
  const dockLayoutRef = useRef(dockLayout)
  dockLayoutRef.current = dockLayout
  const dockPersistTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const confirmTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  // The More menu belongs to the annotating dock: when annotate switches off,
  // drop it, so re-entering annotate never resumes a stale open menu. The
  // render-phase reset is the React-sanctioned adjust-state-on-props-change
  // pattern and runs only when the prop actually moved.
  const [wasAnnotating, setWasAnnotating] = useState(annotating)
  if (wasAnnotating !== annotating) {
    setWasAnnotating(annotating)
    if (!annotating) setMoreOpen(false)
  }
  const dragRef = useRef<{
    pointerId: number
    startX: number
    startY: number
    originX: number
    originY: number
  } | null>(null)
  // Which pen the pen drawer edits; fixed the moment the drawer opens.
  const [penTab, setPenTab] = useState<1 | 2>(prefs.tool === 'pen2' ? 2 : 1)
  // The dock and its drawers use viewport coordinates, allowing the dock to
  // float freely while the PDF itself scrolls underneath it.
  const dockRef = useRef<HTMLDivElement>(null)
  const toolbarRootRef = useRef<HTMLDivElement>(null)
  const [portalRoot, setPortalRoot] = useState<Element | null>(null)
  const [dockThemeStyle, setDockThemeStyle] = useState<React.CSSProperties>({})
  const [dockTheme, setDockTheme] = useState<string>('strata')
  const stripRef = useRef<HTMLDivElement>(null)
  const [drawerAnchor, setDrawerAnchor] = useState({ left: 8, top: 156 })
  // The split-view strip's live rectangle — the dock parks inside it. Kept
  // fresh by a ResizeObserver plus a rAF follow (the reader shell animates in
  // with a spring, which moves the strip without resizing it).
  const [stripRect, setStripRect] = useState<{ left: number; top: number; width: number } | null>(null)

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

  useLayoutEffect(() => {
    const reader = toolbarRootRef.current?.closest('.paper-reader')
    if (!reader) return
    const names = ['--r-chrome', '--r-chrome-2', '--r-panel', '--r-panel-hi', '--r-border-hi', '--r-text', '--r-muted', '--r-faint', '--r-accent', '--r-accent-ink', '--r-border']
    let lastSignature = ''
    const syncTheme = () => {
      const selectedTheme = reader.getAttribute('data-rtheme') || 'strata'
      const computed = window.getComputedStyle(reader)
      const next: React.CSSProperties = {
        colorScheme: selectedTheme === 'strata' ? 'light' : 'dark',
      }
      let signature = selectedTheme
      for (const name of names) {
        const value = computed.getPropertyValue(name).trim()
        ;(next as Record<string, string>)[name] = value
        signature += `\\0${value}`
      }
      // Motion changes the shell's inline style while it enters. The dock
      // only needs a sync when the semantic reader theme actually changes.
      if (signature === lastSignature) return
      lastSignature = signature
      setDockTheme((current) => current === selectedTheme ? current : selectedTheme)
      setDockThemeStyle((current) => {
        const currentVars = current as Record<string, string>
        const nextVars = next as Record<string, string>
        for (const name of names) {
          if (currentVars[name] !== nextVars[name]) return next
        }
        return current
      })
    }
    syncTheme()
    const observer = new MutationObserver(syncTheme)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme'] })
    return () => observer.disconnect()
  }, [annotating])

  useEffect(() => {
    if (dockPersistTimerRef.current) clearTimeout(dockPersistTimerRef.current)
    dockPersistTimerRef.current = setTimeout(() => {
      dockPersistTimerRef.current = null
      persistDockLayout(dockLayout)
    }, 180)
    return () => {
      if (dockPersistTimerRef.current) {
        clearTimeout(dockPersistTimerRef.current)
        dockPersistTimerRef.current = null
      }
    }
  }, [dockLayout])

  // Preserve the final drag/dock position if the reader is closed before
  // the debounce window expires.
  useEffect(() => () => {
    if (dockPersistTimerRef.current) clearTimeout(dockPersistTimerRef.current)
    dockPersistTimerRef.current = null
    persistDockLayout(dockLayoutRef.current)
  }, [])

  // The More menu closes on Escape and on any pointer press outside it (the
  // toggle button itself counts as inside, so it keeps its toggle behavior).
  // Escape runs on window capture and stops there: closing a menu must not
  // also walk the reader's Escape ladder, which would otherwise exit annotate
  // mode straight after the menu closed.
  useEffect(() => {
    if (!moreOpen) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault()
        e.stopImmediatePropagation()
        setMoreOpen(false)
        moreBtnRef.current?.focus()
      }
    }
    const onPointerDown = (e: PointerEvent) => {
      const t = e.target as Node | null
      if (!t) return
      if (moreMenuRef.current?.contains(t)) return
      if (moreBtnRef.current?.contains(t)) return
      setMoreOpen(false)
    }
    window.addEventListener('keydown', onKey, true)
    document.addEventListener('pointerdown', onPointerDown, true)
    return () => {
      window.removeEventListener('keydown', onKey, true)
      document.removeEventListener('pointerdown', onPointerDown, true)
    }
  }, [moreOpen])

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
            ? (toolbarRootRef.current?.getBoundingClientRect().bottom ?? 166)
            : Math.max(12, Math.min(current.y, window.innerHeight - height - 12)),
        }
      })
    }
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  // A dock parked on the deck stays glued to it: the deck's bottom edge moves
  // whenever the top bar (row 1) or the deck (row 2) changes height — font
  // swap, rotation, content — so observe BOTH rows instead of guessing a
  // constant. The reader shell also slides in with a spring (framer-motion),
  // which MOVES the deck without resizing it, invisible to ResizeObserver —
  // so the edge is followed frame by frame until it stops moving. This also
  // re-snaps layouts saved by older builds, whose parked y was hardcoded and
  // drifted away from the deck. In the side-by-side view the parked dock
  // lives in the pane strip instead (see the strip effect below).
  useLayoutEffect(() => {
    if (!annotating || !dockLayout.dockedTop || dockLayout.orientation !== 'horizontal' || split) return
    let frame = 0
    let frames = 0
    let last = Number.NaN
    let stable = 0
    const snap = () => {
      const bottom = toolbarRootRef.current?.getBoundingClientRect().bottom
      if (bottom == null || !Number.isFinite(bottom)) return
      setDockLayout((cur) =>
        cur.dockedTop && cur.orientation === 'horizontal' && Math.abs(cur.y - bottom) > 0.5
          ? { ...cur, y: bottom }
          : cur,
      )
      stable = Math.abs(bottom - last) < 0.5 ? stable + 1 : 0
      last = bottom
      frames++
      if (stable < 4 && frames < 120) frame = requestAnimationFrame(snap)
    }
    snap()
    const root = toolbarRootRef.current
    if (!root) return
    // Row 1 sits directly above the deck; watching it catches top-bar height
    // changes that leave the deck's own size untouched.
    const observed: Element[] = [root]
    const rowAbove = root.previousElementSibling
    if (rowAbove) observed.push(rowAbove)
    const observers = observed.map((el) => {
      const observer = new ResizeObserver(snap)
      observer.observe(el)
      return observer
    })
    // Late font swaps reshape the top bar without resizing either row node.
    document.fonts?.ready.then(snap).catch(() => {})
    window.addEventListener('resize', snap)
    return () => {
      cancelAnimationFrame(frame)
      observers.forEach((observer) => observer.disconnect())
      window.removeEventListener('resize', snap)
    }
  }, [annotating, dockLayout.dockedTop, dockLayout.orientation, split])

  // The split-view parking strip: while the side-by-side view is open and the
  // dock is docked, the dock parks INSIDE the empty strip above the practice
  // pane — sized to fit it exactly, so the tools never bleed into the
  // reference pane. The strip's rectangle is followed the same way the deck
  // is: ResizeObserver for size changes, a rAF follow for the reader's entry
  // spring, and re-measure on resize and font swap.
  //
  // Timing wrinkle: the strip div sits LATER in the host tree than this
  // toolbar, so on the very commit that turns the split on, this effect runs
  // before the strip's ref has been attached (React attaches refs while
  // walking the tree in order, interleaved with layout effects). Binding
  // therefore retries on the next animation frame — by then the whole commit,
  // refs included, has landed.
  useLayoutEffect(() => {
    if (!annotating || !split || !dockLayout.dockedTop || dockLayout.orientation !== 'horizontal') {
      setStripRect(null)
      return
    }
    let frame = 0
    let frames = 0
    let stable = 0
    let last = Number.NaN
    let observer: ResizeObserver | null = null
    let onWindowResize: (() => void) | null = null
    const snap = () => {
      const el = splitStripRef.current
      if (!el || !el.isConnected || el.getClientRects().length === 0) return
      const r = el.getBoundingClientRect()
      if (r.width <= 0) return
      setStripRect((cur) =>
        cur && Math.abs(cur.left - r.left) < 0.5 && Math.abs(cur.top - r.top) < 0.5 && Math.abs(cur.width - r.width) < 0.5
          ? cur
          : { left: r.left, top: r.top, width: r.width },
      )
      stable = Math.abs(r.top - last) < 0.5 ? stable + 1 : 0
      last = r.top
      frames++
      if (stable < 4 && frames < 120) frame = requestAnimationFrame(snap)
    }
    const bind = () => {
      const el = splitStripRef.current
      if (!el || !el.isConnected) {
        // Ref attaches later in this same commit's layout pass — try again
        // next frame, never later than that.
        frame = requestAnimationFrame(bind)
        return
      }
      snap()
      observer = new ResizeObserver(snap)
      observer.observe(el)
      onWindowResize = snap
      window.addEventListener('resize', onWindowResize)
    }
    bind()
    document.fonts?.ready.then(snap).catch(() => {})
    return () => {
      cancelAnimationFrame(frame)
      observer?.disconnect()
      if (onWindowResize) window.removeEventListener('resize', onWindowResize)
    }
  }, [split, dockLayout.dockedTop, dockLayout.orientation, annotating, splitStripRef])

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
    const drawerMaxHeight = Math.min(620, window.innerHeight * 0.72)
    const below = window.innerHeight - rect.bottom - 16
    const top = below >= Math.min(300, drawerMaxHeight)
      ? rect.bottom + 8
      : Math.max(8, rect.top - drawerMaxHeight - 8)
    return { left, top }
  }

  const showDrawer = (
    d: Exclude<ToolDrawer, null>,
    anchorKey: string = d,
    penIndex?: 1 | 2,
  ) => {
    if (d === 'pen') setPenTab(penIndex ?? (prefs.tool === 'pen2' ? 2 : 1))
    if (d === 'clear') setConfirmClearAll(false)
    setMoreOpen(false)
    setDrawerAnchor(anchorFor(anchorKey, DRAWER_WIDTH[d]))
    setDrawer(d)
  }

  /** Open the More menu, choosing the unfold direction from the room the
   *  viewport actually has around the button — it is never clipped. */
  const openMore = () => {
    const rect = moreBtnRef.current?.getBoundingClientRect()
    if (rect) {
      if (dockLayout.orientation === 'vertical') setMoreDir(rect.top - 220 < 8 ? 'down' : 'up')
      else setMoreDir(rect.bottom + 220 > window.innerHeight - 8 ? 'up' : 'down')
    }
    setMoreOpen((v) => !v)
  }

  /** Park the dock back on the deck, flush under the toolbar row. */
  const reattachToDeck = () => {
    const bottom = toolbarRootRef.current?.getBoundingClientRect().bottom ?? 166
    setDockLayout({ ...dockLayout, orientation: 'horizontal', x: 0, y: bottom, dockedTop: true })
    setMoreOpen(false)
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
    // Tools never touch inputMode: stylus-only is a palm-rejection mode the
    // user switches on in reader settings, and it applies to every tool.
    setPrefs({ tool })
    setDrawer(null)
  }

  /** Selecting a drawing instrument; tapping the same tool again opens its
   *  settings drawer. */
  const toolTap = (tool: ToolId, itsDrawer: Exclude<ToolDrawer, null>) => {
    if (prefs.tool === tool) openDrawer(itsDrawer)
    else pickTool(tool)
  }

  const toolDoubleTap = (itsDrawer: Exclude<ToolDrawer, null>, tool: ToolId) => {
    setPrefs({ tool })
    const key = itsDrawer === 'pen' ? (tool === 'pen2' ? 'pen2' : 'pen') : itsDrawer
    showDrawer(itsDrawer, key, itsDrawer === 'pen' ? (tool === 'pen2' ? 2 : 1) : undefined)
  }

  const dockSize = () => dockLayout.orientation === 'horizontal'
    ? { width: Math.min(560, window.innerWidth - 24), height: 48 }
    : { width: 64, height: Math.min(640, window.innerHeight * 0.78) }

  // While the split view is open, a docked horizontal dock parks inside the
  // practice pane's alignment strip: left/top/width come from the measured
  // strip, so the capsule is always inside it and can never reach the
  // reference pane.
  const stripDocked =
    split && dockLayout.dockedTop && dockLayout.orientation === 'horizontal' && stripRect != null

  const startDockDrag = (e: React.PointerEvent<HTMLButtonElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setDrawer(null)
    setMoreOpen(false)
    const rect = dockRef.current?.getBoundingClientRect()
    // Seed the free-floating position from the dock's live rect, so lifting
    // the dock out of the split strip (or off the deck) never jumps it.
    setDockLayout((cur) => ({ ...cur, x: rect?.left ?? cur.x, y: rect?.top ?? cur.y }))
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

  return (
    <div ref={toolbarRootRef} className="r-control-deck relative z-40 shrink-0 bg-[var(--r-chrome-2)]">
      {/* ================================================ row 2 — permanent */}
      <div className="r-control-rail rail-scroll flex h-[60px] w-full min-w-0 items-center gap-3 overflow-x-auto border-b border-[var(--r-border)] px-4 sm:h-[64px] sm:gap-5 sm:px-7">
        <p
          className="min-w-0 max-w-[34vw] shrink truncate font-mono text-[11px] font-medium tracking-[0.035em] text-[var(--r-muted)] sm:max-w-[260px] sm:text-[12px]"
          title={paperLabel}
        >
          {paperLabel}
        </p>

        <span className="h-7 w-px shrink-0 bg-[var(--r-border)]" aria-hidden="true" />

        <span className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] bg-[var(--r-panel)]/55 p-[3px]" role="group" aria-label="Switch between the blank question paper, the solved paper and the mark scheme">
          <ModePill active={mode === 'blank'} disabled={!blankReady} loading={!blankReady} onClick={() => onModeChange('blank')} label="Blank" />
          <ModePill active={mode === 'solved'} onClick={() => onModeChange('solved')} label="Solved" />
          {hasMs && (
            <ModePill
              active={mode === 'ms'}
              disabled={!msReady}
              loading={!msReady}
              onClick={() => onModeChange('ms')}
              label="MS"
            />
          )}
        </span>

        {/* side by side — any two of blank, solved and the mark scheme */}
        <button
          type="button"
          onClick={onToggleSplit}
          aria-pressed={split}
          aria-label={split ? 'Close the side-by-side view' : 'Open any two documents side by side'}
          title={
            split
              ? 'Close the side-by-side view'
              : 'Side by side — blank, solved or the mark scheme, any two together'
          }
          data-active={split ? 'true' : 'false'}
          className="r-ibtn !h-[38px] !w-[38px] !min-w-[38px] !shrink-0 !rounded-full !px-0"
        >
          <Columns2 size={16} aria-hidden="true" />
        </button>

        <button
          type="button"
          onClick={() => onAnnotatingChange(!annotating)}
          disabled={mode === 'ms'}
          aria-pressed={annotating}
          aria-label={mode === 'ms' ? 'Annotate is not available on the mark scheme' : annotating ? 'Leave annotate mode' : 'Enter annotate mode'}
          title={mode === 'ms' ? 'Annotate is not available on the mark scheme' : annotating ? 'Leave annotate mode (A)' : 'Annotate this paper (A)'}
          className={`r-ibtn !h-[38px] !shrink-0 !rounded-full !px-4 font-display text-[12px] font-semibold tracking-[0.015em] sm:!px-5 ${mode === 'ms' ? 'cursor-not-allowed opacity-45' : ''}`}
          data-active={annotating ? 'true' : 'false'}
        >
          <PenLine size={16} aria-hidden="true" />
          <span>{annotating ? 'Annotating' : 'Annotate'}</span>
        </button>

        <span className="min-w-4 flex-1" aria-hidden="true" />

        <div className="flex shrink-0 items-center gap-1.5" role="group" aria-label="Zoom controls">
          <button type="button" onClick={() => onZoomStep(-1)} disabled={zoomIndex === 0} aria-label="Zoom out" title="Zoom out (−)" className="r-ibtn !h-9 !w-9 !min-w-9 !rounded-full !px-0">
            <Minus size={16} aria-hidden="true" />
          </button>
          <button type="button" onClick={onZoomReset} aria-label="Reset zoom" title="Reset zoom (0)" className="min-w-[48px] px-1 text-center font-mono text-[12px] tabular-nums text-[var(--r-muted)] transition hover:text-[var(--r-text)]">
            {zoomPct}%
          </button>
          <button type="button" onClick={() => onZoomStep(1)} disabled={zoomIndex >= ZOOM_STEPS.length - 1} aria-label="Zoom in" title="Zoom in (+)" className="r-ibtn !h-9 !w-9 !min-w-9 !rounded-full !px-0">
            <Plus size={16} aria-hidden="true" />
          </button>
        </div>
      </div>

      {/* The dock is portalled to the document body so fixed viewport coordinates
          are not offset by transformed reader/page ancestors. */}
      {annotating && portalRoot && createPortal((
        <div
          ref={dockRef}
          data-rtheme={dockTheme}
          data-orientation={dockLayout.orientation}
          data-docked-top={dockLayout.dockedTop ? 'true' : 'false'}
          data-split-docked={stripDocked ? 'true' : 'false'}
          className={`r-annotation-dock fixed z-[110] flex items-center border border-[var(--r-border-hi)] bg-[var(--r-chrome)] transition-[border-radius,width,height] duration-200 ${
            dockLayout.orientation === 'vertical'
              ? 'max-h-[78dvh] w-[64px] flex-col rounded-[19px] p-1.5'
              : stripDocked
                ? 'h-[48px] flex-row rounded-[14px] px-1.5 py-1'
                : dockLayout.dockedTop
                  ? 'h-[58px] w-screen flex-row rounded-b-[16px] border-x-0 border-t-0 px-3 py-1.5'
                  : 'h-[58px] w-[min(560px,calc(100vw-24px))] flex-row rounded-[18px] px-2 py-1.5'
          }`}
          style={{
            ...dockThemeStyle,
            ...(stripDocked && stripRect
              ? {
                  // Parked in the split strip: fitted inside it, never past it.
                  left: Math.max(6, stripRect.left + 6),
                  top: stripRect.top + 2,
                  width: Math.min(560, Math.max(0, stripRect.width - 16)),
                }
              : {
                  left: dockLayout.dockedTop && dockLayout.orientation === 'horizontal' ? 0 : dockLayout.x,
                  top: dockLayout.y,
                }),
          }}
        >
          <button
            type="button"
            aria-label="Drag annotation toolbar"
            title="Drag to move the toolbar"
            onPointerDown={startDockDrag}
            onPointerMove={moveDockDrag}
            onPointerUp={endDockDrag}
            onPointerCancel={endDockDrag}
            className={`r-dock-grip group flex shrink-0 items-center justify-center rounded-full text-[var(--r-faint)] transition-colors hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] active:cursor-grabbing ${dockLayout.orientation === 'vertical' ? 'h-9 w-full' : 'h-10 w-8'}`}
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
            className={`r-dock-tools rail-scroll flex min-w-0 flex-1 gap-2 ${dockLayout.orientation === 'vertical' ? 'max-h-[min(66dvh,560px)] flex-col items-center overflow-x-hidden overflow-y-auto' : 'flex-row items-center overflow-x-auto overflow-y-hidden'}`}
          >
            <div className="r-dock-group r-dock-group--primary" role="group" aria-label="Primary tools">
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'pen'}
              anchor="pen"
              onClick={() => toolTap('pen', 'pen')}
              onDoubleClick={() => toolDoubleTap('pen', 'pen')}
              title="Pen 1 (P) — tap again for color and nib"
              label="Pen 1"
            >
              <Pencil size={18} aria-hidden="true" />
              <span data-tool-dot="true" className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]" style={{ background: prefs.penColor }} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'pen2'}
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
              <span data-tool-dot="true" className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]" style={{ background: prefs.pen2Color }} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'eraser'}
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
              active={prefs.tool === 'lasso' || prefs.tool === 'select'}
              anchor="lasso"
              onClick={() => pickTool('lasso')}
              title="Lasso (L) — select and move annotations"
              label="Lasso"
            >
              <Lasso size={18} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              orientation={dockLayout.orientation}
              active={prefs.tool === 'hand'}
              anchor="hand"
              onClick={() => pickTool('hand')}
              title="Hand (G) — drag to pan the paper"
              label="Hand"
            >
              <Hand size={18} aria-hidden="true" />
            </ToolButton>
            </div>

            {extraOpen && (
              <>
                <div className="r-dock-group r-dock-group--drawing" role="group" aria-label="Drawing tools">
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'highlighter'}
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
                  active={prefs.tool === 'shapes'}
                  anchor="shapes"
                  onClick={() => {
                    setPrefs({ tool: 'shapes' })
                    openDrawer('shapes')
                  }}
                  onDoubleClick={() => {
                    setPrefs({ tool: 'shapes' })
                    showDrawer('shapes')
                  }}
                  title="Shapes — lines, arrows and geometry"
                  label="Shapes"
                >
                  <Shapes size={18} aria-hidden="true" />
                </ToolButton>
                <ToolButton
                  orientation={dockLayout.orientation}
                  active={prefs.tool === 'text'}
                  anchor="text"
                  onClick={() => toolTap('text', 'text')}
                  onDoubleClick={() => toolDoubleTap('text', 'text')}
                  title="Text — add and edit notes"
                  label="Text"
                >
                  <Type size={18} aria-hidden="true" />
                </ToolButton>
                </div>
                <div className="r-dock-group r-dock-group--actions" role="group" aria-label="Editing actions">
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
                {/* Print and Download are blank-question-paper conveniences.
                    The solved sheets must never leave the reader, and the
                    print dialog's "Save as PDF" destination is a download
                    path, so both tools stay blank-mode only. */}
                {mode === 'blank' && (
                  <>
                    <ToolButton orientation={dockLayout.orientation} disabled={printBusy} onClick={onPrint} title="Print this paper" label="Print">
                      {printBusy ? <Loader2 size={18} className="animate-spin" aria-hidden="true" /> : <Printer size={18} aria-hidden="true" />}
                    </ToolButton>
                    <ToolButton orientation={dockLayout.orientation} onClick={onDownload} title="Download the blank question paper" label="Download">
                      <Download size={18} aria-hidden="true" />
                    </ToolButton>
                  </>
                )}
                </div>
              </>
            )}
            <span className="r-dock-status" title={SAVE_TEXT[saveState]}>
              <span className={`r-dock-status__dot ${SAVE_DOT[saveState]}`} aria-hidden="true" />
              <span className="r-dock-status__label">{SAVE_TEXT[saveState]}</span>
            </span>
          </div>

          <div className={`relative flex shrink-0 items-center justify-center ${dockLayout.orientation === 'vertical' ? 'w-full flex-col pt-1' : 'h-full flex-row pl-1'}`}>
            <button
              type="button"
              ref={moreBtnRef}
              data-dock-control="more"
              onClick={openMore}
              aria-expanded={moreOpen}
              aria-haspopup="menu"
              aria-label="More annotation toolbar controls"
              title="More controls"
              className="r-dock-more grid h-10 w-10 shrink-0 place-items-center rounded-xl text-[var(--r-muted)] transition-colors hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]"
            >
              <MoreHorizontal size={19} aria-hidden="true" />
            </button>
            {moreOpen && (
              <div
                ref={moreMenuRef}
                role="menu"
                aria-label="More toolbar controls"
                className={`r-dock-menu absolute z-[95] flex min-w-[220px] flex-col gap-1 rounded-[15px] border border-[var(--r-border-hi)] bg-[var(--r-chrome)] p-2 ${
                  dockLayout.orientation === 'vertical'
                    ? moreDir === 'up'
                      ? 'left-[calc(100%+8px)] bottom-0'
                      : 'left-[calc(100%+8px)] top-0'
                    : moreDir === 'up'
                      ? 'right-0 bottom-[calc(100%+9px)]'
                      : 'right-0 top-[calc(100%+9px)]'
                }`}
              >
                {engine.hasClipboard && (
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => {
                      engine.pasteSelection(currentPage)
                      setMoreOpen(false)
                    }}
                    className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]"
                  >
                    <ClipboardPaste size={16} /> Paste annotations <span className="ml-auto text-[10px] text-[var(--r-faint)]">Ctrl/Cmd+V</span>
                  </button>
                )}
                <button type="button" role="menuitem" onClick={() => { toggleDockOrientation(); setMoreOpen(false) }} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                  <RotateCw size={16} /> {dockLayout.orientation === 'horizontal' ? 'Move to vertical edge' : 'Make horizontal'}
                </button>
                <button type="button" role="menuitem" onClick={() => { toggleExtra(); setMoreOpen(false) }} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                  <ChevronUp size={16} /> {extraOpen ? 'Show main tools only' : 'Show all tools'}
                </button>
                {dockLayout.dockedTop ? (
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => {
                      const deckBottom = toolbarRootRef.current?.getBoundingClientRect().bottom ?? 124
                      setDockLayout((v) => ({
                        ...v,
                        dockedTop: false,
                        x: Math.max(12, (window.innerWidth - Math.min(560, window.innerWidth - 24)) / 2),
                        y: Math.max(deckBottom + 28, v.y),
                      }))
                      setMoreOpen(false)
                    }}
                    className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]"
                  >
                    <Move size={16} /> Detach from deck
                  </button>
                ) : (
                  <button type="button" role="menuitem" onClick={reattachToDeck} className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-[var(--r-text)] hover:bg-[var(--r-panel-hi)]">
                    <ArrowUpToLine size={16} /> Reattach to deck
                  </button>
                )}
              </div>
            )}
          </div>
        </div>
      ), portalRoot)}

      {/* ======================================================== drawers */}
      {drawer === 'pen' && (
        <Drawer width={DRAWER_WIDTH.pen} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Pens" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.eraser} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Eraser" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.clear} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Clear annotations" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.shapes} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Shapes" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.text} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Text box" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.highlighter} left={drawerAnchor.left} top={drawerAnchor.top} themeStyle={dockThemeStyle} themeName={dockTheme} portalRoot={portalRoot} title="Highlighter" onClose={() => setDrawer(null)}>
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
  themeStyle,
  themeName,
  portalRoot,
  children,
}: {
  width: number
  left: number
  top: number
  title: string
  onClose: () => void
  /** The synced --r-* theme variables: portaled to <body>, the drawer leaves
   *  the .paper-reader scope that defines them. */
  themeStyle: React.CSSProperties
  themeName: string
  portalRoot: Element | null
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
  const descriptions: Record<string, string> = {
    Pens: 'Choose an ink colour and stroke weight',
    Eraser: 'Choose how marks are removed',
    Shapes: 'Choose a shape and refine its appearance',
    'Text box': 'Set the size of notes added to the page',
    Highlighter: 'Choose a highlight colour and width',
    'Clear annotations': 'Remove marks from this paper',
  }
  // Portaled to <body> beside the dock: inside .paper-reader (a z-90
  // stacking context) a fixed drawer would always paint UNDER the dock's
  // body-level z-110 whenever the two overlap. The theme variables ride
  // along on the root node, exactly like the dock itself.
  const drawerEl = (
    <div
      className="r-tool-drawer"
      data-rtheme={themeName}
      style={{ ...themeStyle, width: Math.min(width, window.innerWidth - 24), left, top }}
      role="dialog"
      aria-label={`${title} settings`}
    >
      <div className="r-tool-drawer__header">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)] text-[var(--r-muted)]">
            {glyph}
          </span>
          <div className="min-w-0">
            <p className="truncate text-[14px] font-semibold tracking-[-0.02em]">{title}</p>
            <p className="mt-0.5 truncate text-[11px] text-[var(--r-muted)]">{descriptions[title]}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label={`Close ${title} settings`}
          title="Close"
          className="grid h-8 w-8 shrink-0 place-items-center rounded-full text-[var(--r-muted)] transition hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--r-accent)]"
        >
          <X size={16} aria-hidden="true" />
        </button>
      </div>
      <div className="r-tool-drawer__body">
        {children}
      </div>
    </div>
  )
  return portalRoot ? createPortal(drawerEl, portalRoot) : null
}

function ToolButton({
  active,
  disabled,
  onClick,
  onDoubleClick,
  title,
  label,
  children,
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
      className="r-toolbtn group relative flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-[var(--r-muted)] transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--r-accent)] disabled:cursor-not-allowed disabled:opacity-30"
      data-active={isActive ? 'true' : 'false'}
      data-anchor={anchor}
      data-orientation={orientation}
    >
      {children}
    </button>
  )
}

export default ReaderToolbar
