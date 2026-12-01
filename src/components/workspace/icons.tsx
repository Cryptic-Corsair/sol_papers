/*
 * The reader's own icon set — clean, filled, minimalist glyphs on a 24 grid.
 *
 * Deliberately NOT lucide: the reader needs one coherent voice. Solid glyphs
 * are true fills; inherently linear glyphs (loops, arrows) use a heavy
 * 2.4–2.6 round stroke so the whole set reads with the same bold, quiet
 * weight at every size. Icons inherit `currentColor` (white on the dark
 * chrome) — except the pens, which take their ink color so the active nib
 * reads at a glance.
 */

import type { SVGProps } from 'react'

type IconProps = Omit<SVGProps<SVGSVGElement>, 'viewBox'> & { size?: number }

function Svg({ size = 20, children, ...rest }: IconProps) {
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
  strokeWidth: 2.4,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
} as const

/* ---------------------------------------------------------------- chrome */

/** Books on a shelf — the paper library. */
export function IconLibrary(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="3.4" y="3.4" width="4.4" height="17.2" rx="1.9" />
      <rect x="9.6" y="3.4" width="4.4" height="17.2" rx="1.9" />
      <g transform="rotate(13 18.7 12)">
        <rect x="16.4" y="3.4" width="4.4" height="17.2" rx="1.9" />
      </g>
    </Svg>
  )
}

/** Full screen: brackets at the four corners. */
export function IconExpand(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M9.4 3.6H6.4a2.8 2.8 0 0 0-2.8 2.8v3" />
      <path {...S} d="M14.6 3.6h3a2.8 2.8 0 0 1 2.8 2.8v3" />
      <path {...S} d="M9.4 20.4H6.4a2.8 2.8 0 0 1-2.8-2.8v-3" />
      <path {...S} d="M14.6 20.4h3a2.8 2.8 0 0 0 2.8-2.8v-3" />
    </Svg>
  )
}

/** Leave full screen: the same brackets folded inward. */
export function IconContract(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M3.6 9.4h3a2.8 2.8 0 0 0 2.8-2.8v-3" />
      <path {...S} d="M20.4 9.4h-3a2.8 2.8 0 0 1-2.8-2.8v-3" />
      <path {...S} d="M3.6 14.6h3a2.8 2.8 0 0 1 2.8 2.8v3" />
      <path {...S} d="M20.4 14.6h-3a2.8 2.8 0 0 0-2.8 2.8v3" />
    </Svg>
  )
}

/** Search: filled ring with a stubby handle. */
export function IconSearch(props: IconProps) {
  return (
    <Svg {...props}>
      <circle cx="10.8" cy="10.8" r="7.1" fill="none" stroke="currentColor" strokeWidth="2.7" />
      <path {...S} d="M16.2 16.2 20 20" />
    </Svg>
  )
}

/** Settings gear, generated once as a path (teeth + hole via evenodd). */
const GEAR_PATH = (() => {
  const cx = 12
  const cy = 12
  const teeth = 8
  const step = (Math.PI * 2) / teeth
  const rRoot = 7.6
  const rTip = 10.5
  const pts: string[] = []
  for (let i = 0; i < teeth; i++) {
    const a = i * step
    const p = (r: number, ang: number) => `${(cx + Math.cos(ang) * r).toFixed(2)} ${(cy + Math.sin(ang) * r).toFixed(2)}`
    pts.push(`${p(rRoot, a)} ${p(rTip, a + step * 0.16)} ${p(rTip, a + step * 0.44)} ${p(rRoot, a + step * 0.6)}`)
  }
  const hole: string[] = []
  for (let i = 0; i < 20; i++) {
    const a = (i / 20) * Math.PI * 2
    hole.push(`${(cx + Math.cos(a) * 3.7).toFixed(2)} ${(cy + Math.sin(a) * 3.7).toFixed(2)}`)
  }
  return `M${pts.join(' L')} Z M${hole.join(' L')} Z`
})()

export function IconGear(props: IconProps) {
  return (
    <Svg {...props}>
      <path d={GEAR_PATH} fillRule="evenodd" stroke="currentColor" strokeWidth="1.1" strokeLinejoin="round" />
    </Svg>
  )
}

export function IconClose(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} strokeWidth={2.6} d="M6.2 6.2l11.6 11.6M17.8 6.2 6.2 17.8" />
    </Svg>
  )
}

