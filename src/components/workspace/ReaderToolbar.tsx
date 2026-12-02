'use client'

/*
 * Row 2 — the permanent practice toolbar — plus the opt-in tool strip.
 *
 * Reading (annotate off), the original layout:
 *
 *   [BLANK | SOLVED] [✎ Annotate]      ‹ 1 / 24 ›      [search][settings] [− 100% +]
 *
 * Annotating (annotate on): the four ink instruments appear in THIS row —
 * exactly where they belong — and a chevron folds the tool strip in and
 * out beneath it:
 *
 *   [undo] [redo] [clear] │ [shapes] [text] [highlighter] │ [download] [print]
 *
 * So the reader is always two rows; the strip only ever exists when the
 * user expands it, and remembers its state between visits.
 *
 * Tool buttons keep the tap-again convention: choosing another tool
 * switches immediately; tapping the ACTIVE tool again opens its drawer.
 * Only one drawer is ever open, anchored under the button that opened it
 * (a bottom sheet on phones), and any paper interaction closes it.
 *
 * Iconography: lucide throughout — the original voice. The two pens are
 * told apart by their glyphs and by a live dot of each pen's ink color.
 */

import { memo, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import {
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  Download,
  Eraser,
  Highlighter,
  Loader2,
  Lasso,
  Minus,
  Pen as PenIcon,
  Pencil,
  PenLine,
  Plus,
  Printer,
  Redo2,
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

/** Row 2 occupies 47px (46 + its border); drawers hang 8px below it. */
const ROW2_DRAWER_TOP = 55
/** Strip drawers hang below row 2 + the open strip (46 + 1 + 46 + 8). */
const STRIP_DRAWER_TOP = 101

const STRIP_KEY = 'sp-extra-row'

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
  const [extraOpen, setExtraOpen] = useState(() => {
    try {
      return window.localStorage.getItem(STRIP_KEY) === 'open'
    } catch {
      return false
    }
  })
  const confirmTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  // Which pen the pen drawer edits; fixed the moment the drawer opens.
  const [penTab, setPenTab] = useState<1 | 2>(prefs.tool === 'pen2' ? 2 : 1)
  // Page-jump state lives with the page counter, like the original reader.
  const [jumping, setJumping] = useState(false)
  const [jumpValue, setJumpValue] = useState('')
  const [stripClipping, setStripClipping] = useState(false)

  // Drawers anchor to the toolbar root (never inside the scrollable rows,
  // which would clip them). Anchors are computed from the button that
  // opened them, compensated for the row's scroll position.
  const rootRef = useRef<HTMLDivElement>(null)
  const row2Ref = useRef<HTMLDivElement>(null)
  const stripRef = useRef<HTMLDivElement>(null)
  const [row2Anchor, setRow2Anchor] = useState(10)
  const [stripAnchor, setStripAnchor] = useState(10)

  // A drawer opened from a row that then disappears must not linger.
  useEffect(() => {
    if ((!annotating || !extraOpen) && (drawer === 'shapes' || drawer === 'text' || drawer === 'highlighter' || drawer === 'clear')) {
      setDrawer(null)
    }
  }, [annotating, extraOpen, drawer, setDrawer])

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

  /** Center `drawer` under the button registered as `key`, clamped to the bar. */
  const anchorFor = (row: HTMLDivElement | null, key: string, w: number) => {
    const rootW = rootRef.current?.clientWidth ?? 0
    const btn = row?.querySelector<HTMLButtonElement>(`[data-anchor="${key}"]`)
    if (!btn || !rootW) return 10
    const raw = btn.offsetLeft - (row?.scrollLeft ?? 0) + btn.offsetWidth / 2 - w / 2
    return Math.min(Math.max(8, raw), Math.max(8, rootW - w - 8))
  }

  /** The only way drawers open, so their fresh state is set at open time. */
  const openDrawer = (d: Exclude<ToolDrawer, null>, where: 'row2' | 'strip') => {
    const w = DRAWER_WIDTH[d]
    if (d === 'pen') setPenTab(prefs.tool === 'pen2' ? 2 : 1)
    if (d === 'clear') setConfirmClearAll(false)
    if (drawer === d) {
      setDrawer(null)
      return
    }
    // The pen drawer anchors under the pen that opened it.
    const key = d === 'pen' && prefs.tool === 'pen2' ? 'pen2' : d
    if (where === 'row2') setRow2Anchor(anchorFor(row2Ref.current, key, w))
    else setStripAnchor(anchorFor(stripRef.current, key, w))
    setDrawer(d)
  }

  /** Keep an open drawer under its button while its row scrolls. */
  const reanchor = () => {
    if (!drawer) return
    const w = DRAWER_WIDTH[drawer]
    if (drawer === 'pen' || drawer === 'eraser') {
      const key = drawer === 'pen' && prefs.tool === 'pen2' ? 'pen2' : drawer
      setRow2Anchor(anchorFor(row2Ref.current, key, w))
    } else {
      setStripAnchor(anchorFor(stripRef.current, drawer, w))
    }
  }

  const pickTool = (tool: ToolId) => {
    setPrefs({ tool })
    setDrawer(null)
  }

  /** Tap-again convention: same tool re-opens (or closes) its drawer. A
   *  double-click lands as two taps, which would toggle the drawer shut —
   *  so the second tap of a double is forced back open instead. */
  const toolTap = (tool: ToolId, itsDrawer: Exclude<ToolDrawer, null>) => {
    if (prefs.tool === tool) openDrawer(itsDrawer, 'row2')
    else pickTool(tool)
  }
  const toolDoubleTap = (itsDrawer: Exclude<ToolDrawer, null>) => {
    openDrawer(itsDrawer, 'row2')
  }

  const commitJump = () => {
    const n = Number.parseInt(jumpValue, 10)
    setJumping(false)
    if (!Number.isNaN(n)) goToPage(n)
  }

  return (
    <div ref={rootRef} className="relative shrink-0 bg-[var(--r-chrome-2)]">
      {/* ================================================ row 2 — permanent */}
      <div
        ref={row2Ref}
        onScroll={reanchor}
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

        {/* the ink instruments — in this row, exactly where they belong */}
        {annotating && (
          <>
            <span className="r-divider mx-0.5 hidden sm:block" aria-hidden="true" />

            <ToolButton
              active={prefs.tool === 'pen'}
              anchor="pen"
              onClick={() => toolTap('pen', 'pen')}
              onDoubleClick={() => toolDoubleTap('pen')}
              title="Pen 1 (P) — tap again for its color and nib"
              prominent
              label="Pen 1"
            >
              <Pencil size={17} aria-hidden="true" />
              <span
                className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]"
                style={{ background: prefs.penColor }}
                aria-hidden="true"
              />
            </ToolButton>
            <ToolButton
              active={prefs.tool === 'pen2'}
              anchor="pen2"
              onClick={() => {
                if (prefs.tool === 'pen2') {
                  setPenTab(2)
                  openDrawer('pen', 'row2')
                } else pickTool('pen2')
              }}
              onDoubleClick={() => {
                setPenTab(2)
                toolDoubleTap('pen')
              }}
              title="Pen 2 (B) — a second favourite nib"
              prominent
              label="Pen 2"
            >
              <PenIcon size={17} aria-hidden="true" />
              <span
                className="h-[7px] w-[7px] shrink-0 rounded-full shadow-[inset_0_0_0_1px_rgba(0,0,0,0.25)]"
                style={{ background: prefs.pen2Color }}
                aria-hidden="true"
              />
            </ToolButton>
            <ToolButton
              active={prefs.tool === 'eraser'}
              anchor="eraser"
              onClick={() => toolTap('eraser', 'eraser')}
              onDoubleClick={() => toolDoubleTap('eraser')}
              title="Eraser (E) — tap again for the mode"
              prominent
              label="Eraser"
            >
              <Eraser size={17} aria-hidden="true" />
            </ToolButton>
            <ToolButton
              active={prefs.tool === 'lasso' || prefs.tool === 'select'}
              anchor="lasso"
              onClick={() => pickTool('lasso')}
              title="Lasso (L) — circle marks to capture, drag inside to move"
              prominent
              label="Lasso"
            >
              <Lasso size={17} aria-hidden="true" />
            </ToolButton>

            {/* the chevron that folds the tool strip in and out */}
            <button
              type="button"
              onClick={toggleExtra}
              aria-expanded={extraOpen}
              aria-label={extraOpen ? 'Hide the tool strip' : 'Show undo, shapes, text, highlighter and more'}
              title={extraOpen ? 'Hide the tool strip' : 'Undo, shapes, text, highlighter, download…'}
              className="r-ibtn !h-8 !min-w-8 shrink-0 !px-1"
              data-active={extraOpen ? 'true' : 'false'}
            >
              {extraOpen ? <ChevronUp size={16} aria-hidden="true" /> : <ChevronDown size={16} aria-hidden="true" />}
            </button>
          </>
        )}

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

      {/* ==================================== the tool strip — opt-in, foldable */}
      <AnimatePresence initial={false}>
        {annotating && extraOpen && (
          <motion.div
            key="tool-strip"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.18, ease: 'easeOut' }}
            onAnimationStart={() => setStripClipping(true)}
            onAnimationComplete={() => setStripClipping(false)}
            className={stripClipping ? 'overflow-hidden' : ''}
          >
            <div
              ref={stripRef}
              onScroll={reanchor}
              className="rail-scroll relative flex h-[46px] items-center gap-1 overflow-x-auto border-b border-[var(--r-border)] px-2 sm:gap-1.5 sm:px-3"
            >
              <ToolButton
                disabled={!engine.canUndo}
                onClick={() => engine.undo()}
                title="Undo (Ctrl/Cmd+Z)"
                label="Undo"
              >
                <Undo2 size={16} aria-hidden="true" />
              </ToolButton>
              <ToolButton
                disabled={!engine.canRedo}
                onClick={() => engine.redo()}
                title="Redo (Ctrl/Cmd+Shift+Z)"
                label="Redo"
              >
                <Redo2 size={16} aria-hidden="true" />
              </ToolButton>
              <ToolButton
                onClick={() => openDrawer('clear', 'strip')}
                title="Clear page or all pages"
                label="Clear"
                activeOverride={drawer === 'clear' ? true : undefined}
                anchor="clear"
              >
                <Trash2 size={16} aria-hidden="true" />
              </ToolButton>

              <span className="r-divider mx-0.5 hidden sm:block" aria-hidden="true" />

              <ToolButton
                active={prefs.tool === 'shapes'}
                anchor="shapes"
                onClick={() => {
                  // Picking a primitive is the whole point: the palette
                  // opens with the tool, and a second tap closes it again.
                  setPrefs({ tool: 'shapes' })
                  openDrawer('shapes', 'strip')
                }}
                onDoubleClick={() => openDrawer('shapes', 'strip')}
                title="Shapes (U) — pick a primitive, style and weight"
                label="Shapes"
                chevron
              >
                <Shapes size={17} aria-hidden="true" />
              </ToolButton>
              <ToolButton
                active={prefs.tool === 'text'}
                anchor="text"
                onClick={() => {
                  if (prefs.tool === 'text') openDrawer('text', 'strip')
                  else pickTool('text')
                }}
                onDoubleClick={() => openDrawer('text', 'strip')}
                title="Text box (T) — tap the paper to type, tap a note to edit"
                label="Text"
              >
                <Type size={17} aria-hidden="true" />
              </ToolButton>
              <ToolButton
                active={prefs.tool === 'highlighter'}
                anchor="highlighter"
                onClick={() => {
                  if (prefs.tool === 'highlighter') openDrawer('highlighter', 'strip')
                  else pickTool('highlighter')
                }}
                onDoubleClick={() => openDrawer('highlighter', 'strip')}
                title="Highlighter (H) — tap again for colors and width"
                label="Highlighter"
              >
                <Highlighter size={17} aria-hidden="true" />
              </ToolButton>

              <span className="r-divider mx-0.5 hidden sm:block" aria-hidden="true" />

              <ToolButton disabled={printBusy} onClick={onPrint} title="Print this paper" label="Print">
                {printBusy ? (
                  <Loader2 size={16} className="animate-spin" aria-hidden="true" />
                ) : (
                  <Printer size={16} aria-hidden="true" />
                )}
              </ToolButton>
              <ToolButton onClick={onDownload} title="Download this document" label="Download">
                <Download size={16} aria-hidden="true" />
              </ToolButton>

              {/* save indicator — quiet, desktop only */}
              <span
                className="ml-auto hidden shrink-0 items-center gap-1.5 pl-2 lg:inline-flex"
                title="Ink lives in this browser only. The last 3 annotated papers are kept with their progress; older ink is removed automatically."
              >
                <span className={`h-2 w-2 shrink-0 rounded-full ${SAVE_DOT[saveState]}`} aria-hidden="true" />
                <span className="whitespace-nowrap font-mono text-[10px] tracking-wide text-[var(--r-muted)]">
                  {SAVE_TEXT[saveState]}
                </span>
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ======================================================== drawers */}
      {drawer === 'pen' && (
        <Drawer width={DRAWER_WIDTH.pen} left={row2Anchor} top={ROW2_DRAWER_TOP} title="Pens" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.eraser} left={row2Anchor} top={ROW2_DRAWER_TOP} title="Eraser" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.clear} left={stripAnchor} top={STRIP_DRAWER_TOP} title="Clear annotations" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.shapes} left={stripAnchor} top={STRIP_DRAWER_TOP} title="Shapes" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.text} left={stripAnchor} top={STRIP_DRAWER_TOP} title="Text box" onClose={() => setDrawer(null)}>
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
        <Drawer width={DRAWER_WIDTH.highlighter} left={stripAnchor} top={STRIP_DRAWER_TOP} title="Highlighter" onClose={() => setDrawer(null)}>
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
      className="r-drawer max-sm:!fixed max-sm:!left-1/2 max-sm:!top-auto max-sm:!bottom-3 max-sm:!z-[80] max-sm:!max-h-[70dvh] max-sm:!overflow-y-auto max-sm:!w-[min(94vw,420px)] max-sm:-translate-x-1/2"
      style={{ width, left, top }}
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
  prominent,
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
  prominent?: boolean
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
      className="r-toolbtn shrink-0"
      data-variant={prominent ? 'primary' : undefined}
      data-active={isActive ? 'true' : 'false'}
      data-anchor={anchor}
    >
      {children}
      <span className="hidden text-[11.5px] font-semibold sm:inline">{label}</span>
      {chevron && (
        <ChevronUp size={9} className="-mr-0.5 opacity-70" aria-hidden="true" />
      )}
    </button>
  )
}

export default ReaderToolbar
