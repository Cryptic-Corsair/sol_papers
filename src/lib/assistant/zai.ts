/*
 * How the assistant reaches its model, wherever the app runs.
 *
 * `z-ai-web-dev-sdk` authenticates by reading a `.z-ai-config` JSON file
 * from the project directory, the home directory or /etc. That works in
 * the local sandbox, but a deployed host (Vercel) has no such file — every
 * request would fail with "Configuration file not found". So when the
 * environment provides credentials, a small OpenAI-compatible client is
 * built from them and the SDK's file lookup stays as the local fallback:
 *
 *   ZAI_BASE_URL + ZAI_API_KEY   the normal pair (recommended on Vercel)
 *   ZAI_CONFIG                   a JSON object {"baseUrl": "...", "apiKey": "..."}
 *                                accepted as a single-variable alternative
 *   ZAI_MODEL                    optional model name; gateways that require
 *                                an explicit model get it injected into
 *                                requests. Known free-tier hosts (Groq first
 *                                among them) also get a tested default, so
 *                                the variable can stay unset.
 *
 * The OpenAI-compatible client is deliberately provider-agnostic so the
 * deployment can use any free tier — Groq is the recommended one (a free
 * key from console.groq.com, no credit card, generous limits), with Google
 * AI Studio (Gemini), OpenRouter's :free models and Cerebras as alternates.
 * The one non-standard field, `thinking`, is sent only to Z.ai hosts:
 * the SDK hardcodes it into every request body, and strict third-party
 * gateways reject unknown fields.
 *
 * With none of the env vars set, `ZAI.create()`'s file lookup runs — same
 * behaviour as before for local development. The built client is cached
 * for the life of the instance; construction is cheap and stateless.
 */

import ZAI from 'z-ai-web-dev-sdk'

/** The slice of the SDK client the route actually uses. */
export interface AssistantClient {
  chat: {
    completions: {
      create(body: Record<string, unknown>): Promise<unknown>
    }
  }
}

interface ClientConfig {
  baseUrl: string
  apiKey: string
}

/** Thrown (only) when neither the environment nor a config file provides credentials. */
export class AssistantNotConfiguredError extends Error {
  constructor() {
    super('assistant credentials not configured')
    this.name = 'AssistantNotConfiguredError'
  }
}

/**
 * Deployment URLs get mistyped in two predictable ways: a trailing slash
 * (`.../v1/`) and pasting the full endpoint instead of the base
 * (`.../v1/chat/completions`). Both produce a 404 at fetch time and look
 * like "the AI is broken". Normalize here so neither can break a deployment.
 */
export function normalizeBaseUrl(raw: string): string {
  const withoutEndpoint = raw.trim().replace(/\/chat\/completions\/?$/i, '')
  return withoutEndpoint.replace(/\/+$/, '')
}

function envConfig(): ClientConfig | null {
  const baseUrl = process.env.ZAI_BASE_URL?.trim()
  const apiKey = process.env.ZAI_API_KEY?.trim()
  if (baseUrl && apiKey) return { baseUrl: normalizeBaseUrl(baseUrl), apiKey }
  return null
}

function jsonConfig(): ClientConfig | null {
  const raw = process.env.ZAI_CONFIG?.trim()
  if (!raw) return null
  try {
    const parsed = JSON.parse(raw) as Partial<ClientConfig>
    if (parsed.baseUrl && parsed.apiKey) {
      return { baseUrl: normalizeBaseUrl(parsed.baseUrl), apiKey: parsed.apiKey }
    }
  } catch {
    /* malformed ZAI_CONFIG — fall through to the file lookup */
  }
  return null
}

/**
 * Sensible default models for the known free-tier hosts, so a deployment
 * only needs ZAI_BASE_URL + ZAI_API_KEY to work. ZAI_MODEL always wins.
 * Groq additionally gets live discovery (see resolveAssistantModel): it
 * retires model names faster than its docs update, so the static default
 * is only the fallback when the discovery request itself fails.
 */
