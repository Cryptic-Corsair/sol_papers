'use client'

/*
 * The annotation tool rows — revealed only by the Annotate button:
 *
 *   Tool row    [pen 1] [pen 2] [eraser] [lasso] │ [undo] [redo] [clear]   [save ·] [⌄]
 *   Third row   [shapes] [text] [highlighter] │ [download] [print]   (arrow-revealed)
 *
 * The tool row carries the ink instruments; the third row carries the
 * rest — the shapes palette, text notes, the highlighter, and the document
 * outputs. It is minimized by default and folds away with the same arrow,
 * so the environment only ever shows what was asked for.
 *
 * Tool buttons keep the tap-again convention: choosing another tool
 * switches immediately; tapping the ACTIVE tool again opens its drawer.
 * The shapes tool opens its palette right away — picking a primitive is
 * the whole point of pressing it. Only one drawer is ever open, anchored
 * under the button that opened it, and any paper interaction closes it.
 *
 * The drawers are proper mini-panels: icon chip + title header, labeled
 * sections, per-pen tabs, nib dots with a live stroke preview, a shape
 * grid with its own color, style, weight and angle snap.
 */

import { memo, useRef, useState, useSyncExternalStore } from 'react'
import { Loader2 } from 'lucide-react'
import type { InkEngine } from '@/lib/annotate/engine'
import {
  HL_COLORS,
  HL_SIZES,
  PEN_COLORS,
  PEN_SIZES,
  SHAPE_SIZES,
  SHAPE_KINDS,
  TEXT_SIZES,
  type InkPrefs,
  type InputMode,
  type ShapeKind,
  type ToolId,
} from '@/lib/annotate/types'
import {
  IconCheck,
  IconChevronDown,
  IconChevronUp,
  IconClose,
  IconDownload,
  IconEraser,
  IconHighlighter,
  IconLasso,
  IconPen,
  IconPrint,
  IconRedo,
  IconShapes,
  IconText,
  IconTrash,
  IconUndo,
  ShapeGlyph,
} from './icons'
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

interface ReaderToolbarProps {
  engine: InkEngine
  prefs: InkPrefs
  setPrefs: (patch: Partial<InkPrefs>) => void
  saveState: SaveState
  /** The page the reader currently shows — "clear this page" needs it. */
  currentPage: number
  drawer: ToolDrawer
  setDrawer: (d: ToolDrawer) => void
  onDownload: () => void
  onPrint: () => void
  printBusy: boolean
}

const EXTRA_ROW_KEY = 'sp-extra-row'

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

