'use client'

import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  ArrowUp,
  BarChart3,
  Check,
  ChevronDown,
  Download,
  ExternalLink,
  FileText,
  GraduationCap,
  Info,
  LayoutGrid,
  Loader2,
  Maximize2,
  Palette,
  X,
} from 'lucide-react'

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
  { id: 'ember', label: 'EMBER', dot: 'hsl(12 70% 55%)' },
  { id: 'violet', label: 'VIOLET', dot: 'hsl(275 60% 62%)' },
  { id: 'gold', label: 'GOLD', dot: 'hsl(38 60% 55%)' },
  { id: 'ocean', label: 'OCEAN', dot: 'hsl(212 70% 55%)' },
  { id: 'daylight', label: 'CLEAN LIGHT', dot: 'hsl(40 40% 88%)' },
] as const

type ThemeId = (typeof THEMES)[number]['id']
type LevelFilter = 'any' | 'ial' | 'gce'
type SpecFilter = 'any' | 'wph11' | 'wph01'

// deterministic background streaks, identical on server and client
const STREAKS = (() => {
  const lines: { x1: number; y1: number; x2: number; y2: number; o: number }[] = []
  let s = 42
  const rnd = () => {
    s = (s * 1103515245 + 12345) % 2147483648
    return s / 2147483648
  }
  for (let i = 0; i < 16; i++) {
    const y = 600 + i * 26 + rnd() * 16
    const x1 = -100 + i * 8 + rnd() * 70
    const len = 420 + rnd() * 560
    const rad = ((-15 - rnd() * 11) * Math.PI) / 180
    lines.push({ x1, y1: y, x2: x1 + len * Math.cos(rad), y2: y + len * Math.sin(rad), o: 0.06 + rnd() * 0.08 })
  }
  for (let i = 0; i < 10; i++) {
    const x = 660 + i * 74 + rnd() * 44
    const y1 = -60 + rnd() * 140
    const len = 380 + rnd() * 500
    const rad = ((32 + rnd() * 11) * Math.PI) / 180
    lines.push({ x1: x, y1, x2: x + len * Math.cos(rad), y2: y1 + len * Math.sin(rad), o: 0.05 + rnd() * 0.06 })
  }
  return lines
})()

function Backdrop() {
  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 overflow-hidden">
      <div className="absolute left-1/2 top-[4%] h-[720px] w-[720px] -translate-x-1/2 rounded-full bg-[radial-gradient(circle,var(--smn-glow),transparent_62%)] opacity-50 blur-2xl" />
      <svg className="absolute inset-0 h-full w-full" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice">
        <g style={{ stroke: 'var(--smn-streak)' }} strokeWidth="1" strokeLinecap="round">
          {STREAKS.map((l, i) => (
            <line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} strokeOpacity={l.o} vectorEffect="non-scaling-stroke" />
          ))}
        </g>
      </svg>
      <div
        className="absolute inset-0"
        style={{ background: 'radial-gradient(120% 90% at 50% 38%, transparent 52%, var(--smn-vignette) 100%)' }}
      />
    </div>
  )
}

function TrafficDots() {
  return (
    <span className="flex items-center gap-2" aria-hidden="true">
      <span className="h-2.5 w-2.5 rounded-full bg-[hsl(12_55%_60%)]" />
      <span className="h-2.5 w-2.5 rounded-full bg-[hsl(30_60%_60%)]" />
      <span className="h-2.5 w-2.5 rounded-full bg-[hsl(25_70%_72%)]" />
    </span>
  )
}

