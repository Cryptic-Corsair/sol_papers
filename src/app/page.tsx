'use client'

import { useCallback, useEffect, useState } from 'react'
import { Download, Loader2 } from 'lucide-react'
import TopNav from '@/components/workspace/TopNav'
import HeroCard from '@/components/workspace/HeroCard'
import UnitCard from '@/components/workspace/UnitCard'
import Footer from '@/components/workspace/Footer'
import { PreviewModal } from '@/components/workspace/PreviewModal'
import { SearchModal } from '@/components/workspace/SearchModal'
import { AboutModal } from '@/components/workspace/AboutModal'
import { THEMES, type ThemeId } from '@/components/workspace/themes'
import VariantCapsule, { type VariantOption } from '@/components/workspace/VariantCapsule'
import { TOTAL_PAPERS, UNITS, type Paper, type Variant } from '@/lib/papers'

const THEME_KEY = 'sp-theme'
const TICKS_KEY = 'sp-ticks'

function loadInitialTheme(): ThemeId {
  if (typeof window === 'undefined') return 'dune'
  const saved = window.localStorage.getItem(THEME_KEY)
  return THEMES.some((t) => t.id === saved) ? (saved as ThemeId) : 'dune'
}

function loadInitialTicks(): Set<string> {
  if (typeof window === 'undefined') return new Set()
  try {
    const raw = window.localStorage.getItem(TICKS_KEY)
    const arr = raw ? (JSON.parse(raw) as string[]) : []
    return new Set(arr)
  } catch {
    return new Set()
  }
}

function variantOptions(variants: Variant[]): VariantOption[] {
  return variants.map((v) => ({ id: v.id, label: v.spec, sub: v.code }))
}

// Quick lookup from a paper href to its enriched record.
const ALL_PAPERS_BY_HREF = new Map(
  UNITS.flatMap((u) => u.variants.flatMap((v) => v.papers.map((p) => [p.href, p] as const))),
)

export default function Home() {
  const [theme, setTheme] = useState<ThemeId>('dune')
  const [ticked, setTicked] = useState<Set<string>>(new Set())
  const [preview, setPreview] = useState<Paper | null>(null)
  const [searchOpen, setSearchOpen] = useState(false)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [zipState, setZipState] = useState('')
  // Active variant index, tracked per unit section.
  const [variantIdx, setVariantIdx] = useState<Record<string, number>>({ '01': 0, '02': 0 })

  // Restore persisted state before first paint where possible (theme + ticks)
  useEffect(() => {
    setTheme(loadInitialTheme())
    setTicked(loadInitialTicks())
  }, [])

  // Reflect theme on <html> and persist it
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    window.localStorage.setItem(THEME_KEY, theme)
  }, [theme])

  // Persist ticks
  useEffect(() => {
    window.localStorage.setItem(TICKS_KEY, JSON.stringify([...ticked]))
  }, [ticked])

  const openPaper = useCallback((href: string) => {
    setPreview(ALL_PAPERS_BY_HREF.get(href) ?? null)
  }, [])

  const toggleTick = useCallback((href: string) => {
    setTicked((prev) => {
      const next = new Set(prev)
      if (next.has(href)) next.delete(href)
      else next.add(href)
      return next
    })
  }, [])

  const tickAll = useCallback((variant: Variant) => {
    setTicked((prev) => {
      const next = new Set(prev)
      const all = variant.papers.every((p) => next.has(p.href))
      if (all) variant.papers.forEach((p) => next.delete(p.href))
      else variant.papers.forEach((p) => next.add(p.href))
      return next
    })
  }, [])

  const jumpTo = useCallback((id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [])

  const downloadSelected = useCallback(async () => {
    if (zipState) return
    const chosen = [...ticked]
    if (chosen.length === 0) return
    try {
      setZipState('PREPARING')
      const JSZip = (await import('jszip')).default
      const zip = new JSZip()
      for (let i = 0; i < chosen.length; i++) {
        setZipState(`FETCHING ${i + 1} OF ${chosen.length}`)
        const res = await fetch(chosen[i])
        if (!res.ok) throw new Error(`fetch failed ${res.status}`)
        const buf = await res.arrayBuffer()
        zip.file(chosen[i].split('/').pop() ?? `paper-${i + 1}.pdf`, buf)
      }
      setZipState('PACKING')
      const blob = await zip.generateAsync({ type: 'blob', compression: 'STORE' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'solved-papers.zip'
      document.body.appendChild(a)
      a.click()
      a.remove()
      setTimeout(() => URL.revokeObjectURL(url), 4000)
      setZipState('')
    } catch {
      setZipState('FAILED · TRY AGAIN')
      setTimeout(() => setZipState(''), 3000)
    }
  }, [ticked, zipState])

  const zipBusy =
    zipState === 'PREPARING' || zipState.startsWith('FETCHING') || zipState === 'PACKING'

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
                  ticked={ticked}
                  onTick={toggleTick}
                  onTickAll={tickAll}
                  onPreview={(p) => openPaper(p.href)}
                />
              </div>
            </section>
          )
        })}
      </main>

      <div className={ticked.size > 0 ? 'pb-28' : ''}>
        <Footer
          onSearch={() => setSearchOpen(true)}
          onAbout={() => setAboutOpen(true)}
          onJump={jumpTo}
        />
      </div>

      {/* Batch bar */}
      {ticked.size > 0 && (
        <div className="pointer-events-none fixed inset-x-0 bottom-5 z-40 flex justify-center px-4">
          <div className="pointer-events-auto flex w-[min(94vw,620px)] items-center gap-3 rounded-3xl border border-ink/10 atmospheric-card px-5 py-4 shadow-[0_24px_60px_-20px_rgba(61,43,31,0.5)] animate-slide-up sm:gap-5 sm:px-7">
            <p className="min-w-0 flex-1 truncate font-sans text-base font-bold text-ink sm:text-lg">
              {zipBusy ? zipState : `${ticked.size} paper${ticked.size === 1 ? '' : 's'} ticked`}
            </p>
            <button
              type="button"
              onClick={() => setTicked(new Set())}
              className="rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98]"
            >
              Clear
            </button>
            <button
              type="button"
              onClick={downloadSelected}
              disabled={zipBusy}
              className="flex items-center gap-2.5 rounded-full bg-ink px-6 py-3 font-display text-sm font-semibold text-paper shadow-[0_10px_24px_-10px_rgba(61,43,31,0.6)] transition-all hover:brightness-110 active:scale-[0.98] disabled:opacity-70"
            >
              {zipBusy ? (
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              ) : (
                <Download className="h-4 w-4" aria-hidden="true" />
              )}
              Download all
            </button>
          </div>
        </div>
      )}

      {/* Modals */}
      <PreviewModal paper={preview} onClose={() => setPreview(null)} />
      <SearchModal
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        onPick={(href) => openPaper(href)}
      />
      <AboutModal open={aboutOpen} onClose={() => setAboutOpen(false)} onJump={jumpTo} />

      {/* Screen-reader announcement for batch selection */}
      <span className="sr-only" aria-live="polite">
        {ticked.size > 0 ? `${ticked.size} papers ticked` : ''}
      </span>
    </div>
  )
}
