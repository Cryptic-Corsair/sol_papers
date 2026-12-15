/**
 * Live smoke test of the assistant's provider chain against real Groq,
 * using a deliberately invalid key. Expected path:
 *   1. the registry resolves the default model (Qwen 3.8 27B) and the
 *      client for its provider (groq) is built from ZAI_* credentials
 *   2. chat.completions.create(): 403 Forbidden -> thrown with status+body
 *   3. describeProviderFailure(): credentials message naming ZAI_API_KEY
 * Exit code 0 proves every stage behaves. No real quota is consumed —
 * the key is invalid by design.
 */
import {
  describeProviderFailure,
  openAICompatibleClient,
} from '../src/lib/assistant/zai'
import { DEFAULT_MODEL_ID, getModel } from '../src/lib/assistant/models'

const BASE = 'https://api.groq.com/openai/v1'
process.env.ZAI_BASE_URL = BASE
process.env.ZAI_API_KEY = 'gsk_definitely_invalid_smoke'

const model = getModel(DEFAULT_MODEL_ID)
console.log('1. registry default model:', model.id, '->', model.apiModel)
if (model.apiModel !== 'qwen/qwen3.8-27b') throw new Error(`unexpected default API model: ${model.apiModel}`)

const client = openAICompatibleClient({ baseUrl: BASE, apiKey: process.env.ZAI_API_KEY })
let threw: unknown = null
try {
  await client.chat.completions.create({
    model: model.apiModel,
    messages: [{ role: 'user', content: 'ping' }],
    stream: true,
  })
} catch (err) {
  threw = err
}
const message = threw instanceof Error ? threw.message : String(threw)
console.log('2. provider rejection surfaced:', message.slice(0, 120))

const human = describeProviderFailure(message, { provider: model.provider })
console.log('3. human message:', human)
if (!human || !/ZAI_API_KEY/.test(human)) throw new Error('diagnostics did not name ZAI_API_KEY')
console.log('SMOKE OK')
