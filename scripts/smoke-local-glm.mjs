/*
 * One-shot local check: does the SDK fallback (the Z.ai gateway) answer?
 * Prints only the model shape and the first few words — never credentials.
 */
import ZAI from 'z-ai-web-dev-sdk'

const zai = await ZAI.create()
const completion = await zai.chat.completions.create({
  messages: [{ role: 'user', content: 'Reply with exactly: ok' }],
  thinking: { type: 'disabled' },
  stream: false,
})
const text = completion?.choices?.[0]?.message?.content ?? '(empty)'
console.log('local gateway answer:', text.slice(0, 120).replace(/\n/g, ' '))
