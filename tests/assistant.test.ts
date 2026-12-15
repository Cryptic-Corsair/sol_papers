/*
 * Unit tests for the paper assistant's grounding contract (bun test).
 *
 * These pin down the mechanical half of the assistant's cautiousness: the
 * request validator refuses anything outside the frozen document sets or
 * over the turn/length caps, the context builder embeds the documents page
 * by page inside explicit fences and always feeds the reference pack
 * (formulae sheet, specification map, mark-scheme conventions), and
 * truncation is announced rather than silent. The model-facing half
 * (persona, quoting, admitting gaps, teaching with LaTeX, never repeating
 * itself) lives in docs/agent/*.md and is asserted here too, so a doc edit
 * or a refactor can never quietly drop the rules. The session store keeps
 * per-paper conversations with its own caps, mirror-tested below.
 */

import { afterEach, beforeEach, describe, expect, test } from 'bun:test'
import { renderToStaticMarkup } from 'react-dom/server'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import {
  buildAssistantSystem,
  DOC_BUDGETS,
  isAllowedDocPath,
  MAX_DOC_CHARS,
  MAX_TURNS,
  MAX_TURN_CHARS,
  msWindowText,
  parseAssistantRequest,
  pageWindowText,
  questionRefs,
  truncateDoc,
} from '../src/lib/assistant/context'
import { safeReveal, splitStableTail } from '../src/lib/assistant/reveal'
import { normalizeMath } from '../src/lib/assistant/math'
import { referencePack } from '../src/lib/assistant/knowledge'
import { clearAgentDocsCacheForTests, FALLBACK_AGENT_DOCS, loadAgentDocs } from '../src/lib/assistant/agent-docs'
import {
  assistantConfigStatus,
  assistantModel,
  describeProviderFailure,
  invalidateDiscoveredModel,
  isPayloadTooLarge,
  openAICompatibleClient,
  resolveAssistantModel,
} from '../src/lib/assistant/zai'
import {
  clearChat,
  deleteConversation,
  getActiveConversation,
  getChat,
  listConversations,
  openConversation,
  serializeForApi,
  setChat,
  startNewChat,
  resetChatStoreForTests,
  type ChatTurn,
  type Conversation,
} from '../src/lib/assistant/session'
import { remarkRichText } from '../src/lib/assistant/rich'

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

