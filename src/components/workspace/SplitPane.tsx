'use client'

/*
 * SplitPane — the second half of the side-by-side view.
 *
 * The reader splits into pane A — the practice pane, the scroll host with
 * the ink surface and the page navigator — and this reference pane. Any
 * two of the blank paper, the solved paper and the official mark scheme
 * can be read together: pane A's pills pick its document, the strip on
 * top of this pane picks this one. Each pane scrolls independently, so
 * nothing one side does ever disturbs the other.
 *
 * This is reference material, not a canvas: no ink lives here. Switching
 * the side document follows the same place-keeping rules as the main
 * mode switch — solved and blank are the same pages and share one
 * position, the mark scheme keeps its own, and the first look at the
 * mark scheme lands on the page the reader was already on.
 *
 * The pane is always continuous (its page count belongs to whichever
 * document it shows). Zoom follows the reader's shared zoom steps, and a
 * reflow keeps the current page in view.
 */

import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Loader2, X } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'
import { type DocEntry, PageSlot } from './PageSlot'

interface SplitPaneProps {
  paper: Paper
  primary: DocEntry
  blank: DocEntry | null
  msDoc: DocEntry | null
  /** Shared zoom multiplier — the reader's zoom steps drive both panes. */
  zoom: number
  /** Which document this pane shows. */
  view: ViewerMode
  onViewChange: (view: ViewerMode) => void
  /** Where the pane was scrolled the last time it was open. */
  initialScroll: number
  /** Reports scrollTop while the pane scrolls; the parent persists it. */
  onScrollPos: (top: number) => void
  onClose: () => void
  /** Share the row's remaining space equally instead of taking half of it. */
  flexFill?: boolean
  /** Freeze the pane's committed width — used while the assistant's divider
   *  is dragged, so the side document keeps its exact pixels and reflows
   *  once, on release, instead of re-rasterising through the gesture. */
  layoutSuspended?: boolean
}

/** One remembered reading position: page + depth into that page. */
interface Place {
  page: number
  frac: number
}

