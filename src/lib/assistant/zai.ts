/*
 * How the assistant reaches its model, wherever the app runs.
 *
 * `z-ai-web-dev-sdk` authenticates by reading a `.z-ai-config` JSON file
 * from the project directory, the home directory or /etc. That works in
 * the local sandbox, but a deployed host (Vercel) has no such file — every
 * request would fail with "Configuration file not found". So the client is
 * built here from the environment first, and the file lookup stays as the
 * local fallback:
 *
 *   ZAI_BASE_URL + ZAI_API_KEY   the normal pair (recommended on Vercel)
 *   ZAI_CONFIG                   a JSON object {"baseUrl": "...", "apiKey": "..."}
 *                                accepted as a single-variable alternative
 *   ZAI_MODEL                    optional model name; gateways that require
 *                                an explicit model (e.g. api.z.ai needs
 *                                "glm-4.6") get it injected into requests
 *
 * With none of the env vars set, `ZAI.create()`'s file lookup runs — same
 * behaviour as before for local development. The built client is cached
 * for the life of the instance; construction is cheap and stateless.
 */

import ZAI, { type ZAIConfig } from 'z-ai-web-dev-sdk'

/**
 * The SDK's type declarations keep the constructor private (its `create()`
 * is file-driven only), but at runtime the class is plainly constructible.
 * Type the client through `create()`'s return and build it through that
 * shape, so env-based credentials typecheck honestly.
 */
type ZAIClient = Awaited<ReturnType<typeof ZAI.create>>
const ZAIConstructor = ZAI as unknown as new (config: ZAIConfig) => ZAIClient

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

/** The model to request, when the host provides one. Undefined means "gateway default". */
export function assistantModel(): string | undefined {
  const model = process.env.ZAI_MODEL?.trim()
  return model || undefined
}

let cached: ZAIClient | null = null

/**
 * The assistant's model client: environment credentials first, the SDK's
 * own `.z-ai-config` file lookup second. Throws AssistantNotConfiguredError
 * when neither is available, so the route can answer honestly instead of
 * surfacing an SDK-internal message.
 */
export async function getZAI(): Promise<ZAIClient> {
  if (cached) return cached
  const config = envConfig() ?? jsonConfig()
  if (config) {
    cached = new ZAIConstructor(config)
    return cached
  }
  try {
    cached = await ZAI.create()
    return cached
  } catch (err) {
    if (err instanceof Error && /config/i.test(err.message)) throw new AssistantNotConfiguredError()
    throw err
  }
}
