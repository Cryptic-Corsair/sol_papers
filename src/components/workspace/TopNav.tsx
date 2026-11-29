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
    <header className="sticky top-0 z-50 flex justify-center px-3 pt-2.5 sm:pt-3">
      <nav
        aria-label="Workspace"
        className="liquid-glass-nav flex h-12 w-fit max-w-[94vw] items-center gap-1 rounded-full px-3 sm:gap-2 sm:px-4"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="liquid-glass-brand grid h-8 w-8 shrink-0 place-items-center rounded-full text-ink"
          aria-label="Physics Solved, back to top"
          title="Physics Solved"
        >
          <Atom className="h-[18px] w-[18px]" strokeWidth={1.7} aria-hidden="true" />
        </button>

        <button
          type="button"
          onClick={() => onJump('unit-01')}
          className="liquid-glass-link rounded-full px-2.5 py-2 font-sans text-[12px] font-medium tracking-[-0.01em] text-ink/80 transition-colors hover:text-ink sm:px-3"
        >
          Unit 1
        </button>
        <button
          type="button"
          onClick={() => onJump('unit-02')}
          className="liquid-glass-link rounded-full px-2.5 py-2 font-sans text-[12px] font-medium tracking-[-0.01em] text-ink/80 transition-colors hover:text-ink sm:px-3"
        >
          Unit 2
        </button>

        <button
          type="button"
          onClick={onSearch}
          aria-label="Search sessions"
          title="Search sessions"
          className="liquid-glass-link grid h-8 w-8 shrink-0 place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
        >
          <Search className="h-[16px] w-[16px]" strokeWidth={1.8} aria-hidden="true" />
        </button>
        <button
          type="button"
          onClick={() => onTheme(nextTheme.id)}
          aria-label={`Change theme. Current theme: ${currentTheme.name}`}
          title={`Theme: ${currentTheme.name}`}
          className="liquid-glass-link grid h-8 w-8 shrink-0 place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
        >
          <span className="relative grid h-[17px] w-[17px] place-items-center">
            <Palette className="h-[15px] w-[15px]" strokeWidth={1.8} aria-hidden="true" />
            <span
              className="absolute -bottom-1 -right-1 h-2 w-2 rounded-full border border-card"
              style={{ background: currentTheme.swatch }}
            />
          </span>
        </button>
      </nav>
    </header>
  )
})

export default TopNav
