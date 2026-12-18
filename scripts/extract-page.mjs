import { readFile } from 'node:fs/promises'
const buf = await readFile('public/papers/wph11-2020-jan-solved.pdf')
const canvas = await import('@napi-rs/canvas')
Object.assign(globalThis, { DOMMatrix: canvas.DOMMatrix, ImageData: canvas.ImageData, Path2D: canvas.Path2D })
const { getDocument, GlobalWorkerOptions } = await import('pdfjs-dist/legacy/build/pdf.mjs')
GlobalWorkerOptions.workerSrc = (await import('node:url')).pathToFileURL('node_modules/pdfjs-dist/legacy/build/pdf.worker.mjs').href
const doc = await getDocument({ data: new Uint8Array(buf), isEvalSupported: false, useSystemFonts: false, verbosity: 0 }).promise
const want = process.argv.slice(2).map(Number)
for (let n of want) {
  const page = await doc.getPage(n)
  const content = await page.getTextContent()
  const text = content.items.map(i => i.str ?? '').join(' ').replace(/[ \t]+/g, ' ').trim()
  console.log(`===== PAGE ${n} =====`)
  console.log(text)
}
