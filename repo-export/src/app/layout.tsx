import type { Metadata } from 'next'
import { Fraunces, Figtree, Doto } from 'next/font/google'
import './globals.css'

const fraunces = Fraunces({
  subsets: ['latin'],
  variable: '--font-fraunces',
  display: 'swap',
})

const figtree = Figtree({
  subsets: ['latin'],
  variable: '--font-figtree',
  display: 'swap',
})

const doto = Doto({
  subsets: ['latin'],
  variable: '--font-doto',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'Solved Physics Papers · GCE and IAL Unit 1',
  description:
    'Edexcel Unit 1 physics papers solved in ink against their own mark schemes. GCE 6PH01 and IAL WPH01, WPH11. Search a session and download.',
}

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en"
      className={`${fraunces.variable} ${figtree.variable} ${doto.variable}`}
    >
      <body className="font-sans antialiased">{children}</body>
    </html>
  )
}
