'use client'

import { memo, useEffect, useRef } from 'react'
import { ArrowUpRight, ArrowUp, BadgeCheck, Command, FileCheck2, Search } from 'lucide-react'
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
      className="group flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-colors duration-200 hover:bg-ink/[0.055] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rust"
    >
      {icon && (
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg border border-ink/[0.07] bg-card/75 text-ink/65 transition-colors group-hover:border-ink/15 group-hover:text-ink">
          {icon}
        </span>
      )}
      <span className="min-w-0 flex-1">
        <span className="block font-sans text-[14px] font-semibold text-ink">{label}</span>
        <span className="mt-0.5 block truncate font-mono text-[10px] tracking-wide text-muted">
          {sub}
        </span>
      </span>
      <ArrowUpRight className="h-3.5 w-3.5 shrink-0 text-faint opacity-0 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5 group-hover:opacity-100" aria-hidden="true" />
    </button>
  )
})

const Footer = memo(function Footer({ onSearch, onAbout, onJump }: FooterProps) {
  const spectrumRef = useRef<HTMLDivElement>(null)

  // The atmospheric ribbons are blurred, full-width gradients. Keep their
  // motion paused while the footer is off-screen to avoid spending GPU time
  // on an effect the reader cannot see.
  useEffect(() => {
    const spectrum = spectrumRef.current
    if (!spectrum || typeof IntersectionObserver === 'undefined') return
    const observer = new IntersectionObserver(
      ([entry]) => {
        spectrum.dataset.visible = entry.isIntersecting ? 'true' : 'false'
      },
      { rootMargin: '160px 0px' },
    )
    observer.observe(spectrum)
    return () => observer.disconnect()
  }, [])

  return (
    <footer className="mt-24 px-3 sm:px-6">
      <div className="relative mx-auto max-w-7xl overflow-hidden rounded-t-[30px] border border-b-0 border-ink/10 bg-transparent shadow-[0_-16px_50px_-36px_rgba(0,0,0,0.32)]">
        <div aria-hidden="true" className="footer-surface" />
        <div ref={spectrumRef} aria-hidden="true" className="footer-spectrum">
          <span className="footer-spectrum__ribbon footer-spectrum__ribbon--1" />
          <span className="footer-spectrum__ribbon footer-spectrum__ribbon--2" />
          <span className="footer-spectrum__ribbon footer-spectrum__ribbon--3" />
          <span className="footer-spectrum__ribbon footer-spectrum__ribbon--4" />
          <span className="footer-spectrum__ribbon footer-spectrum__ribbon--5" />
        </div>
        <div className="pointer-events-none absolute -right-24 -top-36 h-80 w-80 rounded-full border border-ink/[0.055]" />
        <div className="pointer-events-none absolute -right-12 -top-24 h-56 w-56 rounded-full border border-ink/[0.055]" />

        <div className="relative z-10 border-b border-ink/10 px-6 pb-8 pt-8 sm:px-9 sm:pb-10 sm:pt-10">
          <div className="flex flex-col justify-between gap-7 md:flex-row md:items-end">
            <div className="max-w-xl">
              <div className="flex items-center gap-3.5">
                <span className="grid h-11 w-11 shrink-0 place-items-center rounded-[13px] bg-ink text-paper shadow-sm">
                  <svg viewBox="0 0 28 28" className="h-[23px] w-[23px]" aria-hidden="true">
                    <path
                      fill="currentColor"
                      d="M1.5 1.5H12.5V12.5H1.5Z M16 1.5L26.5 12.5H16Z M1.5 16H12L12 26.5Z M16 16H26.5V26.5H16Z"
                    />
                  </svg>
                </span>
                <div className="leading-none">
                  <p className="font-display text-[17px] font-semibold tracking-[0.08em] text-ink sm:text-lg">
                    SOLVED PAPERS
                  </p>
                  <p className="mt-2 font-mono text-[9px] font-medium tracking-[0.19em] text-muted">
                    EDEXCEL INTERNATIONAL A LEVEL · PHYSICS
                  </p>
                </div>
              </div>
              <p className="mt-6 max-w-lg text-[14px] leading-[1.8] text-ink/70 sm:text-[15px]">
                Past papers, solved with answers based on Pearson mark schemes and placed directly
                into each paper. Open and solve them right in the browser.
              </p>
            </div>

            <div className="flex shrink-0 items-end gap-5 border-t border-ink/10 pt-5 md:border-l md:border-t-0 md:pl-7 md:pt-0">
              <div>
                <p className="font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
                  {TOTAL_PAPERS}
                </p>
                <p className="mt-1 font-mono text-[9px] font-semibold tracking-[0.18em] text-muted">
                  SOLVED PAPERS
                </p>
              </div>
              <div className="mb-1 h-9 w-px bg-ink/10" />
              <div>
                <p className="font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
                  {UNITS.length}
                </p>
                <p className="mt-1 font-mono text-[9px] font-semibold tracking-[0.18em] text-muted">
                  UNITS
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="relative z-10 grid gap-8 px-5 py-8 sm:grid-cols-2 sm:px-7 lg:grid-cols-[1.05fr_1fr_1fr] lg:gap-10 lg:px-9 lg:py-9">
          <section>
            <p className="px-3 font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
              BROWSE THE ARCHIVE
            </p>
            <div className="mt-3 grid grid-cols-2 gap-x-2 gap-y-1">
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
          </section>

          <section>
            <p className="px-3 font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
              QUICK ACCESS
            </p>
            <div className="mt-3 space-y-1">
              <FooterLink
                label="Search papers"
                sub="Find a session or paper"
                onClick={onSearch}
                icon={<Search className="h-4 w-4" aria-hidden="true" />}
              />
              <FooterLink
                label="Solve a paper"
                sub="Write on the blank paper in the reader"
                onClick={() => onJump('unit-01')}
                icon={<FileCheck2 className="h-4 w-4" aria-hidden="true" />}
              />
              <FooterLink
                label="Back to top"
                sub="Return to the beginning"
                onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
                icon={<ArrowUp className="h-4 w-4" aria-hidden="true" />}
              />
            </div>
          </section>

          <section className="sm:col-span-2 lg:col-span-1">
            <p className="px-3 font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
              THE DETAILS
            </p>
            <div className="mt-3 space-y-3 px-3">
              <p className="flex gap-2.5 text-[12px] leading-relaxed text-muted">
                <BadgeCheck className="mt-0.5 h-4 w-4 shrink-0 text-rust/75" aria-hidden="true" />
                Your ink is saved only in this browser — no account, nothing sent anywhere.
              </p>
              <p className="flex gap-2.5 text-[12px] leading-relaxed text-muted">
                <Command className="mt-0.5 h-4 w-4 shrink-0 text-muted/70" aria-hidden="true" />
                Papers open in the reader; the last 3 you annotate stay saved with their progress.
              </p>
              <p className="pt-1 font-mono text-[9px] leading-[1.8] tracking-[0.08em] text-faint">
                {UNITS.flatMap((u) => u.variants.map((v) => v.code)).join(' · ')}
              </p>
            </div>
          </section>
        </div>

        <div className="relative z-10 border-t border-ink/10 px-6 pb-7 pt-7 sm:px-9 sm:pb-8 sm:pt-8">
          <div className="relative flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <p className="max-w-2xl text-[11px] leading-relaxed text-muted">
            © 2026 Solved Papers. Question papers and mark schemes © Pearson Education Ltd. Not
            affiliated with or endorsed by Pearson Education Ltd. For private study.
          </p>
          <button
            type="button"
            onClick={onAbout}
            className="inline-flex shrink-0 items-center gap-2 self-start rounded-full border border-ink/10 bg-card/65 px-4 py-2 text-[12px] font-semibold text-ink/75 transition-colors hover:border-ink/20 hover:bg-card hover:text-ink sm:self-auto"
          >
            About &amp; disclaimer
            <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
          </div>
        </div>
        <div className="relative z-0 h-56 sm:h-72" aria-hidden="true" />
      </div>
    </footer>
  )
})

export default Footer
