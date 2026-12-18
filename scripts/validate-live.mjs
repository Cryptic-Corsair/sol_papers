/*
 * LIVE validation on the deployment: Qwen (Study, the model that was
 * killed) must answer BOTH the fresh question and the follow-up, using the
 * user's exact scenario — January 2020, question 16(a)(i), page 16.
 * Usage: node scripts/validate-live.mjs <fresh|followup|focus> 
 */
const BASE = 'https://solved-papers.vercel.app'
const HEADERS = { 'Content-Type': 'application/json', 'sec-fetch-site': 'same-origin', 'user-agent': 'post-fix-validation' }
const PAPER = {
  href: '/papers/wph11-2020-jan-solved.pdf',
  qpHref: '/qp/wph11-2020-jan-qp.pdf',
  msHref: '/ms/wph11-2020-jan-ms.pdf',
  code: 'WPH11/01',
  session: 'January 2020',
  mode: 'solved',
  currentPage: 16,
}
const WAIT = (ms) => new Promise((r) => setTimeout(r, ms))

async function ask(label, model, messages) {
  const started = Date.now()
  let ttfb = null
  let text = ''
  try {
    const res = await fetch(BASE + '/api/assistant', {
      method: 'POST',
      headers: HEADERS,
      signal: AbortSignal.timeout(90_000),
      body: JSON.stringify({ ...PAPER, messages, model }),
    })
    if (!res.ok) {
      const body = await res.text()
      console.log(`${label}: ❌ status ${res.status} in ${((Date.now() - started) / 1000).toFixed(1)}s → ${body.slice(0, 400)}`)
      return null
    }
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    for (;;) {
      const { done, value } = await reader.read()
      if (done) break
      if (ttfb === null) ttfb = Date.now() - started
      text += decoder.decode(value, { stream: true })
    }
  } catch (err) {
    console.log(`${label}: ❌ THREW ${err.name} after ${((Date.now() - started) / 1000).toFixed(1)}s`)
    return null
  }
  console.log(`${label}: ✓ 200 · TTFB ${((ttfb ?? 0) / 1000).toFixed(1)}s · total ${((Date.now() - started) / 1000).toFixed(1)}s · ${text.length} chars`)
  if (process.env.PRINT) console.log('----- FULL ANSWER -----\n' + text)
  return text
}

const verdict = (text) => {
  if (!text) return
  const checks = [
    ['quotes the question verbatim', /maximum height/i.test(text)],
    ['knowns/values present', /(83\s*ms|0\.083)/i.test(text)],
    ['derives h = ½gt²', /(½|half|\\frac\{1\}\{2\}|1\/2)[\s\S]{0,200}(g|9\.81)/i.test(text)],
    ['lands 3.4 cm', /3\.4\s*(cm|\\text\{cm\})/i.test(text)],
    ['mark scheme quoted', /<ms>/i.test(text)],
    ['no chained F=ma=2×5=10 single-line equations', !/\b[a-z]\s*=\s*[^=\n]{1,30}=\s*[^=\n]{1,30}=\s*[^=\n]+/i.test(text.replace(/\$\$[\s\S]*?\$\$/g, ''))],
    ['no foreign-language tail', !/(espero|esperons|j'espère|hoffe|надеюсь)/i.test(text.slice(-400))],
    ['no raw \( \) delimiters', !/\\\(/.test(text)],
  ]
  for (const [name, ok] of checks) console.log(`  ${ok ? '✓' : '✗'} ${name}`)
}

const which = process.argv[2] ?? 'fresh'
if (which === 'fresh') {
  const answer = await ask('QWEN fresh 16(a)(i) on page 16', 'qwen-3.8-27b', [
    { role: 'user', content: 'Solve question 16 part (a)(i) with the full working.' },
  ])
  verdict(answer)
} else if (which === 'followup') {
  const prior = await ask('QWEN fresh (setup for follow-up)', 'qwen-3.8-27b', [
    { role: 'user', content: 'Solve question 16 part (a)(i) with the full working.' },
  ])
  if (!prior) process.exit(1)
  console.log('waiting 65s for the TPM minute window to slide…')
  await WAIT(65_000)
  const answer = await ask('QWEN follow-up "still don\'t understand 16 a i"', 'qwen-3.8-27b', [
    { role: 'user', content: 'Solve question 16 part (a)(i) with the full working.' },
    { role: 'assistant', content: prior.slice(0, 4800) },
    { role: 'user', content: "still don't understand 16 a i" },
  ])
  verdict(answer)
} else if (which === 'focus') {
  const prior = await ask('GPT-OSS fresh 16(a)(i) on page 16', 'gpt-oss-120b', [
    { role: 'user', content: 'Solve question 16 part (a)(i) with the full working.' },
  ])
  verdict(prior)
  if (!prior) process.exit(1)
  console.log('waiting 65s for the TPM minute window to slide…')
  await WAIT(65_000)
  const answer = await ask('GPT-OSS follow-up "still don\'t understand 16 a i"', 'gpt-oss-120b', [
    { role: 'user', content: 'Solve question 16 part (a)(i) with the full working.' },
    { role: 'assistant', content: prior.slice(0, 4800) },
    { role: 'user', content: "still don't understand 16 a i" },
  ])
  verdict(answer)
}
console.log('\nVALIDATION DONE')