const PROVIDER_DEFAULT_MODELS: ReadonlyArray<readonly [RegExp, string]> = [
  [/groq\.com/i, 'llama-3.3-70b-versatile'],
  [/generativelanguage\.googleapis\.com/i, 'gemini-2.0-flash'],
  [/openrouter\.ai/i, 'meta-llama/llama-3.3-70b-instruct:free'],
  [/cerebras\.ai/i, 'llama-3.3-70b'],
]

/**
 * Teaching quality order for Groq's catalogue. The first entry present on
 * the account is chosen; anything speech/embedding/guard-model shaped is
 * excluded outright. The reasoning-tuned model leads because it is also
 * the one whose free-tier quota can actually carry a full paper's context:
 * llama-3.3-70b-versatile teaches in a lovely plain voice, but Groq's free
 * keys cap it below even the smallest context rung, so requesting it fails
 * with HTTP 413 on every full question (the route then swaps to the next
 * model — see the model-swap ladder in the assistant route).
 */
const GROQ_MODEL_PREFERENCES: ReadonlyArray<string> = [
  'openai/gpt-oss-120b',
  'llama-3.3-70b-versatile',
  'qwen/qwen3.8-27b',
  'openai/gpt-oss-20b',
  'llama-3.1-8b-instant',
]
const NON_CHAT_MODEL = /whisper|guard|embed|tts|orpheus|playai|distil|safety|moderation/i

interface GroqModelList {
  data?: Array<{ id?: string }>
}

let discoveredModel: { endpoint: string; model: string } | null = null

/**
 * Models this process has seen fail to carry a request (HTTP 413 even at
 * the smallest context rung). Discovery skips them for the process's
 * lifetime, so one hard failure does not repeat on every question.
 */
const excludedModels = new Set<string>()

/**
 * Ask the provider which models THIS key can actually use, and pick the
 * best teaching model among them. Model-name churn (Groq retires names
 * faster than its docs update) otherwise breaks every deployment at once
 * with "the model does not exist". Falls back to the static default when
 * the list request itself fails, and caches per endpoint for the process
 * lifetime (one small GET per cold start).
 */
async function discoverGroqModel(baseUrl: string, apiKey: string, fallback: string): Promise<string> {
  const endpoint = `${normalizeBaseUrl(baseUrl)}/models`
  if (discoveredModel && discoveredModel.endpoint === endpoint) return discoveredModel.model
  try {
    const response = await fetch(endpoint, { headers: { Authorization: `Bearer ${apiKey}` } })
    if (!response.ok) throw new Error(`models list status ${response.status}`)
    const payload = (await response.json()) as GroqModelList
    const ids = (payload.data ?? [])
      .map((entry) => entry.id)
      .filter((id): id is string => typeof id === 'string' && !NON_CHAT_MODEL.test(id))
    // Excluded models (previous hard failures) are skipped, but they can
    // never empty the pool: a minute's quota burst must not permanently
    // poison every candidate — when everything is excluded, the best
    // preference is tried again anyway.
    const candidates = ids.filter((id) => !excludedModels.has(id))
    const pool = candidates.length > 0 ? candidates : ids
    const chosen = GROQ_MODEL_PREFERENCES.find((preference) => pool.includes(preference)) ?? pool[0]
    if (!chosen) throw new Error('model list is empty')
    discoveredModel = { endpoint, model: chosen }
    return chosen
  } catch {
    return fallback
  }
}

/**
 * The model to request. ZAI_MODEL wins; otherwise a known host gets its
 * provider default, and anything else is undefined ("gateway default").
 * Sync view — the live Groq discovery is {@link resolveAssistantModel}.
 */
export function assistantModel(baseUrl?: string): string | undefined {
  const model = process.env.ZAI_MODEL?.trim()
  if (model) return model
  const base = baseUrl ?? envConfig()?.baseUrl ?? jsonConfig()?.baseUrl
  if (!base) return undefined
  for (const [host, providerModel] of PROVIDER_DEFAULT_MODELS) {
    if (host.test(base)) return providerModel
  }
  return undefined
}