describe('page-windowed selection (context budgeting)', () => {
  function pageDoc(pageCount: number, charsPerPage = 2_000): string {
    return Array.from({ length: pageCount }, (_, i) => `[page ${i + 1}]\n${String.fromCharCode(97 + (i % 26)).repeat(charsPerPage)}`).join('\n\n')
  }

  test('small documents pass through untouched', () => {
    const text = '[page 1]\nhello world'
    expect(pageWindowText(text, 1, 10_000)).toBe(text)
  })

  test('keeps the pages nearest the current page, in page order', () => {
    const text = pageDoc(10, 200)
    const out = pageWindowText(text, 7, 900)
    expect(out.length).toBeLessThan(text.length)
    expect(out).toContain('[page 7]')
    expect(out).toContain('[page 8]')
    expect(out).toContain('[page 6]')
    expect(out).not.toContain('[page 1]')
    // Page order restored after distance-based selection
    expect(out.indexOf('[page 6]')).toBeLessThan(out.indexOf('[page 7]'))
    expect(out.indexOf('[page 7]')).toBeLessThan(out.indexOf('[page 8]'))
    // The cut is announced
    expect(out).toContain('pages nearest your current page')
  })

  test('documents without page markers fall back to head truncation', () => {
    const text = 'plain text without markers\n'.repeat(2_000)
    const out = pageWindowText(text, 3, 500)
    expect(out.length).toBeLessThan(text.length)
    expect(out).toContain('plain text without markers')
    expect(out).toContain('this document was truncated')
  })

  test('always keeps at least the current page even when it exceeds the cap', () => {
    const text = pageDoc(5, 5_000)
    const out = pageWindowText(text, 4, 1_000)
    expect(out).toContain('[page 4]')
  })

  test('the first budget rung fits Groq-scale providers: system prompt stays small', () => {
    const texts = {
      solved: pageDoc(24, 2_000),
      qp: pageDoc(20, 2_000),
      ms: pageDoc(18, 2_000),
    }
    const system = buildAssistantSystem({
      code: 'WPH11',
      session: 'June 2024',
      mode: 'solved',
      currentPage: 9,
      texts,
      budget: DOC_BUDGETS[0],
    })
    expect(system).toBeTruthy()
    if (!system) return
    const bodyBytes = JSON.stringify({ messages: [{ role: 'system', content: system }] }).length
    // Rung 0 embeds the whole mark scheme (archive max ~23k chars) plus a
    // page window of the solved paper — roughly 66k chars worst case, about
    // 17k tokens, a fraction of every free provider's context window.
    expect(bodyBytes).toBeLessThan(90_000)
    // The student's current page survived the windowing
    expect(system).toContain('[page 9]')
  })

  test('question references come only from question-shaped phrases', () => {
    expect(questionRefs('Explain question 7 step by step')).toEqual([7])
    expect(questionRefs('redo Q12(b) and also q. 14')).toEqual([12, 14])
    expect(questionRefs('compare 3(a) with 3(c)')).toEqual([3])
    expect(questionRefs('g is 9.81 and the year 2020, page 4, mark 2')).toEqual([])
    expect(questionRefs('what is question 11 about? question 11 again')).toEqual([11])
  })

  test('mark-scheme windowing keeps the pages of the referenced question', () => {
    const pages = Array.from({ length: 14 }, (_, i) => {
      const q = i + 1
      const anchor = q >= 11 ? ` Total for Question ${q} is 6 marks.` : ''
      return `[page ${i + 1}]\n${'m'.repeat(900)}${anchor}`
    }).join('\n\n')
    // 14 pages x ~930 chars ≈ 13k chars; cap forces selection at 3k.
    const out = msWindowText(pages, [13], 3_000)
    expect(out).toContain('Total for Question 13')
    expect(out).toContain('[page 13]')
    // The anchor page and the page before it (the answer rows) survive.
    expect(out).toContain('[page 12]')
    // Unrelated pages do not.
    expect(out).not.toContain('[page 1]')
    expect(out).not.toContain('[page 9]')
    // The cut is announced
    expect(out).toContain('mark-scheme pages for the question you asked about')
  })

  test('mark-scheme windowing falls back to head truncation without anchors', () => {
    const pages = Array.from({ length: 10 }, (_, i) => `[page ${i + 1}]\n${'x'.repeat(800)}`).join('\n\n')
    const out = msWindowText(pages, [7], 2_000)
    expect(out).toContain('[page 1]')
    expect(out).toContain('this document was truncated')
  })

  test('the system prompt routes mark-scheme space to the asked question', () => {
    const solvedPages = Array.from({ length: 24 }, (_, i) => {
      const q = i + 4
      return `[page ${i + 1}]\nsolved page ${i + 1}${q <= 20 ? ` Total for Question ${q} is 6 marks.` : ''}`
    }).join('\n\n')
    const msPages = Array.from({ length: 14 }, (_, i) => {
      const q = i + 1
      const anchor = q >= 11 ? ` Total for Question ${q} is 6 marks.` : ''
      return `[page ${i + 1}]\nmark scheme page ${i + 1}${'m'.repeat(1200)}${anchor}`
    }).join('\n\n')
    const system = buildAssistantSystem({
      code: 'WPH01',
      session: 'January 2019',
      mode: 'solved',
      currentPage: 10,
      texts: { solved: solvedPages, ms: msPages },
      budget: DOC_BUDGETS[1],
      latestQuestion: 'Why is my answer to question 13 wrong?',
    })
    expect(system).toBeTruthy()
    if (!system) return
    // The asked question's mark-scheme rows made it into the prompt.
    expect(system).toContain('Total for Question 13')
    expect(system).toContain('mark scheme page 13')
    // And the announced selection keeps the model honest about the rest.
    expect(system).toContain('mark-scheme pages for the question you asked about')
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

describe('reference pack (always-fed material)', () => {
  test('carries the data and formulae of both taught units', () => {
    const pack = referencePack()
    expect(pack).toContain('--- REFERENCE MATERIAL (always available) ---')
    expect(pack).toContain('g = 9.81')
    expect(pack).toContain('Unit 1 Mechanics')
    expect(pack).toContain('Unit 2 Waves')
    expect(pack).toContain('Young modulus')
    expect(pack).toContain('de Broglie')
    expect(pack).toContain('Unit 2 Quantum physics')
    expect(pack).toContain('--- END OF REFERENCE MATERIAL ---')
  })

  test('carries the specification map and the mark-scheme conventions', () => {
    const pack = referencePack()
    expect(pack).toContain('WPH11  Mechanics and Materials')
    expect(pack).toContain('WPH12  Waves and Electricity')
    expect(pack).toContain('Physics on the Go')
    expect(pack).toContain('How to read an Edexcel mark scheme')
    expect(pack).toContain('show that')
    expect(pack).toContain('no ue')
  })
})

describe('agent docs (docs/agent/*.md)', () => {
  /** Markdown wraps lines at ~75 chars; assertions match prose, not wrapping. */
  const flat = (s: string) => s.replace(/\s+/g, ' ')

  test('loads five non-empty docs from disk with the identity intact', () => {
    clearAgentDocsCacheForTests()
    const docs = loadAgentDocs()
    for (const key of ['identity', 'method', 'conversation', 'style', 'guardrails'] as const) {
      expect(docs[key].length).toBeGreaterThan(100)
      expect(docs[key]).not.toMatch(/^# /) // leading title stripped, fences label instead
    }
    expect(docs.identity).not.toContain('Indigo')
    expect(docs.identity).toContain('study assistant')
  })

  test('the markdown files carry the house method and the anti-repetition rules', () => {
    clearAgentDocsCacheForTests()
    const docs = loadAgentDocs()
    // The house shape: question first, the what-we-know inventory, every
    // equation built from scratch, one operation per line, marks per part
    // — and no context dumps. The old "Step 1 — Given" labels stay gone.
    const method = flat(docs.method)
    expect(method).toContain('State the question as it is')
    expect(method).toContain('### Part (a)')
    expect(method).toContain('What we know')
    expect(method).toContain('never quote it cold')
    expect(method).toContain('one operation per line')
    expect(method).toContain('Depth follows the marks')
    expect(method).toContain('quote the official mark-scheme lines exactly')
    expect(method).toContain('no essay before it')
    expect(method).toContain('never silently')
    // The colour contract: givens, unknowns, answers, scheme quotes.
    expect(method).toContain('<given>')
    expect(method).toContain('<want>')
    expect(method).toContain('<ans>')
    expect(method).toContain('<ms>')
    // The format contract: dividers, tables, bullets, question blockquote.
    expect(docs.style).toContain('### Part (a)')
    expect(docs.style).toContain('---')
    expect(docs.style).toContain('blockquote')
    expect(docs.style).toContain('<mark>')
    expect(docs.style).toContain('<ms>')
    // The conversation contract: instructions followed, never repeating.
    expect(docs.conversation).toContain('The latest instruction wins')
    expect(docs.conversation).toContain('Never repeat yourself')
    expect(docs.conversation).toContain('one operation per line')
  })

  test('the fallback docs keep the hard rules when the files cannot be read', () => {
    for (const key of ['identity', 'method', 'conversation', 'style', 'guardrails'] as const) {
      expect(FALLBACK_AGENT_DOCS[key].length).toBeGreaterThan(80)
    }
    expect(flat(FALLBACK_AGENT_DOCS.guardrails)).toContain('not in the text I have for this paper')
    expect(flat(FALLBACK_AGENT_DOCS.conversation)).toContain('Never repeat yourself')
  })

  test('the builder accepts injected docs (and prefers them over disk)', () => {
    const system = buildAssistantSystem({
      code: 'X',
      session: 'Y',
      mode: 'solved',
      currentPage: 1,
      texts: { solved: '[page 1]\ncontent' },
      docs: { ...FALLBACK_AGENT_DOCS, identity: 'Injected identity for tests.' },
    })
    expect(system).toContain('--- WHO YOU ARE ---')
    expect(system).toContain('Injected identity for tests.')
  })

  test('env selects the model only when meaningfully set', () => {
    const prevModel = process.env.ZAI_MODEL
    const prevBase = process.env.ZAI_BASE_URL
    const prevConfig = process.env.ZAI_CONFIG
    const prevKey = process.env.ZAI_API_KEY
    // Isolate this test from deployment credentials: a known provider host
    // legitimately supplies its own default when ZAI_MODEL is blank.
    delete process.env.ZAI_BASE_URL
    delete process.env.ZAI_CONFIG
    delete process.env.ZAI_API_KEY
    try {
      process.env.ZAI_MODEL = 'glm-4.6'
      expect(assistantModel()).toBe('glm-4.6')
      process.env.ZAI_MODEL = '   '
      expect(assistantModel()).toBeUndefined()
      delete process.env.ZAI_MODEL
      expect(assistantModel()).toBeUndefined()
    } finally {
      if (prevModel === undefined) delete process.env.ZAI_MODEL
      else process.env.ZAI_MODEL = prevModel
      if (prevBase === undefined) delete process.env.ZAI_BASE_URL
      else process.env.ZAI_BASE_URL = prevBase
      if (prevConfig === undefined) delete process.env.ZAI_CONFIG
      else process.env.ZAI_CONFIG = prevConfig
      if (prevKey === undefined) delete process.env.ZAI_API_KEY
      else process.env.ZAI_API_KEY = prevKey
    }
  })

  test('ZAI_MODEL wins over the host default', () => {
    const prevModel = process.env.ZAI_MODEL
    try {
      process.env.ZAI_MODEL = 'openai/gpt-oss-120b'
      expect(assistantModel('https://api.groq.com/openai/v1')).toBe('openai/gpt-oss-120b')
    } finally {
      if (prevModel === undefined) delete process.env.ZAI_MODEL
      else process.env.ZAI_MODEL = prevModel
    }
  })

  test('known free-tier hosts get a tested default model without ZAI_MODEL', () => {
    const prevModel = process.env.ZAI_MODEL
    const prevBase = process.env.ZAI_BASE_URL
    const prevJson = process.env.ZAI_CONFIG
    const prevKey = process.env.ZAI_API_KEY
    delete process.env.ZAI_MODEL
    delete process.env.ZAI_BASE_URL
    delete process.env.ZAI_CONFIG
    delete process.env.ZAI_API_KEY
    try {
      // Explicit baseUrl argument (Groq recommended provider; static fallback —
      // the live discovery picks from the key's actual list)
      expect(assistantModel('https://api.groq.com/openai/v1')).toBe('llama-3.3-70b-versatile')
      expect(assistantModel('https://generativelanguage.googleapis.com/v1beta/openai')).toBe('gemini-2.0-flash')
      expect(assistantModel('https://api.cerebras.ai/v1')).toBe('llama-3.3-70b')
      // Resolved from ZAI_BASE_URL when no argument is passed
      process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1 '
      process.env.ZAI_API_KEY = 'gsk_test'
      expect(assistantModel()).toBe('llama-3.3-70b-versatile')
      // Unknown host: gateway default (undefined)
      expect(assistantModel('https://example.invalid/v1')).toBeUndefined()
    } finally {
      if (prevModel === undefined) delete process.env.ZAI_MODEL
      else process.env.ZAI_MODEL = prevModel
      if (prevBase === undefined) delete process.env.ZAI_BASE_URL
      else process.env.ZAI_BASE_URL = prevBase
      if (prevJson === undefined) delete process.env.ZAI_CONFIG
      else process.env.ZAI_CONFIG = prevJson
      if (prevKey === undefined) delete process.env.ZAI_API_KEY
      else process.env.ZAI_API_KEY = prevKey
    }
  })
})

describe('openai-compatible client (free-tier providers)', () => {
  const realFetch = globalThis.fetch
  afterEach(() => {
    globalThis.fetch = realFetch
  })

  function stubFetch(handler: (url: string, init: RequestInit) => Response): void {
    globalThis.fetch = (async (url: unknown, init: RequestInit = {}) => handler(String(url), init)) as typeof fetch
  }

  test('speaks plain OpenAI protocol: Bearer auth, thinking stripped, SSE passthrough', async () => {
    const seen: Array<{ url: string; init: RequestInit }> = []
    const sse = new Response('data: {"choices":[{"delta":{"content":"hi"}}]}\n\n', {
      status: 200,
      headers: { 'content-type': 'text/event-stream' },
    })
    stubFetch((url, init) => {
      seen.push({ url, init })
      return sse
    })
    const client = openAICompatibleClient({ baseUrl: 'https://api.groq.com/openai/v1', apiKey: 'gsk_test' })
    const result = await client.chat.completions.create({
      model: 'llama-3.3-70b-versatile',
      messages: [{ role: 'user', content: 'hi' }],
      stream: true,
      temperature: 0.35,
      thinking: { type: 'disabled' },
    })
    expect(seen).toHaveLength(1)
    const { url, init } = seen[0]
    expect(url).toBe('https://api.groq.com/openai/v1/chat/completions')
    expect(new Headers(init.headers).get('Authorization')).toBe('Bearer gsk_test')
    const sent = JSON.parse(init.body as string) as Record<string, unknown>
    // The Z.ai-only extension must not reach strict third-party gateways.
    expect(sent.thinking).toBeUndefined()
    expect(sent.model).toBe('llama-3.3-70b-versatile')
    expect(sent.stream).toBe(true)
    // Streams pass through untouched for the route's SSE parser.
    expect(result).toBe(sse.body)
  })

  test('keeps the Z.ai thinking extension for Z.ai hosts', async () => {
    const bodies: Array<Record<string, unknown>> = []
    stubFetch((_url, init) => {
      bodies.push(JSON.parse(init.body as string) as Record<string, unknown>)
      return new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } })
    })
    const client = openAICompatibleClient({ baseUrl: 'https://api.z.ai/api/paas/v4', apiKey: 'k' })
    await client.chat.completions.create({ messages: [], thinking: { type: 'disabled' } })
    expect(bodies[0]?.thinking).toEqual({ type: 'disabled' })
  })

  test('surfaces provider errors with status and body (quota detection reads them)', async () => {
    stubFetch(() => new Response('{"error":{"message":"insufficient balance"}}', { status: 429 }))
    const client = openAICompatibleClient({ baseUrl: 'https://api.groq.com/openai/v1', apiKey: 'k' })
    await expect(client.chat.completions.create({ messages: [] })).rejects.toThrow(/status 429/)
  })

  test('a pasted full endpoint or trailing slash still reaches the right URL', async () => {
    const seen: string[] = []
    stubFetch((url) => {
      seen.push(url)
      return new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } })
    })
    const full = openAICompatibleClient({
      baseUrl: 'https://api.groq.com/openai/v1/chat/completions/',
      apiKey: 'k',
    })
    await full.chat.completions.create({ messages: [] })
    const slashed = openAICompatibleClient({ baseUrl: 'https://api.groq.com/openai/v1///', apiKey: 'k' })
    await slashed.chat.completions.create({ messages: [] })
    expect(seen).toEqual([
      'https://api.groq.com/openai/v1/chat/completions',
      'https://api.groq.com/openai/v1/chat/completions',
    ])
  })
})

