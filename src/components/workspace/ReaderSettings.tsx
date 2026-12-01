'use client'

/*
 * The reader's settings drawer — the gear in row 2. Everything the top
 * rows deliberately keep out of sight lives here:
 *
 *   Appearance   theme, page display
 *   Zoom         the precise zoom configuration — slider, −/+ steppers,
 *                fit presets, reset-to-default, gesture switch
 *   Ink          input mode (finger + stylus, or stylus only)
 *   Other        keyboard map, about
 *
 * Zoom is FIXED at the responsive default (70% on tablets and larger
 * screens, fit width on phones) until the user changes it here — and the
 * choice then persists across papers and sessions.
 *
 * Also hosts the two dialogs it opens: the keyboard map and the "about
 * ink" note, so no third overlay layer is needed.
 */

import type { ReaderPrefs } from '@/lib/annotate/types'
import { FIT_ZOOM_INDEX, ZOOM_STEPS, defaultZoomIndex } from '@/lib/annotate/types'
import {
  IconCheck,
  IconClose,
  IconExpand,
  IconGear,
  IconHand,
  IconInfo,
  IconKeyboard,
  IconMinus,
  IconMonitor,
  IconMoon,
  IconPages,
  IconPlus,
  IconStylus,
  IconSun,
} from './icons'

export type SettingsPanel = 'drawer' | 'shortcuts' | 'about' | null

interface ReaderSettingsProps {
  prefs: ReaderPrefs
  setPrefs: (patch: Partial<ReaderPrefs>) => void
  /** The annotation input mode lives with the ink prefs — passed through. */
  inputMode: 'any' | 'stylus'
  onInputMode: (m: 'any' | 'stylus') => void
  panel: SettingsPanel
  setPanel: (p: SettingsPanel) => void
}

