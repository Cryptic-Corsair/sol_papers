'use client'

import { memo, useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { Check } from 'lucide-react'
import { THEMES, type ThemeId } from './themes'

interface TopNavProps {
  theme: ThemeId
  onTheme: (t: ThemeId) => void
  onSearch: () => void
  onAbout: () => void
  onJump: (id: string) => void
}

const TopNav = memo(function TopNav({ theme, onTheme, onSearch, onAbout }: TopNavProps) {
  const [themesOpen, setThemesOpen] = useState(false)

  useEffect(() => {
    if (!themesOpen) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setThemesOpen(false)
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [themesOpen])

  return (
    <header className="sticky top-0 z-50 flex justify-center px-4 pt-8 pointer-events-none">
      <nav
        aria-label="Workspace"
        className="pointer-events-auto relative flex h-[54px] w-fit max-w-[calc(100vw-32px)] items-center justify-center gap-5 rounded-[20px] border border-ink/10 bg-card/95 px-4 shadow-[0_5px_18px_-12px_rgba(20,16,12,0.3),0_1px_3px_rgba(20,16,12,0.05)]"
      >
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          className="flex shrink-0 items-center text-ink transition-opacity hover:opacity-70"
          aria-label="Solved Papers, back to top"
        >
          <svg viewBox="0 0 28 28" className="h-6 w-6 shrink-0" aria-hidden="true">
            <defs>
              <radialGradient id="logo-mesh-a" cx="18%" cy="12%" r="92%">
                <stop offset="0%" stopColor="var(--unit-coral)" />
                <stop offset="58%" stopColor="var(--rust)" />
                <stop offset="100%" stopColor="var(--unit-violet)" />
              </radialGradient>
              <radialGradient id="logo-mesh-b" cx="88%" cy="8%" r="100%">
                <stop offset="0%" stopColor="var(--unit-amber)" />
                <stop offset="100%" stopColor="var(--unit-coral)" />
              </radialGradient>
              <radialGradient id="logo-mesh-c" cx="10%" cy="90%" r="100%">
                <stop offset="0%" stopColor="var(--unit-green)" />
                <stop offset="100%" stopColor="var(--rust)" />
              </radialGradient>
              <radialGradient id="logo-mesh-d" cx="100%" cy="100%" r="100%">
                <stop offset="0%" stopColor="var(--unit-violet)" />
                <stop offset="100%" stopColor="var(--unit-coral)" />
              </radialGradient>
            </defs>
            <path fill="url(#logo-mesh-a)" d="M1.5 1.5H12.5V12.5H1.5Z" />
            <path fill="url(#logo-mesh-b)" d="M16 1.5L26.5 12.5H16Z" />
            <path fill="url(#logo-mesh-c)" d="M1.5 16H12L12 26.5Z" />
            <path fill="url(#logo-mesh-d)" d="M16 16H26.5V26.5H16Z" />
          </svg>
        </button>

        <div className="flex shrink-0 items-center gap-5 max-[420px]:gap-[11px]">
          <button
            type="button"
            onClick={() => { setThemesOpen(false); onSearch() }}
            className="whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
            aria-label="Search"
          >
            Search
          </button>
          <button
            type="button"
            onClick={() => setThemesOpen((open) => !open)}
            aria-expanded={themesOpen}
            aria-haspopup="true"
            aria-label="Choose appearance theme"
            className="inline-flex items-center gap-1 whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
          >
            Themes
          </button>
          <button
            type="button"
            onClick={() => { setThemesOpen(false); onAbout() }}
            className="whitespace-nowrap py-2 text-[16px] font-medium text-ink/75 transition-colors hover:text-ink max-[420px]:text-[14px]"
            aria-label="Info"
          >
            Info
          </button>
        </div>

        <AnimatePresence>
          {themesOpen && (
            <>
              <button
                type="button"
                aria-label="Close theme selector"
                className="fixed inset-0 z-[49] cursor-default"
                onClick={() => setThemesOpen(false)}
              />
              <motion.div
                initial={{ opacity: 0, y: 9, scale: 0.98 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 6, scale: 0.985 }}
                transition={{ duration: 0.18, ease: 'easeOut' }}
                className="absolute right-0 top-[calc(100%+12px)] z-[51] w-[min(88vw,360px)] overflow-hidden rounded-[22px] border border-ink/10 bg-card p-3 shadow-[0_22px_60px_-24px_rgba(0,0,0,0.38)]"
                role="group"
                aria-label="Available themes"
              >
                <div className="flex items-center justify-between px-2 pb-3 pt-1">
                  <div>
                    <p className="font-mono text-[9px] font-semibold tracking-[0.2em] text-muted">
                      APPEARANCE
                    </p>
                    <p className="mt-0.5 text-sm font-semibold text-ink">Choose a theme</p>
                  </div>
                  <span className="rounded-full border border-ink/10 bg-ink/[0.035] px-2.5 py-1 font-mono text-[9px] tracking-wide text-muted">
                    {THEMES.length} STYLES
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  {THEMES.map((item) => {
                    const selected = item.id === theme
                    return (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => {
                          onTheme(item.id)
                          setThemesOpen(false)
                        }}
                        aria-pressed={selected}
                        className={`group relative min-w-0 rounded-[15px] border p-2 text-left transition-all duration-200 hover:-translate-y-0.5 hover:border-ink/25 hover:shadow-md active:translate-y-0 ${
                          selected
                            ? 'border-rust/55 bg-rust/[0.07] shadow-[inset_0_0_0_1px_color-mix(in_srgb,var(--rust)_18%,transparent)]'
                            : 'border-ink/10 bg-ink/[0.025]'
                        }`}
                      >
                        <span
                          className="block h-[48px] overflow-hidden rounded-[10px] border border-ink/10"
                          style={{ background: item.thumb }}
                          aria-hidden="true"
                        >
                          <span
                            className="ml-auto mr-2 mt-2 block h-4 w-4 rounded-full border border-white/35 shadow-sm"
                            style={{ background: item.swatch }}
                          />
                        </span>
                        <span className="mt-2 flex items-center justify-between gap-1 px-0.5">
                          <span className="min-w-0">
                            <span className="block truncate text-[13px] font-semibold text-ink">
                              {item.name}
                            </span>
                            <span className="mt-0.5 block truncate text-[10px] text-muted">
                              {item.desc}
                            </span>
                          </span>
                          {selected && (
                            <span className="grid h-5 w-5 shrink-0 place-items-center rounded-full bg-ink text-paper">
                              <Check className="h-3 w-3" strokeWidth={2.5} aria-hidden="true" />
                            </span>
                          )}
                        </span>
                      </button>
                    )
                  })}
                </div>
              </motion.div>
            </>
          )}
        </AnimatePresence>
      </nav>
    </header>
  )
})

export default TopNav
