/*
 * How the assistant reaches its models, wherever the app runs.
 *
 * The reader picks a model from the registry (src/lib/assistant/models.ts);
 * each model declares its provider, and this module owns the two provider
 * connections. Both speak the OpenAI protocol, so one client shape serves
 * them and the route's streaming pipeline never branches:
 *
 *   groq    the existing credentials — ZAI_BASE_URL + ZAI_API_KEY (the
 *           recommended pair on Vercel), or ZAI_CONFIG as a single JSON
 *           variable {"baseUrl": "...", "apiKey": "..."}. Locally, with
 *           no environment credentials, the z-ai-web-dev-sdk's own
 *           .z-ai-config file lookup stays as the sandbox fallback.
 *   google  GEMINI_API_KEY alone — the client targets Google's official
 *           OpenAI-compatible endpoint
 *           (generativelanguage.googleapis.com/v1beta/openai) at a fixed
 *           base URL, so no extra dependency and no second SDK: the same
 *           Bearer auth, the same SSE passthrough, the same error shapes
 *           the route already parses.
 *
 * The model id itself comes from the registry, resolved server-side from
 * the browser's allowlisted slug — the browser never supplies a provider
 * model string directly, and no automatic model substitution happens:
 * a failing selection is reported, and the reader picks another model.
 *
 * The one non-standard field, `thinking`, is sent only to Z.ai hosts:
 * the SDK hardcodes it into every request body, and strict third-party
 * gateways (Groq and Google among them) reject unknown fields.
 */

import ZAI from 'z-ai-web-dev-sdk'
import { DEFAULT_MODEL_ID, getModel, type ProviderId } from './models'

/** The slice of the SDK client the route actually uses. */
export interface AssistantClient {
  chat: {
    completions: {
      create(body: Record<string, unknown>, opts?: { signal?: AbortSignal }): Promise<unknown>
    }
  }
}

interface ClientConfig {
  baseUrl: string
  apiKey: string
}

/** Thrown (only) when neither the environment nor a config file provides Groq-side credentials. */
export class AssistantNotConfiguredError extends Error {
  constructor() {
    super('assistant credentials not configured')
    this.name = 'AssistantNotConfiguredError'
  }
}

/** Thrown when a Google model is selected but GEMINI_API_KEY is absent. */
export class GeminiNotConfiguredError extends Error {
  constructor() {
    super('gemini credentials not configured')
    this.name = 'GeminiNotConfiguredError'
  }
}

/**
 * Provider-specific request fields the route merges into every completion
 * call. Google's OpenAI-compatibility layer accepts `reasoning_effort`
 * (none | low | medium | high), which maps onto the model's thinking level
 * — and a thinking model left at its default can spend longer reasoning
 * than a serverless function allows before its FIRST streamed token (the
 * deployment showed exactly that: gemini-3.8-flash dying to the platform's
 * invocation timeout). So Google rides at 'low': bounded thinking, first
 * token well inside the cap, still enough depth for grounded teaching.
 * Groq's models need no extra shaping — their instruct defaults stream
 * immediately, and Z.ai-only fields are handled by the client below.
 */
export function providerRequestFields(provider: ProviderId): Record<string, unknown> {
  if (provider === 'google') return { reasoning_effort: 'low' }
  return {}
}

/** Google's official OpenAI-compatible endpoint — fixed; only the key varies. */
export const GOOGLE_OPENAI_BASE_URL = 'https://generativelanguage.googleapis.com/v1beta/openai'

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

function googleConfig(): ClientConfig | null {
  const apiKey = process.env.GEMINI_API_KEY?.trim()
  if (!apiKey) return null
  return { baseUrl: GOOGLE_OPENAI_BASE_URL, apiKey }
}

/**
 * True when the provider says the requested model does not exist on this
 * account (Groq phrases it in a 404 body), and org-level blocks — Groq
 * phrases those in a 403 body ("blocked at the organization level"), which
 * would otherwise masquerade as rejected credentials. The route surfaces
 * this as "pick another model" — never as a silent substitution.
 */
