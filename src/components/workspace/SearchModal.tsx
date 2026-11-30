'use client'

import { useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { CornerDownLeft, Search, X } from 'lucide-react'
import { ALL_PAPERS } from '@/lib/papers'

function SearchPanel({
  onClose,
  onPick,
}: {
  onClose: () => void
  onPick: (href: string) => void
}) {
  const [query, setQuery] = useState('')

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  const results = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return ALL_PAPERS
    return ALL_PAPERS.filter((paper) =>
      `${paper.session} ${paper.code} ${paper.unit.name} ${paper.variant.code}`
        .toLowerCase()
        .includes(q),
    )
  }, [query])

  return (
    <div
      className="fixed inset-0 z-[95] flex items-start justify-center bg-ink/45 p-3 pt-[7vh] backdrop-blur-md sm:p-5 sm:pt-[9vh]"
      onClick={onClose}
      role="presentation"
    >
      <motion.div
        initial={{ opacity: 0, y: 18, scale: 0.985 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, y: 12, scale: 0.99 }}
        transition={{ type: 'spring', damping: 28, stiffness: 280 }}
        className="flex max-h-[84vh] w-full max-w-2xl flex-col overflow-hidden rounded-[26px] border border-ink/10 atmospheric-card shadow-[0_32px_90px_-28px_rgba(0,0,0,0.48)]"
        onClick={(event) => event.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-label="Search solved papers"
      >
        <div className="border-b border-ink/10 bg-gradient-to-br from-card via-card to-card-2 px-5 pb-5 pt-5 sm:px-7 sm:pb-6 sm:pt-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <p className="font-mono text-[9px] font-semibold tracking-[0.22em] text-muted">
                PAPER INDEX · {ALL_PAPERS.length} PAPERS
              </p>
              <h2 className="mt-1.5 font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
                Find a paper
              </h2>
              <p className="mt-1 text-sm text-muted sm:text-[15px]">
                Search by session, paper code or unit.
              </p>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close search"
              className="grid h-10 w-10 shrink-0 place-items-center rounded-full border border-ink/10 bg-card/80 text-ink/65 transition-colors hover:border-ink/25 hover:text-ink"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>

          <div className="mt-5 flex items-center gap-3 rounded-[15px] border border-ink/10 bg-paper/75 px-4 py-3.5 shadow-[inset_0_1px_2px_rgba(0,0,0,0.035)] focus-within:border-rust/55 focus-within:ring-4 focus-within:ring-rust/10">
            <Search className="h-5 w-5 shrink-0 text-muted" aria-hidden="true" />
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Try “January 2020” or “WPH11”…"
              className="min-w-0 flex-1 bg-transparent font-sans text-base font-semibold text-ink outline-none placeholder:font-normal placeholder:text-faint sm:text-[17px]"
              aria-label="Search by session, paper code or unit"
            />
            {query && (
              <button
                type="button"
                onClick={() => setQuery('')}
                className="shrink-0 rounded-full px-2 py-1 text-xs font-semibold text-muted transition-colors hover:bg-ink/5 hover:text-ink"
              >
                Clear
              </button>
            )}
            <kbd className="hidden rounded-md border border-ink/10 bg-card px-2 py-1 font-mono text-[9px] text-muted sm:block">
              ESC
            </kbd>
          </div>
        </div>

        <div className="flex items-center justify-between gap-3 px-5 py-3 sm:px-7">
          <p className="font-mono text-[9px] font-semibold tracking-[0.18em] text-muted">
            {query.trim() ? 'SEARCH RESULTS' : 'ALL PAPERS'}
          </p>
          <p className="text-xs font-semibold tabular-nums text-muted">
            {results.length} {results.length === 1 ? 'match' : 'matches'}
          </p>
        </div>

        <div className="scroll-thin min-h-0 flex-1 overflow-y-auto px-3 pb-3 sm:px-4 sm:pb-4">
          {results.length === 0 ? (
            <div className="flex min-h-52 flex-col items-center justify-center px-5 text-center">
              <span className="grid h-12 w-12 place-items-center rounded-2xl border border-ink/10 bg-ink/[0.035]">
                <Search className="h-5 w-5 text-muted" aria-hidden="true" />
              </span>
              <p className="mt-4 font-display text-xl font-semibold text-ink">No papers found</p>
              <p className="mt-1 max-w-xs text-sm leading-relaxed text-muted">
                Try a different year, session or paper code.
              </p>
            </div>
          ) : (
            <div className="space-y-1">
              {results.map((paper, index) => (
                <motion.button
                  key={paper.href}
                  type="button"
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.16, delay: Math.min(index * 0.012, 0.12) }}
                  onClick={() => {
                    onPick(paper.href)
                    onClose()
                  }}
                  className="group flex w-full items-center justify-between gap-3 rounded-[15px] border border-transparent px-3.5 py-3 text-left transition-all duration-150 hover:border-ink/10 hover:bg-ink/[0.035] sm:px-4"
                >
                  <span className="flex min-w-0 items-center gap-3.5">
                    <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl border border-ink/10 bg-card-2 font-mono text-[10px] font-semibold text-muted">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                    <span className="min-w-0">
                      <span className="block truncate text-[15px] font-bold text-ink">
                        {paper.session}
                        <span className="mx-1.5 text-faint">/</span>
                        {paper.code}
                      </span>
                      <span className="mt-0.5 block truncate text-xs text-muted">
                        Unit {paper.unit.index} · {paper.unit.name} · {paper.variant.code}
                      </span>
                    </span>
                  </span>
                  <span className="flex shrink-0 items-center gap-2 text-muted transition-colors group-hover:text-ink">
                    <span className="hidden text-[10px] font-semibold tracking-wide sm:inline">OPEN</span>
                    <CornerDownLeft className="h-4 w-4" aria-hidden="true" />
                  </span>
                </motion.button>
              ))}
            </div>
          )}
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
