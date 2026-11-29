'use client'

import { memo } from 'react'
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
    <header className="sticky top-0 z-50 flex justify-center px-4 pt-5 pointer-events-none">
      <nav
        aria-label="Workspace"
        className="pointer-events-auto flex h-[58px] w-fit max-w-[calc(100vw-32px)] items-center justify-between gap-[18px] rounded-2xl border border-ink/10 bg-card/95 px-[15px] shadow-[0_5px_18px_-12px_rgba(20,16,12,0.3),0_1px_3px_rgba(20,16,12,0.05)]"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 items-center gap-[7px] whitespace-nowrap text-ink transition-opacity hover:opacity-70"
          aria-label="Solved Papers, back to top"
          title="Solved Papers"
        >
          <svg viewBox="0 0 28 28" className="h-6 w-6 shrink-0" fill="none" aria-hidden="true">
            <path
              d="M6.1 14c0-4.36 3.54-7.9 7.9-7.9 3.73 0 6.35 2.47 6.35 5.55 0 2.47-1.67 4.15-4.38 4.99l-2.05.64c-2.45.76-3.86 2.13-3.86 4.11 0 2.39 2.04 4.12 4.77 4.12 3.48 0 6.07-2.57 6.07-6.08"
              stroke="currentColor"
              strokeWidth="2.05"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path
              d="M8.55 8.45c1.42-1.45 3.36-2.35 5.5-2.35"
              stroke="currentColor"
              strokeWidth="1.25"
              strokeLinecap="round"
              opacity=".38"
            />
          </svg>
          <span className="text-[10px] font-semibold tracking-[0.11em]">SOLVED PAPERS</span>
        </button>

        <div className="flex shrink-0 items-center gap-5 max-[420px]:gap-[11px]">
          <button
            type="button"
            onClick={onSearch}
            className="whitespace-nowrap py-2 text-[13px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-xs"
            aria-label="Search"
          >
            Search
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            className="whitespace-nowrap py-2 text-[13px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-xs"
            aria-label={`Themes. Current theme: ${currentTheme.name}`}
            title={`Current theme: ${currentTheme.name}`}
          >
            Themes
          </button>
          <button
            type="button"
            onClick={onAbout}
            className="whitespace-nowrap py-2 text-[13px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-xs"
            aria-label="Info"
          >
            Info
          </button>
        </div>
      </nav>
    </header>
  )
})

export default TopNav
