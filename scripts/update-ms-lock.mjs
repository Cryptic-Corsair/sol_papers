// Regenerates ms.lock.json from the current contents of public/ms.
// Use ONLY when a new official mark scheme has passed identity verification
// (scripts/paper-pipeline/fetch_missing_ms.py) and is intentionally joining
// the frozen library. Never use it to paper over drift.
import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const DIR = join(process.cwd(), 'public', 'ms')
const files = readdirSync(DIR).filter((f) => f.endsWith('.pdf')).sort()

const papers = files.map((file) => {
  const buf = readFileSync(join(DIR, file))
  return {
    file,
    sha256: createHash('sha256').update(buf).digest('hex'),
    bytes: buf.length,
  }
})

const lock = {
  protected: true,
  note:
    'Frozen official mark schemes (the Edexcel-published counterparts of the solved archive). These files are finished artifacts and must never be edited, renamed, regenerated or removed. Run node scripts/verify-ms.mjs to prove integrity.',
  algorithm: 'sha256',
  papers,
}

writeFileSync(join(process.cwd(), 'ms.lock.json'), JSON.stringify(lock, null, 2) + '\n')
console.log(`ms.lock.json written with ${papers.length} mark schemes`)
