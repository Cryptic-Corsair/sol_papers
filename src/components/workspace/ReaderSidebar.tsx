'use client'

/*
 * Library archive hierarchy:
 * Edexcel → qualification → Physics unit → solved paper.
 *
 * Qualification grouping is derived from each variant's published title.
 * The paper archive and its URLs remain owned by lib/papers.
 */

import { useEffect, useMemo, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { ALL_PAPERS, TOTAL_PAPERS, UNITS, type Paper, type Unit } from '@/lib/papers'
import type { IndexedPaper } from '@/lib/paper-search'
import { highlightTokens, matchesPaper, sortPapers, tokenize } from '@/lib/paper-search'
import {
  ArrowLeft,
  Atom,
  BookOpen,
  ChevronRight,
  FileText,
  GraduationCap,
  Library,
  Search,
  Waves,
  X,
} from 'lucide-react'

type UnitEntry = { unit: Unit; papers: IndexedPaper[] }

const UNIT_ENTRIES: UnitEntry[] = UNITS.map((unit) => ({
  unit,
  papers: sortPapers(ALL_PAPERS.filter((paper) => paper.unit.index === unit.index)),
})).filter((entry) => entry.papers.length > 0)

const UNIT_BY_HREF = new Map(ALL_PAPERS.map((paper) => [paper.href, paper.unit.index]))

function Highlight({ text, query }: { text: string; query: string }) {
  const parts = highlightTokens(text, query)
  return (
    <>
      {parts.map((part, index) =>
        part.hit
          ? <mark key={index} className="lc-highlight">{part.text}</mark>
          : <span key={index}>{part.text}</span>,
      )}
    </>
  )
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
  const currentUnit = UNIT_BY_HREF.get(paper.href) ?? UNITS[0]?.index ?? '01'

  const [query, setQuery] = useState('')
  const [openUnits, setOpenUnits] = useState<Set<string>>(
    () => new Set([currentUnit]),
  )
  const [portalRoot, setPortalRoot] = useState<HTMLElement | null>(null)
  const [readerTheme, setReaderTheme] = useState<'dark' | 'light'>('dark')
  const activeRowRef = useRef<HTMLButtonElement | null>(null)
  const inputRef = useRef<HTMLInputElement | null>(null)

  // Keep the library palette in sync with the reader's selected theme.
  useEffect(() => {
    const reader = document.querySelector('.paper-reader')
    if (!reader) return
    const syncTheme = () => setReaderTheme(reader.getAttribute('data-rtheme') === 'light' ? 'light' : 'dark')
    syncTheme()
    const observer = new MutationObserver(syncTheme)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme'] })
    return () => observer.disconnect()
  }, [])

  // The library must remain above the reader and annotation dock, including
  // when the reader is in fullscreen.
  useEffect(() => {
    const resolve = () => {
      setPortalRoot((document.fullscreenElement as HTMLElement | null) ?? document.body)
    }
    resolve()
    document.addEventListener('fullscreenchange', resolve)
    return () => document.removeEventListener('fullscreenchange', resolve)
  }, [])

  // Keep the currently selected unit expanded as papers change.
  useEffect(() => {
    const unitIndex = UNIT_BY_HREF.get(paper.href)
    if (unitIndex) setOpenUnits((current) => new Set(current).add(unitIndex))
  }, [paper.href])

  const tokens = useMemo(() => tokenize(query), [query])
  const filtering = tokens.length > 0

  const visibleUnits = useMemo(() => UNIT_ENTRIES.map((entry) => ({
    ...entry,
    papers: filtering
      ? entry.papers.filter((candidate) => matchesPaper(candidate, tokens))
      : entry.papers,
  })).filter((entry) => entry.papers.length > 0), [filtering, tokens])

  const totalMatches = visibleUnits.reduce((count, entry) => count + entry.papers.length, 0)
  const firstMatch = visibleUnits[0]?.papers[0] ?? null

  useEffect(() => {
    if (!open) return
    const frame = requestAnimationFrame(() => {
      activeRowRef.current?.scrollIntoView({ block: 'nearest' })
    })
    return () => cancelAnimationFrame(frame)
  }, [open, paper.href, query])

  useEffect(() => {
    if (!open) return
    const frame = requestAnimationFrame(() => inputRef.current?.focus())
    return () => cancelAnimationFrame(frame)
  }, [open])

  const clearQuery = () => {
    setQuery('')
    inputRef.current?.focus()
  }


  const toggleUnit = (key: string) => {
    setOpenUnits((current) => {
      const next = new Set(current)
      if (next.has(key)) next.delete(key)
      else next.add(key)
      return next
    })
  }

  if (!portalRoot) return null

  return createPortal(
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            key="lc-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.18 }}
            className="fixed inset-0 z-[114] bg-black/40"
            onClick={onClose}
            aria-hidden="true"
          />

          <motion.aside
            key="lc-library"
            initial={{ x: -390 }}
            animate={{ x: 0 }}
            exit={{ x: -390 }}
            transition={{ type: 'spring', damping: 34, stiffness: 370 }}
            className="r-library-cloud fixed bottom-0 left-0 top-0 z-[115] flex w-[min(90vw,380px)] flex-col shadow-2xl"
            data-theme={readerTheme}
            role="dialog"
            aria-label="Paper library"
          >
            <header className="lc-header">
              <div className="lc-brandmark" aria-hidden="true">
                <Library size={18} strokeWidth={1.7} />
              </div>
              <div className="lc-heading">
                <p className="lc-eyebrow">PHYSICS · PAST PAPERS</p>
                <h2 className="lc-title">Library</h2>
                <p className="lc-subtitle">{TOTAL_PAPERS} solved papers</p>
              </div>
              <button
                type="button"
                onClick={onClose}
                aria-label="Close the library"
                title="Close"
                className="lc-close"
              >
                <X size={17} />
              </button>
            </header>

            <div className="lc-search-wrap">
              <label className="lc-search">
                <Search size={15} aria-hidden="true" />
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter' && firstMatch) {
                      event.preventDefault()
                      if (firstMatch.href === paper.href) onClose()
                      else onSwitch(firstMatch)
                    }
                  }}
                  placeholder="Search papers, sessions or codes"
                  aria-label="Search papers"
                  enterKeyHint="search"
                  autoComplete="off"
                  spellCheck={false}
                />
                {query && (
                  <button type="button" onClick={clearQuery} aria-label="Clear search" className="lc-clear">
                    <X size={13} />
                  </button>
                )}
              </label>
              {filtering && (
                <p className="lc-search-status" role="status" aria-live="polite">
                  {totalMatches} {totalMatches === 1 ? 'matching paper' : 'matching papers'}
                </p>
              )}
            </div>

            <main className="lc-main">
              <div className="lc-scroll scroll-thin">
                <div className="lc-unit-list-root">
                  {visibleUnits.map(({ unit, papers: unitPapers }) => {
                    const unitOpen = filtering || openUnits.has(unit.index)
                    const unitTotal = unitPapers.length
                    const UnitIcon = unit.index === '01' ? Atom : Waves
                    return (
                      <section key={unit.index} className="lc-unit-card" data-unit={unit.index} data-open={unitOpen ? 'true' : 'false'}>
                        <button type="button" className="lc-unit-row" aria-expanded={unitOpen} onClick={() => toggleUnit(unit.index)}>
                          <span className="lc-unit-icon" aria-hidden="true"><UnitIcon size={19} strokeWidth={1.7} /></span>
                          <span className="lc-unit-copy">
                            <span className="lc-unit-number">UNIT {Number(unit.index)}</span>
                            <span className="lc-unit-name">{unit.name}</span>
                          </span>
                          <span className="lc-unit-count">{unitTotal} {unitTotal === 1 ? 'paper' : 'papers'}</span>
                          <ChevronRight size={15} className="lc-disclosure" data-open={unitOpen ? 'true' : 'false'} aria-hidden="true" />
                        </button>
                        <AnimatePresence initial={false}>
                          {unitOpen && (
                            <motion.div key={unit.index + '-papers'} initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.2, ease: [0.2, 0.7, 0.2, 1] }} className="lc-paper-list" aria-label={unit.name + ' papers'}>
                              {unitPapers.map((candidate) => {
                                const active = candidate.href === paper.href
                                return (
                                  <button key={candidate.href} ref={active ? activeRowRef : undefined} type="button" onClick={() => (active ? onClose() : onSwitch(candidate))} className="lc-paper-row" data-active={active ? 'true' : 'false'} aria-current={active ? 'page' : undefined} title={active ? 'Currently open' : 'Open ' + candidate.code + ' ' + candidate.session}>
                                    <span className="lc-paper-icon" aria-hidden="true"><FileText size={15} strokeWidth={1.7} /></span>
                                    <span className="lc-paper-copy">
                                      <span className="lc-paper-session">{filtering ? <Highlight text={candidate.session} query={query} /> : candidate.session}</span>
                                      <span className="lc-paper-meta"><span>{candidate.variant.title.split(' · ')[0]}</span><span aria-hidden="true">·</span><span>{candidate.variant.spec}</span><span aria-hidden="true">·</span><span>{candidate.code}</span><span aria-hidden="true">·</span><span>{candidate.pages} pages</span></span>
                                    </span>
                                    {active && <span className="lc-paper-active">OPEN</span>}
                                  </button>
                                )
                              })}
                            </motion.div>
                          )}
                        </AnimatePresence>
                      </section>
                    )
                  })}
                  {filtering && totalMatches === 0 && (
                    <div className="lc-empty">
                      <Search size={20} aria-hidden="true" />
                      <p>No papers found</p>
                      <span>Try a year, exam session or paper code.</span>
                      <button type="button" onClick={clearQuery}>Clear search</button>
                    </div>
                  )}
                </div>
              </div>
            </main>

            <footer className="lc-footer">
              <button type="button" onClick={onCloseReader} className="lc-back">
                <ArrowLeft size={14} aria-hidden="true" />
                Back to archive
              </button>
            </footer>
          </motion.aside>
        </>
      )}
    </AnimatePresence>,
    portalRoot,
  )
}
