/*
 * Single-model registry for the Sol Papers tutor.
 *
 * The browser sends only the stable application id below. The server
 * resolves it through this allowlist and supplies the provider model id;
 * a client can never choose an arbitrary upstream model.
 */

export type ProviderId = 'groq'
export type AssistantModelId = 'qwen-3.8-27b'

export interface AssistantModelDef {
  /** Stable application id sent by the browser. */
  id: AssistantModelId
  /** Name shown to the reader. */
  label: string
  /** Provider serving this model. */
  provider: ProviderId
  /** Human-readable provider name. */
  providerLabel: string
  /** Exact model id sent to the provider. */
  apiModel: string
  /** Short description for diagnostics and accessible labels. */
  description: string
  /** The only model used by the Sol Papers tutor. */
  default?: boolean
}

export const ASSISTANT_MODELS: readonly AssistantModelDef[] = [
  {
    id: 'qwen-3.8-27b',
    label: 'Qwen 3.8 27B',
    provider: 'groq',
    providerLabel: 'Groq',
    apiModel: 'qwen/qwen3.8-27b',
    description: 'The Sol Papers tutor: multimodal reasoning for clear, step-by-step explanations.',
    default: true,
  },
]

export const DEFAULT_MODEL_ID: AssistantModelId = 'qwen-3.8-27b'

const QWEN_MODEL = ASSISTANT_MODELS[0]

export function isAssistantModelId(value: unknown): value is AssistantModelId {
  return value === DEFAULT_MODEL_ID
}

/** Resolve the sole supported model; unknown ids never reach the provider. */
export function getModel(_id: string): AssistantModelDef {
  return QWEN_MODEL
}

type Parsed<T> = { ok: true; value: T } | { ok: false; error: string }

export function resolveModelSelection(raw: unknown): Parsed<AssistantModelDef> {
  if (raw === undefined || raw === null || raw === DEFAULT_MODEL_ID) {
    return { ok: true, value: QWEN_MODEL }
  }
  return { ok: false, error: 'Unknown model selection' }
}