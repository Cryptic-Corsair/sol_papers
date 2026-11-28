'use client'

import { memo } from 'react'
import { ArrowUp, Atom, BadgeCheck, Command, FileCheck2, Search } from 'lucide-react'
import { TOTAL_PAPERS, UNITS } from '@/lib/papers'

interface FooterProps {
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

const FooterLink = memo(function FooterLink({
  label,
  sub,
  onClick,
  icon,
}: {
  label: string
  sub: string
  onClick: () => void
  icon?: React.ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="group flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-colors hover:bg-ink/[0.05]"
    >
      {icon && (
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-ink/[0.06] text-ink/70">
          {icon}
        </span>
      )}
      <span className="min-w-0 flex-1">
        <span className="block font-sans text-[15px] font-bold text-ink">{label}</span>
        <span className="mt-0.5 block truncate font-mono text-[11px] tracking-wide text-faint">
          {sub}
        </span>
      </span>
    </button>
  )
})

const Footer = memo(function Footer({ onSearch, onAbout, onJump }: FooterProps) {
  return (
    <footer className="mt-20 border-t border-ink/10 bg-card-2">
      <div className="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-14">
        <div className="grid gap-12 lg:grid-cols-[1.2fr_2fr]">
          {/* brand column */}
          <div>
            <div className="flex items-center gap-3">
              <span className="grid h-11 w-11 place-items-center rounded-2xl bg-ink text-paper">
                <Atom className="h-5.5 w-5.5" aria-hidden="true" />
              </span>
              <div className="leading-none">
                <p className="font-display text-xl font-semibold tracking-tight text-ink">
                  Physics Solved
                </p>
                <p className="mt-1.5 font-mono text-[10px] font-medium tracking-[0.22em] text-faint uppercase">
                  Edexcel IAL · GCE
                </p>
              </div>
            </div>
            <p className="mt-5 max-w-sm text-[15px] leading-relaxed text-ink/70">
              Pearson&rsquo;s own question papers with their mark schemes worked in, one unit and
              specification at a time. {TOTAL_PAPERS} sittings, frozen byte for byte.
            </p>
            <p className="mt-4 font-mono text-xs tracking-wider text-faint">
              {UNITS.flatMap((u) => u.variants.map((v) => v.code)).join(' · ')}
            </p>
          </div>

          {/* link columns */}
          <div className="grid gap-10 sm:grid-cols-3">
            <div>
              <p className="px-3 font-display text-[11px] font-bold tracking-[0.28em] text-faint uppercase">
                Browse
              </p>
              <div className="mt-3 space-y-1">
                {UNITS.map((u) => (
                  <FooterLink
                    key={u.index}
                    label={`Unit ${u.index}`}
                    sub={u.name}
                    onClick={() => onJump(`unit-${u.index}`)}
                    icon={<span className="font-display text-sm font-semibold">{u.index}</span>}
                  />
                ))}
              </div>
            </div>

            <div>
              <p className="px-3 font-display text-[11px] font-bold tracking-[0.28em] text-faint uppercase">
                Study tools
              </p>
              <div className="mt-3 space-y-1">
                <FooterLink
                  label="Search"
                  sub="find a session · ⌘ K"
                  onClick={onSearch}
                  icon={<Search className="h-4 w-4" aria-hidden="true" />}
                />
                <FooterLink
                  label="Batch download"
                  sub="tick papers, then ZIP the lot"
                  onClick={() => onJump('unit-01')}
                  icon={<FileCheck2 className="h-4 w-4" aria-hidden="true" />}
                />
                <FooterLink
                  label="Back to top"
                  sub="start over"
                  onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
                  icon={<ArrowUp className="h-4 w-4" aria-hidden="true" />}
                />
              </div>
            </div>

            <div>
              <p className="px-3 font-display text-[11px] font-bold tracking-[0.28em] text-faint uppercase">
                Good to know
              </p>
              <ul className="mt-3 space-y-3 px-3 text-[13px] leading-relaxed text-muted">
                <li className="flex gap-2.5">
                  <BadgeCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600/70" aria-hidden="true" />
                  Ticked papers are stored only in this browser.
                </li>
                <li className="flex gap-2.5">
                  <Command className="mt-0.5 h-4 w-4 shrink-0 text-ink/40" aria-hidden="true" />
                  Files are checksum-pinned, so they can never drift.
                </li>
              </ul>
            </div>
          </div>
        </div>

        {/* legal row */}
        <div className="mt-12 flex flex-wrap items-center justify-between gap-x-6 gap-y-3 border-t border-ink/10 pt-6">
          <p className="max-w-2xl text-[13px] leading-relaxed text-muted">
            © 2026 Physics Solved · Question papers and mark schemes © Pearson Education Ltd. Not
            affiliated with or endorsed by Pearson Education Ltd. For private study.
          </p>
          <button
            type="button"
            onClick={onAbout}
            className="rounded-full px-3 py-1.5 text-[13px] font-semibold text-ink/70 transition hover:bg-ink/5 hover:text-ink"
          >
            About &amp; disclaimer
          </button>
        </div>
      </div>
    </footer>
  )
})

export default Footer
