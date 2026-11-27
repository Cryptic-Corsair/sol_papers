// Simulates the exact browser batch download flow against the dev server.
// Fetches selected PDFs, zips with JSZip (same lib, same options), inspects the result.
import JSZip from 'jszip'

const base = 'http://localhost:3000'
const files = [
  '/papers/wph01-2016-june-solved.pdf',
  '/papers/wph01-2016-jan-solved.pdf',
  '/papers/wph11-2020-jan-solved.pdf',
]

const zip = new JSZip()
for (const f of files) {
  const res = await fetch(base + f)
  if (!res.ok) throw new Error(`fetch failed ${f} ${res.status}`)
  zip.file(f.split('/').pop(), await res.arrayBuffer())
}
const blob = await zip.generateAsync({ type: 'nodebuffer', compression: 'STORE' })
console.log('zip bytes', blob.length)

const check = await JSZip.loadAsync(blob)
const names = Object.keys(check.files).sort()
console.log('entries', names.join(', '))

for (const n of names) {
  const buf = await check.files[n].async('nodebuffer')
  const head = buf.subarray(0, 5).toString('latin1')
  const ok = head.startsWith('%PDF-')
  console.log(n, buf.length, 'pdf-signature', ok ? 'OK' : 'BAD ' + head)
}
if (names.length !== files.length) throw new Error('entry count mismatch')
console.log('PIPELINE OK')
