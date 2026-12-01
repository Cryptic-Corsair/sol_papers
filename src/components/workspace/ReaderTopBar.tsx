'use client'

/*
 * The reader's top row — everything that belongs to the document as a
 * whole, one spacious line:
 *
 *   [☰ library] [WPH11/01 · October 2023] [Blank | Solved]   ……   [‹ 3/24 ›] [zoom] [⌄ more] [✎ Annotate] [✕]
 *
 * - The menu icon opens the library sidebar (every paper across units).
 * - Page navigation and zoom moved up here from the old tool rail.
 * - The chevron reveals the utility row (search, print, theme, full
 *   screen, page display, shortcuts, settings) — the less important
 *   buttons stay out of the way until asked for.
 * - Annotate gates the tool rail: the reading environment starts clean,
 *   ink tools appear only when asked.
 *
 * Zoom is fixed at fit width until the user deliberately picks a level in
 * the zoom menu; pinch and wheel gestures additionally wait for the
 * "zoom gestures" switch inside the same menu.
 */

import { useEffect, useRef, useState } from 'react'
import { Check, ChevronDown, ChevronUp, Loader2, Menu, PencilLine, X } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'

/** Zoom steps (relative to fit width) and the default (fit = 100%). */
export const ZOOM_STEPS = [0.55, 0.7, 0.85, 1, 1.2, 1.45, 1.75, 2.1, 2.5]
export const DEFAULT_ZOOM_INDEX = 3

interface ReaderTopBarProps {
  paper: Paper
  mode: ViewerMode
  blankReady: boolean
  onModeChange: (m: ViewerMode) => void
  annotating: boolean
  onAnnotatingChange: (v: boolean) => void
  currentPage: number
  numPages: number
  onStepPage: (delta: number) => void
  onCommitJump: (page: number) => void
  zoomIndex: number
  zoomGestures: boolean
  onZoomIndex: (i: number) => void
  onZoomGestures: (v: boolean) => void
  utilityOpen: boolean
  onUtilityToggle: () => void
  onOpenLibrary: () => void
  onClose: () => void
}

const ICON = { strokeWidth: 1.75 } as const

