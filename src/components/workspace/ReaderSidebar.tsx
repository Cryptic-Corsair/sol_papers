'use client'

/*
 * Library archive hierarchy:
 * Physics unit → exam year → solved paper.
 *
 * Years are derived from each paper's session label. The paper archive
 * and its URLs remain owned by lib/papers.
 */

import { useEffect, useMemo, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { ALL_PAPERS, TOTAL_PAPERS, UNITS, type Paper, type Unit } from '@/lib/papers'
import type { IndexedPaper } from '@/lib/paper-search'
import { highlightTokens, matchesPaper, paperYear, sortPapers, tokenize } from '@/lib/paper-search'
import {
  ArrowLeft,
  ChevronRight,
  Folder,
  FolderOpen,
  Search,
  X,
} from 'lucide-react'

type YearEntry = { year: number; papers: IndexedPaper[] }
type UnitEntry = { unit: Unit; papers: IndexedPaper[]; years: YearEntry[] }

function groupPapersByYear(papers: IndexedPaper[]): YearEntry[] {
  const groups = new Map<number, IndexedPaper[]>()
  for (const candidate of sortPapers(papers)) {
    const year = paperYear(candidate.session)
    const current = groups.get(year) ?? []
    current.push(candidate)
    groups.set(year, current)
  }
  return [...groups.entries()]
    .map(([year, yearPapers]) => ({ year, papers: yearPapers }))
    .sort((a, b) => b.year - a.year)
}

const UNIT_ENTRIES: UnitEntry[] = UNITS.map((unit) => {
  const papers = sortPapers(ALL_PAPERS.filter((paper) => paper.unit.index === unit.index))
  return { unit, papers, years: groupPapersByYear(papers) }
}).filter((entry) => entry.papers.length > 0)

const UNIT_BY_HREF = new Map(ALL_PAPERS.map((paper) => [paper.href, paper.unit.index]))
const YEAR_BY_HREF = new Map(ALL_PAPERS.map((paper) => [paper.href, paperYear(paper.session)]))
const yearKey = (unitIndex: string, year: number) => unitIndex + '::' + year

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
  theme,
}: {
  open: boolean
  paper: Paper
  onSwitch: (paper: Paper) => void
  onClose: () => void
  onCloseReader: () => void
  theme: 'light' | 'dark' | 'system' | 'graphite' | 'midnight' | 'forest' | 'ocean' | 'plum' | 'dune' | 'mono'
}) {
  const currentUnit = UNIT_BY_HREF.get(paper.href) ?? UNITS[0]?.index ?? '01'
  const currentYear = YEAR_BY_HREF.get(paper.href) ?? 0

  const [query, setQuery] = useState('')
  const [openUnits, setOpenUnits] = useState<Set<string>>(
    () => new Set([currentUnit]),
  )
  const [openYears, setOpenYears] = useState<Set<string>>(
    () => new Set(currentYear ? [yearKey(currentUnit, currentYear)] : []),
  )
  const [portalRoot, setPortalRoot] = useState<HTMLElement | null>(null)
  const activeRowRef = useRef<HTMLButtonElement | null>(null)
  const inputRef = useRef<HTMLInputElement | null>(null)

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

  // Keep the selected paper's unit and year visible as the reader changes papers.
  useEffect(() => {
    const unitIndex = UNIT_BY_HREF.get(paper.href)
    const year = YEAR_BY_HREF.get(paper.href)
    if (unitIndex) setOpenUnits((current) => new Set(current).add(unitIndex))
    if (unitIndex && year) {
      setOpenYears((current) => new Set(current).add(yearKey(unitIndex, year)))
    }
  }, [paper.href])

  const tokens = useMemo(() => tokenize(query), [query])
  const filtering = tokens.length > 0

  const visibleUnits = useMemo(() => UNIT_ENTRIES.map((entry) => {
    const papers = filtering
      ? entry.papers.filter((candidate) => matchesPaper(candidate, tokens))
      : entry.papers
    return { ...entry, papers, years: groupPapersByYear(papers) }
  }).filter((entry) => entry.papers.length > 0), [filtering, tokens])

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

  const toggleYear = (key: string) => {
    setOpenYears((current) => {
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
            transition={{ duration: 0.24, ease: [0.22, 1, 0.36, 1] }}
            className="fixed inset-0 z-[114] bg-black/40"
            onClick={onClose}
            aria-hidden="true"
          />

          <motion.aside
            key="lc-library"
            initial={{ x: -390 }}
            animate={{ x: 0 }}
            exit={{ x: -390 }}
            transition={{ type: 'spring', damping: 30, stiffness: 300, mass: 0.9 }}
            className="r-library-cloud fixed bottom-0 left-0 top-0 z-[115] flex w-[min(90vw,380px)] flex-col shadow-2xl" data-rtheme={theme === "system" ? "dark" : theme} data-theme={theme === "system" ? "dark" : theme}
            role="dialog"
            aria-label="Paper library"
          >
            <header className="lc-header">
              <div className="lc-brandmark" aria-hidden="true">
                <Folder size={19} strokeWidth={1.7} />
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
                  {visibleUnits.map(({ unit, papers: unitPapers, years }) => {
                    const unitOpen = filtering || openUnits.has(unit.index)
                    const unitTotal = unitPapers.length
                    const UnitFolder = unitOpen ? FolderOpen : Folder
                    return (
                      <motion.section
                        key={unit.index}
                        layout
                        transition={{ layout: { duration: 0.32, ease: [0.22, 1, 0.36, 1] } }}
                        className="lc-unit-card"
                        data-unit={unit.index}
                        data-open={unitOpen ? 'true' : 'false'}
                      >
                        <button type="button" className="lc-unit-row" aria-expanded={unitOpen} onClick={() => toggleUnit(unit.index)}>
                          <span className="lc-unit-icon" aria-hidden="true"><UnitFolder size={21} strokeWidth={1.65} /></span>
                          <span className="lc-unit-copy">
                            <span className="lc-unit-number">UNIT {Number(unit.index)}</span>
                            <span className="lc-unit-name">{unit.name}</span>
                          </span>
                          <span className="lc-unit-count">{unitTotal} {unitTotal === 1 ? 'paper' : 'papers'}</span>
                          <ChevronRight size={16} className="lc-disclosure" data-open={unitOpen ? 'true' : 'false'} aria-hidden="true" />
                        </button>
                        <AnimatePresence initial={false}>
                          {unitOpen && (
                            <motion.div
                              key={unit.index + '-years'}
                              initial={{ height: 0, opacity: 0 }}
                              animate={{ height: 'auto', opacity: 1 }}
                              exit={{ height: 0, opacity: 0 }}
                              transition={{ duration: 0.32, ease: [0.22, 1, 0.36, 1] }}
                              className="lc-year-list"
                              aria-label={unit.name + ' exam years'}
                            >
                              {years.map(({ year, papers: yearPapers }) => {
                                const key = yearKey(unit.index, year)
                                const yearOpen = filtering || openYears.has(key)
                                const shortYear = year > 0 ? String(year).slice(-2) : '—'
                                const yearLabel = year > 0 ? String(year) : 'Undated'
                                return (
                                  <motion.section
                                    key={key}
                                    layout
                                    transition={{ layout: { duration: 0.28, ease: [0.22, 1, 0.36, 1] } }}
                                    className="lc-year-card"
                                    data-open={yearOpen ? 'true' : 'false'}
                                  >
                                    <button
                                      type="button"
                                      className="lc-year-row"
                                      aria-label={yearLabel + ', ' + yearPapers.length + (yearPapers.length === 1 ? ' paper' : ' papers')}
                                      aria-expanded={yearOpen}
                                      onClick={() => toggleYear(key)}
                                    >
                                      <span className="lc-year-mark" aria-hidden="true">{shortYear}</span>
                                      <span className="lc-year-copy">
                                        <span className="lc-year-title">{yearLabel}</span>
                                        <span className="lc-year-count">{yearPapers.length} {yearPapers.length === 1 ? 'paper' : 'papers'}</span>
                                      </span>
                                      <ChevronRight size={15} className="lc-disclosure" data-open={yearOpen ? 'true' : 'false'} aria-hidden="true" />
                                    </button>
                                    <AnimatePresence initial={false}>
                                      {yearOpen && (
                                        <motion.div
                                          key={key + '-papers'}
                                          initial={{ height: 0, opacity: 0 }}
                                          animate={{ height: 'auto', opacity: 1 }}
                                          exit={{ height: 0, opacity: 0 }}
                                          transition={{ duration: 0.3, ease: [0.22, 1, 0.36, 1] }}
                                          className="lc-paper-list"
                                          aria-label={yearLabel + ' papers'}
                                        >
                                          {yearPapers.map((candidate, index) => {
                                            const active = candidate.href === paper.href
                                            return (
                                              <motion.button
                                                key={candidate.href}
                                                ref={active ? activeRowRef : undefined}
                                                type="button"
                                                onClick={() => (active ? onClose() : onSwitch(candidate))}
                                                className="lc-paper-row"
                                                data-active={active ? 'true' : 'false'}
                                                aria-current={active ? 'page' : undefined}
                                                title={active ? 'Currently open' : 'Open ' + candidate.code + ' ' + candidate.session}
                                                initial={{ opacity: 0, y: 7 }}
                                                animate={{ opacity: 1, y: 0 }}
                                                whileTap={{ scale: 0.99 }}
                                                transition={{ duration: 0.24, delay: Math.min(index * 0.025, 0.12), ease: [0.22, 1, 0.36, 1] }}
                                                layout
                                              >
                                                <span className="lc-paper-copy">
                                                  <span className="lc-paper-session">{filtering ? <Highlight text={candidate.session} query={query} /> : candidate.session}</span>
                                                  <span className="lc-paper-meta">
                                                    <span>{candidate.variant.title.split(' · ')[0]}</span>
                                                    <span aria-hidden="true">·</span>
                                                    <span>{candidate.variant.spec}</span>
                                                    <span aria-hidden="true">·</span>
                                                    <span>{candidate.code}</span>
                                                    <span aria-hidden="true">·</span>
                                                    <span>{candidate.pages} pages</span>
                                                  </span>
                                                </span>
                                                {active && <span className="lc-paper-active">OPEN</span>}
                                              </motion.button>
                                            )
                                          })}
                                        </motion.div>
                                      )}
                                    </AnimatePresence>
                                  </motion.section>
                                )
                              })}
                            </motion.div>
                          )}
                        </AnimatePresence>
                      </motion.section>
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