export function IconCheck(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M4.8 12.6l4.6 4.6L19.2 7.4" />
    </Svg>
  )
}

export function IconChevronDown(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M5.4 9.2 12 15.8l6.6-6.6" />
    </Svg>
  )
}

export function IconChevronUp(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M5.4 14.8 12 8.2l6.6 6.6" />
    </Svg>
  )
}

export function IconChevronLeft(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M14.8 5.4 8.2 12l6.6 6.6" />
    </Svg>
  )
}

export function IconChevronRight(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M9.2 5.4 15.8 12l-6.6 6.6" />
    </Svg>
  )
}

export function IconPlus(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M12 5v14M5 12h14" />
    </Svg>
  )
}

export function IconMinus(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M5 12h14" />
    </Svg>
  )
}

/* ------------------------------------------------------------ ink tools */

/** Fountain-pen nib — the Annotate gate. */
export function IconNib(props: IconProps) {
  return (
    <Svg {...props}>
      <path
        fillRule="evenodd"
        d="M12 2.7c3.1 2.1 4.9 5.2 4.9 8.6 0 1.5-.5 2.9-1.4 4.1l-2.7 5.8a1.7 1.7 0 0 1-1.6 1.1 1.7 1.7 0 0 1-1.6-1.1l-2.7-5.8a6.9 6.9 0 0 1-1.4-4.1c0-3.4 1.8-6.5 4.9-8.6Zm0 7.1a2.3 2.3 0 1 0 0 4.6 2.3 2.3 0 0 0 0-4.6Z"
      />
    </Svg>
  )
}

/**
 * A pen, tinted by its ink: colored barrel and tip, one light band so it
 * reads on any chrome. `ink` is the current nib color.
 */
export function IconPen({ ink = '#1f1d1a', ...props }: IconProps & { ink?: string }) {
  return (
    <Svg {...props}>
      <g transform="rotate(45 12 12)">
        <rect x="10.55" y="2.2" width="2.9" height="13.4" rx="1.3" fill={ink} />
        <path d="M10.55 15.6h2.9L12 19.6Z" fill={ink} />
        <rect x="10.15" y="12.9" width="3.7" height="1.9" rx="0.95" fill="currentColor" />
      </g>
    </Svg>
  )
}

/** Eraser slab, two-tone so the bevel reads. */
export function IconEraser(props: IconProps) {
  return (
    <Svg {...props}>
      <g transform="rotate(-38 12 12)">
        <rect x="4.4" y="7.4" width="15.2" height="8.4" rx="2.2" />
        <rect x="4.4" y="7.4" width="6.6" height="8.4" rx="2.2" opacity="0.45" />
        <rect x="3.2" y="17.6" width="17.6" height="2.3" rx="1.15" opacity="0.45" />
      </g>
    </Svg>
  )
}

/** The lasso: a rope loop with the rope's coiled end — heavy stroke. */
export function IconLasso(props: IconProps) {
  return (
    <Svg {...props}>
      <path
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M9.4 15.2C6.7 14.4 5 12.4 5.4 10 5.8 7.4 8.5 5.5 11.8 5.5c3.3 0 6 1.9 6.4 4.4.4 2.6-1.7 4.7-4.4 5.4-1.5.4-3 .4-4.4-.1"
      />
      <path
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        d="M9.4 15.2C7.4 16 6.4 17.3 6.6 18.7c.2 1.3 1.5 1.9 2.8 1.5 1.1-.4 1.7-1.4 1.5-2.4"
      />
    </Svg>
  )
}

/** Shapes: filled square + outlined circle. */
export function IconShapes(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="3.4" y="3.4" width="10.4" height="10.4" rx="2.1" />
      <circle cx="15.8" cy="15.8" r="4.9" fill="none" stroke="currentColor" strokeWidth="2.3" />
    </Svg>
  )
}

/** Text: a solid T. */
export function IconText(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="4.4" y="4.2" width="15.2" height="2.9" rx="1" />
      <rect x="10.5" y="4.2" width="3" height="15.6" rx="1" />
    </Svg>
  )
}

/** Highlighter: marker body + the swath it leaves. */
export function IconHighlighter(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M14.3 3.7a2 2 0 0 0-2.8 0l-6.6 6.6a2 2 0 0 0 0 2.8l2.6 2.6h3.9l6.6-6.6a2 2 0 0 0 0-2.8l-3.7-2.6Z" />
      <path {...S} strokeWidth={2.3} d="M4.4 19.6h15.2" />
    </Svg>
  )
}

