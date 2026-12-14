'use client'

/*
 * In-document search: extracts each page's text through pdf.js (lazily,
 * cached), matches a case-insensitive query and lists the pages with a
 * snippet. Clicking a result jumps the reader to that page and keeps the
 * panel open; Enter / Shift+Enter cycle to the next / previous page with
 * hits without leaving the keyboard.
 *
 * Robustness rules:
 * - scans are run-id guarded, so a query typed mid-scan can never commit
 *   stale results;
 * - every page is counted even after the snippet cap (80 snippets, 3 per
 *   page) — the footer always reports the true total;
 * - a page that fails to yield text is skipped, never fatal;
 * - the panel reports scan progress and copes with a document that has
 *   not finished loading yet.
 */

import { useEffect, useLayoutEffect, useMemo, useRef, useState, type RefObject } from 'react'
import { Loader2, Search, X } from 'lucide-react'
import type { PDFDocumentProxy } from 'pdfjs-dist'

interface ReaderSearchProps {
  open: boolean
  onClose: () => void
  doc: PDFDocumentProxy | null
  numPages: number
  /** The page the reader is on, so Enter can cycle relative to it. */
  currentPage: number
  /** Called with the 1-based page number of a picked result. */
  onJump: (page: number) => void
  anchorRef: RefObject<HTMLButtonElement | null>
}

interface Hit {
  page: number
  snippet: string
}

const MAX_HITS = 80
const MAX_PER_PAGE = 3

