'use client'

/*
 * The reader's settings drawer — the gear in the top bar. Rebuilt on the
 * same r-tool-drawer design system as the tool drawers, so every panel in
 * the reader looks, moves and closes alike:
 *
 *   View        theme · page layout
 *   Zoom        slider, −/+ steppers, fit/default presets
 *   Writing     input mode: finger + stylus, or stylus only
 *   Gestures    pinch & wheel zoom on the paper
 *   Help        keyboard map · about
 *
 * Robustness: the panel anchors under the gear and re-anchors on resize and
 * scroll, clamped to the viewport (a bottom sheet on phones, via the shared
 * CSS). It closes on Escape and on any pointer press outside it — the gear
 * itself keeps its toggle behavior. It is portaled to <body> beside the
 * annotation dock: inside .paper-reader (a z-90 stacking context) any fixed
 * panel would always paint UNDER the dock's body-level z-110, so the panel
 * lives at body level above the dock and carries the --r-* theme variables
 * with it, exactly like the dock does. Zoom is FIXED at the responsive
 * default until the user changes it here, then persists across papers and
 * sessions.
 */

import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type RefObject } from 'react'
import { createPortal } from 'react-dom'
import {
  FileStack,
  Hand,
  Info,
  Keyboard,
  Maximize2,
  Minus,
  Plus,
  SlidersHorizontal,
  X,
} from 'lucide-react'
import type { ReaderPrefs } from '@/lib/annotate/types'
import { FIT_ZOOM_INDEX, ZOOM_STEPS, defaultZoomIndex } from '@/lib/annotate/types'

export type SettingsPanel = 'drawer' | 'shortcuts' | 'about' | null