export function isModelUnavailable(errMessage: string): boolean {
  return /does not exist|model_not_found|do not have access|decommissioned|blocked at the organization level/i.test(errMessage)
}

/**
 * True when the provider rejected the request purely for its size. The
 * route responds by rebuilding the context with the next smaller budget
 * and retrying the SAME model — pages nearest the student survive every rung.
 */
export function isPayloadTooLarge(errMessage: string): boolean {
  return /status 413|entity too large|payload too large|request too large|context length|context_length/i.test(errMessage)
}

/** Which provider a failure message is about, for variable-accurate diagnostics. */
export interface ProviderFailureContext {
  provider?: ProviderId
}

/**
 * Turn a provider rejection into a message a person can act on. The provider
 * body is quoted only as a short excerpt (it never contains the key, and the
 * status + excerpt are enough to name the wrong variable). The provider
 * context decides WHICH credential variable the message names.
 *
 * A missing/inaccessible model comes FIRST: Groq signals it with 404 and
 * the phrase "does not exist or you do not have access", which would
 * otherwise masquerade as a wrong base URL.
 */
export function describeProviderFailure(errMessage: string, opts?: ProviderFailureContext): string | null {
  const isGoogle = opts?.provider === 'google'
  if (isModelUnavailable(errMessage)) {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,220})"/)
    return 'The selected model is not available on its provider account' + (quoted ? ` (“${quoted[1].trim()}”)` : '') + '. Pick another model in the assistant’s model selector — the choice is never switched automatically.'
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
    const hint = isGoogle
      ? ' — a Google AI Studio key starts with AIza — '
      : ' — a Groq key starts with gsk_ — '
    return 'The AI provider rejected the credentials (HTTP ' + status + '). Check ' + (isGoogle ? 'GEMINI_API_KEY' : 'ZAI_API_KEY') + ' in Vercel → Settings → Environment Variables' + hint + 'then redeploy.' + providerSaid
  }
  if (status === 404) {
    if (isGoogle) {
      return 'The AI endpoint was not found (HTTP 404). The Gemini endpoint is fixed in the app (' + GOOGLE_OPENAI_BASE_URL + ') — check that the selected model is still offered in Google’s docs, then try again.' + providerSaid
    }
    return 'The AI endpoint was not found (HTTP 404). Check ZAI_BASE_URL — for Groq it is exactly https://api.groq.com/openai/v1 — then redeploy.' + providerSaid
  }
  if (status === 400) {
    return 'The AI provider rejected the request (HTTP 400). Check ' + (isGoogle ? 'GEMINI_API_KEY and that the selected model is still offered' : 'ZAI_BASE_URL') + ' in Vercel → Settings → Environment Variables, then redeploy.' + providerSaid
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
 * handles. Z.ai-only fields are stripped for other providers (Groq and
 * Google included).
 */
export function openAICompatibleClient(config: ClientConfig): AssistantClient {
  const zaiHost = isZaiHost(config.baseUrl)
  const base = normalizeBaseUrl(config.baseUrl)
  return {
    chat: {
      completions: {
        async create(body: Record<string, unknown>, opts?: { signal?: AbortSignal }) {
          const payload: Record<string, unknown> = { ...body }
          if (!zaiHost) delete payload.thinking
          const response = await fetch(`${base}/chat/completions`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${config.apiKey}`,
            },
            body: JSON.stringify(payload),
            // Armed by the route's first-byte watchdog: a provider that
            // accepts the request but streams nothing in time is cut off
            // here, so the reader sees an honest timeout error instead of
            // the serverless platform's raw invocation timeout.
            signal: opts?.signal,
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

/**
 * True when the Z.ai / Zhipu gateways are the target — they speak the
 * OpenAI protocol plus their own `thinking` extension.
 */
function isZaiHost(baseUrl: string): boolean {
  return /z\.ai|zhipu|bigmodel/i.test(baseUrl)
}

/** What the GET health check reports. No secrets — hosts and flags only. */
export interface AssistantConfigStatus {
  /** Whether ANY provider credential is present in the environment. */
  configured: boolean
  source: 'environment' | 'none'
  /** Host of the Groq-side credentials when set, else Google's when set. */
  host: string | null
  /** The API model id a reader with no preference will hit, when runnable. */
  model: string | null
  /** Which providers this deployment can currently serve. */
  providers: { groq: boolean; google: boolean }
  /** The user-facing default model id (the registry's default: Qwen 3.8 27B). */
  defaultModel: string
}

/**
 * Which provider credential sets are present. Presence only — never the
 * key itself — so a mis-set variable is diagnosable without leaking anything.
 */
export function providerConfigured(provider: ProviderId): boolean {
  if (provider === 'google') return googleConfig() !== null
  return (envConfig() ?? jsonConfig()) !== null
}

/**
 * Non-throwing snapshot of the assistant's wiring, for the route's health
 * check: which providers are configured, which host serves the default
 * model, and the API model id a reader with no preference will hit.
 * Never includes a key.
 */
export function assistantConfigStatus(): AssistantConfigStatus {
  const groqReady = providerConfigured('groq')
  const googleReady = providerConfigured('google')
  const config = envConfig() ?? jsonConfig()
  let host: string | null = null
  if (config) {
    try {
      host = new URL(config.baseUrl).host
    } catch {
      host = config.baseUrl
    }
  } else if (googleReady) {
    host = new URL(GOOGLE_OPENAI_BASE_URL).host
  }
  // The default model is only "runnable" when its own provider is wired.
  const defaultRunnable = getModel(DEFAULT_MODEL_ID).provider === 'groq' ? groqReady : googleReady
  return {
    configured: groqReady || googleReady,
    source: config || googleReady ? 'environment' : 'none',
    host,
    model: defaultRunnable ? getModel(DEFAULT_MODEL_ID).apiModel : null,
    providers: { groq: groqReady, google: googleReady },
    defaultModel: DEFAULT_MODEL_ID,
  }
}

let cached: AssistantClient | null = null
let cachedGoogle: AssistantClient | null = null

/** Test hook: drop the cached provider clients (env changes between tests). */
export function clearProviderClientsForTests(): void {
  cached = null
  cachedGoogle = null
}

/**
 * The Groq-side client: environment credentials first (as an
 * OpenAI-compatible client usable with any OpenAI-protocol host), the
 * SDK's own `.z-ai-config` file lookup second for local development.
 * Throws AssistantNotConfiguredError when neither is available, so the
 * route can answer honestly instead of surfacing an SDK-internal message.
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

/**
 * The Google-side client, built from GEMINI_API_KEY against Google's
 * OpenAI-compatible endpoint. No file fallback: a missing key is a
 * configuration error the route reports with the model's name, so the
 * reader can pick another model rather than meet a raw exception.
 */
export async function getGemini(): Promise<AssistantClient> {
  if (cachedGoogle) return cachedGoogle
  const config = googleConfig()
  if (!config) throw new GeminiNotConfiguredError()
  cachedGoogle = openAICompatibleClient(config)
  return cachedGoogle
}

export interface ProviderClient {
  client: AssistantClient
  /**
   * True when the request must carry the registry's API model id. False
   * only for the local SDK/file fallback, whose gateway picks its own
   * model — same behaviour as before the selector existed.
   */
  wantsExplicitModel: boolean
}

/**
 * The client for a selected model's provider. Groq rides the existing
 * ZAI_* credentials (or the local SDK fallback); Google rides
 * GEMINI_API_KEY. Both return the same OpenAI-compatible shape, so the
 * route's budget ladder and SSE pipeline are shared verbatim.
 */
export async function getProviderClient(provider: ProviderId): Promise<ProviderClient> {
  if (provider === 'google') {
    return { client: await getGemini(), wantsExplicitModel: true }
  }
  const config = envConfig() ?? jsonConfig()
  if (config) return { client: openAICompatibleClient(config), wantsExplicitModel: true }
  return { client: await getZAI(), wantsExplicitModel: false }
}
