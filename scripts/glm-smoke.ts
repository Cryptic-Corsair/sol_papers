/*
 * Local smoke test for the assistant's SDK fallback — the exact call chain
 * the route uses when NO environment credentials are set (local preview):
 *   ZAI.create() -> zai.chat.completions.create({ messages, thinking:disabled })
 * Run with: bun scripts/glm-smoke.ts
 */
import ZAI from 'z-ai-web-dev-sdk'

async function main() {
  const zai = await ZAI.create()
  const completion = (await zai.chat.completions.create({
    messages: [
      { role: 'system', content: 'You are a terse physics tutor. Reply in one short sentence.' },
      { role: 'user', content: 'What is the SI unit of momentum?' },
    ],
    thinking: { type: 'disabled' },
  })) as { choices?: Array<{ message?: { content?: string } }> }
  const text = completion.choices?.[0]?.message?.content ?? '(no content)'
  console.log('SDK answer:', text.slice(0, 300))
}

main().catch((err) => {
  console.error('SDK FAILED:', err instanceof Error ? err.message : String(err))
  process.exit(1)
})
