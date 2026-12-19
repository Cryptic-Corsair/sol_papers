/*
 * How the assistant reaches its models, wherever the app runs.
 *
 * The reader picks a model from the registry (src/lib/assistant/models.ts);
 * every model declares its provider, and this module owns the provider
 * connection. The provider speaks the OpenAI protocol, so one client shape
 * serves it and the route's streaming pipeline never branches:
 *
 *   groq        the existing credentials — ZAI_BASE_URL + ZAI_API_KEY (the
 *               recommended pair on Vercel), or ZAI_CONFIG as a single JSON
 *               variable {"baseUrl": "...", "apiKey": "..."}. Locally, with
 *               no environment credentials, the z-ai-web-dev-sdk's own
 *               .z-ai-config file lookup stays as the sandbox fallback — the
 *               gateway this file names serves the GLM model, so the local
 *               preview teaches with GLM while Vercel teaches with Groq.
 *
 *   openrouter  OPENROUTER_API_KEY alone (one variable, no base URL to
 *               type — the endpoint is fixed in code and can be overridden
 *               with OPENROUTER_BASE_URL for testing). Serves the three
 *               OpenRouter free-tier models in the registry; no local SDK
 *               fallback exists for it, so an unconfigured deployment
 *               simply reports those models unavailable — the Groq models
 *               keep working untouched.
 *
 * The model id itself comes from the registry, resolved server-side from
 * the browser's allowlisted slug — the browser never supplies a provider
 * model string directly, and no automatic model substitution happens:
 * a failing selection is reported, and the reader picks another model.
 *
 * The one non-standard field, `thinking`, is sent only to Z.ai hosts:
 * the SDK hardcodes it into every request body, and strict third-party
 * gateways (Groq among them) reject unknown fields.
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
  /** Extra static headers merged into every request (OpenRouter app headers). */
  headers?: Record<string, string>
}

/** Thrown (only) when a provider has no credentials in the environment. */
export class AssistantNotConfiguredError extends Error {
  /** The provider whose credentials were missing, for an honest message. */
  readonly provider: ProviderId | null
  constructor(provider?: ProviderId) {
    super(provider ? `${provider} credentials not configured` : 'assistant credentials not configured')
    this.name = 'AssistantNotConfiguredError'
    this.provider = provider ?? null
  }
}

/** The OpenRouter API base — fixed, so a deployment cannot mistype it. */
const OPENROUTER_BASE_URL = 'https://openrouter.ai/api/v1'

function groqConfig(): ClientConfig | null {
  return envConfig() ?? jsonConfig()
}

function openRouterConfig(): ClientConfig | null {
  const apiKey = process.env.OPENROUTER_API_KEY?.trim()
  if (!apiKey) return null
  const rawBase = process.env.OPENROUTER_BASE_URL?.trim() || OPENROUTER_BASE_URL
  return {
    baseUrl: normalizeBaseUrl(rawBase),
    apiKey,
    // OpenRouter's recommended app attribution — rankings only, no auth role.
    headers: { 'HTTP-Referer': 'https://solved-papers.vercel.app', 'X-Title': 'Solved Papers' },
  }
}

/** Per-provider credentials, or null when that provider is not wired. */
function configFor(provider: ProviderId): ClientConfig | null {
  return provider === 'openrouter' ? openRouterConfig() : groqConfig()
}

/** The action-line text for a provider with no credentials in the environment. */
export function missingCredentialMessage(provider: ProviderId): string {
  if (provider === 'openrouter') {
    return 'OpenRouter models are not configured on this deployment — add OPENROUTER_API_KEY (a free key from openrouter.ai/keys) to Vercel → Settings → Environment Variables, then redeploy. The Groq models keep working meanwhile.'
  }
  return 'The assistant is not configured on this deployment — add ZAI_BASE_URL and ZAI_API_KEY to the environment settings (a free Groq key from console.groq.com works), or pick another model in the selector.'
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
 * True when the provider rejected one of the optional generation knobs —
 * Groq refuses the whole request with "property 'top_k' is unsupported"
 * rather than ignoring the unknown field, so one stale tuning knob can
 * break every answer on a live deployment. The knobs are tuning, not
 * teaching: on this rejection the route retries the SAME request without
 * them instead of failing the question.
 */
export function isParamRejection(errMessage: string): boolean {
  return /property\s+'[^']+'\s+is unsupported|unsupported (property|parameter)|is not supported( by)? (this|the) model/i.test(
    errMessage,
  )
}