function ModalShell({
  onClose,
  children,
  wide,
}: {
  onClose: () => void
  children: React.ReactNode
  wide?: boolean
}) {
  return (
    <div className="fixed inset-0 z-50 grid place-items-center overflow-y-auto p-4 sm:p-8">
      <div
        aria-hidden="true"
        onClick={onClose}
        className="absolute inset-0 bg-black/65 backdrop-blur-[3px]"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 grid place-items-center"
      >
        <div className="h-[560px] w-[720px] max-w-[92vw] rounded-[40px] bg-[radial-gradient(closest-side,var(--smn-glow),transparent)] opacity-70 blur-2xl" />
      </div>
      <div
        role="dialog"
        aria-modal="true"
        className={`relative w-full ${wide ? 'max-w-4xl' : 'max-w-xl'} rounded-2xl border border-edge bg-panel shadow-[0_0_90px_-16px_var(--smn-glow-strong)]`}
      >
        {children}
      </div>
    </div>
  )
}

function FilterPill({
  icon,
  label,
  value,
  options,
  disabled,
  onChange,
}: {
  icon: React.ReactNode
  label: string
  value: string
  options: { id: string; label: string }[]
  disabled?: boolean
  onChange: (id: string) => void
}) {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
    const onDoc = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false)
    }
    document.addEventListener('mousedown', onDoc)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', onDoc)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        disabled={disabled}
        aria-expanded={open}
        aria-haspopup="listbox"
        className={`flex h-11 items-center gap-2.5 rounded-full border px-5 transition-all ${
          open
            ? 'border-[var(--smn-accent)] bg-panel shadow-[0_0_34px_-8px_var(--smn-glow-strong)]'
            : 'border-edge bg-panel/70 hover:border-[color-mix(in_hsl,var(--smn-accent)_45%,transparent)]'
        } ${disabled ? 'cursor-not-allowed opacity-35' : ''}`}
      >
        <span className="text-accent">{icon}</span>
        <span className="font-mono text-[13px] text-cream/85">{label}</span>
        <ChevronDown
          className={`h-3.5 w-3.5 text-faint transition-transform ${open ? 'rotate-180' : ''}`}
          aria-hidden="true"
        />
      </button>
      {open && (
        <div
          role="listbox"
          aria-label={label}
          className="absolute left-0 top-[calc(100%+10px)] z-50 w-56 rounded-xl border border-edge bg-panel p-2 shadow-2xl"
        >
          <p className="px-3 pb-1.5 pt-1.5 font-dot text-[10px] tracking-[0.28em] text-faint">
            {label.toUpperCase()}
          </p>
          {options.map((o) => {
            const active = o.id === value
            return (
              <button
                key={o.id}
                role="option"
                aria-selected={active}
                onClick={() => {
                  onChange(o.id)
                  setOpen(false)
                }}
                className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2.5 text-left font-mono text-[13.5px] transition-colors ${
                  active ? 'text-accent' : 'text-cream/85 hover:bg-accent-soft'
                }`}
              >
                <span
                  className={`h-1.5 w-1.5 rounded-full ${active ? 'bg-accent' : 'bg-transparent'}`}
                  aria-hidden="true"
                />
                {o.label}
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default function Home() {
  const [theme, setTheme] = useState<ThemeId>('ember')
  const [themeOpen, setThemeOpen] = useState(false)
  const [aboutOpen, setAboutOpen] = useState(false)
  const [preview, setPreview] = useState<Paper | null>(null)

  const [level, setLevel] = useState<LevelFilter>('any')
  const [spec, setSpec] = useState<SpecFilter>('any')
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [zipState, setZipState] = useState('')

  // restore saved theme
  useEffect(() => {
    const saved = window.localStorage.getItem('smn-theme') as ThemeId | null
    if (saved && THEMES.some((t) => t.id === saved)) setTheme(saved)
  }, [])

  const anyDialog = aboutOpen || themeOpen || preview !== null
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
        setAboutOpen(false)
        setThemeOpen(false)
        setPreview(null)
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [anyDialog])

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

  const pickTheme = (id: ThemeId) => {
    setTheme(id)
    window.localStorage.setItem('smn-theme', id)
    setThemeOpen(false)
  }

  const toggleFullscreen = () => {
    if (document.fullscreenElement) void document.exitFullscreen()
    else void document.documentElement.requestFullscreen()
  }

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

  return (
    <div data-theme={theme} className="relative flex min-h-screen flex-col bg-surface text-cream">
      <Backdrop />

      {/* floating top controls */}
      <div className="fixed left-4 top-4 z-40 flex items-center gap-1 rounded-full border border-edge bg-panel/80 p-1.5 backdrop-blur-md">
        <button
          onClick={() => setThemeOpen(true)}
          aria-label="Open theme gallery"
          className="grid h-9 w-9 place-items-center rounded-full text-cream/80 transition hover:bg-accent-soft hover:text-accent"
        >
          <Palette className="h-4 w-4" aria-hidden="true" />
        </button>
        <button
          onClick={() => setAboutOpen(true)}
          aria-label="About this site"
          className="grid h-9 w-9 place-items-center rounded-full text-cream/80 transition hover:bg-accent-soft hover:text-accent"
        >
          <Info className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>
      <div className="fixed right-4 top-4 z-40 rounded-full border border-edge bg-panel/80 p-1.5 backdrop-blur-md">
        <button
          onClick={toggleFullscreen}
          aria-label="Toggle fullscreen"
          className="grid h-9 w-9 place-items-center rounded-full text-cream/80 transition hover:bg-accent-soft hover:text-accent"
        >
          <Maximize2 className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>
      <main className="relative z-10 mx-auto w-full max-w-2xl flex-1 px-4 sm:px-6">
        {/* hero */}
        <header className="pb-8 pt-14 text-center sm:pt-20">
          <p className="font-dot text-[12px] tracking-[0.45em] text-faint">.·&nbsp;&nbsp;·.&nbsp;&nbsp;.·&nbsp;&nbsp;·.</p>
          <h1 className="mt-6 font-dot text-[34px] font-bold leading-none tracking-[0.14em] [text-shadow:0_0_24px_var(--smn-glow),0_0_70px_var(--smn-glow)] sm:text-[52px]">
            SOLVED PAPERS
          </h1>
          <p className="mt-5 font-dot text-[10px] tracking-[0.24em] text-faint sm:text-[13px] sm:tracking-[0.32em]">
            ONE PAPER AT A TIME
          </p>
        </header>

        {/* sticky controls */}
        <div className="sticky top-0 z-20 -mx-4 bg-surface/70 px-4 py-4 backdrop-blur-md sm:-mx-6 sm:px-6">
          <div className="flex flex-col items-center gap-4">
            <div className="flex flex-wrap items-center justify-center gap-2.5">
              <FilterPill
                icon={<LayoutGrid className="h-4 w-4" aria-hidden="true" />}
                label="Board"
                value="edexcel"
                onChange={() => {}}
                options={[{ id: 'edexcel', label: 'Edexcel' }]}
              />
              <FilterPill
                icon={<GraduationCap className="h-4 w-4" aria-hidden="true" />}
                label="Level"
                value={level}
                onChange={(id) => {
                  setLevel(id as LevelFilter)
                  if (id === 'gce') setSpec('any')
                }}
                options={[
                  { id: 'any', label: 'Any level' },
                  { id: 'ial', label: 'IAL' },
                  { id: 'gce', label: 'GCE' },
                ]}
              />
              <FilterPill
                icon={<BarChart3 className="h-4 w-4" aria-hidden="true" />}
                label="Spec"
                value={spec}
                disabled={level === 'gce'}
                onChange={(id) => setSpec(id as SpecFilter)}
                options={[
                  { id: 'any', label: 'Any spec' },
                  { id: 'wph11', label: 'WPH11 current' },
                  { id: 'wph01', label: 'WPH01 old' },
                ]}
              />
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault()
                if (canOpen && first) setPreview(first)
              }}
              className="relative w-full max-w-xl"
            >
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                type="text"
                aria-label="Search solved papers"
                placeholder="Search solved papers..."
                className="h-14 w-full rounded-full border border-edge bg-panel/90 pl-6 pr-16 font-mono text-[15px] text-cream outline-none transition-shadow placeholder:text-faint shadow-[0_0_40px_-10px_var(--smn-glow)] focus:border-[color-mix(in_hsl,var(--smn-accent)_50%,transparent)] focus:shadow-[0_0_70px_-10px_var(--smn-glow-strong)]"
              />
              <button
                type="submit"
                disabled={!canOpen}
                aria-label="Preview first result"
                className={`absolute right-2 top-1/2 grid h-10 w-10 -translate-y-1/2 place-items-center rounded-full transition ${
                  canOpen
                    ? 'bg-accent-soft text-accent ring-1 ring-inset ring-[color-mix(in_hsl,var(--smn-accent)_45%,transparent)] shadow-[0_0_26px_-6px_var(--smn-glow-strong)] hover:brightness-110'
                    : 'text-faint opacity-40'
                }`}
              >
                <ArrowUp className="h-4.5 w-4.5" aria-hidden="true" />
              </button>
            </form>
          </div>
        </div>

        {/* results */}
        {groups.length === 0 ? (
          <p className="py-16 text-center font-dot text-xs tracking-[0.3em] text-faint">
            NO MATCHES · TRY A SESSION OR CODE
          </p>
        ) : (
          groups.map((g) => (
            <section key={g.label} className="mt-7">
              <div className="flex flex-col gap-1 px-1 sm:flex-row sm:items-baseline sm:justify-between">
                <h2 className="font-dot text-[11px] tracking-[0.28em] text-accent/70">{g.label}</h2>
                <span className="font-dot text-[10px] tracking-[0.2em] text-faint">
                  {g.papers.length} {g.papers.length === 1 ? 'PAPER' : 'PAPERS'}
                </span>
              </div>
              <div className="mt-3 flex flex-col gap-2">
                {g.papers.map((p) => {
                  const isSel = selected.has(p.href)
                  return (
                    <div
                      key={p.href}
                      className={`group flex items-center gap-3 rounded-2xl border px-3 py-3 transition-all sm:px-4 ${
                        isSel
                          ? 'border-[color-mix(in_hsl,var(--smn-accent)_55%,transparent)] bg-accent-soft'
                          : 'border-edge bg-panel/85 hover:border-[color-mix(in_hsl,var(--smn-accent)_40%,transparent)] hover:shadow-[0_0_34px_-14px_var(--smn-glow)]'
                      }`}
                    >
                      <button
                        onClick={() => toggleSelect(p.href)}
                        aria-label={isSel ? `Deselect ${p.code} ${p.session}` : `Select ${p.code} ${p.session}`}
                        aria-pressed={isSel}
                        className={`grid h-5 w-5 shrink-0 place-items-center rounded-full border transition ${
                          isSel ? 'border-accent bg-accent text-surface' : 'border-edge text-transparent hover:border-accent/70'
                        }`}
                      >
                        <Check className="h-3 w-3" aria-hidden="true" />
                      </button>
                      <button
                        onClick={() => setPreview(p)}
                        aria-label={`Preview ${p.code} ${p.session} solved paper`}
                        className="flex min-w-0 flex-1 items-center gap-3 text-left"
                      >
                        <span className="shrink-0 rounded-md border border-[color-mix(in_hsl,var(--smn-accent)_20%,transparent)] bg-accent-soft px-2 py-1 font-mono text-[12px] text-accent">
                          {p.code}
                        </span>
                        <span className="truncate text-[15px] font-medium text-cream/90">{p.session}</span>
                        {p.isNew && (
                          <span className="shrink-0 rounded-full bg-accent-soft px-2 py-0.5 font-dot text-[9px] tracking-[0.18em] text-accent">
                            NEW
                          </span>
                        )}
                      </button>
                      <span className="flex shrink-0 items-center gap-1.5">
                        <button
                          onClick={() => setPreview(p)}
                          aria-label={`Open preview of ${p.session}`}
                          className="grid h-8 w-8 place-items-center rounded-full text-faint transition hover:bg-accent-soft hover:text-accent"
                        >
                          <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
                        </button>
                        <a
                          href={p.href}
                          download
                          aria-label={`Download ${p.code} ${p.session} solved paper`}
                          className="grid h-8 w-8 place-items-center rounded-full text-faint transition hover:bg-accent-soft hover:text-accent"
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
      </main>

      <footer className="relative z-10 mt-auto py-6 text-center">
        <p className="px-6 font-mono text-[11px] leading-relaxed text-faint/80">
          Question papers and mark schemes © Pearson Education Ltd · not affiliated with Pearson · for private study
        </p>
      </footer>

      {/* selection bar */}
      {selected.size > 0 && (
        <div className="fixed bottom-5 left-1/2 z-40 w-[min(94vw,560px)] -translate-x-1/2 sm:bottom-7">
          <div className="flex items-center gap-2 rounded-full border border-edge bg-panel/90 px-3 py-2.5 shadow-[0_10px_50px_-10px_var(--smn-glow)] backdrop-blur-md sm:gap-3 sm:px-4">
            <span className="flex items-center gap-2 pl-1.5 font-mono text-[12.5px] text-cream/85">
              <span className="grid h-5 w-5 place-items-center rounded-full bg-accent text-surface">
                <Check className="h-3 w-3" aria-hidden="true" />
              </span>
              {selected.size} SELECTED
            </span>
            <button
              onClick={selectAllShown}
              className="hidden rounded-full px-2.5 py-1 font-mono text-[12px] text-accent transition hover:bg-accent-soft sm:block"
            >
              {allShownSelected ? 'DESELECT SHOWN' : 'SELECT ALL SHOWN'}
            </button>
            <button
              onClick={() => setSelected(new Set())}
              className="rounded-full px-2.5 py-1 font-mono text-[12px] text-faint transition hover:text-cream"
            >
              CLEAR
            </button>
            <span className="ml-auto flex items-center gap-2.5">
              {zipState && (
                <span className="font-mono text-[11px] text-faint">{zipState}</span>
              )}
              <button
                onClick={downloadSelected}
                disabled={Boolean(zipState)}
                className="flex h-10 items-center gap-2 rounded-full bg-btn px-4 font-dot text-[12px] font-bold tracking-[0.14em] text-btnfg shadow-[0_0_30px_-6px_var(--smn-glow-strong)] transition hover:brightness-105 disabled:opacity-60 sm:px-5"
              >
                {zipState === 'PREPARING' || zipState.startsWith('FETCHING') || zipState === 'PACKING' ? (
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

      {/* about dialog */}
      {aboutOpen && (
        <ModalShell onClose={() => setAboutOpen(false)}>
          <div className="p-7 sm:p-9">
            <div className="flex items-center gap-3.5">
              <span className="grid h-10 w-10 place-items-center rounded-full border border-[color-mix(in_hsl,var(--smn-accent)_45%,transparent)] bg-accent-soft text-accent">
                <Info className="h-4.5 w-4.5" aria-hidden="true" />
              </span>
              <h2 className="font-dot text-[22px] font-bold tracking-[0.22em] text-cream">ABOUT</h2>
            </div>
            <blockquote className="mt-6 border-l-2 border-edge pl-4 font-mono text-[13.5px] italic leading-relaxed text-faint">
              &ldquo;Solved in ink, marked by the scheme, one paper at a time.&rdquo;
            </blockquote>
            <p className="mt-5 font-mono text-[14px] leading-relaxed text-cream/90">
              Solved Papers is a precision-built archive for Edexcel physics. Every Unit 1 paper is combined with its
              own mark scheme, the marking points written into the spaces provided, exactly as a full-mark script
              would read.
            </p>
            <div className="mt-6 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              {['GCE AND IAL SEPARATED', 'INSTANT SESSION SEARCH', 'PDF PREVIEW', 'BATCH ZIP DOWNLOAD'].map((f) => (
                <div key={f} className="flex items-center gap-2.5 rounded-lg border border-edge px-4 py-2.5">
                  <span className="h-1.5 w-1.5 rounded-full bg-accent" aria-hidden="true" />
                  <span className="font-dot text-[10px] tracking-[0.18em] text-cream/75">{f}</span>
                </div>
              ))}
            </div>
            <button
              onClick={() => setAboutOpen(false)}
              className="mt-7 h-12 w-full rounded-xl bg-btn font-dot text-[14px] font-bold tracking-[0.28em] text-btnfg shadow-[0_0_40px_-8px_var(--smn-glow-strong)] transition hover:brightness-105"
            >
              CONTINUE
            </button>
          </div>
        </ModalShell>
      )}

      {/* theme gallery */}
      {themeOpen && (
        <ModalShell onClose={() => setThemeOpen(false)}>
          <div className="p-7 sm:p-9">
            <div className="flex items-center gap-3.5">
              <span className="grid h-10 w-10 place-items-center rounded-full border border-[color-mix(in_hsl,var(--smn-accent)_45%,transparent)] bg-accent-soft text-accent">
                <Palette className="h-4.5 w-4.5" aria-hidden="true" />
              </span>
              <h2 className="font-dot text-[22px] font-bold tracking-[0.22em] text-cream">THEME</h2>
            </div>
            <div className="mt-7 grid grid-cols-3 gap-3 sm:grid-cols-5">
              {THEMES.map((t) => {
                const active = t.id === theme
                return (
                  <button
                    key={t.id}
                    onClick={() => pickTheme(t.id)}
                    aria-pressed={active}
                    className={`flex flex-col items-center gap-2.5 rounded-xl border px-2 py-4 transition ${
                      active
                        ? 'border-[color-mix(in_hsl,var(--smn-accent)_60%,transparent)] bg-accent-soft shadow-[0_0_30px_-10px_var(--smn-glow)]'
                        : 'border-edge hover:border-[color-mix(in_hsl,var(--smn-accent)_40%,transparent)]'
                    }`}
                  >
                    <span
                      className="h-9 w-9 rounded-full border border-black/20 shadow-inner"
                      style={{ backgroundColor: t.dot }}
                      aria-hidden="true"
                    />
                    <span className={`font-dot text-[9px] tracking-[0.16em] ${active ? 'text-accent' : 'text-faint'}`}>
                      {t.label}
                    </span>
                  </button>
                )
              })}
            </div>
          </div>
        </ModalShell>
      )}

      {/* pdf preview dialog */}
      {preview && (
        <ModalShell onClose={() => setPreview(null)} wide>
          <div className="flex h-12 items-center gap-3 border-b border-edge bg-surface/70 px-4">
            <TrafficDots />
            <span className="mx-auto flex max-w-md flex-1 items-center gap-2 truncate rounded-md bg-surface px-3 py-1.5 font-mono text-[12px] text-faint">
              <FileText className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              <span className="truncate">{preview.href}</span>
            </span>
            <span className="flex items-center gap-1">
              <a
                href={preview.href}
                target="_blank"
                rel="noreferrer"
                aria-label="Open the PDF in a new tab"
                className="grid h-8 w-8 place-items-center rounded-full text-faint transition hover:bg-accent-soft hover:text-accent"
              >
                <ExternalLink className="h-4 w-4" aria-hidden="true" />
              </a>
              <a
                href={preview.href}
                download
                aria-label="Download this solved paper"
                className="grid h-8 w-8 place-items-center rounded-full text-faint transition hover:bg-accent-soft hover:text-accent"
              >
                <Download className="h-4 w-4" aria-hidden="true" />
              </a>
              <button
                onClick={() => setPreview(null)}
                aria-label="Close preview"
                className="grid h-8 w-8 place-items-center rounded-full text-faint transition hover:bg-accent-soft hover:text-accent"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </span>
          </div>
          <iframe
            src={preview.href}
            title={`${preview.code} ${preview.session} solved paper`}
            className="h-[72vh] w-full bg-white"
          />
        </ModalShell>
      )}
    </div>
  )
}