describe('provider failure diagnostics', () => {
  test('bad credentials name the variable to fix', () => {
    const msg = describeProviderFailure('API request failed with status 403: {"error":{"message":"Forbidden"}}')
    expect(msg).toContain('HTTP 403')
    expect(msg).toContain('ZAI_API_KEY')
    expect(msg).toContain('Forbidden')
  })

  test('a wrong endpoint names ZAI_BASE_URL', () => {
    const msg = describeProviderFailure('API request failed with status 404: Not Found')
    expect(msg).toContain('HTTP 404')
    expect(msg).toContain('ZAI_BASE_URL')
    expect(msg).toContain('https://api.groq.com/openai/v1')
  })

  test('a missing model is named even when the provider hides it in a 404', () => {
    const msg = describeProviderFailure(
      'API request failed with status 404: {"error":{"message":"The model `llama-3.3-70b-versatile` does not exist or you do not have access to it."}}',
    )
    expect(msg).toContain('not available on this provider account')
    expect(msg).toContain('ZAI_MODEL')
    expect(msg).toContain('does not exist')
  })

  test('quota stays with the route\'s dedicated 503 message', () => {
    expect(describeProviderFailure('API request failed with status 429: rate limit')).toBeNull()
  })

  test('payload-too-large detection covers status code and provider wording', () => {
    expect(isPayloadTooLarge('API request failed with status 413: request entity too large')).toBe(true)
    expect(isPayloadTooLarge('API request failed with status 400: {"error":{"message":"context_length_exceeded"}}')).toBe(true)
    expect(isPayloadTooLarge('API request failed with status 400: bad request')).toBe(false)
  })

  test('unparsable errors fall through to null (generic message stays)', () => {
    expect(describeProviderFailure('fetch failed')).toBeNull()
  })
})