export function ReaderSettings({ prefs, setPrefs, inputMode, onInputMode, panel, setPanel }: ReaderSettingsProps) {
  const cycleTheme = () => {
    const order: Array<ReaderPrefs['theme']> = ['dark', 'light', 'system']
    const next = order[(order.indexOf(prefs.theme) + 1) % order.length]
    setPrefs({ theme: next })
  }
  const themeLabel = prefs.theme === 'system' ? 'System' : prefs.theme === 'light' ? 'Light' : 'Dark'

  if (panel === 'shortcuts') return <ShortcutsDialog onClose={() => setPanel('drawer')} />
  if (panel === 'about') return <AboutDialog onClose={() => setPanel('drawer')} />
  if (panel !== 'drawer') return null

  const zoomIndex = Math.min(ZOOM_STEPS.length - 1, Math.max(0, prefs.zoomIndex))
  const zoomPct = Math.round(ZOOM_STEPS[zoomIndex] * 100)
  const setZoom = (i: number) => setPrefs({ zoomIndex: Math.min(ZOOM_STEPS.length - 1, Math.max(0, i)) })

  return (
    <div
      className="r-drawer !top-[106px] right-2 w-[288px] max-sm:!fixed max-sm:!left-1/2 max-sm:!top-auto max-sm:!bottom-3 max-sm:!z-[80] max-sm:!max-h-[76dvh] max-sm:!overflow-y-auto max-sm:!w-[min(94vw,420px)] max-sm:!translate-x-0"
      role="dialog"
      aria-label="Reader settings"
    >
      <div className="mb-1 flex items-center justify-between px-1">
        <p className="flex items-center gap-2 font-display text-sm font-bold">
          <IconGear size={15} />
          Settings
        </p>
        <button
          type="button"
          onClick={() => setPanel(null)}
          className="r-ibtn !h-7 !min-w-7 !px-1"
          aria-label="Close settings"
          title="Close"
        >
          <IconClose size={15} />
        </button>
      </div>

      <p className="px-2 pb-1 pt-1 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Appearance
      </p>
      <button type="button" className="r-row" onClick={cycleTheme} title="Cycle theme">
        <span className="flex items-center gap-2.5">
          {prefs.theme === 'light' ? (
            <IconSun size={16} />
          ) : prefs.theme === 'system' ? (
            <IconMonitor size={16} />
          ) : (
            <IconMoon size={16} />
          )}
          Theme
        </span>
        <span className="flex items-center gap-1 text-[var(--r-muted)]">
          <span className="r-sub">{themeLabel}</span>
        </span>
      </button>

      <button
        type="button"
        className="r-row"
        onClick={() => setPrefs({ pageDisplay: prefs.pageDisplay === 'single' ? 'continuous' : 'single' })}
        title="One page at a time, or all pages in a scroll"
      >
        <span className="flex items-center gap-2.5">
          <IconPages size={16} />
          Page display
        </span>
        <span className="flex items-center gap-1 text-[var(--r-muted)]">
          <span className="r-sub">{prefs.pageDisplay === 'single' ? 'Single page' : 'Continuous'}</span>
        </span>
      </button>

      <p className="px-2 pb-1 pt-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Zoom
      </p>
      <div className="rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)] px-3 pb-3 pt-2.5">
        <div className="flex items-center justify-between">
          <span className="font-mono text-[22px] font-bold tabular-nums tracking-tight text-[var(--r-text)]">
            {zoomPct}
            <span className="text-[13px] font-semibold text-[var(--r-muted)]">%</span>
          </span>
          <span className="flex items-center gap-1">
            <button
              type="button"
              className="r-ibtn !h-8 !min-w-8"
              onClick={() => setZoom(zoomIndex - 1)}
              disabled={zoomIndex === 0}
              aria-label="Zoom out"
              title="Zoom out (−)"
            >
              <IconMinus size={16} />
            </button>
            <button
              type="button"
              className="r-ibtn !h-8 !min-w-8"
              onClick={() => setZoom(zoomIndex + 1)}
              disabled={zoomIndex === ZOOM_STEPS.length - 1}
              aria-label="Zoom in"
              title="Zoom in (+)"
            >
              <IconPlus size={16} />
            </button>
          </span>
        </div>
        <input
          type="range"
          min={0}
          max={ZOOM_STEPS.length - 1}
          step={1}
          value={zoomIndex}
          onChange={(e) => setZoom(Number(e.target.value))}
          aria-label="Zoom level"
          aria-valuetext={`${zoomPct} percent`}
          className="r-zoom-slider mt-2 w-full"
        />
        <div className="mt-2 flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            className="r-chip !min-h-[26px] !px-2.5 text-[11px]"
            data-active={zoomIndex === FIT_ZOOM_INDEX ? 'true' : 'false'}
            onClick={() => setZoom(FIT_ZOOM_INDEX)}
            title="The page exactly fills the pane width"
          >
            Fit width
          </button>
          <button
            type="button"
            className="r-chip !min-h-[26px] !px-2.5 text-[11px]"
            data-active={zoomIndex === defaultZoomIndex() ? 'true' : 'false'}
            onClick={() => setZoom(defaultZoomIndex())}
            title="The default: 70% on tablets and bigger screens"
          >
            Default
          </button>
          <span className="ml-auto font-mono text-[10px] text-[var(--r-faint)]">
            {Math.round(ZOOM_STEPS[0] * 100)}–{Math.round(ZOOM_STEPS[ZOOM_STEPS.length - 1] * 100)}%
          </span>
        </div>
      </div>
      <button
        type="button"
        className="r-row"
        onClick={() => setPrefs({ zoomGestures: !prefs.zoomGestures })}
        title="Pinch, wheel and Ctrl+wheel zoom on the paper"
      >
        <span className="flex items-center gap-2.5">
          <IconExpand size={16} />
          Pinch &amp; wheel zoom
        </span>
        <span className="r-toggle" data-on={prefs.zoomGestures ? 'true' : 'false'} aria-hidden="true" />
      </button>

      <p className="px-2 pb-1 pt-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Ink input
      </p>
      <button
        type="button"
        className="r-row"
        onClick={() => onInputMode(inputMode === 'any' ? 'stylus' : 'any')}
        title={inputMode === 'any' ? 'Palms are still ignored while writing' : 'Fingers scroll instead of drawing'}
      >
        <span className="flex items-center gap-2.5">
          {inputMode === 'any' ? <IconHand size={16} /> : <IconStylus size={16} />}
          Drawing input
        </span>
        <span className="flex items-center gap-1 text-[var(--r-muted)]">
          <span className="r-sub">{inputMode === 'any' ? 'Finger + stylus' : 'Stylus only'}</span>
          {inputMode === 'stylus' && <IconCheck size={14} />}
        </span>
      </button>
      <p className="px-2 pb-1 font-mono text-[10px] leading-relaxed text-[var(--r-faint)]">
        In stylus mode fingers scroll and palms never ink. Work saves on this device — the last 3
        annotated papers keep their progress.
      </p>

      <p className="px-2 pb-1 pt-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Other
      </p>
      <button type="button" className="r-row" onClick={() => setPanel('shortcuts')}>
        <span className="flex items-center gap-2.5">
          <IconKeyboard size={16} />
          Shortcuts
        </span>
      </button>
      <button type="button" className="r-row" onClick={() => setPanel('about')}>
        <span className="flex items-center gap-2.5">
          <IconInfo size={16} />
          About
        </span>
      </button>
    </div>
  )
}

