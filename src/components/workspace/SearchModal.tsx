'use client'

import { useEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { CornerDownLeft, Search } from 'lucide-react'
import { ALL_PAPERS } from '@/lib/papers'

function SearchPanel({
  onClose,
  onPick,
}: {
  onClose: () => void
  onPick: (href: string) => void
}) {
  const [query, setQuery] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const timer = setTimeout(() => inputRef.current?.focus(), 60)
    return () => clearTimeout(timer)
  }, [])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  const results = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return ALL_PAPERS
    return ALL_PAPERS.filter((p) =>
      `${p.session} ${p.code} ${p.unit.name} ${p.variant.code}`.toLowerCase().includes(q),
    )
  }, [query])

  return (
    <div
      className="fixed inset-0 z-[95] flex items-start justify-center bg-ink/45 p-4 pt-[10vh] backdrop-blur-sm"
      onClick={onClose}
      role="dialog"
      aria-label="Search sessions"
    >
      <motion.div
        initial={{ opacity: 0, y: -12, scale: 0.99 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, y: -12, scale: 0.99 }}
        transition={{ duration: 0.22, ease: 'easeOut' }}
        className="w-full max-w-lg overflow-hidden rounded-3xl border border-ink/10 bg-card shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
            <div className="flex items-center gap-3 border-b border-ink/10 px-5 py-4">
              <Search className="h-5 w-5 shrink-0 text-muted" aria-hidden="true" />
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Find a session, try “2020” or “WPH11”…"
                className="w-full bg-transparent font-sans text-base font-semibold text-ink outline-none placeholder:font-normal placeholder:text-faint"
                aria-label="Search solved papers"
              />
              <kbd className="hidden rounded-md border border-ink/15 bg-ink/5 px-1.5 py-0.5 font-mono text-[10px] text-muted sm:block">
                Esc
              </kbd>
            </div>

            <div className="scroll-thin max-h-[46vh] overflow-y-auto p-2">
              {results.length === 0 ? (
                <p className="px-4 py-10 text-center text-sm text-muted">
                  Nothing matches, try a year or a paper code.
                </p>
              ) : (
                results.map((p) => (
                  <button
                    key={p.href}
                    type="button"
                    onClick={() => {
                      onPick(p.href)
                      onClose()
                    }}
                    className="flex w-full items-center justify-between gap-3 rounded-2xl px-4 py-3 text-left transition-colors hover:bg-ink/[0.04]"
                  >
                    <span className="min-w-0">
                      <span className="block truncate font-sans text-[15px] font-bold text-ink">
                        {p.session} · {p.code}
                      </span>
                      <span className="block truncate text-xs text-muted">
                        Unit {p.unit.index} · {p.unit.name} · solved paper
                      </span>
                    </span>
                    <CornerDownLeft className="h-4 w-4 shrink-0 text-faint" aria-hidden="true" />
                  </button>
                ))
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
