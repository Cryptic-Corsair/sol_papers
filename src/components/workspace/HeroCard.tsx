'use client'

import { memo } from 'react'
import { ArrowUp, BookOpen } from 'lucide-react'
import { TOTAL_PAPERS } from '@/lib/papers'

const HeroDecoration = memo(function HeroDecoration() {
  return (
    <div className="pointer-events-none absolute -right-28 -top-28 hidden h-[27rem] w-[27rem] place-items-center opacity-85 lg:grid xl:-right-40 xl:-top-40 xl:h-[36rem] xl:w-[36rem]" aria-hidden="true">
      <svg viewBox="0 0 200 200" fill="none" className="h-full w-full">
        <path d="M24 24H91V91H24Z" fill="var(--rust)" fillOpacity=".16" />
        <path d="M109 24L176 91H109Z" fill="var(--rust)" fillOpacity=".34" />
        <path d="M24 109H91V176L24 109Z" fill="var(--rust)" fillOpacity=".24" />
        <path d="M109 109H176V176H109Z" fill="var(--rust)" fillOpacity=".12" />
      </svg>
    </div>
  )
})

const HeroCard = memo(function HeroCard({ onBrowse }: { onBrowse: () => void }) {
  return (
    <section className="relative overflow-hidden rounded-[2rem] border border-ink/10 bg-gradient-to-bl from-card via-card to-card-2 px-6 py-10 shadow-[0_24px_60px_-30px_rgba(61,43,31,0.3)] sm:px-10 sm:py-14 md:px-14 md:py-16">
      <div className="relative z-10">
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
            Solved Edexcel IAL Physics past papers, with mark-scheme answers placed directly into each paper. Preview them online or download the PDFs.
          </p>
        </div>

        <HeroDecoration />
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
