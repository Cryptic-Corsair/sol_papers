'use client'

import { useCallback, useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import {
  ArrowUp,
  Check,
  Download,
  ExternalLink,
  GraduationCap,
  Info,
  LayoutGrid,
  Library,
  Loader2,
  Maximize2,
  Palette,
  X,
} from 'lucide-react'
import CustomDropdown from '@/components/CustomDropdown'
import { BackgroundPaths } from '@/components/BackgroundPaths'

type Paper = {
  code: string
  session: string
  unit: string
  href: string
  isNew?: boolean
}

type Group = { label: string; papers: Paper[] }

const CURRENT_SPEC: Paper[] = [
  { code: 'WPH11/01', session: 'October 2023', unit: 'Mechanics and Materials', href: '/papers/wph11-2023-oct-solved.pdf' },
  { code: 'WPH11/01', session: 'June 2023', unit: 'Mechanics and Materials', href: '/papers/wph11-2023-june-solved.pdf' },
  { code: 'WPH11/01', session: 'June 2020', unit: 'Mechanics and Materials', href: '/papers/wph11-2020-june-solved.pdf', isNew: true },
  { code: 'WPH11/01', session: 'January 2020', unit: 'Mechanics and Materials', href: '/papers/wph11-2020-jan-solved.pdf', isNew: true },
]

const OLD_SPEC: Paper[] = [
  { code: 'WPH01/01', session: 'June 2019', unit: 'Physics on the Go', href: '/papers/wph01-2019-june-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'January 2019', unit: 'Physics on the Go', href: '/papers/wph01-2019-jan-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'October 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-oct-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-june-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'January 2018', unit: 'Physics on the Go', href: '/papers/wph01-2018-jan-solved.pdf', isNew: true },
  { code: 'WPH01/01', session: 'October 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-oct-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2017', unit: 'Physics on the Go', href: '/papers/wph01-2017-jan-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2016', unit: 'Physics on the Go', href: '/papers/wph01-2016-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2016', unit: 'Physics on the Go', href: '/papers/wph01-2016-jan-solved.pdf' },
  { code: 'WPH01/01', session: 'June 2015', unit: 'Physics on the Go', href: '/papers/wph01-2015-june-solved.pdf' },
  { code: 'WPH01/01', session: 'January 2015', unit: 'Physics on the Go', href: '/papers/wph01-2015-jan-solved.pdf' },
]

const GCE_PAPERS: Paper[] = [
  { code: '6PH01/01', session: 'June 2016', unit: 'Physics on the Go', href: '/papers/6ph01-2016-june-solved.pdf' },
]

const THEMES = [
  { name: 'Dark Salmon', bg: '#1a1515', text: '#ffffff', primary: '#FA8072', secondary: '#2d2a2a', accent: '#DC143C', isLight: false },
  { name: 'Clean Light', bg: '#fafafa', text: '#171717', primary: '#3b82f6', secondary: '#e5e7eb', accent: '#6366f1', isLight: true },
  { name: 'Soft Sand', bg: '#fdfbf7', text: '#292524', primary: '#d97706', secondary: '#e7e5e4', accent: '#ea580c', isLight: true },
  { name: 'Cyberpunk', bg: '#09090b', text: '#e0e7ff', primary: '#f0abfc', secondary: '#18181b', accent: '#c026d3', isLight: false },
] as const

type LevelFilter = 'any' | 'ial' | 'gce'
type SpecFilter = 'any' | 'wph11' | 'wph01'

const BOARD_ICON = <LayoutGrid className="w-4 h-4 text-[var(--primary)]" />
const LEVEL_ICON = <GraduationCap className="w-4 h-4 text-[var(--primary)]" />
const SPEC_ICON = <Library className="w-4 h-4 text-[var(--primary)]" />

const TopBar = ({
  theme,
  onToggleTheme,
  onShowInfo,
}: {
  theme: (typeof THEMES)[number]
  onToggleTheme: () => void
  onShowInfo: () => void
}) => {
  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      void document.documentElement.requestFullscreen()
    } else {
      void document.exitFullscreen()
    }
  }

  const borderColor = theme.isLight ? 'border-[var(--accent)]/30' : 'border-white/40'

  return (
    <div className="w-full p-4 flex items-center justify-between z-50 h-20">
      {/* Top Left Capsule: Glassmorphism */}
      <div className={`flex items-center gap-2 rounded-full p-1.5 bg-[var(--secondary)]/20 backdrop-blur-xl border ${borderColor} shadow-2xl relative overflow-hidden group`}>
        {/* Glossy Reflection Overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-white/20 via-transparent to-transparent pointer-events-none" />

        <button
          onClick={onToggleTheme}
          aria-label="Switch theme"
          className="p-3 text-[var(--text)]/70 hover:text-[var(--primary)] transition-all rounded-full hover:bg-[var(--primary)]/20 hover:shadow-[0_0_15px_var(--primary)] relative z-10"
        >
          <Palette className="w-5 h-5" strokeDasharray="2 2" strokeWidth={2} />
        </button>
        <button
          onClick={onShowInfo}
          aria-label="About this site"
          className="p-3 text-[var(--text)]/70 hover:text-[var(--accent)] transition-all rounded-full hover:bg-[var(--accent)]/20 hover:shadow-[0_0_15px_var(--accent)] relative z-10"
        >
          <Info className="w-5 h-5" strokeDasharray="2 2" strokeWidth={2} />
        </button>
      </div>

      {/* Center Decorative Element */}
      <div className="flex-1 flex justify-center items-center relative h-full">
        <div className="absolute w-24 h-8 bg-[var(--primary)]/10 blur-xl rounded-full pointer-events-none" />
        <span className="text-[var(--text)]/30 text-xs md:text-sm tracking-[0.5em] md:tracking-[1em] font-medium relative z-10 select-none">
          .: :. .: :.
        </span>
      </div>

      {/* Top Right: Fullscreen Button */}
      <button
        onClick={toggleFullscreen}
        aria-label="Toggle fullscreen"
        className={`w-14 h-14 flex items-center justify-center rounded-full bg-[var(--secondary)]/20 backdrop-blur-xl border ${borderColor} text-[var(--text)]/70 hover:text-[var(--primary)] hover:border-[var(--primary)]/50 hover:shadow-[0_0_20px_var(--primary)] transition-all relative overflow-hidden group`}
      >
        {/* Glossy Reflection Overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-white/20 via-transparent to-transparent pointer-events-none" />
        <Maximize2 className="w-6 h-6 relative z-10" strokeDasharray="2 2" strokeWidth={2} />
      </button>
    </div>
  )
}

export default function Home() {
  const [themeIndex, setThemeIndex] = useState(0)
  const [showInfo, setShowInfo] = useState(false)
  const [preview, setPreview] = useState<Paper | null>(null)

  const [level, setLevel] = useState<LevelFilter>('any')
  const [spec, setSpec] = useState<SpecFilter>('any')
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [zipState, setZipState] = useState('')

  const theme = THEMES[themeIndex]

  // The reference app starts on a random theme each visit and cycles on click
  useEffect(() => {
    setThemeIndex(Math.floor(Math.random() * THEMES.length))
  }, [])

  // Mirror the theme custom properties onto <html> so the body, fixed
  // background layers and modals all follow the active palette
  useEffect(() => {
    const t = THEMES[themeIndex]
    const root = document.documentElement
    root.style.setProperty('--bg', t.bg)
    root.style.setProperty('--text', t.text)
    root.style.setProperty('--primary', t.primary)
    root.style.setProperty('--secondary', t.secondary)
    root.style.setProperty('--accent', t.accent)
  }, [themeIndex])

  const anyDialog = showInfo || preview !== null
  useEffect(() => {
    document.body.style.overflow = anyDialog ? 'hidden' : ''
    return () => {
      document.body.style.overflow = ''
    }
  }, [anyDialog])

  useEffect(() => {
    if (!anyDialog) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setShowInfo(false)
        setPreview(null)
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [anyDialog])

  const toggleTheme = () => setThemeIndex((prev) => (prev + 1) % THEMES.length)

  const groups = useMemo(() => {
    const q = query.trim().toLowerCase()
    const out: Group[] = []
    const wantCurrent = spec !== 'wph01' && level !== 'gce'
    const wantOld = spec !== 'wph11' && level !== 'gce'
    const wantGce = level !== 'ial' && spec === 'any'
    const keep = (p: Paper) => !q || `${p.session} ${p.code} ${p.unit}`.toLowerCase().includes(q)
    if (wantCurrent) {
      const papers = CURRENT_SPEC.filter(keep)
      if (papers.length > 0) out.push({ label: 'WPH11 · CURRENT SPEC · MECHANICS AND MATERIALS', papers })
    }
    if (wantOld) {
      const papers = OLD_SPEC.filter(keep)
      if (papers.length > 0) out.push({ label: 'WPH01 · OLD SPEC · PHYSICS ON THE GO', papers })
    }
    if (wantGce) {
      const papers = GCE_PAPERS.filter(keep)
      if (papers.length > 0) out.push({ label: '6PH01 · GCE · PHYSICS ON THE GO', papers })
    }
    return out
  }, [level, spec, query])

  const visible = useMemo(() => groups.flatMap((g) => g.papers), [groups])
  const first = visible[0]
  const canOpen = query.trim().length > 0 && Boolean(first)

  const toggleSelect = (href: string) => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(href)) next.delete(href)
      else next.add(href)
      return next
    })
  }

  const allShownSelected = visible.length > 0 && visible.every((p) => selected.has(p.href))

  const selectAllShown = () => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (allShownSelected) visible.forEach((p) => next.delete(p.href))
      else visible.forEach((p) => next.add(p.href))
      return next
    })
  }

  const downloadSelected = useCallback(async () => {
    if (zipState) return
    const chosen = [...selected]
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
  }, [selected, zipState])

  const boardOpts = [{ value: 'Edexcel', label: 'Edexcel' }]
  const levelOpts = [
    { value: 'any', label: 'Any level' },
    { value: 'ial', label: 'IAL' },
    { value: 'gce', label: 'GCE' },
  ]
  const specOpts = [
    { value: 'any', label: 'Any spec' },
    { value: 'wph11', label: 'WPH11 current' },
    { value: 'wph01', label: 'WPH01 old' },
  ]

  const borderColor = theme.isLight ? 'border-[var(--accent)]/30' : 'border-white/40'
  const zipBusy = zipState === 'PREPARING' || zipState.startsWith('FETCHING') || zipState === 'PACKING'

  return (
    <div
      className="min-h-dvh w-full flex flex-col font-sans relative text-[var(--text)] transition-colors duration-500"
      style={
        {
          '--bg': theme.bg,
          '--text': theme.text,
          '--primary': theme.primary,
          '--secondary': theme.secondary,
          '--accent': theme.accent,
        } as React.CSSProperties
      }
    >
      <BackgroundPaths />

      {/* Decorative Blur Backdrops */}
      <div className="fixed top-[-10%] left-[-10%] w-[40%] h-[40%] bg-[var(--primary)]/20 blur-[120px] rounded-full pointer-events-none -z-10" />
      <div className="fixed bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-[var(--accent)]/20 blur-[120px] rounded-full pointer-events-none -z-10" />
      <div className="fixed top-[40%] left-[60%] w-[30%] h-[30%] bg-[var(--text)]/10 blur-[100px] rounded-full pointer-events-none -z-10" />

      <TopBar theme={theme} onToggleTheme={toggleTheme} onShowInfo={() => setShowInfo(true)} />

      <main className="flex-1 flex flex-col w-full max-w-5xl mx-auto px-4">
        {/* hero */}
        <div className="mb-12 animate-fade-in flex flex-col items-center justify-center text-center shrink-0">
          <h1 className="text-3xl md:text-4xl font-medium md:font-bold text-[var(--text)] tracking-widest uppercase bg-transparent drop-shadow-[0_0_20px_var(--primary)] mb-4">
            SOLVED PAPERS
          </h1>
          <p className="text-[var(--text)]/60 text-sm md:text-base font-medium md:font-semibold tracking-wide">
            ONE PAPER AT A TIME
          </p>
        </div>

        {/* Search Area */}
        <div className="w-full flex flex-col gap-3 relative z-50 shrink-0">
          {/* Circular blur gradient behind search bar */}
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[120%] h-[150%] bg-[var(--primary)]/10 blur-[80px] rounded-full -z-10 pointer-events-none transition-colors duration-500" />

          {/* Capsules */}
          <div className="flex flex-wrap gap-2 px-1 pb-2 md:justify-center">
            <CustomDropdown
              label=""
              value="Edexcel"
              onChange={() => {}}
              placeholder="Board"
              options={boardOpts}
              variant="ai-capsule"
              icon={BOARD_ICON}
              themeName={theme.name}
            />
            <CustomDropdown
              label=""
              value={level}
              onChange={(v) => {
                setLevel(v as LevelFilter)
                if (v === 'gce') setSpec('any')
              }}
              placeholder="Level"
              options={levelOpts}
              variant="ai-capsule"
              icon={LEVEL_ICON}
              themeName={theme.name}
            />
            <CustomDropdown
              label=""
              value={spec}
              onChange={(v) => setSpec(v as SpecFilter)}
              placeholder="Spec"
              options={specOpts}
              variant="ai-capsule"
              icon={SPEC_ICON}
              themeName={theme.name}
            />
          </div>

          {/* Search Box */}
          <form
            onSubmit={(e) => {
              e.preventDefault()
              if (canOpen && first) setPreview(first)
            }}
            className="bg-[var(--bg)] rounded-full px-6 py-3 flex items-center shadow-[0_0_30px_-5px_var(--primary)] transition-all duration-300 focus-within:border-[var(--primary)]/50 animate-border-run w-full max-w-2xl mx-auto"
          >
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              aria-label="Search solved papers"
              placeholder="Search solved papers..."
              className="bg-transparent border-none outline-none text-[var(--text)] placeholder:text-[var(--text)]/40 text-sm md:text-base w-full font-medium"
            />

            <div className="flex items-center gap-2">
              <button
                type="submit"
                onClick={() => {
                  if (canOpen && first) setPreview(first)
                }}
                disabled={!canOpen}
                aria-label="Preview first result"
                className="w-8 h-8 md:w-9 md:h-9 shrink-0 rounded-full flex items-center justify-center transition-all duration-300 hover:scale-105 disabled:opacity-50 border border-[var(--primary)]/30 text-[var(--primary)] hover:bg-[var(--primary)]/20 shadow-md"
              >
                <ArrowUp className="w-6 h-6 md:w-7 md:h-7 rotate-45" />
              </button>
            </div>
          </form>
        </div>

        {/* Results */}
        <div className="mt-10 pb-10">
          {groups.length === 0 ? (
            <p className="py-16 text-center text-xs font-medium uppercase tracking-[0.3em] text-[var(--text)]/40">
              No matches · try a session or code
            </p>
          ) : (
            groups.map((g) => (
              <section key={g.label} className="mt-8 first:mt-0">
                <div className="flex flex-col gap-1 px-1 sm:flex-row sm:items-baseline sm:justify-between">
                  <h2 className="text-[11px] md:text-xs font-medium uppercase tracking-[0.28em] text-[var(--text)]/60">
                    {g.label}
                  </h2>
                  <span className="text-[10px] font-medium uppercase tracking-[0.2em] text-[var(--text)]/40">
                    {g.papers.length} {g.papers.length === 1 ? 'paper' : 'papers'}
                  </span>
                </div>
                <div className="mt-3 flex flex-col gap-2">
                  {g.papers.map((p) => {
                    const isSel = selected.has(p.href)
                    return (
                      <div
                        key={p.href}
                        className={`group flex items-center gap-3 rounded-2xl border px-3 py-3 transition-all sm:px-4 backdrop-blur-md ${
                          isSel
                            ? 'border-[var(--primary)]/60 bg-[var(--primary)]/10 shadow-[0_0_30px_-12px_var(--primary)]'
                            : 'border-[var(--text)]/10 bg-[var(--bg)]/60 hover:border-[var(--primary)]/40 hover:shadow-[0_0_30px_-14px_var(--primary)]'
                        }`}
                      >
                        <button
                          onClick={() => toggleSelect(p.href)}
                          aria-label={isSel ? `Deselect ${p.code} ${p.session}` : `Select ${p.code} ${p.session}`}
                          aria-pressed={isSel}
                          className={`grid h-5 w-5 shrink-0 place-items-center rounded-full border transition ${
                            isSel
                              ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--bg)]'
                              : 'border-[var(--text)]/25 text-transparent hover:border-[var(--primary)]/70'
                          }`}
                        >
                          <Check className="h-3 w-3" aria-hidden="true" />
                        </button>
                        <button
                          onClick={() => setPreview(p)}
                          aria-label={`Preview ${p.code} ${p.session} solved paper`}
                          className="flex min-w-0 flex-1 items-center gap-3 text-left"
                        >
                          <span className="shrink-0 rounded-md border border-[var(--text)]/10 bg-[var(--text)]/5 px-2 py-1 text-xs font-medium text-[var(--text)]/70">
                            {p.code}
                          </span>
                          <span className="truncate text-[15px] font-medium">{p.session}</span>
                          {p.isNew && (
                            <span className="shrink-0 rounded-full bg-[var(--primary)]/15 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-[0.18em] text-[var(--primary)]">
                              new
                            </span>
                          )}
                        </button>
                        <span className="flex shrink-0 items-center gap-1.5">
                          <button
                            onClick={() => setPreview(p)}
                            aria-label={`Open preview of ${p.session}`}
                            className="grid h-8 w-8 place-items-center rounded-full text-[var(--text)]/50 transition hover:bg-[var(--primary)]/20 hover:text-[var(--primary)]"
                          >
                            <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
                          </button>
                          <a
                            href={p.href}
                            download
                            aria-label={`Download ${p.code} ${p.session} solved paper`}
                            className="grid h-8 w-8 place-items-center rounded-full text-[var(--text)]/50 transition hover:bg-[var(--primary)]/20 hover:text-[var(--primary)]"
                          >
                            <Download className="h-4 w-4" aria-hidden="true" />
                          </a>
                        </span>
                      </div>
                    )
                  })}
                </div>
              </section>
            ))
          )}
        </div>
      </main>

      <footer className="relative z-10 mt-auto py-6 text-center">
        <p className="px-6 text-[10px] md:text-xs font-medium leading-relaxed tracking-wide text-[var(--text)]/40">
          Question papers and mark schemes © Pearson Education Ltd · not affiliated with Pearson ·
          for private study
        </p>
      </footer>

      {/* selection bar */}
      {selected.size > 0 && (
        <div className="fixed bottom-5 left-1/2 z-40 w-[min(94vw,600px)] -translate-x-1/2">
          <div
            className={`relative flex items-center gap-2 sm:gap-3 overflow-hidden rounded-full px-3 py-2.5 bg-[var(--secondary)]/20 backdrop-blur-xl border ${borderColor} shadow-2xl`}
          >
            {/* Glossy Reflection Overlay */}
            <div className="absolute inset-0 bg-gradient-to-br from-white/20 via-transparent to-transparent pointer-events-none" />

            <span className="relative z-10 flex items-center gap-2 pl-1 text-xs font-medium text-[var(--text)]/80">
              <span className="grid h-5 w-5 place-items-center rounded-full bg-[var(--primary)] text-[var(--bg)]">
                <Check className="h-3 w-3" aria-hidden="true" />
              </span>
              {selected.size} SELECTED
            </span>
            <button
              onClick={selectAllShown}
              className="hidden relative z-10 rounded-full px-2.5 py-1 text-xs font-medium text-[var(--primary)] transition hover:bg-[var(--primary)]/20 sm:block"
            >
              {allShownSelected ? 'DESELECT SHOWN' : 'SELECT ALL SHOWN'}
            </button>
            <button
              onClick={() => setSelected(new Set())}
              className="relative z-10 rounded-full px-2.5 py-1 text-xs font-medium text-[var(--text)]/50 transition hover:text-[var(--text)]"
            >
              CLEAR
            </button>
            <span className="relative z-10 ml-auto flex items-center gap-2.5">
              {zipState && (
                <span className="text-[11px] font-medium text-[var(--text)]/50">{zipState}</span>
              )}
              <button
                onClick={downloadSelected}
                disabled={Boolean(zipState)}
                className="flex h-10 items-center gap-2 rounded-full bg-[var(--primary)] px-4 text-xs font-bold uppercase tracking-widest text-[var(--bg)] shadow-[0_10px_20px_-10px_var(--primary)] transition-all hover:scale-[1.02] active:scale-[0.98] disabled:opacity-60 sm:px-5"
              >
                {zipBusy ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Download className="h-4 w-4" aria-hidden="true" />
                )}
                ZIP {selected.size}
              </button>
            </span>
          </div>
        </div>
      )}

      {/* info sheet */}
      <AnimatePresence>
        {showInfo && (
          <div
            className="fixed inset-0 z-[100] flex items-end justify-center bg-black/40 backdrop-blur-sm p-0 md:p-4"
            onClick={() => setShowInfo(false)}
          >
            <motion.div
              initial={{ y: '100%' }}
              animate={{ y: 0 }}
              exit={{ y: '100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="bg-[var(--bg)] p-8 rounded-t-[3rem] md:rounded-[2rem] border-t md:border border-[var(--primary)]/30 max-w-xl w-full max-h-[90vh] overflow-y-auto transition-all duration-500 shadow-[0_-20px_50px_-12px_var(--primary)] relative overflow-hidden group"
              onClick={(e) => e.stopPropagation()}
            >
              {/* Drag Handle for Drawer feel */}
              <div className="w-12 h-1.5 bg-[var(--text)]/10 rounded-full mx-auto mb-6 md:hidden" />

              {/* Decorative background elements for info card */}
              <div className="absolute top-0 right-0 w-32 h-32 bg-[var(--primary)]/5 blur-3xl rounded-full -mr-16 -mt-16" />
              <div className="absolute bottom-0 left-0 w-32 h-32 bg-[var(--accent)]/5 blur-3xl rounded-full -ml-16 -mb-16" />

              <div className="relative z-10">
                <h2 className="text-3xl font-medium mb-8 text-[var(--text)] tracking-widest uppercase flex items-center gap-4">
                  <div className="p-2 rounded-xl bg-[var(--primary)]/10 border border-[var(--primary)]/20 shadow-[0_0_15px_var(--primary)]">
                    <Info className="w-6 h-6 text-[var(--primary)]" />
                  </div>
                  About
                </h2>

                <div className="space-y-6 text-[var(--text)]/70 leading-relaxed tracking-wide">
                  <p className="text-lg font-light italic border-l-2 border-[var(--primary)]/30 pl-4">
                    &ldquo;Solved in ink, marked by the scheme, one paper at a time.&rdquo;
                  </p>

                  <p>
                    Solved Papers is a precision-built archive for Edexcel physics. Every Unit 1
                    paper is combined with its own mark scheme, the marking points written into the
                    spaces provided, exactly as a full-mark script would read.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-8">
                    {[
                      'GCE and IAL separated',
                      'Instant session search',
                      'Direct PDF preview',
                      'Batch ZIP download',
                    ].map((item) => (
                      <div
                        key={item}
                        className="flex items-center gap-3 p-3 rounded-2xl bg-[var(--secondary)]/30 border border-[var(--text)]/5 hover:border-[var(--primary)]/20 transition-colors"
                      >
                        <div className="w-1.5 h-1.5 rounded-full bg-[var(--primary)] shadow-[0_0_8px_var(--primary)]" />
                        <span className="text-sm font-medium uppercase tracking-tighter">{item}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <button
                  onClick={() => setShowInfo(false)}
                  className="mt-10 w-full px-8 py-4 bg-[var(--primary)] text-[var(--bg)] rounded-2xl font-bold uppercase tracking-widest hover:scale-[1.02] active:scale-[0.98] transition-all shadow-[0_10px_20px_-10px_var(--primary)]"
                >
                  Continue
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* pdf preview sheet */}
      <AnimatePresence>
        {preview && (
          <div
            className="fixed inset-0 z-[100] flex items-end justify-center bg-black/40 backdrop-blur-sm p-0 md:p-4"
            onClick={() => setPreview(null)}
          >
            <motion.div
              initial={{ y: '100%' }}
              animate={{ y: 0 }}
              exit={{ y: '100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="bg-[var(--bg)] rounded-t-[3rem] md:rounded-[2rem] border-t md:border border-[var(--primary)]/30 w-full max-w-4xl h-[92vh] flex flex-col overflow-hidden shadow-[0_-20px_50px_-12px_var(--primary)]"
              onClick={(e) => e.stopPropagation()}
            >
              {/* Browser Header Bar */}
              <div className="h-10 md:h-12 bg-[var(--text)]/5 border-b border-[var(--text)]/10 flex items-center px-3 md:px-4 shrink-0 relative justify-center">
                <div className="flex gap-1.5 md:gap-2 absolute left-3 md:left-4">
                  <button
                    onClick={() => setPreview(null)}
                    className="w-2.5 h-2.5 md:w-3 md:h-3 rounded-full bg-red-500 hover:bg-red-600 transition-colors"
                    title="Close preview"
                    aria-label="Close preview"
                  />
                  <div className="w-2.5 h-2.5 md:w-3 md:h-3 rounded-full bg-amber-500" />
                  <div className="w-2.5 h-2.5 md:w-3 md:h-3 rounded-full bg-green-500" />
                </div>
                <div className="w-[65%] md:w-full md:max-w-2xl bg-[var(--bg)] rounded-md h-7 md:h-8 px-3 flex items-center justify-center text-[10px] md:text-xs text-[var(--text)]/60 border border-[var(--text)]/10">
                  <span className="truncate">{preview.href}</span>
                </div>
                <div className="absolute right-3 md:right-4 flex items-center gap-1">
                  <button
                    onClick={() => setPreview(null)}
                    className="p-1.5 text-[var(--text)]/50 hover:text-red-500 transition-colors"
                    title="Close preview"
                    aria-label="Close preview"
                  >
                    <X className="w-4 h-4" />
                  </button>
                  <a
                    href={preview.href}
                    download
                    className="p-1.5 text-[var(--text)]/50 hover:text-[var(--text)] transition-colors"
                    title="Download this solved paper"
                    aria-label="Download this solved paper"
                  >
                    <Download className="w-4 h-4" />
                  </a>
                  <a
                    href={preview.href}
                    target="_blank"
                    rel="noreferrer"
                    className="p-1.5 text-[var(--text)]/50 hover:text-[var(--text)] transition-colors"
                    title="Open in new tab"
                    aria-label="Open the PDF in a new tab"
                  >
                    <ExternalLink className="w-4 h-4" />
                  </a>
                </div>
              </div>
              <iframe
                src={preview.href}
                className="flex-1 w-full border-none bg-white"
                title={`${preview.code} ${preview.session} solved paper`}
                loading="lazy"
              />
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  )
}
