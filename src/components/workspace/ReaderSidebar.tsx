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
  Folder,
  FolderOpen,
  GraduationCap,
  Library,
  Search,
  Waves,
  X,
} from 'lucide-react'

type UnitEntry = { unit: Unit; papers: IndexedPaper[] }
type QualificationEntry = {
  title: string
  papers: IndexedPaper[]
  units: UnitEntry[]
}

function qualificationName(paper: IndexedPaper): string {
  return paper.variant.title.split(' · ')[0] || 'Other qualification'
}

const QUALIFICATIONS: QualificationEntry[] = Array.from(
  new Set(ALL_PAPERS.map(qualificationName)),
).map((title) => {
  const papers = ALL_PAPERS.filter((paper) => qualificationName(paper) === title)
  const units: UnitEntry[] = UNITS.map((unit) => ({
    unit,
    papers: sortPapers(papers.filter((paper) => paper.unit.index === unit.index)),
  })).filter((entry) => entry.papers.length > 0)

  return { title, papers: sortPapers(papers), units }
})

const QUALIFICATION_BY_HREF = new Map(
  ALL_PAPERS.map((paper) => [paper.href, qualificationName(paper)]),
)
const UNIT_BY_HREF = new Map(ALL_PAPERS.map((paper) => [paper.href, paper.unit.index]))
const unitKey = (qualification: string, unitIndex: string) => qualification + '::' + unitIndex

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
  const currentQualification =
    QUALIFICATION_BY_HREF.get(paper.href) ?? QUALIFICATIONS[0]?.title ?? ''
  const currentUnit = UNIT_BY_HREF.get(paper.href) ?? UNITS[0]?.index ?? '01'

  const [query, setQuery] = useState('')
  const [boardOpen, setBoardOpen] = useState(true)
  const [openQualifications, setOpenQualifications] = useState<Set<string>>(
    () => new Set(currentQualification ? [currentQualification] : []),
  )
  const [openUnits, setOpenUnits] = useState<Set<string>>(
    () => new Set([unitKey(currentQualification, currentUnit)]),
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

  // Follow the paper being read so its qualification and unit stay expanded.
  useEffect(() => {
    const qualification = QUALIFICATION_BY_HREF.get(paper.href)
    const unitIndex = UNIT_BY_HREF.get(paper.href)
    if (qualification) {
      setOpenQualifications((current) => new Set(current).add(qualification))
      if (unitIndex) {
        setOpenUnits((current) => new Set(current).add(unitKey(qualification, unitIndex)))
      }
    }
  }, [paper.href])

  const tokens = useMemo(() => tokenize(query), [query])
  const filtering = tokens.length > 0

  const visibleQualifications = useMemo(() => {
    return QUALIFICATIONS.map((qualification) => {
      const units = qualification.units
        .map((entry) => ({
          ...entry,
          papers: filtering
            ? entry.papers.filter((candidate) => matchesPaper(candidate, tokens))
            : entry.papers,
        }))
        .filter((entry) => entry.papers.length > 0)

      return {
        ...qualification,
        units,
        matchingCount: units.reduce((count, entry) => count + entry.papers.length, 0),
      }
    }).filter((qualification) => qualification.units.length > 0)
  }, [filtering, tokens])

  const totalMatches = visibleQualifications.reduce(
    (count, qualification) => count + qualification.matchingCount,
    0,
  )
  const firstMatch = visibleQualifications[0]?.units[0]?.papers[0] ?? null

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

  const toggleQualification = (title: string) => {
    setOpenQualifications((current) => {
      const next = new Set(current)
      if (next.has(title)) next.delete(title)
      else next.add(title)
      return next
    })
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
            className="r-library-cloud fixed bottom-0 left-0 top-0 z-[115] flex w-[min(90vw,380px)] flex-col text-white shadow-2xl"
            role="dialog"
            aria-label="Paper library"
          >
            <header className="lc-header">
              <div className="lc-brandmark" aria-hidden="true">
                <Library size={18} strokeWidth={1.7} />
              </div>
              <div className="lc-heading">
                <p className="lc-eyebrow">EDEXCEL · PHYSICS</p>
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
                <section className="lc-board">
                  <button
                    type="button"
                    className="lc-board-row"
                    aria-expanded={filtering || boardOpen}
                    onClick={() => setBoardOpen((value) => !value)}
                  >
                    <span className="lc-board-icon" aria-hidden="true">
                      <BookOpen size={18} strokeWidth={1.7} />
                    </span>
                    <span className="lc-board-copy">
                      <span className="lc-board-kicker">EXAM BOARD</span>
                      <span className="lc-board-name">Edexcel</span>
                    </span>
                    <span className="lc-board-count">{filtering ? totalMatches : TOTAL_PAPERS}</span>
                    <ChevronRight
                      size={16}
                      className="lc-disclosure"
                      data-open={filtering || boardOpen ? 'true' : 'false'}
                      aria-hidden="true"
                    />
                  </button>

                  <AnimatePresence initial={false}>
                    {(filtering || boardOpen) && (
                      <motion.div
                        key="lc-board-content"
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.22, ease: [0.2, 0.7, 0.2, 1] }}
                        className="lc-board-content"
                      >
                        {visibleQualifications.map((qualification) => {
                          const qualificationOpen =
                            filtering || openQualifications.has(qualification.title)

                          return (
                            <section key={qualification.title} className="lc-qualification">
                              <button
                                type="button"
                                className="lc-qualification-row"
                                aria-expanded={qualificationOpen}
                                onClick={() => toggleQualification(qualification.title)}
                              >
                                <span className="lc-qualification-icon" aria-hidden="true">
                                  {qualificationOpen
                                    ? <FolderOpen size={17} strokeWidth={1.75} />
                                    : <Folder size={17} strokeWidth={1.75} />}
                                </span>
                                <span className="lc-qualification-copy">
                                  <span className="lc-qualification-name">{qualification.title}</span>
                                  <span className="lc-qualification-sub">Physics papers</span>
                                </span>
                                <span className="lc-qualification-count">
                                  {filtering
                                    ? qualification.matchingCount
                                    : qualification.papers.length}
                                </span>
                                <ChevronRight
                                  size={15}
                                  className="lc-disclosure"
                                  data-open={qualificationOpen ? 'true' : 'false'}
                                  aria-hidden="true"
                                />
                              </button>

                              <AnimatePresence initial={false}>
                                {qualificationOpen && (
                                  <motion.div
                                    key={qualification.title + '-units'}
                                    initial={{ height: 0, opacity: 0 }}
                                    animate={{ height: 'auto', opacity: 1 }}
                                    exit={{ height: 0, opacity: 0 }}
                                    transition={{ duration: 0.2, ease: [0.2, 0.7, 0.2, 1] }}
                                    className="lc-unit-list"
                                  >
                                    {qualification.units.map(({ unit, papers: unitPapers }) => {
                                      const key = unitKey(qualification.title, unit.index)
                                      const unitOpen = filtering || openUnits.has(key)
                                      const unitTotal = unitPapers.length
                                      const UnitIcon = unit.index === '01' ? Atom : Waves

                                      return (
                                        <section
                                          key={unit.index}
                                          className="lc-unit-card"
                                          data-unit={unit.index}
                                          data-open={unitOpen ? 'true' : 'false'}
                                        >
                                          <button
                                            type="button"
                                            className="lc-unit-row"
                                            aria-expanded={unitOpen}
                                            onClick={() => toggleUnit(key)}
                                          >
                                            <span className="lc-unit-icon" aria-hidden="true">
                                              <UnitIcon size={19} strokeWidth={1.65} />
                                            </span>
                                            <span className="lc-unit-copy">
                                              <span className="lc-unit-number">UNIT {Number(unit.index)}</span>
                                              <span className="lc-unit-name">{unit.name}</span>
                                            </span>
                                            <span className="lc-unit-count">
                                              {unitTotal} {unitTotal === 1 ? 'paper' : 'papers'}
                                            </span>
                                            <ChevronRight
                                              size={15}
                                              className="lc-disclosure"
                                              data-open={unitOpen ? 'true' : 'false'}
                                              aria-hidden="true"
                                            />
                                          </button>

                                          <AnimatePresence initial={false}>
                                            {unitOpen && (
                                              <motion.div
                                                key={key + '-papers'}
                                                initial={{ height: 0, opacity: 0 }}
                                                animate={{ height: 'auto', opacity: 1 }}
                                                exit={{ height: 0, opacity: 0 }}
                                                transition={{ duration: 0.2, ease: [0.2, 0.7, 0.2, 1] }}
                                                className="lc-paper-list"
                                                aria-label={unit.name + ' papers'}
                                              >
                                                {unitPapers.map((candidate) => {
                                                  const active = candidate.href === paper.href
                                                  return (
                                                    <button
                                                      key={candidate.href}
                                                      ref={active ? activeRowRef : undefined}
                                                      type="button"
                                                      onClick={() => (active ? onClose() : onSwitch(candidate))}
                                                      className="lc-paper-row"
                                                      data-active={active ? 'true' : 'false'}
                                                      aria-current={active ? 'page' : undefined}
                                                      title={active
                                                        ? 'Currently open'
                                                        : 'Open ' + candidate.code + ' ' + candidate.session}
                                                    >
                                                      <span className="lc-paper-icon" aria-hidden="true">
                                                        <FileText size={14} strokeWidth={1.7} />
                                                      </span>
                                                      <span className="lc-paper-copy">
                                                        <span className="lc-paper-session">
                                                          {filtering
                                                            ? <Highlight text={candidate.session} query={query} />
                                                            : candidate.session}
                                                        </span>
                                                        <span className="lc-paper-meta">
                                                          <span>{candidate.variant.spec}</span>
                                                          <span aria-hidden="true">·</span>
                                                          <span>{candidate.code}</span>
                                                          <span aria-hidden="true">·</span>
                                                          <span>{candidate.pages} pages</span>
                                                        </span>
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
                      </motion.div>
                    )}
                  </AnimatePresence>
                </section>
              </div>
            </main>

            <footer className="lc-footer">
              <button type="button" onClick={onCloseReader} className="lc-back">
                <ArrowLeft size={14} aria-hidden="true" />
                Back to archive
              </button>
              <span className="lc-footer-note">ED EXCEL · PHYSICS</span>
            </footer>
          </motion.aside>
        </>
      )}
    </AnimatePresence>,
    portalRoot,
  )
}
