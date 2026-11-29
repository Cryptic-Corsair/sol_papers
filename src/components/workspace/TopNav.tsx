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
        className="mx-auto flex h-12 w-full max-w-3xl items-center gap-2 rounded-2xl border border-ink/15 bg-card/40 px-3 shadow-[0_10px_30px_-18px_rgba(30,20,12,0.35),inset_0_1px_0_rgba(255,255,255,0.18)] backdrop-blur-3xl backdrop-saturate-150 supports-[backdrop-filter]:bg-card/30 sm:px-4"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 items-center gap-2"
          aria-label="Physics Solved, back to top"
        >
          <span className="grid h-8 w-8 place-items-center rounded-xl bg-ink text-paper">
            <Atom className="h-[17px] w-[17px]" aria-hidden="true" />
          </span>
          <span className="font-display text-[15px] font-semibold tracking-tight text-ink">
            Physics Solved
          </span>
        </button>

        <span className="mx-1 h-5 w-px shrink-0 bg-ink/10" />

        <div className="flex items-center gap-0.5">
          <button
            type="button"
            onClick={() => onJump('unit-01')}
            className="rounded-full px-3 py-1.5 font-display text-[13px] font-medium text-ink/70 transition-colors hover:bg-ink/5 hover:text-ink"
          >
            Unit 1
          </button>
          <button
            type="button"
            onClick={() => onJump('unit-02')}
            className="rounded-full px-3 py-1.5 font-display text-[13px] font-medium text-ink/70 transition-colors hover:bg-ink/5 hover:text-ink"
          >
            Unit 2
          </button>
        </div>

        <span className="ml-auto flex items-center gap-1">
          <button
            type="button"
            onClick={onSearch}
            aria-label="Search sessions"
            title="Search sessions"
            className="grid h-9 w-9 place-items-center rounded-full text-ink/65 transition-colors hover:bg-ink/5 hover:text-ink"
          >
            <Search className="h-[17px] w-[17px]" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => onTheme(nextTheme.id)}
            aria-label={`Change theme. Current theme: ${currentTheme.name}`}
            title={`Theme: ${currentTheme.name}`
            }
            className="grid h-9 w-9 place-items-center rounded-full text-ink/65 transition-colors hover:bg-ink/5 hover:text-ink"
          >
            <span className="relative grid h-[19px] w-[19px] place-items-center">
              <Palette className="h-[17px] w-[17px]" aria-hidden="true" />
              <span
                className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border border-card"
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
