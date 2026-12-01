'use client'

/*
 * The library — every solved paper across both units, one click away.
 * Opens from the row-1 library button; picking a paper swaps the reader to
 * it (the shell remounts, so the switch is a clean open of that paper).
 *
 * The layout is built for scanning, not for cramming: a filter field up
 * top, then unit groups with their own quiet headers, variant chips inside
 * each group, and roomy paper cards — the active one carries an accent
 * edge and a "Reading" chip. The footer keeps an explicit way out of the
 * reader since the old back button is gone.
 */

import { useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { UNITS } from '@/lib/papers'
import type { Paper } from '@/lib/papers'
import { IconClose, IconLibrary, IconSearch } from './icons'

const UNIT_TINT: Record<string, string> = {
  '01': 'bg-[#f59e0b]',
  '02': 'bg-[#10b981]',
}

export function ReaderSidebar({
  open,
  paper,
  onSwitch,
  onClose,
  onCloseReader,
}: {
  open: boolean
  paper: Paper
  onSwitch: (paper: Paper) => void
  onClose: () => void
  onCloseReader: () => void
}) {
  const [query, setQuery] = useState('')
  const q = query.trim().toLowerCase()

  const matches = useMemo(() => {
    if (!q) return null
    return (p: Paper, code: string) =>
      `${p.session} ${p.code} ${code}`.toLowerCase().includes(q)
  }, [q])

  // Total count of papers that survive the filter (for the empty state).
  const visibleCount = useMemo(() => {
    if (!matches) return -1
    let n = 0
    for (const unit of UNITS) {
      for (const variant of unit.variants) {
        for (const p of variant.papers) if (matches(p, variant.code)) n++
      }
    }
    return n
  }, [matches])

  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            key="lib-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.16 }}
            className="absolute inset-0 z-[84] bg-black/45"
            onClick={onClose}
            aria-hidden="true"
          />
          <motion.aside
            key="lib-panel"
            initial={{ x: -360 }}
            animate={{ x: 0 }}
            exit={{ x: -360 }}
            transition={{ type: 'spring', damping: 30, stiffness: 340 }}
            className="absolute bottom-0 left-0 top-0 z-[85] flex w-[min(92vw,360px)] flex-col border-r border-[var(--r-border)] bg-[var(--r-chrome)] shadow-2xl"
            role="dialog"
            aria-label="Paper library"
          >
            {/* header */}
            <div className="flex h-[58px] shrink-0 items-center gap-2.5 border-b border-[var(--r-border)] px-4">
              <span className="grid h-8 w-8 place-items-center rounded-lg bg-[var(--r-panel-hi)] text-[var(--r-text)]">
                <IconLibrary size={17} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="font-display text-[15px] font-bold tracking-tight text-[var(--r-text)]">Library</p>
                <p className="font-mono text-[10px] tracking-wide text-[var(--r-faint)]">
                  Every solved paper, both units
                </p>
              </div>
              <button
                type="button"
                onClick={onClose}
                aria-label="Close the library"
                title="Close"
                className="r-ibtn"
              >
                <IconClose size={18} />
              </button>
            </div>

            {/* filter */}
            <div className="border-b border-[var(--r-border)] px-3 py-2.5">
              <label className="flex h-9 items-center gap-2 rounded-lg border border-[var(--r-border)] bg-[var(--r-panel-hi)] px-2.5 transition-colors focus-within:border-[var(--r-border-hi)]">
                <IconSearch size={15} className="shrink-0 text-[var(--r-faint)]" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Filter by session or code…"
                  aria-label="Filter papers"
                  className="min-w-0 flex-1 bg-transparent text-[12.5px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
                />
                {query && (
                  <button
                    type="button"
                    onClick={() => setQuery('')}
                    aria-label="Clear filter"
                    className="r-ibtn !h-6 !min-w-6 !px-0.5"
                  >
                    <IconClose size={12} />
                  </button>
                )}
              </label>
            </div>

            {/* the archive */}
            <div className="min-h-0 flex-1 overflow-y-auto scroll-thin px-3 pb-4 pt-2">
              {UNITS.map((unit) => {
                const visibleVariants = unit.variants
                  .map((variant) => ({
                    variant,
                    papers: variant.papers.filter(
                      (p) => !matches || matches(p, variant.code),
                    ),
                  }))
                  .filter((g) => g.papers.length > 0)
                if (visibleVariants.length === 0) return null
                return (
                  <section key={unit.index} className="mb-5 last:mb-2">
                    <div className="flex items-center gap-2 px-1.5 pb-2 pt-1">
                      <span className={`h-2 w-2 rounded-full ${UNIT_TINT[unit.index] ?? 'bg-[var(--r-muted)]'}`} aria-hidden="true" />
                      <p className="font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
                        Unit {unit.index} · {unit.name}
                      </p>
                    </div>
                    {visibleVariants.map(({ variant, papers }) => (
                      <div key={variant.id} className="mb-3 last:mb-0">
                        <div className="flex items-center gap-2 px-1.5 pb-1.5">
                          <span className="rounded-md bg-[var(--r-panel-hi)] px-1.5 py-0.5 font-mono text-[10.5px] font-bold text-[var(--r-muted)]">
                            {variant.code}
                          </span>
                          <span className="text-[11px] font-medium text-[var(--r-faint)]">{variant.spec}</span>
                          <span className="ml-auto font-mono text-[10px] text-[var(--r-faint)]">
                            {papers.length}
                          </span>
                        </div>
                        <div className="flex flex-col gap-1">
                          {papers.map((p) => {
                            const active = p.href === paper.href
                            return (
                              <button
                                key={p.href}
                                type="button"
                                onClick={() => {
                                  if (active) {
                                    onClose()
                                  } else {
                                    onSwitch(p)
                                  }
                                }}
                                className="r-lib-card"
                                data-active={active ? 'true' : 'false'}
                                aria-current={active ? 'page' : undefined}
                                title={active ? 'Reading this paper' : `Open ${p.code} ${p.session}`}
                              >
                                <span className="flex min-w-0 flex-col items-start gap-0.5">
                                  <span className="truncate text-[13.5px] font-semibold tracking-tight">
                                    {p.session}
                                  </span>
                                  <span className="font-mono text-[10.5px] text-[var(--r-faint)]">
                                    {p.code} · {p.pages} pages · {p.marks} marks
                                  </span>
                                </span>
                                {active && <span className="r-lib-now">Reading</span>}
                              </button>
                            )
                          })}
                        </div>
                      </div>
                    ))}
                  </section>
                )
              })}
              {q && visibleCount === 0 && (
                <p className="px-3 py-6 text-center text-[12.5px] text-[var(--r-muted)]">
                  Nothing matches “{query}”.
                </p>
              )}
            </div>

            <div className="shrink-0 border-t border-[var(--r-border)] p-3">
              <button type="button" className="r-chip w-full justify-start" onClick={onCloseReader}>
                <IconClose size={14} />
                Close the reader — back to the archive
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  )
}
