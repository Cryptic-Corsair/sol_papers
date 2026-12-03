'use client'

/*
 * "Find a paper" — the paper index as a command palette (Ctrl/Cmd+K):
 *
 * - one quiet input at the top, everything else is results;
 * - the empty query is a launchpad, not a dump: recently opened
 *   papers first (persisted in localStorage), then one browse row
 *   per unit — picking a unit filters the palette to that unit;
 * - a query runs the shared engine (lib/paper-search): every
 *   whitespace token must match the session, code, unit, variant or
 *   spec — "jan 2019", "wph1101", "unit 1" all resolve;
 * - ↑/↓ moves the cursor (Home/End jump), ↵ opens or filters, ESC
 *   closes — no mouse required.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { ArrowRight, CornerDownLeft, History, Search, X } from 'lucide-react'
import { ALL_PAPERS, TOTAL_PAPERS, UNITS, type Unit } from '@/lib/papers'
import type { IndexedPaper } from '@/lib/paper-search'
import { highlightTokens, searchPapers } from '@/lib/paper-search'

const RECENT_KEY = 'sp-recent-papers'
const RECENT_SHOWN = 4

const UNIT_TINT: Record<string, string> = {
  '01': '#f59e0b',
  '02': '#10b981',
}

/** Recently opened papers, newest first — read once per palette open. */
function readRecents(): IndexedPaper[] {
  if (typeof window === 'undefined') return []
  try {
    const raw = window.localStorage.getItem(RECENT_KEY)
    const hrefs: unknown = raw ? JSON.parse(raw) : []
    if (!Array.isArray(hrefs)) return []
    const byHref = new Map(ALL_PAPERS.map((p) => [p.href, p]))
    return hrefs
      .filter((h): h is string => typeof h === 'string')
      .map((h) => byHref.get(h))
      .filter((p): p is IndexedPaper => !!p)
      .slice(0, RECENT_SHOWN)
  } catch {
    return []
  }
}

/** One selectable row of the palette, whatever it represents. */
type Entry = { kind: 'paper'; paper: IndexedPaper } | { kind: 'unit'; unit: Unit }

/** Bolds every substring hit for the current query. */
function Hi({ text, query }: { text: string; query: string }) {
  const parts = highlightTokens(text, query)
  return (
    <>
      {parts.map((part, i) =>
        part.hit ? (
          <mark key={i} className="rounded-[3px] bg-rust/25 px-0.5 text-ink">{part.text}</mark>
        ) : (
          <span key={i}>{part.text}</span>
        ),
      )}
    </>
  )
}

const SUGGESTIONS = ['January 2020', 'wph1101', 'unit 1']

