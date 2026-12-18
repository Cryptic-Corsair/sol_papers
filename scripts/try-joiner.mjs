import { readFile } from 'node:fs/promises'
const canvas = await import('@napi-rs/canvas')
Object.assign(globalThis, { DOMMatrix: canvas.DOMMatrix, ImageData: canvas.ImageData, Path2D: canvas.Path2D })
const { getDocument, GlobalWorkerOptions } = await import('pdfjs-dist/legacy/build/pdf.mjs')
GlobalWorkerOptions.workerSrc = (await import('node:url')).pathToFileURL('node_modules/pdfjs-dist/legacy/build/pdf.worker.mjs').href
const { joinPageText } = await import('/home/z/my-project/src/lib/assistant/pdftext.ts')
const file = process.argv[2]
const pages = process.argv.slice(3).map(Number)
const buf = await readFile(file)
const doc = await getDocument({ data: new Uint8Array(buf), isEvalSupported: false, useSystemFonts: false, verbosity: 0 }).promise
for (const n of pages) {
  const page = await doc.getPage(n)
  const content = await page.getTextContent()
  console.log(`===== PAGE ${n} (new joiner) =====`)
  console.log(joinPageText(content.items))
}
