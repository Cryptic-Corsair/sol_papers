/*
 * The assistant pane's persisted preferences — the pane width and the
 * chosen answering model — in one localStorage record under the reader's
 * usual 'sp-' prefix ('sp-assistant-prefs').
 *
 * The record predates the model selector (it held only the width), so
 * both fields are optional on disk and validated on read: a record
 * written by the previous build still loads, an unknown or retired model
 * id falls back to the registry default (Qwen 3.8 27B) rather than
 * breaking the next request, and a corrupt record starts fresh. No
 * server round-trip: the choice belongs to the browser until it rides
 * along with the next question.
 */

import { DEFAULT_MODEL_ID, isAssistantModelId, type AssistantModelId } from './models'

export interface AssistantPrefs {
  /** Pane width in px, clamped to the same range the pane enforces. */
  width: number
  /** The answering model the reader last chose. */
  model: AssistantModelId
}

/** localStorage key — the pane width already lived here. */
export const PREFS_KEY = 'sp-assistant-prefs'

export const WIDTH_DEFAULT = 400
export const WIDTH_MIN = 300
export const WIDTH_MAX = 800

/** Read the persisted preferences, falling back to the defaults field by field. */
export function loadAssistantPrefs(): AssistantPrefs {
  const prefs: AssistantPrefs = { width: WIDTH_DEFAULT, model: DEFAULT_MODEL_ID }
  if (typeof window === 'undefined') return prefs
  try {
    const raw = window.localStorage.getItem(PREFS_KEY)
    if (!raw) return prefs
    const parsed = JSON.parse(raw) as { width?: unknown; model?: unknown }
    const width = Number(parsed?.width)
    if (Number.isFinite(width)) prefs.width = Math.min(WIDTH_MAX, Math.max(WIDTH_MIN, Math.round(width)))
    // A retired or unknown model id (the registry moved on) falls back to
    // the default instead of riding into the next request.
    if (isAssistantModelId(parsed?.model)) prefs.model = parsed.model
  } catch {
    /* corrupt or unavailable storage — the defaults stand */
  }
  return prefs
}

/** Patch the persisted preferences. Missing fields keep their current value. */
export function saveAssistantPrefs(patch: Partial<Pick<AssistantPrefs, 'width' | 'model'>>): void {
  if (typeof window === 'undefined') return
  try {
    const next = { ...loadAssistantPrefs(), ...patch }
    window.localStorage.setItem(PREFS_KEY, JSON.stringify(next))
  } catch {
    /* quota or privacy mode — the session keeps its in-memory values */
  }
}
