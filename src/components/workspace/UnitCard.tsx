'use client'

import { memo } from 'react'
import { Check, Download, Eye } from 'lucide-react'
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
    <article
      className={`group grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-3 rounded-2xl border border-transparent px-2.5 py-3 transition-all duration-200 hover:border-ink/[0.07] hover:bg-ink/[0.025] sm:gap-x-4 sm:px-3 sm:py-3.5 ${ticked ? 'bg-ink/[0.025]' : ''}`}
    >
      <button
        type="button"
        onClick={() => onTick(paper.href)}
        aria-pressed={ticked}
        aria-label={ticked ? `Untick ${paper.session} paper` : `Tick ${paper.session} paper`}
        className={`grid h-9 w-9 shrink-0 place-items-center rounded-full border transition-all active:scale-95 sm:h-10 sm:w-10 ${
          ticked
            ? `border-transparent ${UNIT_CHIP[variantColor]}`
            : 'border-ink/20 text-transparent hover:border-ink/40 hover:bg-ink/[0.04]'
        }`}
      >
        <Check className="h-4 w-4" strokeWidth={2.8} aria-hidden="true" />
      </button>

      <button
        type="button"
        onClick={() => onPreview(paper)}
        className="min-w-0 py-0.5 text-left"
        aria-label={`Preview ${paper.session} solved paper`}
      >
        <span className="block truncate font-display text-base font-semibold tracking-tight text-ink sm:text-lg">
          {paper.session} <span className="font-sans font-medium text-ink/55">· Paper 1</span>
        </span>
        <span className="mt-0.5 block truncate text-xs font-medium text-muted sm:text-sm">
          Worked against {paper.session} mark scheme
        </span>
        <span className="mt-1.5 block text-[11px] font-semibold tracking-wide text-muted md:hidden">
          {paper.pages} pages <span className="mx-1 text-faint">/</span> {paper.marks} marks
        </span>
      </button>

      <div className="col-span-1 col-start-2 row-start-2 hidden items-center gap-2 text-xs font-semibold text-muted md:flex lg:col-span-1 lg:col-start-3 lg:row-start-1">
        <span className="rounded-full border border-ink/[0.08] bg-card/70 px-3 py-1.5">
          {paper.pages} pages
        </span>
        <span className="rounded-full border border-ink/[0.08] bg-card/70 px-3 py-1.5">
          {paper.marks} marks
        </span>
      </div>

      <div className="col-start-3 row-span-2 row-start-1 flex shrink-0 items-center gap-1.5 sm:gap-2">
        <button
          type="button"
          onClick={() => onPreview(paper)}
          aria-label={`Preview ${paper.session} paper`}
          className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-ink/12 bg-card/75 text-ink/75 transition-all hover:border-ink/25 hover:bg-card hover:text-ink active:scale-95 sm:h-10 sm:w-auto sm:gap-2 sm:px-4"
        >
          <Eye className="h-4 w-4" aria-hidden="true" />
          <span className="hidden text-sm font-semibold sm:inline">Preview</span>
        </button>
        <a
          href={paper.href}
          download
          aria-label={`Download ${paper.session} solved paper`}
          className={`inline-flex h-9 w-9 items-center justify-center rounded-full transition-all hover:brightness-105 active:scale-95 sm:h-10 sm:w-auto sm:gap-2 sm:px-4 ${UNIT_CHIP[variantColor]}`}
        >
          <Download className="h-4 w-4" aria-hidden="true" />
          <span className="hidden text-sm font-semibold sm:inline">Download</span>
        </a>
      </div>
    </article>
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
  const allTicked = variant.papers.length > 0 && tickedCount === variant.papers.length
  const progress = variant.papers.length ? (tickedCount / variant.papers.length) * 100 : 0

  return (
    <section
      aria-label={`${variant.code} ${unit.name}`}
      className="atmospheric-card overflow-hidden rounded-[1.75rem] border border-ink/10 shadow-[0_18px_44px_-30px_rgba(30,24,18,0.38)] sm:rounded-[2rem]"
    >
      <header className="flex flex-col gap-5 px-5 pb-5 pt-5 sm:flex-row sm:items-center sm:justify-between sm:px-8 sm:pb-6 sm:pt-7">
        <div className="flex min-w-0 items-center gap-4 sm:gap-5">
          <span
            className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl font-display text-xl font-semibold sm:h-[3.65rem] sm:w-[3.65rem] sm:text-2xl ${UNIT_CHIP[variant.color]}`}
            aria-hidden="true"
          >
            {unit.index}
          </span>
          <div className="min-w-0">
            <p className={`text-[11px] font-extrabold tracking-[0.2em] ${UNIT_TEXT[variant.color]}`}>
              {variant.code}
            </p>
            <h3 className="mt-1 font-display text-xl font-semibold leading-tight tracking-tight text-ink sm:text-2xl">
              {variant.title}
            </h3>
          </div>
        </div>

        <div className="flex items-center justify-between gap-4 sm:justify-end sm:gap-5">
          <div className="min-w-0 flex-1 sm:w-36 sm:flex-none">
            <div className="flex items-baseline justify-between gap-2 text-xs font-semibold">
              <span className="text-ink">{tickedCount} of {variant.papers.length} completed</span>
              <span className="text-muted">{Math.round(progress)}%</span>
            </div>
            <div
              className="mt-2 h-1.5 overflow-hidden rounded-full bg-ink/10"
              role="progressbar"
              aria-label="Paper completion"
              aria-valuemin={0}
              aria-valuemax={variant.papers.length}
              aria-valuenow={tickedCount}
            >
              <div
                className={`h-full rounded-full transition-[width] duration-300 ${UNIT_CHIP[variant.color]}`}
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
          <button
            type="button"
            onClick={() => onTickAll(variant)}
            className="shrink-0 rounded-full border border-ink/15 bg-card/70 px-4 py-2.5 font-display text-xs font-semibold text-ink transition-all hover:border-ink/30 hover:bg-card active:scale-[0.98] sm:px-5"
          >
            {allTicked ? 'Untick all' : 'Tick all'}
          </button>
        </div>
      </header>

      <div className="mx-5 border-t border-ink/[0.09] sm:mx-8" />

      <div className="space-y-1 px-3 py-3 sm:px-5 sm:py-4">
        {variant.papers.map((paper) => (
          <PaperRow
            key={paper.href}
            paper={paper}
            variantColor={variant.color}
            ticked={ticked.has(paper.href)}
            onTick={onTick}
            onPreview={onPreview}
          />
        ))}
      </div>
    </section>
  )
})

export default UnitCard
