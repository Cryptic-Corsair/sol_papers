'use client'

/*
 * Inline text-note editor, rendered through a portal INSIDE its page slot,
 * so it scrolls with the paper exactly like real ink does.
 *
 * A tap with the text tool opens the editor at that point (or re-opens an
 * existing note). Commit paths: Escape, blur (click anywhere else, a toolbar
 * button, the tool switch) and any zoom change — the surface calls the
 * registered commit before either happens. An empty note is discarded; an
 * edited note replaces its stroke in one undoable step.
 */

import { useEffect, useRef, useState } from 'react'
import type { InkEngine } from '@/lib/annotate/engine'
import { newStrokeId } from '@/lib/annotate/engine'
import { textBBox } from '@/lib/annotate/geometry'
import type { Stroke } from '@/lib/annotate/types'
import { TEXT_FONT } from '@/lib/annotate/render'

export interface TextEditorState {
  page: number
  /** Anchor in page space (units of page width) — the first line's top-left. */
  u: number
  v: number
  initial: string
  color: string
  fontSize: number
  existingId: string | null
  pageEl: HTMLElement | null
}

interface TextEditorProps {
  state: TextEditorState
  engine: InkEngine
  /** The surface registers this editor's commit so any outside pointerdown
   *  or zoom change lands the text before anything else moves the paper. */
  onCommitRegister: (fn: ((commit: boolean) => void) | null) => void
  onDone: () => void
}

export function TextEditor({ state, engine, onCommitRegister, onDone }: TextEditorProps) {
  const ref = useRef<HTMLTextAreaElement>(null)
  const valueRef = useRef(state.initial)
  const committedRef = useRef(false)
  // Measured synchronously: the editor is positioned and sized at its very
  // first paint, so the autofocus below always lands on a visible element
  // (a display:none textarea silently refuses focus — that bug made Escape
  // fall through to the shell and close the reader).
  const [size, setSize] = useState(() => {
    const w = state.pageEl?.getBoundingClientRect().width ?? 0
    return { w, fs: Math.max(8, state.fontSize * w) }
  })

  // Focus right after mount so the caret is visible immediately. Double rAF:
  // one frame is not always enough when the portal mounts mid-gesture.
  useEffect(() => {
    let raf2 = 0
    const focusNow = () => {
      const el = ref.current
      if (!el) return
      el.focus()
      const n = el.value.length
      el.setSelectionRange(n, n)
    }
    const raf1 = requestAnimationFrame(() => {
      focusNow()
      if (document.activeElement !== ref.current) {
        raf2 = requestAnimationFrame(focusNow)
      }
    })
    return () => {
      cancelAnimationFrame(raf1)
      cancelAnimationFrame(raf2)
    }
  }, [])

  const commit = (ok: boolean) => {
    if (committedRef.current) return
    committedRef.current = true
    onCommitRegister(null)
    const text = valueRef.current.replace(/\s+$/,'').replace(/^\n+/, '')
    const existing =
      state.existingId != null ? engine.pageStrokes(state.page).find((s) => s.id === state.existingId) : null
    if (!ok || !text.trim()) {
      // Discarded (or emptied): an existing note stays untouched.
      onDone()
      return
    }
    const anchor = [state.u, state.v]
    const stroke: Stroke = {
      id: existing?.id ?? newStrokeId(),
      page: state.page,
      tool: 'text',
      color: state.color,
      size: 0.002,
      sim: false,
      pts: [anchor],
      bbox: textBBox(anchor, text, state.fontSize),
      text,
      fontSize: state.fontSize,
    }
    if (existing) engine.replaceStroke(existing, stroke)
    else engine.addStroke(stroke)
    onDone()
  }

  // Register with the surface (pointerdown / zoom / teardown commit path).
  useEffect(() => {
    onCommitRegister((ok) => commit(ok))
    return () => onCommitRegister(null)
  }, [])

  // Reader teardown must not eat the note.
  useEffect(() => {
    return () => {
      if (!committedRef.current) commit(true)
    }
  }, [])

  return (
    <textarea
      ref={ref}
      defaultValue={state.initial}
      spellCheck={false}
      aria-label="Text note on the paper"
      placeholder="Type…"
      onInput={(e) => {
        valueRef.current = (e.target as HTMLTextAreaElement).value
        const el = e.target as HTMLTextAreaElement
        el.style.height = 'auto'
        el.style.height = `${el.scrollHeight}px`
      }}
      onKeyDown={(e) => {
        if (e.key === 'Escape') {
          e.preventDefault()
          e.stopPropagation()
          commit(true)
        }
        e.stopPropagation()
      }}
      onPointerDown={(e) => e.stopPropagation()}
      onPointerUp={(e) => e.stopPropagation()}
      onBlur={() => commit(true)}
      className="absolute z-30 resize-none overflow-hidden rounded-md border-[1.5px] border-dashed border-blue-500/80 bg-white/92 px-1.5 py-1 shadow-[0_4px_18px_rgba(37,99,235,0.18)] outline-none"
      style={{
        left: state.u * size.w,
        top: state.v * size.w,
        width: Math.max(120, size.w * 0.5),
        fontSize: size.fs,
        lineHeight: 1.3,
        color: state.color,
        caretColor: '#2563eb',
        fontFamily: TEXT_FONT,
        display: size.w > 0 ? 'block' : 'none',
        touchAction: 'auto',
      }}
    />
  )
}
