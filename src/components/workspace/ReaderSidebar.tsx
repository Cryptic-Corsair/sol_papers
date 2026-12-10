'use client'

/*
 * The library — the reader's paper browser, a three-level folder tree:
 *
 *   Unit 1 · Mechanics & Materials              19
 *     ▾ 2023                                     2
 *         October 2023   [WPH11]  24 pages
 *         June 2023      [WPH11]  28 pages
 *     ▸ 2020 …
 *   Unit 2 · Physics at Work                    12
 *     ▸ 2021 …
 *
 * - Units are the top-level folders, exam years nest inside them and
 *   papers sit inside their year — the way students actually hunt for
 *   a paper ("the January 2020 one").
 * - The unit AND the year of the paper being read start expanded and
 *   the reading row is scrolled into view.
 * - The filter runs through the shared engine (lib/paper-search); while
 *   a filter is active every folder with a match opens by itself and
 *   shows matched/total counts, so the tree always tells the truth.
 * - The panel sits above every other reader chrome (the annotate dock
 *   included), so opening the library never fights for the top layer.
 * - Expand/collapse animates through a CSS grid-rows transition — no
 *   height measuring, and nested levels compose cleanly.
 */

import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { ALL_PAPERS, TOTAL_PAPERS, UNITS, type Paper, type Unit } from '@/lib/papers'
import type { IndexedPaper } from '@/lib/paper-search'
import { highlightTokens, matchesPaper, paperYear, sortPapers, tokenize } from '@/lib/paper-search'
import { ArrowLeft, ChevronRight, FileText, Folder, FolderOpen, Library, Search, X } from 'lucide-react'

const UNIT_TINT: Record<string, string> = {
  '01': '#f59e0b',
  '02': '#10b981',
}

type YearGroup = { year: number; papers: IndexedPaper[] }
type UnitTree = { unit: Unit; groups: YearGroup[]; total: number }

/*
 * The static tree, built once at module load: every unit's papers sorted
 * by session recency, then grouped into descending year folders.
 */
const TREE: UnitTree[] = UNITS.map((unit) => {
  const papers = sortPapers(ALL_PAPERS.filter((p) => p.unit.index === unit.index))
  const byYear = new Map<number, IndexedPaper[]>()
  for (const p of papers) {
    const y = paperYear(p.session)
    const list = byYear.get(y)
    if (list) list.push(p)
    else byYear.set(y, [p])
  }
  const groups: YearGroup[] = [...byYear.entries()]
    .sort((a, b) => b[0] - a[0])
    .map(([year, list]) => ({ year, papers: list }))
  return { unit, groups, total: papers.length }
})

/** href → unit index, so the tree knows which folders to open first. */
const UNIT_INDEX_BY_HREF = new Map(ALL_PAPERS.map((p) => [p.href, p.unit.index]))

const unitKey = (index: string) => index
const yearKey = (index: string, year: number) => `${index}:${year}`

/*
 * The panel portals out of the reader, so it leaves .paper-reader's var
 * scope — mirror the --r-* chrome variables onto it and follow live theme
 * flips (same pattern as ReaderSettings).
 */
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

/** Bolds every substring that survives the current filter query. */
function Hi({ text, query }: { text: string; query: string }) {
  const parts = highlightTokens(text, query)
  return (
    <>
      {parts.map((part, i) =>
        part.hit ? (
          <mark key={i} className="r-hl">{part.text}</mark>
        ) : (
          <span key={i}>{part.text}</span>
        ),
      )}
    </>
  )
}

