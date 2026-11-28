import type { Metadata, Viewport } from 'next'
import { Fredoka, IBM_Plex_Mono, Nunito } from 'next/font/google'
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
    "Pearson's own Edexcel physics question papers (Unit 1 and Unit 2, IAL and GCE) with their mark schemes worked into them. Read here in the browser, download one, tick a batch, and print.",
  authors: [{ name: 'Solved Papers' }],
  openGraph: {
    title: 'Solved Physics Papers · Edexcel IAL and GCE',
    description:
      "Pearson's own question paper with its mark scheme worked into it.",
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
  themeColor: '#FFF6EA',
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
      data-theme="classic"
      className={`${fredoka.variable} ${nunito.variable} ${plexMono.variable}`}
    >
      <head>
        {/* Apply the saved theme before first paint so a saved night or dune
            theme never flashes the light default. */}
        <script
          dangerouslySetInnerHTML={{
            __html:
              "(function(){try{var t=localStorage.getItem('sp-theme');if(t==='light'||t==='night'||t==='dune'){document.documentElement.dataset.theme=t}}catch(e){}})()",
          }}
        />
      </head>
      <body className="font-sans antialiased">{children}</body>
    </html>
  )
}