/** Undo / redo: hooked arrows. */
export function IconUndo(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M8.2 4.8 3.6 9.4l4.6 4.6" />
      <path {...S} d="M3.6 9.4h10.2a5.6 5.6 0 0 1 5.6 5.6v.4" />
    </Svg>
  )
}

export function IconRedo(props: IconProps) {
  return (
    <Svg {...props}>
      <path {...S} d="M15.8 4.8l4.6 4.6-4.6 4.6" />
      <path {...S} d="M20.4 9.4H10.2a5.6 5.6 0 0 0-5.6 5.6v.4" />
    </Svg>
  )
}

export function IconTrash(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="3.9" y="4.4" width="16.2" height="2.7" rx="1.3" />
      <path d="M9.6 2.6h4.8a1.2 1.2 0 0 1 1.2 1.2v.6H8.4v-.6a1.2 1.2 0 0 1 1.2-1.2Z" />
      <path d="M5.5 8.5h13l-1 11.1a2.5 2.5 0 0 1-2.5 2.3H9a2.5 2.5 0 0 1-2.5-2.3l-1-11.1Z" />
    </Svg>
  )
}

/** Duplicate: two stacked rounds. */
export function IconDuplicate(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="8.2" y="8.2" width="12" height="12" rx="2.6" />
      <path d="M5.2 15.6h-.4A2.6 2.6 0 0 1 2.2 13V5.2a2.6 2.6 0 0 1 2.6-2.6H13a2.6 2.6 0 0 1 2.6 2.6v.4h-2.2a1 1 0 0 0-.1-.4H5.1a.4.4 0 0 0-.4.4v8.2a1 1 0 0 0 .4.1Z" opacity={0.5} />
    </Svg>
  )
}

/* ------------------------------------------------------------- utilities */

/** Download: filled arrow dropping into a tray. */
export function IconDownload(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M12 3.2c.75 0 1.35.6 1.35 1.35v7.1l2.3-2.3a1.35 1.35 0 0 1 1.9 1.92l-4.6 4.6a1.35 1.35 0 0 1-1.9 0l-4.6-4.6a1.35 1.35 0 0 1 1.9-1.92l2.3 2.3v-7.1c0-.75.6-1.35 1.35-1.35Z" />
      <path {...S} strokeWidth={2.3} d="M4.6 15.4v2.4a2.6 2.6 0 0 0 2.6 2.6h9.6a2.6 2.6 0 0 0 2.6-2.6v-2.4" />
    </Svg>
  )
}

/** Printer: solid body, paper peeking through. */
export function IconPrint(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M7.1 3.4h9.8v3.4H7.1Z" opacity={0.6} />
      <path d="M5.6 8.2h12.8a3.2 3.2 0 0 1 3.2 3.2v3.8a3.2 3.2 0 0 1-3.2 3.2h-1.2v-3H7.8v3H5.6a3.2 3.2 0 0 1-3.2-3.2v-3.8a3.2 3.2 0 0 1 3.2-3.2Z" />
      <path d="M9.4 15.4h5.2v4.4a1.2 1.2 0 0 1-1.2 1.2h-2.8a1.2 1.2 0 0 1-1.2-1.2Z" />
    </Svg>
  )
}

/** Theme: sun (rays + solid core). */
export function IconSun(props: IconProps) {
  return (
    <Svg {...props}>
      <circle cx="12" cy="12" r="4.2" />
      <g stroke="currentColor" strokeWidth="2.2" strokeLinecap="round">
        <path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.35 5.35l1.55 1.55M17.1 17.1l1.55 1.55M18.65 5.35 17.1 6.9M6.9 17.1l-1.55 1.55" />
      </g>
    </Svg>
  )
}

/** Theme: solid crescent moon. */
export function IconMoon(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M20.2 14.6A8.6 8.6 0 0 1 9.4 3.8a8.6 8.6 0 1 0 10.8 10.8Z" />
    </Svg>
  )
}

/** Theme: follow the system. */
export function IconMonitor(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="3.2" y="4.2" width="17.6" height="11.6" rx="2.2" />
      <path {...S} strokeWidth={2.2} d="M9 19.8h6M12 15.8v4" />
    </Svg>
  )
}

