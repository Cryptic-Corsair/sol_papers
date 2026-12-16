/*
 * The assistant's model registry — the single source of truth for which
 * models a reader may choose, who serves each one, and what it is called
 * on the wire.
 *
 * Three identifiers live here, deliberately kept apart:
 *
 *   id         the user-facing slug the browser sends. This is the only
 *              model identifier a client may ever supply, and it is
 *              allowlisted: anything outside this table is refused.
 *   provider   which credential set serves the model (groq → the existing
 *              ZAI_* environment, google → GEMINI_API_KEY).
 *   apiModel   the model identifier the provider's API actually receives.
 *
 * The route resolves `id` through this registry and injects `apiModel`
 * itself — an arbitrary model string from the browser is never trusted,
 * and Groq's org-prefixed names (`qwen/qwen3.8-27b`) never leak into the
 * client contract. Add, retire or rename a model by editing this one
 * table: the selector, the server allowlist, the persisted-preference
 * validation and the health check all follow it.
 *
 * The ids below were verified against the providers' live documentation
 * (console.groq.com/docs/models and aistudio.google.com/docs/models).
 */

export type ProviderId = 'groq' | 'google'

export type AssistantModelId =
  | 'qwen-3.8-27b'
  | 'gemini-3.8-flash'
  | 'gemini-4-hydrogen'
  | 'gpt-oss-120b'

export interface AssistantModelDef {
  /** User-facing identifier the browser sends (allowlisted). */
  id: AssistantModelId
  /** Display name shown in the selector. */
  label: string
  /** Which credential set serves the model. */
  provider: ProviderId
  /** Human name of the provider, shown in the selector. */
  providerLabel: string
  /** The model identifier the provider's API actually receives. */
  apiModel: string
  /** One-line description shown in the selector. */
  description: string
  /** The model readers get without a saved preference. */
  default?: boolean
}

export const ASSISTANT_MODELS: readonly AssistantModelDef[] = [
  {
    id: 'qwen-3.8-27b',
    label: 'Qwen 3.8 27B',
    provider: 'groq',
    providerLabel: 'Groq',
    apiModel: 'qwen/qwen3.8-27b',
    description: 'The house default — strong reasoning and step-by-step teaching, fast streaming.',
    default: true,
  },
  {
    id: 'gemini-3.8-flash',
    label: 'Gemini 3.8 Flash',
    provider: 'google',
    providerLabel: 'Google Gemini',
    apiModel: 'gemini-3.8-flash',
    description: 'Google’s fast workhorse — quick, capable answers for everyday study questions.',
  },
  {
    id: 'gemini-4-hydrogen',
    label: 'Gemini 4 Hydrogen',
    provider: 'google',
    providerLabel: 'Google Gemini',
    apiModel: 'gemini-4-hydrogen',
    description: 'Google’s newest efficiency tier — crisp answers at high speed.',
  },
  {
    id: 'gpt-oss-120b',
    label: 'GPT-OSS 120B',
    provider: 'groq',
    providerLabel: 'Groq',
    apiModel: 'openai/gpt-oss-120b',
    description: 'OpenAI’s open-weight 120B model on Groq — a capable backup for heavier questions.',
  },
]

/** The model readers get without a saved preference: Qwen 3.8 27B. */
export const DEFAULT_MODEL_ID: AssistantModelId = (
  ASSISTANT_MODELS.find((model) => model.default) ?? ASSISTANT_MODELS[0]
).id

const MODELS_BY_ID = new Map<string, AssistantModelDef>(ASSISTANT_MODELS.map((model) => [model.id, model]))

export function isAssistantModelId(value: unknown): value is AssistantModelId {
  return typeof value === 'string' && MODELS_BY_ID.has(value)
}

/** The definition for an allowlisted id; unknown ids fall back to the default. */
export function getModel(id: string): AssistantModelDef {
  return MODELS_BY_ID.get(id) ?? MODELS_BY_ID.get(DEFAULT_MODEL_ID)!
}

type Parsed<T> = { ok: true; value: T } | { ok: false; error: string }

/**
 * Validate a model selection arriving from the browser. Absent (an old
 * client, or a reader with no saved preference) resolves to the default
 * model — Qwen 3.8 27B. Anything present but outside the allowlist is
 * refused with a specific reason: the server never trusts a model string
 * it did not resolve itself, and it never silently substitutes another.
 */
export function resolveModelSelection(raw: unknown): Parsed<AssistantModelDef> {
  if (raw === undefined || raw === null) return { ok: true, value: getModel(DEFAULT_MODEL_ID) }
  if (!isAssistantModelId(raw)) return { ok: false, error: 'Unknown model selection' }
  return { ok: true, value: MODELS_BY_ID.get(raw)! }
}
