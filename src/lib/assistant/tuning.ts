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
 * needs bounding or the first byte arrives late.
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
 * before writing it. Qwen is a plain instruct model: it streams
 * immediately, and only a top_p nudge keeps its sampling disciplined for
 * technical writing.
 */
export function modelRequestFields(model: AssistantModelDef): ModelRequestFields {
  if (model.apiModel.includes('gpt-oss')) return { reasoning_effort: 'medium', top_p: 0.95 }
  return { top_p: 0.95 }
}

/**
 * The end-of-system checklist for one model — this model's most likely
 * way of falling short of the house method, forbidden explicitly. Kept
 * tight (~140 words) so even the emergency context rung can afford it.
 */
export function modelSystemAddendum(model: AssistantModelDef): string {
  if (model.apiModel.includes('gpt-oss')) {
    return [
      `--- HOW YOU TEACH ON ${model.label.toUpperCase()} — FAILURE MODES TO REFUSE ---`,
      'You are a reasoning model: your private thinking never reaches the student — the streamed text alone is the lesson. Its structure must therefore be complete in the text itself.',
      'Refuse your drift towards neatness: an answer that states the result, or compresses the working into fewer lines, is a WRONG answer here even when the physics is right.',
      'Before writing, silently plan per part: quote → knowns → principle → derivation lines → substitution lines → value → marks; then lay exactly that plan out, every stage as its own visible lines.',
      'Derive every equation from its parents in $$ lines with a sentence per line. Substitute one operation per $$ line with units carried. Never fold two algebra steps into one line. Never skip the square, the sign or the unit.',
      'Wrap every known in <given>, the unknown in <want>, the final value in <ans>, scheme quotes in <ms> — always both tags. Write $...$ / $$...$$ for all math, never \\( \\) or \\[ \\].',
      'Quote the mark scheme verbatim; if its wording is not in the sources, say so, then give YOUR predicted points, labelled as yours.',
    ].join('\n')
  }
  // The registry default and any future instruct model: the compression drift.
  return [
    `--- HOW YOU TEACH ON ${model.label.toUpperCase()} — FAILURE MODES TO REFUSE ---`,
    'You compress under long instructions. Do not. The method below the surface is the product; an answer that skips any stage is a WRONG answer here even when the physics is right.',
    'Before writing, silently plan per part: quote → knowns → principle → derivation lines → substitution lines → value → marks; then lay exactly that plan out, every stage as its own visible lines.',
    'Derive every equation from its parents in $$ display lines, one algebra step per line, each with a few words saying what that line did — never a formula stated cold, never two algebra steps in one line.',
    'Substitute one operation per $$ line, units carried through: convert, square, multiply — each its own line; intermediate values unrounded; round once at the end, significant figures said.',
    'Open every part with the full knowns list — one <given> line per fact, conversions done right there (83 ms = 0.083 s), the unknown in <want>, anything not given listed as not given.',
    'Wrap every known in <given>, the unknown in <want>, the final value in <ans>, scheme quotes in <ms> — always both tags. Write $...$ / $$...$$ for all math, never \\( \\) or \\[ \\].',
    'Quote the mark scheme verbatim; if its wording is not in the sources, say so, then give YOUR predicted points, labelled as yours.',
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
