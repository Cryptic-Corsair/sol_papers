'use client'

import { useEffect } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { X } from 'lucide-react'
import { TOTAL_PAPERS } from '@/lib/papers'

export function AboutModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <AnimatePresence>
      {open && (
        <div
          className="fixed inset-0 z-[95] flex items-center justify-center bg-ink/45 p-4 backdrop-blur-sm"
          onClick={onClose}
          role="dialog"
          aria-label="About this workspace"
        >
          <motion.div
            initial={{ opacity: 0, y: 16, scale: 0.99 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 16, scale: 0.99 }}
            transition={{ type: 'spring', damping: 26, stiffness: 260 }}
            className="w-full max-w-xl overflow-hidden rounded-[2rem] border border-ink/10 bg-card shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="relative bg-gradient-to-bl from-card to-card-2 px-7 py-8 sm:px-9">
              <button
                type="button"
                onClick={onClose}
                aria-label="Close"
                className="absolute right-5 top-5 grid h-10 w-10 place-items-center rounded-full border border-ink/15 bg-card text-ink/70 transition hover:text-ink"
              >
                <X className="h-4.5 w-4.5" aria-hidden="true" />
              </button>
              <h2 className="font-display text-3xl font-semibold tracking-tight text-ink">
                About the workspace
              </h2>
              <p className="mt-3 max-w-md text-[17px] leading-relaxed text-ink/75">
                Every paper here is Pearson&rsquo;s own Unit 1 question paper with its mark scheme
                worked into the spaces provided — exactly as a full-mark script reads.
              </p>
            </div>

            <div className="px-7 py-6 sm:px-9">
              <ul className="space-y-3 text-[15px] font-semibold text-ink/85">
                <li className="flex items-center justify-between gap-4 rounded-2xl bg-ink/[0.035] px-4 py-3">
                  <span>IAL current spec · WPH11 · 2020 – 2023</span>
                  <span className="font-mono text-xs text-muted">4 papers</span>
                </li>
                <li className="flex items-center justify-between gap-4 rounded-2xl bg-ink/[0.035] px-4 py-3">
                  <span>IAL legacy spec · WPH01 · 2015 – 2019</span>
                  <span className="font-mono text-xs text-muted">12 papers</span>
                </li>
                <li className="flex items-center justify-between gap-4 rounded-2xl bg-ink/[0.035] px-4 py-3">
                  <span>GCE · 6PH01 · June 2016</span>
                  <span className="font-mono text-xs text-muted">1 paper</span>
                </li>
              </ul>

              <p className="mt-5 text-sm leading-relaxed text-muted">
                {TOTAL_PAPERS} solved papers in total, all 80-mark Unit 1 sittings. Files are
                frozen — checksum-pinned so they can never drift. Press{' '}
                <kbd className="rounded-md border border-ink/15 bg-ink/5 px-1.5 py-0.5 font-mono text-[11px]">
                  ⌘ K
                </kbd>{' '}
                to search a session.
              </p>

              <p className="mt-4 border-t border-ink/10 pt-4 text-xs leading-relaxed text-faint">
                Question papers and mark schemes © Pearson Education Ltd. Not affiliated with or
                endorsed by Pearson Education Ltd. For private study only.
              </p>

              <button
                type="button"
                onClick={onClose}
                className="mt-6 w-full rounded-full bg-ink px-8 py-3.5 font-display text-sm font-semibold tracking-wide text-paper transition-all hover:brightness-110 active:scale-[0.99]"
              >
                Back to the papers
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
