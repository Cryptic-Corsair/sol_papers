'use client'

import { memo, useCallback } from 'react'

export interface SpecOption {
  code: string
  label: string
  sub: string
}

interface SpecCapsuleProps {
  options: SpecOption[]
  active: number
  onChange: (index: number) => void
}

/**
 * Segmented capsule that dynamically switches the archive between the
 * specifications in the archive (Unit 1 new spec, Unit 2, Unit 1 old spec,
 * GCE). The filled thumb slides between segments; arrow keys work when the
 * capsule is focused. The layout adapts to any number of options.
 */
const SpecCapsule = memo(function SpecCapsule({ options, active, onChange }: SpecCapsuleProps) {
  const move = useCallback(
    (delta: number) => {
      const next = (active + delta + options.length) % options.length
      onChange(next)
    },
    [active, onChange, options.length],
  )

  return (
    <div
      role="tablist"
      aria-label="Specification"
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
      className="relative grid w-full max-w-md rounded-full border border-ink/10 bg-card p-1.5 shadow-[0_10px_26px_-18px_rgba(61,43,31,0.45)]"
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
            key={opt.code}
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
            <span
              className={`font-mono text-[10px] tracking-wider ${on ? 'text-paper/70' : 'text-faint'}`}
            >
              {opt.sub}
            </span>
          </button>
        )
      })}
    </div>
  )
})

export default SpecCapsule
