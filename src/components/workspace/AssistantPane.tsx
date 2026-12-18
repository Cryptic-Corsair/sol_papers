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
 * The surface follows the discipline of the best chat apps: almost nothing
 * on screen. A slim header — one brand mark, the model, three quiet
 * controls — the conversation, one rounded composer. Paper identity and
 * grounding live in the empty state; per-turn view/page lives in a small
 * caption under each question.
 *
 * Arrival is graceful, never sudden. Network chunks land in bursts, so they
 * are buffered and re-revealed by a requestAnimationFrame loop at a calm,
 * adaptive pace — text types in, and LaTeX is held back until its closing
 * delimiter arrives so equations and working appear complete, never half-
 * typed. A streaming frame re-renders only the tail of the newest message:
 * the answer is split at the latest safe block boundary into a stable
 * prefix (parsed once, kept by memo) and a small live tail (re-parsed each
 * frame), so typing never churns the main thread and scrolling the paper
 * stays smooth while the pane is open.
 *
 * The conversation is session-persistent (src/lib/assistant/session.ts):
 * closing the pane, switching views or swapping papers never loses a turn,
 * and reopening shows the whole history again. Each user turn remembers the
 * view and page it was asked from (caption under the bubble), so the
 * context of every past question stays available.
 */

import { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircle,
  ArrowUp,
  BookOpen,
  Check,
  ChevronDown,
  Copy,
  Cpu,
  Library,
  LoaderCircle,
  MessageSquareDashed,
  PanelRightClose,
  RotateCcw,
  Search,
  Square,
  SquarePen,
  Trash2,
  X,
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import 'katex/dist/katex.min.css'
import { UNITS, type Paper } from '@/lib/papers'
import type { ViewerMode } from './PdfViewer'
import {
  deleteConversation,
  getActiveConversation,
  getChat,
  listConversations,
  openConversation,
  serializeForApi,
  setChat,
  startNewChat,
  type ChatTurn,
  type Conversation,
} from '@/lib/assistant/session'
import { safeReveal, splitStableTail } from '@/lib/assistant/reveal'
import { normalizeMath } from '@/lib/assistant/math'
import { remarkRichText } from '@/lib/assistant/rich'
import { ASSISTANT_MODELS, getModel, type AssistantModelId } from '@/lib/assistant/models'
import {
  loadAssistantPrefs,
  saveAssistantPrefs,
  WIDTH_DEFAULT,
  WIDTH_MAX,
  WIDTH_MIN,
} from '@/lib/assistant/prefs'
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
  /** Library: open a conversation that belongs to another paper by
   *  switching the reader to it. Comes from the reader's own paper
   *  switcher, so the pane follows the paper it is reading. */
  onSwitchPaper?: (paper: Paper) => void
}

/** A compact, ownable Sol mark: three orbiting points around a cut-out core. */
function SolMark({ size = 16 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path d="M12 2.8c2.5 0 4.6 2.1 4.6 4.6S14.5 12 12 12 7.4 9.9 7.4 7.4 9.5 2.8 12 2.8Z" fill="currentColor" />
      <path d="M21.2 14.3c-1.2 2.2-4 3-6.2 1.8s-3-4-1.8-6.2 4-3 6.2-1.8 3 4 1.8 6.2Z" fill="currentColor" opacity=".78" />
      <path d="M9 21.1c-2.5 0-4.5-2-4.5-4.5S6.5 12 9 12s4.5 2 4.5 4.6S11.5 21.1 9 21.1Z" fill="currentColor" opacity=".58" />
      <circle cx="12" cy="12" r="2.35" fill="var(--r-accent-ink)" />
    </svg>
  )
}

const MODE_LABEL: Record<ViewerMode, string> = {
  solved: 'solved paper',
  blank: 'blank paper',
  ms: 'mark scheme',
}

/** Pane width, remembered between uses (see src/lib/assistant/prefs.ts).
 *  The same record now carries the chosen answering model. */

/** Paper records by solved href — the library opens cross-paper history. */
const ALL_PAPERS_BY_HREF = new Map<string, Paper>(
  UNITS.flatMap((u) => u.variants.flatMap((v) => v.papers.map((p) => [p.href, p] as const))),
)

/** Compact relative time for the library rows. */
function timeAgo(at: number): string {
  const s = Math.max(0, (Date.now() - at) / 1000)
  if (s < 45) return 'just now'
  if (s < 5400) return `${Math.max(1, Math.round(s / 60))} min ago`
  if (s < 129_600) return `${Math.round(s / 3600)} h ago`
  if (s < 604_800) return `${Math.round(s / 86_400)} d ago`
  return new Date(at).toLocaleDateString()
}

interface OnDeviceMessage {
  role: 'system' | 'user' | 'assistant'
  content: string
}

interface OnDeviceRuntime {
  initialize: (onProgress: (message: string) => void) => Promise<void>
  generate: (messages: OnDeviceMessage[]) => Promise<string>
  unload: () => Promise<void>
}

declare global {
  interface Window {
    __onDeviceRuntime?: OnDeviceRuntime
  }
}

let onDeviceRuntimePromise: Promise<OnDeviceRuntime> | null = null

function loadOnDeviceRuntime(): Promise<OnDeviceRuntime> {
  if (window.__onDeviceRuntime) return Promise.resolve(window.__onDeviceRuntime)
  if (!onDeviceRuntimePromise) {
    onDeviceRuntimePromise = new Promise((resolve, reject) => {
      const script = document.createElement('script')
      script.type = 'module'
      script.src = '/on-device-runtime.js'
      script.addEventListener('load', () => {
        const runtime = window.__onDeviceRuntime
        if (runtime) resolve(runtime)
        else {
          onDeviceRuntimePromise = null
          reject(new Error('The on-device model library did not initialise.'))
        }
      }, { once: true })
      script.addEventListener('error', () => {
        onDeviceRuntimePromise = null
        reject(new Error('Could not load the on-device model library. Check your connection and try again.'))
      }, { once: true })
      document.head.appendChild(script)
    })
  }
  return onDeviceRuntimePromise
}

