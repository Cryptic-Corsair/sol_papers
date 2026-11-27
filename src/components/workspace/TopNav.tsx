'use client'

import { memo, useEffect, useRef, useState } from 'react'
import {
  Atom,
  Check,
  ChevronDown,
  Download,
  House,
  Info,
  Maximize2,
  Palette,
  Search,
} from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onArchive: () => void
  onFullscreen: () => void
  appearanceOpen: boolean
  setAppearanceOpen: (v: boolean) => void
}

function ThemeThumb({ thumb, name }: { thumb: string; name: string }) {
  return (
    <div
      className="relative h-14 w-full overflow-hidden rounded-xl border border-ink/10 shadow-inner transition-transform duration-300 group-hover:scale-[1.03]"
      style={{ background: thumb }}
      role="img"
      aria-label={`${name} theme preview`}
    >
      <span className="absolute bottom-2.5 left-2.5 h-2 w-8 rounded-full bg-white/70" />
      <span className="absolute right-2.5 top-2.5 h-4 w-4 rounded-full bg-white/60" />
    </div>
  )
}

const AppearancePanel = memo(function AppearancePanel({
  theme,
  onTheme,
  onClose,
}: {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onClose: () => void
}) {
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) onClose()
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('mousedown', handler)
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('mousedown', handler)
      document.removeEventListener('keydown', onKey)
    }
  }, [onClose])

  const active = THEMES.find((t) => t.id === theme)

  return (
    <div
      ref={ref}
      className="absolute right-0 top-[calc(100%+10px)] z-50 w-[21rem] rounded-3xl border border-ink/10 bg-card p-4 shadow-[0_18px_50px_-16px_rgba(61,43,31,0.35)] animate-fade-up"
      role="dialog"
      aria-label="Appearance"
    >
      <div className="mb-3 flex items-start justify-between px-1">
        <div>
          <p className="font-display text-[15px] font-semibold text-ink">Appearance</p>
          <p className="mt-0.5 text-xs text-muted">Saved automatically on this device</p>
        </div>
        <span className="rounded-full bg-ink/5 px-2.5 py-1 font-mono text-[9px] font-semibold tracking-[0.2em] text-muted uppercase">
          Theme
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2.5">
        {THEMES.map((t) => {
          const isActive = t.id === theme
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => onTheme(t.id)}
              aria-pressed={isActive}
              className={`group relative rounded-2xl border p-2 text-left transition-all ${
                isActive
                  ? 'border-rust/50 bg-rust/5 shadow-[0_8px_20px_-10px_rgba(161,92,66,0.4)]'
                  : 'border-ink/10 bg-card hover:border-ink/25 hover:bg-ink/[0.03]'
              }`}
            >
              <ThemeThumb thumb={t.thumb} name={t.name} />
              <p className="mt-2 font-display text-[13px] font-semibold text-ink">{t.name}</p>
              <p className="text-[11px] leading-tight text-muted">{t.desc}</p>
              {isActive && (
                <Check className="absolute right-2 top-2 h-4 w-4 rounded-full bg-card p-0.5 text-teal-500" aria-hidden="true" />
              )}
            </button>
          )
        })}
      </div>

      <p className="mt-3 px-1 text-[11px] text-faint">
        {active ? `${active.name} · ${active.desc}` : ''}
      </p>
    </div>
  )
})

const NavIconButton = memo(function NavIconButton({
  label,
  onClick,
  children,
}: {
  label: string
  onClick: () => void
  children: React.ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      title={label}
      className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-ink/70 transition-colors hover:bg-ink/5 hover:text-ink"
    >
      {children}
    </button>
  )
})

const TopNav = memo(function TopNav({
  theme,
  onTheme,
  onSearch,
  onAbout,
  onArchive,
  onFullscreen,
  appearanceOpen,
  setAppearanceOpen,
}: TopNavProps) {
  const active = THEMES.find((t) => t.id === theme)

  return (
    <header className="pointer-events-none fixed inset-x-0 top-4 z-50 flex justify-center px-3">
      <nav
        aria-label="Workspace"
        className="pointer-events-auto relative flex max-w-[97vw] items-center gap-1 rounded-full border border-ink/10 bg-card/90 py-1.5 pr-2 pl-2 shadow-[0_10px_30px_-12px_rgba(61,43,31,0.25)] backdrop-blur-lg"
      >
        {/* Brand */}
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 cursor-pointer items-center gap-2 pr-1 sm:gap-2.5 sm:pr-1.5"
          aria-label="Back to top"
        >
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-rust/10 text-rust lg:h-10 lg:w-10">
            <Atom className="h-5 w-5" aria-hidden="true" />
          </span>
          <span className="hidden font-display text-base font-semibold tracking-tight text-ink md:block">
            IAL PHYS
          </span>
        </button>

        <span className="mx-0.5 hidden h-6 w-[2px] shrink-0 rounded-full bg-ink/10 sm:mx-1 sm:block" />

        <NavIconButton label="Home" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>
          <House className="h-[18px] w-[18px]" aria-hidden="true" />
        </NavIconButton>
        <NavIconButton label="Jump to the archive" onClick={onArchive}>
          <Download className="h-[18px] w-[18px]" aria-hidden="true" />
        </NavIconButton>
        <NavIconButton label="Search sessions" onClick={onSearch}>
          <Search className="h-[18px] w-[18px]" aria-hidden="true" />
        </NavIconButton>
        <NavIconButton label="Fullscreen" onClick={onFullscreen}>
          <Maximize2 className="h-[18px] w-[18px]" aria-hidden="true" />
        </NavIconButton>
        <NavIconButton label="About this workspace" onClick={onAbout}>
          <Info className="h-[18px] w-[18px]" aria-hidden="true" />
        </NavIconButton>

        {/* Theme chip */}
        <div className="relative ml-0.5">
          <button
            type="button"
            onClick={() => setAppearanceOpen(!appearanceOpen)}
            aria-haspopup="dialog"
            aria-expanded={appearanceOpen}
            className="flex h-10 shrink-0 items-center gap-2 rounded-full bg-tan px-4 font-display text-sm font-semibold text-ink transition-all hover:brightness-[0.97] active:scale-[0.98]"
          >
            <Palette className="h-4 w-4" aria-hidden="true" />
            <span className="hidden sm:block">{active?.name}</span>
            <ChevronDown
              className={`h-3.5 w-3.5 transition-transform ${appearanceOpen ? 'rotate-180' : ''}`}
              aria-hidden="true"
            />
          </button>

          {appearanceOpen && (
            <AppearancePanel
              theme={theme}
              onTheme={(t) => {
                onTheme(t)
              }}
              onClose={() => setAppearanceOpen(false)}
            />
          )}
        </div>
      </nav>
    </header>
  )
})

export default TopNav
