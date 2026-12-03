/*
 * One search engine for every paper index in the app: the home "Find a
 * paper" modal and the reader library's filter both run through here, so
 * they always agree on what a query means.
 *
 * Rules:
 * - A query is whitespace-separated tokens; EVERY token must match the
 *   paper somewhere ("jan wph01" finds January WPH01 papers only).
 * - Codes are matched compactly: "WPH11/01", "wph11 01" and "wph1101" all
 *   collapse to "wph1101" — slashes, spaces and case never break a lookup.
 * - Month shorthands expand ("jan" → january, "jun" → june, "oct" →
 *   october) so a short token still finds "January 2020".
 * - Units answer to "unit 1", "unit 01" or just the unit name.
 * - Results always sort by unit, then by session recency (newest year
 *   first; inside a year October → June → January, matching the exam
 *   calendar).
 */

import type { Paper, Unit, Variant } from './papers'

export type IndexedPaper = Paper & { unit: Unit; variant: Variant }

const MONTHS = [
  'january', 'february', 'march', 'april', 'may', 'june',
  'july', 'august', 'september', 'october', 'november', 'december',
]

// "jan" → "january", "jun"/"june" → "june", "oct" → "october". Anything
// else passes through untouched.
function expandToken(token: string): string {
  const t = normalizeText(token)
  if (/^jan/.test(t)) return 'january'
  if (/^jun/.test(t)) return 'june'
  if (/^oct/.test(t)) return 'october'
  return t
}

export function normalizeText(s: string): string {
  return s.toLowerCase().replace(/\s+/g, ' ').trim()
}

/** "WPH11/01 · June 2020" → "wph1101june2020" — identifiers without noise. */
export function compactCode(s: string): string {
  return s.toLowerCase().replace(/[^a-z0-9]/g, '')
}

export function tokenize(query: string): string[] {
  return normalizeText(query).split(' ').filter(Boolean).slice(0, 12)
}

/** "October 2023" → { year: 2023, rank: 3 }; rank Oct=3, Jun=2, Jan=1. */
function sessionParts(session: string): { year: number; rank: number } {
  const m = session.toLowerCase().match(/([a-z]+)\s+(\d{4})/)
  const year = m ? Number(m[2]) : 0
  const idx = m ? MONTHS.findIndex((mo) => mo.startsWith(m[1].slice(0, 3))) : -1
  const rank = idx === 9 ? 3 : idx === 5 ? 2 : 1
  return { year, rank }
}

/** "January 2020" → 2020; 0 when no four-digit year is present. */
export function paperYear(session: string): number {
  const m = session.match(/(\d{4})/)
  return m ? Number(m[1]) : 0
}

/** Newest year first; inside a year, October → June → January. */
export function sortPapers<T extends IndexedPaper>(papers: T[]): T[] {
  return [...papers].sort((a, b) => {
    const byUnit = a.unit.index.localeCompare(b.unit.index)
    if (byUnit !== 0) return byUnit
    const sa = sessionParts(a.session)
    const sb = sessionParts(b.session)
    if (sa.year !== sb.year) return sb.year - sa.year
    return sb.rank - sa.rank
  })
}

/*
 * The searchable surface of one paper. Text fields match plain tokens;
 * compact fields match squashed tokens like "wph1101" or "2020".
 */
function paperFields(p: IndexedPaper): { text: string[]; compact: string[] } {
  const u = p.unit
  const v = p.variant
  return {
    text: [
      normalizeText(p.session),
      normalizeText(p.code),
      normalizeText(v.code),
      normalizeText(v.spec),
      normalizeText(v.title),
      normalizeText(v.unitName),
      normalizeText(u.name),
      `unit ${Number(u.index)}`,
      `unit ${u.index}`,
    ],
    compact: [
      compactCode(p.session),
      compactCode(p.code),
      compactCode(v.code),
      `unit${compactCode(u.index)}`,
      `unit${Number(u.index)}`,
    ],
  }
}

function tokenMatches(token: string, fields: { text: string[]; compact: string[] }): boolean {
  const t = expandToken(token)
  if (!t) return true
  if (fields.text.some((f) => f.includes(t))) return true
  const tc = compactCode(t)
  if (tc.length >= 2 && fields.compact.some((c) => c.includes(tc))) return true
  return false
}

export function matchesPaper(p: IndexedPaper, tokens: string[]): boolean {
  if (tokens.length === 0) return true
  const fields = paperFields(p)
  return tokens.every((token) => tokenMatches(token, fields))
}

/** Search + sort in one call. Empty query → the full archive, sorted. */
export function searchPapers(papers: IndexedPaper[], query: string): IndexedPaper[] {
  const tokens = tokenize(query)
  return sortPapers(papers.filter((p) => matchesPaper(p, tokens)))
}

/* ------------------------------------------------------------------ */
/* Highlighting — splits a string around every matched token so the UI  */
/* can bold the hits. Regex-safe: user input is always escaped.         */
/* ------------------------------------------------------------------ */

export type HighlightPart = { text: string; hit: boolean }

function escapeRegExp(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

export function highlightTokens(text: string, query: string): HighlightPart[] {
  const tokens = tokenize(query).map(escapeRegExp).filter(Boolean)
  if (tokens.length === 0 || !text) return [{ text, hit: false }]
  let re: RegExp
  try {
    re = new RegExp(`(${tokens.join('|')})`, 'gi')
  } catch {
    return [{ text, hit: false }]
  }
  const parts: HighlightPart[] = []
  let last = 0
  for (const m of text.matchAll(re)) {
    const at = m.index ?? 0
    if (at > last) parts.push({ text: text.slice(last, at), hit: false })
    parts.push({ text: m[0], hit: true })
    last = at + m[0].length
  }
  if (last < text.length) parts.push({ text: text.slice(last), hit: false })
  return parts
}
