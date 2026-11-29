'use client'

import { memo, useSyncExternalStore } from 'react'
import { Atom, Info, Maximize2, Search } from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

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
      className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-ink/65 transition-colors hover:bg-ink/5 hover:text-ink"
    >
      {children}
    </button>
  )
})

const JumpLink = memo(function JumpLink({
  label,
  sub,
  onClick,
}: {
  label: string
  sub: string
  onClick: () => void
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="group flex items-baseline gap-2 rounded-full px-3.5 py-2 transition-colors hover:bg-ink/5"
    >
      <span className="font-display text-sm font-semibold text-ink/80 transition-colors group-hover:text-ink">
        {label}
      </span>
      <span className="hidden font-mono text-[10px] tracking-wider text-faint lg:block">{sub}</span>
    </button>
  )
})

const TopNav = memo(function TopNav({ theme, onTheme, onSearch, onAbout, onJump }: TopNavProps) {
  // The fullscreen API is missing on iOS Safari, so only offer it when usable.
  const fullscreenOk = useSyncExternalStore(
    () => () => {},
    () => typeof document !== 'undefined' && document.fullscreenEnabled === true,
    () => false,
  )

  return (
    <header className="sticky top-0 z-50 px-3 pt-3 sm:px-5 sm:pt-4">
      <nav
        aria-label="Workspace"
        className="mx-auto flex h-14 w-full max-w-6xl items-center gap-2 rounded-2xl border border-ink/15 bg-card/70 px-4 shadow-[0_12px_36px_-18px_rgba(30,20,12,0.35)] backdrop-blur-2xl supports-[backdrop-filter]:bg-card/55 sm:px-6"
      >
        {/* brand */}
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 items-center gap-2.5 pr-1"
          aria-label="Physics Solved, back to top"
        >
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-ink text-paper">
            <Atom className="h-5 w-5" aria-hidden="true" />
          </span>
          <span className="flex flex-col items-start leading-none">
            <span className="font-display text-[17px] font-semibold tracking-tight text-ink">
              Physics Solved
            </span>
            <span className="mt-1 hidden font-mono text-[9.5px] font-medium tracking-[0.22em] text-faint uppercase sm:block">
              Edexcel IAL · GCE
            </span>
          </span>
        </button>

        {/* section jumps */}
        <span className="mx-1 hidden h-6 w-[2px] shrink-0 rounded-full bg-ink/10 md:block" />
        <div className="hidden items-center md:flex">
          <JumpLink label="Unit 1" sub="Mechanics & Materials" onClick={() => onJump('unit-01')} />
          <JumpLink label="Unit 2" sub="Physics at Work" onClick={() => onJump('unit-02')} />
        </div>

        <span className="ml-auto flex items-center gap-1.5 sm:gap-2">
          {/* theme swatches */}
          <div
            className="flex items-center gap-1.5 rounded-full border border-ink/10 bg-card px-2 py-1.5"
            role="group"
            aria-label="Appearance theme"
          >
            {THEMES.map((t) => {
              const on = t.id === theme
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => onTheme(t.id)}
                  aria-pressed={on}
                  aria-label={`${t.name} theme`}
                  title={t.name}
                  className={`h-5 w-5 rounded-full border transition-all ${
                    on
                      ? 'border-ink/70 ring-2 ring-ink/20 ring-offset-1 ring-offset-card'
                      : 'border-ink/15 hover:scale-110 hover:border-ink/40'
                  }`}
                  style={{ background: t.swatch }}
                />
              )
            })}
          </div>

          <NavIconButton label="Search sessions" onClick={onSearch}>
            <Search className="h-[18px] w-[18px]" aria-hidden="true" />
          </NavIconButton>
          {fullscreenOk && (
            <NavIconButton label="Fullscreen" onClick={() => {
              if (!document.fullscreenElement) void document.documentElement.requestFullscreen().catch(() => {})
              else void document.exitFullscreen().catch(() => {})
            }}>
              <Maximize2 className="h-[18px] w-[18px]" aria-hidden="true" />
            </NavIconButton>
          )}
          <NavIconButton label="About this workspace" onClick={onAbout}>
            <Info className="h-[18px] w-[18px]" aria-hidden="true" />
          </NavIconButton>
        </span>
      </nav>
    </header>
  )
})

export default TopNav
