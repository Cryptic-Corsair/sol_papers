'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowLeft, Check, Download, Loader2 } from 'lucide-react'
import TopNav from '@/components/workspace/TopNav'
import HeroCard from '@/components/workspace/HeroCard'
import UnitCard from '@/components/workspace/UnitCard'
import Footer from '@/components/workspace/Footer'
import { PreviewModal } from '@/components/workspace/PreviewModal'
import { SearchModal } from '@/components/workspace/SearchModal'
import { AboutModal } from '@/components/workspace/AboutModal'
import { THEMES, type ThemeId } from '@/components/workspace/themes'
import SpecCapsule, { type SpecOption } from '@/components/workspace/SpecCapsule'
import { TOTAL_PAPERS, UNITS, type Paper, type Unit } from '@/lib/papers'

const THEME_KEY = 'sp-theme'
const TICKS_KEY = 'sp-ticks'

const SPEC_LABELS: Record<string, string> = {
  WPH11: 'New spec',
  WPH12: 'Unit 2',
  WPH01: 'Old spec',
  '6PH01': 'GCE',
}

const UNIT_HEADINGS: Record<string, string> = {
  WPH11: 'Unit 1',
  WPH12: 'Unit 2',
  WPH01: 'Unit 1',
  '6PH01': 'Unit 1',
}

const SPEC_OPTIONS: SpecOption[] = UNITS.map((u) => ({
  code: u.code,
  label: SPEC_LABELS[u.code] ?? u.code,
  sub: u.code,
}))

function loadInitialTheme(): ThemeId {
  if (typeof window === 'undefined') return 'classic'
  const saved = window.localStorage.getItem(THEME_KEY)
  return THEMES.some((t) => t.id === saved) ? (saved as ThemeId) : 'classic'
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

export default function Home() {
  const [theme, setTheme] = useState<ThemeId>('classic')
  const [ticked, setTicked] = useState<Set<string>>(new Set())
  const [preview, setPreview] = useState<Paper | null>(null)
  const [searchOpen, setSearchOpen] = useState(false)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [appearanceOpen, setAppearanceOpen] = useState(false)
  const [zipState, setZipState] = useState('')
  const [specIdx, setSpecIdx] = useState(0)

  const activeUnit = UNITS[specIdx] ?? UNITS[0]

  const archiveRef = useRef<HTMLDivElement>(null)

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
    const all = UNITS.flatMap((u) => u.papers)
    const found = all.find((p) => p.href === href) ?? null
    setPreview(found)
  }, [])

  const toggleTick = useCallback((href: string) => {
    setTicked((prev) => {
      const next = new Set(prev)
      if (next.has(href)) next.delete(href)
      else next.add(href)
      return next
    })
  }, [])

  const tickAll = useCallback((unit: Unit) => {
    setTicked((prev) => {
      const next = new Set(prev)
      const all = unit.papers.every((p) => next.has(p.href))
      if (all) unit.papers.forEach((p) => next.delete(p.href))
      else unit.papers.forEach((p) => next.add(p.href))
      return next
    })
  }, [])

  const scrollToArchive = useCallback(() => {
    archiveRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [])

  const pickUnit = useCallback((code: string) => {
    const i = UNITS.findIndex((u) => u.code === code)
    if (i >= 0) setSpecIdx(i)
    document.getElementById('archive')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [])

  const toggleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) void document.documentElement.requestFullscreen()
    else void document.exitFullscreen()
  }, [])

  const openAppearanceFromFooter = useCallback(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' })
    setAppearanceOpen(true)
  }, [])

  // Keyboard shortcuts: ⌘K / Ctrl+K for search, Esc closes panels
  const anyModal = preview !== null || searchOpen || aboutOpen
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setSearchOpen(true)
        return
      }
      if (e.key === 'Escape' && !anyModal) setAppearanceOpen(false)
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [anyModal])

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
        onArchive={scrollToArchive}
        onFullscreen={toggleFullscreen}
        appearanceOpen={appearanceOpen}
        setAppearanceOpen={setAppearanceOpen}
      />

      {/* Back-to-top pill */}
      <div className="mx-auto w-full max-w-7xl px-5 pt-24 sm:px-8 sm:pt-28">
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="inline-flex items-center gap-3 rounded-full border border-ink/10 bg-card px-7 py-4 font-display text-lg font-semibold text-ink shadow-[0_14px_30px_-16px_rgba(61,43,31,0.4)] transition-all hover:-translate-y-0.5 hover:shadow-[0_18px_36px_-16px_rgba(61,43,31,0.45)] active:translate-y-0"
        >
          <ArrowLeft className="h-5 w-5" aria-hidden="true" />
          Back to the top
        </button>
      </div>

      <main className="mx-auto w-full max-w-7xl flex-1 px-5 pt-6 sm:px-8 sm:pt-8">
        <HeroCard onBrowse={scrollToArchive} />

        {/* THE ARCHIVE */}
        <div ref={archiveRef} id="archive" className="scroll-mt-24 pt-14 sm:pt-20">
          <p className="font-display text-xs font-bold tracking-[0.3em] text-muted uppercase">
            The archive
          </p>
          <div className="mt-2 flex flex-wrap items-end justify-between gap-x-4 gap-y-3">
            <h2 className="font-display text-5xl font-semibold tracking-tight text-ink sm:text-6xl">
              {UNIT_HEADINGS[activeUnit.code] ?? 'Unit 1'}
            </h2>
            <p className="font-display text-xs font-bold tracking-[0.25em] text-faint uppercase">
              {TOTAL_PAPERS} solved
            </p>
          </div>

          {/* spec capsule: new spec / Unit 2 / old spec / GCE */}
          <div className="mt-6 sm:mt-7">
            <SpecCapsule options={SPEC_OPTIONS} active={specIdx} onChange={setSpecIdx} />
          </div>

          <div className="mt-6 flex flex-col gap-6 sm:mt-8 sm:gap-8">
            <div key={activeUnit.code} className="animate-fade-up">
              <UnitCard
                unit={activeUnit}
                ticked={ticked}
                tickedCount={activeUnit.papers.filter((p) => ticked.has(p.href)).length}
                allTicked={activeUnit.papers.every((p) => ticked.has(p.href))}
                onTick={toggleTick}
                onTickAll={tickAll}
                onPreview={(p) => openPaper(p.href)}
              />
            </div>
          </div>
        </div>
      </main>

      <Footer
        onSearch={() => setSearchOpen(true)}
        onAppearance={openAppearanceFromFooter}
        onDisclaimer={() => setAboutOpen(true)}
        onPickUnit={pickUnit}
      />

      {/* Batch bar */}
      {ticked.size > 0 && (
        <div className="pointer-events-none fixed inset-x-0 bottom-5 z-40 flex justify-center px-4">
          <div className="pointer-events-auto flex w-[min(94vw,620px)] items-center gap-3 rounded-3xl border border-ink/10 bg-card px-5 py-4 shadow-[0_24px_60px_-20px_rgba(61,43,31,0.5)] animate-slide-up sm:gap-5 sm:px-7">
            <p className="min-w-0 flex-1 truncate font-sans text-lg font-bold text-ink">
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
      <AboutModal open={aboutOpen} onClose={() => setAboutOpen(false)} />

      {/* Selection summary chips row (decorative, mirrors reference footer note) */}
      <span className="sr-only" aria-live="polite">
        {ticked.size > 0 ? `${ticked.size} papers ticked` : ''}
        <Check aria-hidden="true" />
      </span>
    </div>
  )
}
