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

/*
 * The house answer shape (docs/agent/METHOD.md): insight → convention →
 * what-we-know table with tags in cells → goal → bold phase labels →
 * aligned derivation blocks → final-answer sentence → marks table.
 */
const houseShape = `### 16 (a)(i) Determine the maximum height reached by the popcorn kernel.

At the maximum height, the kernel momentarily stops moving upwards. Therefore, its final vertical velocity is zero.

Taking upwards as the positive direction:

| Quantity | Symbol | Value |
| --- | --- | --- |
| Initial velocity | $u$ | <want>not given</want> |
| Final velocity | $v$ | <given>$0\\ \\text{m s}^{-1}$</given> |
| Time | $t$ | <given>$83\\ \\text{ms} = 0.083\\ \\text{s}$</given> |
| Acceleration | $a$ | <given>$-9.81\\ \\text{m s}^{-2}$</given> |
| Maximum height | $s$ | <want>unknown</want> |

We need to calculate the vertical displacement, $s$, which is the maximum height.

**Derive the equation we need.** We are given two relevant equations of motion:

$$v = u + at$$

$$s = ut + \\frac{1}{2}at^2$$

We do not know the initial velocity, $u$, so we first rearrange the velocity equation to make $u$ the subject:

$$\\begin{aligned}
v &= u + at \\\\
u &= v - at
\\end{aligned}$$

At the maximum height, $v = 0$. Therefore,

$$u = 0 - at = -at$$

Now substitute $u = -at$ into the displacement equation:

$$\\begin{aligned}
s &= ut + \\frac{1}{2}at^2 \\\\
s &= (-at)\\,t + \\frac{1}{2}at^2 \\\\
s &= -at^2 + \\frac{1}{2}at^2 \\\\
s &= -\\frac{1}{2}at^2
\\end{aligned}$$

Since acceleration is due to gravity and acts downwards, $a = -g$. Therefore, the equation for maximum height is:

$$s = \\frac{1}{2}gt^2$$

**Substitute the values.** We know that $g = 9.81\\ \\text{m s}^{-2}$ and $t = 0.083\\ \\text{s}$. First, calculate the square of the time:

$$\\begin{aligned}
t^2 &= 0.083 \\times 0.083 \\\\
&= 0.006889\\ \\text{s}^2
\\end{aligned}$$

Substitute this value back into the equation:

$$\\begin{aligned}
s &= \\frac{1}{2} \\times 9.81 \\times 0.006889 \\\\
&= 0.0338\\ \\text{m}
\\end{aligned}$$

**Convert into centimetres.** Since $1\\ \\text{m} = 100\\ \\text{cm}$:

$$\\begin{aligned}
s &= 0.0338 \\times 100 \\\\
&= 3.38\\ \\text{cm}
\\end{aligned}$$

**Final answer:** The maximum height reached by the popcorn kernel is approximately **<ans>3.4 cm</ans>**.

**Marks.**

| Marking point | Marks |
| --- | --- |
| <ms>"Use of $s = \\frac{1}{2}gt^2$"</ms> | (1) |
| <ms>"s = 3.4 cm"</ms> | (1) |`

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

console.log('--- checks: the house answer shape ---')
const houseHtml = render(houseShape)
console.log('tables rendered:', (houseHtml.match(/<table/g) ?? []).length)
console.log('knowns-table header row:', houseHtml.includes('Quantity'))
console.log('bold phase labels:', (houseHtml.match(/<strong>(Derive the equation we need|Substitute the values|Convert into centimetres|Final answer:|Marks\.)/g) ?? []).length)
console.log('aligned blocks rendered:', (houseHtml.match(/katex-display/g) ?? []).length)
console.log('katex spans total:', (houseHtml.match(/class="katex/g) ?? []).length)
console.log('katex errors:', (houseHtml.match(/katex-error/g) ?? []).length)
console.log('tags in table cells (given):', (houseHtml.match(/r-assistant__hl--given/g) ?? []).length)
console.log('tags in table cells (want):', (houseHtml.match(/r-assistant__hl--want/g) ?? []).length)
console.log('tags in table cells (ms):', (houseHtml.match(/r-assistant__hl--ms/g) ?? []).length)
console.log('final-answer ans span:', houseHtml.includes('r-assistant__hl--ans'))
console.log('literal tags left:', houseHtml.includes('&lt;given&gt;') || houseHtml.includes('&lt;want&gt;') || houseHtml.includes('&lt;ans&gt;') || houseHtml.includes('&lt;ms&gt;'))
// KaTeX's MathML output quotes the TeX source in an <annotation> element —
// the aligned environment legitimately appears there. Raw commands left
// VISIBLE are what this check hunts: strip the annotations first.
const houseHtmlVisible = houseHtml.replace(/<annotation[\s\S]*?<\/annotation>/g, '')
console.log('raw aligned left (visible text):', houseHtmlVisible.includes('begin{aligned}'))
console.log('--- html excerpt (aligned block) ---')
const alignedAt = houseHtml.indexOf('katex-display')
console.log(houseHtml.slice(alignedAt - 200, alignedAt + 700))
