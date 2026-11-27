'use client'

import { useMemo, useState } from 'react'
import { ArrowUp, Download, Globe, GraduationCap } from 'lucide-react'

type Qual = 'ial' | 'gce'

type Paper = {
  code: string
  session: string
  unit: string
  href: string
  isNew?: boolean
}

type Group = {
  label: string
  papers: Paper[]
}

// WPH11, current IAL spec, newest first
const CURRENT_SPEC: Paper[] = [
  {
    code: 'WPH11/01',
    session: 'October 2023',
    unit: 'Mechanics and Materials',
    href: '/papers/wph11-2023-oct-solved.pdf',
  },
  {
    code: 'WPH11/01',
    session: 'June 2023',
    unit: 'Mechanics and Materials',
    href: '/papers/wph11-2023-june-solved.pdf',
  },
  {
    code: 'WPH11/01',
    session: 'January 2020',
    unit: 'Mechanics and Materials',
    href: '/papers/wph11-2020-jan-solved.pdf',
    isNew: true,
  },
]

// WPH01, old IAL spec, newest first
const OLD_SPEC: Paper[] = [
  {
    code: 'WPH01/01',
    session: 'June 2019',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2019-june-solved.pdf',
    isNew: true,
  },
  {
    code: 'WPH01/01',
    session: 'January 2019',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2019-jan-solved.pdf',
    isNew: true,
  },
  {
    code: 'WPH01/01',
    session: 'October 2018',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2018-oct-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'June 2018',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2018-june-solved.pdf',
    isNew: true,
  },
  {
    code: 'WPH01/01',
    session: 'January 2018',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2018-jan-solved.pdf',
    isNew: true,
  },
  {
    code: 'WPH01/01',
    session: 'October 2017',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2017-oct-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'June 2017',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2017-june-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'January 2017',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2017-jan-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'June 2016',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2016-june-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'January 2016',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2016-jan-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'June 2015',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2015-june-solved.pdf',
  },
  {
    code: 'WPH01/01',
    session: 'January 2015',
    unit: 'Physics on the Go',
    href: '/papers/wph01-2015-jan-solved.pdf',
  },
]

// 6PH01, UK GCE
const GCE_PAPERS: Paper[] = [
  {
    code: '6PH01/01',
    session: 'June 2016',
    unit: 'Physics on the Go',
    href: '/papers/6ph01-2016-june-solved.pdf',
  },
]

const GROUPS: Record<Qual, Group[]> = {
  ial: [
    {
      label: 'WPH11 · CURRENT SPEC · MECHANICS AND MATERIALS',
      papers: CURRENT_SPEC,
    },
    { label: 'WPH01 · OLD SPEC · PHYSICS ON THE GO', papers: OLD_SPEC },
  ],
  gce: [{ label: '6PH01 · PHYSICS ON THE GO', papers: GCE_PAPERS }],
}

// deterministic background streaks, same on server and client
const STREAKS = (() => {
  const lines: { x1: number; y1: number; x2: number; y2: number; o: number }[] =
    []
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
    lines.push({
      x1,
      y1: y,
      x2: x1 + len * Math.cos(rad),
      y2: y + len * Math.sin(rad),
      o: 0.05 + rnd() * 0.07,
    })
  }
  for (let i = 0; i < 10; i++) {
    const x = 660 + i * 74 + rnd() * 44
    const y1 = -60 + rnd() * 140
    const len = 380 + rnd() * 500
    const rad = ((32 + rnd() * 11) * Math.PI) / 180
    lines.push({
      x1: x,
      y1,
      x2: x + len * Math.cos(rad),
      y2: y1 + len * Math.sin(rad),
      o: 0.04 + rnd() * 0.05,
    })
  }
  return lines
})()

