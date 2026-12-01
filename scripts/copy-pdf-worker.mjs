// Keeps public/pdf.worker.min.mjs and the pdf.js support assets in sync with
// the installed pdfjs-dist. The worker is loaded from /pdf.worker.min.mjs and
// getDocument() points at /pdfjs/{cmaps,standard_fonts,wasm}; drift after a
// reinstall would break rendering. Run automatically on install.
import { cpSync, copyFileSync, existsSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const pkgPath = require.resolve('pdfjs-dist/package.json')
const pkg = JSON.parse(readFileSync(pkgPath, 'utf8'))
const src = new URL('.', `file://${pkgPath}`).pathname + 'build/pdf.worker.min.mjs'
const dest = new URL('../public/pdf.worker.min.mjs', import.meta.url).pathname

if (!existsSync(src)) {
  console.error(`pdf.worker.min.mjs not found for pdfjs-dist@${pkg.version}`)
  process.exit(1)
}
copyFileSync(src, dest)

for (const asset of ['cmaps', 'standard_fonts', 'wasm', 'iccs']) {
  const assetSrc = new URL('.', `file://${pkgPath}`).pathname + asset
  const assetDest = new URL(`../public/pdfjs/${asset}`, import.meta.url).pathname
  if (!existsSync(assetSrc)) continue
  cpSync(assetSrc, assetDest, { recursive: true })
}
console.log(`pdf worker + support assets copied (pdfjs-dist ${pkg.version})`)
