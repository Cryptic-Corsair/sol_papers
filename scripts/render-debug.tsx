/* Debug: bisect the house-shape rendering failure. */
import { renderToStaticMarkup } from 'react-dom/server'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import { normalizeMath } from '../src/lib/assistant/math'

function render(markdown: string): string {
  const normalized = normalizeMath(markdown)
  return renderToStaticMarkup(
    ReactMarkdown({
      children: normalized,
      remarkPlugins: [remarkMath, remarkGfm],
      rehypePlugins: [[rehypeKatex, { strict: false, throwOnError: false }]],
    }) as never,
  )
}

const t1 = `| Quantity | Symbol | Value |
| --- | --- | --- |
| Time | $t$ | 0.083 s |`

const t2 = `| Quantity | Symbol | Value |
| --- | --- | --- |
| Time | $t$ | <given>0.083 s</given> |`

const m1 = `$$\\begin{aligned}
v &= u + at \\\\
u &= v - at
\\end{aligned}$$`

const m2 = `$$\n\\begin{aligned}\nv &= u + at \\\\\nu &= v - at\n\\end{aligned}\n$$`

const m3 = `$$v = u + at$$`

for (const [name, md] of [
  ['table plain', t1],
  ['table with tag', t2],
  ['aligned multiline same-line fences', m1],
  ['aligned multiline own-line fences', m2],
  ['single display', m3],
] as const) {
  const html = render(md)
  console.log('==', name)
  console.log('   table:', html.includes('<table'))
  console.log('   katex-display:', (html.match(/katex-display/g) ?? []).length)
  console.log('   raw aligned left:', html.includes('begin{aligned}'))
  console.log('   katex errors:', (html.match(/katex-error/g) ?? []).length)
  console.log('   excerpt:', html.slice(0, 220).replace(/\s+/g, ' '))
}