export function ReaderTopBar({
  paper,
  mode,
  blankReady,
  onModeChange,
  annotating,
  onAnnotatingChange,
  currentPage,
  numPages,
  onStepPage,
  onCommitJump,
  zoomIndex,
  zoomGestures,
  onZoomIndex,
  onZoomGestures,
  utilityOpen,
  onUtilityToggle,
  onOpenLibrary,
  onClose,
}: ReaderTopBarProps) {
  const [jumping, setJumping] = useState(false)
  const [jumpValue, setJumpValue] = useState('')
  const [zoomOpen, setZoomOpen] = useState(false)
  const zoomRef = useRef<HTMLDivElement>(null)

  // Clicking anywhere outside the zoom menu closes it; Escape closes it
  // first (capture phase beats the viewer's panel ladder).
  useEffect(() => {
    if (!zoomOpen) return
    const onDown = (e: PointerEvent) => {
      if (zoomRef.current && !zoomRef.current.contains(e.target as Node)) setZoomOpen(false)
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault()
        e.stopImmediatePropagation()
        setZoomOpen(false)
      }
    }
    document.addEventListener('pointerdown', onDown, true)
    document.addEventListener('keydown', onKey, true)
    return () => {
      document.removeEventListener('pointerdown', onDown, true)
      document.removeEventListener('keydown', onKey, true)
    }
  }, [zoomOpen])

  return (
    <div className="flex h-[54px] shrink-0 items-center gap-1 border-b border-[var(--r-border)] bg-[var(--r-chrome)] pl-1.5 pr-1.5 sm:gap-3 sm:pl-3 sm:pr-4">
      {/* left: library + identity */}
      <button
        type="button"
        onClick={onOpenLibrary}
        aria-label="Open the paper library"
        title="Paper library"
        className="r-btn shrink-0 !min-w-0 !border-transparent !bg-transparent !px-1.5 sm:!px-2"
      >
        <Menu className="h-5 w-5" {...ICON} aria-hidden="true" />
      </button>
      <p className="min-w-0 flex-1 truncate font-display text-[13px] font-semibold tracking-tight text-[var(--r-text)] sm:flex-none sm:text-[15px]">
        <span className="hidden sm:inline">{paper.session} · </span>
        {paper.code}
      </p>

      {/* blank / solved */}
      <span
        className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] p-0.5"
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

      <span className="hidden flex-1 sm:block" aria-hidden="true" />

      {/* right: document controls */}
      <div className="flex shrink-0 items-center gap-0 sm:gap-1">
        {/* page navigator */}
        <span className="flex items-center" role="group" aria-label="Page navigation">
          <button
            type="button"
            onClick={() => onStepPage(-1)}
            disabled={currentPage <= 1}
            aria-label="Previous page"
            title="Previous page (←)"
            className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1 sm:!px-1.5"
          >
            <ChevronDown className="h-4 w-4 rotate-90" {...ICON} aria-hidden="true" />
          </button>
          {jumping ? (
            <input
              className="h-7 w-12 rounded-md border border-[var(--r-border-hi)] bg-transparent text-center font-mono text-xs text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
              value={jumpValue}
              inputMode="numeric"
              aria-label="Jump to page"
              placeholder={`1-${numPages}`}
              onChange={(e) => setJumpValue(e.target.value.replace(/[^0-9]/g, ''))}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  const n = Number.parseInt(jumpValue, 10)
                  setJumping(false)
                  if (!Number.isNaN(n)) onCommitJump(n)
                } else if (e.key === 'Escape') {
                  setJumping(false)
                }
              }}
              onBlur={() => {
                const n = Number.parseInt(jumpValue, 10)
                setJumping(false)
                if (!Number.isNaN(n)) onCommitJump(n)
              }}
              onFocus={(e) => e.currentTarget.select()}
              autoFocus
            />
          ) : (
            <button
              type="button"
              onClick={() => {
                setJumpValue(String(currentPage))
                setJumping(true)
              }}
              aria-label="Jump to page"
              title="Jump to page"
              className="min-w-[2.5rem] px-0.5 text-center font-mono text-[11px] tabular-nums text-[var(--r-muted)] transition hover:text-[var(--r-text)] sm:min-w-[3.4rem] sm:px-1 sm:text-xs"
            >
              {numPages > 0 ? `${currentPage} / ${numPages}` : '…'}
            </button>
          )}
          <button
            type="button"
            onClick={() => onStepPage(1)}
            disabled={numPages === 0 || currentPage >= numPages}
            aria-label="Next page"
            title="Next page (→)"
            className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1 sm:!px-1.5"
          >
            <ChevronDown className="h-4 w-4 -rotate-90" {...ICON} aria-hidden="true" />
          </button>
        </span>

        {/* zoom — fixed until deliberately changed in this menu */}
        <div ref={zoomRef} className="relative hidden md:block">
          <button
            type="button"
            onClick={() => setZoomOpen((v) => !v)}
            aria-label="Zoom level"
            aria-expanded={zoomOpen}
            title="Zoom — fixed at fit width until you change it here"
            className="r-btn !min-w-0 !border-transparent !bg-transparent w-[4.2rem] justify-center font-mono text-xs tabular-nums"
          >
            {Math.round(ZOOM_STEPS[zoomIndex] * 100)}%
          </button>
          {zoomOpen && (
            <div className="r-drawer !top-[calc(100%+10px)] right-0 w-[236px]" role="dialog" aria-label="Zoom menu">
              <p className="r-drawer-title">Zoom</p>
              <div className="max-h-[240px] overflow-y-auto scroll-thin">
                {ZOOM_STEPS.map((z, i) => (
                  <button
                    key={z}
                    type="button"
                    className="r-pop-item"
                    data-active={zoomIndex === i ? 'true' : 'false'}
                    onClick={() => {
                      onZoomIndex(i)
                      setZoomOpen(false)
                    }}
                  >
                    <span>{i === DEFAULT_ZOOM_INDEX ? `Fit width · ${Math.round(z * 100)}%` : `${Math.round(z * 100)}%`}</span>
                    {zoomIndex === i && <Check className="h-3.5 w-3.5" aria-hidden="true" />}
                  </button>
                ))}
              </div>
              <div className="mt-2 border-t border-[var(--r-border)] pt-2">
                <button
                  type="button"
                  className="r-row !min-h-[34px]"
                  onClick={() => onZoomGestures(!zoomGestures)}
                  title="Pinch, wheel and Ctrl+wheel zoom on the paper"
                >
                  <span className="text-[12.5px] font-medium">Pinch &amp; wheel zoom</span>
                  <span className="r-toggle" data-on={zoomGestures ? 'true' : 'false'} aria-hidden="true" />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* the arrow that reveals the utility row */}
        <button
          type="button"
          onClick={onUtilityToggle}
          aria-label={utilityOpen ? 'Hide the utility row' : 'Show the utility row'}
          aria-expanded={utilityOpen}
          title={utilityOpen ? 'Hide search, print, theme…' : 'Search, print, theme, full screen, settings…'}
          className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1 sm:!px-1.5"
          data-active={utilityOpen ? 'true' : 'false'}
        >
          {utilityOpen ? (
            <ChevronUp className="h-4.5 w-4.5" {...ICON} aria-hidden="true" />
          ) : (
            <ChevronDown className="h-4.5 w-4.5" {...ICON} aria-hidden="true" />
          )}
        </button>

        {/* annotate gate */}
        <button
          type="button"
          onClick={() => onAnnotatingChange(!annotating)}
          aria-pressed={annotating}
          aria-label={annotating ? 'Leave annotate mode' : 'Enter annotate mode'}
          title={annotating ? 'Leave annotate mode (A)' : 'Annotate this paper (A)'}
          className="r-btn !h-[34px] !rounded-full !px-2.5 text-[12.5px] font-semibold sm:!px-3.5"
          data-active={annotating ? 'true' : 'false'}
        >
          <PencilLine className="h-4 w-4" {...ICON} aria-hidden="true" />
          <span className="hidden sm:inline">{annotating ? 'Annotating' : 'Annotate'}</span>
        </button>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close the reader"
          title="Close (Esc)"
          className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1.5 sm:!px-2"
        >
          <X className="h-5 w-5" {...ICON} aria-hidden="true" />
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
      className={`inline-flex items-center rounded-full px-2 py-1.5 text-[10px] font-semibold uppercase tracking-wide transition-all sm:px-3 sm:text-[11px] ${
        disabled
          ? 'cursor-not-allowed text-[var(--r-faint)]'
          : active
            ? 'bg-[var(--r-accent)] text-[var(--r-accent-ink)] shadow-sm'
            : 'text-[var(--r-muted)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]'
      }`}
    >
      {label}
      {loading && <Loader2 className="ml-1.5 h-3 w-3 animate-spin" aria-hidden="true" />}
    </button>
  )
}
