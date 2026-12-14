/*
 * The assistant's session chat store.
 *
 * The conversation must persist for the whole site session: closing the
 * assistant pane, switching views or swapping papers must not lose a single
 * turn, and reopening anything later shows the full history again ("we can
 * get back to previous messages whenever they want"). The store lives at
 * module scope (it survives reader remounts, which are keyed by paper) and
 * is mirrored into sessionStorage, which survives reloads in the same tab
 * but dies with the tab — exactly "persistent for the session".
 *
 * Plain strings only. The store never touches the network; sending a
 * question still goes through the route's own caps (see serializeForApi).
 */

import type { AssistantMode } from './context'

export interface ChatTurn {
  role: 'user' | 'assistant'
  content: string
  /** The view the student had open when the turn happened (user turns). */
  mode?: AssistantMode
  /** The page the student was on when the turn happened (user turns). */
  page?: number
  at: number
}

/** sessionStorage key. 'sp-' matches the reader's other prefixes. */
const STORE_KEY = 'sp-assistant-chats'

/** Turn caps mirroring the route's, so the store can never grow unbounded. */
const MAX_TURNS_PER_PAPER = 80
const MAX_TURN_CHARS = 4000
/** How many paper conversations to keep in the session store. */
const MAX_PAPERS = 16

let loaded = false
const chats = new Map<string, ChatTurn[]>()
let saveTimer: ReturnType<typeof setTimeout> | null = null

function loadOnce(): void {
  if (loaded || typeof window === 'undefined') {
    loaded = true
    return
  }
  loaded = true
  try {
    const raw = window.sessionStorage.getItem(STORE_KEY)
    if (!raw) return
    const data = JSON.parse(raw) as Record<string, ChatTurn[]>
    if (typeof data === 'object' && data !== null) {
      for (const [key, turns] of Object.entries(data)) {
        if (typeof key !== 'string' || !Array.isArray(turns) || key.length > 200) continue
        chats.set(key, sanitize(turns))
      }
    }
  } catch {
    /* a corrupt store starts fresh — chat history is best-effort by design */
  }
}

function sanitize(turns: ChatTurn[]): ChatTurn[] {
  const out: ChatTurn[] = []
  for (const t of turns) {
    if (!t || (t.role !== 'user' && t.role !== 'assistant') || typeof t.content !== 'string') continue
    if (typeof t.content !== 'string' || t.content.length === 0) continue
    out.push({
      role: t.role,
      content: t.content.slice(0, MAX_TURN_CHARS),
      mode: t.mode === 'solved' || t.mode === 'blank' || t.mode === 'ms' ? t.mode : undefined,
      page: typeof t.page === 'number' && t.page >= 1 && t.page <= 500 ? t.page : undefined,
      at: typeof t.at === 'number' ? t.at : Date.now(),
    })
    if (out.length >= MAX_TURNS_PER_PAPER) break
  }
  return out
}

function persist(): void {
  if (typeof window === 'undefined') return
  if (saveTimer) clearTimeout(saveTimer)
  saveTimer = setTimeout(() => {
    saveTimer = null
    try {
      // Drop the oldest conversations if the cap is exceeded, so a long
      // session with many papers cannot grow the store without bound.
      while (chats.size > MAX_PAPERS) {
        let oldestKey: string | null = null
        let oldest = Infinity
        for (const [key, turns] of chats) {
          const at = turns[0]?.at ?? 0
          if (at < oldest) {
            oldest = at
            oldestKey = key
          }
        }
        if (!oldestKey) break
        chats.delete(oldestKey)
      }
      const data: Record<string, ChatTurn[]> = {}
      for (const [key, turns] of chats) data[key] = turns
      window.sessionStorage.setItem(STORE_KEY, JSON.stringify(data))
    } catch {
      /* quota or privacy mode — the in-memory store still serves this session */
    }
  }, 250)
}

/** The stored conversation for one paper (by its solved href). Empty array when none. */
export function getChat(key: string): ChatTurn[] {
  loadOnce()
  return chats.get(key) ?? []
}

/** Store (and persist) a paper's conversation. */
export function setChat(key: string, turns: ChatTurn[]): void {
  loadOnce()
  chats.set(key, sanitize(turns))
  persist()
}

/** Forget one paper's conversation. */
export function clearChat(key: string): void {
  loadOnce()
  chats.delete(key)
  persist()
}

/** The plain {role, content} list the API route accepts, capped like it caps. */
export function serializeForApi(turns: ChatTurn[], cap = 12): Array<{ role: 'user' | 'assistant'; content: string }> {
  const slice = turns.slice(-cap)
  return slice.map((t) => ({ role: t.role, content: t.content }))
}

/** Test hook: drop everything (also clears a loaded sessionStorage copy). */
export function resetChatStoreForTests(): void {
  chats.clear()
  loaded = true
  if (typeof window !== 'undefined') {
    try {
      window.sessionStorage.removeItem(STORE_KEY)
    } catch {
      /* ignore */
    }
  }
}
