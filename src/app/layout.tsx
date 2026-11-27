import type { Metadata } from 'next'
import { Doto, Playfair_Display, Press_Start_2P } from 'next/font/google'
import './globals.css'

const doto = Doto({
  subsets: ['latin'],
  variable: '--font-doto',
  display: 'swap',
})

const playfair = Playfair_Display({
  subsets: ['latin'],
  variable: '--font-playfair',
  display: 'swap',
})

const pressStart = Press_Start_2P({
  weight: '400',
  subsets: ['latin'],
  variable: '--font-press-start',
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
      className={`${doto.variable} ${playfair.variable} ${pressStart.variable}`}
    >
      <body className="font-sans antialiased">{children}</body>
    </html>
  )
}
