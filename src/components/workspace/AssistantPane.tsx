'use client'

/*
 * AssistantPane — the study assistant as a first-class pane, not a popup.
 *
 * The assistant docks against the reader's right edge as a resizable dual
 * pane: a hairline divider between the paper and the chat can be dragged to
 * rebalance the two, with a double-click resetting the width. The width is
 * remembered across sessions of use (localStorage), and on phones the pane
 * becomes a bottom sheet — the dual-pane gesture belongs to tablets and
 * desktops.
 *
 * The conversation is session-persistent (src/lib/assistant/session.ts):
 * closing the pane, switching views or swapping papers never loses a turn,
 * and reopening shows the whole history again. Each user turn remembers the
 * view and page it was asked from, so the context of every past question
 * stays visible.
 *
 * Answers stream in as markdown with real math: LaTeX written by the model
 * ($...$ / $$...$$) is rendered through remark-math + KaTeX, so equations
 * and step-by-step working read like mathematics instead of ASCII art.
 */

import { useCallback, useEffect, useRef, useState } from 'react'
import { Check, Copy, Loader2, RotateCcw, Sparkles, SquarePen, X } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import rehypeKatex from 'rehype-katex'
import 'katex/dist/katex.min.css'
import type { Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'
import { clearChat, getChat, serializeForApi, setChat, type ChatTurn } from '@/lib/assistant/session'
import { useIsMobile } from '@/hooks/use-mobile'

interface AssistantPaneProps {
  open: boolean
  onClose: () => void
  paper: Paper
  mode: ViewerMode
  currentPage: number
  /** Reports divider-drag gestures so the reader can freeze the paper's
   *  committed render width for the gesture and reflow once, on release. */
  onDragChange?: (dragging: boolean) => void
}

const MODE_BADGE: Record<ViewerMode, string> = {
  solved: 'Solved',
  blank: 'Blank',
  ms: 'MS',
}

const SUGGESTIONS = [
  'Walk me through the question on this page step by step',
  'Break down every formula in this question from the beginning',
  'How does the mark scheme award the marks here?',
  'Explain the physics concept this paper keeps testing',
]

/** Pane width, remembered between uses. */
const WIDTH_KEY = 'sp-assistant-prefs'
const WIDTH_DEFAULT = 400
const WIDTH_MIN = 300
const WIDTH_MAX = 800

function loadWidth(): number {
  if (typeof window === 'undefined') return WIDTH_DEFAULT
  try {
    const raw = window.localStorage.getItem(WIDTH_KEY)
    const n = raw ? Number(JSON.parse(raw)?.width) : Number.NaN
    if (Number.isFinite(n)) return Math.min(WIDTH_MAX, Math.max(WIDTH_MIN, Math.round(n)))
  } catch {
    /* corrupt or unavailable storage — the default stands */
  }
  return WIDTH_DEFAULT
}

function saveWidth(px: number): void {
  try {
    window.localStorage.setItem(WIDTH_KEY, JSON.stringify({ width: px }))
  } catch {
    /* ignore */
  }
}

export function AssistantPane({ open, onClose, paper, mode, currentPage, onDragChange }: AssistantPaneProps) {
  const isMobile = useIsMobile()
  const scrollRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  const stickRef = useRef(true)
  const [width, setWidth] = useState<number>(() => loadWidth())
  const [turns, setTurns] = useState<ChatTurn[]>(() => getChat(paper.href))
  const [live, setLive] = useState<string | null>(null)
  const [input, setInput] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [lastQuestion, setLastQuestion] = useState<string | null>(null)
  const [copiedAt, setCopiedAt] = useState<number | null>(null)

  const streaming = live !== null

  // A paper switch re-mounts the whole reader, but reload anyway so the pane
  // would stay correct even if it ever survived one.
  useEffect(() => {
    setTurns(getChat(paper.href))
  }, [paper.href])

  const commitTurns = useCallback(
    (next: ChatTurn[]) => {
      setTurns(next)
      setChat(paper.href, next)
    },
    [paper.href],
  )

  // Fresh open: focus the field. Also focus after each completed answer so
  // the conversation flows without clicking back into the box.
  useEffect(() => {
    if (!open) return
    const id = requestAnimationFrame(() => inputRef.current?.focus())
    return () => cancelAnimationFrame(id)
  }, [open])

  // Closing the pane (or the reader unmounting) must not leave a request
  // running with nowhere to write.
  useEffect(() => {
    if (open) return
    abortRef.current?.abort()
    abortRef.current = null
    setLive(null)
  }, [open])
  useEffect(() => () => abortRef.current?.abort(), [])

  // Keep the newest content in view unless the student scrolled up to read.
  const onScroll = () => {
    const el = scrollRef.current
    if (!el) return
    stickRef.current = el.scrollHeight - el.scrollTop - el.clientHeight < 32
  }
  const stickToBottom = () => {
    const el = scrollRef.current
    if (el && stickRef.current) el.scrollTop = el.scrollHeight
  }
  useEffect(stickToBottom, [turns, live])

  /* --------------------------------------------- the divider drag machinery */

  const dividerRef = useRef<HTMLDivElement>(null)
  const dragRef = useRef<{ startX: number; startWidth: number; max: number } | null>(null)
  const widthRef = useRef(width)
  widthRef.current = width
  const onDragChangeRef = useRef(onDragChange)
  onDragChangeRef.current = onDragChange

  useEffect(() => {
    const el = dividerRef.current
    if (!el) return
    const onMove = (e: PointerEvent) => {
      const d = dragRef.current
      if (!d) return
      const next = d.startWidth + (d.startX - e.clientX)
      setWidth(Math.min(d.max, Math.max(WIDTH_MIN, Math.round(next))))
    }
    const onUp = (e: PointerEvent) => {
      if (!dragRef.current) return
      dragRef.current = null
      try {
        el.releasePointerCapture(e.pointerId)
      } catch {
        /* already released */
      }
      window.removeEventListener('pointermove', onMove, true)
      window.removeEventListener('pointerup', onUp, true)
      window.removeEventListener('pointercancel', onUp, true)
      setResizing(false)
      onDragChangeRef.current?.(false)
      setWidth((w) => {
        saveWidth(w)
        return w
      })
    }
    const onDown = (e: PointerEvent) => {
      if (e.button !== 0) return
      // The pane is on the right: dragging left grows it. Pointer capture
      // keeps the gesture on the divider where the browser supports it; the
      // document-level mirrors below carry the gesture everywhere else,
      // so a move over the paper or the chat still resizes.
      dragRef.current = {
        startX: e.clientX,
        startWidth: widthRef.current,
        max: Math.min(WIDTH_MAX, Math.round(window.innerWidth * 0.62)),
      }
      try {
        el.setPointerCapture(e.pointerId)
      } catch {
        /* capture is best-effort */
      }
      window.addEventListener('pointermove', onMove, true)
      window.addEventListener('pointerup', onUp, true)
      window.addEventListener('pointercancel', onUp, true)
      setResizing(true)
      onDragChangeRef.current?.(true)
      e.preventDefault()
    }
    const reset = () => {
      setWidth(WIDTH_DEFAULT)
      saveWidth(WIDTH_DEFAULT)
    }
    el.addEventListener('pointerdown', onDown)
    el.addEventListener('pointermove', onMove)
    el.addEventListener('pointerup', onUp)
    el.addEventListener('pointercancel', onUp)
    el.addEventListener('dblclick', reset)
    return () => {
      el.removeEventListener('pointerdown', onDown)
      el.removeEventListener('pointermove', onMove)
      el.removeEventListener('pointerup', onUp)
      el.removeEventListener('pointercancel', onUp)
      el.removeEventListener('dblclick', reset)
      window.removeEventListener('pointermove', onMove, true)
      window.removeEventListener('pointerup', onUp, true)
      window.removeEventListener('pointercancel', onUp, true)
      setResizing(false)
      if (dragRef.current) {
        dragRef.current = null
        onDragChangeRef.current?.(false)
      }
    }
    // Re-bind whenever the pane opens (the divider only exists then).
  }, [open])

  // While dragging, the whole document follows the resize gesture: one
  // resize cursor everywhere and nothing selectable mid-gesture. The class
  // is managed by the drag handlers themselves.
  const setResizing = (on: boolean) => {
    document.documentElement.classList.toggle('r-assistant--resizing', on)
  }

  /* ------------------------------------------------------------ ask + stream */

  const send = useCallback(
    async (question: string, record = true) => {
      const text = question.trim()
      if (!text || streaming) return
      setError(null)
      setLastQuestion(text)

      // The history this question rides on: what is stored, plus (unless a
      // retry) the new user turn remembering where it was asked from.
      const asked: ChatTurn = { role: 'user', content: text, mode, page: currentPage, at: Date.now() }
      const base = record
        ? [...turns, asked]
        : turns
      if (record) commitTurns(base)
      setInput('')
      stickRef.current = true
      setLive('')

      const controller = new AbortController()
      abortRef.current = controller
      try {
        const response = await fetch('/api/assistant', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: controller.signal,
          body: JSON.stringify({
            href: paper.href,
            qpHref: paper.qp ?? null,
            msHref: paper.ms ?? null,
            code: paper.code,
            session: paper.session,
            mode,
            currentPage,
            messages: serializeForApi([...base, asked]),
          }),
        })
        if (!response.ok || !response.body) {
          let message = 'The assistant could not be reached — please try again.'
          try {
            const data = (await response.json()) as { error?: string }
            if (data?.error) message = data.error
          } catch {
            /* non-JSON error body */
          }
          throw new Error(message)
        }
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let received = ''
        for (;;) {
          const { done, value } = await reader.read()
          if (done) break
          received += decoder.decode(value, { stream: true })
          setLive(received)
        }
        const finalText = received.trim()
        if (!finalText) throw new Error('The assistant returned an empty answer — please try again.')
        // The completed answer joins the persistent history.
        commitTurns([...base, { role: 'assistant', content: finalText, at: Date.now() }])
      } catch (err) {
        // An abort (pane closed, paper switched) is not an error to show.
        if ((err as Error)?.name === 'AbortError') return
        const message = err instanceof Error ? err.message : 'Something went wrong — please try again.'
        setError(message)
      } finally {
        setLive(null)
        abortRef.current = null
        requestAnimationFrame(() => inputRef.current?.focus())
      }
    },
    [paper.href, paper.qp, paper.ms, paper.code, paper.session, mode, currentPage, streaming, turns, commitTurns],
  )

  const stop = () => abortRef.current?.abort()

  const clear = () => {
    abortRef.current?.abort()
    clearChat(paper.href)
    setTurns([])
    setLive(null)
    setError(null)
    setLastQuestion(null)
    requestAnimationFrame(() => inputRef.current?.focus())
  }

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      void send(input)
    }
  }

  // Auto-grow the input up to six rows, then scroll internally.
  const growInput = (el: HTMLTextAreaElement) => {
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 148)}px`
  }

  const copyAnswer = async (content: string) => {
    try {
      await navigator.clipboard.writeText(content)
      setCopiedAt(Date.now())
      setTimeout(() => setCopiedAt(null), 1400)
    } catch {
      /* clipboard refused — no drama */
    }
  }

  if (!open) return null

  const canSend = input.trim().length > 0 && !streaming
  const messages: ChatTurn[] = live === null ? turns : [...turns, { role: 'assistant', content: live, at: 0 }]

  const body = (
    <>
      {/* header */}
      <div className="flex items-center gap-2.5 border-b border-[var(--r-border)] bg-[var(--r-chrome)] px-4 py-3 sm:px-5">
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-[var(--r-accent)] text-[var(--r-accent-ink)]">
          <Sparkles size={15} aria-hidden="true" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate font-display text-[13.5px] font-semibold tracking-tight">Study assistant</p>
          <p className="truncate font-mono text-[9.5px] uppercase tracking-[0.07em] text-[var(--r-faint)]">
            {paper.code} · {paper.session} · {MODE_BADGE[mode]} · p. {currentPage}
          </p>
        </div>
        {turns.length > 0 && (
          <button
            type="button"
            onClick={clear}
            className="r-ibtn !h-8 !min-w-8 !px-2 shrink-0"
            aria-label="Clear this conversation"
            title="Clear conversation"
          >
            <SquarePen size={15} aria-hidden="true" />
          </button>
        )}
        <button
          type="button"
          onClick={onClose}
          className="r-ibtn !h-8 !min-w-8 !px-0 shrink-0"
          aria-label="Close the assistant pane"
          title="Close"
        >
          <X size={15} aria-hidden="true" />
        </button>
      </div>

      {/* conversation */}
      <div ref={scrollRef} onScroll={onScroll} className="scroll-thin min-h-0 flex-1 overflow-y-auto px-4 py-4 sm:px-5">
        {messages.length === 0 && (
          <div className="flex flex-col gap-3">
            <div className="rounded-2xl border border-[var(--r-border)] bg-[var(--r-panel)] px-4 py-3.5 text-[12.5px] leading-relaxed text-[var(--r-muted)]">
              I read <strong className="text-[var(--r-text)]">{paper.code} · {paper.session}</strong>, its question
              paper and its official mark scheme, and I carry the data and formulae sheet for this unit. Ask me
              anything about the questions — I will break the physics down from the beginning, and quote the mark
              scheme exactly wherever marks are at stake.
            </div>
            <div className="flex flex-col gap-1.5" role="group" aria-label="Suggested questions">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => void send(s)}
                  className="rounded-xl border border-[var(--r-border)] bg-[var(--r-chrome)] px-3 py-2 text-left text-[12px] text-[var(--r-muted)] transition-colors hover:border-[var(--r-border-hi)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((turn, i) =>
          turn.role === 'user' ? (
            <div key={i} className="mb-4 flex flex-col items-end gap-1">
              <div className="max-w-[85%] rounded-2xl rounded-br-md bg-[var(--r-accent)] px-3.5 py-2 text-[12.5px] leading-relaxed text-[var(--r-accent-ink)]">
                {turn.content}
              </div>
              {turn.mode && (
                <p className="pr-1 font-mono text-[9px] uppercase tracking-[0.07em] text-[var(--r-faint)]">
                  asked from {MODE_BADGE[turn.mode]} · p. {turn.page ?? '—'}
                </p>
              )}
            </div>
          ) : (
            <div key={i} className="group relative mb-5">
              <div className="r-assistant__md text-[13px] leading-[1.7] text-[var(--r-text)]">
                <ReactMarkdown
                  remarkPlugins={[remarkMath]}
                  rehypePlugins={[[rehypeKatex, { strict: false, throwOnError: false }]]}
                  components={{ a: (props) => <a {...props} target="_blank" rel="noreferrer" /> }}
                >
                  {turn.content}
                </ReactMarkdown>
              </div>
              {turn.content.length > 80 && (
                <button
                  type="button"
                  onClick={() => void copyAnswer(turn.content)}
                  className="r-ibtn absolute -right-1 -top-1 !h-7 !min-w-7 !px-0 opacity-0 transition-opacity group-hover:opacity-100 focus-visible:opacity-100"
                  aria-label="Copy this answer"
                  title="Copy"
                >
                  {copiedAt && Date.now() - copiedAt < 1300 ? (
                    <Check size={13} aria-hidden="true" />
                  ) : (
                    <Copy size={13} aria-hidden="true" />
                  )}
                </button>
              )}
            </div>
          ),
        )}

        {live === '' && (
          <div className="flex items-center gap-2 py-1 font-mono text-[10px] uppercase tracking-wide text-[var(--r-faint)]" role="status">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            Reading the paper…
          </div>
        )}
        {live !== null && live !== '' && (
          <div className="r-assistant__md r-assistant__md--live text-[13px] leading-[1.7] text-[var(--r-text)]">
            <ReactMarkdown
              remarkPlugins={[remarkMath]}
              rehypePlugins={[[rehypeKatex, { strict: false, throwOnError: false }]]}
              components={{ a: (props) => <a {...props} target="_blank" rel="noreferrer" /> }}
            >
              {live}
            </ReactMarkdown>
          </div>
        )}
      </div>

      {/* error row */}
      {error && (
        <div className="flex items-center gap-2 border-t border-[var(--r-border)] bg-[var(--r-panel)] px-4 py-2 sm:px-5">
          <p className="min-w-0 flex-1 text-[11.5px] leading-snug text-[var(--r-muted)]" role="alert">{error}</p>
          {lastQuestion && (
            <button
              type="button"
              onClick={() => void send(lastQuestion, false)}
              className="r-ibtn !h-7 !min-w-7 !px-1.5 shrink-0 font-mono text-[9.5px] uppercase tracking-wide"
              aria-label="Retry the last question"
            >
              <RotateCcw size={13} aria-hidden="true" /> Retry
            </button>
          )}
        </div>
      )}

      {/* composer */}
      <div className="border-t border-[var(--r-border)] bg-[var(--r-chrome)] px-4 pb-3 pt-3 sm:px-5">
        <div className="flex items-end gap-2">
          <textarea
            ref={inputRef}
            value={input}
            rows={1}
            onChange={(e) => {
              setInput(e.target.value)
              growInput(e.target)
            }}
            onKeyDown={onKeyDown}
            placeholder={streaming ? 'The assistant is writing…' : 'Ask about this paper…'}
            aria-label="Your question about this paper"
            className="scroll-thin min-h-[40px] max-h-[148px] min-w-0 flex-1 resize-none rounded-2xl border border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-2 text-[12.5px] leading-relaxed text-[var(--r-text)] placeholder-[var(--r-faint)] focus:border-[var(--r-border-hi)] focus:outline-none"
          />
          {streaming ? (
            <button
              type="button"
              onClick={stop}
              className="r-ibtn h-[40px] shrink-0 !px-3"
              aria-label="Stop the answer"
              title="Stop"
            >
              <X size={15} aria-hidden="true" />
            </button>
          ) : (
            <button
              type="button"
              onClick={() => void send(input)}
              disabled={!canSend}
              className="r-ibtn h-[40px] shrink-0 !px-3"
              aria-label="Send the question"
              title="Send (Enter)"
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="m5 12 14-7-7 14-2-5-5-2z" />
              </svg>
            </button>
          )}
        </div>
        <p className="mt-2 px-0.5 text-[10px] leading-snug text-[var(--r-faint)]">
          Answers come from this paper, its official mark scheme and the unit's formulae sheet — always check the
          official mark scheme before relying on them.
        </p>
      </div>
    </>
  )

  // Phones get a bottom sheet: the dual-pane drag belongs to screens that
  // can actually hold two panes.
  if (isMobile) {
    return (
      <div
        className="fixed inset-x-0 bottom-0 z-[160] flex h-[78dvh] flex-col overflow-hidden rounded-t-2xl border-t border-[var(--r-border-hi)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-[0_-18px_60px_rgba(0,0,0,.35)]"
        role="complementary"
        aria-label="Ask about this paper"
      >
        {body}
      </div>
    )
  }

  return (
    <>
      {/* the divider — the vertical line between the two panes */}
      <div
        ref={dividerRef}
        className="group relative z-10 w-[7px] shrink-0 cursor-col-resize touch-none bg-[var(--r-bg)]"
        role="separator"
        aria-orientation="vertical"
        aria-label="Resize the assistant pane (double-click to reset)"
        title="Drag to resize · double-click to reset"
      >
        <span className="absolute inset-y-0 left-1/2 w-px -translate-x-1/2 bg-[var(--r-border)]" aria-hidden="true" />
        <span
          className="absolute inset-y-0 left-1/2 w-[3px] -translate-x-1/2 rounded-full bg-[var(--r-accent)] opacity-0 transition-opacity group-hover:opacity-60 group-active:opacity-100"
          aria-hidden="true"
        />
      </div>

      {/* the pane itself */}
      <div
        style={{ width }}
        className="flex min-h-0 min-w-0 shrink-0 flex-col overflow-hidden border-l border-[var(--r-border)] bg-[var(--r-chrome)] text-[var(--r-text)]"
        role="complementary"
        aria-label="Ask about this paper"
      >
        {body}
      </div>
    </>
  )
}
