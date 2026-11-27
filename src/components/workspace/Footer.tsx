'use client'

import { memo } from 'react'
import {
  ArrowRight,
  ArrowUp,
  BadgeCheck,
  Command,
  Download,
  FileCheck2,
  Palette,
  Search,
} from 'lucide-react'
import { UNITS } from '@/lib/papers'
import { UNIT_CHIP_DARK } from './UnitCard'

interface FooterProps {
  onSearch: () => void
  onAppearance: () => void
  onDisclaimer: () => void
  onPickUnit: (code: string) => void
}

const Footer = memo(function Footer({
  onSearch,
  onAppearance,
  onDisclaimer,
  onPickUnit,
}: FooterProps) {
  return (
    <footer className="club-footer relative mt-20 bg-[#2e2016] text-[#fdf3e7]">
      <div className="mx-auto max-w-7xl px-5 py-14 sm:px-8 sm:py-16">
        {/* top grid */}
        <div className="grid gap-12 lg:grid-cols-[1.6fr_1fr]">
          {/* THE COURSE */}
          <div>
            <p className="font-display text-[11px] font-bold tracking-[0.3em] text-[#fdf3e7]/45 uppercase">
              The course
            </p>
            <div className="mt-2 flex flex-wrap items-baseline justify-between gap-3">
              <h2 className="font-display text-3xl font-semibold tracking-tight sm:text-4xl">
                Explore by unit
              </h2>
              <p className="font-mono text-sm tracking-wide text-[#fdf3e7]/45">
                {UNITS.map((u) => u.code).join(' · ')}
              </p>
            </div>

            <div className="mt-7 grid gap-3 sm:grid-cols-2">
              {UNITS.map((u) => (
                <button
                  key={u.code}
                  type="button"
                  onClick={() => onPickUnit(u.code)}
                  className="group flex w-full items-center gap-4 rounded-2xl border border-white/[0.07] bg-[#32251b] p-4 text-left transition-colors hover:border-white/[0.16] hover:bg-[#3a2c20]"
                >
                  <span
                    className={`grid h-12 w-12 shrink-0 place-items-center rounded-xl font-display text-lg font-semibold ${UNIT_CHIP_DARK[u.color]}`}
                    aria-hidden="true"
                  >
                    {u.index}
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate font-sans font-bold text-[#fdf3e7]">
                      {u.name}
                    </span>
                    <span className="mt-0.5 block font-mono text-sm text-[#fdf3e7]/50">
                      {u.code}
                    </span>
                  </span>
                  <ArrowRight
                    className="h-4.5 w-4.5 shrink-0 text-[#fdf3e7]/40 transition-transform group-hover:translate-x-1 group-hover:text-[#fdf3e7]/80"
                    aria-hidden="true"
                  />
                </button>
              ))}
            </div>
          </div>

          {/* THE WORKSPACE */}
          <div>
            <p className="font-display text-[11px] font-bold tracking-[0.3em] text-[#fdf3e7]/45 uppercase">
              The workspace
            </p>
            <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight sm:text-4xl">
              Study tools
            </h2>

            <ul className="mt-7 divide-y divide-white/[0.06]">
              {[
                {
                  icon: FileCheck2,
                  title: 'Solved papers',
                  desc: 'Mark schemes worked into the script',
                  action: () => document.getElementById('archive')?.scrollIntoView({ behavior: 'smooth' }),
                },
                {
                  icon: Download,
                  title: 'Batch download',
                  desc: 'Tick papers, then ZIP the lot',
                  action: () => document.getElementById('archive')?.scrollIntoView({ behavior: 'smooth' }),
                },
                {
                  icon: BadgeCheck,
                  title: 'Frozen files',
                  desc: 'Checksum-pinned, never regenerated',
                  action: () => document.getElementById('archive')?.scrollIntoView({ behavior: 'smooth' }),
                },
                {
                  icon: Palette,
                  title: 'Appearance',
                  desc: 'Themes, colours and type',
                  action: onAppearance,
                },
                {
                  icon: Search,
                  title: 'Search',
                  desc: 'Find a session · ⌘K',
                  action: onSearch,
                },
              ].map((item) => (
                <li key={item.title}>
                  <button
                    type="button"
                    onClick={item.action}
                    className="group flex w-full items-center gap-4 rounded-xl px-1 py-4 text-left transition-colors hover:bg-white/[0.04] sm:px-3"
                  >
                    <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-white/[0.06] text-[#fdf3e7]/80">
                      <item.icon className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block font-sans font-bold text-[#fdf3e7]">{item.title}</span>
                      <span className="mt-0.5 block text-sm text-[#fdf3e7]/55">{item.desc}</span>
                    </span>
                    <ArrowRight
                      className="h-4.5 w-4.5 shrink-0 text-[#fdf3e7]/35 transition-transform group-hover:translate-x-1 group-hover:text-[#fdf3e7]/80"
                      aria-hidden="true"
                    />
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* notice row */}
        <div className="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-white/[0.08] py-5">
          <p className="flex items-center gap-3 text-[15px] text-[#fdf3e7]/75">
            <BadgeCheck className="h-5 w-5 text-emerald-400" aria-hidden="true" />
            Your ticked papers are stored locally in this browser.
          </p>
          <p className="flex items-center gap-2.5 text-[15px] text-[#fdf3e7]/75">
            <Command className="h-4 w-4" aria-hidden="true" />
            Search shortcut
            <kbd className="rounded-md border border-white/15 bg-white/[0.06] px-2 py-0.5 font-mono text-[11px] tracking-widest">
              ⌘ K
            </kbd>
          </p>
        </div>

        {/* legal row */}
        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-white/[0.08] py-6">
          <p className="max-w-2xl text-sm leading-relaxed text-[#fdf3e7]/55">
            © 2026 Solved Papers · Question papers and mark schemes © Pearson Education Ltd. Not
            affiliated with or endorsed by Pearson Education Ltd. For private study.
          </p>
          <div className="flex items-center gap-2 sm:gap-5">
            <button
              type="button"
              onClick={onDisclaimer}
              className="rounded-full text-[15px] font-semibold text-[#fdf3e7]/75 transition hover:text-[#fdf3e7]"
            >
              Disclaimer &amp; legal
            </button>
            <button
              type="button"
              onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
              className="flex items-center gap-2 rounded-full text-[15px] font-semibold text-[#fdf3e7]/85 transition hover:text-[#fdf3e7]"
            >
              Back to top
              <ArrowUp className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        </div>
      </div>
    </footer>
  )
})

export default Footer
