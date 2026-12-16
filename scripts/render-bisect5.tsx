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

// Load the EXACT houseShape from render-check.tsx by executing its exports? No —
// extract the string between the known markers from the file source instead.
import { readFileSync } from 'node:fs'
const src = readFileSync('scripts/render-check.tsx', 'utf-8')
const start = src.indexOf('const houseShape = `') + 'const houseShape = `'.length
const end = src.indexOf('`\n', start)
const houseShape = src.slice(start, end).replace(/\\\\/g, '\\').replace(/\\n/g, '\n')
console.log('extracted length:', houseShape.length)
const paras = houseShape.split('\n\n')
let acc = ''
for (let i = 0; i < paras.length; i++) {
  const p = paras[i]
  acc = acc ? `${acc}\n\n${p}` : p
  const html = render(acc)
  const tables = (html.match(/<table/g) ?? []).length
  console.log(String(i).padStart(2), String(tables).padStart(2), '|', p.split('\n')[0].slice(0, 44).replace(/\|/g, '¦'))
  if (i === 3) {
    console.log('--- acc at step 3 ---')
    console.log(JSON.stringify(acc).slice(0, 400))
  }
}
