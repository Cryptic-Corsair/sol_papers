import type { Metadata, Viewport } from 'next'
import { Doto } from 'next/font/google'
import './globals.css'

// Doto is the only typeface the design system actually renders with.
// Loading just it (variable weight 100-900) keeps the font payload minimal.
const doto = Doto({
  subsets: ['latin'],
  variable: '--font-doto',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'Solved Physics Papers · GCE and IAL Unit 1',
  description:
    'Edexcel Unit 1 physics papers solved in ink against their own mark schemes. GCE 6PH01 and IAL WPH01, WPH11. Search a session, preview in-page, download.',
  authors: [{ name: 'Solved Papers' }],
  openGraph: {
    title: 'Solved Physics Papers · GCE and IAL Unit 1',
    description:
      'Edexcel Unit 1 physics papers solved in ink against their own mark schemes.',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Solved Physics Papers · GCE and IAL Unit 1',
    description:
      'Edexcel Unit 1 physics papers solved in ink against their own mark schemes.',
  },
}

export const viewport: Viewport = {
  themeColor: '#1a1515',
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
}

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={doto.variable}>
      <body className="font-sans antialiased">{children}</body>
    </html>
  )
}
