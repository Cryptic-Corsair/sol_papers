'use client'

/*
 * PaperReader — the full-screen reading and annotation environment.
 *
 * The shell owns practice state and safety:
 * - the Blank/Solved mode (guarded until the blank document has loaded);
 * - full-screen practice mode, built to STICK: the browser's back key is
 *   swallowed while full screen is active (a guard history entry is pushed
 *   on entry and re-pushed on every back press), and when the user leaves
 *   the browser and comes back the full screen is re-acquired — best
 *   effort, on the first gesture. Exiting is deliberate: the full-screen
 *   button, F, or Esc (desktop);
 * - the reader theme (Strata by default, with Dune, Plum and Nocturne
 *   alternatives; the paper itself always stays white);
 * - the Annotate gate (tools appear only when asked).
 *
 * All chrome lives in PdfViewer: the two permanent rows (row 1 document
 * bar with the exit button; row 2 practice bar hosting the Annotate gate
 * and its ink instruments), the opt-in tool strip, and the paper library
 * sidebar.
 *
 * Keyboard: A flips Annotate, S flips Blank/Solved (guarded until the
 * blank document has loaded), F full screen, Escape closes the reader
 * (the viewer's capture handler consumes Escape for selection/panels/
 * annotate first).
 */

import { useCallback, useEffect, useRef, useState } from 'react'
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
  // The assistant's open state deliberately lives ABOVE the keyed shell:
  // switching papers (which remounts the reader) must not close the pane —
  // it is a docked pane, and the conversation it shows is per paper (kept
  // in session storage) and simply follows the open paper.
  const [assistantOpen, setAssistantOpen] = useState(false)
  return (
    <AnimatePresence>
      {paper && (
        <ReaderShell
          key={paper.href}
          paper={paper}
          onClose={onClose}
          onSwitchPaper={onSwitchPaper}
          assistantOpen={assistantOpen}
          onAssistantOpenChange={setAssistantOpen}
        />
      )}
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
  assistantOpen,
  onAssistantOpenChange,
}: {
  paper: Paper
  onClose: () => void
  onSwitchPaper: (paper: Paper) => void
  assistantOpen: boolean
  onAssistantOpenChange: (open: boolean) => void
}) {
  const [mode, setMode] = useState<ViewerMode>('solved')
  const [blankReady, setBlankReady] = useState(false)
  const [msReady, setMsReady] = useState(false)
  const [focus, setFocus] = useState(false)
  const [annotating, setAnnotating] = useState(false)
  const [prefs, setPrefsState] = useState<ReaderPrefs>(() =>
    typeof window === 'undefined'
      ? { theme: 'strata', pageDisplay: 'continuous', zoomIndex: 1, zoomGestures: false }
      : loadReaderPrefs(),
  )
  const shellRef = useRef<HTMLDivElement>(null)
  // Full-screen stickiness: the guard history entry and the deliberate-exit
  // flag live in refs so the popstate handler never sees stale state. The
  // focus mirror is written from an effect (never during render).
  const focusRef = useRef(focus)
  const guardPushedRef = useRef(false)
  const ignoreNextPopRef = useRef(false)
  useEffect(() => {
    focusRef.current = focus
  }, [focus])

  const setPrefs = useCallback((patch: Partial<ReaderPrefs>) => {
    setPrefsState((prev) => {
      const next = { ...prev, ...patch }
      saveReaderPrefs(next)
      return next
    })
  }, [])

  const rtheme = prefs.theme

  const pushGuard = useCallback(() => {
    if (guardPushedRef.current || typeof window.history === 'undefined') return
    try {
      window.history.pushState({ spReaderFs: Date.now() }, '')
      guardPushedRef.current = true
    } catch {
      /* some embedded webviews refuse pushState — full screen still works */
    }
  }, [])

  const enterFocus = useCallback(() => {
    setFocus(true)
    pushGuard()
    // Best effort only: browsers without element fullscreen (iOS Safari)
    // still get the CSS full-viewport layout.
    shellRef.current?.requestFullscreen?.().catch(() => {})
  }, [pushGuard])

  const exitFocus = useCallback((deliberate = true) => {
    setFocus(false)
    if (document.fullscreenElement) {
      document.exitFullscreen?.().catch(() => {})
    }
    // Pop the guard entry so browser history stays clean for the next page.
    if (deliberate && guardPushedRef.current) {
      guardPushedRef.current = false
      ignoreNextPopRef.current = true
      try {
        window.history.back()
      } catch {
        /* ignore */
      }
    }
  }, [])

  // Leaving native fullscreen via Esc or a browser gesture is a deliberate
  // exit; the back key never gets here (it is swallowed by popstate below).
  useEffect(() => {
    const onChange = () => {
      if (!document.fullscreenElement && focusRef.current) setFocus(false)
    }
    document.addEventListener('fullscreenchange', onChange)
    return () => document.removeEventListener('fullscreenchange', onChange)
  }, [])

  // The back key must not leave full screen: swallow it and keep the guard
  // alive. Only a deliberate exit pops the guard entry.
  useEffect(() => {
    const onPop = () => {
      if (ignoreNextPopRef.current) {
        ignoreNextPopRef.current = false
        return
      }
      if (focusRef.current) {
        // Still in full-screen practice: re-arm the guard, stay put.
        try {
          window.history.pushState({ spReaderFs: Date.now() }, '')
          guardPushedRef.current = true
        } catch {
          guardPushedRef.current = false
        }
      }
    }
    window.addEventListener('popstate', onPop)
    return () => window.removeEventListener('popstate', onPop)
  }, [])

  // Leaving the browser (tab switch, app switch) must not cost the practice
  // session: on return, re-acquire native full screen immediately, and arm a
  // one-shot gesture re-acquire for browsers that demand a user gesture.
  useEffect(() => {
    if (!focus) return
    let pendingGesture: (() => void) | null = null

    const clearPendingGesture = () => {
      if (!pendingGesture) return
      window.removeEventListener('pointerdown', pendingGesture, true)
      window.removeEventListener('keydown', pendingGesture, true)
      pendingGesture = null
    }

    const armGesture = () => {
      if (pendingGesture) return
      const onGesture = () => {
        clearPendingGesture()
        if (!focusRef.current || document.fullscreenElement) return
        const el = shellRef.current
        if (!el) return
        try {
          const request = el.requestFullscreen?.()
          request?.catch(() => {})
        } catch {
          /* this browser may not support native fullscreen */
        }
      }
      pendingGesture = onGesture
      window.addEventListener('pointerdown', onGesture, true)
      window.addEventListener('keydown', onGesture, true)
    }

    const reacquire = () => {
      if (!focusRef.current) return false
      const el = shellRef.current
      if (!el || document.fullscreenElement) return false
      try {
        const request = el.requestFullscreen?.()
        if (!request) return false
        request.then(clearPendingGesture).catch(armGesture)
        return true
      } catch {
        return false
      }
    }

    const onVisible = () => {
      if (document.visibilityState !== 'visible') return
      if (!reacquire()) armGesture()
    }
    document.addEventListener('visibilitychange', onVisible)
    return () => {
      document.removeEventListener('visibilitychange', onVisible)
      clearPendingGesture()
    }
  }, [focus])

  // Tearing the reader down (close, library switch, unmount) must release
  // native full screen and pop the guard entry.
  useEffect(() => {
    return () => {
      if (document.fullscreenElement) {
        document.exitFullscreen?.().catch(() => {})
      }
      if (guardPushedRef.current) {
        guardPushedRef.current = false
        ignoreNextPopRef.current = true
        try {
          window.history.back()
        } catch {
          /* ignore */
        }
      }
    }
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
          onMsReadyChange={setMsReady}
          readerPrefs={prefs}
          onReaderPrefs={setPrefs}
          annotating={annotating}
          onAnnotatingChange={setAnnotating}
          focus={focus}
          onToggleFocus={focus ? () => exitFocus() : enterFocus}
          onClose={onClose}
          onSwitchPaper={onSwitchPaper}
          assistantOpen={assistantOpen}
          onAssistantOpenChange={onAssistantOpenChange}
        />
      </motion.div>
    </AnimatePresence>
  )
}
