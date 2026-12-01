'use client'

/*
 * The annotator's tool rail — appears only when Annotate is on, one
 * spacious row like a desktop PDF annotator. Left: the tools (select, pen
 * 1, pen 2, highlighter, eraser, text, shapes). Middle: undo/redo/clear and
 * the palm-rejection toggle. Right: the save indicator.
 *
 * Tool buttons follow the tap-again convention of professional readers:
 * choosing another tool switches immediately; tapping the ACTIVE tool
 * again opens its settings drawer (colors, nibs, shape set, eraser mode…).
 * Only one drawer is ever open, and any paper interaction closes it.
 *
 * The drawers are the upgraded kind: a proper header with the tool's icon,
 * labeled sections, per-pen tabs, nib dots with live size preview, a shape
 * grid with its own line weight, and an angle-snap switch.
 */

import { memo, useRef, useState, useSyncExternalStore } from 'react'
import {
  Check,
  Eraser,
  Hand,
  Highlighter,
  Loader2,
  MousePointer2,
  Pencil,
  PenLine,
  PenTool,
  Redo2,
  Trash2,
  Type,
  Undo2,
  X,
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
  type InkPrefs,
  type InputMode,
  type ShapeKind,
  type ToolId,
} from '@/lib/annotate/types'
import { ShapeIcon } from './annotate/ShapeIcon'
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

interface ReaderToolbarProps {
  engine: InkEngine
  prefs: InkPrefs
  setPrefs: (patch: Partial<InkPrefs>) => void
  saveState: SaveState
  /** The page the reader currently shows — "clear this page" needs it. */
  currentPage: number
  drawer: ToolDrawer
  setDrawer: (d: ToolDrawer) => void
}

/* ---------------------------------------------------------------- toolbar */