describe('live model discovery (Groq)', () => {
  const saved = ['ZAI_MODEL', 'ZAI_BASE_URL', 'ZAI_API_KEY', 'ZAI_CONFIG'].map(
    (name) => [name, process.env[name]] as const,
  )
  const realFetch = globalThis.fetch
  beforeEach(() => {
    for (const [name] of saved) delete process.env[name]
    invalidateDiscoveredModel()
  })
  afterEach(() => {
    globalThis.fetch = realFetch
    invalidateDiscoveredModel()
    for (const [name, value] of saved) {
      if (value === undefined) delete process.env[name]
      else process.env[name] = value
    }
  })

  function groqEnv(): void {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_test'
  }

  test('picks the best teaching model the key actually has, skipping non-chat entries', async () => {
    groqEnv()
    const modelCalls: string[] = []
    globalThis.fetch = (async (url: unknown) => {
      modelCalls.push(String(url))
      return new Response(
        JSON.stringify({
          data: [
            { id: 'whisper-large-v3' },
            { id: 'llama-guard-3-8b' },
            { id: 'openai/gpt-oss-20b' },
            { id: 'openai/gpt-oss-120b' },
          ],
        }),
        { status: 200, headers: { 'content-type': 'application/json' } },
      )
    }) as unknown as typeof fetch
    // The list carries no llama-3.3-70b-versatile, so the next preference
    // (gpt-oss-120b) wins over the newer ids further down.
    await expect(resolveAssistantModel()).resolves.toBe('openai/gpt-oss-120b')
    expect(modelCalls).toEqual(['https://api.groq.com/openai/v1/models'])
  })

  test('when no preference exists, the first chat-capable id wins', async () => {
    groqEnv()
    globalThis.fetch = (async () =>
      new Response(JSON.stringify({ data: [{ id: 'some-future-model' }] }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })) as unknown as typeof fetch
    await expect(resolveAssistantModel()).resolves.toBe('some-future-model')
  })

  test('a failing model list falls back to the static default', async () => {
    groqEnv()
    globalThis.fetch = (async () => new Response('nope', { status: 500 })) as unknown as typeof fetch
    await expect(resolveAssistantModel()).resolves.toBe('llama-3.3-70b-versatile')
  })

  test('a model excluded for failing the context is skipped by later discovery', async () => {
    groqEnv()
    // The route excludes a model that 413s even at the smallest rung; the
    // next teaching preference takes over for the process's lifetime.
    invalidateDiscoveredModel('openai/gpt-oss-120b')
    globalThis.fetch = (async () =>
      new Response(JSON.stringify({ data: [{ id: 'openai/gpt-oss-120b' }, { id: 'llama-3.3-70b-versatile' }] }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })) as unknown as typeof fetch
    await expect(resolveAssistantModel()).resolves.toBe('llama-3.3-70b-versatile')
  })

  test('exclusions never empty the pool — the best preference is retried', async () => {
    groqEnv()
    // A quota burst can exclude several models in one warm instance; when
    // every listed model is excluded, discovery falls back to the full
    // list rather than giving up entirely.
    invalidateDiscoveredModel('openai/gpt-oss-120b')
    invalidateDiscoveredModel('llama-3.3-70b-versatile')
    globalThis.fetch = (async () =>
      new Response(JSON.stringify({ data: [{ id: 'openai/gpt-oss-120b' }, { id: 'llama-3.3-70b-versatile' }] }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })) as unknown as typeof fetch
    await expect(resolveAssistantModel()).resolves.toBe('openai/gpt-oss-120b')
  })

  test('a pinned ZAI_MODEL skips discovery entirely', async () => {
    groqEnv()
    process.env.ZAI_MODEL = 'llama-3.1-8b-instant'
    globalThis.fetch = (async () => {
      throw new Error('must not be called')
    }) as unknown as typeof fetch
    await expect(resolveAssistantModel()).resolves.toBe('llama-3.1-8b-instant')
  })

  test('the discovery result is cached per process until invalidated', async () => {
    groqEnv()
    let calls = 0
    globalThis.fetch = (async () => {
      calls += 1
      return new Response(JSON.stringify({ data: [{ id: 'openai/gpt-oss-120b' }] }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    }) as unknown as typeof fetch
    await resolveAssistantModel()
    await resolveAssistantModel()
    expect(calls).toBe(1)
    invalidateDiscoveredModel()
    await resolveAssistantModel()
    expect(calls).toBe(2)
  })
})

describe('assistant config status (health check)', () => {
  const saved = ['ZAI_MODEL', 'ZAI_BASE_URL', 'ZAI_API_KEY', 'ZAI_CONFIG'].map(
    (name) => [name, process.env[name]] as const,
  )
  beforeEach(() => {
    for (const [name] of saved) delete process.env[name]
  })
  afterEach(() => {
    for (const [name, value] of saved) {
      if (value === undefined) delete process.env[name]
      else process.env[name] = value
    }
  })

  test('without credentials: configured false, nothing leaked', () => {
    const status = assistantConfigStatus()
    expect(status.configured).toBe(false)
    expect(status.source).toBe('none')
    expect(status.host).toBeNull()
  })

  test('with Groq credentials: host and resolved model, key never included', () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_secret'
    const status = assistantConfigStatus()
    expect(status.configured).toBe(true)
    expect(status.source).toBe('environment')
    expect(status.host).toBe('api.groq.com')
    expect(status.model).toBe('llama-3.3-70b-versatile')
    expect(JSON.stringify(status)).not.toContain('gsk_secret')
  })

  test('an explicit ZAI_MODEL is reported', () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_secret'
    process.env.ZAI_MODEL = 'openai/gpt-oss-120b'
    expect(assistantConfigStatus().model).toBe('openai/gpt-oss-120b')
  })
})

