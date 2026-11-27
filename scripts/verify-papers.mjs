// Verifies that the solved papers in public/papers are untouched.
// Compares every PDF against papers.lock.json (sha256 + size).
// Exits 1 if any file is missing, modified, renamed or if stray PDFs appear.
import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'

const ROOT = process.cwd()
const DIR = join(ROOT, 'public', 'papers')
const LOCK = join(ROOT, 'papers.lock.json')

const lock = JSON.parse(readFileSync(LOCK, 'utf8'))
const locked = new Map(lock.papers.map((p) => [p.file, p]))

const onDisk = readdirSync(DIR).filter((f) => f.endsWith('.pdf'))

const problems = []

for (const p of lock.papers) {
  const path = join(DIR, p.file)
  let buf
  try {
    buf = readFileSync(path)
  } catch {
    problems.push(`MISSING  ${p.file} is locked but not on disk`)
    continue
  }
  const hash = createHash('sha256').update(buf).digest('hex')
  if (hash !== p.sha256) {
    problems.push(`MODIFIED ${p.file} sha256 does not match the lock`)
  } else if (buf.length !== p.bytes) {
    problems.push(`MODIFIED ${p.file} size does not match the lock`)
  }
}

for (const f of onDisk) {
  if (!locked.has(f)) {
    problems.push(`UNLOCKED ${f} exists on disk but is not in papers.lock.json`)
  }
}

if (problems.length > 0) {
  console.error('\nSolved papers drift detected\n')
  for (const p of problems) console.error('  ' + p)
  console.error(
    '\npublic/papers is a frozen archive. Restore the original bytes and try again.',
  )
  process.exit(1)
}

console.log(`OK  all ${lock.papers.length} solved papers match papers.lock.json byte for byte`)
