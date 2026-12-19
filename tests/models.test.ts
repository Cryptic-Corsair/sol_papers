/*
 * Unit tests for the assistant's model registry and its contracts
 * (bun test).
 *
 * These pin the mechanics the multi-model system stands on: exactly the
 * six supported models with Qwen 3.8 27B as the default, the model →
 * provider → API-model mapping (verified against the providers' current
 * documentation), the codenames the selector shows, the server-side
 * allowlist refusing anything the browser is not allowed to send, the
 * persisted preference surviving reloads with retired ids falling back
 * to the default, the provider routing (Groq via ZAI_* plus the SDK file
 * fallback locally, OpenRouter via OPENROUTER_API_KEY) never leaking
 * credentials or forwarding Z.ai-only fields, and the per-model tuning
 * (generation fields + teaching checklist) every request carries.
 * External API calls are mocked — no test here touches a real provider
 * or consumes quota.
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
  AssistantNotConfiguredError,
  clearProviderClientsForTests,
  describeProviderFailure,
  getProviderClient,
  missingCredentialMessage,
  providerConfigured,
} from '../src/lib/assistant/zai'
import { modelRequestFields, modelSystemAddendum, completionBudgetFields, MAX_COMPLETION_TOKENS } from '../src/lib/assistant/tuning'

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
  test('exposes exactly the six supported models in priority order', () => {
    expect(ASSISTANT_MODELS.map((m) => m.id)).toEqual([
      'qwen-3.8-27b',
      'gpt-oss-120b',
      'gemma-4-31b',
      'nemotron-3-ultra',
      'glm-5.3',
      'intellect-4',
    ])
  })

  test('the retired Gemini pair stays retired', () => {
    // Removed because their thinking phase blew past the deployment's
    // invocation timeout and their answers ignored the house method.
    expect(isAssistantModelId('gemini-3.8-flash')).toBe(false)
    expect(isAssistantModelId('gemini-4-hydrogen')).toBe(false)
    // And the Google plumbing is gone with them.
    expect(resolveModelSelection('gemini-3.8-flash').ok).toBe(false)
    expect(resolveModelSelection('gemini-4-hydrogen').ok).toBe(false)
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
    expect(getModel('gemma-4-31b').provider).toBe('openrouter')
    expect(getModel('nemotron-3-ultra').provider).toBe('openrouter')
    expect(getModel('glm-5.3').provider).toBe('openrouter')
    expect(getModel('intellect-4').provider).toBe('openrouter')
  })

  test('uses the API model ids the providers currently document', () => {
    expect(getModel('qwen-3.8-27b').apiModel).toBe('qwen/qwen3.8-27b')
    expect(getModel('gpt-oss-120b').apiModel).toBe('openai/gpt-oss-120b')
    // OpenRouter's free-tier endpoints (verified on openrouter.ai).
    expect(getModel('gemma-4-31b').apiModel).toBe('google/gemma-4-31b-it:free')
    expect(getModel('nemotron-3-ultra').apiModel).toBe('nvidia/nemotron-3-ultra-550b-a55b:free')
    expect(getModel('glm-5.3').apiModel).toBe('z-ai/glm-5.3:free')
    expect(getModel('intellect-4').apiModel).toBe('prime-intellect/intellect-4:free')
    // Groq's org-prefixed names never leak into the client contract.
    expect(ASSISTANT_MODELS.every((m) => !m.id.includes('/'))).toBe(true)
  })

  test('every model carries selector data: codename, label, provider label, description', () => {
    for (const m of ASSISTANT_MODELS) {
      expect(m.label.length).toBeGreaterThan(2)
      expect(m.codename.length).toBeGreaterThan(2)
      expect(m.description.length).toBeGreaterThan(15)
      expect(m.providerLabel).toBe(m.provider === 'openrouter' ? 'OpenRouter' : 'Groq')
    }
    // The selector presents coworkers, never model strings.
    expect(ASSISTANT_MODELS.map((m) => m.codename)).toEqual(['Study', 'Focus', 'Drill', 'Probe', 'Mentor', 'Sage'])
    // Exactly one default; all six remain independently selectable.
    expect(ASSISTANT_MODELS.filter((m) => m.default)).toHaveLength(1)
    expect(new Set(ASSISTANT_MODELS.map((m) => m.id)).size).toBe(6)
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

  test('each selection rides validation to the right provider and API model', () => {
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
    for (const bad of ['llama-3.3-70b-versatile', 'gemini-3.8-flash', 'gpt-4', '', '  ', 7, true, {}]) {
      const parsed = parseAssistantRequest(validBody({ model: bad }))
      expect(parsed.ok).toBe(false)
      if (!parsed.ok) expect(parsed.error).toBe('Unknown model selection')
    }
  })

  test('conversation history rides along unchanged with any model choice', () => {
    const parsed = parseAssistantRequest(
      validBody({
        model: 'gpt-oss-120b',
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
    saveAssistantPrefs({ model: 'gpt-oss-120b' })
    expect(loadAssistantPrefs().model).toBe('gpt-oss-120b')
    expect(loadAssistantPrefs().width).toBe(400)
    saveAssistantPrefs({ width: 620 })
    expect(loadAssistantPrefs()).toEqual({ width: 620, model: 'gpt-oss-120b' })
    expect(JSON.parse(store.get(PREFS_KEY)!)).toEqual({ width: 620, model: 'gpt-oss-120b' })
  })

  test('a record from the previous build (width only) still loads', () => {
    withFakeWindow()
    ;((globalThis as Record<string, unknown>).window as FakeWindow).localStorage.setItem(
      PREFS_KEY,
      JSON.stringify({ width: 560 }),
    )
    expect(loadAssistantPrefs()).toEqual({ width: 560, model: 'qwen-3.8-27b' })
  })

  test('an invalid or retired saved model id falls back to the default', () => {
    // Includes the retired Gemini ids: a browser that saved one before
    // the retirement must not ride it into the next request.
    const store = withFakeWindow()
    store.set(PREFS_KEY, JSON.stringify({ width: 500, model: 'gemini-3.8-flash' }))
    expect(loadAssistantPrefs()).toEqual({ width: 500, model: 'qwen-3.8-27b' })
    store.set(PREFS_KEY, JSON.stringify({ width: 500, model: 'llama-3.3-70b-versatile' }))
    expect(loadAssistantPrefs()).toEqual({ width: 500, model: 'qwen-3.8-27b' })
    store.set(PREFS_KEY, JSON.stringify({ model: 'gpt-4' }))
    expect(loadAssistantPrefs()).toEqual({ width: 400, model: 'qwen-3.8-27b' })
    store.set(PREFS_KEY, 'not json at all')
    expect(loadAssistantPrefs()).toEqual({ width: 400, model: 'qwen-3.8-27b' })
  })
})

describe('provider routing (groq / openrouter / local SDK fallback)', () => {
  const saved = ['ZAI_MODEL', 'ZAI_BASE_URL', 'ZAI_API_KEY', 'ZAI_CONFIG', 'OPENROUTER_API_KEY', 'OPENROUTER_BASE_URL'].map(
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

  test('models ride the existing ZAI_* credentials and get the registry API model', async () => {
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

  test('OpenRouter models ride OPENROUTER_API_KEY at the fixed endpoint, with app headers and no Z.ai fields', async () => {
    process.env.OPENROUTER_API_KEY = 'sk-or-test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client, wantsExplicitModel } = await getProviderClient('openrouter')
    expect(wantsExplicitModel).toBe(true)
    await client.chat.completions.create({
      model: getModel('glm-5.3').apiModel,
      messages: [],
      thinking: { type: 'disabled' },
    })
    expect(seen).toHaveLength(1)
    expect(seen[0].url).toBe('https://openrouter.ai/api/v1/chat/completions')
    const headers = new Headers(seen[0].init.headers)
    expect(headers.get('Authorization')).toBe('Bearer sk-or-test')
    expect(headers.get('X-Title')).toBe('Solved Papers')
    expect(headers.get('HTTP-Referer')).toBe('https://solved-papers.vercel.app')
    const body = JSON.parse(seen[0].init.body as string) as Record<string, unknown>
    expect(body.model).toBe('z-ai/glm-5.3:free')
    expect(body.thinking).toBeUndefined()
  })

  test('an OpenRouter model without a key is refused honestly, never substituted', async () => {
    delete process.env.OPENROUTER_API_KEY
    expect(providerConfigured('openrouter')).toBe(false)
    let caught: unknown = null
    try {
      await getProviderClient('openrouter')
    } catch (err) {
      caught = err
    }
    expect(caught).toBeInstanceOf(AssistantNotConfiguredError)
    expect((caught as AssistantNotConfiguredError).provider).toBe('openrouter')
  })

  test('mistyped base URLs are normalized before the wire', async () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1/'
    process.env.ZAI_API_KEY = 'gsk_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client } = await getProviderClient()
    await client.chat.completions.create({ model: 'x', messages: [] })
    expect(seen[0].url).toBe('https://api.groq.com/openai/v1/chat/completions')
  })

  test('Z.ai-only fields are stripped for Groq, kept for a Z.ai host', async () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client } = await getProviderClient()
    await client.chat.completions.create({ thinking: { type: 'disabled' }, temperature: 0.35, messages: [] })
    const body = JSON.parse(seen[0].init.body as string) as Record<string, unknown>
    expect(body.thinking).toBeUndefined()
    expect(body.temperature).toBe(0.35)
    // A Z.ai gateway (the local GLM preview) keeps the field the SDK sends.
    process.env.ZAI_BASE_URL = 'https://api.z.ai/api/paas/v4'
    clearProviderClientsForTests()
    const zaiSeen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(zaiSeen)
    const zai = await getProviderClient()
    await zai.client.chat.completions.create({ thinking: { type: 'disabled' }, messages: [] })
    expect(JSON.parse(zaiSeen[0].init.body as string).thinking).toEqual({ type: 'disabled' })
  })

  test('provider configuration flags never expose secrets and follow the environment', () => {
    expect(providerConfigured('groq')).toBe(false)
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_x'
    expect(providerConfigured('groq')).toBe(true)
    expect(providerConfigured('openrouter')).toBe(false)
    process.env.OPENROUTER_API_KEY = 'sk-or-x'
    expect(providerConfigured('openrouter')).toBe(true)
  })

  test('failures are diagnosed with the right variable name', () => {
    const msg = describeProviderFailure('API request failed with status 403: {"error":{"message":"Forbidden"}}')
    expect(msg).toContain('HTTP 403')
    expect(msg).toContain('ZAI_API_KEY')
    expect(msg).toContain('Forbidden')
    // The same body on OpenRouter names OpenRouter's variable instead.
    const orMsg = describeProviderFailure(
      'API request failed with status 401: {"error":{"message":"No auth credentials found"}}',
      'openrouter',
    )
    expect(orMsg).toContain('HTTP 401')
    expect(orMsg).toContain('OPENROUTER_API_KEY')
  })

  test('a missing credential names the variable that must be added', () => {
    expect(missingCredentialMessage('groq')).toContain('ZAI_BASE_URL')
    const orMsg = missingCredentialMessage('openrouter')
    expect(orMsg).toContain('OPENROUTER_API_KEY')
    expect(orMsg).toContain('openrouter.ai/keys')
  })

  test('429s stay with the route\'s dedicated quota message', () => {
    expect(describeProviderFailure('API request failed with status 429: RESOURCE_EXHAUSTED')).toBeNull()
  })

  test('a Groq org-level model block reads as an unavailable model, not bad credentials', () => {
    // Groq reports org-disabled models with HTTP 403 — without this
    // classification the reader would be told to check the API key, which
    // is not the problem.
    const msg = describeProviderFailure(
      'API request failed with status 403: {"error":{"message":"The model `qwen/qwen3.8-27b` is blocked at the organization level. Please have the org admin enable this model in the org settings at https://console.groq.com/settings/limits"}}',
    )
    expect(msg).toContain('not available')
    expect(msg).toContain('Pick another model')
  })

  test('the client forwards an abort signal so the first-byte watchdog can cut off slow providers', async () => {
    process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
    process.env.ZAI_API_KEY = 'gsk_test'
    const seen: Array<{ url: string; init: RequestInit }> = []
    stubFetch(seen)
    const { client } = await getProviderClient()
    const signal = new AbortController().signal
    await client.chat.completions.create({ model: 'openai/gpt-oss-120b', messages: [] }, { signal })
    expect(seen).toHaveLength(1)
    expect(seen[0].init.signal).toBe(signal)
  })
})

describe('per-model tuning (the finetune layer)', () => {
  test('the reasoning model is bounded and sampled at its family settings; the instruct model is not', () => {
    // GPT-OSS left at its default effort can spend longer thinking than a
    // serverless function allows before the first streamed token; below
    // temperature 1.0 the family loops and repeats.
    expect(modelRequestFields(getModel('gpt-oss-120b'))).toEqual({
      reasoning_effort: 'medium',
      top_p: 1.0,
      temperature: 1.0,
    })
    expect(modelRequestFields(getModel('qwen-3.8-27b'))).toEqual({ top_p: 0.95 })
    // GLM 5.3 reasons always-on: effort pinned below its 'max' default
    // (the first-byte watchdog) with reasoning-safe sampling.
    expect(modelRequestFields(getModel('glm-5.3'))).toEqual({
      reasoning: { effort: 'high' },
      temperature: 0.6,
      top_p: 0.95,
    })
    // Nemotron 3 Ultra: the same reasoning-model discipline.
    expect(modelRequestFields(getModel('nemotron-3-ultra'))).toEqual({
      reasoning: { effort: 'medium' },
      temperature: 0.6,
      top_p: 0.95,
    })
    // INTELLECT-4: a reasoning model too — the same discipline as
    // Nemotron, effort bounded for the first-byte watchdog.
    expect(modelRequestFields(getModel('intellect-4'))).toEqual({
      reasoning: { effort: 'medium' },
      temperature: 0.6,
      top_p: 0.95,
    })
    // Gemma 4's optional thinking phase is switched OFF explicitly.
    expect(modelRequestFields(getModel('gemma-4-31b'))).toEqual({
      reasoning: { enabled: false },
      top_p: 0.95,
    })
  })

  test('the completion budget rides only the explicit-model path and survives knob rejections', () => {
    // The provider's ~1,024-token default cap is what cut reasoning-model
    // answers short ("can't even finish").
    expect(completionBudgetFields(getModel('qwen-3.8-27b'), true)).toEqual({ max_completion_tokens: MAX_COMPLETION_TOKENS })
    expect(completionBudgetFields(getModel('qwen-3.8-27b'), false)).toEqual({})
    // The budget is NOT part of the droppable tuning knobs.
    expect(modelRequestFields(getModel('gpt-oss-120b'))).not.toHaveProperty('max_completion_tokens')
    expect(MAX_COMPLETION_TOKENS).toBeGreaterThanOrEqual(8_000)
  })

  test('the completion budget shrinks with the prompt so prompt + answer fit the free-tier minute', () => {
    // Groq's free tier: 8,000 tokens per minute, prompt AND generated
    // tokens alike. A fat constant budget re-refuses rich contexts as
    // "request too large" — the follow-up killer. The budget clamps to
    // what the window has left (measured ≈3.9 chars/token).
    const small = completionBudgetFields(getModel('qwen-3.8-27b'), true, 12_000) // ≈3.1k tokens prompt
    expect(small.max_completion_tokens).toBeGreaterThan(1_024)
    expect(small.max_completion_tokens).toBe(8_000 - Math.ceil(12_000 / 3.9) - 400)
    // A huge prompt clamps at the floor, never zero or negative: an answer
    // that cannot finish a part is worse than one that stops honestly.
    const huge = completionBudgetFields(getModel('qwen-3.8-27b'), true, 60_000)
    expect(huge.max_completion_tokens).toBe(1_024)
  })

  test('OpenRouter models get a plain max_tokens ceiling, never the Groq TPM clamp', () => {
    // OpenRouter's free tier limits REQUESTS (≈20/min, 50/day per model),
    // not per-minute tokens, and its models carry 256K–1M contexts — the
    // ladder handles size. The ceiling stays for the 60s serverless window.
    expect(completionBudgetFields(getModel('glm-5.3'), true)).toEqual({ max_tokens: MAX_COMPLETION_TOKENS })
    expect(completionBudgetFields(getModel('gemma-4-31b'), true, 60_000)).toEqual({ max_tokens: MAX_COMPLETION_TOKENS })
    expect(completionBudgetFields(getModel('nemotron-3-ultra'), false)).toEqual({})
    expect(completionBudgetFields(getModel('intellect-4'), true)).toEqual({ max_tokens: MAX_COMPLETION_TOKENS })
  })

  test('every model carries a checklist addendum that names its failure mode', () => {
    for (const m of ASSISTANT_MODELS) {
      const addendum = modelSystemAddendum(m)
      expect(addendum).toContain(m.label.toUpperCase())
      expect(addendum).toContain('<given>')
      expect(addendum).toContain('<ms>')
      expect(addendum).toContain('$$')
      // The method's hardest rules ride for every model.
      expect(addendum).toMatch(/one (algebra |)step|one operation/)
      expect(addendum).toMatch(/never/i)
      // The answer skeleton rides for every model: the knowns table with
      // its unknowns, the phase labels, the final-answer line, the
      // teaching principle.
      expect(addendum).toContain('Quantity | Symbol | Value')
      expect(addendum).toContain('WHAT WE KNOW')
      expect(addendum).toContain('Derive the equation we need')
      expect(addendum).toContain('Substitute the values')
      expect(addendum).toContain('Final answer:')
      expect(addendum).toContain('begin{aligned}')
      expect(addendum).toContain('without already knowing')
    }
  })

  test('the addenda are distinct and tuned to each model', () => {
    const qwen = modelSystemAddendum(getModel('qwen-3.8-27b'))
    const oss = modelSystemAddendum(getModel('gpt-oss-120b'))
    expect(qwen).not.toBe(oss)
    // Qwen's known drift is compression under long instructions.
    expect(qwen).toMatch(/compress/i)
    // GPT-OSS's is neatness plus the hidden reasoning register.
    expect(oss).toMatch(/reasoning model/i)
    // GLM 5.3, Nemotron 3 Ultra and INTELLECT-4 reason too — the same
    // register, so their private thinking never reaches the student
    // either.
    expect(modelSystemAddendum(getModel('glm-5.3'))).toMatch(/reasoning model/i)
    expect(modelSystemAddendum(getModel('nemotron-3-ultra'))).toMatch(/reasoning model/i)
    expect(modelSystemAddendum(getModel('intellect-4'))).toMatch(/reasoning model/i)
    // Gemma 4 is a plain instruct model: the compression register.
    expect(modelSystemAddendum(getModel('gemma-4-31b'))).toMatch(/compress/i)
  })
})
