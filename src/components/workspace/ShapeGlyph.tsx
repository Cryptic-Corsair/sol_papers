'use client'

/*
 * Glyphs for the shape primitives — shared by the shapes button and the
 * shapes palette. These depict the shape itself (a rectangle draws a
 * rectangle), so unlike the chrome icons they are drawn by hand on the
 * 24 grid rather than pulled from lucide.
 */

import type { ReactNode, SVGProps } from 'react'
import type { ShapeKind } from '@/lib/annotate/types'

function Svg({
  size = 17,
  children,
  ...rest
}: { size?: number; children: ReactNode } & SVGProps<SVGSVGElement>) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
      {...rest}
    >
      {children}
    </svg>
  )
}

const S = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 2.1,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
} as const

export function ShapeGlyph({ kind, size = 17 }: { kind: ShapeKind; size?: number }) {
  switch (kind) {
    case 'line':
      return (
        <Svg size={size}>
          <path {...S} d="M4.6 19.4 19.4 4.6" />
        </Svg>
      )
    case 'arrow':
      return (
        <Svg size={size}>
          <path {...S} d="M4.6 12h13.2M13.4 6.6 19.4 12l-6 5.4" />
        </Svg>
      )
    case 'doubleArrow':
      return (
        <Svg size={size}>
          <path {...S} d="M6 12h12M9.4 7.4 4.6 12l4.8 4.6M14.6 7.4l4.8 4.6-4.8 4.6" />
        </Svg>
      )
    case 'rect':
      return (
        <Svg size={size}>
          <rect x="3.8" y="5.4" width="16.4" height="13.2" rx="2.4" />
        </Svg>
      )
    case 'ellipse':
      return (
        <Svg size={size}>
          <circle cx="12" cy="12" r="8.4" />
        </Svg>
      )
    case 'triangle':
      return (
        <Svg size={size}>
          <path {...S} d="M12 3.8 21 20H3Z" />
        </Svg>
      )
    case 'rightTriangle':
      return (
        <Svg size={size}>
          <path {...S} d="M4.6 4.6v14.8h14.8Z" />
        </Svg>
      )
    case 'axes':
      return (
        <Svg size={size}>
          <path
            fill="none"
            stroke="currentColor"
            strokeWidth={2.1}
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M4.4 19.6h15M4.4 19.6V4.6M15.6 16.4l3.8 3.2-3.8 3.2M1.2 8.4l3.2-3.8 3.2 3.8"
          />
        </Svg>
      )
    case 'star':
      return (
        <Svg size={size}>
          <path
            {...S}
            d="m12 2.6 2.7 5.9 6.4.7-4.8 4.3 1.3 6.3L12 16.6l-5.6 3.2 1.3-6.3L2.9 9.2l6.4-.7Z"
          />
        </Svg>
      )
    case 'diamond':
      return (
        <Svg size={size}>
          <path {...S} d="m12 2.8 9.2 9.2L12 21.2 2.8 12Z" />
        </Svg>
      )
  }
}