/** The variables the portaled panels need from the .paper-reader scope. */
const THEME_VARS = [
  '--r-chrome',
  '--r-chrome-2',
  '--r-panel',
  '--r-panel-hi',
  '--r-border',
  '--r-border-hi',
  '--r-text',
  '--r-muted',
  '--r-faint',
  '--r-accent',
  '--r-accent-ink',
] as const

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
  const [portalRoot, setPortalRoot] = useState<Element | null>(null)
  const [themeVars, setThemeVars] = useState<CSSProperties>({})
  const [themeName, setThemeName] = useState<ReaderPrefs['theme']>('strata')

  // Portal target follows full screen: in fullscreen the dock portals into
  // the fullscreen element, so every other floating surface must too.
  useEffect(() => {
    const resolve = () => setPortalRoot(document.fullscreenElement ?? document.body)
    resolve()
    document.addEventListener('fullscreenchange', resolve)
    return () => document.removeEventListener('fullscreenchange', resolve)
  }, [])

  // Portaling leaves the .paper-reader scope that defines the --r-* theme
  // variables — mirror them onto the panel before paint, and follow theme flips live.
  useLayoutEffect(() => {
    const reader = anchorRef.current?.closest('.paper-reader')
    if (!reader) return
    let lastSignature = ''
    const sync = () => {
      const selectedTheme = (reader.getAttribute('data-rtheme') || 'strata') as ReaderPrefs['theme']
      const computed = window.getComputedStyle(reader)
      const next: CSSProperties = {
        colorScheme: selectedTheme === 'strata' ? 'light' : 'dark',
      }
      let signature = selectedTheme
      for (const name of THEME_VARS) {
        const value = computed.getPropertyValue(name).trim()
        ;(next as Record<string, string>)[name] = value
        signature += `\\0${value}`
      }
      // Framer Motion updates the reader's inline style on every animation
      // frame. Theme variables only change when data-rtheme changes, so never
      // turn unrelated motion frames into React state updates.
      if (signature === lastSignature) return
      lastSignature = signature
      setThemeName((current) => current === selectedTheme ? current : selectedTheme)
      setThemeVars((current) => {
        const currentVars = current as Record<string, string>
        const nextVars = next as Record<string, string>
        for (const name of THEME_VARS) {
          if (currentVars[name] !== nextVars[name]) return next
        }
        return current
      })
    }
    sync()
    const observer = new MutationObserver(sync)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme'] })
    return () => observer.disconnect()
  }, [anchorRef])

  // Robust dismissal: Escape or any pointer press outside the panel closes
  // it. The anchor (gear) is excluded so its click stays a clean toggle, and
  // the shortcuts/about dialogs return here on Escape instead of closing.
  // (For Escape the reader shell's capture ladder also watches panels; this
  // listener is the safety net when the panel is used outside that ladder.)
  useEffect(() => {
    if (panel === 'shortcuts' || panel === 'about') {
      const onKey = (e: KeyboardEvent) => {
        if (e.key === 'Escape') {
          e.preventDefault()
          e.stopImmediatePropagation()
          setPanel('drawer')
        }
      }
      document.addEventListener('keydown', onKey, true)
      return () => document.removeEventListener('keydown', onKey, true)
    }
    if (panel !== 'drawer') return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        // Stop the event here: closing the panel re-renders the reader, which
        // re-binds PdfViewer's own capture ladder AFTER this listener. Without
        // stopping, that re-bound ladder is skipped for this very event and
        // the shell's Escape handler closes the whole reader instead.
        e.preventDefault()
        e.stopImmediatePropagation()
        setPanel(null)
      }
    }
    const onPointerDown = (e: PointerEvent) => {
      const t = e.target as Node | null
      if (!t) return
      if (panelRef.current?.contains(t)) return
      if (anchorRef.current?.contains(t)) return
      setPanel(null)
    }
    document.addEventListener('keydown', onKey, true)
    document.addEventListener('pointerdown', onPointerDown, true)
    return () => {
      document.removeEventListener('keydown', onKey, true)
      document.removeEventListener('pointerdown', onPointerDown, true)
    }
  }, [panel, setPanel, anchorRef])

  useLayoutEffect(() => {
    // Position is only meaningful in drawer mode; when another panel is open the
    // component renders null and placePanel re-measures on reopen.
    if (panel !== 'drawer') return
    const placePanel = () => {
      const anchor = anchorRef.current
      const panelNode = panelRef.current
      if (!anchor || !panelNode) return
      if (window.innerWidth <= 640) {
        setPosition((current) => current === null ? current : null)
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
      setPosition((current) =>
        current && Math.abs(current.top - top) < 0.5 && Math.abs(current.left - left) < 0.5
          ? current
          : { top, left },
      )
    }
    let frame = 0
    const schedulePosition = () => {
      if (frame) return
      frame = requestAnimationFrame(() => {
        frame = 0
        placePanel()
      })
    }
    placePanel()
    schedulePosition()
    window.addEventListener('resize', schedulePosition)
    window.addEventListener('scroll', schedulePosition, true)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', schedulePosition)
      window.removeEventListener('scroll', schedulePosition, true)
    }
  }, [panel, anchorRef])

  if (panel === 'shortcuts') {
    return <ShortcutsDialog onClose={() => setPanel('drawer')} themeStyle={themeVars} themeName={themeName} portalRoot={portalRoot} />
  }
  if (panel === 'about') {
    return <AboutDialog onClose={() => setPanel('drawer')} themeStyle={themeVars} themeName={themeName} portalRoot={portalRoot} />
  }
  if (panel !== 'drawer') return null

  const zoomIndex = Math.min(ZOOM_STEPS.length - 1, Math.max(0, prefs.zoomIndex))
  const zoomPct = Math.round(ZOOM_STEPS[zoomIndex] * 100)
  const setZoom = (i: number) => setPrefs({ zoomIndex: Math.min(ZOOM_STEPS.length - 1, Math.max(0, i)) })

  const panelEl = (
    <div
      ref={panelRef}
      className="r-tool-drawer"
      data-rtheme={themeName}
      style={{ ...themeVars, width: Math.min(352, window.innerWidth - 24), ...(position ? { top: position.top, left: position.left } : {}) }}
      role="dialog"
      aria-label="Reader settings"
    >
      <div className="r-tool-drawer__header">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)] text-[var(--r-muted)]">
            <SlidersHorizontal size={14} aria-hidden="true" />
          </span>
          <div className="min-w-0">
            <p className="truncate text-[14px] font-semibold tracking-[-0.02em]">Settings</p>
            <p className="mt-0.5 truncate text-[11px] text-[var(--r-muted)]">Saved on this device</p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => setPanel(null)}
          aria-label="Close settings"
          title="Close"
          className="grid h-8 w-8 shrink-0 place-items-center rounded-full text-[var(--r-muted)] transition hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--r-accent)]"
        >
          <X size={16} aria-hidden="true" />
        </button>
      </div>

      <div className="r-tool-drawer__body">
        {/* -------------------------------------------------------- view */}
        <p className="r-sec">Theme</p>
        <div className="r-theme-grid" role="radiogroup" aria-label="Reader themes">
          {([
            { value: 'dune', label: 'Dune', note: 'Warm mineral', colors: ['#201c17', '#3d352b', '#d9c49a'] },
            { value: 'strata', label: 'Strata', note: 'Porcelain / graphite', colors: ['#f5f6f7', '#e1e4e7', '#68737d'] },
            { value: 'plum', label: 'Plum', note: 'Aubergine / pewter', colors: ['#211a25', '#403344', '#c5a9c8'] },
            { value: 'nocturne', label: 'Nocturne', note: 'Ink / silver', colors: ['#14171b', '#2b3239', '#c5ccd1'] },
          ] as const).map((item) => (
            <button key={item.value} type="button" role="radio" aria-checked={prefs.theme === item.value} onClick={() => setPrefs({ theme: item.value })} className="r-theme-option" data-active={prefs.theme === item.value ? 'true' : 'false'}>
              <span className="r-theme-swatch" aria-hidden="true">{item.colors.map((color, index) => <i key={index} style={{ background: color }} />)}</span>
              <span className="r-theme-copy"><span>{item.label}</span><small>{item.note}</small></span>
              {prefs.theme === item.value && <span className="r-theme-check" aria-hidden="true">✓</span>}
            </button>
          ))}
        </div>

        <div className="flex gap-1 rounded-lg border border-[var(--r-border)] p-0.5" role="radiogroup" aria-label="Page layout">
          {([
            { value: 'single', label: 'Single page', icon: <FileStack size={14} aria-hidden="true" /> },
            { value: 'continuous', label: 'Continuous', icon: <Maximize2 size={14} aria-hidden="true" /> },
          ] as const).map((item) => (
            <button
              key={item.value}
              type="button"
              role="radio"
              aria-checked={prefs.pageDisplay === item.value}
              onClick={() => setPrefs({ pageDisplay: item.value })}
              className="r-tab"
              data-active={prefs.pageDisplay === item.value ? 'true' : 'false'}
            >
              {item.icon}
              {item.label}
            </button>
          ))}
        </div>

        {/* -------------------------------------------------------- zoom */}
        <p className="r-sec">Zoom</p>
        <div className="flex items-center gap-2">
          <button type="button" className="r-chip !min-h-9 !w-9 !px-0" onClick={() => setZoom(zoomIndex - 1)} disabled={zoomIndex === 0} aria-label="Zoom out">
            <Minus size={15} aria-hidden="true" />
          </button>
          <input
            type="range"
            min={0}
            max={ZOOM_STEPS.length - 1}
            step={1}
            value={zoomIndex}
            onChange={(e) => setZoom(Number(e.target.value))}
            aria-label="Zoom level"
            aria-valuetext={`${zoomPct} percent`}
            className="r-zoom-slider min-w-0 flex-1"
          />
          <button type="button" className="r-chip !min-h-9 !w-9 !px-0" onClick={() => setZoom(zoomIndex + 1)} disabled={zoomIndex === ZOOM_STEPS.length - 1} aria-label="Zoom in">
            <Plus size={15} aria-hidden="true" />
          </button>
          <span className="w-[52px] text-right font-mono text-[12px] tabular-nums text-[var(--r-muted)]">{zoomPct}%</span>
        </div>
        <div className="mt-2 flex gap-2">
          <button type="button" className="r-chip flex-1" data-active={zoomIndex === FIT_ZOOM_INDEX ? 'true' : 'false'} onClick={() => setZoom(FIT_ZOOM_INDEX)}>
            Fit width
          </button>
          <button
            type="button"
            className="r-chip flex-1"
            data-active={zoomIndex === defaultZoomIndex() ? 'true' : 'false'}
            onClick={() => setZoom(defaultZoomIndex())}
          >
            Default
          </button>
        </div>

        {/* ----------------------------------------------------- writing */}
        <p className="r-sec">Writing input</p>
        <div className="flex gap-1 rounded-lg border border-[var(--r-border)] p-0.5" role="radiogroup" aria-label="Drawing input">
          <button
            type="button"
            role="radio"
            aria-checked={inputMode === 'any'}
            onClick={() => onInputMode('any')}
            className="r-tab"
            data-active={inputMode === 'any' ? 'true' : 'false'}
          >
            <Hand size={14} aria-hidden="true" />
            Finger + stylus
          </button>
          <button
            type="button"
            role="radio"
            aria-checked={inputMode === 'stylus'}
            onClick={() => onInputMode('stylus')}
            className="r-tab"
            data-active={inputMode === 'stylus' ? 'true' : 'false'}
          >
            Stylus only
          </button>
        </div>
        <p className="mt-1.5 px-1 text-[10.5px] leading-relaxed text-[var(--r-faint)]">
          {inputMode === 'stylus'
            ? 'Only the pen draws. Fingers scroll the paper and palms never ink.'
            : 'Finger, stylus and mouse all draw; two fingers pan and pinch.'}
        </p>

        {/* ---------------------------------------------------- gestures */}
        <p className="r-sec">Gestures</p>
        <button
          type="button"
          className="r-mode-card w-full"
          data-active={prefs.zoomGestures ? 'true' : 'false'}
          aria-pressed={prefs.zoomGestures}
          onClick={() => setPrefs({ zoomGestures: !prefs.zoomGestures })}
        >
          <Maximize2 size={17} aria-hidden="true" />
          <span className="min-w-0 flex-1">
            <span className="block text-[12px] font-semibold text-[var(--r-text)]">Pinch &amp; wheel zoom</span>
            <span className="mt-0.5 block text-[10px] leading-relaxed">Zoom directly on the paper</span>
          </span>
          <span className="relative h-5 w-9 shrink-0 rounded-full transition" style={{ background: prefs.zoomGestures ? 'var(--r-accent)' : 'var(--r-panel-hi)', border: '1px solid var(--r-border-hi)' }}>
            <span className="absolute top-0.5 h-3.5 w-3.5 rounded-full transition-all" style={{ left: prefs.zoomGestures ? '18px' : '3px', background: prefs.zoomGestures ? 'var(--r-accent-ink)' : 'var(--r-muted)' }} />
          </span>
        </button>

        {/* -------------------------------------------------------- help */}
        <p className="r-sec">Help</p>
        <div className="overflow-hidden rounded-xl border border-[var(--r-border)]">
          <button type="button" onClick={() => setPanel('shortcuts')} className="flex w-full items-center justify-between px-3 py-2.5 text-left text-[12px] font-semibold text-[var(--r-text)] transition hover:bg-[var(--r-panel-hi)]">
            <span className="flex items-center gap-2.5"><Keyboard size={15} className="text-[var(--r-muted)]" aria-hidden="true" />Keyboard shortcuts</span>
            <span className="text-[var(--r-faint)]">›</span>
          </button>
          <div className="h-px bg-[var(--r-border)]" />
          <button type="button" onClick={() => setPanel('about')} className="flex w-full items-center justify-between px-3 py-2.5 text-left text-[12px] font-semibold text-[var(--r-text)] transition hover:bg-[var(--r-panel-hi)]">
            <span className="flex items-center gap-2.5"><Info size={15} className="text-[var(--r-muted)]" aria-hidden="true" />About this reader</span>
            <span className="text-[var(--r-faint)]">›</span>
          </button>
        </div>
      </div>
    </div>
  )

  return portalRoot ? createPortal(panelEl, portalRoot) : null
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
  ['G', 'Hand — pan the paper'],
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

