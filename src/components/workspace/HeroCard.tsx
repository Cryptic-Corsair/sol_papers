'use client'

import { memo } from 'react'
import { ArrowUp, BookOpen } from 'lucide-react'
import { TOTAL_PAPERS } from '@/lib/papers'

const OrbitDecoration = memo(function OrbitDecoration() {
  return (
    <div className="relative hidden h-64 w-64 shrink-0 lg:block" aria-hidden="true">
      <div className="animate-orbit absolute inset-0">
        <svg viewBox="0 0 200 200" fill="none" className="h-full w-full">
          <ellipse cx="100" cy="100" rx="92" ry="58" stroke="var(--ink)" strokeOpacity="0.18" transform="rotate(-18 100 100)" />
          <ellipse cx="100" cy="100" rx="92" ry="58" stroke="var(--ink)" strokeOpacity="0.18" transform="rotate(38 100 100)" />
          <ellipse cx="100" cy="100" rx="70" ry="88" stroke="var(--ink)" strokeOpacity="0.14" transform="rotate(10 100 100)" />
        </svg>
      </div>
      {/* tiny accent dots on the orbits */}
      <span className="absolute right-8 top-7 h-2 w-2 rounded-full bg-rust/70" />
      <span className="absolute bottom-9 left-7 h-1.5 w-1.5 rounded-full bg-coral/80" />
      <span className="absolute bottom-2 right-16 h-2 w-2 rounded-full bg-rust/40" />
      {/* center book tile */}
      <div className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2">
        <div className="grid h-24 w-24 place-items-center rounded-3xl border border-ink/15 bg-card/80 shadow-[0_16px_40px_-18px_rgba(61,43,31,0.35)] backdrop-blur">
          <BookOpen className="h-9 w-9 text-rust/80" strokeWidth={1.6} aria-hidden="true" />
        </div>
      </div>
    </div>
  )
})

const HeroCard = memo(function HeroCard({ onBrowse }: { onBrowse: () => void }) {
  return (
    <section className="relative overflow-hidden rounded-[2rem] border border-ink/10 bg-gradient-to-bl from-card via-card to-card-2 px-6 py-10 shadow-[0_24px_60px_-30px_rgba(61,43,31,0.3)] sm:px-10 sm:py-14 md:px-14 md:py-16">
      <div className="flex items-start justify-between gap-8">
        <div className="min-w-0">
          {/* badge row */}
          <div className="flex flex-wrap items-center gap-3 sm:gap-4">
            <span className="inline-flex items-center gap-2 rounded-full bg-badge px-4 py-2 font-display text-xs font-semibold tracking-[0.14em] text-badge-ink uppercase">
              <BookOpen className="h-3.5 w-3.5" aria-hidden="true" />
              Solved papers
            </span>
            <span className="font-display text-xs font-bold tracking-[0.22em] text-faint uppercase">
              Pearson Edexcel · Physics
            </span>
          </div>

          {/* headline */}
          <h1 className="mt-8 font-display text-[17vw] leading-[0.95] font-semibold tracking-tight text-ink sm:mt-10 sm:text-7xl lg:text-[104px] xl:text-[112px]">
            Past papers,
            <br />
            <span className="text-rust">solved.</span>
          </h1>

          <p className="mt-8 max-w-lg text-xl leading-relaxed text-ink/75 sm:text-2xl">
            Pearson&rsquo;s own question paper with its mark scheme worked into it. Read here in
            the browser, download one — or tick a batch — and print.
          </p>
        </div>

        <OrbitDecoration />
      </div>

      {/* stats row */}
      <div className="mt-10 border-t border-ink/10 pt-6 sm:mt-14">
        <div className="flex flex-wrap items-center gap-x-10 gap-y-3">
          <span className="font-display text-[11px] font-bold tracking-[0.22em] text-faint uppercase">
            Question paper + mark scheme
          </span>
          <span className="font-display text-[11px] font-bold tracking-[0.22em] text-faint uppercase">
            {TOTAL_PAPERS} sessions
          </span>
          <span className="font-display text-[11px] font-bold tracking-[0.22em] text-faint uppercase">
            For private study
          </span>
          <button
            type="button"
            onClick={onBrowse}
            className="ml-auto inline-flex items-center gap-2 rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink shadow-sm transition-all hover:-translate-y-0.5 hover:shadow-[0_12px_26px_-14px_rgba(61,43,31,0.45)] active:translate-y-0"
          >
            <ArrowUp className="h-4 w-4 rotate-45" aria-hidden="true" />
            Browse the archive
          </button>
        </div>
      </div>
    </section>
  )
})

export default HeroCard
