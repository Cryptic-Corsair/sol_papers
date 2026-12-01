'use client'

/*
 * The reader's two permanent rows — the entire fixed chrome:
 *
 *   Row 1   [▤ library]  WPH12/01 · January 2021                    [⛶ full screen]
 *   Row 2   [Blank | Solved]  [✎ Annotate]              [search] [gear settings]
 *
 * Row 1 holds what belongs to the document as a whole; Row 2 holds the
 * practice controls. Zoom lives in Settings (precise configuration), page
 * navigation lives in the floating pill over the paper — both rows stay
 * clean no matter what.
 *
 * Annotate gates the tool rows: clicking it reveals pen 1, pen 2, eraser
 * and lasso (ReaderToolbar), so the reading environment starts spacious.
 */

import { useState } from 'react'
import { Loader2 } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'
import {
  IconClose,
  IconContract,
  IconExpand,
  IconGear,
  IconLibrary,
  IconNib,
  IconSearch,
} from './icons'

interface ReaderTopBarProps {
  paper: Paper
  mode: ViewerMode
  blankReady: boolean
  onModeChange: (m: ViewerMode) => void
  annotating: boolean
  onAnnotatingChange: (v: boolean) => void
  focus: boolean
  onToggleFocus: () => void
  searchOpen: boolean
  onSearchToggle: () => void
  settingsOpen: boolean
  onSettingsToggle: () => void
  onOpenLibrary: () => void
}

export function ReaderTopBar({
  paper,
  mode,
  blankReady,
  onModeChange,
  annotating,
  onAnnotatingChange,
  focus,
  onToggleFocus,
  searchOpen,
  onSearchToggle,
  settingsOpen,
  onSettingsToggle,
  onOpenLibrary,
}: ReaderTopBarProps) {
  return (
    <div className="shrink-0">
      {/* row 1 — the document */}
      <div className="flex h-[52px] items-center gap-1.5 border-b border-[var(--r-border)] bg-[var(--r-chrome)] pl-2 pr-2 sm:gap-2 sm:pl-3 sm:pr-3">
        <button
          type="button"
          onClick={onOpenLibrary}
          aria-label="Open the paper library"
          aria-haspopup="dialog"
          title="Paper library"
          className="r-ibtn shrink-0"
        >
          <IconLibrary size={20} />
        </button>
        <p className="min-w-0 flex-1 truncate font-display text-[13.5px] font-semibold tracking-tight text-[var(--r-text)] sm:text-[15px]">
          {paper.code}
          <span className="font-normal text-[var(--r-muted)]"> · {paper.session}</span>
        </p>
        <button
          type="button"
          onClick={onToggleFocus}
          aria-pressed={focus}
          aria-label={focus ? 'Leave full screen' : 'Enter full screen'}
          title={focus ? 'Leave full screen (F)' : 'Full screen (F)'}
          className="r-ibtn shrink-0"
          data-active={focus ? 'true' : 'false'}
        >
          {focus ? <IconContract size={20} /> : <IconExpand size={20} />}
        </button>
      </div>

      {/* row 2 — the practice controls */}
      <div className="flex h-[48px] items-center gap-2 border-b border-[var(--r-border)] bg-[var(--r-chrome)] pl-2.5 pr-2 sm:pl-3.5 sm:pr-3">
        <span
          className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] bg-[var(--r-panel-hi)] p-0.5"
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
          className="r-ibtn !h-[36px] !rounded-full !px-3 text-[12.5px] font-semibold"
          data-active={annotating ? 'true' : 'false'}
        >
          <IconNib size={17} />
          <span className="hidden sm:inline">{annotating ? 'Annotating' : 'Annotate'}</span>
        </button>

        <span className="flex-1" aria-hidden="true" />

        <button
          type="button"
          onClick={onSearchToggle}
          aria-pressed={searchOpen}
          aria-label="Search in document"
          title="Search (Ctrl/Cmd+F)"
          className="r-ibtn shrink-0"
          data-active={searchOpen ? 'true' : 'false'}
        >
          <IconSearch size={19} />
        </button>
        <button
          type="button"
          onClick={onSettingsToggle}
          aria-pressed={settingsOpen}
          aria-haspopup="dialog"
          aria-label="Reader settings"
          title="Settings"
          className="r-ibtn shrink-0"
          data-active={settingsOpen ? 'true' : 'false'}
        >
          <IconGear size={19} />
        </button>
      </div>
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
      className={`inline-flex items-center rounded-full px-2.5 py-1.5 text-[10.5px] font-semibold uppercase tracking-wide transition-all sm:px-3.5 sm:text-[11px] ${
        disabled
          ? 'cursor-not-allowed text-[var(--r-faint)]'
          : active
            ? 'bg-[var(--r-accent)] text-[var(--r-accent-ink)] shadow-sm'
            : 'text-[var(--r-muted)] hover:text-[var(--r-text)]'
      }`}
    >
      {label}
      {loading && <Loader2 className="ml-1.5 h-3 w-3 animate-spin" aria-hidden="true" />}
    </button>
  )
}

/** Kept for the library sidebar footer (an explicit way out of the reader). */
export function ReaderCloseButton({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label="Close the reader"
      title="Close (Esc)"
      className="r-ibtn"
    >
      <IconClose size={19} />
    </button>
  )
}
