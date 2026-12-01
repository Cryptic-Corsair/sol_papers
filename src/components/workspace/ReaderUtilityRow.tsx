'use client'

/*
 * The utility row — the reader's less important buttons, one reveal away.
 * It slides open under the top row when the arrow is tapped and keeps the
 * main environment spacious: search, print, theme, full screen, page
 * display, shortcuts and settings live here, never in the way of reading
 * or annotating.
 */

import { Info, Keyboard, Loader2, Maximize2, Minimize2, Monitor, Moon, MoveVertical, Printer, Search, Settings2, Sun } from 'lucide-react'
import type { ReaderPrefs } from '@/lib/annotate/types'
import type { SettingsPanel } from './ReaderSettings'

const ICON = { strokeWidth: 1.75 } as const

interface ReaderUtilityRowProps {
  prefs: ReaderPrefs
  onPrefs: (patch: Partial<ReaderPrefs>) => void
  onOpenSearch: () => void
  onPrint: () => void
  printBusy: boolean
  focus: boolean
  onToggleFocus: () => void
  settingsPanel: SettingsPanel
  onSettings: (p: SettingsPanel) => void
}

export function ReaderUtilityRow({
  prefs,
  onPrefs,
  onOpenSearch,
  onPrint,
  printBusy,
  focus,
  onToggleFocus,
  settingsPanel,
  onSettings,
}: ReaderUtilityRowProps) {
  const themeLabel = prefs.theme === 'system' ? 'System' : prefs.theme === 'light' ? 'Light' : 'Dark'
  const ThemeIcon = prefs.theme === 'light' ? Sun : prefs.theme === 'system' ? Monitor : Moon

  return (
    <div className="flex shrink-0 items-center gap-1.5 border-b border-[var(--r-border)] bg-[var(--r-chrome)] px-3 py-1.5 sm:gap-2 sm:px-4">
      <span className="font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--r-faint)]">
        Utilities
      </span>
      <span className="r-divider mx-1" aria-hidden="true" />

      <UButton onClick={onOpenSearch} label="Search in document" title="Search (Ctrl/Cmd+F)">
        <Search className="h-4 w-4" {...ICON} aria-hidden="true" />
      </UButton>
      <UButton onClick={onPrint} disabled={printBusy} label="Print this paper" title="Print">
        {printBusy ? (
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        ) : (
          <Printer className="h-4 w-4" {...ICON} aria-hidden="true" />
        )}
      </UButton>
      <UButton
        onClick={() => {
          const order: Array<ReaderPrefs['theme']> = ['dark', 'light', 'system']
          onPrefs({ theme: order[(order.indexOf(prefs.theme) + 1) % order.length] })
        }}
        label={`Theme: ${themeLabel}`}
        title="Cycle theme (dark, light, system)"
      >
        <ThemeIcon className="h-4 w-4" {...ICON} aria-hidden="true" />
        <span className="hidden text-[12px] font-medium lg:inline">{themeLabel}</span>
      </UButton>
      <UButton
        onClick={onToggleFocus}
        label={focus ? 'Leave full screen' : 'Full screen practice mode'}
        title={focus ? 'Leave full screen (F)' : 'Full screen (F)'}
      >
        {focus ? (
          <Minimize2 className="h-4 w-4" {...ICON} aria-hidden="true" />
        ) : (
          <Maximize2 className="h-4 w-4" {...ICON} aria-hidden="true" />
        )}
      </UButton>
      <UButton
        onClick={() => onPrefs({ pageDisplay: prefs.pageDisplay === 'single' ? 'continuous' : 'single' })}
        label={prefs.pageDisplay === 'single' ? 'Single page' : 'Continuous'}
        title="One page at a time, or all pages in one scroll"
      >
        <MoveVertical className="h-4 w-4" {...ICON} aria-hidden="true" />
        <span className="hidden text-[12px] font-medium lg:inline">
          {prefs.pageDisplay === 'single' ? 'Single page' : 'Continuous'}
        </span>
      </UButton>

      <span className="flex-1" aria-hidden="true" />

      <UButton
        onClick={() => onSettings(settingsPanel === 'shortcuts' ? null : 'shortcuts')}
        active={settingsPanel === 'shortcuts'}
        label="Keyboard shortcuts"
        title="Keyboard shortcuts"
      >
        <Keyboard className="h-4 w-4" {...ICON} aria-hidden="true" />
      </UButton>
      <UButton onClick={() => onSettings('about')} label="About this reader" title="About">
        <Info className="h-4 w-4" {...ICON} aria-hidden="true" />
      </UButton>
      <UButton
        onClick={() => onSettings(settingsPanel === 'drawer' ? null : 'drawer')}
        active={settingsPanel === 'drawer'}
        label="Reader settings"
        title="Settings"
      >
        <Settings2 className="h-4 w-4" {...ICON} aria-hidden="true" />
      </UButton>
    </div>
  )
}

function UButton({
  children,
  onClick,
  label,
  title,
  disabled = false,
  active = false,
}: {
  children: React.ReactNode
  onClick: () => void
  label: string
  title: string
  disabled?: boolean
  active?: boolean
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      title={title}
      aria-pressed={active}
      data-active={active ? 'true' : 'false'}
      className="r-btn !min-w-0 !px-2.5"
    >
      {children}
    </button>
  )
}
