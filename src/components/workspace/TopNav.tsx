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
        className="liquid-glass-nav mx-auto flex h-12 w-fit max-w-[calc(100vw-1.5rem)] items-center gap-2 rounded-[18px] px-2.5 sm:px-3.5"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="liquid-glass-brand flex shrink-0 items-center gap-2 rounded-[13px] py-1 pl-1 pr-2"
          aria-label="Physics Solved, back to top"
        >
          <span className="liquid-glass-brand-mark grid h-[30px] w-[30px] shrink-0 place-items-center rounded-[10px]">
            <Atom className="h-[17px] w-[17px]" aria-hidden="true" />
          </span>
          <span className="font-sans text-[14px] font-semibold tracking-[-0.035em] text-ink max-[420px]:hidden">
            Physics Solved
          </span>
        </button>

        <span className="liquid-glass-divider h-5 w-px shrink-0" />

        <div className="liquid-glass-segment flex h-[34px] shrink-0 items-center gap-0.5 rounded-[12px] p-0.5">
          <button
            type="button"
            onClick={() => onJump('unit-01')}
            className="liquid-glass-link rounded-[9px] px-3 py-1.5 font-sans text-[12px] font-semibold tracking-tight text-ink/75 transition-colors hover:text-ink"
          >
            Unit 1
          </button>
          <button
            type="button"
            onClick={() => onJump('unit-02')}
            className="liquid-glass-link rounded-[9px] px-3 py-1.5 font-sans text-[12px] font-semibold tracking-tight text-ink/75 transition-colors hover:text-ink"
          >
            Unit 2
          </button>
        </div>

        <span className="liquid-glass-divider h-5 w-px shrink-0" />

        <span className="flex shrink-0 items-center gap-1.5">
          <button
            type="button"
            onClick={onSearch}
            aria-label="Search sessions"
            title="Search sessions"
            className="liquid-glass-action grid h-[34px] w-[34px] place-items-center rounded-[11px] text-ink/75 transition-colors hover:text-ink"
          >
            <Search className="h-[16px] w-[16px]" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            aria-label={`Change theme. Current theme: ${currentTheme.name}`}
            title={`Theme: ${currentTheme.name}`}
            className="liquid-glass-action grid h-[34px] w-[34px] place-items-center rounded-[11px] text-ink/75 transition-colors hover:text-ink"
          >
            <span className="relative grid h-[18px] w-[18px] place-items-center">
              <Palette className="h-[16px] w-[16px]" aria-hidden="true" />
              <span
                className="absolute -bottom-1 -right-1 h-2.5 w-2.5 rounded-full border border-card"
                style={{ background: currentTheme.swatch }}
              />
            </span>
          </button>
        </span>
      </nav>
    </header>
  )
})

export default TopNav
