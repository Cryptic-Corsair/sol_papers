import { renderToStaticMarkup } from 'react-dom/server'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import { normalizeMath } from '../src/lib/assistant/math'
import { remarkRichText } from '../src/lib/assistant/rich'

function render(markdown: string): string {
  const normalized = normalizeMath(markdown)
  return renderToStaticMarkup(
    ReactMarkdown({
      children: normalized,
      remarkPlugins: [remarkMath, remarkGfm, remarkRichText],
      rehypePlugins: [[rehypeKatex, { strict: false, throwOnError: false }]],
    }) as never,
  )
}

const rows = [
  '| Initial velocity | $u$ | <want>not given</want> |',
  '| Final velocity | $v$ | <given>$0\\ \\text{m s}^{-1}$</given> |',
  '| Time | $t$ | <given>$83\\ \\text{ms} = 0.083\\ \\text{s}$</given> |',
  '| Acceleration | $a$ | <given>$-9.81\\ \\text{m s}^{-2}$</given> |',
  '| Maximum height | $s$ | <want>unknown</want> |',
]
const a = `### 16 (a)(i) Determine the maximum height reached by the popcorn kernel.

At the maximum height, the kernel momentarily stops moving upwards. Therefore, its final vertical velocity is zero.

Taking upwards as the positive direction:

| Quantity | Symbol | Value |
| --- | --- | --- |
${rows.join('\n')}`

// Reproduce bisect2's accumulation exactly
const houseShape = `### 16 (a)(i) Determine the maximum height reached by the popcorn kernel.

At the maximum height, the kernel momentarily stops moving upwards. Therefore, its final vertical velocity is zero.

Taking upwards as the positive direction:

| Quantity | Symbol | Value |
| --- | --- | --- |
| Initial velocity | $u$ | <want>not given</want> |
| Final velocity | $v$ | <given>$0\\ \\text{m s}^{-1}$</given> |
| Time | $t$ | <given>$83\\ \\text{ms} = 0.083\\ \\text{s}$</given> |
| Acceleration | $a$ | <given>$-9.81\\ \\text{m s}^{-2}$</given> |
| Maximum height | $s$ | <want>unknown</want> |`
console.log('strings equal:', a === houseShape)
console.log('a tables:', (render(a).match(/<table/g) ?? []).length)
console.log('houseShape tables:', (render(houseShape).match(/<table/g) ?? []).length)