const SAVE_DOT: Record<SaveState, string> = {
  idle: 'bg-white/25',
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
}: ReaderToolbarProps) {
  useSyncExternalStore(engine.subscribe, engine.getSnapshot)
  const [confirmClearAll, setConfirmClearAll] = useState(false)
  const confirmTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  // Which pen the pen drawer edits; fixed the moment the drawer opens.
  const [penTab, setPenTab] = useState<1 | 2>(prefs.tool === 'pen2' ? 2 : 1)

  /** The only way drawers open, so their fresh state is set at open time. */
  const openDrawer = (d: Exclude<ToolDrawer, null>) => {
    if (d === 'pen') setPenTab(prefs.tool === 'pen2' ? 2 : 1)
    if (d === 'clear') setConfirmClearAll(false)
    setDrawer(drawer === d ? null : d)
  }

  const pickTool = (tool: ToolId) => {
    setPrefs({ tool })
    setDrawer(null)
  }

  /** Tap-again convention: same tool re-opens (or closes) its drawer. A
   *  double-click lands as two taps, which would toggle the drawer shut —
   *  so the second tap of a double is forced back open instead. */
  const toolTap = (tool: ToolId, itsDrawer: Exclude<ToolDrawer, null>) => {
    if (prefs.tool === tool) openDrawer(itsDrawer)
    else pickTool(tool)
  }
  const toolDoubleTap = (itsDrawer: Exclude<ToolDrawer, null>) => {
    setDrawer(itsDrawer)
  }

  const selected = engine.selectedStrokes()

  return (
    <div className="relative z-40 flex shrink-0 items-center gap-1 border-b border-[var(--r-border)] bg-[var(--r-chrome)] py-1.5 pl-2.5 pr-3 sm:gap-1.5">
      {/* tools */}
      <div className="rail-scroll flex min-w-0 flex-1 items-center gap-1 overflow-x-auto sm:flex-initial sm:overflow-visible">
        <ToolButton
          active={prefs.tool === 'select'}
          onClick={() => pickTool('select')}
          title="Select / lasso — drag empty paper to circle marks, tap one to pick it (V)"
          label="Select tool"
        >
          <MousePointer2 className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'pen'}
          onClick={() => toolTap('pen', 'pen')}
          onDoubleClick={() => toolDoubleTap('pen')}
          title="Pen 1 (P) — double-click for its colors and nib size"
          label="Pen 1 tool"
        >
          <Pencil className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
          <span className="ink-underline" style={{ background: prefs.penColor }} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'pen2'}
          onClick={() => toolTap('pen2', 'pen')}
          onDoubleClick={() => toolDoubleTap('pen')}
          title="Pen 2 (B) — a second favourite nib; double-click for its settings"
          label="Pen 2 tool"
        >
          <PenLine className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
          <span className="ink-underline" style={{ background: prefs.pen2Color }} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'highlighter'}
          onClick={() => toolTap('highlighter', 'highlighter')}
          onDoubleClick={() => toolDoubleTap('highlighter')}
          title="Highlighter (H) — double-click for colors and width"
          label="Highlighter tool"
        >
          <Highlighter className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
          <span className="ink-underline" style={{ background: prefs.hlColor }} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'eraser'}
          onClick={() => toolTap('eraser', 'eraser')}
          onDoubleClick={() => toolDoubleTap('eraser')}
          title="Eraser (E or X) — double-click for the mode"
          label="Eraser tool"
        >
          <Eraser className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'text'}
          onClick={() => toolTap('text', 'text')}
          onDoubleClick={() => toolDoubleTap('text')}
          title="Text box (T) — tap the paper to type, tap a note to edit"
          label="Text tool"
        >
          <Type className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'shapes'}
          onClick={() => toolTap('shapes', 'shapes')}
          onDoubleClick={() => toolDoubleTap('shapes')}
          title="Shapes (U) — double-click to pick a shape, style and weight"
          label="Shapes tool"
          chevron
        >
          <ShapeIcon kind={prefs.shape} size={15} />
        </ToolButton>

        <span className="r-divider mx-1.5 hidden sm:block" aria-hidden="true" />

        <ToolButton
          disabled={!engine.canUndo}
          onClick={() => engine.undo()}
          title="Undo (Ctrl/Cmd+Z)"
          label="Undo"
        >
          <Undo2 className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          disabled={!engine.canRedo}
          onClick={() => engine.redo()}
          title="Redo (Ctrl/Cmd+Shift+Z)"
          label="Redo"
        >
          <Redo2 className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>
        <ToolButton
          onClick={() => openDrawer('clear')}
          title="Clear page or all pages"
          label="Clear annotations"
          activeOverride={drawer === 'clear'}
        >
          <Trash2 className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />
        </ToolButton>

        <span className="r-divider mx-1.5 hidden sm:block" aria-hidden="true" />

        {/* palm rejection */}
        <span
          className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] p-0.5"
          role="group"
          aria-label="Input mode"
        >
          <button
            type="button"
            onClick={() => setPrefs({ inputMode: 'any' as InputMode })}
            aria-pressed={prefs.inputMode === 'any'}
            title="Finger + stylus both draw (palms are still ignored)"
            aria-label="Finger and stylus input"
            className={`grid h-7 w-7 place-items-center rounded-full transition-all ${
              prefs.inputMode === 'any' ? 'text-[var(--r-text)]' : 'text-[var(--r-faint)] hover:text-[var(--r-text)]'
            }`}
            style={prefs.inputMode === 'any' ? { background: 'var(--r-accent)', color: 'var(--r-accent-ink)' } : undefined}
          >
            <Hand className="h-3.5 w-3.5" strokeWidth={1.75} aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => setPrefs({ inputMode: 'stylus' as InputMode })}
            aria-pressed={prefs.inputMode === 'stylus'}
            title="Stylus only — fingers scroll, palms and rests never ink"
            aria-label="Stylus only input"
            className={`grid h-7 w-7 place-items-center rounded-full transition-all ${
              prefs.inputMode === 'stylus' ? 'text-[var(--r-text)]' : 'text-[var(--r-faint)] hover:text-[var(--r-text)]'
            }`}
            style={prefs.inputMode === 'stylus' ? { background: 'var(--r-accent)', color: 'var(--r-accent-ink)' } : undefined}
          >
            <PenTool className="h-3.5 w-3.5" strokeWidth={1.75} aria-hidden="true" />
          </button>
        </span>

        {/* save indicator */}
        <span
          className="ml-0.5 hidden shrink-0 items-center gap-1.5 px-1 lg:inline-flex"
          title="Ink lives in this browser only. The last 3 annotated papers are kept with their progress; older ink is removed automatically."
        >
          <span className={`h-2 w-2 shrink-0 rounded-full ${SAVE_DOT[saveState]}`} aria-hidden="true" />
          <span className="whitespace-nowrap font-mono text-[10px] tracking-wide text-[var(--r-muted)]">
            {SAVE_TEXT[saveState]}
          </span>
        </span>
      </div>

      {/* ------------------------------------------------------ drawers */}
      {drawer === 'pen' && (
        <Drawer width={252} title="Pen" icon={<Pencil className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />} onClose={() => setDrawer(null)}>
          {/* pen 1 / pen 2 tabs */}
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
            <span className="ml-auto grid h-8 w-8 place-items-center" aria-hidden="true">
              <span
                className="block rounded-full transition-all"
                style={{
                  width: 4 + PEN_SIZES.findIndex((s) => s === (penTab === 1 ? prefs.penSize : prefs.pen2Size)) * 4,
                  height: 4 + PEN_SIZES.findIndex((s) => s === (penTab === 1 ? prefs.penSize : prefs.pen2Size)) * 4,
                  background: penTab === 1 ? prefs.penColor : prefs.pen2Color,
                }}
              />
            </span>
          </div>
          <StrokePreview color={penTab === 1 ? prefs.penColor : prefs.pen2Color} size={penTab === 1 ? prefs.penSize : prefs.pen2Size} />
        </Drawer>
      )}

      {drawer === 'highlighter' && (
        <Drawer width={252} title="Highlighter" icon={<Highlighter className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />} onClose={() => setDrawer(null)}>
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
            <span className="ml-auto grid h-8 w-8 place-items-center" aria-hidden="true">
              <span
                className="block rounded-full"
                style={{
                  width: 8 + HL_SIZES.findIndex((s) => s === prefs.hlSize) * 5,
                  height: 8 + HL_SIZES.findIndex((s) => s === prefs.hlSize) * 5,
                  background: prefs.hlColor,
                  opacity: 0.55,
                }}
              />
            </span>
          </div>
        </Drawer>
      )}

      {drawer === 'eraser' && (
        <Drawer width={244} title="Eraser" icon={<Eraser className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />} onClose={() => setDrawer(null)}>
          <div className="flex flex-col gap-1.5">
            <button
              type="button"
              className="r-mode-card"
              data-active={prefs.eraserMode === 'stroke' ? 'true' : 'false'}
              onClick={() => setPrefs({ eraserMode: 'stroke' })}
              title="One rub removes the whole mark"
            >
              <Eraser className="h-4 w-4 shrink-0" strokeWidth={1.75} aria-hidden="true" />
              <span className="flex flex-col items-start">
                <span className="text-[12.5px] font-semibold">Stroke eraser</span>
                <span className="text-[11px] font-normal text-[var(--r-faint)]">One rub removes the whole mark</span>
              </span>
              {prefs.eraserMode === 'stroke' && <Check className="ml-auto h-4 w-4" strokeWidth={2} aria-hidden="true" />}
            </button>
            <button
              type="button"
              className="r-mode-card"
              data-active={prefs.eraserMode === 'precision' ? 'true' : 'false'}
              onClick={() => setPrefs({ eraserMode: 'precision' })}
              title="A fine tip for detail work"
            >
              <PenLine className="h-4 w-4 shrink-0" strokeWidth={1.75} aria-hidden="true" />
              <span className="flex flex-col items-start">
                <span className="text-[12.5px] font-semibold">Precision tip</span>
                <span className="text-[11px] font-normal text-[var(--r-faint)]">A fine point for detail work</span>
              </span>
              {prefs.eraserMode === 'precision' && <Check className="ml-auto h-4 w-4" strokeWidth={2} aria-hidden="true" />}
            </button>
          </div>
          <p className="mt-2.5 px-0.5 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
            Right-drag always erases, whatever the tool.
          </p>
        </Drawer>
      )}

      {drawer === 'shapes' && (
        <Drawer width={316} title="Shapes" icon={<ShapeIcon kind={prefs.shape} size={15} />} onClose={() => setDrawer(null)}>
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
                <ShapeIcon kind={kind} size={17} />
                <span className="leading-tight">{label}</span>
              </button>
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
            Hold Shift to snap, whatever the switch says. Lines keep the direction you drew.
          </p>
        </Drawer>
      )}

      {drawer === 'text' && (
        <Drawer width={244} title="Text box" icon={<Type className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />} onClose={() => setDrawer(null)}>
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

      {drawer === 'clear' && (
        <Drawer width={244} title="Clear annotations" icon={<Trash2 className="h-4 w-4" strokeWidth={1.75} aria-hidden="true" />} onClose={() => setDrawer(null)}>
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
              <Eraser className="h-3.5 w-3.5" aria-hidden="true" />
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
              <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
              {confirmClearAll ? 'Tap again — erase all pages' : 'Clear all pages'}
            </button>
          </div>
        </Drawer>
      )}

      {/* selection chip */}
      {selected.length > 0 && (
        <div className="pointer-events-auto absolute left-1/2 top-full z-50 mt-2 flex -translate-x-1/2 items-center gap-2 rounded-full border border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-1.5 shadow-lg">
          <span className="font-mono text-[10px] tracking-wide text-[var(--r-muted)]">
            {selected.length} selected
          </span>
          <button
            type="button"
            onClick={() => engine.deleteSelection()}
            className="rounded-full bg-red-500/90 px-3 py-1 text-[11px] font-semibold text-white transition hover:bg-red-500"
            title="Delete selection (Del)"
          >
            Delete
          </button>
          <button
            type="button"
            onClick={() => engine.clearSelection()}
            className="rounded-full border border-[var(--r-border)] px-3 py-1 text-[11px] font-semibold text-[var(--r-muted)] transition hover:text-[var(--r-text)]"
            title="Deselect (Esc)"
          >
            Deselect
          </button>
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
  title,
  icon,
  onClose,
  children,
}: {
  width: number
  title: string
  icon: React.ReactNode
  onClose: () => void
  children: React.ReactNode
}) {
  return (
    <div
      className="r-drawer max-sm:!fixed max-sm:!left-1/2 max-sm:!top-auto max-sm:!bottom-3 max-sm:!z-[80] max-sm:!max-h-[70dvh] max-sm:!overflow-y-auto max-sm:!w-[min(94vw,420px)] max-sm:-translate-x-1/2"
      style={{ width, left: 8 }}
      role="dialog"
      aria-label={`${title} settings`}
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <p className="flex items-center gap-2 font-display text-[13px] font-bold">
          <span className="grid h-6 w-6 place-items-center rounded-md bg-[var(--r-panel-hi)] text-[var(--r-muted)]">
            {icon}
          </span>
          {title}
        </p>
        <button
          type="button"
          onClick={onClose}
          aria-label={`Close ${title} settings`}
          title="Close"
          className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1.5"
        >
          <X className="h-3.5 w-3.5" aria-hidden="true" />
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
      className="r-btn shrink-0"
      data-active={isActive ? 'true' : 'false'}
    >
      {children}
      {chevron && (
        <ChevronMicro />
      )}
    </button>
  )
}

function ChevronMicro() {
  return (
    <svg viewBox="0 0 8 8" width="6" height="6" className="-mr-0.5 opacity-60" aria-hidden="true">
      <path d="M1 5.5 4 2.5 7 5.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export default ReaderToolbar
