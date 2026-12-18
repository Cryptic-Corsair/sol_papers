/*
 * Server-side PDF text extraction for the paper assistant.
 *
 * The reader streams PDFs to pdf.js in the browser; the assistant needs the
 * same documents as plain text on the server. Extraction is done once per
 * document (the PDFs are frozen artifacts — papers.lock.json pins their
 * checksums — so the text can never go stale) and cached in a small LRU.
 *
 * Files are resolved from /public only, and only after the route has passed
 * them through isAllowedDocPath, so nothing outside the frozen document
 * sets can ever be read.
 */

import { readFile } from 'node:fs/promises'
import path from 'node:path'
import { pathToFileURL } from 'node:url'

import { joinPageText } from './pdftext'

/**
 * pdf.js in Node runs its worker on the main thread ("fake worker") and
 * loads that worker module by path at runtime. The bundler cannot see the
 * dynamic import, so we resolve the worker file ourselves — from the
 * project's node_modules first, then the standalone copy — and hand pdf.js
 * an absolute file URL. Without this the standalone build cannot extract.
 */
async function workerSrcUrl(): Promise<string> {
  const files = [
    path.join(process.cwd(), 'node_modules', 'pdfjs-dist', 'legacy', 'build', 'pdf.worker.mjs'),
    path.join(process.cwd(), '.next', 'standalone', 'node_modules', 'pdfjs-dist', 'legacy', 'build', 'pdf.worker.mjs'),
  ]
  for (const file of files) {
    try {
      await readFile(file)
      return pathToFileURL(file).href
    } catch {
      /* try the next candidate */
    }
  }
  // Last resort: the plain specifier, which still works in dev.
  return 'pdfjs-dist/legacy/build/pdf.worker.mjs'
}

/** How many papers' extracted text to keep in memory. */
const CACHE_LIMIT = 8

interface CacheEntry {
  text: string
  at: number
}

const cache = new Map<string, CacheEntry>()
const inFlight = new Map<string, Promise<string>>()

function candidates(href: string): string[] {
  const rel = href.replace(/^\//, '')
  return [
    path.join(process.cwd(), 'public', rel),
    // The standalone production build gets its own copy of /public next to
    // server.js; the start script runs bun from the project root, but a
    // different launcher may not.
    path.join(process.cwd(), '.next', 'standalone', 'public', rel),
  ]
}

/** Page-by-page text, each page announced with a [page N] marker. */
async function extract(href: string): Promise<string> {
  let buf: Buffer | null = null
  for (const file of candidates(href)) {
    try {
      buf = await readFile(file)
      break
    } catch {
      /* try the next candidate */
    }
  }
  if (!buf) throw new Error(`Document not found: ${href}`)

  // pdf.js v5 expects browser geometry globals even in Node. Vercel's Node
  // runtime does not provide them, so install the native Node implementations
  // before importing pdf.js (which reads DOMMatrix during module evaluation).
  const canvas = await import('@napi-rs/canvas')
  Object.assign(globalThis, {
    DOMMatrix: globalThis.DOMMatrix ?? canvas.DOMMatrix,
    ImageData: globalThis.ImageData ?? canvas.ImageData,
    Path2D: globalThis.Path2D ?? canvas.Path2D,
  })

  const { getDocument, GlobalWorkerOptions } = await import('pdfjs-dist/legacy/build/pdf.mjs')
  GlobalWorkerOptions.workerSrc = await workerSrcUrl()
  const doc = await getDocument({
    data: new Uint8Array(buf),
    isEvalSupported: false,
    useSystemFonts: false,
    // Warnings (standard-font substitution noise) are irrelevant for text
    // extraction; keep the server log clean.
    verbosity: 0,
  }).promise

  const pages: string[] = []
  try {
    for (let n = 1; n <= doc.numPages; n++) {
      const page = await doc.getPage(n)
      const content = await page.getTextContent()
      // Geometry-aware joining (see pdftext.ts): rebuilds visual lines,
      // powers, stacked fractions and letter-spaced working instead of
      // gluing every item with a space — and collapses the ruled answer
      // lines' dot leaders to ellipses, which more than halves the
      // character cost of a solved paper while keeping the content.
      const text = joinPageText(content.items).trim()
      pages.push(`[page ${n}]\n${text}`)
    }
  } finally {
    void doc.destroy()
  }
  return pages.join('\n\n')
}

/**
 * The full text of one document, cached. Concurrent callers share one
 * extraction; a failure is not cached, so a transient error retries.
 */
export function getDocText(href: string): Promise<string> {
  const hit = cache.get(href)
  if (hit) {
    hit.at = Date.now()
    return Promise.resolve(hit.text)
  }
  const pending = inFlight.get(href)
  if (pending) return pending

  const job = extract(href)
    .then((text) => {
      cache.set(href, { text, at: Date.now() })
      while (cache.size > CACHE_LIMIT) {
        let oldestKey: string | null = null
        let oldest = Infinity
        for (const [key, entry] of cache) {
          if (entry.at < oldest) {
            oldest = entry.at
            oldestKey = key
          }
        }
        if (!oldestKey) break
        cache.delete(oldestKey)
      }
      return text
    })
    .finally(() => inFlight.delete(href))
  inFlight.set(href, job)
  return job
}

/** Test hook: drop every cached document. */
export function clearDocTextCache(): void {
  cache.clear()
  inFlight.clear()
}
