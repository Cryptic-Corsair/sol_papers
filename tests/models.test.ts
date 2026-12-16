/*
 * Unit tests for the assistant's four-model registry and its contracts
 * (bun test).
 *
 * These pin the mechanics the multi-model system stands on: exactly the
 * four supported models with Qwen 3.8 27B as the default, the model →
 * provider → API-model mapping (verified against the providers' current
 * documentation), the server-side allowlist refusing anything the browser
 * is not allowed to send, the persisted preference surviving reloads with
 * retired ids falling back to the default, and the provider routing
 * (Groq via ZAI_*, Google via GEMINI_API_KEY) never leaking credentials
 * or forwarding Z.ai-only fields. External API calls are mocked — no
 * test here touches a real provider or consumes quota.
 */

import { afterEach, beforeEach, describe, expect, test } from 'bun:test'
import { parseAssistantRequest } from '../src/lib/assistant/context'
import {
  ASSISTANT_MODELS,
  DEFAULT_MODEL_ID,
  getModel,
  isAssistantModelId,
  resolveModelSelection,
} from '../src/lib/assistant/models'
import { loadAssistantPrefs, PREFS_KEY, saveAssistantPrefs } from '../src/lib/assistant/prefs'
import {
  clearProviderClientsForTests,
  describeProviderFailure,
  GeminiNotConfiguredError,
  getProviderClient,
  GOOGLE_OPENAI_BASE_URL,
  providerConfigured,
  providerRequestFields,
} from '../src/lib/assistant/zai'

function validBody(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    href: '/papers/wph11-2020-jan-solved.pdf',
    code: 'WPH11/01',
    session: 'January 2020',
    mode: 'solved',
    currentPage: 3,
    messages: [{ role: 'user', content: 'Question 2 please' }],
    ...extra,
  }
}

describe('assistant model registry', () => {
  test('exposes exactly the four supported models in priority order', () => {
    expect(ASSISTANT_MODELS.map((m) => m.id)).toEqual([
      'qwen-3.8-27b',
      'gemini-3.8-flash',
      'gemini-4-hydrogen',
      'gpt-oss-120b',
    ])
  })

  test('Qwen 3.8 27B is the primary and default model', () => {
    expect(DEFAULT_MODEL_ID).toBe('qwen-3.8-27b')
    const def = getModel(DEFAULT_MODEL_ID)
    expect(def.label).toBe('Qwen 3.8 27B')
    expect(def.default).toBe(true)
    // A reader with no selection (or an old client) resolves to it.
    const resolved = resolveModelSelection(undefined)
    expect(resolved.ok).toBe(true)
    if (resolved.ok) expect(resolved.value.id).toBe('qwen-3.8-27b')
  })

  test('maps each model to its declared provider', () => {
    expect(getModel('qwen-3.8-27b').provider).toBe('groq')
    expect(getModel('gpt-oss-120b').provider).toBe('groq')
    expect(getModel('gemini-3.8-flash').provider).toBe('google')
    expect(getModel('gemini-4-hydrogen').provider).toBe('google')
  })

  test('uses the API model ids the providers currently document', () => {
    expect(getModel('qwen-3.8-27b').apiModel).toBe('qwen/qwen3.8-27b')
    expect(getModel('gpt-oss-120b').apiModel).toBe('openai/gpt-oss-120b')
    expect(getModel('gemini-3.8-flash').apiModel).toBe('gemini-3.8-flash')
    expect(getModel('gemini-4-hydrogen').apiModel).toBe('gemini-4-hydrogen')
    // Groq's org-prefixed names never leak into the client contract.
    expect(ASSISTANT_MODELS.every((m) => !m.id.includes('/'))).toBe(true)
  })

  test('every model carries selector data: label, provider label, description', () => {
    for (const m of ASSISTANT_MODELS) {
      expect(m.label.length).toBeGreaterThan(2)
      expect(['Groq', 'Google Gemini']).toContain(m.providerLabel)
      expect(m.description.length).toBeGreaterThan(15)
    }
    // Exactly one default; all four remain independently selectable.
    expect(ASSISTANT_MODELS.filter((m) => m.default)).toHaveLength(1)
    expect(new Set(ASSISTANT_MODELS.map((m) => m.id)).size).toBe(4)
  })

  test('unknown or retired ids are refused, never guessed or substituted', () => {
    expect(resolveModelSelection('llama-3.3-70b-versatile').ok).toBe(false)
    expect(resolveModelSelection('gpt-4').ok).toBe(false)
    expect(resolveModelSelection('').ok).toBe(false)
    expect(resolveModelSelection(42).ok).toBe(false)
    expect(resolveModelSelection({ id: 'qwen-3.8-27b' }).ok).toBe(false)
    expect(isAssistantModelId('qwen/qwen3.8-27b')).toBe(false)
  })
})

