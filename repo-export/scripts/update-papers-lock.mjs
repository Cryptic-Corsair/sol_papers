// Regenerates papers.lock.json from the current contents of public/papers.
// Use this ONLY when a brand-new solved paper has passed its full audit and is
// intentionally joining the frozen archive. Never use it to paper over drift.
import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const DIR = join(process.cwd(), 'public', 'papers')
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
    'Frozen solved papers. These files are finished artifacts and must never be edited, renamed, regenerated or removed. Run node scripts/verify-papers.mjs to prove integrity.',
  algorithm: 'sha256',
  papers,
}

writeFileSync(join(process.cwd(), 'papers.lock.json'), JSON.stringify(lock, null, 2) + '\n')
console.log(`papers.lock.json written with ${papers.length} papers`)
