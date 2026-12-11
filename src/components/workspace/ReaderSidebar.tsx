'use client'

/*
 * Library navigation.
 *
 * Units are switched as sections, not nested as folders. Within a unit,
 * every paper is listed under its exam year. Search remains global so a
 * student can find a paper without first choosing the right unit.
 */

import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { ALL_PAPERS, TOTAL_PAPERS, UNITS, type Paper, type Unit } from '@/lib/papers'
import type { IndexedPaper } from '@/lib/paper-search'
import { highlightTokens, matchesPaper, paperYear, sortPapers, tokenize } from '@/lib/paper-search'
import { ArrowLeft, FileText, Folder, FolderOpen, Search, X } from 'lucide-react'

type YearGroup = { year: number; papers: IndexedPaper[] }
type UnitTree = { unit: Unit; groups: YearGroup[]; total: number }

const TREE: UnitTree[] = UNITS.map((unit) => {
  const papers = sortPapers(ALL_PAPERS.filter((p) => p.unit.index === unit.index))
  const byYear = new Map<number, IndexedPaper[]>()

  for (const paper of papers) {
    const year = paperYear(paper.session)
    const group = byYear.get(year)
    if (group) group.push(paper)
    else byYear.set(year, [paper])
  }

  return {
    unit,
    total: papers.length,
    groups: [...byYear.entries()]
      .sort((a, b) => b[0] - a[0])
      .map(([year, yearPapers]) => ({ year, papers: yearPapers })),
  }
})

const UNIT_INDEX_BY_HREF = new Map(ALL_PAPERS.map((entry) => [entry.href, entry.unit.index]))

const THEME_VARS = [
  '--r-chrome',
  '--r-chrome-2',
  '--r-panel',
  '--r-panel-hi',
  '--r-border',
  '--r-border-hi',
  '--r-text',
  '--r-muted',
  '--r-faint',
  '--r-accent',
  '--r-accent-ink',
] as const

