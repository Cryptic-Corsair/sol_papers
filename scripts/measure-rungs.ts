/*
 * Measure the assistant's request size at every context budget rung:
 * builds the real system message for the June-2015 paper and counts
 * o200k tokens (Groq's tokenizer family), so the ladder can be sized
 * against the provider's per-request token ceiling.
 */
import { encode } from 'gpt-tokenizer/encoding/o200k_base'
import { buildAssistantSystem } from '/home/z/my-project/src/lib/assistant/context'
import { getDocText } from '/home/z/my-project/src/lib/assistant/extract'
import { DOC_BUDGETS } from '/home/z/my-project/src/lib/assistant/context'
import { getModel } from '/home/z/my-project/src/lib/assistant/models'

const href = '/papers/wph01-2015-june-solved.pdf'
const qp = '/qp/wph01-2015-june-qp.pdf'
const ms = '/ms/wph01-2015-june-ms.pdf'

const texts = {
  solved: await getDocText(href),
  qp: await getDocText(qp),
  ms: await getDocText(ms),
}
console.log('document chars:', { solved: texts.solved.length, qp: texts.qp.length, ms: texts.ms.length })

const model = getModel('qwen-3.8-27b')

for (const budget of DOC_BUDGETS) {
  const system = buildAssistantSystem({
    code: 'WPH01',
    session: 'June 2015',
    mode: 'solved',
    currentPage: 1,
    texts,
    budget,
    latestQuestion: 'Question 16(a)(i) — the popcorn kernel maximum height',
    model,
  })
  if (!system) {
    console.log(`budget ${JSON.stringify(budget)} -> EMPTY system`)
    continue
  }
  const tokens = encode(system).length
  console.log(
    `budget solved=${budget.solved} qp=${budget.qp} ms=${budget.ms} slim=${!!budget.slim}` +
      ` -> chars=${system.length} tokens=${tokens}`,
  )
}
