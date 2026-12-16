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

const prefix = `### 16 (a)(i) Determine the maximum height reached by the popcorn kernel.

At the maximum height, the kernel momentarily stops moving upwards.

Taking upwards as the positive direction:

| Quantity | Symbol | Value |
| --- | --- | --- |
| Initial velocity | $u$ | <want>not given</want> |
| Time | $t$ | <given>$83\\ \\text{ms} = 0.083\\ \\text{s}$</given> |`

const derive = `**Derive the equation we need.** We are given two relevant equations of motion:

$$v = u + at$$

$$s = ut + \\frac{1}{2}at^2$$

We do not know $u$, so we first rearrange:

$$\\begin{aligned}
v &= u + at \\\\
u &= v - at
\\end{aligned}$$`

for (const [name, md] of [['prefix+table', prefix], ['prefix+derive', prefix + '\n\n' + derive]] as const) {
  const html = render(md)
  console.log('==', name, '| table:', (html.match(/<table/g) ?? []).length, '| h3:', (html.match(/<h3/g) ?? []).length)
  const qi = html.indexOf('Quantity')
  console.log('   around Quantity:', qi === -1 ? 'MISSING' : html.slice(Math.max(0, qi - 120), qi + 60).replace(/\s+/g, ' '))
}
