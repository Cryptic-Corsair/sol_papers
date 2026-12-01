'use client'

/*
 * The annotation toolbar — appears when the reader's Annotate switch is on.
 *
 * One compact glass bar over the bottom of the pages, matching the reader's
 * own dark toolbar styling: tool row (pen, highlighter, eraser, lasso, undo,
 * redo, clear page, input mode, done) plus a contextual row — pen/highlighter
 * settings (colors, nib sizes) while a drawing tool is active, or the
 * selection chip (count, delete, deselect) while the lasso holds a selection.
 *
 * The save indicator is honest: a live dot that goes amber while a write is
 * debounced/in flight, green once the ink is safely in IndexedDB. The last
 * three annotated papers are kept on the device; older ink is evicted —
 * spelled out in the indicator's tooltip.
 */

import { memo, useSyncExternalStore } from 'react'
import {
  Eraser,
  Hand,
  Highlighter,
  Lasso,
  Pen,
  PenTool,
  Redo2,
  Trash2,
  Undo2,
  X,
} from 'lucide-react'
import type { InkEngine } from '@/lib/annotate/engine'
import {
  HL_COLORS,
  HL_SIZES,
  PEN_COLORS,
  PEN_SIZES,
  type InkPrefs,
  type InputMode,
  type ToolId,
} from '@/lib/annotate/types'
import type { SaveState } from './useAnnotationSession'

interface AnnotateToolbarProps {
  engine: InkEngine
  prefs: InkPrefs
  setPrefs: (patch: Partial<InkPrefs>) => void
  currentPage: number
  saveState: SaveState
  onClose: () => void
}

function ToolButton({
  active,
  disabled,
  onClick,
  title,
  label,
  children,
}: {
  active?: boolean
  disabled?: boolean
  onClick: () => void
  title: string
  label: string
  children: React.ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-pressed={active}
      aria-label={label}
      title={title}
      className={`grid h-9 w-9 shrink-0 place-items-center rounded-full transition-all active:scale-95 ${
        active
          ? 'bg-white text-[#26211d] shadow-sm'
          : 'text-white/70 hover:bg-white/10 hover:text-white'
      } ${disabled ? 'cursor-not-allowed opacity-30 hover:bg-transparent' : ''}`}
    >
      {children}
    </button>
  )
}

const Divider = () => <span aria-hidden="true" className="mx-0.5 h-6 w-px shrink-0 bg-white/10" />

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
  error: 'Could not save (storage blocked?)',
}

