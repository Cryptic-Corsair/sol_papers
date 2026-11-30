'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { Download, ExternalLink, Maximize2, Minimize2, X } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import { PdfViewer, type ViewerMode } from './PdfViewer'

/*
 * Paper preview dialog.
 *
 * Practice features (all opt-in, the default view is unchanged):
 *   - Blank/Solved toggle in the reader toolbar (S key). Both documents are
 *     preloaded by PdfViewer and rendered as stacked layers in one scroll
 *     view, so switching is instant and keeps the exact scroll offset, zoom
 *     and page. The S key and the Blank pill stay disabled until the blank
 *     document has finished loading (blankReady).
 *   - Full screen practice mode (F key or the expand button): the dialog
 *     fills the viewport and, where the browser allows it, the native
 *     Fullscreen API hides the browser chrome as well.
 *
 * The reader itself carries the keyboard model (arrows / PageUp / PageDown
 * page, Home / End jump, +/- zoom, 0 resets, ctrl+wheel zooms); this shell
 * only owns S, F and Escape so the two handlers never overlap.
 */
export function PreviewModal({
  paper,
  onClose,
}: {
  paper: Paper | null
  onClose: () => void
}) {
  return (
    <AnimatePresence>
      {paper && <PreviewShell key={paper.href} paper={paper} onClose={onClose} />}
    </AnimatePresence>
  )
}

/*
 * Keyed by paper href, so every opening starts with a fresh practice state
 * (solved view, windowed) without any reset effects.
 */
function PreviewShell({
  paper,
  onClose,
}: {
  paper: Paper
  onClose: () => void
}) {
  const [mode, setMode] = useState<ViewerMode>('solved')
  const [blankReady, setBlankReady] = useState(false)
  const [focus, setFocus] = useState(false)
  const shellRef = useRef<HTMLDivElement>(null)

  const hasQp = !!paper.qp
  const activeHref = mode === 'blank' && paper.qp ? paper.qp : paper.href

  const enterFocus = useCallback(() => {
    setFocus(true)
    // Best effort only: browsers without element fullscreen (iOS Safari)
    // still get the CSS full-viewport layout.
    shellRef.current?.requestFullscreen?.().catch(() => {})
  }, [])

  const exitFocus = useCallback(() => {
    setFocus(false)
    if (document.fullscreenElement) {
      document.exitFullscreen?.().catch(() => {})
    }
  }, [])

  // Leaving native fullscreen (Esc, browser gesture) leaves practice mode.
  useEffect(() => {
    const onChange = () => {
      if (!document.fullscreenElement) setFocus(false)
    }
    document.addEventListener('fullscreenchange', onChange)
    return () => document.removeEventListener('fullscreenchange', onChange)
  }, [])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return
      // Never steal keys while the user is typing into the reader UI
      // (for example the page-jump box in the toolbar).
      const el = e.target as HTMLElement | null
      if (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable)) return
      if (e.key === 'Escape') {
        // First Esc leaves practice mode, second closes the dialog.
        if (focus) exitFocus()
        else onClose()
        return
      }
      const k = e.key.toLowerCase()
      if (k === 's' && hasQp && blankReady) {
        setMode((m) => (m === 'solved' ? 'blank' : 'solved'))
      } else if (k === 'f') {
        if (focus) exitFocus()
        else enterFocus()
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [paper, focus, blankReady, hasQp, onClose, enterFocus, exitFocus])

  return (
    <AnimatePresence>
      {paper && (
        <div
          className={`fixed inset-0 z-[90] flex items-center justify-center bg-ink/45 backdrop-blur-sm ${
            focus ? 'p-0' : 'p-0 sm:p-6'
          }`}
          onClick={onClose}
          role="dialog"
          aria-label={`${paper.code} ${paper.session} preview`}
        >
          <motion.div
            ref={shellRef}
            initial={{ opacity: 0, y: 24, scale: 0.985 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 24, scale: 0.985 }}
            transition={{ type: 'spring', damping: 26, stiffness: 260 }}
            className={`flex flex-col overflow-hidden border border-ink/10 atmospheric-card shadow-2xl ${
              focus
                ? 'h-dvh max-h-none w-full max-w-none rounded-none'
                : 'h-full max-h-[94vh] w-full max-w-5xl rounded-none sm:h-[94vh] sm:rounded-[2rem]'
            }`}
            onClick={(e) => e.stopPropagation()}
          >
            {/* cream header */}
            <div className="flex items-center justify-between gap-4 border-b border-ink/10 bg-gradient-to-bl from-card to-card-2 px-5 py-4 sm:px-7 sm:py-5">
              <div className="min-w-0">
                <p className="truncate font-display text-lg font-semibold tracking-tight text-ink sm:text-xl">
                  {paper.code} · {paper.session} · Paper 1
                </p>
              </div>
              <div className="flex shrink-0 items-center gap-2.5 sm:gap-3">
                <a
                  href={activeHref}
                  target="_blank"
                  rel="noreferrer"
                  className="hidden items-center gap-2 rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:inline-flex"
                >
                  <ExternalLink className="h-4 w-4" aria-hidden="true" />
                  New tab
                </a>
                <a
                  href={activeHref}
                  download
                  className="hidden items-center gap-2 rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:inline-flex"
                >
                  <Download className="h-4 w-4" aria-hidden="true" />
                  Download
                </a>
                <button
                  type="button"
                  onClick={focus ? exitFocus : enterFocus}
                  aria-label={focus ? 'Leave full screen practice mode' : 'Full screen practice mode'}
                  title={focus ? 'Leave full screen (F)' : 'Full screen practice mode (F)'}
                  className="grid h-11 w-11 place-items-center rounded-full border border-ink/15 bg-card text-ink/70 transition-all hover:border-ink/30 hover:text-ink active:scale-95"
                >
                  {focus ? (
                    <Minimize2 className="h-5 w-5" aria-hidden="true" />
                  ) : (
                    <Maximize2 className="h-5 w-5" aria-hidden="true" />
                  )}
                </button>
                <button
                  type="button"
                  onClick={onClose}
                  aria-label="Close preview"
                  className="grid h-11 w-11 place-items-center rounded-full border border-ink/15 bg-card text-ink/70 transition-all hover:border-ink/30 hover:text-ink active:scale-95"
                >
                  <X className="h-5 w-5" aria-hidden="true" />
                </button>
              </div>
            </div>

            {/* reader body, rendered in-site with pdf.js */}
            <PdfViewer paper={paper} mode={mode} onModeChange={setMode} onBlankReadyChange={setBlankReady} />
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
