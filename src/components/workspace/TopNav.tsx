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
    <header className="sticky top-0 z-50 flex justify-center px-4 pt-6 pointer-events-none">
      <nav
        aria-label="Workspace"
        className="pointer-events-auto flex h-[54px] w-fit max-w-[calc(100vw-32px)] items-center justify-between gap-[10px] rounded-full border border-ink/10 bg-card/95 px-[10px] shadow-[0_5px_18px_-12px_rgba(20,16,12,0.3),0_1px_3px_rgba(20,16,12,0.05)]"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 items-center gap-[7px] whitespace-nowrap text-ink transition-opacity hover:opacity-70"
          aria-label="Solved Papers, back to top"
          title="Solved Papers"
        >
          <svg viewBox="0 0 28 28" className="h-6 w-6 shrink-0" aria-hidden="true">
            <path
              fill="currentColor"
              d="M1.5 1.5H12.5V12.5H1.5Z M16 1.5L26.5 12.5H16Z M1.5 16H12L12 26.5Z M16 16H26.5V26.5H16Z"
            />
          </svg>
          <span className="text-[10px] font-semibold tracking-[0.11em]">SOLVED PAPERS</span>
        </button>

        <div className="flex shrink-0 items-center gap-4 max-[420px]:gap-[9px]">
          <button
            type="button"
            onClick={onSearch}
            className="whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
            aria-label="Search"
          >
            Search
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            className="whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
            aria-label={`Themes. Current theme: ${currentTheme.name}`}
            title={`Current theme: ${currentTheme.name}`}
          >
            Themes
          </button>
          <button
            type="button"
            onClick={onAbout}
            className="whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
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
