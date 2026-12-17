'use client'

/*
 * Row 1 — the document bar, restored to the original reader design:
 *
 *   [library]   WPH11/01 · October 2023 · Paper 1        [ full screen ] [ exit ]
 *
 * Roomy and quiet, exactly like the original preview shell: the paper's
 * identity on the left in large display type, and on the right two
 * circular outline buttons — full screen, and the exit that closes the
 * reader and returns to the archive. Icons are lucide, the original
 * voice of this reader.
 */

import { Library, Maximize2, Minimize2, Search, Settings, X } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import type { RefObject } from 'react'

/** A restrained compass-star glyph for the paper's AI assistant. */
function StudyStar({ size = 19 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M12 1.7 14.15 9.85 22.3 12 14.15 14.15 12 22.3 9.85 14.15 1.7 12 9.85 9.85 12 1.7Z M12 10.9a1.1 1.1 0 1 0 0 2.2a1.1 1.1 0 1 0 0-2.2Z"
        fill="currentColor"
        fillRule="evenodd"
      />
    </svg>
  )
}

/** "WPH11/01" → 1, so the title can read `WPH11/01 · October 2023 · Paper 1`. */
function paperNumber(code: string): number | null {
  const tail = code.split('/')[1]
  if (!tail) return null
  const n = Number.parseInt(tail, 10)
  return Number.isNaN(n) ? null : n
}

interface ReaderTopBarProps {
  paper: Paper
  focus: boolean
  onToggleFocus: () => void
  onClose: () => void
  onOpenLibrary: () => void
  searchOpen: boolean
  onSearchToggle: () => void
  settingsOpen: boolean
  onSettingsToggle: () => void
  settingsButtonRef: RefObject<HTMLButtonElement | null>
  searchButtonRef: RefObject<HTMLButtonElement | null>
  assistantOpen: boolean
  onAssistantToggle: () => void
  assistantButtonRef: RefObject<HTMLButtonElement | null>
}

export function ReaderTopBar({
  paper,
  focus,
  onToggleFocus,
  onClose,
  onOpenLibrary,
  searchOpen,
  onSearchToggle,
  settingsOpen,
  onSettingsToggle,
  settingsButtonRef,
  searchButtonRef,
  assistantOpen,
  onAssistantToggle,
  assistantButtonRef,
}: ReaderTopBarProps) {
  const n = paperNumber(paper.code)
  return (
    <div className="r-topbar flex shrink-0 items-center justify-between gap-3 border-b border-[var(--r-border)] bg-[var(--r-chrome)] px-3 py-3 sm:gap-4 sm:px-6 sm:py-4">
      <div className="flex min-w-0 items-center gap-2.5 sm:gap-3.5">
        <button
          type="button"
          onClick={onOpenLibrary}
          aria-label="Open the paper library"
          aria-haspopup="dialog"
          title="Paper library"
          className="r-cbtn shrink-0"
        >
          <Library size={19} aria-hidden="true" />
        </button>
        <p className="r-topbar__title min-w-0 truncate font-display text-[16px] font-semibold tracking-tight text-[var(--r-text)] sm:text-[19px]">
          {paper.code}
          <span aria-hidden="true"> · </span>
          {paper.session}
          {n !== null && (
            <>
              <span aria-hidden="true"> · </span>Paper {n}
            </>
          )}
        </p>
      </div>

      <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
        <button
          ref={searchButtonRef}
          type="button"
          onClick={onSearchToggle}
          aria-pressed={searchOpen}
          aria-label="Search in document"
          title="Search (Ctrl/Cmd+F)"
          className="r-cbtn shrink-0"
          data-active={searchOpen ? 'true' : 'false'}
        >
          <Search size={18} aria-hidden="true" />
        </button>
        <button
          ref={assistantButtonRef}
          type="button"
          onClick={onAssistantToggle}
          aria-pressed={assistantOpen}
          aria-haspopup="dialog"
          aria-label="Ask the AI tutor about this paper"
          title="Ask the AI tutor about this paper"
          className="r-cbtn r-cbtn--assistant shrink-0"
          data-active={assistantOpen ? 'true' : 'false'}
        >
          <StudyStar size={20} />
        </button>
        <button
          ref={settingsButtonRef}
          type="button"
          onClick={onSettingsToggle}
          aria-pressed={settingsOpen}
          aria-haspopup="dialog"
          aria-label="Reader settings"
          title="Settings"
          className="r-cbtn shrink-0"
          data-active={settingsOpen ? 'true' : 'false'}
        >
          <Settings size={18} aria-hidden="true" />
        </button>
        <span className="mx-1 h-7 w-px bg-[var(--r-border)]" aria-hidden="true" />
        <button
          type="button"
          onClick={onToggleFocus}
          aria-pressed={focus}
          aria-label={focus ? 'Leave full screen' : 'Enter full screen'}
          title={focus ? 'Leave full screen (F)' : 'Full screen (F)'}
          className="r-cbtn shrink-0"
          data-active={focus ? 'true' : 'false'}
        >
          {focus ? (
            <Minimize2 size={18} aria-hidden="true" />
          ) : (
            <Maximize2 size={18} aria-hidden="true" />
          )}
        </button>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close the reader"
          title="Close (Esc)"
          className="r-cbtn shrink-0"
        >
          <X size={19} aria-hidden="true" />
        </button>
      </div>
    </div>
  )
}
