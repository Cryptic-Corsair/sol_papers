'use client'

/*
 * Wiring between the pointer surface and the per-page ink layers.
 *
 * The surface (one, wrapping all page slots) owns pointer routing; the ink
 * layers (one per page) own the canvases. Layers register a small handle into
 * a registry provided by the surface, so the surface can render live ink on
 * exactly the page it belongs to without lifting ephemeral gesture state
 * through React (which would re-render at input frequency).
 */

import { createContext } from 'react'
import type { Stroke } from '@/lib/annotate/types'

/** Ephemeral, in-progress visuals for one page's live canvas. */
export interface LiveScene {
  /** Stroke currently being drawn (not yet committed). */
  stroke?: Stroke | null
  /** Lasso path being traced. */
  lasso?: number[][] | null
  /** Selected strokes being dragged, translated by (dx, dy). */
  ghost?: { strokes: Stroke[]; dx: number; dy: number } | null
}

export interface InkHandle {
  /** Client point → normalized page coordinates (null when unmeasurable). */
  clientToPage(clientX: number, clientY: number): { u: number; v: number } | null
  /** Show live gesture visuals on this page's overlay canvas. */
  renderLive(scene: LiveScene | null): void
  /** Temporarily exclude strokes from the committed layer (drag ghost). */
  setHidden(ids: Set<string> | null): void
}

export const InkRegistryContext = createContext<{
  register: (page: number, handle: InkHandle | null) => void
} | null>(null)
