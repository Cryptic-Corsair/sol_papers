'use client'

import { memo } from 'react'
import { Atom, Palette, Search } from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

const TopNav = memo(function TopNav({ theme, onTheme, onSearch, onJump }: TopNavProps) {
  const currentThemeIndex = THEMES.findIndex((t) => t.id === theme)
  const currentTheme = THEMES[currentThemeIndex] ?? THEMES[0]
  const nextTheme = THEMES[(currentThemeIndex + 1) % THEMES.length] ?? THEMES[0]

  return (
    <header className="sticky top-0 z-50 px-3 pt-2.5 sm:px-5 sm:pt-3">
      <nav
        aria-label="Workspace"
        className="liquid-glass-nav mx-auto flex h-12 w-fit max-w-[94vw] items-center rounded-full pl-2 pr-2 sm:pl-2.5 sm:pr-2.5"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="liquid-glass-brand flex h-9 shrink-0 items-center gap-2 rounded-full pl-0.5 pr-3"
          aria-label="Physics Solved, back to top"
        >
          <span className="liquid-glass-brand-mark grid h-[31px] w-[31px] shrink-0 place-items-center rounded-full">
            <Atom className="h-[17px] w-[17px]" strokeWidth={1.8} aria-hidden="true" />
          </span>
          <span className="flex flex-col items-start leading-[1.02] max-[420px]:hidden">
            <span className="font-sans text-[11px] font-bold tracking-[0.105em] text-ink">
              PHYSICS
            </span>
            <span className="mt-[3px] font-sans text-[9px] font-semibold tracking-[0.19em] text-ink/55">
              SOLVED
            </span>
          </span>
        </button>

        <span className="liquid-glass-divider mx-1.5 h-5 w-px shrink-0" />

        <div className="liquid-glass-units flex h-[34px] shrink-0 items-center rounded-full p-[3px]">
          <button
            type="button"
            onClick={() => onJump('unit-01')}
            className="liquid-glass-unit flex h-[28px] items-center gap-1.5 rounded-full px-3 font-sans text-[11px] font-semibold text-ink/75 transition-all hover:text-ink"
          >
            <span className="liquid-glass-unit-number">01</span>
            <span>Unit 1</span>
          </button>
          <button
            type="button"
            onClick={() => onJump('unit-02')}
            className="liquid-glass-unit flex h-[28px] items-center gap-1.5 rounded-full px-3 font-sans text-[11px] font-semibold text-ink/75 transition-all hover:text-ink"
          >
            <span className="liquid-glass-unit-number">02</span>
            <span>Unit 2</span>
          </button>
        </div>

        <span className="liquid-glass-divider mx-1.5 h-5 w-px shrink-0" />

        <div className="flex shrink-0 items-center gap-1">
          <button
            type="button"
            onClick={onSearch}
            aria-label="Search sessions"
            title="Search sessions"
            className="liquid-glass-action grid h-[34px] w-[34px] place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
          >
            <Search className="h-[15px] w-[15px]" strokeWidth={2} aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            aria-label={`Change theme. Current theme: ${currentTheme.name}`}
            title={`Theme: ${currentTheme.name}`}
            className="liquid-glass-action grid h-[34px] w-[34px] place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
          >
            <span className="relative grid h-[17px] w-[17px] place-items-center">
              <Palette className="h-[15px] w-[15px]" strokeWidth={2} aria-hidden="true" />
              <span
                className="absolute -bottom-1 -right-1 h-2.5 w-2.5 rounded-full border border-card"
                style={{ background: currentTheme.swatch }}
              />
            </span>
          </button>
        </div>
      </nav>
    </header>
  )
})

export default TopNav
