'use client'

import { memo } from 'react'
import { ArrowRight } from 'lucide-react'
import type { Paper, Unit, UnitColor, Variant } from '@/lib/papers'

const UNIT_TEXT: Record<UnitColor, string> = {
  coral: 'unit-text-coral',
  green: 'unit-text-green',
  violet: 'unit-text-violet',
  amber: 'unit-text-amber',
}

const UNIT_CHIP: Record<UnitColor, string> = {
  coral: 'unit-chip-coral',
  green: 'unit-chip-green',
  violet: 'unit-chip-violet',
  amber: 'unit-chip-amber',
}

export const UNIT_CHIP_DARK: Record<UnitColor, string> = {
  coral: 'bg-coral/15 text-coral',
  green: 'bg-emerald-500/15 text-emerald-400',
  violet: 'bg-violet-500/15 text-violet-300',
  amber: 'bg-amber-500/15 text-amber-400',
}

interface PaperRowProps {
  paper: Paper
  variantColor: UnitColor
  onOpen: (paper: Paper) => void
}

const PaperRow = memo(function PaperRow({
  paper,
  variantColor,
  onOpen,
}: PaperRowProps) {
  return (
    <div className="group flex items-center gap-3 py-3.5 transition-colors sm:gap-4 sm:py-4">
      {/* title */}
      <button
        type="button"
        onClick={() => onOpen(paper)}
        className="min-w-0 flex-1 text-left"
        aria-label={`Open ${paper.session} solved paper`}
      >
        <p className="truncate font-sans text-base font-bold text-ink sm:text-lg">
          {paper.session} · Paper 1
        </p>
        <p className="mt-0.5 truncate text-sm text-muted sm:text-[15px]">
          worked against {paper.session} MS
        </p>
      </button>

      {/* meta */}
      <p className="hidden shrink-0 text-[15px] text-muted md:block">
        {paper.pages} pages · {paper.marks} marks
      </p>

      {/* actions */}
      <div className="flex shrink-0 items-center gap-2 sm:gap-3">
        <button
          type="button"
          onClick={() => onOpen(paper)}
          className={`inline-flex items-center gap-2 rounded-full px-4 py-2.5 font-display text-sm font-semibold transition-all hover:brightness-[0.98] active:scale-[0.98] sm:px-5 ${UNIT_CHIP[variantColor]}`}
        >
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
          <span className="hidden sm:inline">Open</span>
        </button>
      </div>
    </div>
  )
})

interface UnitCardProps {
  unit: Unit
  variant: Variant
  onOpen: (paper: Paper) => void
}

const UnitCard = memo(function UnitCard({
  unit,
  variant,
  onOpen,
}: UnitCardProps) {
  return (
    <section
      aria-label={`${variant.code} ${variant.unitName}`}
      className="rounded-[2rem] border border-ink/10 atmospheric-card px-5 py-6 shadow-[0_18px_44px_-28px_rgba(61,43,31,0.3)] sm:px-8 sm:py-8"
    >
      {/* header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:gap-5">
        <div className="flex min-w-0 flex-1 items-center gap-4 sm:gap-5">
          <span
            className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl font-display text-2xl font-semibold sm:h-14 sm:w-14 ${UNIT_CHIP[variant.color]}`}
            aria-hidden="true"
          >
            {unit.index}
          </span>
          <div className="min-w-0">
            <p className={`text-sm font-extrabold tracking-[0.14em] ${UNIT_TEXT[variant.color]}`}>
              {variant.code}
            </p>
            <h3 className="mt-0.5 font-display text-xl font-semibold tracking-tight text-ink sm:text-2xl">
              {variant.title}
            </h3>
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-3 sm:gap-4">
          <p className="text-[15px] font-semibold text-ink/70">
            {variant.papers.length} solved
          </p>
        </div>
      </div>

      {/* rows */}
      <div className="mt-4 divide-y divide-ink/[0.06]">
        {variant.papers.map((p) => (
          <PaperRow
            key={p.href}
            paper={p}
            variantColor={variant.color}
            onOpen={onOpen}
          />
        ))}
      </div>
    </section>
  )
})

export default UnitCard
