/*
 * The assistant's chat library — the persistent conversation history.
 *
 * Conversations used to live one-per-paper in sessionStorage, which died
 * with the tab and was wiped by "new conversation". Now they live in
 * localStorage as a library: every paper can hold many conversations, each
 * keeps its own turns, and the reader's library icon (the button where the
 * pane's name used to be) browses them all — open an old one, continue it,
 * delete it. The active conversation for a paper is simply the one the pane
 * shows; starting a new one archives the old, it never destroys it.
 *
 * The store lives at module scope (it survives reader remounts, which are
 * keyed by paper) and mirrors into localStorage, which survives reloads
 * and closed tabs. The old sessionStorage shape ("paper → turns") is
 * migrated once on first load, so an existing tab's history moves into
 * the library instead of evaporating. Plain strings only; the store never
 * touches the network — sending a question still goes through the route's
 * own caps (see serializeForApi).
 */

import type { AssistantMode } from './context'
import { UNITS, type Paper } from '@/lib/papers'

export interface ChatTurn {
  role: 'user' | 'assistant'
  content: string
  /** The view the student had open when the turn happened (user turns). */
  mode?: AssistantMode
  /** The page the student was on when the turn happened (user turns). */
  page?: number
  at: number
}

/** One saved conversation, addressable by id from the library. */
export interface Conversation {
  id: string
  /** The paper this conversation belongs to (its solved href). */
  paperHref: string
  /** Paper identity for the library list ('WPH01/01' · 'June 2019'). */
  code: string
  session: string
  /** The first user question, truncated — the list's readable label. */
  title: string
  turns: ChatTurn[]
  createdAt: number
  updatedAt: number
}

/** localStorage key. 'sp-' matches the reader's other prefixes. */
const STORE_KEY = 'sp-assistant-library'
/** The old per-paper sessionStorage store, migrated once then removed. */
const LEGACY_KEY = 'sp-assistant-chats'

/** Turn caps mirroring the route's, so the store can never grow unbounded. */
const MAX_TURNS_PER_CONVO = 80
const MAX_TURN_CHARS = 5000
/** How many conversations the library keeps before the oldest are dropped. */
const MAX_CONVOS = 60
/** Hard byte ceiling for the persisted JSON (localStorage is ~5MB). */
const MAX_STORE_BYTES = 3_000_000
const TITLE_CHARS = 64

/** Paper identity by solved href — labels conversations in the library. */
const PAPERS_BY_HREF = new Map<string, Paper>(
  UNITS.flatMap((u) => u.variants.flatMap((v) => v.papers.map((p) => [p.href, p] as const))),
)

let loaded = false
const convos = new Map<string, Conversation>()
/** paper href → the conversation the pane shows for that paper. */
const active = new Map<string, string>()
let saveTimer: ReturnType<typeof setTimeout> | null = null

function newId(): string {
  try {
    return typeof crypto !== 'undefined' && crypto.randomUUID
      ? crypto.randomUUID()
      : `c${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`
  } catch {
    return `c${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`
  }
}

function sanitize(turns: ChatTurn[]): ChatTurn[] {
  const out: ChatTurn[] = []
  for (const t of turns) {
    if (!t || (t.role !== 'user' && t.role !== 'assistant')) continue
    if (typeof t.content !== 'string' || t.content.length === 0) continue
    out.push({
      role: t.role,
      content: t.content.slice(0, MAX_TURN_CHARS),
      mode: t.mode === 'solved' || t.mode === 'blank' || t.mode === 'ms' ? t.mode : undefined,
      page: typeof t.page === 'number' && t.page >= 1 && t.page <= 500 ? t.page : undefined,
      at: typeof t.at === 'number' ? t.at : Date.now(),
    })
    if (out.length >= MAX_TURNS_PER_CONVO) break
  }
  return out
}

