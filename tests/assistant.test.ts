/*
 * Unit tests for the paper assistant's grounding contract (bun test).
 *
 * These pin down the mechanical half of the assistant's cautiousness: the
 * request validator refuses anything outside the frozen document sets or
 * over the turn/length caps, the context builder embeds the documents page
 * by page inside explicit fences, and truncation is announced rather than
 * silent. The model-facing half (quoting, admitting gaps) lives in the
 * system prompt text itself and is asserted here too, so a refactor can
 * never quietly drop the rules.
 */

import { describe, expect, test } from 'bun:test'
import {
  buildAssistantSystem,
  isAllowedDocPath,
  MAX_DOC_CHARS,
  MAX_TURNS,
  MAX_TURN_CHARS,
  parseAssistantRequest,
  truncateDoc,
} from '../src/lib/assistant/context'

describe('document path allowlist', () => {
  test('accepts the frozen document sets', () => {
    expect(isAllowedDocPath('/papers/wph11-2023-oct-solved.pdf')).toBe(true)
    expect(isAllowedDocPath('/qp/wph11-2023-oct-qp.pdf')).toBe(true)
    expect(isAllowedDocPath('/ms/wph11-2023-oct-ms.pdf')).toBe(true)
  })

  test('stays strict about case and shape (disk paths are exact)', () => {
    // The frozen files are all lowercase; an uppercase variant would only
    // 404 at extraction time, so the allowlist refuses it outright.
    expect(isAllowedDocPath('/PAPERS/WPH11-2023-OCT-SOLVED.PDF')).toBe(false)
  })

  test('refuses traversal, nesting, queries and non-pdfs', () => {
    expect(isAllowedDocPath('/papers/../secret.txt')).toBe(false)
    expect(isAllowedDocPath('/papers/sub/dir.pdf')).toBe(false)
    expect(isAllowedDocPath('/papers/one.pdf?x=1')).toBe(false)
    expect(isAllowedDocPath('/papers/notes.txt')).toBe(false)
    expect(isAllowedDocPath('/etc/passwd')).toBe(false)
    expect(isAllowedDocPath('https://evil.example/papers/a.pdf')).toBe(false)
    expect(isAllowedDocPath('')).toBe(false)
    expect(isAllowedDocPath(null)).toBe(false)
    expect(isAllowedDocPath(42)).toBe(false)
  })
})

describe('document truncation', () => {
  test('short documents pass through untouched', () => {
    expect(truncateDoc('[page 1]\nhello')).toBe('[page 1]\nhello')
  })

  test('oversized documents are cut from the end with a visible marker', () => {
    const pages = Array.from({ length: 40 }, (_, i) => `[page ${i + 1}]\n${'x'.repeat(5000)}`)
    const text = pages.join('\n\n')
    const out = truncateDoc(text, MAX_DOC_CHARS)
    expect(out.length).toBeLessThan(text.length)
    expect(out).toContain('… this document was truncated for the assistant …')
    expect(out).toContain('[page 1]')
    // The dangling page marker the cut creates is removed, so the model is
    // never left quoting a page it cannot see.
    expect(out.split('\n').at(-2)).not.toMatch(/^\[page \d+\]$/)
  })
})

describe('request validation', () => {
  const base = {
    href: '/papers/wph11-2023-oct-solved.pdf',
    code: 'WPH11/01',
    session: 'October 2023',
    mode: 'solved',
    currentPage: 4,
    messages: [{ role: 'user', content: 'How is question 3 marked?' }],
  }

  test('accepts a well-formed request', () => {
    const parsed = parseAssistantRequest(base)
    expect(parsed.ok).toBe(true)
    if (parsed.ok) {
      expect(parsed.value.mode).toBe('solved')
      expect(parsed.value.currentPage).toBe(4)
      expect(parsed.value.messages).toHaveLength(1)
    }
  })

  test('refuses unknown documents and modes', () => {
    expect(parseAssistantRequest({ ...base, href: '/papers/../x.pdf' }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, mode: 'answer-key' }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, qpHref: '/qp/not-allowed.zip' }).ok).toBe(false)
  })

  test('refuses missing or malformed questions', () => {
    expect(parseAssistantRequest({ ...base, messages: [] }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, messages: [{ role: 'assistant', content: 'hi' }] }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, messages: [{ role: 'user' }] }).ok).toBe(false)
  })

  test('caps the history and each turn, ending on the question', () => {
    const turns: Array<{ role: 'user' | 'assistant'; content: string }> = []
    for (let i = 0; i < MAX_TURNS + 6; i++) {
      turns.push({ role: i % 2 === 0 ? 'user' : 'assistant', content: `turn ${i} ` + 'y'.repeat(MAX_TURN_CHARS + 10) })
    }
    // A real request always ends with the new question.
    turns.push({ role: 'user', content: 'and why?' })
    const parsed = parseAssistantRequest({ ...base, messages: turns })
    expect(parsed.ok).toBe(true)
    if (parsed.ok) {
      expect(parsed.value.messages.length).toBeLessThanOrEqual(MAX_TURNS)
      expect(parsed.value.messages.at(-1)?.role).toBe('user')
      for (const m of parsed.value.messages) expect(m.content.length).toBeLessThanOrEqual(MAX_TURN_CHARS)
    }
  })

  test('rejects pages outside a sane range', () => {
    expect(parseAssistantRequest({ ...base, currentPage: 0 }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, currentPage: 9999 }).ok).toBe(false)
    expect(parseAssistantRequest({ ...base, currentPage: 4.5 }).ok).toBe(false)
  })
})

describe('system prompt grounding', () => {
  const texts = {
    solved: '[page 1]\nsolved page one',
    ms: '[page 2]\nmark scheme page two',
  }

  test('embeds both documents inside explicit fences with page markers', () => {
    const system = buildAssistantSystem({ code: 'WPH11/01', session: 'October 2023', mode: 'solved', currentPage: 4, texts })
    expect(system).toBeTruthy()
    expect(system).toContain('WPH11/01 · October 2023')
    expect(system).toContain('page 4')
    expect(system).toContain('--- TEXT OF THE SOLVED PAPER')
    expect(system).toContain('[page 1]\nsolved page one')
    expect(system).toContain('--- TEXT OF THE OFFICIAL MARK SCHEME ---')
    expect(system).toContain('[page 2]\nmark scheme page two')
    expect(system).toContain('--- END OF DOCUMENT CONTEXT ---')
  })

  test('falls back to the blank question paper when no solved text exists', () => {
    const system = buildAssistantSystem({ code: 'WPH01/01', session: 'June 2019', mode: 'blank', currentPage: 1, texts: { qp: '[page 1]\nquestion paper' } })
    expect(system).toContain('--- TEXT OF THE BLANK QUESTION PAPER ---')
    expect(system).not.toContain('SOLVED PAPER')
  })

  test('returns null when nothing readable was provided', () => {
    expect(buildAssistantSystem({ code: 'X', session: 'Y', mode: 'solved', currentPage: 1, texts: {} })).toBeNull()
    expect(buildAssistantSystem({ code: 'X', session: 'Y', mode: 'solved', currentPage: 1, texts: { solved: '', ms: '' } })).toBeNull()
  })

  test('keeps every caution rule in the prompt', () => {
    const system = buildAssistantSystem({ code: 'X', session: 'Y', mode: 'solved', currentPage: 1, texts })
    for (const rule of [
      'not in the text I have for this paper',
      'NEVER invent',
      'Beyond the document text:',
      'cannot see the student',
      'Stay consistent',
      'official mark scheme',
    ]) {
      expect(system).toContain(rule)
    }
  })
})