/** A collapsible block that animates its height via grid rows. */
function Reveal({ open, children }: { open: boolean; children: React.ReactNode }) {
  return (
    <div className="r-lib-anim" data-open={open ? 'true' : 'false'}>
      <div className="r-lib-animinner">{children}</div>
    </div>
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
  // The panel portals to <body>: the annotate dock is a root-level sibling
  // at z-110 while the reader shell is a z-90 stacking context — any z
  // inside it could never rise above the dock. At body level 115 > 110 wins.
  // In fullscreen the dock portals into the fullscreen element, so the
  // library must follow or it would not render at all.
  const [portalRoot, setPortalRoot] = useState<HTMLElement | null>(null)
  useEffect(() => {
    const resolve = () =>
      setPortalRoot((document.fullscreenElement as HTMLElement | null) ?? document.body)
    resolve()
    document.addEventListener('fullscreenchange', resolve)
    return () => document.removeEventListener('fullscreenchange', resolve)
  }, [])

  // Mirror the reader's --r-* theme variables onto the portaled panel.
  const [themeVars, setThemeVars] = useState<CSSProperties>({})
  useEffect(() => {
    const reader = document.querySelector('.paper-reader')
    if (!reader) return
    const sync = () => {
      const computed = window.getComputedStyle(reader)
      const next: Record<string, string> = {}
      for (const name of THEME_VARS) {
        next[name] = computed.getPropertyValue(name).trim()
      }
      setThemeVars(next)
    }
    sync()
    const observer = new MutationObserver(sync)
    observer.observe(reader, { attributes: true, attributeFilter: ['data-rtheme', 'class', 'style'] })
    return () => observer.disconnect()
  }, [])
  // Folder state persists across open/close within this reader session;
  // the unit AND year of the paper being read start expanded.
  const [expanded, setExpanded] = useState<Set<string>>(() => {
    const keys = new Set<string>()
    const index = UNIT_INDEX_BY_HREF.get(paper.href)
    if (index) {
      keys.add(unitKey(index))
      const year = paperYear(paper.session)
      if (year) keys.add(yearKey(index, year))
    }
    return keys
  })
  const activeRowRef = useRef<HTMLButtonElement | null>(null)
  const inputRef = useRef<HTMLInputElement | null>(null)

  const tokens = useMemo(() => tokenize(query), [query])
  const filtering = tokens.length > 0

  // While filtering: units/years keep only their matched papers, with
  // per-folder matched/total counts. Derived on every render pass, so it
  // can never drift from the query.
  const matchedTree = useMemo(() => {
    if (!filtering) return null
    return TREE.map(({ unit, groups, total }) => {
      const hits = groups
        .map((g) => ({ ...g, papers: g.papers.filter((p) => matchesPaper(p, tokens)) }))
        .filter((g) => g.papers.length > 0)
      return { unit, groups: hits, total, matched: hits.reduce((n, g) => n + g.papers.length, 0) }
    }).filter((u) => u.matched > 0)
  }, [filtering, tokens])

  const totalMatches = matchedTree?.reduce((n, u) => n + u.matched, 0) ?? 0

  // Best match for Enter-in-the-filter.
  const firstMatch = useMemo(() => {
    if (!matchedTree || matchedTree.length === 0) return null
    return matchedTree[0].groups[0]?.papers[0] ?? null
  }, [matchedTree])

  // Opening the library: make sure the paper being read is visible.
  useEffect(() => {
    if (!open) return
    const id = requestAnimationFrame(() => activeRowRef.current?.scrollIntoView({ block: 'nearest' }))
    return () => cancelAnimationFrame(id)
  }, [open])

  // Fresh open, fresh focus — the field is the whole point of the panel.
  useEffect(() => {
    if (open) {
      const id = requestAnimationFrame(() => inputRef.current?.focus())
      return () => cancelAnimationFrame(id)
    }
  }, [open])

  const toggleFolder = (key: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(key)) next.delete(key)
      else next.add(key)
      return next
    })
  }

  const clearQuery = () => {
    setQuery('')
    inputRef.current?.focus()
  }

  const tree = filtering ? matchedTree! : TREE

  // Pre-hydration there is no portal target; the panel can only be opened
  // by a click, which happens long after mount anyway.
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
            className="fixed inset-0 z-[114] bg-black/35"
            onClick={onClose}
            aria-hidden="true"
          />
          <motion.aside
            key="lib-panel"
            initial={{ x: -352 }}
            animate={{ x: 0 }}
            exit={{ x: -352 }}
            transition={{ type: 'spring', damping: 32, stiffness: 360 }}
            className="fixed bottom-0 left-0 top-0 z-[115] flex w-[min(90vw,344px)] flex-col border-r border-[var(--r-border)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-2xl"
            style={themeVars}
            role="dialog"
            aria-label="Paper library"
          >
            {/* Dropbox-inspired library heading */}
            <div className="r-lib-header">
              <div className="flex min-w-0 flex-1 items-center gap-3">
                <span className="r-lib-brandmark" aria-hidden="true">
                  <Library size={17} />
                </span>
                <div className="min-w-0 flex-1">
                  <h2 className="r-lib-title">Library</h2>
                  <p className="r-lib-subtitle">{TOTAL_PAPERS} solved papers</p>
                </div>
              </div>
              <button
                type="button"
                onClick={onClose}
                aria-label="Close the library"
                title="Close"
                className="r-ibtn"
              >
                <X size={18} />
              </button>
            </div>

            {/* Search stays above the tree, like a file-browser filter. */}
            <div className="r-lib-searchwrap">
              <label className="r-lib-search">
                <Search size={15} className="shrink-0 text-[var(--r-faint)]" aria-hidden="true" />
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && firstMatch) {
                      e.preventDefault()
                      if (firstMatch.href === paper.href) onClose()
                      else onSwitch(firstMatch)
                    }
                  }}
                  placeholder="Search papers, years or codes"
                  aria-label="Search papers"
                  enterKeyHint="search"
                  autoComplete="off"
                  spellCheck={false}
                  className="min-w-0 flex-1 bg-transparent text-[12px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
                />
                {query && (
                  <button
                    type="button"
                    onClick={clearQuery}
                    aria-label="Clear search"
                    className="r-lib-clear"
                  >
                    <X size={13} />
                  </button>
                )}
              </label>
              {filtering && (
                <p className="r-lib-filterstatus" role="status" aria-live="polite">
                  {totalMatches === 0
                    ? 'No matching papers'
                    : \`\${totalMatches} matching \${totalMatches === 1 ? 'paper' : 'papers'} · Enter opens the first\`}
                </p>
              )}
            </div>

            {/* Folder tree */}
            <div className="r-lib-main">
              <div className="r-lib-sectionhead">
                <span>Folders</span>
                <span>{UNITS.length}</span>
              </div>
              <div className="r-lib-scroll scroll-thin">
                {tree.map(({ unit, groups, total }) => {
                  const unitOpen = filtering || expanded.has(unitKey(unit.index))
                  const tint = UNIT_TINT[unit.index] ?? 'var(--r-muted)'
                  const matched = filtering
                    ? (matchedTree?.find((u) => u.unit.index === unit.index)?.matched ?? 0)
                    : 0
                  return (
                    <section key={unit.index} className="r-lib-group">
                      <button
                        type="button"
                        className="r-lib-unit"
                        aria-expanded={unitOpen}
                        onClick={() => toggleFolder(unitKey(unit.index))}
                        aria-label={\`Unit \${Number(unit.index)} — \${unit.name}, \${total} \${total === 1 ? 'paper' : 'papers'}\`}
                      >
                        <ChevronRight
                          size={15}
                          className="r-lib-disclosure"
                          data-open={unitOpen ? 'true' : 'false'}
                          aria-hidden="true"
                        />
                        <span className="r-lib-folder" style={{ color: tint }} aria-hidden="true">
                          {unitOpen ? <FolderOpen size={18} /> : <Folder size={18} />}
                        </span>
                        <span className="r-lib-unitcopy">
                          <span className="r-lib-unitname">Unit {Number(unit.index)}</span>
                          <span className="r-lib-unitsub">{unit.name}</span>
                        </span>
                        <span
                          className="r-lib-count"
                          title={filtering ? \`\${matched} of \${total} papers match\` : \`\${total} papers\`}
                        >
                          {filtering ? \`\${matched}/\${total}\` : total}
                        </span>
                      </button>

                      <Reveal open={unitOpen}>
                        <div className="r-lib-years">
                          {groups.map((group) => {
                            const yearOpen = filtering || expanded.has(yearKey(unit.index, group.year))
                            return (
                              <div key={group.year} className="r-lib-yeargroup">
                                <button
                                  type="button"
                                  className="r-lib-year"
                                  aria-expanded={yearOpen}
                                  onClick={() => toggleFolder(yearKey(unit.index, group.year))}
                                  aria-label={\`\${group.year}, \${group.papers.length} \${group.papers.length === 1 ? 'paper' : 'papers'}\`}
                                >
                                  <ChevronRight
                                    size={13}
                                    className="r-lib-chev"
                                    data-open={yearOpen ? 'true' : 'false'}
                                    aria-hidden="true"
                                  />
                                  <span className="r-lib-yearfolder" aria-hidden="true">
                                    {yearOpen ? <FolderOpen size={15} /> : <Folder size={15} />}
                                  </span>
                                  <span className="r-lib-yearlabel">
                                    {filtering ? <Hi text={String(group.year)} query={query} /> : group.year}
                                  </span>
                                  <span className="r-lib-count">{group.papers.length}</span>
                                </button>

                                <Reveal open={yearOpen}>
                                  <div className="r-lib-papers">
                                    {group.papers.map((p) => {
                                      const active = p.href === paper.href
                                      return (
                                        <button
                                          key={p.href}
                                          ref={active ? activeRowRef : undefined}
                                          type="button"
                                          onClick={() => (active ? onClose() : onSwitch(p))}
                                          className="r-lib-card"
                                          data-active={active ? 'true' : 'false'}
                                          aria-current={active ? 'page' : undefined}
                                          title={active ? 'Reading this paper' : \`Open \${p.code} \${p.session}\`}
                                        >
                                          <FileText size={16} className="r-lib-fileicon" aria-hidden="true" />
                                          <span className="r-lib-filecopy">
                                            <span className="r-lib-sess">
                                              {filtering ? <Hi text={p.session} query={query} /> : p.session}
                                            </span>
                                            <span className="r-lib-filemeta">
                                              {p.variant.code} <span aria-hidden="true">·</span> {p.pages} pages
                                            </span>
                                          </span>
                                          {active && <span className="r-lib-now">Reading</span>}
                                        </button>
                                      )
                                    })}
                                  </div>
                                </Reveal>
                              </div>
                            )
                          })}
                        </div>
                      </Reveal>
                    </section>
                  )
                })}

                {filtering && totalMatches === 0 && (
                  <div className="r-lib-empty">
                    <Search size={19} aria-hidden="true" />
                    <p>Nothing matches “{query.trim()}”</p>
                    <span>Try a year, month or paper code.</span>
                    <button type="button" onClick={clearQuery}>Clear search</button>
                  </div>
                )}
              </div>
            </div>

            <div className="r-lib-footer">
              <button type="button" className="r-lib-back" onClick={onCloseReader}>
                <ArrowLeft size={15} aria-hidden="true" />
                Back to archive
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>,
    portalRoot,
  )
}