function Backdrop() {
  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 overflow-hidden">
      <div className="absolute left-1/2 top-[6%] -translate-x-1/2 h-[700px] w-[700px] rounded-full bg-[radial-gradient(circle,hsl(12_60%_45%_/_0.15),transparent_65%)] blur-2xl" />
      <svg
        className="absolute inset-0 h-full w-full"
        viewBox="0 0 1440 900"
        preserveAspectRatio="xMidYMid slice"
      >
        <g stroke="hsl(40 12% 68%)" strokeWidth="1" strokeLinecap="round" vectorEffect="non-scaling-stroke">
          {STREAKS.map((l, i) => (
            <line
              key={i}
              x1={l.x1}
              y1={l.y1}
              x2={l.x2}
              y2={l.y2}
              strokeOpacity={l.o}
              vectorEffect="non-scaling-stroke"
            />
          ))}
        </g>
      </svg>
      <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_50%_38%,transparent_52%,hsl(40_14%_5%_/_0.65)_100%)]" />
    </div>
  )
}

function PaperRow({ p }: { p: Paper }) {
  return (
    <a
      href={p.href}
      target="_blank"
      rel="noreferrer"
      aria-label={`${p.code} ${p.session} solved paper`}
      className="group flex items-center gap-3.5 rounded-2xl border border-[hsl(40_8%_18%)] bg-[hsl(40_10%_13%_/_0.85)] px-4 py-3.5 transition-all hover:border-[hsl(38_55%_50%_/_0.45)] hover:bg-[hsl(40_10%_15%)] sm:px-5"
    >
      <span className="rounded-md border border-[hsl(38_55%_50%_/_0.16)] bg-[hsl(38_55%_50%_/_0.08)] px-2 py-1 font-mono text-[12px] tracking-wide text-[hsl(38_50%_58%)]">
        {p.code}
      </span>
      <span className="text-[15px] font-medium text-[hsl(43_30%_86%)]">
        {p.session}
      </span>
      {p.isNew && (
        <span className="rounded-full bg-[hsl(38_55%_50%_/_0.14)] px-2 py-0.5 font-dot text-[9px] tracking-[0.18em] text-[hsl(40_65%_70%)]">
          NEW
        </span>
      )}
      <span className="ml-auto flex items-center gap-2.5 text-[hsl(40_10%_45%)] transition-colors group-hover:text-[hsl(38_55%_62%)]">
        <span className="hidden font-mono text-[11px] opacity-70 sm:block">PDF</span>
        <Download className="h-4 w-4" aria-hidden="true" />
      </span>
    </a>
  )
}