/** Page display: stacked pages. */
export function IconPages(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="4.6" y="3.4" width="14.8" height="6.2" rx="1.8" />
      <rect x="4.6" y="11.6" width="14.8" height="6.2" rx="1.8" opacity="0.45" />
    </Svg>
  )
}

export function IconKeyboard(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="2.6" y="5.6" width="18.8" height="12.8" rx="2.6" fill="none" stroke="currentColor" strokeWidth="2.3" />
      <g opacity="0.9">
        <rect x="5.8" y="8.6" width="2.2" height="2.2" rx="0.7" />
        <rect x="9.4" y="8.6" width="2.2" height="2.2" rx="0.7" />
        <rect x="13" y="8.6" width="2.2" height="2.2" rx="0.7" />
        <rect x="16.6" y="8.6" width="2.2" height="2.2" rx="0.7" />
        <rect x="7.6" y="12.6" width="8.8" height="2.2" rx="0.9" />
      </g>
    </Svg>
  )
}

export function IconInfo(props: IconProps) {
  return (
    <Svg {...props}>
      <circle cx="12" cy="12" r="9" />
      <circle cx="12" cy="7.9" r="1.5" fill="var(--r-panel, #fff)" />
      <rect x="10.5" y="10.8" width="3" height="6.6" rx="1.5" fill="var(--r-panel, #fff)" />
    </Svg>
  )
}

/* ------------------------------------------------------- input modes */

/** Finger + stylus: a filled hand. */
export function IconHand(props: IconProps) {
  return (
    <Svg {...props}>
      <path d="M8.1 12.4V6.3a1.4 1.4 0 0 1 2.8 0v5M10.9 11.3V4.9a1.4 1.4 0 0 1 2.8 0v6.4M13.7 11.3V6.1a1.4 1.4 0 0 1 2.8 0v6.9M16.5 13v-3.6a1.3 1.3 0 0 1 2.6 0v4.9c0 4.2-2.6 6.9-6.5 6.9-3 0-4.6-1.3-6.1-3.8l-2-3.3c-.9-1.5 1.1-2.9 2.4-1.7l1.2 1.2Z" />
    </Svg>
  )
}

/** Stylus only: a filled pen, vertical, tip down. */
export function IconStylus(props: IconProps) {
  return (
    <Svg {...props}>
      <rect x="10.4" y="2.8" width="3.2" height="12.2" rx="1.4" />
      <rect x="9.9" y="12.6" width="4.2" height="2" rx="1" opacity="0.45" />
      <path d="M10.4 14.6h3.2L12 21.2Z" />
    </Svg>
  )
}

/* --------------------------------------------------------- shape glyphs */

import type { ShapeKind } from '@/lib/annotate/types'

/** The shape primitives, filled-minimalist, shared by button and drawer. */
export function ShapeGlyph({ kind, size = 17 }: { kind: ShapeKind; size?: number }) {
  const sw = 2.1
  switch (kind) {
    case 'line':
      return (
        <Svg size={size}>
          <path {...S} strokeWidth={sw} d="M4.6 19.4 19.4 4.6" />
        </Svg>
      )
    case 'arrow':
      return (
        <Svg size={size}>
          <path {...S} strokeWidth={sw} d="M4.6 12h13.2M13.4 6.6 19.4 12l-6 5.4" />
        </Svg>
      )
    case 'doubleArrow':
      return (
        <Svg size={size}>
          <path {...S} strokeWidth={sw} d="M6 12h12M9.4 7.4 4.6 12l4.8 4.6M14.6 7.4l4.8 4.6-4.8 4.6" />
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
          <path d="M12 3.8 21 20H3Z" strokeLinejoin="round" />
        </Svg>
      )
    case 'rightTriangle':
      return (
        <Svg size={size}>
          <path d="M4.6 4.6v14.8h14.8Z" strokeLinejoin="round" />
        </Svg>
      )
    case 'axes':
      return (
        <Svg size={size}>
          <path
            fill="none"
            stroke="currentColor"
            strokeWidth={sw}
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
            strokeLinejoin="round"
            d="m12 2.6 2.7 5.9 6.4.7-4.8 4.3 1.3 6.3L12 16.6l-5.6 3.2 1.3-6.3L2.9 9.2l6.4-.7Z"
          />
        </Svg>
      )
    case 'diamond':
      return (
        <Svg size={size}>
          <path d="m12 2.8 9.2 9.2L12 21.2 2.8 12Z" strokeLinejoin="round" />
        </Svg>
      )
  }
}
