'use client'

import { memo, useCallback } from 'react'

export interface VariantOption {
  id: string
  label: string
  sub: string
}

interface VariantCapsuleProps {
  options: VariantOption[]
  active: number
  onChange: (index: number) => void
}

/**
 * Slider capsule for one unit section. It switches that section between its
 * specification variants (Unit 1: new spec, old spec, GCE; Unit 2: IAL).
 * The filled thumb slides between segments; arrow keys work while the
 * capsule is focused, and the layout adapts to any number of options.
 */
const VariantCapsule = memo(function VariantCapsule({
  options,
  active,
  onChange,
}: VariantCapsuleProps) {
  const move = useCallback(
    (delta: number) => {
      const next = (active + delta + options.length) % options.length
      onChange(next)
    },
    [active, onChange, options.length],
  )

  const widthClass =
    options.length === 3 ? 'max-w-2xl' : options.length === 2 ? 'max-w-md' : 'max-w-[13rem]'

  return (
    <div
      role="tablist"
      aria-label="Specification variant"
      onKeyDown={(e) => {
        if (e.key === 'ArrowRight') {
          e.preventDefault()
          move(1)
        }
        if (e.key === 'ArrowLeft') {
          e.preventDefault()
          move(-1)
        }
      }}
      className={`relative grid w-full rounded-full border border-ink/10 bg-card p-1.5 shadow-[0_10px_26px_-18px_rgba(61,43,31,0.45)] ${widthClass}`}
      style={{ gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` }}
    >
      {/* sliding thumb */}
      <span
        aria-hidden="true"
        className="absolute inset-y-1.5 left-1.5 rounded-full bg-ink transition-transform duration-300 ease-out"
        style={{
          width: `calc((100% - 0.75rem) / ${options.length})`,
          transform: `translateX(${active * 100}%)`,
        }}
      />
      {options.map((opt, i) => {
        const on = i === active
        return (
          <button
            key={opt.id}
            type="button"
            role="tab"
            aria-selected={on}
            tabIndex={on ? 0 : -1}
            onClick={() => onChange(i)}
            className={`relative z-10 flex min-w-0 flex-col items-center justify-center rounded-full px-2 py-2.5 transition-colors sm:py-3 ${
              on ? 'text-paper' : 'text-ink/55 hover:text-ink'
            }`}
          >
            <span className="font-display text-sm font-semibold sm:text-[15px]">{opt.label}</span>
            {options.length > 1 && (
              <span
                className={`font-mono text-[10px] tracking-wider ${on ? 'text-paper/70' : 'text-faint'}`}
              >
                {opt.sub}
              </span>
            )}
          </button>
        )
      })}
    </div>
  )
})

export default VariantCapsule
