'use client'

/*
 * The reader's settings drawer (the gear in the utility row): appearance
 * (theme, page display), behaviour (show answer) and other (shortcuts,
 * about) — mirroring the layout of desktop readers. Zoom lives in its own
 * menu off the top row's zoom chip.
 *
 * Also hosts the two dialogs it opens: the keyboard map and the "about ink"
 * note, so no third overlay layer is needed.
 */

import { ChevronRight, Info, Keyboard, Moon, MoveVertical, Sun } from 'lucide-react'
import type { ReaderPrefs } from '@/lib/annotate/types'

export type SettingsPanel = 'drawer' | 'shortcuts' | 'about' | null

interface ReaderSettingsProps {
  prefs: ReaderPrefs
  setPrefs: (patch: Partial<ReaderPrefs>) => void
  hasQp: boolean
  mode: 'solved' | 'blank'
  onModeChange: (m: 'solved' | 'blank') => void
  panel: SettingsPanel
  setPanel: (p: SettingsPanel) => void
}

export function ReaderSettings({
  prefs,
  setPrefs,
  hasQp,
  mode,
  onModeChange,
  panel,
  setPanel,
}: ReaderSettingsProps) {
  const cycleTheme = () => {
    const order: Array<ReaderPrefs['theme']> = ['dark', 'light', 'system']
    const next = order[(order.indexOf(prefs.theme) + 1) % order.length]
    setPrefs({ theme: next })
  }
  const themeLabel = prefs.theme === 'system' ? 'System' : prefs.theme === 'light' ? 'Light' : 'Dark'

  if (panel === 'shortcuts') return <ShortcutsDialog onClose={() => setPanel('drawer')} />
  if (panel === 'about') return <AboutDialog onClose={() => setPanel('drawer')} />
  if (panel !== 'drawer') return null

  return (
    <div
      className="r-drawer !top-[52px] right-2 w-[264px] max-sm:!fixed max-sm:!left-1/2 max-sm:!top-auto max-sm:!bottom-3 max-sm:!z-[80] max-sm:!max-h-[76dvh] max-sm:!overflow-y-auto max-sm:!w-[min(94vw,420px)] max-sm:!translate-x-0"
      role="dialog"
      aria-label="Reader settings"
    >
      <div className="mb-1 flex items-center justify-between px-1">
        <p className="font-display text-sm font-bold">Settings</p>
        <button
          type="button"
          onClick={() => setPanel(null)}
          className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1.5"
          aria-label="Close settings"
          title="Close"
        >
          <ChevronRight className="h-4 w-4 rotate-180" aria-hidden="true" />
        </button>
      </div>

      <p className="px-2 pb-1 pt-1 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Appearance
      </p>
      <button type="button" className="r-row" onClick={cycleTheme} title="Cycle theme">
        <span className="flex items-center gap-2.5">
          {prefs.theme === 'light' ? (
            <Sun className="h-4 w-4 text-[var(--r-muted)]" aria-hidden="true" />
          ) : (
            <Moon className="h-4 w-4 text-[var(--r-muted)]" aria-hidden="true" />
          )}
          Theme
        </span>
        <span className="flex items-center gap-1 text-[var(--r-muted)]">
          <span className="r-sub">{themeLabel}</span>
          <ChevronRight className="h-3.5 w-3.5 text-[var(--r-faint)]" aria-hidden="true" />
        </span>
      </button>

      <button
        type="button"
        className="r-row"
        onClick={() => setPrefs({ pageDisplay: prefs.pageDisplay === 'single' ? 'continuous' : 'single' })}
        title="One page at a time, or all pages in a scroll"
      >
        <span className="flex items-center gap-2.5">
          <MoveVertical className="h-4 w-4 text-[var(--r-muted)]" aria-hidden="true" />
          Page display
        </span>
        <span className="flex items-center gap-1 text-[var(--r-muted)]">
          <span className="r-sub">{prefs.pageDisplay === 'single' ? 'Single page' : 'Continuous'}</span>
          <ChevronRight className="h-3.5 w-3.5 text-[var(--r-faint)]" aria-hidden="true" />
        </span>
      </button>

      <p className="px-2 pb-1 pt-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Behaviour
      </p>
      <button
        type="button"
        className="r-row"
        onClick={() => onModeChange(mode === 'solved' ? 'blank' : 'solved')}
        disabled={!hasQp}
        title={hasQp ? 'Flip between your blank attempt and the worked solution' : 'This paper has no blank copy'}
      >
        Show answer
        <span className="r-toggle" data-on={mode === 'blank' ? 'false' : 'true'} aria-hidden="true" />
      </button>

      <p className="px-2 pb-1 pt-2 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
        Other
      </p>
      <button type="button" className="r-row" onClick={() => setPanel('shortcuts')}>
        <span className="flex items-center gap-2.5">
          <Keyboard className="h-4 w-4 text-[var(--r-muted)]" aria-hidden="true" />
          Shortcuts
        </span>
        <ChevronRight className="h-3.5 w-3.5 text-[var(--r-faint)]" aria-hidden="true" />
      </button>
      <button type="button" className="r-row" onClick={() => setPanel('about')}>
        <span className="flex items-center gap-2.5">
          <Info className="h-4 w-4 text-[var(--r-muted)]" aria-hidden="true" />
          About
        </span>
        <ChevronRight className="h-3.5 w-3.5 text-[var(--r-faint)]" aria-hidden="true" />
      </button>
    </div>
  )
}

/* ------------------------------------------------------------- shortcuts */

const SHORTCUTS: Array<[string, string]> = [
  ['A', 'Annotate on / off'],
  ['V', 'Select / lasso tool'],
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
  ['Double-click a tool', 'Its settings drawer'],
  ['Space + drag', 'Pan'],
  ['Right-drag', 'Erase'],
  ['Shift + shape drag', 'Snap the angle'],
  ['Ctrl+Z / Ctrl+Shift+Z', 'Undo / redo'],
  ['Ctrl+F', 'Search in document'],
  ['Del', 'Delete selection'],
  ['Esc', 'Clear selection · close drawer · leave annotate · close reader'],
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
            Every mark is vector ink (not pixels), so it stays crisp at any zoom. Work is saved
            automatically on this device: the <strong className="text-[var(--r-text)]">last 3 annotated papers</strong> keep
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
