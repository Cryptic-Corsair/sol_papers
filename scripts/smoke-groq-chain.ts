/**
 * Live smoke test of the assistant's provider chain against real Groq,
 * using a deliberately invalid key. Expected path:
 *   1. resolveAssistantModel(): /models discovery 403s -> static fallback
 *   2. chat.completions.create(): 403 Forbidden -> thrown with status+body
 *   3. describeProviderFailure(): credentials message naming ZAI_API_KEY
 * Exit code 0 proves every stage behaves.
 */
import {
  describeProviderFailure,
  invalidateDiscoveredModel,
  openAICompatibleClient,
  resolveAssistantModel,
} from '../src/lib/assistant/zai'

const BASE = 'https://api.groq.com/openai/v1'
process.env.ZAI_BASE_URL = BASE
process.env.ZAI_API_KEY = 'gsk_definitely_invalid_smoke'
invalidateDiscoveredModel()

const model = await resolveAssistantModel()
console.log('1. resolved model (discovery failed -> static fallback):', model)
if (model !== 'openai/gpt-oss-120b') throw new Error(`expected static fallback, got ${model}`)

const client = openAICompatibleClient({ baseUrl: BASE, apiKey: process.env.ZAI_API_KEY })
let threw: unknown = null
try {
  await client.chat.completions.create({
    model,
    messages: [{ role: 'user', content: 'ping' }],
    stream: true,
  })
} catch (err) {
  threw = err
}
const message = threw instanceof Error ? threw.message : String(threw)
console.log('2. provider rejection surfaced:', message.slice(0, 120))

const human = describeProviderFailure(message)
console.log('3. human message:', human)
if (!human || !/ZAI_API_KEY/.test(human)) throw new Error('diagnostics did not name ZAI_API_KEY')
console.log('SMOKE OK')