export default function Home() {
  const [qual, setQual] = useState<Qual>('ial')
  const [query, setQuery] = useState('')

  const groups = useMemo(() => {
    const q = query.trim().toLowerCase()
    const base = GROUPS[qual]
    if (!q) return base
    return base
      .map((g) => ({
        ...g,
        papers: g.papers.filter((p) =>
          `${p.session} ${p.code} ${p.unit}`.toLowerCase().includes(q),
        ),
      }))
      .filter((g) => g.papers.length > 0)
  }, [qual, query])

  const first = groups.flatMap((g) => g.papers)[0]
  const canOpen = query.trim().length > 0 && Boolean(first)

  const openFirst = () => {
    if (canOpen && first) window.open(first.href, '_blank', 'noopener')
  }

  return (
    <div className="relative flex min-h-screen flex-col overflow-x-clip bg-[hsl(40_12%_10%)] text-[hsl(43_30%_88%)]">
      <Backdrop />

      <main className="relative z-10 mx-auto w-full max-w-2xl flex-1 px-4 sm:px-6">
        {/* hero */}
        <header className="pb-8 pt-12 text-center sm:pt-16">
          <p className="font-dot text-[12px] tracking-[0.45em] text-[hsl(40_10%_42%)]">
            .·&nbsp;&nbsp;·.&nbsp;&nbsp;.·&nbsp;&nbsp;·.
          </p>
          <h1 className="mt-5 font-dot text-[34px] font-bold leading-none tracking-[0.14em] text-[hsl(43_30%_88%)] [text-shadow:0_0_20px_hsl(38_60%_50%_/_0.3),0_0_60px_hsl(12_60%_45%_/_0.28)] sm:text-[52px]">
            SOLVED PAPERS
          </h1>
          <p className="mt-4 font-dot text-[10px] tracking-[0.2em] text-[hsl(40_10%_55%)] sm:text-[13px] sm:tracking-[0.32em]">
            PHYSICS · UNIT 1 · ONE PAPER AT A TIME
          </p>
        </header>

        {/* sticky controls */}
        <div className="sticky top-0 z-20 -mx-4 bg-[hsl(40_12%_10%_/_0.72)] px-4 py-4 backdrop-blur-md sm:-mx-6 sm:px-6">
          <div className="flex flex-col items-center gap-4">
            <div
              role="tablist"
              aria-label="Qualification"
              className="inline-flex items-center gap-1 rounded-full border border-[hsl(40_8%_20%)] bg-[hsl(40_10%_13%_/_0.85)] p-1"
            >
              {(
                [
                  { id: 'ial', icon: Globe, count: 15 },
                  { id: 'gce', icon: GraduationCap, count: 1 },
                ] as const
              ).map((t) => {
                const active = qual === t.id
                const TabIcon = t.icon
                return (
                  <button
                    key={t.id}
                    role="tab"
                    aria-selected={active}
                    onClick={() => setQual(t.id)}
                    className={`flex h-11 items-center gap-2 rounded-full px-5 text-sm font-medium transition-all sm:px-6 ${
                      active
                        ? 'bg-[hsl(38_55%_55%_/_0.14)] text-[hsl(40_65%_70%)] ring-1 ring-inset ring-[hsl(38_55%_55%_/_0.35)]'
                        : 'text-[hsl(40_10%_58%)] hover:text-[hsl(43_30%_85%)]'
                    }`}
                  >
                    <TabIcon className="h-4 w-4" aria-hidden="true" />
                    {t.id.toUpperCase()}
                    <span className="font-mono text-[11px] opacity-60">
                      {t.count}
                    </span>
                  </button>
                )
              })}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault()
                openFirst()
              }}
              className="relative w-full max-w-xl"
            >
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                type="text"
                aria-label="Search sessions or codes"
                placeholder="Search sessions or codes..."
                className="h-14 w-full rounded-full border border-[hsl(40_8%_22%)] bg-[hsl(40_10%_13%_/_0.9)] pl-12 pr-16 font-mono text-[15px] text-[hsl(43_30%_88%)] outline-none transition-shadow placeholder:text-[hsl(40_10%_42%)] shadow-[0_0_34px_-10px_hsl(12_60%_45%_/_0.4)] focus:border-[hsl(12_55%_55%_/_0.45)] focus:shadow-[0_0_60px_-8px_hsl(12_60%_50%_/_0.6)]"
              />
              <button
                type="submit"
                disabled={!canOpen}
                aria-label="Open first result"
                className="absolute right-2 top-1/2 grid h-10 w-10 -translate-y-1/2 place-items-center rounded-full bg-[hsl(12_55%_45%_/_0.16)] text-[hsl(14_70%_68%)] ring-1 ring-inset ring-[hsl(12_55%_60%_/_0.35)] transition hover:bg-[hsl(12_55%_50%_/_0.3)] disabled:opacity-30"
              >
                <ArrowUp className="h-4.5 w-4.5" aria-hidden="true" />
              </button>
            </form>
          </div>
        </div>

        {/* results */}
        {groups.length === 0 ? (
          <p className="py-16 text-center font-dot text-xs tracking-[0.3em] text-[hsl(40_10%_42%)]">
            NO MATCHES · TRY A SESSION OR CODE
          </p>
        ) : (
          groups.map((g) => (
            <section key={g.label} className="mt-7">
              <div className="flex flex-col gap-1 px-1 sm:flex-row sm:items-baseline sm:justify-between">
                <h2 className="font-dot text-[11px] tracking-[0.28em] text-[hsl(38_35%_52%)]">
                  {g.label}
                </h2>
                <span className="font-dot text-[10px] tracking-[0.2em] text-[hsl(40_10%_42%)]">
                  {g.papers.length} {g.papers.length === 1 ? 'PAPER' : 'PAPERS'}
                </span>
              </div>
              <div className="mt-3 flex flex-col gap-2">
                {g.papers.map((p) => (
                  <PaperRow key={p.href} p={p} />
                ))}
              </div>
            </section>
          ))
        )}
      </main>

      <footer className="relative z-10 mt-auto py-6 text-center">
        <p className="px-6 text-[11px] leading-relaxed text-[hsl(40_10%_38%)]">
          Question papers and mark schemes © Pearson Education Ltd · not
          affiliated with Pearson · for private study
        </p>
      </footer>
    </div>
  )
}
