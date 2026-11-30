'use client'

import { useEffect } from 'react'
import { useAnimationControls, useDragControls } from 'framer-motion'
import { AnimatePresence, motion } from 'framer-motion'
import { ArrowUpRight, BookOpen, X } from 'lucide-react'
import { TOTAL_PAPERS, UNITS } from '@/lib/papers'

export function AboutModal({
  open,
  onClose,
  onJump,
}: {
  open: boolean
  onClose: () => void
  onJump: (id: string) => void
}) {
  useEffect(() => {
    if (!open) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [open, onClose])

  useEffect(() => {
    if (!open) return
    const scrollY = window.scrollY
    const previousBody = {
      position: document.body.style.position,
      top: document.body.style.top,
      width: document.body.style.width,
      overflow: document.body.style.overflow,
    }
    const previousHtmlOverflow = document.documentElement.style.overflow

    document.body.style.position = 'fixed'
    document.body.style.top = `-${scrollY}px`
    document.body.style.width = '100%'
    document.body.style.overflow = 'hidden'
    document.documentElement.style.overflow = 'hidden'

    return () => {
      document.body.style.position = previousBody.position
      document.body.style.top = previousBody.top
      document.body.style.width = previousBody.width
      document.body.style.overflow = previousBody.overflow
      document.documentElement.style.overflow = previousHtmlOverflow
      window.scrollTo(0, scrollY)
    }
  }, [open])

  const totalUnits = UNITS.length
  const dragControls = useDragControls()
  const sheetControls = useAnimationControls()

  useEffect(() => {
    if (open) sheetControls.start({ y: 0, transition: { type: 'spring', damping: 34, stiffness: 300 } })
  }, [open, sheetControls])

  return (
    <AnimatePresence>
      {open && (
        <div
          className="fixed inset-0 z-[95] flex items-end justify-center bg-ink/45 backdrop-blur-[3px]"
          onClick={onClose}
          role="presentation"
        >
          <motion.div
            initial={{ y: '100%' }}
            animate={sheetControls}
            exit={{ y: '100%' }}
            drag="y"
            dragControls={dragControls}
            dragListener={false}
            dragConstraints={{ top: 0, bottom: 0 }}
            dragElastic={{ top: 0, bottom: 0.62 }}
            onDragEnd={(_, info) => {
              if (info.offset.y > 125 || info.velocity.y > 650) {
                sheetControls
                  .start({ y: '100%', transition: { type: 'spring', damping: 34, stiffness: 300 } })
                  .then(onClose)
              } else {
                sheetControls.start({ y: 0, transition: { type: 'spring', damping: 30, stiffness: 320 } })
              }
            }}
            transition={{ type: 'spring', damping: 32, stiffness: 300 }}
            className="flex h-[min(88dvh,900px)] max-h-[88dvh] w-full max-w-5xl flex-col overflow-hidden rounded-t-[28px] border border-b-0 border-ink/10 atmospheric-card shadow-[0_-24px_80px_-24px_rgba(0,0,0,0.42)]"
            onClick={(event) => event.stopPropagation()}
            role="dialog"
            aria-modal="true"
            aria-label="About the solved papers archive"
          >
            <div
              className="scroll-thin min-h-0 flex-1 touch-pan-y overflow-y-auto overscroll-y-contain"
              style={{ WebkitOverflowScrolling: 'touch' }}
            >
              <div className="relative overflow-hidden border-b border-ink/10 bg-gradient-to-br from-card via-card to-card-2 px-6 pb-7 pt-3 sm:px-9 sm:pb-9">
              <button
                type="button"
                aria-label="Drag down to close information"
                onPointerDown={(event) => dragControls.start(event)}
                className="mx-auto mb-4 flex h-6 w-16 touch-none cursor-grab items-center justify-center active:cursor-grabbing"
              >
                <span className="h-1.5 w-10 rounded-full bg-ink/20 transition-colors hover:bg-ink/35" />
              </button>
              <div className="pointer-events-none absolute -right-12 -top-24 h-64 w-64 rounded-full border border-ink/[0.07]" />
              <div className="pointer-events-none absolute -right-2 -top-16 h-48 w-48 rounded-full border border-ink/[0.07]" />
              <div className="relative flex items-center justify-between gap-4">
                <div className="inline-flex items-center gap-2 rounded-full border border-ink/10 bg-card/75 px-3 py-1.5">
                  <BookOpen className="h-3.5 w-3.5 text-rust" aria-hidden="true" />
                  <span className="font-mono text-[9px] font-semibold tracking-[0.18em] text-muted">
                    THE PAPER ARCHIVE
                  </span>
                </div>
                <button
                  type="button"
                  onClick={onClose}
                  aria-label="Close information"
                  className="grid h-10 w-10 shrink-0 place-items-center rounded-full border border-ink/10 bg-card/80 text-ink/65 transition-colors hover:border-ink/25 hover:text-ink"
                >
                  <X className="h-4 w-4" aria-hidden="true" />
                </button>
              </div>

              <div className="relative mt-7 max-w-xl">
                <p className="font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
                  PEARSON EDEXCEL · INTERNATIONAL A LEVEL
                </p>
                <h2 className="mt-2 font-display text-4xl leading-[1.02] font-semibold tracking-tight text-ink sm:text-5xl">
                  The paper, with the working built in.
                </h2>
                <p className="mt-4 max-w-lg text-[15px] leading-relaxed text-ink/75 sm:text-base">
                  Each solved paper brings Pearson’s original questions together with mark-scheme
                  answers, arranged directly in the spaces provided.
                </p>
              </div>

              <div className="relative mt-7 grid grid-cols-3 gap-2 sm:mt-8 sm:gap-3">
                {[
                  { value: TOTAL_PAPERS, label: 'SOLVED PAPERS' },
                  { value: totalUnits, label: 'UNITS' },
                  { value: '80', label: 'MARKS PER PAPER' },
                ].map((stat, index) => (
                  <motion.div
                    key={stat.label}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.35, delay: 0.08 + index * 0.07 }}
                    className="rounded-[15px] border border-ink/10 bg-card/65 px-3 py-3 sm:px-4 sm:py-4"
                  >
                    <p className="font-display text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
                      {stat.value}
                    </p>
                    <p className="mt-1 font-mono text-[8px] font-semibold tracking-[0.13em] text-muted sm:text-[9px]">
                      {stat.label}
                    </p>
                  </motion.div>
                ))}
              </div>
            </div>

              <div className="px-5 py-6 sm:px-9 sm:py-8">
              <div className="mb-4 flex items-end justify-between gap-4">
                <div>
                  <p className="font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
                    EXPLORE THE CONTENT
                  </p>
                  <h3 className="mt-1 font-display text-2xl font-semibold tracking-tight text-ink">
                    Browse by unit
                  </h3>
                </div>
                <p className="pb-1 font-mono text-[9px] tracking-wide text-muted">
                  {totalUnits} UNITS
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                {UNITS.map((unit, index) => {
                  const count = unit.variants.reduce((sum, variant) => sum + variant.papers.length, 0)
                  const share = TOTAL_PAPERS ? (count / TOTAL_PAPERS) * 100 : 0
                  return (
                    <motion.button
                      key={unit.index}
                      type="button"
                      initial={{ opacity: 0, y: 12 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3, delay: 0.12 + index * 0.08 }}
                      onClick={() => {
                        onJump(`unit-${unit.index}`)
                        onClose()
                      }}
                      className="group rounded-[18px] border border-ink/10 bg-ink/[0.025] p-4 text-left transition-all duration-200 hover:-translate-y-0.5 hover:border-ink/20 hover:bg-card-2/70 hover:shadow-[0_14px_32px_-22px_rgba(0,0,0,0.35)] sm:p-5"
                    >
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <p className="font-mono text-[9px] font-semibold tracking-[0.18em] text-muted">
                            UNIT {String(unit.index).padStart(2, '0')}
                          </p>
                          <h4 className="mt-1 font-display text-2xl font-semibold tracking-tight text-ink">
                            {unit.name}
                          </h4>
                        </div>
                        <span className="grid h-9 w-9 place-items-center rounded-full border border-ink/10 bg-card text-muted transition-all group-hover:border-rust/30 group-hover:text-rust">
                          <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
                        </span>
                      </div>

                      <div className="mt-4 flex flex-wrap gap-1.5">
                        {unit.variants.map((variant) => (
                          <span
                            key={variant.id}
                            className="rounded-md border border-ink/10 bg-card/75 px-2 py-1 font-mono text-[9px] font-medium text-muted"
                          >
                            {variant.code}
                          </span>
                        ))}
                      </div>

                      <div className="mt-5">
                        <div className="mb-2 flex items-center justify-between">
                          <span className="text-xs font-semibold text-ink/75">
                            {count} {count === 1 ? 'paper' : 'papers'}
                          </span>
                          <span className="font-mono text-[9px] tabular-nums text-muted">
                            {Math.round(share)}% OF ARCHIVE
                          </span>
                        </div>
                        <div className="h-1.5 overflow-hidden rounded-full bg-ink/10">
                          <motion.div
                            initial={{ scaleX: 0 }}
                            animate={{ scaleX: 1 }}
                            transition={{ duration: 0.65, delay: 0.18 + index * 0.08, ease: 'easeOut' }}
                            className="h-full origin-left rounded-full bg-rust"
                            style={{ width: `${share}%` }}
                          />
                        </div>
                      </div>
                    </motion.button>
                  )
                })}
              </div>

              <div className="mt-6 flex flex-col gap-3 border-t border-ink/10 pt-5 sm:flex-row sm:items-end sm:justify-between">
                <p className="max-w-lg text-xs leading-relaxed text-muted">
                  Question papers and mark schemes © Pearson Education Ltd. Not affiliated with or
                  endorsed by Pearson Education Ltd. For private study only.
                </p>
                <button
                  type="button"
                  onClick={onClose}
                  className="inline-flex shrink-0 items-center justify-center rounded-full bg-ink px-6 py-3 font-display text-sm font-semibold tracking-wide text-paper transition-all hover:-translate-y-0.5 hover:brightness-110 active:translate-y-0"
                >
                  Back to the papers
                </button>
              </div>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
