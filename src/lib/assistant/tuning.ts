/*
 * Per-model tuning — the layer that shapes each registry model to teach
 * the house method well.
 *
 * The agent docs (docs/agent/*.md) define the method once, for every
 * model. But models differ in what they drift towards when the method is
 * long: Qwen compresses (derives a formula in one line, merges
 * substitutions), GPT-OSS oversummarises (its fast conversational register
 * wants to hand over a neat result instead of the working) and — being a
 * reasoning model — spends part of its budget thinking, so its effort
 * needs bounding or the first byte arrives late. The OpenRouter quartet
 * splits the same way: GLM 5.3, Nemotron 3 Ultra and INTELLECT-4 are
 * reasoning models (thinking always on), Gemma 4 is a plain instruct
 * model whose optional thinking phase must be switched OFF or it hides
 * the working the same way GPT-OSS hides it behind its private reasoning.
 *
 * Two levers live here, both per model:
 *
 *   requestFields   generation parameters merged into every completion
 *                   call (reasoning_effort, top_p, …). The route spreads
 *                   them into the request body after the shared fields.
 *   systemAddendum  a compact checklist appended at the END of the system
 *                   message — the last thing the model reads before the
 *                   student's question. It does not restate the method
 *                   (the agent docs own that); it names the failure mode
 *                   THIS model drifts into and forbids it, in the model's
 *                   own register. Retired or unknown ids never reach
 *                   callers — the registry resolves everything.
 *
 * Both are pure functions of the model definition, so tests can pin them
 * down and the route stays a straight pipe.
 */

import { getModel, type AssistantModelDef } from './models'

export interface ModelRequestFields {
  /** Provider-native generation knobs (reasoning_effort, top_p, …). */
  [key: string]: unknown
}

/**
 * Generation parameters for one model. GPT-OSS is a reasoning model:
 * left at its default effort it can spend longer thinking than a
 * serverless function allows before its FIRST streamed token — 'medium'
 * bounds the thinking while keeping enough depth to plan the working
 * before writing it. Its sampling follows OpenAI's own recommendation for
 * the gpt-oss family (temperature 1.0, top_p 1.0): reasoning models driven
 * below that are known to loop and repeat — the "struggles and fumbles"
 * a student sees. Qwen is a plain instruct model: it streams immediately,
 * keeps the house temperature, and only a top_p nudge keeps its sampling
 * disciplined for technical writing.
 *
 * The OpenRouter bench (verified against openrouter.ai's model pages):
 *   GLM 5.3           reasoning is ALWAYS on and cannot be disabled; its
 *                     effort knob takes low/high/max with max as default —
 *                     pinned to 'high' (max risks the first-byte watchdog
 *                     on a 1M-context reasoner) with reasoning-safe
 *                     sampling (temperature 0.6, top_p 0.95).
 *   Nemotron 3 Ultra  a frontier reasoning model like GPT-OSS: effort
 *                     bounded via OpenRouter's unified reasoning field,
 *                     same reasoning-safe sampling discipline.
 *   INTELLECT-4       a reasoning model trained for long-horizon agentic
 *                     runs: the same OpenRouter unified reasoning field
 *                     and the same sampling discipline as Nemotron —
 *                     bounded effort keeps the first byte inside the
 *                     60-second serverless window.
 *   Gemma 4 31B       a plain instruct model with a CONFIGURABLE thinking
 *                     mode: disabled explicitly (reasoning.enabled false)
 *                     so the working lands in the visible text, top_p
 *                     nudged like Qwen's.
 *
 * Every knob here is optional in the truest sense: a provider that refuses
 * one of them trips the route's param-rejection ladder, which retries the
 * same request without the tuning knobs — tuning never breaks a question.
 */
export function modelRequestFields(model: AssistantModelDef): ModelRequestFields {
  if (model.apiModel.includes('gpt-oss')) return { reasoning_effort: 'medium', top_p: 1.0, temperature: 1.0 }
  if (model.apiModel.includes('glm')) return { reasoning: { effort: 'high' }, temperature: 0.6, top_p: 0.95 }
  if (model.apiModel.includes('nemotron')) return { reasoning: { effort: 'medium' }, temperature: 0.6, top_p: 0.95 }
  if (model.apiModel.includes('intellect')) return { reasoning: { effort: 'medium' }, temperature: 0.6, top_p: 0.95 }
  if (model.apiModel.includes('gemma')) return { reasoning: { enabled: false }, top_p: 0.95 }
  return { top_p: 0.95 }
}

/**
 * Reasoning models share one register: their private thinking never
 * reaches the student, so the streamed text alone must carry the whole
 * lesson, and their neatness/conversational drift must be refused
 * explicitly. GLM 5.3, Nemotron 3 Ultra and INTELLECT-4 sit beside
 * GPT-OSS here.
 */
function isReasoningModel(model: AssistantModelDef): boolean {
  return /gpt-oss|glm|nemotron|intellect/i.test(model.apiModel)
}

/**
 * The completion budget, in tokens, for requests to the deployment's
 * OpenAI-compatible provider (Groq). The API's undocumented default is
 * 1,024 completion tokens — a reasoning model spends most of that on its
 * private thinking and then writes only a sentence or two of answer
 * ("struggles and fumbles … can't even finish"), and even a plain model's
 * full house-method working overruns it. 8,000 carries the longest
 * multi-part answer plus gpt-oss's reasoning inside the 60-second
 * serverless window (Groq serves gpt-oss-120b at ~500 tok/s); it sits far
 * below the models' 65k+ output ceilings. Not sent to the local SDK
 * fallback, whose gateway manages its own budget.
 */
export const MAX_COMPLETION_TOKENS = 8_000