export function SplitPane({
  paper,
  primary,
  blank,
  msDoc,
  zoom,
  view,
  onViewChange,
  initialScroll,
  onScrollPos,
  onClose,
  flexFill = false,
  layoutSuspended = false,
}: SplitPaneProps) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const [width, setWidth] = useState(0)

  const activeDoc = view === 'ms' ? msDoc : primary
  const numPages = activeDoc?.numPages ?? 0
  const ratio = activeDoc?.ratio ?? 842 / 595
  const renderWidth = Math.round(width * zoom)

  // Live position — page under the 35% reading line plus the depth into
  // that page — tracked on every scroll so it is current whenever a
  // document switch needs it. Per-document memory: solved and blank are
  // the same pages, so one entry serves both; the mark scheme keeps its
  // own.
  const livePosRef = useRef<Place>({ page: 1, frac: 0 })
  const viewPosRef = useRef<{ qp: Place | null; ms: Place | null }>({ qp: null, ms: null })
  const pendingRestoreRef = useRef<Place | null>(null)

  // Track the available width so pages fit the pane exactly (padding read
  // from the computed style, like the main pane). While the layout is
  // suspended (the assistant's divider drag) the measured width is kept
  // but not committed; re-running the effect on release commits it and the
  // side document reflows once.
  useEffect(() => {
    const host = scrollRef.current
    if (!host) return
    let lastWidth = Number.NaN
    const measure = () => {
      const cs = window.getComputedStyle(host)
      const padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight)
      const nextWidth = Math.max(0, host.clientWidth - padX)
      if (Math.abs(nextWidth - lastWidth) < 0.5) return
      lastWidth = nextWidth
      if (layoutSuspended) return
      setWidth(nextWidth)
    }
    measure()
    const ro = new ResizeObserver(measure)
    ro.observe(host)
    return () => ro.disconnect()
  }, [layoutSuspended])

  // Switching the side document never resets to page one. Solved↔blank are
  // the same pages in the same slots, so their switch touches nothing.
  // Entering or leaving the mark scheme restores the remembered place;
  // the first visit carries the current page across, clamped to the mark
  // scheme's own length.
  const viewRef = useRef(view)
  useLayoutEffect(() => {
    if (viewRef.current === view) return
    const from = viewRef.current
    viewRef.current = view
    const captured = { ...livePosRef.current }
    if (from === 'ms') viewPosRef.current.ms = captured
    else viewPosRef.current.qp = captured
    if (from !== 'ms' && view !== 'ms') return
    pendingRestoreRef.current = (view === 'ms' ? viewPosRef.current.ms : viewPosRef.current.qp) ?? captured
  }, [view])

  // Land the restore once the target document's slots are committed (the
  // mark scheme may still be loading when the switch happens). Gated on a
  // measured width too: slot heights only exist once renderWidth > 0, and
  // a scroll set before then is clamped away to nothing.
  useLayoutEffect(() => {
    const target = pendingRestoreRef.current
    if (!target || numPages <= 0 || renderWidth <= 0) return
    pendingRestoreRef.current = null
    const page = Math.min(numPages, Math.max(1, target.page))
    livePosRef.current = { page, frac: target.frac }
    const host = scrollRef.current
    const el = host?.querySelector<HTMLElement>(`[data-page="${page}"]`)
    if (host && el) {
      const mark = el.offsetTop + target.frac * el.offsetHeight
      host.scrollTop = Math.max(0, mark - host.clientHeight * 0.35)
    }
  }, [view, numPages, renderWidth])

  // Track the side's reading position (for place-keeping) and report the
  // scroll offset so the parent can put the pane back where it was next
  // time it opens.
  useEffect(() => {
    const host = scrollRef.current
    if (!host || numPages <= 0) return
    // Page slots are stable between scroll events. Cache once per document
    // and binary-search the page at the reading line instead of querying and
    // scanning the whole page list on every animation frame.
    const pages = Array.from(host.querySelectorAll<HTMLElement>('[data-page]'))
    let raf = 0
    const onScroll = () => {
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        const mark = host.scrollTop + host.clientHeight * 0.35
        let low = 0
        let high = pages.length - 1
        let index = 0
        while (low <= high) {
          const mid = (low + high) >> 1
          if (pages[mid].offsetTop <= mark) {
            index = mid
            low = mid + 1
          } else {
            high = mid - 1
          }
        }
        const el = pages[index]
        const current = el ? Number(el.dataset.page) || 1 : 1
        const top = el?.offsetTop ?? 0
        const height = el?.offsetHeight ?? 0
        const frac = height > 0 ? Math.min(1, Math.max(0, (mark - top) / height)) : 0
        livePosRef.current = { page: current, frac }
        onScrollPos(host.scrollTop)
      })
    }
    host.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      host.removeEventListener('scroll', onScroll)
      cancelAnimationFrame(raf)
    }
  }, [onScrollPos, view, numPages])

  // Restore where the pane was scrolled the last time it was open —
  // once, and only after its pages have real geometry (a scroll set
  // before the width is measured is clamped away to the top).
  const appliedInitialRef = useRef(false)
  useLayoutEffect(() => {
    if (appliedInitialRef.current || renderWidth <= 0) return
    appliedInitialRef.current = true
    const host = scrollRef.current
    if (host && initialScroll > 0) host.scrollTop = initialScroll
  }, [numPages, initialScroll, renderWidth])

  // A zoom step reflows the pane; keep the current page in view (the
  // main pane keeps the exact reading line — this one anchors the page).
  const lastWidthRef = useRef(0)
  useLayoutEffect(() => {
    if (!appliedInitialRef.current) {
      lastWidthRef.current = renderWidth
      return
    }
    const prev = lastWidthRef.current
    lastWidthRef.current = renderWidth
    if (prev === 0 || renderWidth === 0 || prev === renderWidth) return
    const host = scrollRef.current
    const el = host?.querySelector<HTMLElement>(`[data-page="${livePosRef.current.page}"]`)
    if (host && el) host.scrollTop = Math.max(0, el.offsetTop)
  }, [renderWidth, numPages])

  const sideDocLabel =
    view === 'ms' ? 'Mark scheme' : view === 'blank' ? 'Blank paper' : 'Solved paper'

  return (
    <div
      className={`relative flex min-h-0 min-w-0 ${flexFill ? 'flex-1 basis-0' : 'w-1/2 flex-none'} flex-col border-l border-[var(--r-border)] bg-[var(--r-bg)]`
      }
      aria-label={`Side document: ${sideDocLabel}`}
    >
      {/* strip — the side's own document pills and the split exit. Its height
          mirrors the practice pane's alignment strip, so both panes' pages
          start at the same height. */}
      <div className="flex h-[52px] shrink-0 items-center gap-2 border-b border-[var(--r-border)] bg-[var(--r-chrome-2)] px-3">
        <span
          className="flex shrink-0 items-center rounded-full border border-[var(--r-border)] bg-[var(--r-panel)]/55 p-[3px]"
          role="group"
          aria-label="Choose the side document"
        >
          <SidePill
            active={view === 'blank'}
            disabled={!blank}
            onClick={() => onViewChange('blank')}
            label="Blank"
          />
          <SidePill active={view === 'solved'} onClick={() => onViewChange('solved')} label="Solved" />
          {paper.ms && (
            <SidePill active={view === 'ms'} disabled={!msDoc} onClick={() => onViewChange('ms')} label="MS" />
          )}
        </span>
        <span className="min-w-0 flex-1 truncate font-mono text-[11px] tracking-[0.035em] text-[var(--r-faint)]" aria-hidden="true">
          {sideDocLabel}
        </span>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close the side-by-side view"
          title="Close the side-by-side view"
          className="r-ibtn !h-8 !w-8 !min-w-8 !shrink-0 !rounded-full !px-0"
        >
          <X size={15} aria-hidden="true" />
        </button>
      </div>

      {/* pages — reference material, no ink layer, always continuous */}
      <div ref={scrollRef} className="scroll-thin min-h-0 min-w-0 flex-1 overflow-auto px-4 py-6">
        {numPages > 0 ? (
          <div className="relative mx-auto w-fit min-w-full">
            {Array.from({ length: numPages }, (_, i) => i + 1).map((n) => (
              <PageSlot
                key={n}
                pageNumber={n}
                primary={primary}
                blank={blank}
                ms={msDoc}
                renderWidth={renderWidth}
                ratio={ratio}
                mode={view}
              />
            ))}
          </div>
        ) : (
          <div className="grid h-full place-items-center">
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="h-7 w-7 animate-spin text-[var(--r-muted)]" aria-hidden="true" />
              <p className="font-mono text-xs tracking-wide text-[var(--r-muted)]">Opening side document…</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function SidePill({
  active,
  onClick,
  label,
  disabled = false,
}: {
  active: boolean
  onClick: () => void
  label: string
  disabled?: boolean
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-pressed={active}
      className={`inline-flex items-center rounded-full px-2.5 py-1.5 font-display text-[10.5px] font-semibold uppercase tracking-wide transition-all ${
        disabled
          ? 'cursor-not-allowed text-[var(--r-faint)]'
          : active
            ? 'bg-[var(--r-accent)] text-[var(--r-accent-ink)] shadow-sm'
            : 'text-[var(--r-muted)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]'
      }`}
    >
      {label}
    </button>
  )
}
