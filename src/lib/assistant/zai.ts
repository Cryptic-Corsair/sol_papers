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
 * Verified against each provider's production model list (Groq, Dec 2026):
 * llama-3.3-70b-versatile is still the flagship production chat model.
 */
const PROVIDER_DEFAULT_MODELS: ReadonlyArray<readonly [RegExp, string]> = [
  [/groq\.com/i, 'llama-3.3-70b-versatile'],
  [/generativelanguage\.googleapis\.com/i, 'gemini-2.0-flash'],
  [/openrouter\.ai/i, 'meta-llama/llama-3.3-70b-instruct:free'],
  [/cerebras\.ai/i, 'llama-3.3-70b'],
]

/**
 * The model to request. ZAI_MODEL wins; otherwise a known host gets its
 * provider default, and anything else is undefined ("gateway default").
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
 * True for the Z.ai / Zhipu gateways, which speak the OpenAI protocol plus
 * their own `thinking` extension. Everything else gets a clean OpenAI body.
 */
function isZaiHost(baseUrl: string): boolean {
  return /z\.ai|zhipu|bigmodel/i.test(baseUrl)
}

/**
 * Turn a provider rejection into a message a person can act on. The provider
 * body is quoted only as a short excerpt (it never contains the key, and the
 * status + excerpt are enough to name the wrong variable).
 */
export function describeProviderFailure(errMessage: string): string | null {
  const statusMatch = errMessage.match(/status (\d{3})/)
  if (!statusMatch) return null
  const status = Number(statusMatch[1])
  const providerSaid = (() => {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,220})"/)
    return quoted ? ` The provider said: “${quoted[1].trim()}”` : ''
  })()
  if (status === 401 || status === 403) {
    return 'The AI provider rejected the credentials (HTTP ' + status + '). Check ZAI_API_KEY in Vercel → Settings → Environment Variables — a Groq key starts with gsk_ — then redeploy.' + providerSaid
  }
  if (status === 404) {
    return 'The AI endpoint was not found (HTTP 404). Check ZAI_BASE_URL — for Groq it is exactly https://api.groq.com/openai/v1 — then redeploy.' + providerSaid
  }
  if (status === 400) {
    if (/model/i.test(errMessage)) {
      return 'The AI provider rejected the request (HTTP 400, model). Check ZAI_MODEL against the provider\'s model list — for Groq it is llama-3.3-70b-versatile (or unset it: Groq hosts get a tested default).' + providerSaid
    }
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
    return { configured: true, source: 'environment', host, model: assistantModel(config.baseUrl) ?? null }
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
