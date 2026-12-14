'use client'

/*
 * One annotation session: the engine for the open paper, tool preferences,
 * and the save pipeline into IndexedDB.
 *
 * Loading: the record is fetched once per paper. Ink drawn before the (local,
 * millisecond-fast) read answers is merged on top by the engine, so nothing
 * can ever be lost to the race.
 *
 * Saving: content changes bump the engine's contentRev; the listener here
 * debounces (700 ms) and flushes the whole record. Flushes also happen on
 * pagehide, on tab-hide (visibilitychange) and on unmount (paper closed or
 * reader dismissed), so work survives even if the tab is killed. A paper
 * whose ink was fully erased has its record deleted, which also frees its
 * slot in the last-3 LRU.
 *
 * The debug handle (dev only) lets scripted tests inspect and drive the
 * engine from the page context.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { InkEngine } from '@/lib/annotate/engine'
import * as store from '@/lib/annotate/store'
import {
  HL_COLORS,
  HL_SIZES,
  PEN_COLORS,
  PEN_SIZES,
  SHAPE_SIZES,
  TEXT_SIZES,
  asShapeKind,
  type InkPrefs,
} from '@/lib/annotate/types'
import type { Paper } from '@/lib/papers'

const PREFS_KEY = 'sp-ink-prefs'

export type SaveState = 'idle' | 'pending' | 'saved' | 'error'

export const DEFAULT_PREFS: InkPrefs = {
  tool: 'pen',
  penColor: PEN_COLORS[1],
  penSize: PEN_SIZES[1],
  pen2Color: PEN_COLORS[2],
  pen2Size: PEN_SIZES[1],
  hlColor: HL_COLORS[0],
  hlSize: HL_SIZES[1],
  inputMode: 'any',
  shape: 'line',
  shapeColor: '#1f1d1a',
  shapeStyle: 'solid',
  shapeSize: SHAPE_SIZES[1],
  shapeFill: false,
  shapeSnap: true,
  textSize: TEXT_SIZES[1],
  eraserMode: 'stroke',
}

const TOOLS = ['select', 'pen', 'pen2', 'highlighter', 'eraser', 'lasso', 'shapes', 'text', 'hand'] as const

function loadPrefs(): InkPrefs {
  try {
    const raw = window.localStorage.getItem(PREFS_KEY)
    if (!raw) return DEFAULT_PREFS
    const p = JSON.parse(raw) as Partial<InkPrefs>
    let tool = TOOLS.includes(p.tool as (typeof TOOLS)[number]) ? (p.tool as InkPrefs['tool']) : DEFAULT_PREFS.tool
    // Old builds saved the select tool; the lasso covers it now.
    if (tool === 'select') tool = 'lasso'
    return {
      tool,
      penColor: PEN_COLORS.includes(p.penColor as never) ? p.penColor! : DEFAULT_PREFS.penColor,
      penSize: PEN_SIZES.includes(p.penSize as never) ? p.penSize! : DEFAULT_PREFS.penSize,
      pen2Color: PEN_COLORS.includes(p.pen2Color as never) ? p.pen2Color! : DEFAULT_PREFS.pen2Color,
      pen2Size: PEN_SIZES.includes(p.pen2Size as never) ? p.pen2Size! : DEFAULT_PREFS.pen2Size,
      hlColor: HL_COLORS.includes(p.hlColor as never) ? p.hlColor! : DEFAULT_PREFS.hlColor,
      hlSize: HL_SIZES.includes(p.hlSize as never) ? p.hlSize! : DEFAULT_PREFS.hlSize,
      inputMode: p.inputMode === 'stylus' ? 'stylus' : 'any',
      shape: asShapeKind(p.shape ?? 'line'),
      shapeColor: /^#[0-9a-f]{3,8}$/i.test(String(p.shapeColor)) ? (p.shapeColor as string) : DEFAULT_PREFS.shapeColor,
      shapeStyle: p.shapeStyle === 'dashed' ? 'dashed' : 'solid',
      shapeSize: SHAPE_SIZES.includes(p.shapeSize as never) ? p.shapeSize! : DEFAULT_PREFS.shapeSize,
      shapeFill: p.shapeFill === true,
      shapeSnap: p.shapeSnap !== false,
      textSize: TEXT_SIZES.includes(p.textSize as never) ? p.textSize! : DEFAULT_PREFS.textSize,
      eraserMode: p.eraserMode === 'precision' ? 'precision' : 'stroke',
    }
  } catch {
    return DEFAULT_PREFS
  }
}

export function useAnnotationSession(paper: Paper) {
  // A fresh engine per paper; the reader remounts on paper change anyway,
  // but keying here too makes the hook safe if that ever changes.
  const engine = useMemo(() => new InkEngine(), [paper.href])

  const [prefs, setPrefsState] = useState<InkPrefs>(() =>
    typeof window === 'undefined' ? DEFAULT_PREFS : loadPrefs(),
  )
  const [saveState, setSaveState] = useState<SaveState>('idle')
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const flushRef = useRef<() => void>(() => {})

  const setPrefs = useCallback((patch: Partial<InkPrefs>) => {
    setPrefsState((prev) => {
      const next = { ...prev, ...patch }
      try {
        window.localStorage.setItem(PREFS_KEY, JSON.stringify(next))
      } catch {
        /* preferences are best-effort */
      }
      return next
    })
  }, [])

  const label = `${paper.code} · ${paper.session}`

  // ---- loading ------------------------------------------------------------
  useEffect(() => {
    let cancelled = false
    store
      .loadInk(paper.href)
      .then((rec) => {
        if (!cancelled) engine.loadFrom(rec)
      })
      .catch(() => {
        /* in-memory fallback already engaged inside the store */
      })
    return () => {
      cancelled = true
    }
  }, [engine, paper.href])

  // ---- saving -------------------------------------------------------------
  const flush = useCallback(() => {
    if (timer.current) {
      clearTimeout(timer.current)
      timer.current = null
    }
    if (engine.isEmpty()) {
      // Fully erased: drop the record so it does not squat on an LRU slot.
      setSaveState('pending')
      store
        .deleteInk(paper.href)
        .then(() => setSaveState('idle'))
        .catch(() => setSaveState('error'))
      return
    }
    setSaveState('pending')
    store
      .saveInk(engine.toRecord(paper.href, label))
      .then(() => setSaveState('saved'))
      .catch(() => setSaveState('error'))
  }, [engine, paper.href, label])

  // Keep the latest flush reachable from listeners and unload handlers.
  useEffect(() => {
    flushRef.current = flush
  }, [flush])

  useEffect(() => {
    let lastContent = engine.contentRev
    const schedule = () => {
      if (engine.contentRev === lastContent) return
      lastContent = engine.contentRev
      setSaveState('pending')
      if (timer.current) clearTimeout(timer.current)
      timer.current = setTimeout(() => {
        timer.current = null
        flushRef.current()
      }, 700)
    }
    const unsubscribe = engine.subscribe(schedule)
    return () => {
      unsubscribe()
      if (timer.current) clearTimeout(timer.current)
    }
  }, [engine])

  // Flush on hide/close/leave — the moments a tab actually gets killed.
  useEffect(() => {
    const onPageHide = () => flushRef.current()
    const onVisibility = () => {
      if (document.visibilityState === 'hidden') flushRef.current()
    }
    window.addEventListener('pagehide', onPageHide)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('pagehide', onPageHide)
      document.removeEventListener('visibilitychange', onVisibility)
      // Unmount flush: closing the paper / switching to another one.
      flushRef.current()
    }
  }, [])

  // Dev-only handle for scripted browser tests.
  useEffect(() => {
    if (process.env.NODE_ENV !== 'production') {
      ;(window as unknown as { __ink?: unknown }).__ink = { engine }
    }
  }, [engine])

  // The engine is a stable observable; nothing in this hook's return value
  // depends on engine revisions, so there is deliberately NO
  // useSyncExternalStore here. Subscribing the old way re-rendered the whole
  // PdfViewer tree on every stroke tick (draw/erase/selection) — the single
  // biggest source of reader lag. Consumers that need revision-driven UI
  // (dock, selection bar, ink layers) subscribe narrowly themselves.
  return useMemo(
    () => ({ engine, prefs, setPrefs, saveState }),
    [engine, prefs, setPrefs, saveState],
  )
}
