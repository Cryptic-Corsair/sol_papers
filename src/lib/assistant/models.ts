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
 *              ZAI_* environment; openrouter → OPENROUTER_API_KEY).
 *   apiModel   the model identifier the provider's API actually receives.
 *   codename   the agent name the reader sees ("Study", "Focus", …) —
 *              models are presented as coworkers, never as raw model
 *              strings; the wire name never leaks into the selector.
 *
 * The route resolves `id` through this registry and injects `apiModel`
 * itself — an arbitrary model string from the browser is never trusted,
 * and Groq's org-prefixed names (`qwen/qwen3.8-27b`) never leak into the
 * client contract. Add, retire or rename a model by editing this one
 * table: the selector, the server allowlist, the persisted-preference
 * validation and the health check all follow it.
 *
 * The Gemini pair (Gemini 3.8 Flash, Gemini 4 Hydrogen) was retired: on
 * the deployments that carried it the models timed out behind their
 * thinking phase and returned answers that ignored the house method, and
 * a model a reader cannot rely on is worse than no model. The ids below
 * were verified against the providers' live documentation
 * (console.groq.com/docs/models, openrouter.ai — the four OpenRouter
 * slugs: google/gemma-4-31b-it:free, nvidia/nemotron-3-ultra-550b-a55b:free,
 * z-ai/glm-5.3:free, prime-intellect/intellect-4:free, all zero-cost
 * free-tier endpoints). A reader whose
 * saved preference points at a retired id falls back to the default (see
 * prefs.ts) — the selector simply stops offering it.
 */

export type ProviderId = 'groq' | 'openrouter'

export type AssistantModelId =
  | 'qwen-3.8-27b'
  | 'gpt-oss-120b'
  | 'gemma-4-31b'
  | 'nemotron-3-ultra'
  | 'glm-5.3'
  | 'intellect-4'

export interface AssistantModelDef {
  /** User-facing identifier the browser sends (allowlisted). */
  id: AssistantModelId
  /** Display name shown in the selector. */
  label: string
  /** The agent name the reader sees — the selector never shows model strings. */
  codename: string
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
    codename: 'Study',
    provider: 'groq',
    providerLabel: 'Groq',
    apiModel: 'qwen/qwen3.8-27b',
    description: 'The house default — strong reasoning and step-by-step teaching, fast streaming.',
    default: true,
  },
  {
    id: 'gpt-oss-120b',
    label: 'GPT-OSS 120B',
    codename: 'Focus',
    provider: 'groq',
    providerLabel: 'Groq',
    apiModel: 'openai/gpt-oss-120b',
    description: 'OpenAI’s open-weight 120B model on Groq — a deeper thinker for heavy derivations.',
  },
  {
    id: 'gemma-4-31b',
    label: 'Gemma 4 31B',
    codename: 'Drill',
    provider: 'openrouter',
    providerLabel: 'OpenRouter',
    apiModel: 'google/gemma-4-31b-it:free',
    description: 'Google’s open Gemma 4 on OpenRouter — quick, focused practice runs with a 256K context.',
  },
  {
    id: 'nemotron-3-ultra',
    label: 'Nemotron 3 Ultra',
    codename: 'Probe',
    provider: 'openrouter',
    providerLabel: 'OpenRouter',
    apiModel: 'nvidia/nemotron-3-ultra-550b-a55b:free',
    description: 'NVIDIA’s largest free reasoner on OpenRouter — a slow, thorough 550B thinker for hard derivations.',
  },
  {
    id: 'glm-5.3',
    label: 'GLM 5.3',
    codename: 'Mentor',
    provider: 'openrouter',
    providerLabel: 'OpenRouter',
    apiModel: 'z-ai/glm-5.3:free',
    description: 'Z.ai’s large-scale reasoner with a 1M-token context — patient, deep teaching on OpenRouter.',
  },
  {
    id: 'intellect-4',
    label: 'INTELLECT-4',
    codename: 'Sage',
    provider: 'openrouter',
    providerLabel: 'OpenRouter',
    apiModel: 'prime-intellect/intellect-4:free',
    description: 'Prime Intellect’s 284B long-horizon reasoner — a one-million-token workspace for whole-paper sessions.',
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