describe('session chat store', () => {
  test('keeps and clears a paper conversation independently', () => {
    resetChatStoreForTests()
    const keyA = '/papers/wph11-2020-jan-solved.pdf'
    const keyB = '/papers/wph02-2018-june-solved.pdf'
    setChat(keyA, [
      { role: 'user', content: 'Why is g 9.81?', mode: 'solved', page: 3, at: 1 },
      { role: 'assistant', content: 'Because the sheet says so.', at: 2 },
    ])
    setChat(keyB, [{ role: 'user', content: 'Question 4 please', mode: 'ms', page: 7, at: 3 }])
    expect(getChat(keyA)).toHaveLength(2)
    expect(getChat(keyB)).toHaveLength(1)
    clearChat(keyA)
    expect(getChat(keyA)).toHaveLength(0)
    expect(getChat(keyB)).toHaveLength(1)
    resetChatStoreForTests()
  })

  test('the library archives conversations; a new chat never destroys history', () => {
    resetChatStoreForTests()
    const href = '/papers/wph01-2019-june-solved.pdf'
    setChat(href, [
      { role: 'user', content: 'Solve question 16 part by part', mode: 'solved', page: 12, at: 10 },
      { role: 'assistant', content: 'the working', at: 11 },
    ])
    const library = listConversations()
    expect(library).toHaveLength(1)
    // The library label carries the paper identity and the first question.
    expect(library[0].code).toBe('WPH01/01')
    expect(library[0].session).toBe('June 2019')
    expect(library[0].title).toContain('Solve question 16')
    const archived = library[0]

    // A new conversation empties the pane but archives the old one.
    startNewChat(href)
    expect(getChat(href)).toHaveLength(0)
    expect(listConversations()).toHaveLength(1)
    expect(listConversations()[0].id).toBe(archived.id)

    setChat(href, [{ role: 'user', content: 'Explain the graph', at: 20 }])
    expect(listConversations()).toHaveLength(2)
    expect(listConversations()[0].title).toContain('Explain the graph') // newest first
    expect(getActiveConversation(href)?.title).toContain('Explain the graph')

    // Re-opening the archived conversation points the pane back at it.
    expect(openConversation(href, archived.id)).toBe(true)
    expect(getChat(href)[0].content).toBe('Solve question 16 part by part')

    // Deleting removes the conversation and its pointer.
    deleteConversation(archived.id)
    expect(listConversations()).toHaveLength(1)
    expect(getChat(href)).toHaveLength(0)
    resetChatStoreForTests()
  })

  test('labels a conversation from the caller when the paper is not in the catalogue', () => {
    resetChatStoreForTests()
    const href = '/papers/wph99-2099-june-solved.pdf'
    setChat(href, [{ role: 'user', content: 'Anything', at: 1 }], { code: 'WPH99/01', session: 'June 2099' })
    const convo = listConversations()[0] as Conversation
    expect(convo.code).toBe('WPH99/01')
    expect(convo.session).toBe('June 2099')
    resetChatStoreForTests()
  })

  test('sanitises malformed turns and caps the conversation length', () => {
    resetChatStoreForTests()
    const key = '/papers/wph11-2020-jan-solved.pdf'
    const many: ChatTurn[] = []
    for (let i = 0; i < 90; i++) {
      many.push({ role: i % 2 === 0 ? 'user' : 'assistant', content: `turn ${i}`, at: i })
    }
    many.push({ role: 'intruder', content: 'bad' } as unknown as ChatTurn)
    setChat(key, [...many, { role: 'user', content: '', at: 99 }])
    const stored = getChat(key)
    expect(stored.length).toBeLessThanOrEqual(80)
    expect(stored.every((t) => t.role === 'user' || t.role === 'assistant')).toBe(true)
    // Turn content is capped like the route caps it.
    setChat(key, [{ role: 'user', content: 'y'.repeat(9000), at: 1 }])
    expect(getChat(key)[0].content.length).toBeLessThanOrEqual(5000)
    resetChatStoreForTests()
  })

  test('serialises only role and content for the API, capped to the route limit', () => {
    resetChatStoreForTests()
    const turns: ChatTurn[] = []
    for (let i = 0; i < MAX_TURNS + 5; i++) {
      turns.push({ role: i % 2 === 0 ? 'user' : 'assistant', content: `t${i}`, mode: 'solved', page: 2, at: i })
    }
    turns.push({ role: 'user', content: 'final question', mode: 'blank', page: 5, at: 99 })
    const api = serializeForApi(turns)
    expect(api.length).toBe(MAX_TURNS)
    expect(api.at(-1)).toEqual({ role: 'user', content: 'final question' })
    expect(api.every((m) => Object.keys(m).length === 2)).toBe(true)
    resetChatStoreForTests()
  })
})