function unloadOnDeviceRuntime(): void {
  const runtime = window.__onDeviceRuntime
  if (!runtime) return
  void runtime.unload().catch((error: unknown) => {
    console.warn('[assistant] Could not fully unload the on-device model', error)
  })
}

/* ------------------------------------------------------ graceful reveal --- */

/* safeReveal and splitStableTail live in src/lib/assistant/reveal.ts so
   they can be unit-tested; see that file for the full contracts. */

interface StreamState {
  /** Everything the network has delivered so far. */
  target: string
  /** How much of the target the typewriter has reached. */
  revealed: number
  /** The network side is done (success, failure or stop); the reveal drains. */
  finished: boolean
  /** Set when the network side failed; surfaced when the reveal drains. */
  error: string | null
  /** Length actually painted last, so idle frames skip re-rendering. */
  painted: number
  lastPaint: number
}

/* ------------------------------------------------- memoised message views -- */

const MarkdownBody = memo(function MarkdownBody({ content, streaming }: { content: string; streaming?: boolean }) {
  // The model sometimes reaches for LaTeX's native \[ … \] / \( … \)
  // delimiters, which remark-math cannot see (and markdown unescapes into
  // literal brackets). Normalising to dollars here means every answer —
  // fresh or restored from an older saved conversation — typesets. The
  // rich-text plugin then turns the five house tags (<mark> <given> <want>
  // <ans> <ms>) into highlighted and coloured spans the renderer shows.
  const normalized = useMemo(() => normalizeMath(content), [content])
  return (
    <div className={`r-assistant__md text-[13px] leading-[1.75] text-[var(--r-text)] ${streaming ? 'r-assistant__md--live' : ''}`}>
      <ReactMarkdown
        remarkPlugins={[remarkMath, remarkGfm, remarkRichText]}
        rehypePlugins={[[rehypeKatex, { strict: false, throwOnError: false }]]}
        components={{ a: (props) => <a {...props} target="_blank" rel="noreferrer" /> }}
      >
        {normalized}
      </ReactMarkdown>
    </div>
  )
})

/**
 * The streaming body of an answer: stable prefix + live tail. The prefix's
 * string is unchanged between frames, so its memoised MarkdownBody never
 * re-parses; the tail is a paragraph or two, so a frame costs almost
 * nothing. The seam is invisible (see splitStableTail) and the final
 * single-document render lands without a jump.
 */
const LiveMarkdown = memo(function LiveMarkdown({ text }: { text: string }) {
  // Normalise BEFORE the split: a stable/tail seam must never fall inside a
  // \[…\] span, or each half would render as broken raw text.
  const normalized = useMemo(() => normalizeMath(text), [text])
  const { stable, tail } = useMemo(() => splitStableTail(normalized), [normalized])
  return (
    <>
      {stable ? <MarkdownBody content={stable} /> : null}
      {tail ? <MarkdownBody content={tail} streaming /> : null}
    </>
  )
})

const AssistantMessage = memo(function AssistantMessage({
  content,
  animate,
  streaming,
}: {
  content: string
  animate: boolean
  streaming?: boolean
}) {
  const [copied, setCopied] = useState(false)
  // Any finished answer can be copied — the control stays visible at rest
  // (quietly) instead of appearing only on hover, so it is discoverable on
  // touch devices too.
  const canCopy = !streaming && content.length > 0
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(content)
      setCopied(true)
      setTimeout(() => setCopied(false), 1400)
    } catch {
      /* clipboard refused — no drama */
    }
  }
  return (
    <div className={`r-assistant__msg group relative mb-6 ${animate ? 'r-assistant__enter' : ''}`}>
      <div className="flex items-start gap-2.5">
        <span className="r-assistant__reply-mark mt-0.5 grid h-[22px] w-[22px] shrink-0 place-items-center rounded-[7px]" aria-hidden="true">
          <SolMark size={13} />
        </span>
        <div className="min-w-0 flex-1 pt-px">
          {streaming ? <LiveMarkdown text={content} /> : <MarkdownBody content={content} />}
        </div>
      </div>
      {canCopy && (
        <button
          type="button"
          onClick={() => void copy()}
          className="r-ibtn absolute -top-1 right-0 !h-7 !min-w-7 !px-0 text-[var(--r-faint)] opacity-0 transition-opacity group-hover:opacity-100 focus-visible:opacity-100 max-md:opacity-40"
          aria-label="Copy this answer"
          title="Copy"
        >
          {copied ? <Check size={13} aria-hidden="true" /> : <Copy size={13} aria-hidden="true" />}
        </button>
      )}
    </div>
  )
})

const UserBubble = memo(function UserBubble({ turn, animate }: { turn: ChatTurn; animate: boolean }) {
  // The context every question was asked from, as a quiet caption — the
  // conversation stays legible when the reader has moved on to other pages.
  const context = turn.mode
    ? `${MODE_LABEL[turn.mode]}${turn.page ? ` · page ${turn.page}` : ''}`
    : undefined
  return (
    <div className={`mb-4 flex flex-col items-end ${animate ? 'r-assistant__enter' : ''}`}>
      <div className="r-assistant__user-bubble max-w-[85%] whitespace-pre-wrap rounded-[18px] rounded-br-md px-3.5 py-2.5 text-[12.5px] leading-[1.65]">
        {turn.content}
      </div>
      {context && (
        <p className="mt-1 flex items-center gap-1 pr-1 text-[9.5px] uppercase tracking-wide text-[var(--r-faint)]">
          <BookOpen size={10} className="shrink-0" aria-hidden="true" />
          {context}
        </p>
      )}
    </div>
  )
})

/* ------------------------------------------------------------------ pane --- */

