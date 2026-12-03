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
import { ChevronDown, Library, Search, X } from 'lucide-react'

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
            className="fixed inset-0 z-[114] bg-black/45"
            onClick={onClose}
            aria-hidden="true"
          />
          <motion.aside
            key="lib-panel"
            initial={{ x: -380 }}
            animate={{ x: 0 }}
            exit={{ x: -380 }}
            transition={{ type: 'spring', damping: 32, stiffness: 360 }}
            className="fixed bottom-0 left-0 top-0 z-[115] flex w-[min(92vw,372px)] flex-col border-r border-[var(--r-border)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-2xl"
            style={themeVars}
            role="dialog"
            aria-label="Paper library"
          >
            {/* header */}
            <div className="flex h-[60px] shrink-0 items-center gap-3 border-b border-[var(--r-border)] px-4">
              <span className="grid h-9 w-9 place-items-center rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)] text-[var(--r-text)]">
                <Library size={16} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="font-mono text-[12px] font-bold uppercase tracking-[0.22em] text-[var(--r-text)]">
                  Library
                </p>
                <p className="mt-0.5 truncate font-mono text-[9px] uppercase tracking-[0.14em] text-[var(--r-faint)]">
                  {TOTAL_PAPERS} solved papers · {UNITS.length} units
                </p>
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

            {/* filter */}
            <div className="shrink-0 border-b border-[var(--r-border)] px-3 py-2.5">
              <label className="flex h-10 items-center gap-2.5 rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)] px-3 transition-colors focus-within:border-[var(--r-border-hi)]">
                <Search size={14} className="shrink-0 text-[var(--r-faint)]" />
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && firstMatch) {
                      e.preventDefault()
                      // Enter on the paper already open just closes the
                      // tree — no pointless remount of the reader shell.
                      if (firstMatch.href === paper.href) onClose()
                      else onSwitch(firstMatch)
                    }
                  }}
                  placeholder="Filter by year, month, code…"
                  aria-label="Filter papers"
                  enterKeyHint="search"
                  autoComplete="off"
                  spellCheck={false}
                  className="min-w-0 flex-1 bg-transparent font-mono text-[12px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
                />
                {query && (
                  <button
                    type="button"
                    onClick={clearQuery}
                    aria-label="Clear filter"
                    className="r-ibtn !h-6 !min-w-6 !px-0.5"
                  >
                    <X size={12} />
                  </button>
                )}
              </label>
              {filtering && (
                <p className="px-1.5 pb-0.5 pt-1.5 font-mono text-[10px] tracking-wide text-[var(--r-faint)]" role="status">
                  {totalMatches === 0
                    ? 'NO MATCHES'
                    : `${totalMatches} ${totalMatches === 1 ? 'MATCH' : 'MATCHES'} · ENTER OPENS THE FIRST`}
                </p>
              )}
            </div>

            {/* the tree — fades at the bottom so cut-off cards read as scrollable */}
            <div className="relative min-h-0 flex-1">
              <div className="scroll-thin absolute inset-0 overflow-y-auto px-3 pb-6 pt-3">
              {tree.map(({ unit, groups, total }) => {
                const unitOpen = filtering || expanded.has(unitKey(unit.index))
                const tint = UNIT_TINT[unit.index] ?? 'var(--r-muted)'
                const matched = filtering
                  ? (matchedTree?.find((u) => u.unit.index === unit.index)?.matched ?? 0)
                  : 0
                return (
                  <section
                    key={unit.index}
                    className="r-lib-group"
                    data-open={unitOpen ? 'true' : 'false'}
                  >
                    {/* unit drawer header */}
                    <button
                      type="button"
                      className="r-lib-unit"
                      aria-expanded={unitOpen}
                      onClick={() => toggleFolder(unitKey(unit.index))}
                      aria-label={`Unit ${Number(unit.index)} — ${unit.name}, ${total} ${total === 1 ? 'paper' : 'papers'}`}
                    >
                      <ChevronDown size={15} className="r-lib-chev" data-open={unitOpen ? 'true' : 'false'} aria-hidden="true" />
                      <span
                        className="r-lib-unitbadge"
                        style={{
                          color: tint,
                          borderColor: `color-mix(in srgb, ${tint} 34%, transparent)`,
                          background: `color-mix(in srgb, ${tint} 13%, transparent)`,
                        }}
                        aria-hidden="true"
                      >
                        {String(Number(unit.index)).padStart(2, '0')}
                      </span>
                      <span className="r-lib-unitname">
                        Unit {Number(unit.index)}
                        <span className="r-lib-unitsub">{unit.name}</span>
                      </span>
                      <span
                        className="r-lib-pill"
                        title={filtering ? `${matched} of ${total} papers match` : `${total} ${total === 1 ? 'paper' : 'papers'}`}
                      >
                        {filtering ? `${matched}/${total}` : `${total} ${total === 1 ? 'paper' : 'papers'}`}
                      </span>
                    </button>

                    {/* years */}
                    <Reveal open={unitOpen}>
                      <div className="r-lib-years">
                        {groups.map((group) => {
                          const yearOpen = filtering || expanded.has(yearKey(unit.index, group.year))
                          return (
                            <div key={group.year}>
                              <button
                                type="button"
                                className="r-lib-year"
                                aria-expanded={yearOpen}
                                onClick={() => toggleFolder(yearKey(unit.index, group.year))}
                                aria-label={`${group.year}, ${group.papers.length} ${group.papers.length === 1 ? 'paper' : 'papers'}`}
                              >
                                <ChevronDown size={14} className="r-lib-chev" data-open={yearOpen ? 'true' : 'false'} aria-hidden="true" />
                                <span className="r-lib-yearlabel">
                                  {filtering ? <Hi text={String(group.year)} query={query} /> : group.year}
                                </span>
                                <span className="r-lib-pill" title={`${group.papers.length} ${group.papers.length === 1 ? 'paper' : 'papers'}`}>
                                  {group.papers.length}
                                </span>
                              </button>

                              {/* papers */}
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
                                        title={active ? 'Reading this paper' : `Open ${p.code} ${p.session}`}
                                      >
                                        <span className="r-lib-sess">
                                          {filtering ? <Hi text={p.session} query={query} /> : p.session}
                                        </span>
                                        <span className="r-lib-side">
                                          {active ? (
                                            <span className="r-lib-now">Reading</span>
                                          ) : (
                                            <>
                                              <span className="r-lib-code">{p.variant.code}</span>
                                              <span className="r-lib-dim">{p.pages}p</span>
                                            </>
                                          )}
                                        </span>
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
                <div className="flex flex-col items-center px-4 py-10 text-center">
                  <span className="grid h-11 w-11 place-items-center rounded-xl border border-[var(--r-border)] bg-[var(--r-panel-hi)]">
                    <Search size={18} className="text-[var(--r-faint)]" aria-hidden="true" />
                  </span>
                  <p className="mt-3 text-[13.5px] font-semibold text-[var(--r-text)]">
                    Nothing matches “{query.trim()}”
                  </p>
                  <p className="mt-1 text-[12px] leading-relaxed text-[var(--r-muted)]">
                    Try a year, a month or a code — “2019”, “jan”, “wph01”, “unit 1”.
                  </p>
                  <button type="button" onClick={clearQuery} className="r-chip mt-4">
                    Clear the filter
                  </button>
                </div>
              )}
              </div>
              <div
                className="pointer-events-none absolute inset-x-0 bottom-0 h-12 bg-gradient-to-t from-[var(--r-chrome)] to-transparent"
                aria-hidden="true"
              />
            </div>

            <div className="shrink-0 border-t border-[var(--r-border)] p-3">
              <button type="button" className="r-chip w-full justify-start" onClick={onCloseReader}>
                <X size={14} />
                Close the reader — back to the archive
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>,
    portalRoot,
  )
}
