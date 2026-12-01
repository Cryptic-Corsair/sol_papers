/*
 * Browser storage for ink, with an LRU cap of the last KEEP_PAPERS
 * annotated papers.
 *
 * IndexedDB (not localStorage): stroke arrays are a few hundred KB for a
 * heavily annotated paper, far above localStorage's ~5 MB shared budget and
 * synchronous API; IndexedDB is asynchronous, quota-managed and built for
 * exactly this. Records are keyed by the paper href, which never changes for
 * a frozen archive.
 *
 * Every write re-evaluates the cap: the paper being saved is always kept,
 * plus the (KEEP_PAPERS - 1) most recently updated others; anything older is
 * deleted. Eviction also runs on load, so stale records from an older
 * session are reaped even if this visit never draws.
 *
 * If IndexedDB is unavailable or refuses to open (Safari private mode,
 * blocked storage), the store degrades to an in-memory map: annotating still
 * works for the session, nothing crashes.
 */

import type { PaperInk } from './types'
import { KEEP_PAPERS } from './types'

const DB_NAME = 'solved-papers-ink'
const DB_VERSION = 1
const STORE = 'papers'

let dbPromise: Promise<IDBDatabase> | null = null
let useMemory = false
const memory = new Map<string, PaperInk>()

function openDb(): Promise<IDBDatabase> {
  if (!dbPromise) {
    dbPromise = new Promise((resolve, reject) => {
      if (typeof indexedDB === 'undefined') {
        reject(new Error('IndexedDB unavailable'))
        return
      }
      const req = indexedDB.open(DB_NAME, DB_VERSION)
      req.onupgradeneeded = () => {
        const db = req.result
        if (!db.objectStoreNames.contains(STORE)) {
          db.createObjectStore(STORE, { keyPath: 'id' })
        }
      }
      req.onsuccess = () => resolve(req.result)
      req.onerror = () => reject(req.error ?? new Error('IndexedDB open failed'))
      req.onblocked = () => reject(new Error('IndexedDB blocked'))
    })
    // A failed open must not poison the cached promise forever.
    dbPromise.catch(() => {
      dbPromise = null
    })
  }
  return dbPromise
}

function txDone(tx: IDBTransaction): Promise<void> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve()
    tx.onerror = () => reject(tx.error ?? new Error('IndexedDB transaction failed'))
    tx.onabort = () => reject(tx.error ?? new Error('IndexedDB transaction aborted'))
  })
}

/**
 * Which records to delete given the full list and the paper being kept.
 * Pure — unit-tested. The current paper always survives; among the rest,
 * the KEEP_PAPERS - 1 newest by updatedAt stay and everything older goes.
 */
export function pickEvictions(
  records: Array<{ id: string; updatedAt: number }>,
  currentId: string,
  keep = KEEP_PAPERS,
): string[] {
  const others = records.filter((r) => r.id !== currentId)
  others.sort((a, b) => b.updatedAt - a.updatedAt)
  const evict: string[] = []
  for (let i = Math.max(0, keep - 1); i < others.length; i++) {
    evict.push(others[i].id)
  }
  return evict
}

function withStore<T>(
  mode: IDBTransactionMode,
  run: (store: IDBObjectStore) => T | Promise<T>,
): Promise<T> {
  return openDb().then(
    (db) =>
      new Promise<T>((resolve, reject) => {
        const tx = db.transaction(STORE, mode)
        const store = tx.objectStore(STORE)
        let result: T
        let failed = false
        Promise.resolve(run(store))
          .then((r) => {
            result = r
          })
          .catch(() => {
            failed = true
          })
        void txDone(tx)
          .then(() => (failed ? reject(new Error('request failed')) : resolve(result)))
          .catch(reject)
      }),
  )
}

function reqToPromise<T>(req: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error ?? new Error('IndexedDB request failed'))
  })
}

/** Load one paper's ink (null when the paper has none). */
export async function loadInk(id: string): Promise<PaperInk | null> {
  if (useMemory) return memory.get(id) ?? null
  try {
    const rec = await withStore('readonly', (store) => reqToPromise(store.get(id) as IDBRequest<PaperInk | undefined>))
    // Loading is also the moment stale records get reaped.
    await prune(id)
    return rec ?? null
  } catch {
    useMemory = true
    return memory.get(id) ?? null
  }
}

/** Save one paper's ink and enforce the LRU cap. */
export async function saveInk(record: PaperInk): Promise<void> {
  if (useMemory) {
    memory.set(record.id, record)
    for (const id of pickEvictions([...memory.values()], record.id)) memory.delete(id)
    return
  }
  try {
    await withStore('readwrite', (store) => {
      store.put(record)
    })
    await prune(record.id)
  } catch {
    useMemory = true
    memory.set(record.id, record)
  }
}

/** Delete a paper's ink (called when the last stroke is erased). */
export async function deleteInk(id: string): Promise<void> {
  if (useMemory) {
    memory.delete(id)
    return
  }
  try {
    await withStore('readwrite', (store) => {
      store.delete(id)
    })
  } catch {
    useMemory = true
    memory.delete(id)
  }
}

/** Keep only the current paper + the newest KEEP_PAPERS - 1 others. */
async function prune(currentId: string): Promise<void> {
  const all = await withStore('readonly', (store) =>
    reqToPromise(store.getAll() as IDBRequest<PaperInk[]>),
  )
  const evict = pickEvictions(
    all.map((r) => ({ id: r.id, updatedAt: r.updatedAt })),
    currentId,
  )
  if (evict.length === 0) return
  await withStore('readwrite', (store) => {
    for (const id of evict) store.delete(id)
  })
}

/** All stored papers, newest first (diagnostics / tests). */
export async function listInk(): Promise<Array<{ id: string; updatedAt: number }>> {
  if (useMemory) {
    return [...memory.values()].map((r) => ({ id: r.id, updatedAt: r.updatedAt }))
  }
  try {
    const all = await withStore('readonly', (store) =>
      reqToPromise(store.getAll() as IDBRequest<PaperInk[]>),
    )
    return all.map((r) => ({ id: r.id, updatedAt: r.updatedAt })).sort((a, b) => b.updatedAt - a.updatedAt)
  } catch {
    useMemory = true
    return [...memory.values()].map((r) => ({ id: r.id, updatedAt: r.updatedAt }))
  }
}
