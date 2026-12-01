/*
 * Icons for the shape primitives — shared by the shapes tool button and the
 * shapes drawer. Stroke-based, 24 px grid, matching the lucide chrome.
 */
import type { ShapeKind } from '@/lib/annotate/types'

export function ShapeIcon({ kind, size = 16 }: { kind: ShapeKind; size?: number }) {
  const common = {
    viewBox: '0 0 24 24',
    width: size,
    height: size,
    stroke: 'currentColor',
    strokeWidth: 2,
    fill: 'none',
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
    'aria-hidden': true,
  }
  switch (kind) {
    case 'line':
      return (
        <svg {...common}>
          <line x1="4" y1="20" x2="20" y2="4" />
        </svg>
      )
    case 'arrow':
      return (
        <svg {...common}>
          <line x1="4" y1="12" x2="19" y2="12" />
          <polyline points="13,6 19,12 13,18" />
        </svg>
      )
    case 'doubleArrow':
      return (
        <svg {...common}>
          <line x1="4" y1="12" x2="20" y2="12" />
          <polyline points="8,7 3,12 8,17" />
          <polyline points="16,7 21,12 16,17" />
        </svg>
      )
    case 'rect':
      return (
        <svg {...common}>
          <rect x="3.5" y="5" width="17" height="14" rx="1.5" />
        </svg>
      )
    case 'ellipse':
      return (
        <svg {...common}>
          <ellipse cx="12" cy="12" rx="8.5" ry="7.5" />
        </svg>
      )
    case 'triangle':
      return (
        <svg {...common}>
          <polygon points="12,4 20.5,19.5 3.5,19.5" />
        </svg>
      )
    case 'rightTriangle':
      return (
        <svg {...common}>
          <polygon points="4.5,4.5 4.5,19.5 19.5,19.5" />
          <polyline points="4.5,15.5 8.5,15.5 8.5,19.5" />
        </svg>
      )
    case 'axes':
      return (
        <svg {...common}>
          <line x1="4" y1="19.5" x2="20" y2="19.5" />
          <polyline points="16,15.5 20,19.5 16,23" transform="translate(0,-3)" />
          <line x1="4" y1="19.5" x2="4" y2="3.5" />
          <polyline points="0.5,7 4,3.5 7.5,7" transform="translate(0,0)" />
        </svg>
      )
    case 'star':
      return (
        <svg {...common}>
          <polygon points="12,2.5 15,8.6 21.6,9.6 16.8,14.2 18,20.8 12,17.6 6,20.8 7.2,14.2 2.4,9.6 9,8.6" />
        </svg>
      )
    case 'diamond':
      return (
        <svg {...common}>
          <polygon points="12,3 21,12 12,21 3,12" />
        </svg>
      )
  }
}
