/* Bisect the actual houseShape from render-check.tsx paragraph by paragraph. */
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

// The exact houseShape from scripts/render-check.tsx (m1 aligned form).
const houseShape = `### 16 (a)(i) Determine the maximum height reached by the popcorn kernel.

At the maximum height, the kernel momentarily stops moving upwards. Therefore, its final vertical velocity is zero.

Taking upwards as the positive direction:

| Quantity | Symbol | Value |
| --- | --- |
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

const paras = houseShape.split('\n\n')
let acc = ''
for (const p of paras) {
  acc = acc ? `${acc}\n\n${p}` : p
  const html = render(acc)
  const tables = (html.match(/<table/g) ?? []).length
  const errs = (html.match(/katex-error/g) ?? []).length
  const first = p.split('\n')[0].slice(0, 46).replace(/\|/g, '¦')
  console.log(
    String(tables).padStart(2),
    String(errs).padStart(2),
    '|',
    first,
  )
}
