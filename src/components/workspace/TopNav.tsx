'use client'

import { memo } from 'react'
import { Info, Palette, Search } from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

const TopNav = memo(function TopNav({ theme, onTheme, onSearch, onAbout }: TopNavProps) {
  const currentThemeIndex = THEMES.findIndex((t) => t.id === theme)
  const currentTheme = THEMES[currentThemeIndex] ?? THEMES[0]
  const nextTheme = THEMES[(currentThemeIndex + 1) % THEMES.length] ?? THEMES[0]

  return (
    <header className="sticky top-0 z-50 flex justify-center px-3 pt-2.5 sm:pt-3">
      <nav aria-label="Workspace" className="flex h-12 max-w-[96vw] items-center gap-2 sm:gap-2.5">
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="liquid-glass-pill liquid-glass-brand flex h-12 shrink-0 items-center gap-2.5 rounded-full px-3.5 sm:px-4"
          aria-label="Solved Papers, back to top"
          title="Solved Papers"
        >
          <svg viewBox="0 0 30 30" className="h-[25px] w-[25px] shrink-0" fill="none" aria-hidden="true">
            <path d="M7 4.75h10.2l6 6v14.5H7a2 2 0 0 1-2-2v-16.5a2 2 0 0 1 2-2Z" stroke="currentColor" strokeWidth="1.55" strokeLinejoin="round" />
            <path d="M17 5v6h6M10 16h10M10 20h7" stroke="currentColor" strokeWidth="1.55" strokeLinecap="round" strokeLinejoin="round" />
            <path d="m18.2 21.2 1.8 1.8 4-4.3" stroke="var(--rust)" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <span className="whitespace-nowrap font-sans text-[11px] font-semibold tracking-[0.13em] text-ink">
            SOLVED PAPERS
          </span>
        </button>

        <div className="liquid-glass-pill flex h-12 shrink-0 items-center gap-0.5 rounded-full px-1.5">
          <button
            type="button"
            onClick={onSearch}
            aria-label="Search sessions"
            title="Search"
            className="liquid-glass-link grid h-9 w-9 place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
          >
            <Search className="h-[17px] w-[17px]" strokeWidth={1.8} aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            aria-label={`Change theme. Current theme: ${currentTheme.name}`}
            title={`Theme: ${currentTheme.name}`}
            className="liquid-glass-link grid h-9 w-9 place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
          >
            <span className="relative grid h-[17px] w-[17px] place-items-center">
              <Palette className="h-[16px] w-[16px]" strokeWidth={1.8} aria-hidden="true" />
              <span className="absolute -bottom-1 -right-1 h-2 w-2 rounded-full border border-card" style={{ background: currentTheme.swatch }} />
            </span>
          </button>
        </div>

        <button
          type="button"
          onClick={onAbout}
          aria-label="Information"
          title="Information"
          className="liquid-glass-pill liquid-glass-link grid h-12 w-12 shrink-0 place-items-center rounded-full text-ink/75 transition-colors hover:text-ink"
        >
          <Info className="h-[17px] w-[17px]" strokeWidth={1.8} aria-hidden="true" />
        </button>
      </nav>
    </header>
  )
})

export default TopNav