describe('model selection in the request contract', () => {
  test('a request without a model resolves to the default (Qwen 3.8 27B)', () => {
    const parsed = parseAssistantRequest(validBody())
    expect(parsed.ok).toBe(true)
    if (parsed.ok) {
      expect(parsed.value.model.id).toBe('qwen-3.8-27b')
      expect(parsed.value.model.apiModel).toBe('qwen/qwen3.8-27b')
      expect(parsed.value.model.provider).toBe('groq')
    }
  })

  test('each of the four selections rides validation to the right provider and API model', () => {
    for (const m of ASSISTANT_MODELS) {
      const parsed = parseAssistantRequest(validBody({ model: m.id }))
      expect(parsed.ok).toBe(true)
      if (parsed.ok) {
        expect(parsed.value.model.id).toBe(m.id)
        expect(parsed.value.model.provider).toBe(m.provider)
        expect(parsed.value.model.apiModel).toBe(m.apiModel)
      }
    }
  })

  test('an invalid model selection is refused before any provider is contacted', () => {
    for (const bad of ['llama-3.3-70b-versatile', 'gpt-4', '', '  ', 7, true, {}]) {
      const parsed = parseAssistantRequest(validBody({ model: bad }))
      expect(parsed.ok).toBe(false)
      if (!parsed.ok) expect(parsed.error).toBe('Unknown model selection')
    }
  })

  test('conversation history rides along unchanged with any model choice', () => {
    const parsed = parseAssistantRequest(
      validBody({
        model: 'gemini-4-hydrogen',
        messages: [
          { role: 'assistant', content: 'Earlier answer.' },
          { role: 'user', content: 'Go on about question 5.' },
        ],
      }),
    )
    expect(parsed.ok).toBe(true)
    if (parsed.ok) {
      expect(parsed.value.messages).toHaveLength(2)
      expect(parsed.value.messages[0]).toEqual({ role: 'assistant', content: 'Earlier answer.' })
      expect(parsed.value.messages[1].content).toBe('Go on about question 5.')
    }
  })
})

describe('assistant prefs (persisted model choice)', () => {
  interface FakeWindow {
    localStorage: { getItem(k: string): string | null; setItem(k: string, v: string): void; removeItem(k: string): void }
  }

  function withFakeWindow(): Map<string, string> {
    const store = new Map<string, string>()
    ;(globalThis as Record<string, unknown>).window = {
      localStorage: {
        getItem: (k: string) => store.get(k) ?? null,
        setItem: (k: string, v: string) => void store.set(k, v),
        removeItem: (k: string) => void store.delete(k),
      },
    } satisfies FakeWindow
    return store
  }

  function withoutFakeWindow(): void {
    delete (globalThis as Record<string, unknown>).window
  }

  afterEach(() => withoutFakeWindow())

  test('without storage, the defaults stand (Qwen 3.8 27B, standard width)', () => {
    expect(loadAssistantPrefs()).toEqual({ width: 400, model: 'qwen-3.8-27b' })
  })

  test('a chosen model is saved and restored', () => {
    const store = withFakeWindow()
    saveAssistantPrefs({ model: 'gemini-3.8-flash' })
    expect(loadAssistantPrefs().model).toBe('gemini-3.8-flash')
    expect(loadAssistantPrefs().width).toBe(400)
    saveAssistantPrefs({ width: 620 })
    expect(loadAssistantPrefs()).toEqual({ width: 620, model: 'gemini-3.8-flash' })
    expect(JSON.parse(store.get(PREFS_KEY)!)).toEqual({ width: 620, model: 'gemini-3.8-flash' })
  })

  test('a record from the previous build (width only) still loads', () => {
    withFakeWindow()
    ;((globalThis as Record<string, unknown>).window as FakeWindow).localStorage.setItem(
      PREFS_KEY,
      JSON.stringify({ width: 560 }),
    )
    expect(loadAssistantPrefs()).toEqual({ width: 560, model: 'qwen-3.8-27b' })
  })

  test('an invalid or retired saved model id falls back to the new default', () => {
    const store = withFakeWindow()
    store.set(PREFS_KEY, JSON.stringify({ width: 500, model: 'llama-3.3-70b-versatile' }))
    expect(loadAssistantPrefs()).toEqual({ width: 500, model: 'qwen-3.8-27b' })
    store.set(PREFS_KEY, JSON.stringify({ model: 'gpt-4' }))
    expect(loadAssistantPrefs()).toEqual({ width: 400, model: 'qwen-3.8-27b' })
    store.set(PREFS_KEY, 'not json at all')
    expect(loadAssistantPrefs()).toEqual({ width: 400, model: 'qwen-3.8-27b' })
  })
})