/**
 * The model the next chat request will actually use: ZAI_MODEL verbatim,
 * Groq hosts discovered live against the key's real model list, other
 * known hosts from their static default, unknown hosts undefined.
 */
export async function resolveAssistantModel(): Promise<string | undefined> {
  const pinned = process.env.ZAI_MODEL?.trim()
  if (pinned) return pinned
  const config = envConfig() ?? jsonConfig()
  if (!config) return undefined
  for (const [host, providerModel] of PROVIDER_DEFAULT_MODELS) {
    if (host.test(config.baseUrl)) {
      if (/groq\.com/i.test(config.baseUrl)) {
        return discoverGroqModel(config.baseUrl, config.apiKey, providerModel)
      }
      return providerModel
    }
  }
  return undefined
}

/**
 * True for the Z.ai / Zhipu gateways, which speak the OpenAI protocol plus
 * their own `thinking` extension. Everything else gets a clean OpenAI body.
 */
function isZaiHost(baseUrl: string): boolean {
  return /z\.ai|zhipu|bigmodel/i.test(baseUrl)
}

/**
 * True when the provider says the requested model does not exist on this
 * account (Groq phrases it in a 404 body). Callers use this to drop the
 * discovered-model cache so the next request re-discovers.
 */
export function isModelUnavailable(errMessage: string): boolean {
  return /does not exist|model_not_found|do not have access|decommissioned/i.test(errMessage)
}

/** Drop the live-discovery cache (model churn, test isolation). With a
 * model name, that model is also excluded from future discovery — used by
 * the route when a model turns out to be unable to carry the paper context
 * at all. Without one, the exclusion list clears too (a fresh start). */
export function invalidateDiscoveredModel(model?: string): void {
  discoveredModel = null
  if (model) excludedModels.add(model)
  else excludedModels.clear()
}

/** The model live discovery last settled on, if it has run in this
 * process. The health check reports this in preference to the static
 * default, so diagnostics name the model that actually answers. */
export function lastDiscoveredModel(): string | null {
  return discoveredModel?.model ?? null
}

/**
 * True when the provider rejected the request purely for its size. The
 * route responds by rebuilding the context with the next smaller budget
 * and retrying — pages nearest the student survive every rung.
 */
export function isPayloadTooLarge(errMessage: string): boolean {
  return /status 413|entity too large|payload too large|request too large|context length|context_length/i.test(errMessage)
}

/**
 * Turn a provider rejection into a message a person can act on. The provider
 * body is quoted only as a short excerpt (it never contains the key, and the
 * status + excerpt are enough to name the wrong variable).
 *
 * A missing/inaccessible model comes FIRST: Groq signals it with 404 and
 * the phrase "does not exist or you do not have access", which would
 * otherwise masquerade as a wrong ZAI_BASE_URL.
 */