/**
 * True when the provider rejected the request purely for its size. The
 * route responds by rebuilding the context with the next smaller budget
 * and retrying the SAME model — pages nearest the student survive every rung.
 */
export function isPayloadTooLarge(errMessage: string): boolean {
  return /status 413|entity too large|payload too large|request too large|context length|context_length/i.test(errMessage)
}

/**
 * The provider's own reset time for a refused request, in seconds: rate-limit
 * bodies name it ("Please try again in 7.31s" — or "5h11m22s" when the free
 * tier's DAILY allowance is spent). Compound h/m/s durations parse whole, so
 * an hours-long daily reset is never mistaken for a seconds-long minute
 * window. null when the message names no waiting time.
 */
export function parseProviderRetrySeconds(errMessage: string): number | null {
  const match = errMessage.match(
    /try again in\s*((?:\d+(?:\.\d+)?\s*h)?\s*(?:\d+(?:\.\d+)?\s*m(?!\s*\d))?[\s\S]*?\d+(?:\.\d+)?\s*s)/i,
  )
  if (!match) return null
  const span = match[1]
  let seconds = 0
  const hours = span.match(/(\d+(?:\.\d+)?)\s*h/i)
  const minutes = span.match(/(\d+(?:\.\d+)?)\s*m/i)
  const secs = span.match(/(\d+(?:\.\d+)?)\s*s/i)
  if (hours) seconds += Number(hours[1]) * 3600
  if (minutes) seconds += Number(minutes[1]) * 60
  if (secs) seconds += Number(secs[1])
  return seconds > 0 ? seconds : null
}

/**
 * Turn a provider rejection into a message a person can act on. The provider
 * body is quoted only as a short excerpt (it never contains the key, and the
 * status + excerpt are enough to name the wrong variable).
 *
 * A missing/inaccessible model comes FIRST: Groq signals it with 404 and
 * the phrase "does not exist or you do not have access", which would
 * otherwise masquerade as a wrong base URL.
 */