describe('streaming reveal and split (src/lib/assistant/reveal)', () => {
  test('safeReveal shows complete text when no math span is open', () => {
    const t = 'Plain text with **bold** and no math.'
    expect(safeReveal(t, t.length)).toBe(t)
    expect(safeReveal(t, 10)).toBe(t.slice(0, 10))
  })

  test('safeReveal hides an unclosed inline or display span', () => {
    expect(safeReveal('speed $v = 5', 12)).toBe('speed ')
    expect(safeReveal('working\n\n$$\ns = vt', 11)).toBe('working\n\n')
    expect(safeReveal('closed $v=5$ and open $a=2', 26)).toBe('closed $v=5$ and open ')
  })

  test('safeReveal releases the span once its closer arrives', () => {
    expect(safeReveal('speed $v = 5$ m/s', 17)).toBe('speed $v = 5$ m/s')
    expect(safeReveal('$$\ns = vt\n$$\ndone', 13)).toBe('$$\ns = vt\n$$\n')
  })

  test('safeReveal escapes and stale spans behave', () => {
    // Escaped dollar is not a delimiter.
    expect(safeReveal('cost \\$5 is $x', 14)).toBe('cost \\$5 is ')
    // A pathological stale span is shown raw instead of hiding everything.
    const stale = '$' + 'y'.repeat(700)
    expect(safeReveal(stale, stale.length)).toBe(stale)
  })

  test('safeReveal hides an unclosed rich tag and releases it when its closer arrives', () => {
    // A half-arrived <ans> must not flash as literal text.
    expect(safeReveal('the height <ans>3.4 cm', 21)).toBe('the height ')
    expect(safeReveal('the height <ans>3.4 cm</ans>', 28)).toBe('the height <ans>3.4 cm</ans>')
    // An open tag and an open math span: the earliest cut wins.
    expect(safeReveal('<given>value $x', 14)).toBe('')
  })

  test('a comparison in prose is never mistaken for a rich tag', () => {
    expect(safeReveal('t < 0.5 s is fine', 18)).toBe('t < 0.5 s is fine')
    expect(safeReveal('a <b and c <d', 14)).toBe('a <b and c <d')
  })

  test('splitStableTail keeps everything in the tail without a safe boundary', () => {
    expect(splitStableTail('one paragraph, no blank line')).toEqual({ stable: '', tail: 'one paragraph, no blank line' })
    expect(splitStableTail('')).toEqual({ stable: '', tail: '' })
  })

  test('splitStableTail splits at the latest paragraph boundary', () => {
    const t = 'First paragraph.\n\nSecond paragraph continues here.'
    const { stable, tail } = splitStableTail(t)
    expect(stable).toBe('First paragraph.\n\n')
    expect(tail).toBe('Second paragraph continues here.')
    expect(stable + tail).toBe(t)
  })

  test('splitStableTail never restarts a numbered list', () => {
    // A loose list (blank lines between items) offers no safe boundary at
    // all — every candidate is followed by another item, so the whole
    // answer stays in the tail and the numbering can never restart.
    const t = 'Working:\n\n1. first step\n\n2. second step\n\n3. third step'
    expect(splitStableTail(t)).toEqual({ stable: '', tail: t })
  })

  test('splitStableTail keeps display math with blank lines inside whole', () => {
    const t = 'Intro.\n\n$$\na = b\n\n c = d\n$$\n\nAfter.'
    const { stable, tail } = splitStableTail(t)
    // The latest safe boundary is after the environment closes: the whole
    // display block stays in one part, never split across the blank line
    // inside it.
    expect(stable).toBe('Intro.\n\n$$\na = b\n\n c = d\n$$\n\n')
    expect(tail).toBe('After.')
  })

  test('splitStableTail keeps fenced code with blank lines inside whole', () => {
    const t = 'Before.\n\n```text\nline one\n\nline two\n```\n\nAfter the fence.'
    const { stable, tail } = splitStableTail(t)
    // The fence (blank lines inside included) stays in one part; the only
    // safe boundary sits after it closes.
    expect(stable).toBe('Before.\n\n```text\nline one\n\nline two\n```\n\n')
    expect(tail).toBe('After the fence.')
  })

  test('splitStableTail refuses boundaries that continue blocks', () => {
    // A quote chain offers no safe boundary at all; indented code is never
    // taken as a boundary either — the latest safe split sits before the
    // block that leads into it.
    const quote = 'Intro\n\n> quoted\n\n> more quote'
    expect(splitStableTail(quote)).toEqual({ stable: '', tail: quote })
    const code = 'Intro\n\nplain\n\n    indented code'
    expect(splitStableTail(code)).toEqual({ stable: 'Intro\n\n', tail: 'plain\n\n    indented code' })
  })

  test('splitStableTail uses the latest safe boundary', () => {
    const t = 'P1.\n\nP2.\n\nP3.'
    const { stable, tail } = splitStableTail(t)
    expect(stable).toBe('P1.\n\nP2.\n\n')
    expect(tail).toBe('P3.')
  })

  test('safeReveal tracks the bracket delimiters the model sometimes emits', () => {
    // Unclosed \[…\] and \(…\) stay hidden, exactly like unclosed dollars.
    expect(safeReveal('falling \\[s = \\frac{1}{2}gt^2', 20)).toBe('falling ')
    expect(safeReveal('value \\(v = 5', 12)).toBe('value ')
    // Once the closer arrives the span is shown.
    const closed = '\\[s = 0.31\\ \\text{m}\\] done'
    expect(safeReveal(closed, closed.length)).toBe(closed)
    expect(safeReveal('\\(v = 5\\) m/s', 15)).toBe('\\(v = 5\\) m/s')
  })

  test('splitStableTail keeps bracket display math whole', () => {
    const t = 'Idea.\n\n\\[a = b\n\n c = d\n\\]\n\nAfter.'
    const { stable, tail } = splitStableTail(t)
    expect(stable).toBe('Idea.\n\n\\[a = b\n\n c = d\n\\]\n\n')
    expect(tail).toBe('After.')
  })
})

