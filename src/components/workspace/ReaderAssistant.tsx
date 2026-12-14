'use client'

/*
 * ReaderAssistant — the grounded "ask about this paper" chat.
 *
 * A chat panel anchored under the reader's top-bar sparkles button. Every
 * question goes to /api/assistant with the open paper's identity, the
 * current view (solved / blank / mark scheme), the page the student is on
 * and the recent conversation; the server embeds the paper's and mark
 * scheme's extracted text into a cautious system prompt and streams the
 * answer back. The panel renders the streamed markdown, keeps the input
 * responsive (Enter sends, Shift+Enter breaks), retries failed turns and
 * aborts in-flight requests when the paper changes or the panel closes.
 *
 * Consistency: the whole visible conversation is sent each turn, so the
 * model answers in the context of what it already said. Cautiousness: the
 * footer states the grounding promise, and empty or interrupted answers
 * are surfaced as errors, never as confident text.
 */

import { useCallback, useEffect, useLayoutEffect, useRef, useState, type RefObject } from 'react'
import { Loader2, RotateCcw, Sparkles, X } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import type { Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'

interface ReaderAssistantProps {
  open: boolean
  onClose: () => void
  paper: Paper
  mode: ViewerMode
  currentPage: number
  anchorRef: RefObject<HTMLButtonElement | null>
}

interface Turn {
  role: 'user' | 'assistant'
  content: string
}

const MODE_BADGE: Record<ViewerMode, string> = {
  solved: 'Solved view',
  blank: 'Blank paper',
  ms: 'Mark scheme',
}

const SUGGESTIONS = [
  'How many marks is question 3 worth?',
  'What does the mark scheme require for full marks?',
  'Summarise the physics this paper tests.',
  'Explain the answer to the last question.',
]

export function ReaderAssistant({ open, onClose, paper, mode, currentPage, anchorRef }: ReaderAssistantProps) {
  const panelRef = useRef<HTMLDivElement>(null)
  const scrollRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  const stickRef = useRef(true)
  const [position, setPosition] = useState<{ top: number; left: number } | null>(null)
  const [turns, setTurns] = useState<Turn[]>([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastQuestion, setLastQuestion] = useState<string | null>(null)

  // Anchored placement, exactly like the search panel: right-aligned under
  // the button on desktop, a bottom sheet on phones.
  useLayoutEffect(() => {
    if (!open) return
    const placePanel = () => {
      const anchor = anchorRef.current
      const panel = panelRef.current
      if (!anchor || !panel) return
      if (window.innerWidth <= 640) {
        setPosition((current) => (current === null ? current : null))
        return
      }
      const a = anchor.getBoundingClientRect()
      const p = panel.getBoundingClientRect()
      const margin = 12
      const gap = 10
      const left = Math.max(margin, Math.min(a.right - p.width, window.innerWidth - p.width - margin))
      const below = a.bottom + gap
      const top = below + 200 <= window.innerHeight - margin ? below : Math.max(margin, a.top - p.height - gap)
      setPosition((current) =>
        current && Math.abs(current.top - top) < 0.5 && Math.abs(current.left - left) < 0.5
          ? current
          : { top, left },
      )
    }
    let frame = 0
    const schedule = () => {
      if (frame) return
      frame = requestAnimationFrame(() => {
        frame = 0
        placePanel()
      })
    }
    placePanel()
    schedule()
    window.addEventListener('resize', schedule)
    window.addEventListener('scroll', schedule, true)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', schedule)
      window.removeEventListener('scroll', schedule, true)
    }
  }, [open, anchorRef])

  // Fresh open: focus the field. Also focus after each completed answer, so
  // the conversation flows without clicking back into the box.
  useEffect(() => {
    if (!open) return
    const id = requestAnimationFrame(() => inputRef.current?.focus())
    return () => cancelAnimationFrame(id)
  }, [open])

  // Closing the panel (or the reader unmounting) must not leave a request
  // running with nowhere to write.
  useEffect(() => {
    if (open) return
    abortRef.current?.abort()
    abortRef.current = null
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
  useEffect(stickToBottom, [turns])

  const send = useCallback(async (question: string) => {
    const text = question.trim()
    if (!text || streaming) return
    setError(null)
    setLastQuestion(text)
    const history = [...turns, { role: 'user' as const, content: text }]
    setTurns(history)
    setInput('')
    stickRef.current = true
    setStreaming(true)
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
          messages: history,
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
      // Stream the plain-text deltas into a placeholder assistant turn.
      setTurns((current) => [...current, { role: 'assistant', content: '' }])
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let received = ''
      for (;;) {
        const { done, value } = await reader.read()
        if (done) break
        received += decoder.decode(value, { stream: true })
        const snapshot = received
        setTurns((current) => {
          const next = [...current]
          next[next.length - 1] = { role: 'assistant', content: snapshot }
          return next
        })
      }
      const finalText = received.trim()
      if (!finalText) throw new Error('The assistant returned an empty answer — please try again.')
    } catch (err) {
      // An abort (panel closed, paper switched) is not an error the user
      // must see; drop the half-written placeholder turn.
      if ((err as Error)?.name === 'AbortError') {
        setTurns((current) => (current[current.length - 1]?.content === '' ? current.slice(0, -1) : current))
        return
      }
      const message = err instanceof Error ? err.message : 'Something went wrong — please try again.'
      setTurns((current) => (current[current.length - 1]?.role === 'assistant' && current[current.length - 1]?.content === '' ? current.slice(0, -1) : current))
      setError(message)
    } finally {
      setStreaming(false)
      abortRef.current = null
      requestAnimationFrame(() => inputRef.current?.focus())
    }
  }, [paper.href, paper.qp, paper.ms, paper.code, paper.session, mode, currentPage, streaming, turns])

  const stop = () => {
    abortRef.current?.abort()
  }

  const clear = () => {
    abortRef.current?.abort()
    setTurns([])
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

  // Auto-grow the input up to five rows, then scroll internally.
  const growInput = (el: HTMLTextAreaElement) => {
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`
  }

  if (!open) return null

  const canSend = input.trim().length > 0 && !streaming

  return (
    <div
      ref={panelRef}
      style={position ? { top: position.top, left: position.left } : undefined}
      className="fixed z-[160] flex max-h-[min(76dvh,640px)] w-[min(92vw,440px)] flex-col overflow-hidden rounded-2xl border border-[var(--r-border-hi)] bg-[var(--r-chrome)] text-[var(--r-text)] shadow-[0_22px_64px_rgba(0,0,0,.34)] max-sm:left-2 max-sm:right-2 max-sm:top-auto max-sm:bottom-2 max-sm:w-auto"
      role="dialog"
      aria-label="Ask about this paper"
    >
      {/* header */}
      <div className="flex items-center gap-2 border-b border-[var(--r-border)] px-3 py-2">
        <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-[var(--r-accent)] text-[var(--r-accent-ink)]">
          <Sparkles size={14} aria-hidden="true" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate font-display text-[13px] font-semibold tracking-tight">Ask about this paper</p>
          <p className="truncate font-mono text-[9.5px] uppercase tracking-wide text-[var(--r-faint)]">
            {paper.code} · {paper.session} · {MODE_BADGE[mode]} · p. {currentPage}
          </p>
        </div>
        {turns.length > 0 && (
          <button
            type="button"
            onClick={clear}
            className="r-ibtn !h-7 !min-w-7 !px-1.5 font-mono text-[9.5px] uppercase tracking-wide"
            aria-label="Clear the conversation"
            title="Clear conversation"
          >
            Clear
          </button>
        )}
        <button
          type="button"
          onClick={onClose}
          className="r-ibtn !h-7 !min-w-7 !px-0.5"
          aria-label="Close the assistant"
        >
          <X size={15} />
        </button>
      </div>

      {/* conversation */}
      <div ref={scrollRef} onScroll={onScroll} className="scroll-thin min-h-[120px] flex-1 overflow-y-auto px-3 py-3">
        {turns.length === 0 && (
          <div className="flex flex-col gap-2.5">
            <div className="rounded-xl border border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-2.5 text-[12px] leading-relaxed text-[var(--r-muted)]">
              I read the text of <strong className="text-[var(--r-text)]">{paper.code} · {paper.session}</strong> and
              its official mark scheme. Ask about the questions, the answers, the mark scheme wording or the physics —
              I only answer from these documents.
            </div>
            <div className="flex flex-col gap-1.5" role="group" aria-label="Suggested questions">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => void send(s)}
                  className="rounded-lg border border-[var(--r-border)] bg-[var(--r-chrome)] px-2.5 py-1.5 text-left text-[11.5px] text-[var(--r-muted)] transition-colors hover:border-[var(--r-border-hi)] hover:bg-[var(--r-panel-hi)] hover:text-[var(--r-text)]"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}
        {turns.map((turn, i) => (
          <div key={i} className={`mb-2.5 flex ${turn.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {turn.role === 'user' ? (
              <div className="max-w-[86%] rounded-2xl rounded-br-md bg-[var(--r-accent)] px-3 py-2 text-[12.5px] leading-relaxed text-[var(--r-accent-ink)]">
                {turn.content}
              </div>
            ) : (
              <div
                className={`r-assistant__md max-w-[92%] rounded-2xl rounded-bl-md border border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-2 text-[12.5px] leading-relaxed text-[var(--r-text)] ${
                  streaming && i === turns.length - 1 ? 'r-assistant__md--live' : ''
                }`}
              >
                <ReactMarkdown
                  components={{
                    a: (props) => <a {...props} target="_blank" rel="noreferrer" />,
                  }}
                >
                  {turn.content}
                </ReactMarkdown>
              </div>
            )}
          </div>
        ))}
        {streaming && turns[turns.length - 1]?.role !== 'assistant' && (
          <div className="flex items-center gap-2 py-1 font-mono text-[10px] uppercase tracking-wide text-[var(--r-faint)]" role="status">
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            Reading the paper…
          </div>
        )}
      </div>

      {/* error row */}
      {error && (
        <div className="flex items-center gap-2 border-t border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-1.5">
          <p className="min-w-0 flex-1 truncate text-[11px] text-[var(--r-muted)]" role="alert">{error}</p>
          {lastQuestion && (
            <button
              type="button"
              onClick={() => void send(lastQuestion)}
              className="r-ibtn !h-7 !min-w-7 !px-1.5 shrink-0 font-mono text-[9.5px] uppercase tracking-wide"
              aria-label="Retry the last question"
            >
              <RotateCcw size={13} aria-hidden="true" /> Retry
            </button>
          )}
        </div>
      )}

      {/* composer */}
      <div className="border-t border-[var(--r-border)] px-2.5 pb-2 pt-2">
        <div className="flex items-end gap-1.5">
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
            className="scroll-thin min-h-[34px] max-h-[120px] min-w-0 flex-1 resize-none rounded-xl border border-[var(--r-border)] bg-[var(--r-panel)] px-2.5 py-1.5 text-[12.5px] leading-relaxed text-[var(--r-text)] placeholder-[var(--r-faint)] focus:border-[var(--r-border-hi)] focus:outline-none"
          />
          {streaming ? (
            <button
              type="button"
              onClick={stop}
              className="r-ibtn h-[34px] shrink-0 !px-2"
              aria-label="Stop the answer"
              title="Stop"
            >
              <X size={15} />
            </button>
          ) : (
            <button
              type="button"
              onClick={() => void send(input)}
              disabled={!canSend}
              className="r-ibtn h-[34px] shrink-0 !px-2"
              aria-label="Send the question"
              title="Send (Enter)"
            >
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="m5 12 14-7-7 14-2-5-5-2z" />
              </svg>
            </button>
          )}
        </div>
        <p className="mt-1.5 px-1 text-[10px] leading-snug text-[var(--r-faint)]">
          Answers come only from the text of this paper and its official mark scheme — always check the official mark
          scheme before relying on them.
        </p>
      </div>
    </div>
  )
}