const AnnotateToolbar = memo(function AnnotateToolbar({
  engine,
  prefs,
  setPrefs,
  currentPage,
  saveState,
  onClose,
}: AnnotateToolbarProps) {
  // Undo/redo availability and the selection chip are engine state.
  useSyncExternalStore(engine.subscribe, engine.getSnapshot)
  const selected = engine.selectedStrokes()
  const inkTool: 'pen' | 'highlighter' | null =
    prefs.tool === 'pen' ? 'pen' : prefs.tool === 'highlighter' ? 'highlighter' : null

  const colors = inkTool === 'pen' ? PEN_COLORS : HL_COLORS
  const sizes = inkTool === 'pen' ? PEN_SIZES : HL_SIZES
  const activeColor = inkTool === 'pen' ? prefs.penColor : prefs.hlColor
  const activeSize = inkTool === 'pen' ? prefs.penSize : prefs.hlSize

  const pickTool = (tool: ToolId) => setPrefs({ tool })
  const pickColor = (color: string) =>
    setPrefs(inkTool === 'pen' ? { penColor: color } : { hlColor: color })
  const pickSize = (size: number) =>
    setPrefs(inkTool === 'pen' ? { penSize: size } : { hlSize: size })

  return (
    <section
      aria-label="Annotation tools"
      className="pointer-events-auto mx-3 flex w-fit max-w-[calc(100vw-40px)] flex-col items-center gap-1 rounded-2xl border border-white/10 bg-[#26211d]/95 px-2 py-1.5 shadow-[0_18px_44px_-14px_rgba(0,0,0,0.65)] backdrop-blur"
    >
      <div className="flex flex-wrap items-center justify-center gap-0.5">
        <ToolButton
          active={prefs.tool === 'pen'}
          onClick={() => pickTool('pen')}
          title="Pen (P)"
          label="Pen tool"
        >
          <Pen className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'highlighter'}
          onClick={() => pickTool('highlighter')}
          title="Highlighter (H)"
          label="Highlighter tool"
        >
          <Highlighter className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'eraser'}
          onClick={() => pickTool('eraser')}
          title="Eraser — rubs out whole strokes (E)"
          label="Eraser tool"
        >
          <Eraser className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <ToolButton
          active={prefs.tool === 'lasso'}
          onClick={() => pickTool('lasso')}
          title="Lasso — circle to select, then drag to move (L)"
          label="Lasso tool"
        >
          <Lasso className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <Divider />
        <ToolButton
          disabled={!engine.canUndo}
          onClick={() => engine.undo()}
          title="Undo (Ctrl/Cmd+Z)"
          label="Undo"
        >
          <Undo2 className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <ToolButton
          disabled={!engine.canRedo}
          onClick={() => engine.redo()}
          title="Redo (Ctrl/Cmd+Shift+Z)"
          label="Redo"
        >
          <Redo2 className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <Divider />
        <ToolButton
          disabled={!engine.hasPageInk(currentPage)}
          onClick={() => engine.clearPage(currentPage)}
          title="Clear this page's ink (undoable)"
          label="Clear this page's ink"
        >
          <Trash2 className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
        <Divider />
        <span
          className="flex shrink-0 items-center rounded-full border border-white/15 p-0.5"
          role="group"
          aria-label="Input mode"
        >
          <button
            type="button"
            onClick={() => setPrefs({ inputMode: 'any' as InputMode })}
            aria-pressed={prefs.inputMode === 'any'}
            title="Finger + stylus both draw"
            aria-label="Finger and stylus input"
            className={`grid h-8 w-8 place-items-center rounded-full transition-all ${
              prefs.inputMode === 'any'
                ? 'bg-white text-[#26211d] shadow-sm'
                : 'text-white/60 hover:bg-white/10 hover:text-white'
            }`}
          >
            <Hand className="h-4 w-4" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => setPrefs({ inputMode: 'stylus' as InputMode })}
            aria-pressed={prefs.inputMode === 'stylus'}
            title="Stylus only — the screen ignores fingers and palms"
            aria-label="Stylus only input"
            className={`grid h-8 w-8 place-items-center rounded-full transition-all ${
              prefs.inputMode === 'stylus'
                ? 'bg-white text-[#26211d] shadow-sm'
                : 'text-white/60 hover:bg-white/10 hover:text-white'
            }`}
          >
            <PenTool className="h-4 w-4" aria-hidden="true" />
          </button>
        </span>
        <Divider />
        <span
          className="flex shrink-0 items-center gap-1.5 px-1"
          title="Ink lives in this browser only. The last 3 annotated papers are kept with their progress; older ink is removed automatically."
        >
          <span className={`h-2 w-2 shrink-0 rounded-full ${SAVE_DOT[saveState]}`} aria-hidden="true" />
          <span className="hidden font-mono text-[10px] tracking-wide text-white/55 sm:inline">
            {SAVE_TEXT[saveState]}
          </span>
        </span>
        <ToolButton onClick={onClose} title="Done annotating (A)" label="Done annotating">
          <X className="h-4.5 w-4.5" aria-hidden="true" />
        </ToolButton>
      </div>

      {inkTool && (
        <div className="flex flex-wrap items-center justify-center gap-1.5 border-t border-white/10 px-1 pt-1.5">
          <span className="sr-only">{inkTool} settings</span>
          {colors.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => pickColor(c)}
              aria-pressed={activeColor === c}
              aria-label={`${inkTool} color ${c}`}
              title="Color"
              className={`h-6 w-6 shrink-0 rounded-full border border-black/20 transition-all active:scale-90 ${
                activeColor === c ? 'ring-2 ring-white ring-offset-1 ring-offset-[#26211d]' : 'hover:scale-105'
              }`}
              style={{ backgroundColor: c }}
            />
          ))}
          <span aria-hidden="true" className="mx-0.5 h-5 w-px bg-white/10" />
          {sizes.map((s, i) => (
            <button
              key={s}
              type="button"
              onClick={() => pickSize(s)}
              aria-pressed={activeSize === s}
              aria-label={`Size ${['small', 'medium', 'large'][i]}`}
              title={`${['Small', 'Medium', 'Large'][i]} nib`}
              className={`grid h-7 w-7 shrink-0 place-items-center rounded-full transition-all active:scale-90 ${
                activeSize === s ? 'bg-white/25 ring-1 ring-white/30' : 'hover:bg-white/10'
              }`}
            >
              <span
                className="block rounded-full"
                style={{
                  width: 4 + i * 4,
                  height: 4 + i * 4,
                  backgroundColor: inkTool === 'pen' ? '#f4efe3' : activeColor,
                }}
              />
            </button>
          ))}
        </div>
      )}

      {/* Touch affordance hint: two-finger pan/pinch is not discoverable
          otherwise; only shown to coarse pointers (fingers on glass). */}
      <p className="touch-gesture-hint border-t border-white/10 px-3 pt-1.5 text-center font-mono text-[10px] tracking-wide text-white/45">
        draw with one finger · scroll &amp; zoom with two
      </p>

      {selected.length > 0 && (
        <div className="flex items-center gap-1.5 border-t border-white/10 px-1 pt-1.5">
          <span className="font-mono text-[10px] tracking-wide text-white/55">
            {selected.length} stroke{selected.length === 1 ? '' : 's'} selected
          </span>
          <button
            type="button"
            onClick={() => engine.deleteSelection()}
            aria-label="Delete selected strokes"
            title="Delete selection (Del)"
            className="inline-flex items-center gap-1 rounded-full bg-red-500/85 px-3 py-1 font-display text-[11px] font-semibold text-white transition-all hover:bg-red-500 active:scale-95"
          >
            <Trash2 className="h-3 w-3" aria-hidden="true" />
            Delete
          </button>
          <button
            type="button"
            onClick={() => engine.clearSelection()}
            aria-label="Deselect"
            title="Deselect (Esc)"
            className="rounded-full border border-white/15 px-3 py-1 font-display text-[11px] font-semibold text-white/75 transition-all hover:bg-white/10 hover:text-white active:scale-95"
          >
            Deselect
          </button>
        </div>
      )}
    </section>
  )
})

export default AnnotateToolbar
