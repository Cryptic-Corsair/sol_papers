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
    <header className="floating-nav-wrap">
      <nav aria-label="Workspace" className="floating-nav">
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="floating-nav-brand"
          aria-label="Solved Papers, back to top"
          title="Solved Papers"
        >
          <svg viewBox="0 0 40 40" className="h-6 w-6 shrink-0" fill="none" aria-hidden="true">
            <circle cx="20" cy="20" r="2.1" fill="currentColor" />
            <path d="M20 20c-3.2-5.5 1.2-11.5 7.3-10.5 7.5 1.2 9.4 10.4 4.1 16.1-6.2 6.8-18.3 6.2-23.2-1.2-5.4-8.1-.6-19.1 8.5-21.1" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
            <path d="M20 20c5.9 2.4 6.2 8.2 1.6 10.5-5.1 2.6-11.2-.5-11.8-5.9-.8-6.7 5.4-12.8 12.4-12.2 7.7.7 12.3 8.5 9.3 15.1" stroke="currentColor" strokeWidth="1.35" strokeLinecap="round" opacity=".55" />
            <circle cx="7.1" cy="9.2" r="1.2" fill="var(--rust)" />
          </svg>
          <span>SOLVED PAPERS</span>
        </button>

        <div className="floating-nav-links">
          <button type="button" onClick={onSearch} className="floating-nav-link" aria-label="Search">
            Search
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            className="floating-nav-link"
            aria-label={`Themes. Current theme: ${currentTheme.name}`}
            title={`Current theme: ${currentTheme.name}`}
          >
            Themes
          </button>
          <button type="button" onClick={onAbout} className="floating-nav-link" aria-label="Info">
            Info
          </button>
        </div>
      </nav>
    </header>
  )
})

export default TopNav
