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

const ACCENT: Record<string, string> = {
  'new-spec': 'var(--unit-coral)',
  'old-spec': 'var(--unit-green)',
  gce: 'var(--unit-violet)',
  ial: 'var(--unit-amber)',
}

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

  const accent = ACCENT[options[active]?.id] ?? 'var(--rust)'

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
      className={`relative grid w-full rounded-full border border-ink/[0.09] bg-card/75 p-1.5 shadow-[0_8px_22px_-18px_rgba(30,24,18,0.3)] ${options.length > 1 ? 'max-w-md' : 'max-w-[13rem]'}`}
      style={{ gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` }}
    >
      <span
        aria-hidden="true"
        className="absolute inset-y-1.5 left-1.5 rounded-full border transition-[transform,background-color,border-color] duration-300 ease-out"
        style={{
          width: `calc((100% - 0.75rem) / ${options.length})`,
          transform: `translateX(${active * 100}%)`,
          backgroundColor: `color-mix(in srgb, ${accent} 13%, var(--card))`,
          borderColor: `color-mix(in srgb, ${accent} 22%, transparent)`,
        }}
      />
      {options.map((opt, i) => {
        const on = i === active
        const optionAccent = ACCENT[opt.id] ?? 'var(--rust)'
        return (
          <button
            key={opt.id}
            type="button"
            role="tab"
            aria-selected={on}
            tabIndex={on ? 0 : -1}
            onClick={() => onChange(i)}
            className={`relative z-10 flex min-w-0 flex-col items-center justify-center rounded-full px-2 py-2.5 transition-colors sm:py-3 ${on ? 'font-semibold' : 'text-ink/55 hover:text-ink'}`}
            style={on ? { color: optionAccent } : undefined}
          >
            <span className="font-display text-sm font-semibold sm:text-[15px]">{opt.label}</span>
            {options.length > 1 && (
              <span className={`font-mono text-[10px] tracking-wider ${on ? 'opacity-75' : 'text-faint'}`}>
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
