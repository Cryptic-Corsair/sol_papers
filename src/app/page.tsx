'use client'

import { useCallback, useEffect, useState } from 'react'
import TopNav from '@/components/workspace/TopNav'
import HeroCard from '@/components/workspace/HeroCard'
import UnitCard from '@/components/workspace/UnitCard'
import Footer from '@/components/workspace/Footer'
import { PaperReader } from '@/components/workspace/PaperReader'
import { SearchModal } from '@/components/workspace/SearchModal'
import { AboutModal } from '@/components/workspace/AboutModal'
import { THEMES, type ThemeId } from '@/components/workspace/themes'
import VariantCapsule, { type VariantOption } from '@/components/workspace/VariantCapsule'
import { UNITS, type Paper, type Variant } from '@/lib/papers'

const THEME_KEY = 'sp-theme'
const RECENT_KEY = 'sp-recent-papers'
const RECENT_KEPT = 8

function loadInitialTheme(): ThemeId {
  if (typeof window === 'undefined') return 'dune'
  try {
    const saved = window.localStorage.getItem(THEME_KEY)
    return THEMES.some((t) => t.id === saved) ? (saved as ThemeId) : 'dune'
  } catch {
    return 'dune'
  }
}

function variantOptions(variants: Variant[]): VariantOption[] {
  return variants.map((v) => ({ id: v.id, label: v.spec, sub: v.code }))
}

// Quick lookup from a paper href to its enriched record.
const ALL_PAPERS_BY_HREF = new Map(
  UNITS.flatMap((u) => u.variants.flatMap((v) => v.papers.map((p) => [p.href, p] as const))),
)

/*
 * Remember the order papers are opened (newest first, deduped). The
 * search palette turns this into its “Recent” launchpad. Purely a
 * nicety — storage failures must never block opening a paper.
 */
function pushRecent(href: string) {
  try {
    let prev: string[] = []
    const raw = window.localStorage.getItem(RECENT_KEY)
    if (raw) {
      const parsed: unknown = JSON.parse(raw)
      if (Array.isArray(parsed)) prev = parsed.filter((h): h is string => typeof h === 'string')
    }
    window.localStorage.setItem(
      RECENT_KEY,
      JSON.stringify([href, ...prev.filter((h) => h !== href)].slice(0, RECENT_KEPT)),
    )
  } catch {
    /* ignore */
  }
}

export default function Home() {
  // Keep the server and hydration render on the same deterministic theme.
  // The root layout's early script has already applied the stored palette to
  // <html>, so resolving local storage after hydration does not flash Dune.
  const [theme, setTheme] = useState<ThemeId>('dune')
  const [themeReady, setThemeReady] = useState(false)
  const [open, setOpen] = useState<Paper | null>(null)
  const [searchOpen, setSearchOpen] = useState(false)
  const [aboutOpen, setAboutOpen] = useState(false)
  // Active variant index, tracked per unit section.
  const [variantIdx, setVariantIdx] = useState<Record<string, number>>({ '01': 0, '02': 0 })

  // Resolve the saved homepage palette after hydration. The matching inline
  // script in layout.tsx applies it before first paint; this state update
  // keeps React's server and client markup deterministic.
  useEffect(() => {
    const initial = loadInitialTheme()
    document.documentElement.dataset.theme = initial
    setTheme(initial)
    setThemeReady(true)
  }, [])

  // Persist deliberate theme changes only after the initial palette is read.
  useEffect(() => {
    if (!themeReady) return
    document.documentElement.dataset.theme = theme
    try {
      window.localStorage.setItem(THEME_KEY, theme)
    } catch {
      /* appearance still works for this session */
    }
  }, [theme, themeReady])

  // Ctrl/Cmd+K toggles the paper index from anywhere on the page.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setSearchOpen((open) => !open)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const openPaper = useCallback((href: string) => {
    pushRecent(href)
    setOpen(ALL_PAPERS_BY_HREF.get(href) ?? null)
  }, [])

  const jumpTo = useCallback((id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [])

  return (
    <div className="flex min-h-dvh flex-col font-sans text-ink">
      <TopNav
        theme={theme}
        onTheme={setTheme}
        onSearch={() => setSearchOpen(true)}
        onAbout={() => setAboutOpen(true)}
        onJump={jumpTo}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-5 pt-10 sm:px-8 sm:pt-14">
        <HeroCard onBrowse={() => jumpTo('unit-01')} />

        {/* one archive section per unit, each with its own capsule */}
        {UNITS.map((unit) => {
          const idx = variantIdx[unit.index] ?? 0
          const variant = unit.variants[Math.min(idx, unit.variants.length - 1)]
          const solved = unit.variants.reduce((n, v) => n + v.papers.length, 0)
          return (
            <section
              key={unit.index}
              id={`unit-${unit.index}`}
              className="scroll-mt-24 pt-14 sm:pt-20"
              aria-label={`Unit ${unit.index} ${variant.unitName}`}
            >
              <p className="font-display text-xs font-bold tracking-[0.3em] text-muted uppercase">
                Unit {unit.index}
              </p>
              <div className="mt-2 flex flex-wrap items-end justify-between gap-x-4 gap-y-3">
                <h2 className="font-display text-5xl font-semibold tracking-tight text-ink sm:text-6xl">
                  {variant.unitName}
                </h2>
                <p className="font-display text-xs font-bold tracking-[0.25em] text-faint uppercase">
                  {solved} papers
                </p>
              </div>

              <div className="mt-6 sm:mt-7">
                <VariantCapsule
                  options={variantOptions(unit.variants)}
                  active={idx}
                  onChange={(next) =>
                    setVariantIdx((prev) => ({ ...prev, [unit.index]: next }))
                  }
                />
              </div>

              <div key={variant.id} className="animate-fade-up mt-6 sm:mt-8">
                <UnitCard
                  unit={unit}
                  variant={variant}
                  onOpen={(p) => openPaper(p.href)}
                />
              </div>
            </section>
          )
        })}
      </main>

      <Footer
        onSearch={() => setSearchOpen(true)}
        onAbout={() => setAboutOpen(true)}
        onJump={jumpTo}
      />

      {/* Modals */}
      <PaperReader paper={open} onClose={() => setOpen(null)} onSwitchPaper={(p) => openPaper(p.href)} />
      <SearchModal
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        onPick={(href) => openPaper(href)}
      />
      <AboutModal open={aboutOpen} onClose={() => setAboutOpen(false)} onJump={jumpTo} />
    </div>
  )
}