/* ------------------------------------------------------------- shortcuts */

const SHORTCUTS: Array<[string, string]> = [
  ['A', 'Annotate on / off'],
  ['L', 'Lasso tool'],
  ['P', 'Pen 1'],
  ['B', 'Pen 2'],
  ['H', 'Highlighter'],
  ['E / X', 'Eraser'],
  ['T', 'Text box'],
  ['U', 'Shapes'],
  ['S', 'Blank ↔ Solved'],
  ['F', 'Full screen'],
  ['← → / PgUp PgDn', 'Page back / forward'],
  ['Home / End', 'First / last page'],
  ['+ / − / 0', 'Zoom in / out / reset'],
  ['Tap active tool', 'Its settings drawer'],
  ['Space + drag', 'Pan'],
  ['Right-drag', 'Erase'],
  ['Shift + shape drag', 'Perfect square / circle'],
  ['Ctrl+Z / Ctrl+Shift+Z', 'Undo / redo'],
  ['Ctrl+F', 'Search in document'],
  ['Del', 'Delete selection'],
  ['Esc', 'Drop selection · close drawer · leave annotate'],
]

function ShortcutsDialog({ onClose }: { onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-[90] grid place-items-center bg-black/55 p-4"
      role="dialog"
      aria-label="Keyboard shortcuts"
      onClick={onClose}
    >
      <div
        className="w-[min(92vw,460px)] rounded-2xl border border-[var(--r-border)] bg-[var(--r-panel)] p-5 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <p className="font-display text-base font-bold">Keyboard shortcuts</p>
        <div className="mt-3 max-h-[56dvh] overflow-y-auto pr-1 scroll-thin">
          {SHORTCUTS.map(([keys, what]) => (
            <div key={keys} className="flex items-center justify-between gap-4 py-1.5 text-[13px]">
              <span className="text-[var(--r-muted)]">{what}</span>
              <kbd className="whitespace-nowrap rounded-md border border-[var(--r-border)] bg-[var(--r-panel-hi)] px-2 py-0.5 font-mono text-[11px] text-[var(--r-text)]">
                {keys}
              </kbd>
            </div>
          ))}
        </div>
        <div className="mt-4 flex justify-end">
          <button type="button" className="r-chip" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  )
}

function AboutDialog({ onClose }: { onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-[90] grid place-items-center bg-black/55 p-4"
      role="dialog"
      aria-label="About the reader"
      onClick={onClose}
    >
      <div
        className="w-[min(92vw,440px)] rounded-2xl border border-[var(--r-border)] bg-[var(--r-panel)] p-5 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <p className="font-display text-base font-bold">About this reader</p>
        <div className="mt-3 space-y-2.5 text-[13px] leading-relaxed text-[var(--r-muted)]">
          <p>
            Write directly on the blank question paper, mark it up, then flip to the solved sheet —
            your ink stays exactly where you left it on both.
          </p>
          <p>
            Every mark is vector ink (not pixels), so it stays crisp at any zoom. The lasso circles
            marks into a live selection you can move, duplicate or erase in one gesture. Work is
            saved automatically on this device: the <strong className="text-[var(--r-text)]">last 3 annotated papers</strong> keep
            their progress, older ink is removed to make room. Nothing ever leaves your browser.
          </p>
          <p>
            Answers come from the official mark scheme — this reader is for practice, not for
            replacing the papers themselves.
          </p>
        </div>
        <div className="mt-4 flex justify-end">
          <button type="button" className="r-chip" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  )
}
