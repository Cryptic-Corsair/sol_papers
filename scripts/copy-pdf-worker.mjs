// Keeps public/pdf.worker.min.mjs in sync with the installed pdfjs-dist.
// The viewer loads the worker from /pdf.worker.min.mjs, so a version drift
// after a reinstall would break rendering. Run automatically on install.
import { copyFileSync, existsSync, readFileSync } from 'node:fs'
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
console.log(`pdf worker copied (pdfjs-dist ${pkg.version})`)