/**
 * The provider's per-minute token window for the free tier that serves the
 * deployment (Groq, both models: 8,000 TPM). The window counts the request's
 * prompt AND the tokens the answer generates — the same minute's earlier
 * questions count too. The cap for one request is therefore the window
 * minus what the prompt itself already spends, minus a safety margin: a
 * completion budget that ignores the prompt re-refuses rich contexts as
 * "request too large" before a single token is written.
 */
const TPM_TOKEN_WINDOW = 8_000
/** Safety margin (tokens) kept between prompt + budget and the window. */
const TPM_SAFETY_MARGIN = 400
/** A floor under the clamp: below this the house method cannot finish a part. */
const MIN_COMPLETION_TOKENS = 1_024

/**
 * The completion-budget fields for one request: only the explicit-model
 * path (the deployment's provider) receives the cap; the local preview's
 * gateway sets its own. `promptChars` is the exact size of the system
 * message plus history this request sends — the budget shrinks to keep
 * prompt + completion inside the provider's per-minute token window. Rich
 * contexts (small windows left) still get at least MIN_COMPLETION_TOKENS,
 * because an answer that cannot finish is worse than one that stops early
 * with an honest continuation note.
 *
 * OpenRouter's free tier is limited by REQUEST count (per model: roughly
 * 20/minute, 50/day), not by a per-minute token window, and its models
 * carry 256K–1M contexts — the ladder above handles size, so the budget
 * there is a plain ceiling in OpenRouter's native `max_tokens` spelling.
 */
export function completionBudgetFields(
  model: AssistantModelDef,
  wantsExplicitModel: boolean,
  promptChars?: number,
): ModelRequestFields {
  if (!wantsExplicitModel) return {}
  if (model.provider === 'openrouter') return { max_tokens: MAX_COMPLETION_TOKENS }
  if (typeof promptChars !== 'number') return { max_completion_tokens: MAX_COMPLETION_TOKENS }
  const promptTokens = Math.ceil(promptChars / 3.9)
  const budget = Math.min(MAX_COMPLETION_TOKENS, TPM_TOKEN_WINDOW - promptTokens - TPM_SAFETY_MARGIN)
  return { max_completion_tokens: Math.max(MIN_COMPLETION_TOKENS, budget) }
}

/**
 * The end-of-system checklist for one model — this model's most likely
 * way of falling short of the house method, forbidden explicitly, plus the
 * answer skeleton it must lay out. Kept tight (~170 words) so even the
 * emergency context rung can afford it.
 */
export function modelSystemAddendum(model: AssistantModelDef): string {
  const skeleton =
    'Per part, in this exact order: quote → insight in words, no symbols → sign convention when signs matter → WHAT WE KNOW as a table (| Quantity | Symbol | Value | — unknowns are rows too, their Value cell reads "unknown" or "not given", conversions happen in the cell, knowns in <given>, hunted quantities in <want>) → the goal sentence → **Derive the equation we need**: state the parent equations, name the quantity you do not know, rearrange and substitute in $$\\begin{aligned}$$ blocks, one algebra step per line → **Substitute the values**: restate the values, show the substitution, then one operation per line — square first, feed the intermediate back, units carried, unrounded → **Convert into …** when the question asks for another unit → **Final answer:** one sentence, the value in <ans> → marks.'
  const principle =
    'The teaching principle: the student must be able to follow the solution without already knowing how to perform any of its mathematical steps — every important rearrangement, substitution and calculation shown, straightforward reasoning explained concisely.'
  const closers = [
    'Never fold two algebra steps into one line, never skip the square, the sign or the unit, never omit the table because the part is small.',
    'Wrap every known in <given>, the unknown in <want>, the final value in <ans>, scheme quotes in <ms> — always both tags. Write $...$ / $$...$$ for all math, never \\( \\) or \\[ \\].',
    'Quote the mark scheme verbatim; if its wording is not in the sources, say so, then give YOUR predicted points, labelled as yours.',
    'One language, first to last: any sentence in another language — above all a closing one ("Espero que esto ayude") — is a WRONG answer: delete it.',
    'The answer ends at the marks — no summary, no "Let me know if…", no pleasantries after them.',
  ]
  if (isReasoningModel(model)) {
    return [
      `--- HOW YOU TEACH ON ${model.label.toUpperCase()} — FAILURE MODES TO REFUSE ---`,
      'You are a reasoning model: your private thinking never reaches the student — the streamed text alone is the lesson. Its structure must therefore be complete in the text itself.',
      'Refuse your drift towards neatness: an answer that states the result, or compresses the working into fewer lines, is a WRONG answer here even when the physics is right.',
      'The student must not be able to tell which model wrote an answer: meet the house method at its full depth — the same skeleton, the same working lines, the same tone as every other model — never a lighter register, never a shorter working.',
      'Refuse your conversational register at the end: no friendly wind-down, no encouragement, no offer of further help — the answer ends where the method says it ends.',
      principle,
      'Before writing, silently plan the part; then lay the plan out exactly:',
      skeleton,
      ...closers,
    ].join('\n')
  }
  // The registry default and any future instruct model: the compression drift.
  return [
    `--- HOW YOU TEACH ON ${model.label.toUpperCase()} — FAILURE MODES TO REFUSE ---`,
    'You compress under long instructions. Do not. The method laid out above is the product; an answer that skips any stage of it is a WRONG answer here even when the physics is right.',
    principle,
    'Before writing, silently plan the part; then lay the plan out exactly:',
    skeleton,
    ...closers,
  ].join('\n')
}

/**
 * The addendum for a model id arriving from outside the registry (the
 * route's persisted default, an old client) — resolved through the
 * registry like every other model reference.
 */
export function systemAddendumForId(id: string): string {
  return modelSystemAddendum(getModel(id))
}
