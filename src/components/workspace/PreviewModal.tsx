'use client'

import { useEffect } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { Download, ExternalLink, X } from 'lucide-react'
import type { Paper } from '@/lib/papers'
import { PdfViewer } from './PdfViewer'

export function PreviewModal({
  paper,
  onClose,
}: {
  paper: Paper | null
  onClose: () => void
}) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <AnimatePresence>
      {paper && (
        <div
          className="fixed inset-0 z-[90] flex items-center justify-center bg-ink/45 p-0 backdrop-blur-sm sm:p-6"
          onClick={onClose}
          role="dialog"
          aria-label={`${paper.code} ${paper.session} preview`}
        >
          <motion.div
            initial={{ opacity: 0, y: 24, scale: 0.985 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 24, scale: 0.985 }}
            transition={{ type: 'spring', damping: 26, stiffness: 260 }}
            className="flex h-full max-h-[94vh] w-full max-w-5xl flex-col overflow-hidden rounded-none border border-ink/10 bg-card shadow-2xl sm:h-[94vh] sm:rounded-[2rem]"
            onClick={(e) => e.stopPropagation()}
          >
            {/* cream header */}
            <div className="flex items-center justify-between gap-4 border-b border-ink/10 bg-gradient-to-bl from-card to-card-2 px-5 py-4 sm:px-7 sm:py-5">
              <div className="min-w-0">
                <p className="truncate font-display text-lg font-semibold tracking-tight text-ink sm:text-xl">
                  {paper.code} · {paper.session} · Paper 1
                </p>
                <p className="mt-0.5 text-sm text-muted">
                  solved paper · {paper.pages} pages · {paper.marks} marks
                </p>
              </div>
              <div className="flex shrink-0 items-center gap-2.5 sm:gap-3">
                <a
                  href={paper.href}
                  target="_blank"
                  rel="noreferrer"
                  className="hidden items-center gap-2 rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:inline-flex"
                >
                  <ExternalLink className="h-4 w-4" aria-hidden="true" />
                  New tab
                </a>
                <a
                  href={paper.href}
                  download
                  className="hidden items-center gap-2 rounded-full border border-ink/15 bg-card px-5 py-2.5 font-display text-sm font-semibold text-ink transition-all hover:border-ink/30 hover:bg-ink/[0.04] active:scale-[0.98] sm:inline-flex"
                >
                  <Download className="h-4 w-4" aria-hidden="true" />
                  Download
                </a>
                <button
                  type="button"
                  onClick={onClose}
                  aria-label="Close preview"
                  className="grid h-11 w-11 place-items-center rounded-full border border-ink/15 bg-card text-ink/70 transition-all hover:border-ink/30 hover:text-ink active:scale-95"
                >
                  <X className="h-5 w-5" aria-hidden="true" />
                </button>
              </div>
            </div>

            {/* reader body, rendered in-site with pdf.js */}
            <PdfViewer key={paper.href} paper={paper} />
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
