/*
 * End-to-end render check: feed the exact mangled answer the student saw
 * through normalizeMath + react-markdown + remark-math + remarkRichText +
 * rehype-katex and confirm the output contains KaTeX markup, not raw
 * brackets or commands — and that the five rich-text tags (<mark>, <given>,
 * <want>, <ans>, <ms>) render as highlighted/coloured spans, not literal
 * tag text, with math inside a tag still typesetting.
 */
import { renderToStaticMarkup } from 'react-dom/server'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import { normalizeMath } from '../src/lib/assistant/math'
import { remarkRichText } from '../src/lib/assistant/rich'

const studentSaw = `I can't read this.  [ 9.81\\ \\frac{\\text{m}}{\\text{s}^{2}}\\times 0.006889\\ \\text{s}^{2}=0.0676\\ \\text{m} ]

Apply the factor (\\tfrac12):

[ h = \\frac{1}{2}\\times 0.0676\\ \\text{m}=0.0338\\ \\text{m} ]

Convert metres to centimetres ((1\\ \\text{m}=100\\ \\text{cm})):

[ h = 0.0338\\ \\text{m}\\times 100\\ \\frac{\\text{cm}}{\\text{m}} = 3.38\\ \\text{cm} ].`

const richAnswer = `What we know:

- <given>$t = 83\\ \\text{ms} = 0.083\\ \\text{s}$</given> — the time to the top
- <given>$g = 9.81\\ \\text{m s}^{-2}$</given> — the only acceleration
- <want>$h$</want> — the maximum height

Build the equation:

$$h = \\frac{1}{2}gt^2$$

Substituting, one operation per line:

$$h = \\frac{1}{2} \\times 9.81 \\times 0.006889 = 0.0338\\ \\text{m}$$

**<ans>$h = 3.4\\ \\text{cm}$</ans>** — plausible for popcorn: <mark>a few centimetres in 83 ms under gravity</mark>.

| Marking point | Marks |
| --- | --- |
| <ms>"Use of $h = \\frac{1}{2}gt^2$"</ms> | (1) |
| <ms>"h = 3.4 cm"</ms> | (1) |`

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

console.log('--- checks: mangled legacy answer ---')
const legacyHtml = render(studentSaw)
console.log('katex spans:', (legacyHtml.match(/class="katex/g) ?? []).length)
console.log('raw bracket+latex left:', /\[\\frac|\[\\tfrac|\[ h =/.test(legacyHtml))
console.log('raw backslash-paren left:', legacyHtml.includes('\\('))
console.log('katex errors:', (legacyHtml.match(/katex-error/g) ?? []).length)

console.log('--- checks: rich-text tags ---')
const richHtml = render(richAnswer)
console.log('given spans:', (richHtml.match(/r-assistant__hl--given/g) ?? []).length)
console.log('want spans:', (richHtml.match(/r-assistant__hl--want/g) ?? []).length)
console.log('ans spans:', (richHtml.match(/r-assistant__hl--ans/g) ?? []).length)
console.log('ms spans:', (richHtml.match(/r-assistant__hl--ms/g) ?? []).length)
console.log('real <mark> present:', richHtml.includes('<mark'))
console.log('literal <given> left:', richHtml.includes('&lt;given&gt;') || richHtml.includes('<given>'))
console.log('literal <ms> left:', richHtml.includes('&lt;ms&gt;') || richHtml.includes('<ms>'))
console.log('katex inside tags (spans):', (richHtml.match(/class="katex/g) ?? []).length)
console.log('katex errors:', (richHtml.match(/katex-error/g) ?? []).length)
console.log('--- html excerpt ---')
console.log(richHtml.slice(0, 900))