/** Bolds every occurrence of the query inside a snippet. */
function Hi({ text, query }: { text: string; query: string }) {
  if (!query.trim()) return <>{text}</>
  let re: RegExp
  try {
    re = new RegExp(`(${query.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi')
  } catch {
    return <>{text}</>
  }
  const parts = text.split(re)
  return (
    <>
      {parts.map((part, i) =>
        part.toLowerCase() === query.trim().toLowerCase() ? (
          <mark key={i} className="r-hl">{part}</mark>
        ) : (
          <span key={i}>{part}</span>
        ),
      )}
    </>
  )
}

export function ReaderSearch({ open, onClose, doc, numPages, currentPage, onJump, anchorRef }: ReaderSearchProps) {
  const panelRef = useRef<HTMLDivElement>(null)
  const [position, setPosition] = useState<{ top: number; left: number } | null>(null)
  const [query, setQuery] = useState('')
  const [hits, setHits] = useState<Hit[] | null>(null)
  const [totals, setTotals] = useState<{ matches: number; pages: number; capped: boolean } | null>(null)
  const [scanning, setScanning] = useState(false)
  const [progress, setProgress] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)
  const runIdRef = useRef(0)

  useLayoutEffect(() => {
    if (!open) return
    const placePanel = () => {
      const anchor = anchorRef.current
      const panel = panelRef.current
      if (!anchor || !panel) return
      if (window.innerWidth <= 640) {
        setPosition((current) => current === null ? current : null)
        return
      }
      const a = anchor.getBoundingClientRect()
      const p = panel.getBoundingClientRect()
      const margin = 12, gap = 10
      const left = Math.max(margin, Math.min(a.right - p.width, window.innerWidth - p.width - margin))
      const below = a.bottom + gap
      const top = below + p.height <= window.innerHeight - margin ? below : Math.max(margin, a.top - p.height - gap)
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
  }, [open, anchorRef])

  // Fresh open: focus the field so typing can start immediately. Results
  // are handled by the scan effect below — it re-runs on `open` and either
  // clears stale results or starts a new scan.
  useEffect(() => {
    if (!open) return
    const id = requestAnimationFrame(() => inputRef.current?.focus())
    return () => cancelAnimationFrame(id)
  }, [open])

  // Escape closes. (The reader shell also listens for Escape to close its
  // panels — this is the belt to its braces for the pre-ready state.)
  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.stopPropagation()
        onClose()
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [open, onClose])

  const normalized = useMemo(() => query.trim().toLowerCase(), [query])

  useEffect(() => {
    // Invalidate any in-flight scan immediately when the query, document or
    // visibility changes, including the short-query and closed-panel paths.
    const runId = ++runIdRef.current
    if (!open) return
    if (normalized.length < 2 || !doc || numPages === 0) {
      // Drop stale results on the next frame — resetting state inside the
      // effect body itself would cascade renders (and trips the lint rule).
      const id = requestAnimationFrame(() => {
        setHits(null)
        setTotals(null)
        setScanning(false)
        setProgress(0)
      })
      return () => {
        cancelAnimationFrame(id)
        if (runIdRef.current === runId) runIdRef.current++
      }
    }
    // Debounce, then flip to scanning inside the timer callback: the old
    // results stay on screen until the new scan actually begins.
    const timer = setTimeout(() => {
      setScanning(true)
      setProgress(0)
      void (async () => {
        const found: Hit[] = []
        let matches = 0
        let pagesWith = 0
        try {
          for (let p = 1; p <= numPages; p++) {
            if (runId !== runIdRef.current) return
            const page = await doc.getPage(p)
            if (runId !== runIdRef.current) return
            const content = await page.getTextContent()
            if (runId !== runIdRef.current) return
            const text = content.items
              .map((it) => ('str' in it ? (it as { str: string }).str : ''))
              .join(' ')
              .replace(/\s+/g, ' ')
            const hay = text.toLowerCase()
            let at = hay.indexOf(normalized)
            let onPage = 0
            while (at >= 0) {
              onPage++
              if (found.length < MAX_HITS && onPage <= MAX_PER_PAGE) {
                const from = Math.max(0, at - 36)
                const to = Math.min(text.length, at + normalized.length + 36)
                found.push({
                  page: p,
                  snippet: `${from > 0 ? '… ' : ''}${text.slice(from, to)}${to < text.length ? ' …' : ''}`,
                })
              }
              at = hay.indexOf(normalized, at + normalized.length)
            }
            matches += onPage
            if (onPage > 0) pagesWith++
            if (runId !== runIdRef.current) return
            if (p === 1 || p === numPages || p % 3 === 0) setProgress(p)
          }
        } catch {
          /* a page failing to yield text must not kill the scan */
        }
        if (runId === runIdRef.current) {
          setHits(found)
          setTotals({ matches, pages: pagesWith, capped: matches > found.length })
          setScanning(false)
        }
      })()
    }, 220)
    return () => {
      clearTimeout(timer)
      if (runIdRef.current === runId) runIdRef.current++
    }
  }, [normalized, open, doc, numPages])

  // Enter / Shift+Enter: cycle to the next (or previous) page carrying
  // hits, relative to the page the reader is on. The panel stays open.
  const cycleHits = (dir: 1 | -1) => {
    if (!hits || hits.length === 0) return
    const pages = [...new Set(hits.map((h) => h.page))].sort((a, b) => a - b)
    if (pages.length === 0) return
    let target: number
    if (dir === 1) {
      target = pages.find((p) => p > currentPage) ?? pages[0]
    } else {
      const before = pages.filter((p) => p < currentPage)
      target = before.length > 0 ? before[before.length - 1] : pages[pages.length - 1]
    }
    onJump(target)
  }

  // Follow the reader as it moves: keep the current page's hits visible.
  useEffect(() => {
    if (!open) return
    const row = panelRef.current?.querySelector<HTMLElement>(`[data-page="${currentPage}"]`)
    row?.scrollIntoView({ block: 'nearest' })
  }, [open, currentPage, hits])

  if (!open) return null

  return (
    <div
      ref={panelRef}
      style={position ? { top: position.top, left: position.left } : undefined}
      className="fixed z-[160] flex max-h-[min(62dvh,520px)] w-[min(88vw,360px)] flex-col overflow-hidden rounded-2xl border border-[var(--r-border-hi)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-[0_22px_64px_rgba(0,0,0,.34)] max-sm:left-1/2 max-sm:right-auto max-sm:top-auto max-sm:bottom-3 max-sm:w-[min(94vw,420px)] max-sm:-translate-x-1/2"
      role="dialog"
      aria-label="Search in document"
    >
      <div className="flex items-center gap-2 border-b border-[var(--r-border)] px-3 py-2">
        <Search size={16} className="shrink-0 text-[var(--r-faint)]" />
        <input
          ref={inputRef}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              cycleHits(e.shiftKey ? -1 : 1)
            }
          }}
          placeholder="Search in document…"
          className="min-w-0 flex-1 bg-transparent text-[13px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
          aria-label="Search query"
          autoComplete="off"
          spellCheck={false}
        />
        <button
          type="button"
          onClick={onClose}
          className="r-ibtn !h-7 !min-w-7 !px-0.5"
          aria-label="Close search"
        >
          <X size={15} />
        </button>
      </div>
      <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
        {!doc && (
          <p className="px-4 py-4 text-[12px] leading-relaxed text-[var(--r-muted)]">
            The document is still loading — results appear once the paper is ready.
          </p>
        )}
        {doc && scanning && (
          <p className="flex items-center gap-2 px-4 py-4 font-mono text-[11px] text-[var(--r-muted)]">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            Scanning page {Math.max(progress, 1)} of {numPages}…
          </p>
        )}
        {doc && !scanning && hits !== null && hits.length === 0 && (
          <p className="px-4 py-4 text-[12px] text-[var(--r-muted)]">
            No matches{normalized.length < 2 ? ' — type at least two characters' : ''}.
          </p>
        )}
        {!scanning &&
          hits?.map((h, i) => (
            <button
              key={`${h.page}-${i}`}
              type="button"
              data-page={h.page}
              onClick={() => onJump(h.page)}
              className="block w-full border-b border-[var(--r-border)] px-4 py-2.5 text-left transition-colors hover:bg-[var(--r-panel-hi)]"
              style={
                h.page === currentPage
                  ? { background: 'var(--r-panel-hi)', boxShadow: 'inset 3px 0 0 var(--r-accent)' }
                  : undefined
              }
            >
              <span className="mb-0.5 inline-block rounded bg-[var(--r-accent)] px-1.5 py-0.5 font-mono text-[10px] font-bold text-[var(--r-accent-ink)]">
                p. {h.page}
              </span>
              <span className="block truncate text-[12px] leading-snug text-[var(--r-muted)]">
                <Hi text={h.snippet} query={normalized} />
              </span>
            </button>
          ))}
      </div>
      <div className="flex shrink-0 items-center justify-between gap-2 border-t border-[var(--r-border)] px-3 py-1.5">
        <p className="font-mono text-[10px] tracking-wide text-[var(--r-faint)]" role="status">
          {scanning
            ? 'SCANNING…'
            : totals && totals.matches > 0
              ? `${totals.matches} ${totals.matches === 1 ? 'MATCH' : 'MATCHES'} · ${totals.pages} ${totals.pages === 1 ? 'PAGE' : 'PAGES'}${totals.capped ? ' · FIRST 80 SHOWN' : ''}`
              : totals
                ? 'NO MATCHES'
                : 'TYPE TO SEARCH'}
        </p>
        <p className="hidden shrink-0 items-center gap-1 font-mono text-[9px] text-[var(--r-faint)] sm:flex">
          <kbd className="rounded border border-[var(--r-border)] px-1">↵</kbd> next
          <kbd className="rounded border border-[var(--r-border)] px-1">⇧↵</kbd> prev
        </p>
      </div>
    </div>
  )
}