describe('math delimiter normalisation (src/lib/assistant/math)', () => {
  test('display \\[…\\] becomes $$…$$', () => {
    expect(normalizeMath('\\[h = \\frac{1}{2}gt^2\\]')).toBe('\n$$\nh = \\frac{1}{2}gt^2\n$$\n')
  })

  test('inline \\(…\\) becomes $…$', () => {
    expect(normalizeMath('use \\(v = u + at\\) here')).toBe('use $v = u + at$ here')
  })

  test('the mangled bracket form is repaired when it carries LaTeX commands', () => {
    const mangled = '[ 9.81\\ \\frac{\\text{m}}{\\text{s}^{2}}\\times 0.006889\\ \\text{s}^{2}=0.0676\\ \\text{m} ]'
    expect(normalizeMath(mangled)).toBe('\n$$\n9.81\\ \\frac{\\text{m}}{\\text{s}^{2}}\\times 0.006889\\ \\text{s}^{2}=0.0676\\ \\text{m}\n$$\n')
  })

  test('the mangled parenthesis form is repaired the same way', () => {
    expect(normalizeMath('Convert ((1\\ \\text{m}=100\\ \\text{cm})):')).toBe('Convert ($1\\ \\text{m}=100\\ \\text{cm}$):')
  })

  test('parentheses inside real math spans are never touched', () => {
    const display = '$$s = (0\\ \\text{m s}^{-1})(0.25\\ \\text{s}) + \\frac{1}{2}(9.81\\ \\text{m s}^{-2})(0.25\\ \\text{s})^2$$'
    expect(normalizeMath(display)).toBe(display)
    const inline = 'value $(0.25\\ \\text{s})^2$ here'
    expect(normalizeMath(inline)).toBe(inline)
  })

  test('prose brackets, links, currency and code fences are left alone', () => {
    expect(normalizeMath('see [the mark scheme] for details')).toBe('see [the mark scheme] for details')
    expect(normalizeMath('[label](https://example.com)')).toBe('[label](https://example.com)')
    expect(normalizeMath('cost \\$5 and $x$')).toBe('cost \\$5 and $x$')
    const code = '```\n\\[x = 1\\]\n```'
    expect(normalizeMath(code)).toBe(code)
  })

  test('normalisation is idempotent', () => {
    const once = normalizeMath('a \\[x^2\\] b \\(y\\) c')
    expect(normalizeMath(once)).toBe(once)
    expect(once).toContain('$$')
    expect(once).toContain('$y$')
    expect(once).not.toContain('\\[')
  })

  test('assistant history is normalised on its way to the model', () => {
    const parsed = parseAssistantRequest({
      href: '/papers/x.pdf',
      code: 'X',
      session: 'Y',
      mode: 'solved',
      currentPage: 1,
      messages: [
        { role: 'assistant', content: 'old answer \\[E = mc^2\\]' },
        { role: 'user', content: 'again?' },
      ],
    })
    expect(parsed.ok).toBe(true)
    if (!parsed.ok) return
    expect(parsed.value.messages[0].content).toContain('$$')
    expect(parsed.value.messages[0].content).not.toContain('\\[')
    expect(parsed.value.messages[1].content).toBe('again?')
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
    expect(system).toContain('--- TEXT OF THE OFFICIAL MARK SCHEME')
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
    expect(system).toBeTruthy()
    if (!system) return
    const flat = system.replace(/\s+/g, ' ')
    for (const rule of [
      'not in the text I have for this paper',
      'NEVER invent',
      'Beyond the document text:',
      'cannot see the student',
      'Stay consistent',
      'official mark scheme',
    ]) {
      expect(flat).toContain(rule)
    }
  })

  test('always feeds the agent docs, the reference pack and the teaching contract', () => {
    const system = buildAssistantSystem({ code: 'WPH11/01', session: 'January 2020', mode: 'solved', currentPage: 17, texts })
    expect(system).toBeTruthy()
    if (!system) return
    const flat = system.replace(/\s+/g, ' ')
    // The five identity fences ride every request, before the documents.
    for (const fence of ['--- WHO YOU ARE ---', '--- HOW YOU TEACH ---', '--- HOW YOU CONVERSE ---', '--- HOW YOU WRITE ---', '--- GROUNDING RULES ---']) {
      expect(system).toContain(fence)
    }
    // The formulae sheet and the mark-scheme conventions ride every request.
    expect(system).toContain('--- REFERENCE MATERIAL (always available) ---')
    expect(system).toContain('g = 9.81')
    expect(system).toContain('How to read an Edexcel mark scheme')
    // The teaching side: state the question as it is, the what-we-know
    // inventory, every equation built from scratch, define every symbol —
    // the reasons the student asks despite holding a solved paper.
    expect(flat).toContain('unpacked one line at a time')
    expect(flat).toContain('State the question as it is')
    expect(flat).toContain('One part at a time')
    expect(flat).toContain('word-meaning and unit')
    expect(flat).toContain('one operation per line')
    expect(flat).toContain('how the marks are actually awarded')
    expect(flat).toContain('$h = \\frac{1}{2}gt^2$')
    // The conversation side: instructions followed, repetition refused.
    expect(flat).toContain('The latest instruction wins')
    expect(flat).toContain('Never repeat yourself')
    // Two kinds of material, and the fence between their claims.
    expect(system).toContain('REFERENCE MATERIAL')
    expect(system).toContain('THE OPENED DOCUMENTS')
  })

  test('distinguishes reference material from document claims', () => {
    const system = buildAssistantSystem({ code: 'X', session: 'Y', mode: 'solved', currentPage: 1, texts })
    expect(system).toBeTruthy()
    if (!system) return
    expect(system).toContain('Only these can support a claim about THIS paper')
    // The documents still sit between their own fences after the pack.
    expect(system.indexOf('--- END OF REFERENCE MATERIAL ---')).toBeLessThan(
      system.indexOf('--- TEXT OF THE SOLVED PAPER'),
    )
  })
})

