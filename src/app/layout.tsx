import type { Metadata, Viewport } from 'next'
import { Fredoka, IBM_Plex_Mono, Nunito } from 'next/font/google'
import { Analytics } from '@vercel/analytics/next'
import './globals.css'

const fredoka = Fredoka({
  subsets: ['latin'],
  variable: '--font-fredoka',
  display: 'swap',
})

const nunito = Nunito({
  subsets: ['latin'],
  variable: '--font-nunito',
  display: 'swap',
})

const plexMono = IBM_Plex_Mono({
  subsets: ['latin'],
  weight: ['400', '500', '600'],
  variable: '--font-plex',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'Solved Physics Papers · Edexcel IAL and GCE',
  description:
    "Edexcel IAL Physics past papers with worked answers based on Pearson mark schemes. Open papers online and solve them with the built-in pen.",
  authors: [{ name: 'Solved Papers' }],
  openGraph: {
    title: 'Solved Physics Papers · Edexcel IAL and GCE',
    description:
      "Edexcel IAL Physics past papers with worked answers based on Pearson mark schemes.",
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Solved Physics Papers · Edexcel IAL and GCE',
    description:
      "Pearson's own question paper with its mark scheme worked into it.",
  },
}

export const viewport: Viewport = {
  themeColor: '#1E1B16',
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
}

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="en"
      data-theme="dune"
      className={`${fredoka.variable} ${nunito.variable} ${plexMono.variable}`}
    >
      <head>
        {/* Apply a saved theme before first paint; otherwise Dune is used from the start. */}
        <script
          dangerouslySetInnerHTML={{
            __html:
              "(function(){try{var t=localStorage.getItem('sp-theme');if(t==='light'||t==='night'||t==='dune'){document.documentElement.dataset.theme=t}}catch(e){}})()",
          }}
        />
      </head>
      <body className="font-sans antialiased">
        {children}
        <Analytics />
      </body>
    </html>
  )
}
