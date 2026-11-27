'use client'

import { memo } from 'react'
import { Check, Download, Maximize2 } from 'lucide-react'
import type { Paper } from '@/lib/papers'

interface PaperRowProps {
  paper: Paper
  selected: boolean
  onToggle: (href: string) => void
  onPreview: (paper: Paper) => void
}

function PaperRowImpl({ paper, selected, onToggle, onPreview }: PaperRowProps) {
  return (
    <div
      className={`group flex items-center gap-3 rounded-2xl border px-3 py-3 transition-all sm:px-4 backdrop-blur-md ${
        selected
          ? 'border-[var(--primary)]/60 bg-[var(--primary)]/10 shadow-[0_0_30px_-12px_var(--primary)]'
          : 'border-[var(--text)]/10 bg-[var(--bg)]/60 hover:border-[var(--primary)]/40 hover:shadow-[0_0_30px_-14px_var(--primary)]'
      }`}
    >
      <button
        onClick={() => onToggle(paper.href)}
        aria-label={selected ? `Deselect ${paper.code} ${paper.session}` : `Select ${paper.code} ${paper.session}`}
        aria-pressed={selected}
        className={`grid h-5 w-5 shrink-0 place-items-center rounded-full border transition ${
          selected
            ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--bg)]'
            : 'border-[var(--text)]/25 text-transparent hover:border-[var(--primary)]/70'
        }`}
      >
        <Check className="h-3 w-3" aria-hidden="true" />
      </button>

      <button
        onClick={() => onPreview(paper)}
        aria-label={`Preview ${paper.code} ${paper.session} solved paper`}
        className="flex min-w-0 flex-1 items-center gap-3 text-left"
      >
        <span className="shrink-0 rounded-md border border-[var(--text)]/10 bg-[var(--text)]/5 px-2 py-1 text-xs font-medium text-[var(--text)]/70">
          {paper.code}
        </span>
        <span className="truncate text-[15px] font-medium">{paper.session}</span>
        {paper.isNew && (
          <span className="shrink-0 rounded-full bg-[var(--primary)]/15 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-[0.18em] text-[var(--primary)]">
            new
          </span>
        )}
      </button>

      <span className="flex shrink-0 items-center gap-1.5">
        <button
          onClick={() => onPreview(paper)}
          aria-label={`Open preview of ${paper.session}`}
          className="grid h-8 w-8 place-items-center rounded-full text-[var(--text)]/50 transition hover:bg-[var(--primary)]/20 hover:text-[var(--primary)]"
        >
          <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
        </button>
        <a
          href={paper.href}
          download
          aria-label={`Download ${paper.code} ${paper.session} solved paper`}
          className="grid h-8 w-8 place-items-center rounded-full text-[var(--text)]/50 transition hover:bg-[var(--primary)]/20 hover:text-[var(--primary)]"
        >
          <Download className="h-4 w-4" aria-hidden="true" />
        </a>
      </span>
    </div>
  )
}

export const PaperRow = memo(PaperRowImpl)
