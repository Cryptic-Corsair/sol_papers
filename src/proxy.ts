import { NextResponse, type NextRequest } from 'next/server'

/**
 * Solved papers leave the reader through nothing — that is the promise the
 * UI makes (no download, no print, no new-tab escape hatch), and this gate
 * is what enforces it on the wire.
 *
 * Every file under /papers/ is a solved sheet. The blank question papers
 * under /qp/ are public Edexcel documents and stay open.
 *
 * A browser fetch made by this site (pdf.js loading the reader's document)
 * always arrives with `Sec-Fetch-Site: same-origin`. Anything else — a URL
 * pasted into the address bar, curl, wget, a hotlink from another site —
 * is refused. Clients that predate Fetch Metadata are judged by their
 * Referer instead; a request that carries neither is treated as hostile.
 *
 * This is a deterrent, not DRM: bytes a browser can render can always be
 * extracted by a determined user. It removes every casual path.
 */
export const config = {
  matcher: '/papers/:path*',
}

export function proxy(request: NextRequest) {
  const site = request.headers.get('sec-fetch-site')
  if (site === 'same-origin' || site === 'same-site') return NextResponse.next()

  if (site === null) {
    const referer = request.headers.get('referer')
    if (referer) {
      try {
        if (new URL(referer).host === request.headers.get('host')) {
          return NextResponse.next()
        }
      } catch {
        // Malformed Referer — fall through to the refusal below.
      }
    }
  }

  return new NextResponse('Forbidden', { status: 403 })
}
