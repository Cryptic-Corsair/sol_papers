/**
 * Assemble the assistant system prompt with the docs on disk and print the
 * teaching fence, so a docs rewrite can be eyeballed end-to-end without a
 * model call. Usage: bun scripts/check-system-prompt.ts
 */
import { buildAssistantSystem } from '../src/lib/assistant/context'

const texts = {
  solved: '[page 1]\n16 Popcorn kernels contain water. When heated, the water turns to steam. The kernel pops and moves upwards. Total for Question 16 = 8 marks',
  qp: '[page 1]\n16 (a) The photographs show a popcorn kernel just before popping and at maximum height after popping.',
  ms: '[page 13]\n16(a)(i) Use measurement and scaling factor (1). h = 3.4 ± 0.1 cm (1). OR Use of s = ½at² with t = 0.083 s (1). h = 3.4 cm (1)',
}

const system = buildAssistantSystem({
  code: 'WPH11/01',
  session: 'January 2020',
  mode: 'solved',
  currentPage: 8,
  texts,
  latestQuestion: 'Solve question 16 part (a)(i) step by step.',
})

if (!system) {
  console.error('buildAssistantSystem returned null')
  process.exit(1)
}

const start = system.indexOf('--- HOW YOU TEACH ---')
const end = system.indexOf('--- HOW YOU CONVERSE ---')
console.log(system.slice(start, end))
const styleStart = system.indexOf('--- HOW YOU WRITE ---')
const styleEnd = system.indexOf('--- GROUNDING RULES ---')
console.log('\n=== STYLE ===')
console.log(system.slice(styleStart, styleEnd))
