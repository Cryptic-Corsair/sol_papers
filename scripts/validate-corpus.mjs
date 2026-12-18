import { readFile, readdir } from 'node:fs/promises'
const canvas = await import('@napi-rs/canvas')
Object.assign(globalThis, { DOMMatrix: canvas.DOMMatrix, ImageData: canvas.ImageData, Path2D: canvas.Path2D })
const { getDocument, GlobalWorkerOptions } = await import('pdfjs-dist/legacy/build/pdf.mjs')
GlobalWorkerOptions.workerSrc = (await import('node:url')).pathToFileURL('node_modules/pdfjs-dist/legacy/build/pdf.worker.mjs').href
const { joinPageText } = await import('/home/z/my-project/src/lib/assistant/pdftext.ts')

async function stats(file) {
  const buf = await readFile(file)
  const doc = await getDocument({ data: new Uint8Array(buf), isEvalSupported: false, useSystemFonts: false, verbosity: 0 }).promise
  let oldLen = 0, newLen = 0, wordyOld = 0, wordyNew = 0
  const probe = []
  for (let n = 1; n <= doc.numPages; n++) {
    const page = await doc.getPage(n)
    const content = await page.getTextContent()
    const oldText = content.items.map(i => i.str ?? '').join(' ').replace(/[ \t]+/g, ' ').replace(/ ?\n ?/g, '\n').trim()
    const newText = joinPageText(content.items).trim()
    oldLen += oldText.length; newLen += newText.length
    // readability probe: fraction of alphabetic words of length>=3 that are real words (heuristic: no single-char-heavy segments)
    wordyOld += (oldText.match(/[a-z]{3,}/gi) ?? []).length
    wordyNew += (newText.match(/[a-z]{3,}/gi) ?? []).length
    if (n <= 2) probe.push(newText.slice(0, 300))
  }
  void doc.destroy()
  return { file, oldLen, newLen, wordyOld, wordyNew, probe }
}

const dirs = ['public/papers', 'public/qp', 'public/ms']
const files = []
for (const d of dirs) for (const f of (await readdir(d)).filter(f => f.endsWith('.pdf'))) files.push(`${d}/${f}`)
let suspicious = []
for (const file of files) {
  const s = await stats(file)
  const ratio = s.newLen / Math.max(1, s.oldLen)
  const flag = (ratio > 1.15 || ratio < 0.25) ? ' ⚠️' : ''
  if (flag) suspicious.push(s.file)
  console.log(`${s.file}: old ${s.oldLen} → new ${s.newLen} (${(ratio*100).toFixed(0)}%) words3+ ${s.wordyOld} → ${s.wordyNew}${flag}`)
}
console.log('\nSUSPICIOUS:', suspicious.length ? suspicious.join(', ') : 'none')
