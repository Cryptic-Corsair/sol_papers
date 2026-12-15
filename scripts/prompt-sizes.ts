/**
 * Measure the assembled system prompt size at every budget rung for two
 * real papers, using pdftotext extraction. Usage: bun scripts/prompt-sizes.ts
 */
import { execSync } from 'node:child_process'
import { buildAssistantSystem, DOC_BUDGETS } from '../src/lib/assistant/context'

function pdfText(pdf: string): string {
  try {
    return execSync(`pdftotext -layout ${pdf} -`, { maxBuffer: 64 * 1024 * 1024 }).toString('utf-8')
  } catch (err) {
    return ''
  }
}

const papers = [
  {
    code: 'WPH11/01',
    session: 'January 2020',
    files: ['public/papers/wph11-2020-jan-solved.pdf', 'public/qp/wph11-2020-jan-qp.pdf', 'public/ms/wph11-2020-jan-ms.pdf'],
    page: 8,
  },
  {
    code: 'WPH11/01',
    session: 'June 2023',
    files: ['public/papers/wph11-2023-june-solved.pdf', 'public/qp/wph11-2023-june-qp.pdf', 'public/ms/wph11-2023-june-ms.pdf'],
    page: 6,
  },
]

// ~4 characters per token for English prose; a conservative estimate.
const tokens = (chars: number) => Math.round(chars / 4)

for (const p of papers) {
  const [solved, qp, ms] = p.files.map(pdfText)
  console.log(`\n=== ${p.code} ${p.session}: solved ${solved.length} chars, qp ${qp.length}, ms ${ms.length} ===`)
  for (const budget of DOC_BUDGETS) {
    const system = buildAssistantSystem({
      code: p.code,
      session: p.session,
      mode: 'solved',
      currentPage: p.page,
      texts: { solved, qp, ms },
      budget,
      latestQuestion: 'Solve question 16 part (a)(i) step by step.',
    })
    const size = system?.length ?? 0
    console.log(
      `  rung solved=${budget.solved} qp=${budget.qp} ms=${budget.ms} -> system ${size} chars (~${tokens(size)} tokens)`,
    )
  }
}
