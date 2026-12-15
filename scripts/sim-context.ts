/*
 * Simulation: build the exact system message the /api/assistant route
 * would send for a realistic request, and report what of each document
 * the model can actually see under the current DOC_BUDGETS.
 *
 * Run: bun scripts/sim-context.ts <solvedHref> <qpHref> <msHref> <page>
 */
import { buildAssistantSystem, DOC_BUDGETS } from '../src/lib/assistant/context'
import { getDocText } from '../src/lib/assistant/extract'

const [solvedHref, qpHref, msHref, pageArg] = process.argv.slice(2)
const currentPage = Number(pageArg ?? 7)

const texts = {
  solved: solvedHref ? await getDocText(solvedHref) : null,
  qp: qpHref ? await getDocText(qpHref) : null,
  ms: msHref ? await getDocText(msHref) : null,
}

console.log('=== extracted document sizes ===')
for (const [k, v] of Object.entries(texts)) {
  console.log(`${k}: ${v ? `${v.length.toLocaleString()} chars` : 'MISSING'}`)
}

for (const [i, budget] of DOC_BUDGETS.entries()) {
  const system = buildAssistantSystem({
    code: 'WPH01',
    session: 'January 2014',
    mode: 'solved',
    currentPage,
    texts,
    budget,
    latestQuestion: 'Explain question 12 on this page fully with the mark scheme wording',
  })
  if (!system) {
    console.log(`rung ${i}: FAILED to build`)
    continue
  }
  const msStart = system.indexOf('--- TEXT OF THE OFFICIAL MARK SCHEME')
  const msEnd = system.indexOf('--- END OF DOCUMENT CONTEXT ---')
  const msBlock = msStart === -1 ? '' : system.slice(msStart, msEnd === -1 ? undefined : msEnd)
  console.log(`\n=== rung ${i} (solved ${budget.solved}, qp ${budget.qp}, ms ${budget.ms}) ===`)
  console.log(`system total: ${system.length.toLocaleString()} chars, MS block: ${msBlock.length.toLocaleString()} chars`)
  // Show the last 1200 chars of the MS block — what the model ends on.
  if (msBlock) {
    console.log('--- MS block tail (what the model ends on) ---')
    console.log(msBlock.slice(-1200))
  }
}
process.exit(0)
