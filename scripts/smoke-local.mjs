/* Local smoke test of the full assistant route (local GLM fallback path). */
const BASE = 'http://127.0.0.1:3111'
const HEADERS = { 'Content-Type': 'application/json', 'sec-fetch-site': 'same-origin' }
const PAPER = {
  href: '/papers/wph11-2020-jan-solved.pdf',
  qpHref: '/qp/wph11-2020-jan-qp.pdf',
  msHref: '/ms/wph11-2020-jan-ms.pdf',
  code: 'WPH11/01',
  session: 'January 2020',
  mode: 'solved',
  currentPage: 16,
}
const prior = 'Opening working line one.\n\n' + 'The working continues step by step with units carried.\n\n'.repeat(300) + '\n\nFinal answer: <ans>3.4 cm</ans>.\n\n<ms>"h = ½gt²"</ms>'
const res = await fetch(BASE + '/api/assistant', {
  method: 'POST',
  headers: HEADERS,
  body: JSON.stringify({
    ...PAPER,
    model: 'qwen-3.8-27b',
    messages: [
      { role: 'user', content: 'Solve question 16 part (a)(i).' },
      { role: 'assistant', content: prior },
      { role: 'user', content: "still don't understand 16 a i" },
    ],
  }),
  signal: AbortSignal.timeout(75_000),
})
console.log('status', res.status)
const text = await res.text()
console.log('answer chars:', text.length)
console.log('--- head ---\n' + text.slice(0, 300))
console.log('--- tail ---\n' + text.slice(-300))