export function describeProviderFailure(errMessage: string): string | null {
  if (isModelUnavailable(errMessage)) {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,220})"/)
    return 'The configured model is not available on this provider account' + (quoted ? ` (“${quoted[1].trim()}”)` : '') + '. Unset ZAI_MODEL so the deployment picks an available model automatically, or set it to a model the provider currently offers.'
  }
  const statusMatch = errMessage.match(/status (\d{3})/)
  if (!statusMatch) return null
  const status = Number(statusMatch[1])
  const providerSaid = (() => {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,220})"/)
    return quoted ? ` The provider said: “${quoted[1].trim()}”` : ''
  })()
  if (status === 413) {
    return 'The AI provider refused the context as too large (HTTP 413) even at the smallest setting. This is a provider limit — the paper context this assistant sends cannot fit.' + providerSaid
  }
  if (status === 401 || status === 403) {
    return 'The AI provider rejected the credentials (HTTP ' + status + '). Check ZAI_API_KEY in Vercel → Settings → Environment Variables — a Groq key starts with gsk_ — then redeploy.' + providerSaid
  }
  if (status === 404) {
    return 'The AI endpoint was not found (HTTP 404). Check ZAI_BASE_URL — for Groq it is exactly https://api.groq.com/openai/v1 — then redeploy.' + providerSaid
  }
  if (status === 400) {
    return 'The AI provider rejected the request (HTTP 400). Check ZAI_BASE_URL and ZAI_MODEL in Vercel → Settings → Environment Variables, then redeploy.' + providerSaid
  }
  if (status === 429) return null // quota — the route already has a dedicated message
  if (status >= 500) {
    return 'The AI provider had a server problem (HTTP ' + status + '). This is on the provider\'s side — try again in a moment.' + providerSaid
  }
  return 'The AI provider refused the request (HTTP ' + status + '). Check the AI environment variables in Vercel, then redeploy.' + providerSaid
}

/**
 * A minimal OpenAI-compatible chat client: Bearer auth, `/chat/completions`,
 * SSE passthrough for streams — exactly the shapes the route already
 * handles. Z.ai-only fields are stripped for other providers.
 */
export function openAICompatibleClient(config: ClientConfig): AssistantClient {
  const zaiHost = isZaiHost(config.baseUrl)
  const base = normalizeBaseUrl(config.baseUrl)
  return {
    chat: {
      completions: {
        async create(body: Record<string, unknown>) {
          const payload: Record<string, unknown> = { ...body }
          if (!zaiHost) delete payload.thinking
          const response = await fetch(`${base}/chat/completions`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${config.apiKey}`,
            },
            body: JSON.stringify(payload),
          })
          if (!response.ok) {
            const errorBody = (await response.text()).slice(0, 2_000)
            throw new Error(`API request failed with status ${response.status}: ${errorBody}`)
          }
          const contentType = response.headers.get('content-type') ?? ''
          if (payload.stream && (contentType.includes('text/event-stream') || contentType.includes('text/plain'))) {
            return response.body
          }
          return await response.json()
        },
      },
    },
  }
}

let cached: AssistantClient | null = null

/** What the GET health check reports. No secrets — host and model only. */
export interface AssistantConfigStatus {
  configured: boolean
  source: 'environment' | 'none'
  host: string | null
  model: string | null
}

/**
 * Non-throwing snapshot of the assistant's wiring, for the route's health
 * check: whether credentials are present in the environment, which host
 * they point at, and which model will be requested. Never includes the key.
 */
export function assistantConfigStatus(): AssistantConfigStatus {
  const config = envConfig() ?? jsonConfig()
  if (config) {
    let host: string | null
    try {
      host = new URL(config.baseUrl).host
    } catch {
      host = config.baseUrl
    }
    // Live discovery, when it has run, names the model that really answers;
    // the static default is only the pre-discovery view.
    return { configured: true, source: 'environment', host, model: lastDiscoveredModel() ?? assistantModel(config.baseUrl) ?? null }
  }
  return { configured: false, source: 'none', host: null, model: process.env.ZAI_MODEL?.trim() || null }
}

/**
 * The assistant's model client: environment credentials first (as an
 * OpenAI-compatible client usable with any free-tier provider), the SDK's
 * own `.z-ai-config` file lookup second for local development. Throws
 * AssistantNotConfiguredError when neither is available, so the route can
 * answer honestly instead of surfacing an SDK-internal message.
 */
export async function getZAI(): Promise<AssistantClient> {
  if (cached) return cached
  const config = envConfig() ?? jsonConfig()
  if (config) {
    cached = openAICompatibleClient(config)
    return cached
  }
  try {
    cached = (await ZAI.create()) as AssistantClient
    return cached
  } catch (err) {
    if (err instanceof Error && /config/i.test(err.message)) throw new AssistantNotConfiguredError()
    throw err
  }
}
