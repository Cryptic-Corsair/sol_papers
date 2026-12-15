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

function envConfig(): ClientConfig | null {
  const baseUrl = process.env.ZAI_BASE_URL?.trim()
  const apiKey = process.env.ZAI_API_KEY?.trim()
  if (baseUrl && apiKey) return { baseUrl, apiKey }
  return null
}

function jsonConfig(): ClientConfig | null {
  const raw = process.env.ZAI_CONFIG?.trim()
  if (!raw) return null
  try {
    const parsed = JSON.parse(raw) as Partial<ClientConfig>
    if (parsed.baseUrl && parsed.apiKey) return { baseUrl: parsed.baseUrl, apiKey: parsed.apiKey }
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
 * A minimal OpenAI-compatible chat client: Bearer auth, `/chat/completions`,
 * SSE passthrough for streams — exactly the shapes the route already
 * handles. Z.ai-only fields are stripped for other providers.
 */
export function openAICompatibleClient(config: ClientConfig): AssistantClient {
  const zaiHost = isZaiHost(config.baseUrl)
  return {
    chat: {
      completions: {
        async create(body: Record<string, unknown>) {
          const payload: Record<string, unknown> = { ...body }
          if (!zaiHost) delete payload.thinking
          const response = await fetch(`${config.baseUrl}/chat/completions`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${config.apiKey}`,
            },
            body: JSON.stringify(payload),
          })
          if (!response.ok) {
            const errorBody = await response.text()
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
