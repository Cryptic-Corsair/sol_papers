/*
 * Qwen-specific generation settings and the final teaching checklist.
 *
 * The shared teaching method lives in docs/agent/*.md. These request
 * settings keep Qwen in its reasoning mode for multi-step STEM questions,
 * while the concise addendum reinforces the behaviours most important to
 * the Sol Papers experience.
 */

import type { AssistantModelDef } from './models'

export interface ModelRequestFields {
  [key: string]: unknown
}

/**
 * Qwen 3.8 supports controllable reasoning effort. Medium keeps the model
 * in reasoning mode for calculations and derivations without needlessly
 * pushing every request to the slowest setting. These sampling values
 * follow the provider's documented thinking-mode defaults.
 */
export function modelRequestFields(_model: AssistantModelDef): ModelRequestFields {
  return {
    reasoning_effort: 'medium',
    top_p: 0.95,
    top_k: 20,
    min_p: 0,
  }
}

/** A short reminder appended last so the teaching priorities stay salient. */
export function modelSystemAddendum(model: AssistantModelDef): string {
  return [
    `--- SOL PAPERS TEACHING CHECKLIST — ${model.label.toUpperCase()} ---`,
    'Teach the method, not just the answer. Begin with the known quantities, their units, the unknowns, and any values implied by the wording.',
    'Explain why an equation applies. If the required formula is derived by combining equations, show the parent equations and the algebra that connects them. Never introduce a derived result without showing where it came from.',
    'Do not assume an initial velocity is zero, a final velocity is zero, or a time interval is a full journey unless the question establishes it. State the sign convention and explain the direction of acceleration.',
    'Show every meaningful arithmetic operation. Write the actual multiplication when squaring a value, carry units, keep intermediate values unrounded, and round only at the end.',
    'Keep the layout compact: group related transformations in one aligned display block, one operation per row. Do not turn every equation line into a separate large display block.',
    'Use ordinary bold prose for the final answer, with its unit. Do not put the answer in a decorative mathematical frame. Never output raw LaTeX delimiters other than $...$ and $$...$$.',
    'Use only the supplied paper and mark scheme for claims about that paper. Quote official marking points exactly inside <ms>…</ms> and cite the page when available; otherwise state that the wording is unavailable and label any suggested points as a prediction.',
  ].join('\n')
}