/** The library label: the first user question, tidied and truncated. */
function titleFromTurns(turns: ChatTurn[]): string {
  const first = turns.find((t) => t.role === 'user' && t.content.trim())
  if (!first) return 'Conversation'
  const flat = first.content
    .replace(/[*_`#>]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
  return flat.length > TITLE_CHARS ? `${flat.slice(0, TITLE_CHARS).trimEnd()}…` : flat || 'Conversation'
}

function paperLabel(paperHref: string, fallback: { code?: string; session?: string } | undefined): { code: string; session: string } {
  const known = PAPERS_BY_HREF.get(paperHref)
  if (known) return { code: known.code, session: known.session }
  return {
    code: fallback?.code?.slice(0, 40) || 'Paper',
    session: fallback?.session?.slice(0, 40) || '',
  }
}

function makeConversation(paperHref: string, turns: ChatTurn[], fallback?: { code?: string; session?: string }): Conversation {
  const { code, session } = paperLabel(paperHref, fallback)
  const clean = sanitize(turns)
  const now = Date.now()
  return {
    id: newId(),
    paperHref,
    code,
    session,
    title: titleFromTurns(clean),
    turns: clean,
    createdAt: clean[0]?.at ?? now,
    updatedAt: clean.at(-1)?.at ?? now,
  }
}

/** Parse the persisted shape defensively; a corrupt store starts fresh. */
function parseStore(raw: string): { convos: Conversation[]; active: Record<string, string> } | null {
  try {
    const data = JSON.parse(raw) as {
      version?: number
      convos?: unknown
      active?: Record<string, unknown>
    }
    if (!data || typeof data !== 'object' || data.version !== 2) return null
    const list: Conversation[] = []
    if (Array.isArray(data.convos)) {
      for (const c of data.convos) {
        const convo = c as Partial<Conversation>
        if (!convo || typeof convo.id !== 'string' || typeof convo.paperHref !== 'string') continue
        if (!Array.isArray(convo.turns)) continue
        list.push({
          id: convo.id,
          paperHref: convo.paperHref.slice(0, 200),
          code: typeof convo.code === 'string' ? convo.code : 'Paper',
          session: typeof convo.session === 'string' ? convo.session : '',
          title: typeof convo.title === 'string' && convo.title ? convo.title.slice(0, 120) : titleFromTurns(sanitize(convo.turns as ChatTurn[])),
          turns: sanitize(convo.turns as ChatTurn[]),
          createdAt: typeof convo.createdAt === 'number' ? convo.createdAt : Date.now(),
          updatedAt: typeof convo.updatedAt === 'number' ? convo.updatedAt : Date.now(),
        })
      }
    }
    const activeMap: Record<string, string> = {}
    if (data.active && typeof data.active === 'object') {
      for (const [href, id] of Object.entries(data.active)) {
        if (typeof href === 'string' && typeof id === 'string' && list.some((c) => c.id === id)) {
          activeMap[href.slice(0, 200)] = id
        }
      }
    }
    return { convos: list, active: activeMap }
  } catch {
    return null
  }
}

/**
 * Load once per process: the library from localStorage, then the legacy
 * sessionStorage per-paper store — each legacy conversation is imported as
 * a library conversation for its paper (and made active), and the legacy
 * key is removed. Without a window (tests, SSR) the store stays in-memory.
 */
function loadOnce(): void {
  if (loaded || typeof window === 'undefined') {
    loaded = true
    return
  }
  loaded = true
  try {
    const raw = window.localStorage.getItem(STORE_KEY)
    if (raw) {
      const parsed = parseStore(raw)
      if (parsed) {
        for (const c of parsed.convos) convos.set(c.id, c)
        for (const [href, id] of Object.entries(parsed.active)) active.set(href, id)
      }
    }
  } catch {
    /* a corrupt or blocked store starts fresh — history is best-effort */
  }
  // The old tab-scoped store: one conversation per paper, migrated in.
  try {
    const legacyRaw = window.sessionStorage.getItem(LEGACY_KEY)
    if (legacyRaw) {
      const legacy = JSON.parse(legacyRaw) as Record<string, ChatTurn[]>
      if (legacy && typeof legacy === 'object') {
        let migrated = false
        for (const [href, turns] of Object.entries(legacy)) {
          if (typeof href !== 'string' || href.length > 200 || !Array.isArray(turns)) continue
          if (sanitize(turns).length === 0) continue
          // Only import when this paper has nothing yet — never overwrite
          // library history with an older tab's partial copy.
          const existing = [...convos.values()].some((c) => c.paperHref === href)
          if (existing) continue
          const convo = makeConversation(href, turns)
          convos.set(convo.id, convo)
          active.set(href, convo.id)
          migrated = true
        }
        if (migrated) persist()
      }
      window.sessionStorage.removeItem(LEGACY_KEY)
    }
  } catch {
    /* legacy migration is best-effort by design */
  }
}

function persist(): void {
  if (typeof window === 'undefined') return
  if (saveTimer) clearTimeout(saveTimer)
  saveTimer = setTimeout(() => {
    saveTimer = null
    try {
      // Drop the least recently updated conversations when the caps are
      // exceeded, so a long-lived library cannot grow without bound.
      let list = [...convos.values()].sort((a, b) => a.updatedAt - b.updatedAt)
      if (list.length > MAX_CONVOS) {
        for (const c of list.slice(0, list.length - MAX_CONVOS)) convos.delete(c.id)
        list = list.slice(list.length - MAX_CONVOS)
      }
      const activeMap: Record<string, string> = {}
      for (const [href, id] of active) if (convos.has(id)) activeMap[href] = id
      const payload = JSON.stringify({ version: 2, convos: list, active: activeMap })
      // A quota-pinched store drops the oldest conversations until it fits.
      let body = payload
      while (body.length > MAX_STORE_BYTES && convos.size > 1) {
        const oldest = [...convos.values()].sort((a, b) => a.updatedAt - b.updatedAt)[0]
        convos.delete(oldest.id)
        for (const [href, id] of [...active]) if (id === oldest.id) active.delete(href)
        body = JSON.stringify({
          version: 2,
          convos: [...convos.values()].sort((a, b) => a.updatedAt - b.updatedAt),
          active: Object.fromEntries([...active].filter(([, id]) => convos.has(id))),
        })
      }
      window.localStorage.setItem(STORE_KEY, body)
    } catch {
      /* quota or privacy mode — the in-memory store still serves this session */
    }
  }, 250)
}

/* ------------------------------------------------------------- public API -- */

/** The active conversation's turns for a paper. Empty array when none. */
export function getChat(paperHref: string): ChatTurn[] {
  loadOnce()
  const id = active.get(paperHref)
  const convo = id ? convos.get(id) : undefined
  return convo ? convo.turns : []
}

/** The active conversation record itself, when one exists with content. */
export function getActiveConversation(paperHref: string): Conversation | null {
  loadOnce()
  const id = active.get(paperHref)
  const convo = id ? convos.get(id) : undefined
  return convo ?? null
}

/**
 * Store (and persist) a paper's active conversation. Creates it on first
 * write; the paper label may be passed by the caller and is otherwise
 * resolved from the frozen paper catalogue by href.
 */
export function setChat(paperHref: string, turns: ChatTurn[], label?: { code?: string; session?: string }): void {
  loadOnce()
  let convo = active.get(paperHref) ? convos.get(active.get(paperHref)!) : undefined
  if (!convo) {
    convo = makeConversation(paperHref, turns, label)
    convos.set(convo.id, convo)
    active.set(paperHref, convo.id)
    persist()
    return
  }
  convo.turns = sanitize(turns)
  convo.title = titleFromTurns(convo.turns)
  convo.updatedAt = Date.now()
  persist()
}

/**
 * Start a fresh conversation for a paper. The current one is archived in
 * the library — never destroyed — and the pane's next write lands in the
 * new conversation.
 */
export function startNewChat(paperHref: string, label?: { code?: string; session?: string }): void {
  loadOnce()
  const fresh = makeConversation(paperHref, [], label)
  convos.set(fresh.id, fresh)
  active.set(paperHref, fresh.id)
  persist()
}

/** Forget one paper's conversation entirely (the active one is deleted). */
export function clearChat(paperHref: string): void {
  loadOnce()
  const id = active.get(paperHref)
  if (id) {
    convos.delete(id)
    active.delete(paperHref)
    persist()
  }
}

/** Point a paper's pane at a saved conversation from the library. */
export function openConversation(paperHref: string, convoId: string): boolean {
  loadOnce()
  const convo = convos.get(convoId)
  if (!convo) return false
  active.set(paperHref, convo.id)
  persist()
  return true
}

/** Every saved conversation, newest activity first. Empty ones are hidden. */
export function listConversations(): Conversation[] {
  loadOnce()
  return [...convos.values()]
    .filter((c) => c.turns.length > 0)
    .sort((a, b) => b.updatedAt - a.updatedAt)
}

/** Remove one conversation from the library (any active pointer to it too). */
export function deleteConversation(convoId: string): void {
  loadOnce()
  convos.delete(convoId)
  for (const [href, id] of [...active]) if (id === convoId) active.delete(href)
  persist()
}

/** The plain {role, content} list the API route accepts, capped like it caps. */
export function serializeForApi(turns: ChatTurn[], cap = 12): Array<{ role: 'user' | 'assistant'; content: string }> {
  const slice = turns.slice(-cap)
  return slice.map((t) => ({ role: t.role, content: t.content }))
}

/** Test hook: drop everything (also clears the persisted copies). */
export function resetChatStoreForTests(): void {
  convos.clear()
  active.clear()
  loaded = true
  if (typeof window !== 'undefined') {
    try {
      window.localStorage.removeItem(STORE_KEY)
      window.sessionStorage.removeItem(LEGACY_KEY)
    } catch {
      /* ignore */
    }
  }
}