const ReaderToolbar = memo(function ReaderToolbar({
  engine,
  prefs,
  setPrefs,
  saveState,
  currentPage,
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
      return window.localStorage.getItem(EXTRA_ROW_KEY) === 'open'
    } catch {
      return false
    }
  })
  const confirmTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  // Which pen the pen drawer edits; fixed the moment the drawer opens.
  const [penTab, setPenTab] = useState<1 | 2>(prefs.tool === 'pen2' ? 2 : 1)
  // Anchors: drawers center under the button that opened them.
  const toolRowRef = useRef<HTMLDivElement>(null)
  const extraRowRef = useRef<HTMLDivElement>(null)
  const [toolAnchor, setToolAnchor] = useState(10)
  const [extraAnchor, setExtraAnchor] = useState(10)

  const toggleExtra = () => {
    setExtraOpen((v) => {
      try {
        window.localStorage.setItem(EXTRA_ROW_KEY, v ? 'closed' : 'open')
      } catch {
        /* best effort */
      }
      return !v
    })
  }

  /** Center `drawer` under the button registered as `key` in `row`. */
  const anchorFor = (row: HTMLDivElement | null, key: string, w: number) => {
    const btn = row?.querySelector<HTMLButtonElement>(`[data-anchor="${key}"]`)
    const rowW = row?.clientWidth ?? 0
    if (!btn || !rowW) return 10
    return Math.min(Math.max(8, btn.offsetLeft + btn.offsetWidth / 2 - w / 2), Math.max(8, rowW - w - 8))
  }

  /** The only way drawers open, so their fresh state is set at open time. */
  const openDrawer = (d: Exclude<ToolDrawer, null>, row: 'tool' | 'extra') => {
    const w = DRAWER_WIDTH[d]
    if (d === 'pen') setPenTab(prefs.tool === 'pen2' ? 2 : 1)
    if (d === 'clear') setConfirmClearAll(false)
    if (drawer === d) {
      setDrawer(null)
      return
    }
    // The pen drawer anchors under the pen that opened it.
    const key = d === 'pen' && prefs.tool === 'pen2' ? 'pen2' : d
    if (row === 'tool') setToolAnchor(anchorFor(toolRowRef.current, key, w))
    else setExtraAnchor(anchorFor(extraRowRef.current, key, w))
    setDrawer(d)
  }

  const pickTool = (tool: ToolId) => {
    setPrefs({ tool })
    setDrawer(null)
  }

  /** Tap-again convention: same tool re-opens (or closes) its drawer. A
   *  double-click lands as two taps, which would toggle the drawer shut —
   *  so the second tap of a double is forced back open instead. */
  const toolTap = (tool: ToolId, itsDrawer: Exclude<ToolDrawer, null>, row: 'tool' | 'extra' = 'tool') => {
    if (prefs.tool === tool) openDrawer(itsDrawer, row)
    else pickTool(tool)
  }
  const toolDoubleTap = (itsDrawer: Exclude<ToolDrawer, null>, row: 'tool' | 'extra' = 'tool') => {
    openDrawer(itsDrawer, row)
  }

  return (
    <div className="shrink-0 bg-[var(--r-chrome)]">
      {/* ------------------------------------------------- the tool row */}
      <div ref={toolRowRef} className="relative flex h-[54px] items-center gap-1 border-b border-[var(--r-border)] px-2 sm:gap-1.5 sm:px-3">
        <ToolButton
          active={prefs.tool === 'pen'}
          anchor="pen"
          onClick={() => toolTap('pen', 'pen')}
          onDoubleClick={() => toolDoubleTap('pen')}
          title="Pen 1 (P) — tap again for its color and nib"
          label="Pen 1"
        >
          <IconPen ink={prefs.penColor} size={20} />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'pen2'}
          anchor="pen2"
          onClick={() => {
            if (prefs.tool === 'pen2') {
              setPenTab(2)
              openDrawer('pen', 'tool')
            } else pickTool('pen2')
          }}
          onDoubleClick={() => {
            setPenTab(2)
            toolDoubleTap('pen')
          }}
          title="Pen 2 (B) — a second favourite nib"
          label="Pen 2"
        >
          <IconPen ink={prefs.pen2Color} size={20} />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'eraser'}
          anchor="eraser"
          onClick={() => toolTap('eraser', 'eraser')}
          onDoubleClick={() => toolDoubleTap('eraser')}
          title="Eraser (E) — tap again for the mode"
          label="Eraser"
        >
          <IconEraser size={20} />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'lasso' || prefs.tool === 'select'}
          anchor="lasso"
          onClick={() => pickTool('lasso')}
          title="Lasso (L) — circle marks to capture, drag inside to move"
          label="Lasso"
        >
          <IconLasso size={20} />
        </ToolButton>

        <span className="r-divider mx-1 hidden sm:block" aria-hidden="true" />

        <ToolButton
          disabled={!engine.canUndo}
          onClick={() => engine.undo()}
          title="Undo (Ctrl/Cmd+Z)"
          label="Undo"
        >
          <IconUndo size={18} />
        </ToolButton>
        <ToolButton
          disabled={!engine.canRedo}
          onClick={() => engine.redo()}
          title="Redo (Ctrl/Cmd+Shift+Z)"
          label="Redo"
        >
          <IconRedo size={18} />
        </ToolButton>
        <ToolButton
          onClick={() => openDrawer('clear', 'tool')}
          title="Clear page or all pages"
          label="Clear annotations"
          activeOverride={drawer === 'clear'}
          anchor="clear"
        >
          <IconTrash size={18} />
        </ToolButton>

        <span className="flex-1" aria-hidden="true" />

        {/* save indicator — quiet, desktop only */}
        <span
          className="hidden shrink-0 items-center gap-1.5 pr-1 lg:inline-flex"
          title="Ink lives in this browser only. The last 3 annotated papers are kept with their progress; older ink is removed automatically."
        >
          <span className={`h-2 w-2 shrink-0 rounded-full ${SAVE_DOT[saveState]}`} aria-hidden="true" />
          <span className="whitespace-nowrap font-mono text-[10px] tracking-wide text-[var(--r-muted)]">
            {SAVE_TEXT[saveState]}
          </span>
        </span>

        {/* the arrow that folds the third row away */}
        <button
          type="button"
          onClick={toggleExtra}
          aria-expanded={extraOpen}
          aria-label={extraOpen ? 'Hide the tools row' : 'Show shapes, text, highlighter and more'}
          title={extraOpen ? 'Hide the tools row' : 'Shapes, text, highlighter, download…'}
          className="r-ibtn !h-8 !min-w-8 !px-1"
          data-active={extraOpen ? 'true' : 'false'}
        >
          {extraOpen ? <IconChevronUp size={17} /> : <IconChevronDown size={17} />}
        </button>

        {/* pen + eraser + clear drawers hang under the tool row */}
        {drawer === 'pen' && (
          <Drawer width={DRAWER_WIDTH.pen} left={toolAnchor} title="Pens" onClose={() => setDrawer(null)}>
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
          <Drawer width={DRAWER_WIDTH.eraser} left={toolAnchor} title="Eraser" onClose={() => setDrawer(null)}>
            <div className="flex flex-col gap-1.5">
              <button
                type="button"
                className="r-mode-card"
                data-active={prefs.eraserMode === 'stroke' ? 'true' : 'false'}
                onClick={() => setPrefs({ eraserMode: 'stroke' })}
                title="One rub removes the whole mark"
              >
                <IconEraser size={17} />
                <span className="flex flex-col items-start">
                  <span className="text-[12.5px] font-semibold">Stroke eraser</span>
                  <span className="text-[11px] font-normal text-[var(--r-faint)]">One rub removes the whole mark</span>
                </span>
                {prefs.eraserMode === 'stroke' && <IconCheck size={16} />}
              </button>
              <button
                type="button"
                className="r-mode-card"
                data-active={prefs.eraserMode === 'precision' ? 'true' : 'false'}
                onClick={() => setPrefs({ eraserMode: 'precision' })}
                title="A fine tip for detail work"
              >
                <IconPen ink="currentColor" size={17} />
                <span className="flex flex-col items-start">
                  <span className="text-[12.5px] font-semibold">Precision tip</span>
                  <span className="text-[11px] font-normal text-[var(--r-faint)]">A fine point for detail work</span>
                </span>
                {prefs.eraserMode === 'precision' && <IconCheck size={16} />}
              </button>
            </div>
            <p className="mt-2.5 px-0.5 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
              Right-drag always erases, whatever the tool.
            </p>
          </Drawer>
        )}
        {drawer === 'clear' && (
          <Drawer width={DRAWER_WIDTH.clear} left={toolAnchor} title="Clear annotations" onClose={() => setDrawer(null)}>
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
                <IconEraser size={14} />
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
                <IconTrash size={14} />
                {confirmClearAll ? 'Tap again — erase all pages' : 'Clear all pages'}
              </button>
            </div>
          </Drawer>
        )}
      </div>

      {/* --------------------------------- the third row (arrow-revealed) */}
      {extraOpen && (
        <div ref={extraRowRef} className="relative flex h-[50px] items-center gap-1 border-b border-[var(--r-border)] px-2 sm:gap-1.5 sm:px-3">
          <ToolButton
            active={prefs.tool === 'shapes'}
            anchor="shapes"
            onClick={() => {
              // Picking a primitive is the whole point: the palette opens
              // with the tool, and a second tap closes it again.
              setPrefs({ tool: 'shapes' })
              openDrawer('shapes', 'extra')
            }}
            onDoubleClick={() => toolDoubleTap('shapes', 'extra')}
            title="Shapes (U) — pick a primitive, style and weight"
            label="Shapes"
            chevron
          >
            <IconShapes size={20} />
          </ToolButton>
          <ToolButton
            active={prefs.tool === 'text'}
            anchor="text"
            onClick={() => toolTap('text', 'text', 'extra')}
            onDoubleClick={() => toolDoubleTap('text', 'extra')}
            title="Text box (T) — tap the paper to type, tap a note to edit"
            label="Text box"
          >
            <IconText size={20} />
          </ToolButton>
          <ToolButton
            active={prefs.tool === 'highlighter'}
            anchor="highlighter"
            onClick={() => toolTap('highlighter', 'highlighter', 'extra')}
            onDoubleClick={() => toolDoubleTap('highlighter', 'extra')}
            title="Highlighter (H) — tap again for colors and width"
            label="Highlighter"
          >
            <IconHighlighter size={20} />
          </ToolButton>

          <span className="r-divider mx-1 hidden sm:block" aria-hidden="true" />

          <ToolButton onClick={onDownload} title="Download this document" label="Download">
            <IconDownload size={19} />
          </ToolButton>
          <ToolButton onClick={onPrint} disabled={printBusy} title="Print this paper" label="Print">
            {printBusy ? <Loader2 size={19} className="animate-spin" /> : <IconPrint size={19} />}
          </ToolButton>

          {/* shapes + text + highlighter drawers hang under the third row */}
          {drawer === 'shapes' && (
            <Drawer width={DRAWER_WIDTH.shapes} left={extraAnchor} title="Shapes" onClose={() => setDrawer(null)}>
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
            <Drawer width={DRAWER_WIDTH.text} left={extraAnchor} title="Text box" onClose={() => setDrawer(null)}>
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
            <Drawer width={DRAWER_WIDTH.highlighter} left={extraAnchor} title="Highlighter" onClose={() => setDrawer(null)}>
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

function Drawer({
  width,
  left,
  title,
  onClose,
  children,
}: {
  width: number
  left: number
  title: string
  onClose: () => void
  children: React.ReactNode
}) {
  return (
    <div
      className="r-drawer max-sm:!fixed max-sm:!left-1/2 max-sm:!top-auto max-sm:!bottom-3 max-sm:!z-[80] max-sm:!max-h-[70dvh] max-sm:!overflow-y-auto max-sm:!w-[min(94vw,420px)] max-sm:-translate-x-1/2"
      style={{ width, left }}
      role="dialog"
      aria-label={`${title} settings`}
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <p className="flex items-center gap-2 font-display text-[13px] font-bold">
          <span className="grid h-6 w-6 place-items-center rounded-md bg-[var(--r-panel-hi)] text-[var(--r-muted)]">
            {title === 'Shapes' ? <IconShapes size={14} /> : title === 'Text box' ? <IconText size={14} /> : title === 'Highlighter' ? <IconHighlighter size={14} /> : title === 'Eraser' ? <IconEraser size={14} /> : title === 'Pens' ? <IconPen ink="currentColor" size={14} /> : <IconTrash size={14} />}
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
          <IconClose size={14} />
        </button>
      </div>
      {children}
    </div>
  )
}

function ToolButton({
  active,
  onClick,
  onDoubleClick,
  title,
  label,
  children,
  chevron = false,
  activeOverride,
  anchor,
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
}) {
  const isActive = activeOverride ?? active
  return (
    <button
      type="button"
      onClick={onClick}
      onDoubleClick={onDoubleClick}
      aria-pressed={isActive}
      aria-label={label}
      title={title}
      className="r-toolbtn shrink-0"
      data-active={isActive ? 'true' : 'false'}
      data-anchor={anchor}
    >
      {children}
      {chevron && (
        <svg viewBox="0 0 8 8" width="6" height="6" className="-mr-0.5 opacity-70" aria-hidden="true">
          <path d="M1 5.5 4 2.5 7 5.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      )}
    </button>
  )
}

export default ReaderToolbar