function SearchPanel({
  onClose,
  onPick,
}: {
  onClose: () => void
  onPick: (href: string) => void
}) {
  const [query, setQuery] = useState('')
  const [cursorRaw, setCursor] = useState(0)
  // The palette only mounts when opened (client-side, after a click or
  // Ctrl/Cmd+K), so localStorage is safe to read up front — recents
  // change only through opening papers, which closes this palette.
  const [recents] = useState<IndexedPaper[]>(() => readRecents())
  const inputRef = useRef<HTMLInputElement>(null)
  const cursorRowRef = useRef<HTMLButtonElement | null>(null)

  const results = useMemo(() => searchPapers(ALL_PAPERS, query), [query])
  const filtering = query.trim().length > 0

  // One flat cursor over whatever is on screen: recents + units when
  // browsing, matches when filtering.
  const entries: Entry[] = useMemo(() => {
    if (filtering) return results.map((paper): Entry => ({ kind: 'paper', paper }))
    return [
      ...recents.map((paper): Entry => ({ kind: 'paper', paper })),
      ...UNITS.map((unit): Entry => ({ kind: 'unit', unit })),
    ]
  }, [filtering, results, recents])

  // The cursor restarts at the top whenever the query changes (done in
  // the change handler) and never points past the last entry.
  const cursor = Math.min(cursorRaw, Math.max(entries.length - 1, 0))

  // Fresh open: focus the field so typing can start immediately.
  useEffect(() => {
    const id = requestAnimationFrame(() => inputRef.current?.focus())
    return () => cancelAnimationFrame(id)
  }, [])

  const pick = useCallback(
    (paper: IndexedPaper) => {
      onPick(paper.href)
      onClose()
    },
    [onPick, onClose],
  )

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        onClose()
        return
      }
      if (event.key === 'ArrowDown') {
        event.preventDefault()
        setCursor((c) => Math.min(c + 1, entries.length - 1))
      } else if (event.key === 'ArrowUp') {
        event.preventDefault()
        setCursor((c) => Math.max(c - 1, 0))
      } else if (event.key === 'Home') {
        event.preventDefault()
        setCursor(0)
      } else if (event.key === 'End') {
        event.preventDefault()
        setCursor(Math.max(entries.length - 1, 0))
      } else if (event.key === 'Enter') {
        event.preventDefault()
        const entry = entries[cursor]
        if (!entry) return
        if (entry.kind === 'paper') pick(entry.paper)
        else {
          // A unit row narrows the palette to that unit — keep typing
          // to refine further ("unit 1 jan").
          setQuery(`unit ${Number(entry.unit.index)}`)
          setCursor(0)
          inputRef.current?.focus()
        }
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose, entries, cursor, pick])

  // Keep the highlighted row in view while the cursor moves.
  useEffect(() => {
    cursorRowRef.current?.scrollIntoView({ block: 'nearest' })
  }, [cursor])

  const rowChrome =
    'group flex w-full items-center gap-3 rounded-[13px] border border-transparent px-3 py-2.5 text-left transition-all duration-150 data-[cursor=true]:border-ink/10 data-[cursor=true]:bg-ink/[0.045]'

  const paperRow = (paper: IndexedPaper, index: number, recentsHint = false) => {
    const selected = index === cursor
    const tint = UNIT_TINT[paper.unit.index]
    return (
      <button
        key={paper.href}
        ref={selected ? cursorRowRef : undefined}
        type="button"
        onClick={() => pick(paper)}
        onMouseEnter={() => setCursor(index)}
        data-cursor={selected ? 'true' : 'false'}
        className={rowChrome}
        aria-label={`Open ${paper.code} ${paper.session}`}
      >
        <span
          className="grid h-9 w-9 shrink-0 place-items-center rounded-[10px] border bg-card-2 font-mono text-[10px] font-bold"
          style={{ color: tint ?? 'var(--muted)', borderColor: `${tint ?? 'currentColor'}55` }}
          aria-hidden="true"
        >
          {Number(paper.unit.index)}
        </span>
        <span className="min-w-0 flex-1">
          <span className="flex min-w-0 items-baseline gap-2">
            <span className="truncate text-[14.5px] font-bold text-ink">
              {filtering ? <Hi text={paper.session} query={query} /> : paper.session}
            </span>
            <span className="shrink-0 truncate font-mono text-[11px] font-semibold text-muted">
              {filtering ? <Hi text={paper.code} query={query} /> : paper.code}
            </span>
          </span>
          <span className="mt-0.5 block truncate text-[11.5px] text-muted">
            Unit {Number(paper.unit.index)} · {paper.unit.name} · {paper.variant.spec}
          </span>
        </span>
        <span className="flex shrink-0 items-center gap-2 text-muted transition-colors group-data-[cursor=true]:text-ink">
          {recentsHint && <History className="h-3.5 w-3.5" aria-hidden="true" />}
          <span className="hidden font-mono text-[10px] font-semibold text-faint sm:inline">
            {paper.pages}p
          </span>
          <CornerDownLeft
            className="h-4 w-4 opacity-0 transition-opacity group-data-[cursor=true]:opacity-100"
            aria-hidden="true"
          />
        </span>
      </button>
    )
  }

  const unitRow = (unit: Unit, index: number) => {
    const selected = index === cursor
    const tint = UNIT_TINT[unit.index]
    const variants = unit.variants.map((v) => v.code).join(' · ')
    const total = unit.variants.reduce((n, v) => n + v.papers.length, 0)
    return (
      <button
        key={unit.index}
        ref={selected ? cursorRowRef : undefined}
        type="button"
        onClick={() => {
          setQuery(`unit ${Number(unit.index)}`)
          setCursor(0)
          inputRef.current?.focus()
        }}
        onMouseEnter={() => setCursor(index)}
        data-cursor={selected ? 'true' : 'false'}
        className={rowChrome}
        aria-label={`Filter to Unit ${Number(unit.index)} — ${unit.name}`}
      >
        <span
          className="grid h-9 w-9 shrink-0 place-items-center rounded-[10px] border bg-card-2 font-mono text-[10px] font-bold"
          style={{ color: tint ?? 'var(--muted)', borderColor: `${tint ?? 'currentColor'}55` }}
          aria-hidden="true"
        >
          {Number(unit.index)}
        </span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[14.5px] font-bold text-ink">
            Unit {Number(unit.index)} — {unit.name}
          </span>
          <span className="mt-0.5 block truncate text-[11.5px] text-muted">
            {total} solved papers · {variants}
          </span>
        </span>
        <span className="flex shrink-0 items-center gap-1.5 text-muted transition-colors group-data-[cursor=true]:text-ink">
          <span className="hidden font-mono text-[10px] font-semibold text-faint sm:inline">FILTER</span>
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </span>
      </button>
    )
  }

  const sectionLabel = (text: string) => (
    <p className="px-3 pb-1.5 pt-4 font-mono text-[9.5px] font-bold tracking-[0.18em] text-faint uppercase">
      {text}
    </p>
  )

  return (
    <div
      className="fixed inset-0 z-[95] flex items-start justify-center bg-ink/45 p-3 pt-[8vh] backdrop-blur-md sm:p-5 sm:pt-[10vh]"
      onClick={onClose}
      role="presentation"
    >
      <motion.div
        initial={{ opacity: 0, y: 14, scale: 0.99 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, y: 10, scale: 0.995 }}
        transition={{ type: 'spring', damping: 30, stiffness: 320 }}
        className="flex max-h-[76vh] w-full max-w-xl flex-col overflow-hidden rounded-[22px] border border-ink/10 atmospheric-card shadow-[0_32px_90px_-28px_rgba(0,0,0,0.48)]"
        onClick={(event) => event.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-label="Search solved papers"
      >
        {/* the input is the whole header */}
        <div className="flex shrink-0 items-center gap-3 border-b border-ink/10 px-5 py-4">
          <Search className="h-[18px] w-[18px] shrink-0 text-muted" aria-hidden="true" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value)
              setCursor(0)
            }}
            placeholder="Search papers, codes, years… try “jan 2020” or “wph1101”"
            className="min-w-0 flex-1 bg-transparent font-sans text-[15.5px] font-semibold text-ink outline-none placeholder:font-normal placeholder:text-faint sm:text-base"
            aria-label="Search by session, paper code, unit or spec"
            autoComplete="off"
            spellCheck={false}
          />
          {query && (
            <button
              type="button"
              onClick={() => {
                setQuery('')
                setCursor(0)
                inputRef.current?.focus()
              }}
              className="grid h-7 w-7 shrink-0 place-items-center rounded-full text-muted transition-colors hover:bg-ink/5 hover:text-ink"
              aria-label="Clear the query"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          )}
          <kbd className="hidden shrink-0 rounded-md border border-ink/10 bg-card px-2 py-1 font-mono text-[9px] text-muted sm:block">
            ESC
          </kbd>
        </div>

        {/* results / launchpad */}
        <div className="scroll-thin min-h-0 flex-1 overflow-y-auto px-2.5 pb-3">
          {filtering ? (
            results.length === 0 ? (
              <div className="flex flex-col items-center px-5 py-9 text-center">
                <span className="grid h-11 w-11 place-items-center rounded-2xl border border-ink/10 bg-ink/[0.035]">
                  <Search className="h-5 w-5 text-muted" aria-hidden="true" />
                </span>
                <p className="mt-3.5 font-display text-lg font-semibold text-ink">
                  Nothing matches “{query.trim()}”
                </p>
                <p className="mt-1 text-[13px] text-muted">
                  Every word must match — try a year, a month or a code.
                </p>
                <div className="mt-4 flex flex-wrap justify-center gap-2">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => {
                        setQuery(s)
                        setCursor(0)
                        inputRef.current?.focus()
                      }}
                      className="rounded-full border border-ink/10 bg-card px-3.5 py-1.5 text-xs font-semibold text-ink/75 transition-all hover:-translate-y-px hover:border-ink/25 hover:text-ink"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-0.5 pt-2">
                {results.map((paper, index) => paperRow(paper, index))}
              </div>
            )
          ) : (
            <>
              {recents.length > 0 && (
                <div>
                  {sectionLabel('Recent')}
                  <div className="space-y-0.5">
                    {recents.map((paper, i) => paperRow(paper, i, true))}
                  </div>
                </div>
              )}
              <div>
                {sectionLabel('Browse by unit')}
                <div className="space-y-0.5">
                  {UNITS.map((unit, i) => unitRow(unit, recents.length + i))}
                </div>
              </div>
            </>
          )}
        </div>

        {/* footer */}
        <div className="flex shrink-0 items-center justify-between gap-3 border-t border-ink/10 px-5 py-2.5">
          <p className="font-mono text-[9.5px] tracking-[0.16em] text-faint">
            {filtering
              ? `${results.length} OF ${TOTAL_PAPERS} PAPERS`
              : `${TOTAL_PAPERS} SOLVED PAPERS · ${UNITS.length} UNITS`}
          </p>
          <p className="hidden items-center gap-2 text-[10px] font-semibold text-faint sm:flex">
            <kbd className="rounded border border-ink/10 bg-card px-1.5 py-0.5 font-mono text-[9px]">↑↓</kbd>
            move
            <kbd className="rounded border border-ink/10 bg-card px-1.5 py-0.5 font-mono text-[9px]">↵</kbd>
            {filtering ? 'open' : 'open or filter'}
          </p>
        </div>
      </motion.div>
    </div>
  )
}

export function SearchModal({
  open,
  onClose,
  onPick,
}: {
  open: boolean
  onClose: () => void
  onPick: (href: string) => void
}) {
  return (
    <AnimatePresence>
      {open && <SearchPanel key="search-panel" onClose={onClose} onPick={onPick} />}
    </AnimatePresence>
  )
}
