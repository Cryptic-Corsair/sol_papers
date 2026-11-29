'use client'

import { memo } from 'react'
import { Palette, Search } from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

const TopNav = memo(function TopNav({ theme, onTheme, onSearch }: TopNavProps) {
  const currentThemeIndex = THEMES.findIndex((t) => t.id === theme)
  const currentTheme = THEMES[currentThemeIndex] ?? THEMES[0]
  const nextTheme = THEMES[(currentThemeIndex + 1) % THEMES.length] ?? THEMES[0]

  return (
    <header className="sticky top-0 z-50 flex justify-center px-3 pt-2.5 sm:pt-3">
      <nav
        aria-label="Workspace"
        className="liquid-glass-nav flex h-12 w-fit max-w-[94vw] items-center gap-3 rounded-full px-3.5 sm:gap-4 sm:px-4"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="liquid-glass-brand flex h-8 shrink-0 items-center gap-2 rounded-full pl-1 pr-2"
          aria-label="Solved Physics Papers, back to top"
          title="Solved Physics Papers"
        >
          <svg
            viewBox="0 0 28 28"
            className="h-[25px] w-[25px] shrink-0"
            fill="none"
            aria-hidden="true"
          >
            <path
              d="M5 8.2C7.1 5.7 10.1 4.5 13.2 5.1C16.1 5.6 17.2 8 15.4 9.9C13.9 11.5 10.5 12.1 8.5 13.6C5.9 15.5 7.1 19.1 10.6 20.2C14.3 21.4 18.7 19.8 21.5 16.8"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
            />
            <path
              d="M16.9 5.2L21.8 5.1L21.8 10"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <circle cx="21.5" cy="16.8" r="1.65" fill="var(--rust)" />
          </svg>
          <span className="font-sans text-[10px] font-semibold tracking-[0.14em] text-ink/85">
            SOLVED
          </span>
        </button>

        <span className="h-5 w-px shrink-0 bg-ink/10" aria-hidden="true" />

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