function Hi({ text, query }: { text: string; query: string }) {
  const parts = highlightTokens(text, query)
  return (
    <>
      {parts.map((part, index) =>
        part.hit
          ? <mark key={index} className="r-hl">{part.text}</mark>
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
  const [query, setQuery] = useState('')
  const [openUnits, setOpenUnits] = useState<Set<string>>(
    () => new Set([UNIT_INDEX_BY_HREF.get(paper.href) ?? TREE[0]?.unit.index ?? '01']),
  )
  const [openYears, setOpenYears] = useState<Set<string>>(() => {
    const unitIndex = UNIT_INDEX_BY_HREF.get(paper.href) ?? TREE[0]?.unit.index ?? '01'
    const activeUnit = TREE.find((entry) => entry.unit.index === unitIndex)
    const activeYear = activeUnit?.groups.find((group) =>
      group.papers.some((candidate) => candidate.href === paper.href),
    )?.year
    return new Set(activeYear === undefined ? [] : [`${unitIndex}-${activeYear}`])
  })
  const [portalRoot, setPortalRoot] = useState<HTMLElement | null>(null)
  const [themeVars, setThemeVars] = useState<CSSProperties>({})
  const activeRowRef = useRef<HTMLButtonElement | null>(null)
  const inputRef = useRef<HTMLInputElement | null>(null)

  useEffect(() => {
    const resolve = () => {
      setPortalRoot((document.fullscreenElement as HTMLElement | null) ?? document.body)
    }
    resolve()
    document.addEventListener('fullscreenchange', resolve)
    return () => document.removeEventListener('fullscreenchange', resolve)
  }, [])

  useEffect(() => {
    const reader = document.querySelector('.paper-reader')
    if (!reader) return

    const sync = () => {
      const computed = window.getComputedStyle(reader)
      const next: Record<string, string> = {}
      for (const name of THEME_VARS) next[name] = computed.getPropertyValue(name).trim()
      setThemeVars(next)
    }

    sync()
    const observer = new MutationObserver(sync)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme', 'class', 'style'] })
    return () => observer.disconnect()
  }, [])

  // Keep the current paper's unit and year open when navigating between papers.
  useEffect(() => {
    const unitIndex = UNIT_INDEX_BY_HREF.get(paper.href) ?? TREE[0]?.unit.index ?? '01'
    const activeUnit = TREE.find((entry) => entry.unit.index === unitIndex)
    const activeYear = activeUnit?.groups.find((group) =>
      group.papers.some((candidate) => candidate.href === paper.href),
    )?.year

    setOpenUnits((current) => new Set(current).add(unitIndex))
    if (activeYear !== undefined) {
      setOpenYears((current) => new Set(current).add(`${unitIndex}-${activeYear}`))
    }
  }, [paper.href])

  const tokens = useMemo(() => tokenize(query), [query])
  const filtering = tokens.length > 0

  const visibleTree = useMemo(() => {
    return TREE.map(({ unit, groups, total }) => ({
      unit,
      total,
      groups: groups
        .map((group) => ({
          ...group,
          papers: filtering
            ? group.papers.filter((candidate) => matchesPaper(candidate, tokens))
            : group.papers,
        }))
        .filter((group) => group.papers.length > 0),
    })).filter((entry) => entry.groups.length > 0)
  }, [filtering, tokens])

  const totalMatches = visibleTree.reduce(
    (count, entry) => count + entry.groups.reduce((sum, group) => sum + group.papers.length, 0),
    0,
  )
  const firstMatch = visibleTree[0]?.groups[0]?.papers[0] ?? null

  useEffect(() => {
    if (!open) return
    const frame = requestAnimationFrame(() => activeRowRef.current?.scrollIntoView({ block: 'nearest' }))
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

  const toggleUnit = (unitIndex: string) => {
    setOpenUnits((current) => {
      const next = new Set(current)
      if (next.has(unitIndex)) next.delete(unitIndex)
      else next.add(unitIndex)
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
            key="lib-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.16 }}
            className="fixed inset-0 z-[114] bg-black/20"
            onClick={onClose}
            aria-hidden="true"
          />

          <motion.aside
            key="lib-panel"
            initial={{ x: -380 }}
            animate={{ x: 0 }}
            exit={{ x: -380 }}
            transition={{ type: 'spring', damping: 34, stiffness: 380 }}
            className="r-library fixed bottom-0 left-0 top-0 z-[115] flex w-[min(90vw,380px)] flex-col border-r border-[var(--r-border)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-xl"
            style={themeVars}
            role="dialog"
            aria-label="Paper library"
          >
            <header className="r-lib-header">
              <div className="r-lib-headingmark" aria-hidden="true"><FolderOpen size={17} strokeWidth={1.8} /></div>
              <div className="min-w-0 r-lib-headingcopy">
                <h2 className="r-lib-title">Library</h2>
                <p className="r-lib-subtitle">{TOTAL_PAPERS} papers across {UNITS.length} units</p>
              </div>
              <button type="button" onClick={onClose} aria-label="Close the library" title="Close" className="r-ibtn">
                <X size={18} />
              </button>
            </header>

            <div className="r-lib-searchwrap">
              <div className="r-lib-search">
                <Search size={16} className="shrink-0 text-[var(--r-faint)]" aria-hidden="true" />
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
                  placeholder="Search papers, years or codes"
                  aria-label="Search papers"
                  enterKeyHint="search"
                  autoComplete="off"
                  spellCheck={false}
                  className="min-w-0 flex-1 bg-transparent text-[13px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
                />
                {query && (
                  <button type="button" onClick={clearQuery} aria-label="Clear search" className="r-lib-clear">
                    <X size={14} />
                  </button>
                )}
              </div>
              {filtering && (
                <p className="r-lib-filterstatus" role="status" aria-live="polite">
                  {totalMatches} {totalMatches === 1 ? 'matching paper' : 'matching papers'}
                </p>
              )}
            </div>

            <main className="r-lib-main">
              <div className="r-lib-scroll scroll-thin">
                {visibleTree.map(({ unit, groups, total }) => {
                  const unitOpen = filtering || openUnits.has(unit.index)
                  const unitMatchCount = groups.reduce((sum, group) => sum + group.papers.length, 0)

                  return (
                    <section key={unit.index} className="r-lib-unitcard" data-unit={unit.index}>
                      <button
                        type="button"
                        className="r-lib-unitrow"
                        aria-expanded={unitOpen}
                        onClick={() => toggleUnit(unit.index)}
                      >
                        <span className="r-lib-chevron" data-open={unitOpen ? 'true' : 'false'} aria-hidden="true" />
                        <span className="r-lib-uniticon" aria-hidden="true">{unitOpen ? <FolderOpen size={18} strokeWidth={1.8} /> : <Folder size={18} strokeWidth={1.8} />}</span>
                        <span className="r-lib-unitcopy">
                          <span className="r-lib-unitname">Unit {Number(unit.index)}</span>
                          <span className="r-lib-unitsub">{unit.name}</span>
                        </span>
                        <span className="r-lib-count">{filtering ? `${unitMatchCount} / ${total}` : `${total} papers`}</span>
                      </button>

                      {unitOpen && (
                        <div className="r-lib-unitcontent">
                          {groups.map((group) => {
                            const yearKey = `${unit.index}-${group.year}`
                            const yearOpen = filtering || openYears.has(yearKey)
                            return (
                              <section key={group.year} className="r-lib-yeargroup">
                                <button
                                  type="button"
                                  className="r-lib-yearrow"
                                  aria-expanded={yearOpen}
                                  onClick={() => toggleYear(yearKey)}
                                >
                                  <span className="r-lib-chevron r-lib-yearchevron" data-open={yearOpen ? 'true' : 'false'} aria-hidden="true" />
                                  <span className="r-lib-yearicon" aria-hidden="true">{yearOpen ? <FolderOpen size={15} strokeWidth={1.8} /> : <Folder size={15} strokeWidth={1.8} />}</span>
                                  <span className="r-lib-yearlabel">
                                    {filtering ? <Hi text={String(group.year)} query={query} /> : group.year}
                                  </span>
                                  <span className="r-lib-count">{group.papers.length}</span>
                                </button>

                                {yearOpen && (
                                  <div className="r-lib-papers">
                                    {group.papers.map((candidate) => {
                                      const active = candidate.href === paper.href
                                      return (
                                        <button
                                          key={candidate.href}
                                          ref={active ? activeRowRef : undefined}
                                          type="button"
                                          onClick={() => (active ? onClose() : onSwitch(candidate))}
                                          className="r-lib-paper"
                                          data-active={active ? 'true' : 'false'}
                                          aria-current={active ? 'page' : undefined}
                                          title={active ? 'Currently open' : `Open ${candidate.code} ${candidate.session}`}
                                        >
                                          <span className="r-lib-fileicon" aria-hidden="true"><FileText size={14} strokeWidth={1.8} /></span>
                                          <span className="r-lib-papercopy">
                                            <span className="r-lib-papername">
                                              {filtering ? <Hi text={candidate.session} query={query} /> : candidate.session}
                                            </span>
                                            <span className="r-lib-papermeta">
                                              <span>{candidate.variant.code}</span>
                                              <span aria-hidden="true">·</span>
                                              <span>{candidate.pages} pages</span>
                                            </span>
                                          </span>
                                          {active && <span className="r-lib-current">Open</span>}
                                        </button>
                                      )
                                    })}
                                  </div>
                                )}
                              </section>
                            )
                          })}
                        </div>
                      )}
                    </section>
                  )
                })}

                {filtering && totalMatches === 0 && (
                  <div className="r-lib-empty">
                    <p className="r-lib-emptytitle">No papers found</p>
                    <p className="r-lib-emptyhint">Try a year, exam month or paper code.</p>
                    <button type="button" onClick={clearQuery}>Clear search</button>
                  </div>
                )}
              </div>
            </main>

            <footer className="r-lib-footer">
              <button type="button" className="r-lib-back" onClick={onCloseReader}>
                <ArrowLeft size={15} aria-hidden="true" />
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