/**
 * Help dialogs portal to <body> above every floating surface (dock z-110,
 * panels z-120) so the modal backdrop really covers the workspace. Their
 * cards carry the synced theme variables for the same reason.
 */
function DialogShell({
  label,
  title,
  onClose,
  themeStyle,
  themeName,
  portalRoot,
  children,
}: {
  label: string
  title: string
  onClose: () => void
  themeStyle: CSSProperties
  themeName: ReaderPrefs['theme']
  portalRoot: Element | null
  children: React.ReactNode
}) {
  const dialog = (
    <div
      className="fixed inset-0 z-[130] grid place-items-center bg-black/55 p-4"
      role="dialog"
      aria-label={label}
      onClick={onClose}
    >
      <div
        className="r-dialog-card w-[min(92vw,460px)] rounded-2xl border border-[var(--r-border)] bg-[var(--r-panel)] p-5 text-[var(--r-text)] shadow-2xl"
        data-rtheme={themeName}
        style={themeStyle}
        onClick={(e) => e.stopPropagation()}
      >
        <p className="font-display text-base font-bold">{title}</p>
        {children}
        <div className="mt-4 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="inline-flex min-h-9 items-center justify-center rounded-lg border border-[var(--r-border)] bg-[var(--r-panel)] px-4 text-[12px] font-semibold text-[var(--r-muted)] transition hover:border-[var(--r-border-hi)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  )
  return portalRoot ? createPortal(dialog, portalRoot) : null
}

function ShortcutsDialog({ onClose, themeStyle, themeName, portalRoot }: { onClose: () => void; themeStyle: CSSProperties; themeName: ReaderPrefs['theme']; portalRoot: Element | null }) {
  return (
    <DialogShell label="Keyboard shortcuts" title="Keyboard shortcuts" onClose={onClose} themeStyle={themeStyle} themeName={themeName} portalRoot={portalRoot}>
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
    </DialogShell>
  )
}

function AboutDialog({ onClose, themeStyle, themeName, portalRoot }: { onClose: () => void; themeStyle: CSSProperties; themeName: ReaderPrefs['theme']; portalRoot: Element | null }) {
  return (
    <DialogShell label="About the reader" title="About this reader" onClose={onClose} themeStyle={themeStyle} themeName={themeName} portalRoot={portalRoot}>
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
    </DialogShell>
  )
}