describe('rich text tags (src/lib/assistant/rich)', () => {
  const render = (markdown: string): string =>
    renderToStaticMarkup(
      ReactMarkdown({
        children: markdown,
        remarkPlugins: [remarkGfm, remarkRichText],
      }) as never,
    )

  test('renders the five tags as coloured spans and a real mark', () => {
    const html = render('a <given>u = 0</given> b <mark>key</mark> c <ans>3.4</ans> d <want>h</want> e <ms>quote</ms>')
    expect(html).toContain('r-assistant__hl--given')
    expect(html).toContain('r-assistant__hl--want')
    expect(html).toContain('r-assistant__hl--ans')
    expect(html).toContain('r-assistant__hl--ms')
    expect(html).toContain('<mark class="r-assistant__hl r-assistant__hl--mark">')
    expect(html).not.toContain('<given>')
    expect(html).not.toContain('&lt;given&gt;')
  })

  test('keeps inner markdown parsed inside a tag', () => {
    const html = render('<ans>**3.4 cm**</ans>')
    expect(html).toContain('<strong>3.4 cm</strong>')
    expect(html).toContain('r-assistant__hl--ans')
  })

  test('drops unclosed tags gracefully instead of showing them literally', () => {
    const html = render('value <want>42 unknown')
    expect(html).not.toContain('<want>')
    expect(html).not.toContain('&lt;want&gt;')
    expect(html).toContain('value')
    expect(html).toContain('42 unknown')
  })

  test('a comparison in prose is never wrapped or eaten', () => {
    const html = render('t < 0.5 s is fine')
    expect(html).toContain('t &lt; 0.5 s is fine')
  })
})