describe('provider routing (groq / google)', () => {
  const saved = ['ZAI_MODEL', 'ZAI_BASE_URL', 'ZAI_API_KEY', 'ZAI_CONFIG', 'GEMINI_API_KEY'].map(
    (name) => [name, process.env[name]] as const,
  )
  const realFetch = globalThis.fetch
  beforeEach(() => {
    for (const [name] of saved) delete process.env[name]
    clearProviderClientsForTests()
  })
  afterEach(() => {
    globalThis.fetch = realFetch
    clearProviderClientsForTests()
    for (const [name, value] of saved) {
      if (value === undefined) delete process.env[name]
      else process.env[name] = value
    }
  })

  function stubFetch(collector: Array<{ url: string; init: RequestInit }>): void {
    globalThis.fetch = (async (url: unknown, init: RequestInit = {}) => {
      collector.push({ url: String(url), init })
      return new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } })
    }) as typeof fetch
  }

  test('groq models ride the existing ZAI_* credentials and get the registry API model', async () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client, wantsExplicitModel } = await getProviderClient('groq')
    expect(wantsExplicitModel).toBe(true)
    await client.chat.completions.create({ model: getModel('gpt-oss-120b').apiModel, messages: [] })
    expect(seen).toHaveLength(1)
    expect(seen[0].url).toBe('https://api.groq.com/openai/v1/chat/completions')
    expect(new Headers(seen[0].init.headers).get('Authorization')).toBe('Bearer gsk_test')
    expect(JSON.parse(seen[0].init.body as string).model).toBe('openai/gpt-oss-120b')
  })

  test('google models ride GEMINI_API_KEY against the Gemini OpenAI-compatible endpoint', async () => {
    process.env.GEMINI_API_KEY = 'AIza_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client, wantsExplicitModel } = await getProviderClient('google')
    expect(wantsExplicitModel).toBe(true)
    await client.chat.completions.create({
      model: getModel('gemini-4-hydrogen').apiModel,
      messages: [],
      thinking: { type: 'disabled' },
      temperature: 0.35,
    })
    expect(seen).toHaveLength(1)
    expect(seen[0].url).toBe(GOOGLE_OPENAI_BASE_URL + '/chat/completions')
    expect(new Headers(seen[0].init.headers).get('Authorization')).toBe('Bearer AIza_test')
    const body = JSON.parse(seen[0].init.body as string) as Record<string, unknown>
    expect(body.model).toBe('gemini-4-hydrogen')
    // Groq/Z.ai-specific request fields never reach Gemini.
    expect(body.thinking).toBeUndefined()
    expect(body.temperature).toBe(0.35)
  })

  test('missing GEMINI_API_KEY is a clear configuration error, not a crash', async () => {
    expect(providerConfigured('google')).toBe(false)
    await expect(getProviderClient('google')).rejects.toBeInstanceOf(GeminiNotConfiguredError)
  })

  test('provider configuration flags never expose secrets and follow the environment', () => {
    expect(providerConfigured('groq')).toBe(false)
    expect(providerConfigured('google')).toBe(false)
    process.env.GEMINI_API_KEY = 'AIza_x'
    expect(providerConfigured('google')).toBe(true)
    expect(providerConfigured('groq')).toBe(false)
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_x'
    expect(providerConfigured('groq')).toBe(true)
  })

  test('gemini failures are diagnosed with the right variable name', () => {
    const msg = describeProviderFailure(
      'API request failed with status 403: {"error":{"message":"Forbidden"}}',
      { provider: 'google' },
    )
    expect(msg).toContain('HTTP 403')
    expect(msg).toContain('GEMINI_API_KEY')
    expect(msg).toContain('Forbidden')
  })

  test('gemini 429s stay with the route\'s dedicated quota message', () => {
    expect(describeProviderFailure('API request failed with status 429: RESOURCE_EXHAUSTED', { provider: 'google' })).toBeNull()
  })

  test('a Groq org-level model block reads as an unavailable model, not bad credentials', () => {
    // Groq reports org-disabled models with HTTP 403 — without this
    // classification the reader would be told to check the API key, which
    // is not the problem.
    const msg = describeProviderFailure(
      'API request failed with status 403: {"error":{"message":"The model `qwen/qwen3.8-27b` is blocked at the organization level. Please have the org admin enable this model in the org settings at https://console.groq.com/settings/limits"}}',
      { provider: 'groq' },
    )
    expect(msg).toContain('not available')
    expect(msg).toContain('Pick another model')
  })

  test('google requests bound thinking via reasoning_effort; groq requests carry no extra shaping', () => {
    // Gemini is a thinking model — left at its default effort it can spend
    // longer reasoning than a serverless function allows before the first
    // streamed token (observed live as FUNCTION_INVOCATION_TIMEOUT).
    expect(providerRequestFields('google')).toEqual({ reasoning_effort: 'low' })
    expect(providerRequestFields('groq')).toEqual({})
  })

  test('the client forwards an abort signal so the first-byte watchdog can cut off slow providers', async () => {
    process.env.GEMINI_API_KEY = 'AIza_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client } = await getProviderClient('google')
    const signal = new AbortController().signal
    await client.chat.completions.create({ model: 'gemini-3.8-flash', messages: [] }, { signal })
    expect(seen).toHaveLength(1)
    expect(seen[0].init.signal).toBe(signal)
  })
})
