// Regenerates qp.lock.json from the current contents of public/qp.
// Use ONLY when a new blank question paper has passed its full audit and is
// intentionally joining the frozen library. Never use it to paper over drift.
import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const DIR = join(process.cwd(), 'public', 'qp')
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
    'Frozen blank question papers (the unsolved counterparts of the solved archive). These files are finished artifacts and must never be edited, renamed, regenerated or removed. Run node scripts/verify-qp.mjs to prove integrity.',
  algorithm: 'sha256',
  papers,
}

writeFileSync(join(process.cwd(), 'qp.lock.json'), JSON.stringify(lock, null, 2) + '\n')
console.log(`qp.lock.json written with ${papers.length} papers`)
