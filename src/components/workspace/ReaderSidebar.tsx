'use client'

/*
 * The library sidebar — every solved paper across both units, the way the
 * reference readers do it. Opens from the menu icon in the top row; picking
 * a paper swaps the reader to it (the shell remounts, so the switch is a
 * clean open of that paper). The active paper is highlighted; the footer
 * keeps an explicit way out of the reader since the old back button is gone.
 */

import { AnimatePresence, motion } from 'framer-motion'
import { BookOpen, X } from 'lucide-react'
import { UNITS, type Paper } from '@/lib/papers'

const ICON = { strokeWidth: 1.75 } as const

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
            initial={{ x: -336 }}
            animate={{ x: 0 }}
            exit={{ x: -336 }}
            transition={{ type: 'spring', damping: 30, stiffness: 340 }}
            className="absolute bottom-0 left-0 top-0 z-[85] flex w-[min(88vw,336px)] flex-col border-r border-[var(--r-border)] bg-[var(--r-chrome)] shadow-2xl"
            role="dialog"
            aria-label="Paper library"
          >
            <div className="flex h-[54px] shrink-0 items-center justify-between gap-2 border-b border-[var(--r-border)] px-4">
              <p className="flex items-center gap-2 font-display text-sm font-bold tracking-tight text-[var(--r-text)]">
                <BookOpen className="h-4 w-4 text-[var(--r-muted)]" {...ICON} aria-hidden="true" />
                Paper library
              </p>
              <button
                type="button"
                onClick={onClose}
                aria-label="Close the library"
                title="Close"
                className="r-btn !min-w-0 !border-transparent !bg-transparent !px-1.5"
              >
                <X className="h-4.5 w-4.5" {...ICON} aria-hidden="true" />
              </button>
            </div>

            <div className="min-h-0 flex-1 overflow-y-auto scroll-thin px-3 py-3">
              {UNITS.map((unit) => (
                <section key={unit.index} className="mb-4 last:mb-1">
                  <p className="px-2 pb-1.5 font-mono text-[10px] font-bold uppercase tracking-[0.18em] text-[var(--r-faint)]">
                    Unit {unit.index} — {unit.name}
                  </p>
                  {unit.variants.map((variant) => {
                    const activeHere = variant.papers.some((p) => p.href === paper.href)
                    return (
                      <div key={variant.id} className={activeHere ? 'mb-2' : 'mb-2 opacity-90'}>
                        <p className="flex items-baseline gap-2 px-2 pb-1.5 pt-1">
                          <span className="font-mono text-[11px] font-bold text-[var(--r-muted)]">{variant.code}</span>
                          <span className="text-[11px] font-medium text-[var(--r-faint)]">{variant.spec}</span>
                        </p>
                        <div className="flex flex-col gap-1">
                          {variant.papers.map((p) => {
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
                                className="r-lib-row"
                                data-active={active ? 'true' : 'false'}
                                aria-current={active ? 'page' : undefined}
                                title={active ? 'Reading this paper' : `Open ${p.code} ${p.session}`}
                              >
                                <span className="flex min-w-0 flex-col items-start gap-0.5">
                                  <span className="truncate text-[13px] font-semibold tracking-tight">
                                    {p.session}
                                  </span>
                                  <span className="font-mono text-[10.5px] text-[var(--r-faint)]">
                                    {p.code} · {p.pages} pages · {p.marks} marks
                                  </span>
                                </span>
                                {active && (
                                  <span className="r-lib-now">Reading</span>
                                )}
                              </button>
                            )
                          })}
                        </div>
                      </div>
                    )
                  })}
                </section>
              ))}
            </div>

            <div className="shrink-0 border-t border-[var(--r-border)] p-3">
              <button type="button" className="r-chip w-full justify-start" onClick={onCloseReader}>
                <X className="h-3.5 w-3.5" aria-hidden="true" />
                Close the reader — back to the archive
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  )
}
