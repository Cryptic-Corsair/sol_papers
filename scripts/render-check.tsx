/*
 * End-to-end render check: feed the exact mangled answer the student saw
 * through normalizeMath + react-markdown + remark-math + rehype-katex and
 * confirm the output contains KaTeX markup, not raw brackets or commands.
 */
import { renderToStaticMarkup } from 'react-dom/server'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import remarkGfm from 'remark-gfm'
import rehypeKatex from 'rehype-katex'
import { normalizeMath } from '../src/lib/assistant/math'

const studentSaw = `I can't read this.  [ 9.81\\ \\frac{\\text{m}}{\\text{s}^{2}}\\times 0.006889\\ \\text{s}^{2}=0.0676\\ \\text{m} ]

Apply the factor (\\tfrac12):

[ h = \\frac{1}{2}\\times 0.0676\\ \\text{m}=0.0338\\ \\text{m} ]

Convert metres to centimetres ((1\\ \\text{m}=100\\ \\text{cm})):

[ h = 0.0338\\ \\text{m}\\times 100\\ \\frac{\\text{cm}}{\\text{m}} = 3.38\\ \\text{cm} ].`

const normalized = normalizeMath(studentSaw)
const html = renderToStaticMarkup(
  ReactMarkdown({
    children: normalized,
    remarkPlugins: [remarkMath, remarkGfm],
    rehypePlugins: [[rehypeKatex, { strict: false, throwOnError: false }]],
  }) as never,
)

console.log('--- normalized ---')
console.log(normalized)
console.log('--- checks ---')
console.log('katex spans:', (html.match(/class="katex/g) ?? []).length)
console.log('raw bracket+latex left:', /\[\\frac|\[\\tfrac|\[ h =/.test(html))
console.log('raw backslash-paren left:', html.includes('\\('))
console.log('katex errors:', (html.match(/katex-error/g) ?? []).length)
console.log('--- html excerpt ---')
console.log(html.slice(0, 600))
