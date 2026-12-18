/*
 * Measure the EXACT system+message prompt the route builds at every ladder
 * rung for the failing follow-up request, and estimate tokens (chars/3.9,
 * the ratio measured in context.ts docs). Compares against Groq's 8k TPM.
 */
import { readFile } from 'node:fs/promises'

process.env.ZAI_BASE_URL = 'https://api.groq.com/openai/v1'
process.env.ZAI_API_KEY = 'dummy-for-import'

const { buildAssistantSystem, DOC_BUDGETS, historyForRung } = await import('../src/lib/assistant/context.ts')
const { getDocText, clearDocTextCache } = await import('../src/lib/assistant/extract.ts')
const { getModel } = await import('../src/lib/assistant/models.ts')
const { completionBudgetFields } = await import('../src/lib/assistant/tuning.ts')

const pad = (chars) => {
  const line = 'The vertical motion is modelled with the suvat equations, one algebra step per line, units carried through every substitution and rounded only at the very end of the working.\n\n'
  let out = ''
  while (out.length < chars) out += line
  return out.slice(0, chars)
}

const texts = {
  solved: await getDocText('/papers/wph11-2020-jan-solved.pdf'),
  qp: await getDocText('/qp/wph11-2020-jan-qp.pdf'),
  ms: await getDocText('/ms/wph11-2020-jan-ms.pdf'),
}
console.log('doc sizes:', Object.fromEntries(Object.entries(texts).map(([k, v]) => [k, v.length])))

const model = getModel('qwen-3.8-27b')
const messages = [
  { role: 'user', content: 'Solve question 16 part (a)(i).' },
  { role: 'assistant', content: pad(4800) },
  { role: 'user', content: "still don't understand 16 a i" },
]

const CHARS_PER_TOKEN = 3.9
for (let i = 0; i < DOC_BUDGETS.length; i++) {
  const budget = DOC_BUDGETS[i]
  const rungMessages = historyForRung(messages, budget)
  const system = buildAssistantSystem({
    code: 'WPH11/01',
    session: 'January 2020',
    mode: 'solved',
    currentPage: 16,
    texts,
    budget,
    latestQuestion: rungMessages[rungMessages.length - 1].content,
    model,
  })
  const promptChars = system.length + rungMessages.reduce((s, m) => s + m.content.length, 0)
  const tokens = Math.round(promptChars / CHARS_PER_TOKEN)
  const cap = completionBudgetFields(true, promptChars).max_completion_tokens
  const projected = tokens + cap
  console.log(
    `rung ${i}: prompt ${promptChars} chars ≈ ${tokens} tok · completion cap ${cap} · projected ${projected} tok ${projected <= 8000 ? '✓ fits minute' : '❌ over 8k'} · turns sent ${rungMessages.length}/${messages.length}`,
  )
}
