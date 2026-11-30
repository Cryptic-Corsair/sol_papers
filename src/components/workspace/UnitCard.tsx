'use client'

import { memo } from 'react'
import { Check, Download, Eye } from 'lucide-react'
import type { Paper, Unit, UnitColor, Variant } from '@/lib/papers'

const UNIT_TEXT: Record<UnitColor, string> = {
  coral: 'text-coral',
  green: 'text-emerald-600',
  violet: 'text-violet-500',
  amber: 'text-amber-600',
}

const UNIT_CHIP: Record<UnitColor, string> = {
  coral: 'bg-blush text-coral-ink',
  green: 'bg-emerald-50 text-emerald-700',
  violet: 'bg-violet-50 text-violet-600',
  amber: 'bg-amber-50 text-amber-700',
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
  ticked: boolean
  onTick: (href: string) => void
  onPreview: (paper: Paper) => void
}

const PaperRow = memo(function PaperRow({
  paper,
  variantColor,
  ticked,
  onTick,
  onPreview,
}: PaperRowProps) {
  return (
    <div className="group flex items-center gap-3 py-3.5 transition-colors sm:gap-4 sm:py-4">
      {/* tick */}
      <button
        type="button"
        onClick={() => onTick(paper.href)}
        aria-pressed={ticked}
        aria-label={ticked ? `Untick ${paper.session} paper` : `Tick ${paper.session} paper`}
        className={`grid h-10 w-10 shrink-0 place-items-center rounded-full border-2 transition-all active:scale-95 sm:h-11 sm:w-11 ${
          ticked
            ? 'border-coral bg-coral text-white shadow-[0_6px_16px_-6px_rgba(255,107,107,0.7)]'
            : 'border-ink/15 text-transparent hover:border-coral/70 hover:bg-coral/5'
        }`}
      >
        <Check className="h-5 w-5" strokeWidth={3} aria-hidden="true" />
      </button>

      {/* title */}
      <button
        type="button"
        onClick={() => onPreview(paper)}
        className="min-w-0 flex-1 text-left"
        aria-label={`Preview ${paper.session} solved paper`}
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
          onClick={() => onPreview(paper)}
          className="inline-flex items-center gap-2 rounded-full border border-ink/15 bg-card px-4 py-2.5 font-display text-sm font-semibold text-ink/85 transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:px-5"
        >
          <Eye className="h-4 w-4" aria-hidden="true" />
          <span className="hidden sm:inline">Preview</span>
        </button>
        <a
          href={paper.href}
          download
          className={`inline-flex items-center gap-2 rounded-full px-4 py-2.5 font-display text-sm font-semibold transition-all hover:brightness-[0.98] active:scale-[0.98] sm:px-5 ${UNIT_CHIP[variantColor]}`}
        >
          <Download className="h-4 w-4" aria-hidden="true" />
          <span className="hidden sm:inline">Download</span>
        </a>
      </div>
    </div>
  )
})

interface UnitCardProps {
  unit: Unit
  variant: Variant
  ticked: Set<string>
  onTick: (href: string) => void
  onTickAll: (variant: Variant) => void
  onPreview: (paper: Paper) => void
}

const UnitCard = memo(function UnitCard({
  unit,
  variant,
  ticked,
  onTick,
  onTickAll,
  onPreview,
}: UnitCardProps) {
  const tickedCount = variant.papers.filter((p) => ticked.has(p.href)).length
  const allTicked = variant.papers.every((p) => ticked.has(p.href))

  return (
    <section
      aria-label={`${variant.code} ${unit.name}`}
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
            {tickedCount > 0 ? `${tickedCount} / ${variant.papers.length} ticked` : `${variant.papers.length} solved`}
          </p>
          <button
            type="button"
            onClick={() => onTickAll(variant)}
            className="rounded-full border border-ink/15 bg-card px-4 py-2 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:px-5"
          >
            {allTicked ? 'Untick all' : 'Tick all'}
          </button>
        </div>
      </div>

      {/* rows */}
      <div className="mt-4 divide-y divide-ink/[0.06]">
        {variant.papers.map((p) => (
          <PaperRow
            key={p.href}
            paper={p}
            variantColor={variant.color}
            ticked={ticked.has(p.href)}
            onTick={onTick}
            onPreview={onPreview}
          />
        ))}
      </div>
    </section>
  )
})

export default UnitCard