export function describeProviderFailure(errMessage: string, provider: ProviderId = 'groq'): string | null {
  if (isModelUnavailable(errMessage)) {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,400})"/)
    return 'The selected model is not available on its provider account' + (quoted ? ` (“${quoted[1].trim()}”)` : '') + '. Pick another model in the assistant’s model selector — the choice is never switched automatically.'
  }
  const statusMatch = errMessage.match(/status (\d{3})/)
  if (!statusMatch) return null
  const status = Number(statusMatch[1])
  const providerSaid = (() => {
    const quoted = errMessage.match(/"message"\s*:\s*"([^"]{1,400})"/)
    return quoted ? ` The provider said: “${quoted[1].trim()}”` : ''
  })()
  if (status === 413) {
    return 'The AI provider refused the context as too large (HTTP 413) even at the smallest setting. This is a provider limit — the paper context this assistant sends cannot fit.' + providerSaid
  }
  if (status === 401 || status === 403) {
    if (provider === 'openrouter') {
      return 'OpenRouter rejected the credentials (HTTP ' + status + '). Check OPENROUTER_API_KEY in Vercel → Settings → Environment Variables — a key starts with sk-or- — then redeploy.' + providerSaid
    }
    return 'The AI provider rejected the credentials (HTTP ' + status + '). Check ZAI_API_KEY in Vercel → Settings → Environment Variables — a Groq key starts with gsk_ — then redeploy.' + providerSaid
  }
  if (status === 404) {
    if (provider === 'openrouter') {
      return 'The OpenRouter endpoint was not found (HTTP 404). The base URL is set in code — this is an OpenRouter-side change or outage.' + providerSaid
    }
    return 'The AI endpoint was not found (HTTP 404). Check ZAI_BASE_URL — for Groq it is exactly https://api.groq.com/openai/v1 — then redeploy.' + providerSaid
  }
  if (status === 400) {
    return 'The AI provider rejected the request parameters (HTTP 400). The provider response below identifies the rejected field or setting — this is a request-compatibility problem, not a ZAI_BASE_URL problem. If it persists across models, the deployment’s code and the provider’s API have drifted and the request needs updating.' + providerSaid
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
 * handles. Z.ai-only fields are stripped for other providers (Groq included).
 */
export function openAICompatibleClient(config: ClientConfig): AssistantClient {
  const zaiHost = isZaiHost(config.baseUrl)
  const base = normalizeBaseUrl(config.baseUrl)
  const extraHeaders = config.headers ?? {}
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
              ...extraHeaders,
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
export interface ProviderClient {
  client: AssistantClient
  /**
   * True when the request must carry the registry's API model id. False
   * only for the local SDK/file fallback, whose gateway picks its own
   * model — same behaviour as before the selector existed.
   */
  wantsExplicitModel: boolean
}

export interface AssistantConfigStatus {
  /** Whether a provider credential is present in the environment. */
  configured: boolean
  source: 'environment' | 'none'
  /** Host the Groq-side credentials point at, when set. */
  host: string | null
  /** The API model id a reader with no preference will hit, when runnable. */
  model: string | null
  /** Which providers this deployment can currently serve. */
  providers: { groq: boolean; openrouter: boolean }
  /** The user-facing default model id (the registry's default: Qwen 3.8 27B). */
  defaultModel: string
  /** True when no environment credential is set and the local SDK file
   *  fallback carries the preview (the GLM gateway) — local dev only. */
  localFallback: boolean
}

/**
 * Whether a provider credential set is present. Presence only — never the
 * key itself — so a mis-set variable is diagnosable without leaking anything.
 */
export function providerConfigured(provider: ProviderId): boolean {
  return configFor(provider) !== null
}

/**
 * Non-throwing snapshot of the assistant's wiring, for the route's health
 * check: which providers are configured, which host serves the default
 * model, and the API model id a reader with no preference will hit.
 * Never includes a key.
 */
export function assistantConfigStatus(): AssistantConfigStatus {
  const groqReady = providerConfigured('groq')
  const openRouterReady = providerConfigured('openrouter')
  const config = groqConfig()
  let host: string | null = null
  if (config) {
    try {
      host = new URL(config.baseUrl).host
    } catch {
      host = config.baseUrl
    }
  }
  // The default model is only "runnable" through the environment when its
  // provider is wired; the SDK file fallback keeps serving (its gateway
  // picks the model itself — GLM locally).
  const defaultRunnable = groqReady
  return {
    configured: groqReady,
    source: config ? 'environment' : 'none',
    host,
    model: defaultRunnable ? getModel(DEFAULT_MODEL_ID).apiModel : null,
    providers: { groq: groqReady, openrouter: openRouterReady },
    defaultModel: DEFAULT_MODEL_ID,
    localFallback: !config,
  }
}

let cached: AssistantClient | null = null

/** Test hook: drop the cached provider client (env changes between tests). */
export function clearProviderClientsForTests(): void {
  cached = null
}

/**
 * The client for the selected model's provider: environment credentials
 * first (as an OpenAI-compatible client usable with any OpenAI-protocol
 * host), and — Groq only — the SDK's own `.z-ai-config` file lookup second
 * for local development (its gateway picks its own model). Throws
 * AssistantNotConfiguredError naming the provider when neither is
 * available, so the route can answer honestly instead of surfacing an
 * SDK-internal message.
 */
export async function getProviderClient(provider?: ProviderId): Promise<ProviderClient> {
  if (provider === 'openrouter') {
    const config = openRouterConfig()
    if (!config) throw new AssistantNotConfiguredError('openrouter')
    return { client: openAICompatibleClient(config), wantsExplicitModel: true }
  }
  const config = groqConfig()
  if (config) return { client: openAICompatibleClient(config), wantsExplicitModel: true }
  if (!cached) {
    try {
      cached = (await ZAI.create()) as AssistantClient
    } catch (err) {
      if (err instanceof Error && /config/i.test(err.message)) throw new AssistantNotConfiguredError()
      throw err
    }
  }
  return { client: cached, wantsExplicitModel: false }
}
