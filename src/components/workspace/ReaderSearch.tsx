'use client'

/*
 * In-document search: extracts each page's text through pdf.js (lazily,
 * cached), matches a case-insensitive query and lists the pages with a
 * snippet. Clicking a result jumps the reader to that page.
 */

import { useEffect, useLayoutEffect, useMemo, useRef, useState, type RefObject } from 'react'
import { Loader2 } from 'lucide-react'
import type { PDFDocumentProxy } from 'pdfjs-dist'
import { Search, X } from 'lucide-react'

interface ReaderSearchProps {
  open: boolean
  onClose: () => void
  doc: PDFDocumentProxy | null
  numPages: number
  /** Called with the 1-based page number of a clicked result. */
  onJump: (page: number) => void
  anchorRef: RefObject<HTMLButtonElement | null>
}

interface Hit {
  page: number
  snippet: string
}

const MAX_HITS = 80

export function ReaderSearch({ open, onClose, doc, numPages, onJump, anchorRef }: ReaderSearchProps) {
  const panelRef = useRef<HTMLDivElement>(null)
  const [position, setPosition] = useState<{ top: number; left: number } | null>(null)
  const [query, setQuery] = useState('')
  const [hits, setHits] = useState<Hit[] | null>(null)
  const [scanning, setScanning] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)
  const runIdRef = useRef(0)

  useLayoutEffect(() => {
    if (!open) { setPosition(null); return }
    const placePanel = () => {
      const anchor = anchorRef.current
      const panel = panelRef.current
      if (!anchor || !panel) return
      if (window.innerWidth <= 640) { setPosition(null); return }
      const a = anchor.getBoundingClientRect()
      const p = panel.getBoundingClientRect()
      const margin = 12, gap = 10
      const left = Math.max(margin, Math.min(a.right - p.width, window.innerWidth - p.width - margin))
      const below = a.bottom + gap
      const top = below + p.height <= window.innerHeight - margin ? below : Math.max(margin, a.top - p.height - gap)
      setPosition({ top, left })
    }
    placePanel()
    const frame = requestAnimationFrame(placePanel)
    window.addEventListener('resize', placePanel)
    window.addEventListener('scroll', placePanel, true)
    return () => { cancelAnimationFrame(frame); window.removeEventListener('resize', placePanel); window.removeEventListener('scroll', placePanel, true) }
  }, [open, anchorRef])
  // Fresh results per open, focus the field.
  useEffect(() => {
    if (open) {
      setHits(null)
      const id = requestAnimationFrame(() => inputRef.current?.focus())
      return () => cancelAnimationFrame(id)
    }
  }, [open])

  // Escape closes (the reader's other Escape handlers are capture-phase on
  // selection; this panel is plain bubble phase).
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
    if (!open) return
    if (normalized.length < 2 || !doc) {
      setHits(null)
      setScanning(false)
      return
    }
    const runId = ++runIdRef.current
    setScanning(true)
    const timer = setTimeout(() => {
      void (async () => {
        const found: Hit[] = []
        try {
          for (let p = 1; p <= numPages && found.length < MAX_HITS; p++) {
            if (runId !== runIdRef.current) return
            const page = await doc.getPage(p)
            const content = await page.getTextContent()
            const text = content.items
              .map((it) => ('str' in it ? (it as { str: string }).str : ''))
              .join(' ')
              .replace(/\s+/g, ' ')
            const hay = text.toLowerCase()
            let at = hay.indexOf(normalized)
            while (at >= 0 && found.length < MAX_HITS) {
              const from = Math.max(0, at - 36)
              const to = Math.min(text.length, at + normalized.length + 36)
              found.push({
                page: p,
                snippet: `${from > 0 ? '… ' : ''}${text.slice(from, to)}${to < text.length ? ' …' : ''}`,
              })
              at = hay.indexOf(normalized, at + normalized.length)
              if (at >= 0 && found.filter((h) => h.page === p).length >= 3) break
            }
          }
        } catch {
          /* a page failing to yield text must not kill the scan */
        }
        if (runId === runIdRef.current) {
          setHits(found)
          setScanning(false)
        }
      })()
    }, 220)
    return () => clearTimeout(timer)
  }, [normalized, open, doc, numPages])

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
          placeholder="Search in document…"
          className="min-w-0 flex-1 bg-transparent text-[13px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
          aria-label="Search query"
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
        {scanning && (
          <p className="flex items-center gap-2 px-4 py-4 font-mono text-[11px] text-[var(--r-muted)]">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            Scanning {numPages} pages…
          </p>
        )}
        {!scanning && hits !== null && hits.length === 0 && (
          <p className="px-4 py-4 text-[12px] text-[var(--r-muted)]">
            No matches{normalized.length < 2 ? ' — type at least two characters' : ''}.
          </p>
        )}
        {!scanning &&
          hits?.map((h, i) => (
            <button
              key={`${h.page}-${i}`}
              type="button"
              onClick={() => onJump(h.page)}
              className="block w-full border-b border-[var(--r-border)] px-4 py-2.5 text-left transition-colors hover:bg-[var(--r-panel-hi)]"
            >
              <span className="mb-0.5 inline-block rounded bg-[var(--r-accent)] px-1.5 py-0.5 font-mono text-[10px] font-bold text-[var(--r-accent-ink)]">
                p. {h.page}
              </span>
              <span className="block truncate text-[12px] leading-snug text-[var(--r-muted)]">
                {h.snippet}
              </span>
            </button>
          ))}
      </div>
    </div>
  )
}
