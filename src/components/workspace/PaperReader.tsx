'use client'

/*
 * PaperReader — the full-screen reading and annotation environment.
 *
 * The shell owns practice state and safety: the Blank/Solved mode (guarded
 * until the blank document has loaded), full-screen practice mode, the
 * reader theme (dark by default — the paper stays white in both themes —
 * with light and system-follow options, persisted independently of the
 * site theme), and the Annotate gate.
 *
 * All chrome lives in PdfViewer: the top row (library menu, identity, page
 * navigation, zoom, the utility-row arrow, Annotate, close), the
 * arrow-revealed utility row, the Annotate-gated tool rail, and the paper
 * library sidebar.
 *
 * Keyboard: A flips Annotate (handled by the viewer), S flips Blank/Solved
 * (guarded until the blank document has loaded), F full screen, Escape
 * closes the reader (the viewer's capture handler consumes Escape for
 * selection/panels/annotate first).
 */

import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import type { Paper } from '@/lib/papers'
import {
  loadReaderPrefs,
  saveReaderPrefs,
  type ReaderPrefs,
} from '@/lib/annotate/types'
import { PdfViewer, type ViewerMode } from './PdfViewer'

export function PaperReader({
  paper,
  onClose,
  onSwitchPaper,
}: {
  paper: Paper | null
  onClose: () => void
  /** Swap to another paper from the library sidebar (by stable href). */
  onSwitchPaper: (paper: Paper) => void
}) {
  return (
    <AnimatePresence>
      {paper && <ReaderShell key={paper.href} paper={paper} onClose={onClose} onSwitchPaper={onSwitchPaper} />}
    </AnimatePresence>
  )
}

/*
 * Keyed by paper href, so every opening (and every library switch) starts
 * with a fresh practice state (solved view, annotate off) without any reset
 * effects — while the ink itself is loaded from IndexedDB by the annotation
 * session.
 */
function ReaderShell({
  paper,
  onClose,
  onSwitchPaper,
}: {
  paper: Paper
  onClose: () => void
  onSwitchPaper: (paper: Paper) => void
}) {
  const [mode, setMode] = useState<ViewerMode>('solved')
  const [blankReady, setBlankReady] = useState(false)
  const [focus, setFocus] = useState(false)
  const [annotating, setAnnotating] = useState(false)
  const [prefs, setPrefsState] = useState<ReaderPrefs>(() =>
    typeof window === 'undefined'
      ? { theme: 'dark', pageDisplay: 'continuous', zoomIndex: 3, zoomGestures: false }
      : loadReaderPrefs(),
  )
  const shellRef = useRef<HTMLDivElement>(null)

  const setPrefs = useCallback((patch: Partial<ReaderPrefs>) => {
    setPrefsState((prev) => {
      const next = { ...prev, ...patch }
      saveReaderPrefs(next)
      return next
    })
  }, [])

  // 'system' resolves through the OS preference (and follows it live).
  const systemDark = useMemo(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return true
    return window.matchMedia('(prefers-color-scheme: dark)').matches
  }, [])
  const rtheme =
    prefs.theme === 'system' ? (systemDark ? 'dark' : 'light') : prefs.theme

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
      // Never steal keys while the user is typing into reader UI
      // (page jump, search, text notes).
      const el = e.target as HTMLElement | null
      if (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable)) return
      if (e.defaultPrevented) return
      const k = e.key.toLowerCase()
      if (k === 's' && !!paper.qp && blankReady) {
        setMode((m) => (m === 'solved' ? 'blank' : 'solved'))
      } else if (k === 'f') {
        if (focus) exitFocus()
        else enterFocus()
      }
      // Escape closes the reader only if the viewer's capture handler let
      // it through (selection, panels and annotate consume it first).
      else if (e.key === 'Escape') {
        if (focus) exitFocus()
        else onClose()
      }
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [focus, blankReady, paper.qp, onClose, enterFocus, exitFocus])

  // Lock page scroll while the reader is open.
  useEffect(() => {
    const prev = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = prev
    }
  }, [])

  return (
    <AnimatePresence>
      <motion.div
        ref={shellRef}
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: 18 }}
        transition={{ type: 'spring', damping: 28, stiffness: 300 }}
        className="paper-reader fixed inset-0 z-[90] flex flex-col"
        data-rtheme={rtheme}
        role="dialog"
        aria-label={`${paper.code} ${paper.session} reader`}
      >
        <PdfViewer
          paper={paper}
          mode={mode}
          onModeChange={setMode}
          onBlankReadyChange={setBlankReady}
          readerPrefs={prefs}
          onReaderPrefs={setPrefs}
          annotating={annotating}
          onAnnotatingChange={setAnnotating}
          focus={focus}
          onToggleFocus={focus ? exitFocus : enterFocus}
          onClose={onClose}
          onSwitchPaper={onSwitchPaper}
        />
      </motion.div>
    </AnimatePresence>
  )
}
