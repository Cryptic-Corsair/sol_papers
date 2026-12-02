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

import { useLayoutEffect, useRef, useState, type RefObject } from 'react'
import type { ReaderPrefs } from '@/lib/annotate/types'
import { FIT_ZOOM_INDEX, ZOOM_STEPS, defaultZoomIndex } from '@/lib/annotate/types'
import {
  FileStack,
  Hand,
  Info,
  Keyboard,
  Maximize2,
  Minus,
  Monitor,
  Moon,
  Plus,
  Sun,
  X,
} from 'lucide-react'

export type SettingsPanel = 'drawer' | 'shortcuts' | 'about' | null

interface ReaderSettingsProps {
  prefs: ReaderPrefs
  setPrefs: (patch: Partial<ReaderPrefs>) => void
  /** The annotation input mode lives with the ink prefs — passed through. */
  inputMode: 'any' | 'stylus'
  onInputMode: (m: 'any' | 'stylus') => void
  panel: SettingsPanel
  setPanel: (p: SettingsPanel) => void
  anchorRef: RefObject<HTMLButtonElement | null>
}

export function ReaderSettings({ prefs, setPrefs, inputMode, onInputMode, panel, setPanel, anchorRef }: ReaderSettingsProps) {
  const panelRef = useRef<HTMLDivElement>(null)
  const [position, setPosition] = useState<{ top: number; left: number } | null>(null)

  useLayoutEffect(() => {
    // Position is only meaningful in drawer mode; when another panel is open the
    // component renders null and placePanel re-measures on reopen.
    if (panel !== 'drawer') return
    const placePanel = () => {
      const anchor = anchorRef.current
      const panelNode = panelRef.current
      if (!anchor || !panelNode) return
      if (window.innerWidth <= 640) {
        setPosition(null)
        return
      }
      const anchorRect = anchor.getBoundingClientRect()
      const panelRect = panelNode.getBoundingClientRect()
      const margin = 12
      const gap = 10
      const left = Math.max(margin, Math.min(anchorRect.right - panelRect.width, window.innerWidth - panelRect.width - margin))
      const below = anchorRect.bottom + gap
      const top = below + panelRect.height <= window.innerHeight - margin
        ? below
        : Math.max(margin, anchorRect.top - panelRect.height - gap)
      setPosition({ top, left })
    }
    placePanel()
    const frame = requestAnimationFrame(placePanel)
    window.addEventListener('resize', placePanel)
    window.addEventListener('scroll', placePanel, true)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', placePanel)
      window.removeEventListener('scroll', placePanel, true)
    }
  }, [panel, anchorRef])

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
      ref={panelRef}
      className="fixed z-[160] w-[min(360px,calc(100vw-24px))] overflow-hidden rounded-[22px] border border-[var(--r-border-hi)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-[0_22px_64px_rgba(0,0,0,0.34),0_4px_14px_rgba(0,0,0,0.18)] max-sm:left-1/2 max-sm:right-auto max-sm:top-auto max-sm:bottom-3 max-sm:w-[min(94vw,420px)] max-sm:-translate-x-1/2"
      style={position ? { top: position.top, left: position.left } : undefined}
      role="dialog"
      aria-label="Reader settings"
    >
      <div className="flex items-center justify-between border-b border-[var(--r-border)] px-4 py-3.5">
        <div>
          <p className="text-[14px] font-semibold tracking-[-0.02em]">Reader settings</p>
          <p className="mt-0.5 text-[11px] text-[var(--r-muted)]">Adjust your reading workspace</p>
        </div>
        <button type="button" onClick={() => setPanel(null)} className="grid h-8 w-8 place-items-center rounded-full text-[var(--r-muted)] transition hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]" aria-label="Close settings">
          <X size={16} />
        </button>
      </div>

      <div className="max-h-[min(72dvh,620px)] space-y-4 overflow-y-auto p-3.5">
        <section>
          <div className="mb-2 flex items-center justify-between px-1">
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--r-muted)]">Appearance</p>
            <span className="text-[11px] text-[var(--r-faint)]">Theme</span>
          </div>
          <div className="grid grid-cols-3 gap-1 rounded-2xl border border-[var(--r-border)] bg-[var(--r-chrome-2)] p-1">
            {([
              { value: 'light', label: 'Light', icon: <Sun size={15} /> },
              { value: 'dark', label: 'Dark', icon: <Moon size={15} /> },
              { value: 'system', label: 'System', icon: <Monitor size={15} /> },
            ] as const).map((item) => (
              <button key={item.value} type="button" onClick={() => setPrefs({ theme: item.value })} aria-pressed={prefs.theme === item.value}
                className="flex min-w-0 flex-col items-center gap-1.5 rounded-xl px-2 py-2.5 text-[11px] font-medium transition"
                style={prefs.theme === item.value ? { background: 'var(--r-panel-hi)', color: 'var(--r-text)', boxShadow: '0 1px 4px rgba(0,0,0,.12)' } : { color: 'var(--r-muted)' }}>
                {item.icon}<span>{item.label}</span>
              </button>
            ))}
          </div>
        </section>

        <section>
          <div className="mb-2 flex items-center justify-between px-1">
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--r-muted)]">Page layout</p>
            <span className="text-[11px] text-[var(--r-faint)]">Display</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {([
              { value: 'single', label: 'Single page', hint: 'One page at a time', icon: <FileStack size={17} /> },
              { value: 'continuous', label: 'Continuous', hint: 'Scroll through pages', icon: <Maximize2 size={17} /> },
            ] as const).map((item) => (
              <button key={item.value} type="button" onClick={() => setPrefs({ pageDisplay: item.value })} aria-pressed={prefs.pageDisplay === item.value}
                className="flex items-start gap-2.5 rounded-2xl border px-3 py-3 text-left transition"
                style={prefs.pageDisplay === item.value ? { borderColor: 'var(--r-border-hi)', background: 'var(--r-panel-hi)' } : { borderColor: 'var(--r-border)', background: 'transparent' }}>
                <span className="mt-0.5 text-[var(--r-muted)]">{item.icon}</span>
                <span className="min-w-0"><span className="block text-[12px] font-semibold">{item.label}</span><span className="mt-0.5 block text-[10px] leading-relaxed text-[var(--r-muted)]">{item.hint}</span></span>
              </button>
            ))}
          </div>
        </section>

        <section className="rounded-2xl border border-[var(--r-border)] bg-[var(--r-chrome-2)] p-3.5">
          <div className="flex items-center justify-between">
            <div><p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--r-muted)]">Zoom</p><p className="mt-1 text-[25px] font-semibold leading-none tracking-[-0.05em] tabular-nums">{zoomPct}<span className="ml-0.5 text-[13px] font-medium text-[var(--r-muted)]">%</span></p></div>
            <div className="flex items-center gap-1">
              <button type="button" className="grid h-8 w-8 place-items-center rounded-full text-[var(--r-muted)] transition hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] disabled:opacity-30" onClick={() => setZoom(zoomIndex - 1)} disabled={zoomIndex === 0} aria-label="Zoom out"><Minus size={15} /></button>
              <button type="button" className="grid h-8 w-8 place-items-center rounded-full text-[var(--r-muted)] transition hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] disabled:opacity-30" onClick={() => setZoom(zoomIndex + 1)} disabled={zoomIndex === ZOOM_STEPS.length - 1} aria-label="Zoom in"><Plus size={15} /></button>
            </div>
          </div>
          <input type="range" min={0} max={ZOOM_STEPS.length - 1} step={1} value={zoomIndex} onChange={(e) => setZoom(Number(e.target.value))} aria-label="Zoom level" aria-valuetext={`${zoomPct} percent`} className="r-zoom-slider mt-3 w-full" />
          <div className="mt-2 flex items-center justify-between gap-2">
            <button type="button" className="rounded-full border border-[var(--r-border)] px-3 py-1.5 text-[10px] font-medium text-[var(--r-muted)] transition hover:text-[var(--r-text)]" onClick={() => setZoom(FIT_ZOOM_INDEX)} data-active={zoomIndex === FIT_ZOOM_INDEX ? 'true' : 'false'}>Fit width</button>
            <button type="button" className="rounded-full border border-[var(--r-border)] px-3 py-1.5 text-[10px] font-medium text-[var(--r-muted)] transition hover:text-[var(--r-text)]" onClick={() => setZoom(defaultZoomIndex())} data-active={zoomIndex === defaultZoomIndex() ? 'true' : 'false'}>Default</button>
            <span className="ml-auto text-[10px] tabular-nums text-[var(--r-faint)]">{Math.round(ZOOM_STEPS[0] * 100)}–{Math.round(ZOOM_STEPS[ZOOM_STEPS.length - 1] * 100)}%</span>
          </div>
        </section>

        <section>
          <p className="mb-2 px-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--r-muted)]">Input & gestures</p>
          <button type="button" onClick={() => onInputMode(inputMode === 'any' ? 'stylus' : 'any')} className="flex w-full items-center justify-between rounded-2xl border border-[var(--r-border)] px-3 py-3 text-left transition hover:bg-[var(--r-panel-hi)]">
            <span className="flex items-center gap-2.5"><Hand size={17} className="text-[var(--r-muted)]" /><span><span className="block text-[12px] font-semibold">Drawing input</span><span className="mt-0.5 block text-[10px] text-[var(--r-muted)]">{inputMode === 'any' ? 'Finger + stylus' : 'Stylus only · fingers scroll'}</span></span></span>
            <span className="rounded-full border border-[var(--r-border)] px-2.5 py-1 text-[10px] font-semibold text-[var(--r-muted)]">{inputMode === 'any' ? 'All touch' : 'Stylus'}</span>
          </button>
          <button type="button" onClick={() => setPrefs({ zoomGestures: !prefs.zoomGestures })} className="mt-2 flex w-full items-center justify-between rounded-2xl border border-[var(--r-border)] px-3 py-3 text-left transition hover:bg-[var(--r-panel-hi)]">
            <span className="flex items-center gap-2.5"><Maximize2 size={17} className="text-[var(--r-muted)]" /><span><span className="block text-[12px] font-semibold">Pinch & wheel zoom</span><span className="mt-0.5 block text-[10px] text-[var(--r-muted)]">Zoom directly on the paper</span></span></span>
            <span className="relative h-5 w-9 rounded-full transition" style={{ background: prefs.zoomGestures ? 'var(--r-accent)' : 'var(--r-panel-hi)', border: '1px solid var(--r-border-hi)' }}><span className="absolute top-0.5 h-3.5 w-3.5 rounded-full transition-all" style={{ left: prefs.zoomGestures ? '18px' : '3px', background: prefs.zoomGestures ? 'var(--r-accent-ink)' : 'var(--r-muted)' }} /></span>
          </button>
          <p className="mt-2 px-1 text-[10px] leading-relaxed text-[var(--r-faint)]">In stylus-only mode, fingers scroll and palms never ink. Your annotations are saved on this device.</p>
        </section>

        <section>
          <p className="mb-2 px-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--r-muted)]">Help</p>
          <div className="overflow-hidden rounded-2xl border border-[var(--r-border)]">
            <button type="button" onClick={() => setPanel('shortcuts')} className="flex w-full items-center justify-between px-3.5 py-3 text-left text-[12px] font-medium transition hover:bg-[var(--r-panel-hi)]"><span className="flex items-center gap-2.5"><Keyboard size={16} className="text-[var(--r-muted)]" />Keyboard shortcuts</span><span className="text-[var(--r-faint)]">›</span></button>
            <div className="h-px bg-[var(--r-border)]" />
            <button type="button" onClick={() => setPanel('about')} className="flex w-full items-center justify-between px-3.5 py-3 text-left text-[12px] font-medium transition hover:bg-[var(--r-panel-hi)]"><span className="flex items-center gap-2.5"><Info size={16} className="text-[var(--r-muted)]" />About this reader</span><span className="text-[var(--r-faint)]">›</span></button>
          </div>
        </section>
      </div>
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