export function AssistantPane({ open, onClose, paper, mode, currentPage, onDragChange, onSwitchPaper }: AssistantPaneProps) {
  const isMobile = useIsMobile()
  const scrollRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  const localRunRef = useRef(0)
  const stickRef = useRef(true)
  const streamRef = useRef<StreamState | null>(null)
  const rafRef = useRef(0)
  const pendingBaseRef = useRef<ChatTurn[] | null>(null)
  const [width, setWidth] = useState<number>(() => loadAssistantPrefs().width)
  const [turns, setTurns] = useState<ChatTurn[]>(() => getChat(paper.href))
  const [live, setLive] = useState<string | null>(null)
  const [input, setInput] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [lastQuestion, setLastQuestion] = useState<string | null>(null)
  const [localBusy, setLocalBusy] = useState(false)
  const [localStatus, setLocalStatus] = useState<string | null>(null)
  const [libraryOpen, setLibraryOpen] = useState(false)
  const [libraryRows, setLibraryRows] = useState<Conversation[]>(() => listConversations())
  const [libraryQuery, setLibraryQuery] = useState('')
  // The answering model: restored from the pane's saved preferences (or the
  // registry default, Qwen 3.8 27B). Changing it never touches the
  // conversation — it only shapes the next request.
  const [modelId, setModelId] = useState<AssistantModelId>(() => loadAssistantPrefs().model)
  const [modelOpen, setModelOpen] = useState(false)
  const modelWrapRef = useRef<HTMLDivElement>(null)
  // The deployment's provider wiring, from the route's health check — so
  // the selector can label a model whose credentials are absent honestly.
  // `null` (fetch failed or pending) means "assume ready": the server
  // still validates, and a missing key surfaces in the answer's error.
  const [groqReady, setGroqReady] = useState<boolean | null>(null)
  // True when this deployment runs on the sandbox's SDK file fallback (the
  // local GLM preview): no environment credentials, the gateway picks its
  // own model. The selector then says so instead of showing provider
  // warnings that do not apply to the preview.
  const [localFallback, setLocalFallback] = useState(false)

  const changeModel = useCallback((id: AssistantModelId) => {
    setModelId(id)
    saveAssistantPrefs({ model: id })
  }, [])

  // Fetch the deployment's provider wiring once per open pane; a failure
  // simply leaves every model selectable (the server still validates).
  useEffect(() => {
    if (!open) return
    let alive = true
    fetch('/api/assistant')
      .then((r) => (r.ok ? r.json() : null))
      .then((data: { assistant?: { providers?: { groq?: boolean }; localFallback?: boolean } } | null) => {
        if (!alive) return
        if (data?.assistant) {
          setGroqReady(!!data.assistant.providers?.groq)
          setLocalFallback(!!data.assistant.localFallback)
        }
      })
      .catch(() => {
        /* health check is advisory — the selector stays fully usable */
      })
    return () => {
      alive = false
    }
  }, [open])

  // The selector is a light popover: outside clicks and Escape close it.
  useEffect(() => {
    if (!modelOpen) return
    const onDown = (e: PointerEvent) => {
      if (modelWrapRef.current && !modelWrapRef.current.contains(e.target as Node)) setModelOpen(false)
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setModelOpen(false)
    }
    window.addEventListener('pointerdown', onDown, true)
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('pointerdown', onDown, true)
      window.removeEventListener('keydown', onKey)
    }
  }, [modelOpen])

  const refreshLibrary = useCallback(() => setLibraryRows(listConversations()), [])
  // While the library panel is open, new turns reorder its rows live.
  useEffect(() => {
    if (libraryOpen) refreshLibrary()
  }, [libraryOpen, turns, refreshLibrary])

  const streaming = live !== null
  const busy = streaming || localBusy

  // Messages present when the pane opens do not play the entrance animation
  // (history should simply be there); only turns appended while it is open
  // rise in. `null` = never opened yet.
  const seenRef = useRef<number | null>(null)
  if (seenRef.current === null) seenRef.current = turns.length
  useEffect(() => {
    if (open) seenRef.current = turns.length + (live !== null ? 1 : 0)
    // Re-baseline only on open transitions; the stream's message is counted.
  }, [open])

  // A paper switch keeps the pane open (the conversation is per paper in
  // the chat library) and loads that paper's active conversation. Any
  // stream that still belongs to the previous paper is hard-cancelled
  // first: a half-landed answer must never commit into the new paper's
  // history.
  const prevHrefRef = useRef(paper.href)
  useEffect(() => {
    if (prevHrefRef.current === paper.href) return
    prevHrefRef.current = paper.href
    localRunRef.current += 1
    setLocalBusy(false)
    setLocalStatus(null)
    setLibraryOpen(false)
    setLibraryQuery('')
    unloadOnDeviceRuntime()
    cancelAnimationFrame(rafRef.current)
    rafRef.current = 0
    streamRef.current = null
    pendingBaseRef.current = null
    abortRef.current?.abort()
    abortRef.current = null
    setLive(null)
    setError(null)
    setLastQuestion(null)
    setTurns(getChat(paper.href))
  }, [paper.href])

  const commitTurns = useCallback(
    (next: ChatTurn[]) => {
      setTurns(next)
      setChat(paper.href, next, { code: paper.code, session: paper.session })
    },
    [paper.href, paper.code, paper.session],
  )
  const commitRef = useRef(commitTurns)
  commitRef.current = commitTurns

  // Fresh open: focus the field. Also focus after each completed answer so
  // the conversation flows without clicking back into the box.
  useEffect(() => {
    if (!open) return
    const id = requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }))
    return () => cancelAnimationFrame(id)
  }, [open])

  /* ---------------------------------------------- stream reveal machinery --- */

  const finalize = useCallback(() => {
    const s = streamRef.current
    streamRef.current = null
    abortRef.current = null
    setLive(null)
    if (s?.error) {
      setError(s.error)
    } else {
      const finalText = (s?.target ?? '').trim()
      if (finalText) {
        commitRef.current([...(pendingBaseRef.current ?? []), { role: 'assistant', content: finalText, at: Date.now() }])
      }
      // An empty answer with no error is a stop-before-first-byte: the
      // question stays in the history, nothing else to show.
    }
    pendingBaseRef.current = null
    requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }))
  }, [])

  // Assign via ref so the rAF loop survives re-renders without re-binding.
  const paintRef = useRef<(ts: number) => void>(null)
  useEffect(() => {
    paintRef.current = (ts: number) => {
      const s = streamRef.current
      if (!s) return
      if (ts - s.lastPaint >= 36) {
        s.lastPaint = ts
        const backlog = s.target.length - s.revealed
        if (backlog > 0) {
          // Calm typewriter pace for small backlogs, quick catch-up for
          // large ones: the answer never lags minutes behind the network.
          const step = Math.max(2, Math.ceil(backlog / 18))
          s.revealed = Math.min(s.target.length, s.revealed + step)
        }
        const text = safeReveal(s.target, s.revealed)
        if (text.length !== s.painted) {
          s.painted = text.length
          setLive(text)
        }
        // Follow the newest content while the student has not scrolled up.
        if (stickRef.current && scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight
      }
      if (s.finished && s.revealed >= s.target.length) {
        finalize()
        return
      }
      rafRef.current = requestAnimationFrame((t) => paintRef.current?.(t))
    }
    return () => cancelAnimationFrame(rafRef.current)
  }, [finalize])

  const startPump = () => {
    cancelAnimationFrame(rafRef.current)
    rafRef.current = requestAnimationFrame((t) => paintRef.current?.(t))
  }

  // Closing the pane (or the reader unmounting) hard-cancels: no request
  // running with nowhere to write, no half-landed message.
  useEffect(() => {
    if (open) return
    cancelAnimationFrame(rafRef.current)
    localRunRef.current += 1
    setLocalBusy(false)
    setLocalStatus(null)
    unloadOnDeviceRuntime()
    rafRef.current = 0
    streamRef.current = null
    pendingBaseRef.current = null
    abortRef.current?.abort()
    abortRef.current = null
    setLive(null)
  }, [open])
  useEffect(
    () => () => {
      localRunRef.current += 1
      unloadOnDeviceRuntime()
      cancelAnimationFrame(rafRef.current)
      abortRef.current?.abort()
    },
    [],
  )

  // Keep the newest content in view unless the student scrolled up to read.
  const onScroll = () => {
    const el = scrollRef.current
    if (!el) return
    stickRef.current = el.scrollHeight - el.scrollTop - el.clientHeight < 32
  }

  /* ------------------------------------------------------------ ask + stream */

  const send = useCallback(
    async (question: string, record = true) => {
      const text = question.trim()
      if (!text || streamRef.current || localBusy) return
      setError(null)
      setLastQuestion(text)

      // The history this question rides on: what is stored, plus (unless a
      // retry) the new user turn remembering where it was asked from.
      const asked: ChatTurn = { role: 'user', content: text, mode, page: currentPage, at: Date.now() }
      const base = record ? [...turns, asked] : turns
      if (record) commitTurns(base)
      setInput('')
      stickRef.current = true
      requestAnimationFrame(() => scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' }))

      pendingBaseRef.current = base
      streamRef.current = { target: '', revealed: 0, finished: false, error: null, painted: -1, lastPaint: 0 }
      setLive('')
      startPump()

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
            model: modelId,
            messages: serializeForApi(base),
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
        for (;;) {
          const { done, value } = await reader.read()
          if (done) break
          const cur = streamRef.current
          if (!cur) break
          cur.target += decoder.decode(value, { stream: true })
        }
        const cur = streamRef.current
        if (cur) cur.target += decoder.decode()
      } catch (err) {
        // A stop or a pane close is not an error to show; the reveal drains
        // what arrived. Real failures are surfaced when the stream drains.
        if ((err as Error)?.name !== 'AbortError' && streamRef.current) {
          streamRef.current.error = err instanceof Error ? err.message : 'Something went wrong — please try again.'
        }
      } finally {
        if (streamRef.current) streamRef.current.finished = true
      }
    },
    [paper.href, paper.qp, paper.ms, paper.code, paper.session, mode, currentPage, turns, commitTurns, localBusy, modelId],
  )

  const sendLocal = useCallback(
    async (question: string, record = true) => {
      const text = question.trim()
      if (!text || streaming || localBusy) return
      const runId = ++localRunRef.current
      setError(null)
      setLastQuestion(text)
      setLocalBusy(true)
      setLocalStatus('Preparing the current paper page…')

      const asked: ChatTurn = { role: 'user', content: text, mode, page: currentPage, at: Date.now() }
      const base = record ? [...turns, asked] : turns
      if (record) commitTurns(base)
      setInput('')
      stickRef.current = true
      requestAnimationFrame(() => scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' }))

      try {
        const response = await fetch('/api/assistant', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            localOnly: true,
            href: paper.href,
            qpHref: paper.qp ?? null,
            msHref: paper.ms ?? null,
            code: paper.code,
            session: paper.session,
            mode,
            currentPage,
            messages: [{ role: 'user', content: text }],
          }),
        })
        const data = (await response.json()) as { ok?: boolean; error?: string; system?: string }
        if (localRunRef.current !== runId) return
        if (!response.ok || !data.system) {
          throw new Error(data.error || 'Could not prepare the current paper page.')
        }

        setLocalStatus('Loading the on-device model…')
        const runtime = await loadOnDeviceRuntime()
        // The pane may have closed while its runtime script was loading.
        if (localRunRef.current !== runId) return

        await runtime.initialize((message) => {
          if (localRunRef.current === runId) {
            setLocalStatus(message || 'Downloading model files…')
          }
        })
        if (localRunRef.current !== runId) {
          // Covers the race where the pane closes during model initialisation.
          await runtime.unload()
          return
        }

        setLocalStatus('Generating on this device…')
        const recentMessages: OnDeviceMessage[] = base.slice(-4).map((turn) => ({
          role: turn.role,
          content: turn.content.slice(0, 1_000),
        }))
        const answer = await runtime.generate([
          { role: 'system', content: data.system },
          ...recentMessages,
        ])
        if (localRunRef.current !== runId) return
        if (!answer.trim()) throw new Error('The on-device model returned an empty answer.')

        pendingBaseRef.current = base
        streamRef.current = {
          target: answer,
          revealed: 0,
          finished: true,
          error: null,
          painted: -1,
          lastPaint: 0,
        }
        setLive('')
        startPump()
      } catch (err) {
        if (localRunRef.current === runId) {
          setError(err instanceof Error ? err.message : 'The on-device model could not start.')
        }
      } finally {
        if (localRunRef.current === runId) {
          setLocalBusy(false)
          setLocalStatus(null)
        }
      }
    },
    [paper.href, paper.qp, paper.ms, paper.code, paper.session, mode, currentPage, turns, commitTurns, streaming, localBusy],
  )

  const stop = () => {
    // The fetch loop unwinds with AbortError; the reveal drains the text
    // that already arrived and lands it as a (partial) answer.
    abortRef.current?.abort()
  }

  // "New conversation": the current one is archived in the library — never
  // destroyed — and the pane starts fresh.
  const clear = () => {
    cancelAnimationFrame(rafRef.current)
    localRunRef.current += 1
    setLocalBusy(false)
    setLocalStatus(null)
    streamRef.current = null
    pendingBaseRef.current = null
    abortRef.current?.abort()
    abortRef.current = null
    startNewChat(paper.href, { code: paper.code, session: paper.session })
    setTurns([])
    setLive(null)
    setError(null)
    setLastQuestion(null)
    refreshLibrary()
    requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }))
  }

  // Open a conversation from the library. Same paper: swap it in. Another
  // paper: point that paper's pane at the conversation and switch the
  // reader — the pane follows the paper it is reading, and picks the
  // conversation up from the library once it arrives.
  const openFromLibrary = (convo: Conversation) => {
    if (convo.paperHref === paper.href) {
      openConversation(paper.href, convo.id)
      setTurns(getChat(paper.href))
      setLibraryOpen(false)
      requestAnimationFrame(() => inputRef.current?.focus({ preventScroll: true }))
      return
    }
    openConversation(convo.paperHref, convo.id)
    const target = ALL_PAPERS_BY_HREF.get(convo.paperHref)
    setLibraryOpen(false)
    if (target) onSwitchPaper?.(target)
  }

  const removeFromLibrary = (convo: Conversation) => {
    deleteConversation(convo.id)
    if (convo.paperHref === paper.href) {
      setTurns(getChat(paper.href))
      setLive(null)
      setError(null)
      setLastQuestion(null)
    }
    refreshLibrary()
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
      document.documentElement.classList.remove('r-assistant--resizing')
      onDragChangeRef.current?.(false)
      setWidth((w) => {
        saveAssistantPrefs({ width: w })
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
      document.documentElement.classList.add('r-assistant--resizing')
      onDragChangeRef.current?.(true)
      e.preventDefault()
    }
    const reset = () => {
      setWidth(WIDTH_DEFAULT)
      saveAssistantPrefs({ width: WIDTH_DEFAULT })
    }
    el.addEventListener('pointerdown', onDown)
    el.addEventListener('dblclick', reset)
    return () => {
      el.removeEventListener('pointerdown', onDown)
      el.removeEventListener('dblclick', reset)
      window.removeEventListener('pointermove', onMove, true)
      window.removeEventListener('pointerup', onUp, true)
      window.removeEventListener('pointercancel', onUp, true)
      document.documentElement.classList.remove('r-assistant--resizing')
      if (dragRef.current) {
        dragRef.current = null
        onDragChangeRef.current?.(false)
      }
    }
    // Re-bind whenever the pane opens (the divider only exists then).
  }, [open])

  if (!open) return null

  const canSend = input.trim().length > 0 && !busy
  const messages: ChatTurn[] = live === null ? turns : [...turns, { role: 'assistant', content: live, at: 0 }]
  const seen = seenRef.current

  const activeConvoId = getActiveConversation(paper.href)?.id ?? null

  // The library's rows, filtered by the search query (paper code, session,
  // title — the three things a student remembers about a conversation).
  const query = libraryQuery.trim().toLowerCase()
  const visibleRows = query
    ? libraryRows.filter(
        (c) =>
          c.title.toLowerCase().includes(query) ||
          c.code.toLowerCase().includes(query) ||
          c.session.toLowerCase().includes(query),
      )
    : libraryRows

  const body = (
    <>
      {/* header — one quiet row: the assistant's brand mark, the model
          selector, then the library (the chat history), new-conversation
          and close. No name — the pane IS the reader's assistant. */}
      <div className="r-assistant__header flex h-[58px] shrink-0 items-center gap-2 px-3 sm:px-4">
        <span className="r-assistant__header-mark grid h-[32px] w-[32px] shrink-0 place-items-center rounded-[11px]" aria-hidden="true">
          <SolMark size={17} />
        </span>
        <span className="r-assistant__wordmark mr-1 hidden shrink-0 sm:inline">Sol<span>STUDY</span></span>
        <div ref={modelWrapRef} className="relative min-w-0 shrink">
          <button
            type="button"
            onClick={() => setModelOpen((v) => !v)}
            aria-haspopup="listbox"
            aria-expanded={modelOpen}
            className="r-assistant__model-trigger flex !h-8 !max-w-[176px] items-center gap-1.5"
            aria-label="Choose the answering model"
            title="Answering model"
          >
            <span className="r-assistant__dot shrink-0" aria-hidden="true" />
            <span className="min-w-0 truncate">{getModel(modelId).label}</span>
            <ChevronDown size={12} className={`shrink-0 opacity-60 transition-transform ${modelOpen ? 'rotate-180' : ''}`} aria-hidden="true" />
          </button>
          {modelOpen && (
            <div
              role="listbox"
              aria-label="Answering model"
              className="r-assistant__model-popover absolute left-0 top-[calc(100%+8px)] z-40 w-[284px] overflow-hidden rounded-2xl border border-[var(--r-border-hi)] shadow-[0_18px_50px_rgba(0,0,0,.24),0_2px_8px_rgba(0,0,0,.1)]"
            >
              <p className="border-b border-[var(--r-border)] px-3.5 pb-2.5 pt-3 text-[10px] font-bold uppercase tracking-[0.08em] text-[var(--r-faint)]">
                Answering model
              </p>
              <div className="flex flex-col p-1.5">
                {ASSISTANT_MODELS.map((m) => {
                  const active = m.id === modelId
                  const configured = groqReady === null || groqReady || localFallback
                  return (
                    <button
                      key={m.id}
                      type="button"
                      role="option"
                      aria-selected={active}
                      onClick={() => {
                        changeModel(m.id)
                        setModelOpen(false)
                      }}
                      className={`group/model flex w-full flex-col gap-1 rounded-xl px-2.5 py-2.5 text-left transition-colors ${
                        active ? 'bg-[var(--r-panel-hi)]' : 'hover:bg-[var(--r-panel-hi)]'
                      }`}
                    >
                      <span className="flex min-w-0 items-center gap-1.5">
                        <span
                          className={`min-w-0 flex-1 truncate text-[12.5px] font-semibold tracking-tight ${
                            active ? 'text-[var(--r-accent)]' : 'text-[var(--r-text)]'
                          }`}
                        >
                          {m.label}
                        </span>
                        {m.default && (
                          <span className="shrink-0 rounded-full bg-[color-mix(in_srgb,var(--r-accent)_16%,transparent)] px-1.5 py-px text-[8.5px] font-bold uppercase tracking-[0.06em] text-[var(--r-accent)]">
                            default
                          </span>
                        )}
                        <span className="shrink-0 rounded-full border border-[var(--r-border)] px-1.5 py-px text-[8.5px] font-semibold uppercase tracking-[0.06em] text-[var(--r-faint)]">
                          {m.providerLabel}
                        </span>
                        {active && <Check size={13} className="shrink-0 text-[var(--r-accent)]" aria-hidden="true" />}
                      </span>
                      <span className="text-[10.5px] leading-snug text-[var(--r-muted)]">{m.description}</span>
                      {!configured && (
                        <span className="text-[9.5px] leading-snug text-[var(--r-faint)]">
                          Needs the Groq credentials (ZAI_API_KEY) on this deployment — errors until they are set
                        </span>
                      )}
                    </button>
                  )
                })}
              </div>
              <p className="border-t border-[var(--r-border)] px-3.5 py-2.5 text-[9.5px] leading-snug text-[var(--r-faint)]">
                {localFallback
                  ? 'Local preview — the sandbox’s GLM gateway answers; your model choice applies on the deployment.'
                  : 'Your choice is remembered and stays put — a failing model is never swapped silently.'}
              </p>
            </div>
          )}
        </div>
        <div className="min-w-0 flex-1" aria-hidden="true" />
        <button
          type="button"
          onClick={() => {
            setLibraryOpen((v) => !v)
            refreshLibrary()
          }}
          className="r-assistant__header-action shrink-0"
          aria-label="Open the chat history library"
          aria-pressed={libraryOpen}
          title="Chat history"
        >
          <Library size={16} aria-hidden="true" />
        </button>
        {turns.length > 0 && (
          <button
            type="button"
            onClick={clear}
            className="r-assistant__header-action shrink-0"
            aria-label="Start a new conversation"
            title="New conversation — the current one stays in the library"
          >
            <SquarePen size={15} aria-hidden="true" />
          </button>
        )}
        <button
          type="button"
          onClick={onClose}
          className="r-assistant__header-action shrink-0"
          aria-label="Close the assistant pane"
          title="Close"
        >
          {isMobile ? <X size={16} aria-hidden="true" /> : <PanelRightClose size={16} aria-hidden="true" />}
        </button>
      </div>

      {/* conversation */}
      <div ref={scrollRef} onScroll={onScroll} className="r-assistant__conversation scroll-thin min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 py-5 sm:px-5">
        {messages.length === 0 ? (
          <div className="r-assistant__empty flex min-h-full flex-col items-center justify-center gap-5 px-3 py-8 text-center">
            <span className="r-assistant__empty-mark grid h-[42px] w-[42px] place-items-center rounded-[13px]" aria-hidden="true">
              <SolMark size={22} />
            </span>
            <div className="r-assistant__empty-copy space-y-2">
              <p className="r-assistant__eyebrow">CURRENT PAPER · {paper.code}</p>
              <p className="r-assistant__empty-title">What would you like to work through?</p>
              <p className="mx-auto max-w-[270px] text-[12px] leading-[1.75] text-[var(--r-muted)]">
                Ask about the question, unpack the official mark scheme or clarify the physics behind a step.
              </p>
            </div>
            <div className="r-assistant__suggestions">
              <p className="r-assistant__suggestions-label">TRY ASKING</p>
              <div className="flex flex-wrap justify-center gap-2">
                {[
                  'Explain this page step by step',
                  'How does the mark scheme award marks?',
                  'Which physics concept should I revise here?',
                ].map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    className="r-assistant__suggestion"
                    onClick={() => {
                      setInput(prompt)
                      requestAnimationFrame(() => {
                        const field = inputRef.current
                        if (!field) return
                        field.style.height = 'auto'
                        field.style.height = `${Math.min(field.scrollHeight, 148)}px`
                        field.focus({ preventScroll: true })
                      })
                    }}
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          messages.map((turn, i) =>
            turn.role === 'user' ? (
              <UserBubble key={i} turn={turn} animate={seen !== null && i >= seen} />
            ) : (
              <AssistantMessage
                key={i}
                content={turn.content}
                animate={seen !== null && i >= seen}
                streaming={live !== null && i === messages.length - 1}
              />
            ),
          )
        )}

        {(live === '' || localBusy) && (
          <div className="flex items-center gap-2 py-1.5" role="status" aria-label="The assistant is thinking">
            <div className="r-assistant__dots flex items-center gap-1.5" aria-hidden="true">
              <span />
              <span />
              <span />
            </div>
            <span className="r-assistant__shimmer text-[11px] font-semibold">Thinking</span>
          </div>
        )}
        {localStatus && (
          <p className="flex items-center gap-1.5 pb-2 text-[10.5px] leading-relaxed text-[var(--r-faint)]" role="status">
            <LoaderCircle size={11} className="shrink-0 animate-spin" aria-hidden="true" />
            <span className="min-w-0">{localStatus}</span>
          </p>
        )}
      </div>

      {/* composer — one rounded field, send inside */}
      <div className="shrink-0 border-t border-[var(--r-border)] bg-[var(--r-chrome)] px-3 pb-2.5 pt-3 sm:px-4">
        {error && (
          <div className="mb-2 flex items-start gap-2 rounded-xl border border-[var(--r-border)] bg-[var(--r-panel)] px-3 py-2.5">
            <AlertCircle size={14} className="mt-px shrink-0 text-[var(--r-accent)]" aria-hidden="true" />
            <p className="min-w-0 flex-1 text-[11.5px] leading-snug text-[var(--r-muted)]" role="alert">
              {error}
            </p>
            {lastQuestion && (
              <span className="flex shrink-0 items-center gap-1">
                <button
                  type="button"
                  onClick={() => void send(lastQuestion, false)}
                  className="r-ibtn !h-7 shrink-0 !px-2 text-[10px] font-semibold"
                  aria-label="Retry the last question"
                  title="Retry"
                >
                  <RotateCcw size={12} aria-hidden="true" /> Retry
                </button>
                <button
                  type="button"
                  onClick={() => setModelOpen(true)}
                  className="r-ibtn !h-7 shrink-0 !px-2 text-[10px] font-semibold"
                  aria-label="Switch the answering model"
                  title="Pick another model in the selector"
                >
                  <Cpu size={12} aria-hidden="true" /> Model
                </button>
                <button
                  type="button"
                  onClick={() => void sendLocal(lastQuestion, false)}
                  disabled={localBusy}
                  className="r-ibtn !h-7 shrink-0 !px-2 text-[10px] font-semibold"
                  aria-label="Try the on-device model"
                  title="Requires WebGPU and about 1.4 GB of available GPU memory. The model unloads when the assistant pane closes; downloaded files stay cached."
                >
                  On-device
                </button>
              </span>
            )}
          </div>
        )}
        <p className="r-assistant__context-line">
          <span className="r-assistant__context-dot" aria-hidden="true" />
          <span>{paper.code} <span aria-hidden="true">·</span> {MODE_LABEL[mode]} <span aria-hidden="true">·</span> page {currentPage}</span>
        </p>
        <div className="r-assistant__composer">
          <textarea
            ref={inputRef}
            value={input}
            rows={1}
            onChange={(e) => {
              setInput(e.target.value)
              growInput(e.target)
            }}
            onKeyDown={onKeyDown}
            placeholder={busy ? 'The assistant is working…' : 'Ask about this paper…'}
            aria-label="Your question about this paper"
            className="scroll-thin min-h-[30px] max-h-[148px] min-w-0 flex-1 resize-none bg-transparent px-1 py-1.5 text-[12.5px] leading-relaxed text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
          />
          {streaming ? (
            <button
              type="button"
              onClick={stop}
              className="r-ibtn mb-0.5 grid !h-[34px] !w-[34px] shrink-0 place-items-center !min-w-[34px] !px-0"
              aria-label="Stop the answer"
              title="Stop"
            >
              <Square size={10} fill="currentColor" strokeWidth={0} aria-hidden="true" />
            </button>
          ) : (
            <button
              type="button"
              onClick={() => void send(input)}
              disabled={!canSend}
              className="r-assistant__send"
              aria-label="Send the question"
              title="Send (Enter)"
            >
              <ArrowUp size={15} strokeWidth={2.4} aria-hidden="true" />
            </button>
          )}
        </div>
        <p className="hidden select-none pt-1.5 text-center text-[9px] tracking-wide text-[var(--r-faint)] sm:block">
          Enter to send · Shift + Enter for a new line
        </p>
      </div>

      {/* the library — the chat history. A quiet overlay over the pane:
          every saved conversation, any paper, newest first, searchable.
          Opening one either swaps it into this pane or switches the reader
          to its paper; deleting removes it for good. */}
      {libraryOpen && (
        <div className="absolute inset-0 z-30 flex flex-col bg-[var(--r-chrome)] text-[var(--r-text)]" role="dialog" aria-label="Chat history">
          <div className="flex h-[52px] shrink-0 items-center gap-2 border-b border-[var(--r-border)] bg-[var(--r-chrome)] px-3 sm:px-4">
            <span
              className="grid h-[26px] w-[26px] shrink-0 place-items-center rounded-[9px] bg-[color-mix(in_srgb,var(--r-accent)_14%,transparent)] text-[var(--r-accent)]"
              aria-hidden="true"
            >
              <Library size={14} />
            </span>
            <p className="min-w-0 flex-1 truncate font-display text-[13px] font-bold tracking-tight">Chat history</p>
            {libraryRows.length > 0 && (
              <span className="shrink-0 rounded-full border border-[var(--r-border)] px-2 py-0.5 text-[10px] font-semibold tabular-nums text-[var(--r-faint)]">
                {libraryRows.length}
              </span>
            )}
            <button
              type="button"
              onClick={() => setLibraryOpen(false)}
              className="r-assistant__header-action shrink-0"
              aria-label="Close the chat history"
              title="Close"
            >
              <X size={16} aria-hidden="true" />
            </button>
          </div>
          {libraryRows.length > 0 && (
            <div className="px-3 pt-3 sm:px-4">
              <div className="flex items-center gap-2 rounded-xl border border-[var(--r-border)] bg-[var(--r-panel)] px-2.5 py-1.5 transition-colors focus-within:border-[color-mix(in_srgb,var(--r-accent)_52%,var(--r-border))]">
                <Search size={13} className="shrink-0 text-[var(--r-faint)]" aria-hidden="true" />
                <input
                  type="text"
                  value={libraryQuery}
                  onChange={(e) => setLibraryQuery(e.target.value)}
                  placeholder="Search by paper, session or title…"
                  aria-label="Search the chat history"
                  className="min-w-0 flex-1 bg-transparent text-[11.5px] text-[var(--r-text)] placeholder-[var(--r-faint)] focus:outline-none"
                />
                {libraryQuery && (
                  <button
                    type="button"
                    onClick={() => setLibraryQuery('')}
                    className="r-ibtn !h-5 !min-w-5 !px-0 shrink-0"
                    aria-label="Clear the search"
                  >
                    <X size={11} aria-hidden="true" />
                  </button>
                )}
              </div>
            </div>
          )}
          <div className="scroll-thin min-h-0 flex-1 overflow-y-auto overscroll-contain px-3 py-3 sm:px-4">
            {libraryRows.length === 0 ? (
              <div className="flex min-h-full flex-col items-center justify-center gap-3 px-2 text-center">
                <span className="grid h-10 w-10 place-items-center rounded-2xl border border-dashed border-[var(--r-border-hi)] text-[var(--r-faint)]">
                  <MessageSquareDashed size={16} aria-hidden="true" />
                </span>
                <p className="max-w-[220px] text-[11.5px] leading-relaxed text-[var(--r-faint)]">
                  No saved conversations yet — ask something about a paper and it will be kept here.
                </p>
              </div>
            ) : visibleRows.length === 0 ? (
              <div className="flex min-h-full flex-col items-center justify-center gap-3 px-2 text-center">
                <span className="grid h-10 w-10 place-items-center rounded-2xl border border-dashed border-[var(--r-border-hi)] text-[var(--r-faint)]">
                  <Search size={15} aria-hidden="true" />
                </span>
                <p className="text-[11.5px] leading-relaxed text-[var(--r-faint)]">
                  Nothing matches “{libraryQuery.trim()}”.
                </p>
              </div>
            ) : (
              <ul className="flex flex-col gap-1.5 pt-0.5">
                {visibleRows.map((convo) => {
                  const isHere = convo.paperHref === paper.href
                  const isActive = isHere && convo.id === activeConvoId
                  return (
                    <li key={convo.id} className="group flex items-stretch gap-1.5">
                      <button
                        type="button"
                        onClick={() => openFromLibrary(convo)}
                        className={`min-w-0 flex-1 rounded-xl border px-3 py-2.5 text-left transition-all ${
                          isActive
                            ? 'border-[var(--r-accent)] bg-[var(--r-panel-hi)] shadow-[0_0_0_1px_var(--r-accent)]'
                            : 'border-[var(--r-border)] bg-[var(--r-panel)] hover:border-[var(--r-border-hi)] hover:bg-[var(--r-panel-hi)]'
                        }`}
                        aria-current={isActive ? 'true' : undefined}
                      >
                        <p className="flex items-center gap-1.5 text-[9.5px] font-bold uppercase tracking-[0.06em] text-[var(--r-faint)]">
                          <span
                            className={`rounded-md border px-1.5 py-px ${
                              isActive
                                ? 'border-[color-mix(in_srgb,var(--r-accent)_40%,transparent)] text-[var(--r-accent)]'
                                : 'border-[var(--r-border)]'
                            }`}
                          >
                            {convo.code}
                          </span>
                          <span className="min-w-0 truncate normal-case tracking-normal">
                            {convo.session}
                            {isHere ? <> · <span className="font-semibold text-[var(--r-accent)]">open paper</span></> : null}
                          </span>
                        </p>
                        <p className="mt-1.5 truncate text-[12.5px] font-semibold text-[var(--r-text)]">{convo.title}</p>
                        <p className="mt-0.5 text-[10px] text-[var(--r-faint)]">
                          {convo.turns.length} message{convo.turns.length === 1 ? '' : 's'} · {timeAgo(convo.updatedAt)}
                        </p>
                      </button>
                      <button
                        type="button"
                        onClick={() => removeFromLibrary(convo)}
                        className="r-ibtn !h-9 !w-9 !min-w-9 !px-0 shrink-0 self-center text-[var(--r-faint)] opacity-40 transition-opacity hover:!text-[var(--r-text)] hover:opacity-100 max-md:opacity-70"
                        aria-label={`Delete “${convo.title}”`}
                        title="Delete this conversation"
                      >
                        <Trash2 size={14} aria-hidden="true" />
                      </button>
                    </li>
                  )
                })}
              </ul>
            )}
          </div>
        </div>
      )}
    </>
  )

  // Phones get a bottom sheet: the dual-pane drag belongs to screens that
  // can actually hold two panes.
  if (isMobile) {
    return (
      <div
        className="fixed inset-x-0 bottom-0 z-[160] flex h-[78dvh] flex-col overflow-hidden rounded-t-[20px] border-t border-[var(--r-border-hi)] bg-[var(--r-chrome)] pb-[env(safe-area-inset-bottom)] text-[var(--r-text)] shadow-[0_-18px_48px_rgba(0,0,0,.28)]"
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
        className="relative flex min-h-0 min-w-0 shrink-0 flex-col overflow-hidden border-l border-[var(--r-border)] bg-[var(--r-chrome)] text-[var(--r-text)]"
        role="complementary"
        aria-label="Ask about this paper"
      >
        {body}
      </div>
    </>
  )
}
