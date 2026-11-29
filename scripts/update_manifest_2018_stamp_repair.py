"""Recompute clean_sha256 for every archive copy after the 2026-11-29
vector stamp repair, and record the repair in the manifest.

The vector URL stamp (https://xtremepape.rs/ as grey outlines) was
invisible to the text based stamps counters, so the original manifest
rows honestly said 0 stamps removed while the stamp stayed on the page.
After scripts/fix_xtreme_vector_stamp.py the affected files are genuinely
clean; their clean_sha256 changed and the manifest must match the files
on disk. Raw sha256 values are untouched because raw originals stay raw.
"""
import fitz
import hashlib
import json
import os

ROOT = '/home/z/my-project'
MAN = os.path.join(ROOT, 'work/qp-archive/wph02/manifest.json')

REPAIRED = {
    'wph02-2014-jan.pdf', 'wph02-2015-jan.pdf', 'wph02-2015-june.pdf',
    'wph02-2016-jan.pdf', 'wph02-2017-oct.pdf', 'wph02-2018-jan.pdf',
    'wph02-2018-june.pdf', 'wph02-2019-june.pdf',
}

m = json.load(open(MAN))
for row in m:
    path = os.path.join(ROOT, 'work/qp-archive/wph02', row['file'])
    doc = fitz.open(path)
    n = doc.page_count
    doc.close()
    sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    if row['file'] in REPAIRED:
        row['vector_stamp_repair'] = ('2026-11-29 removed https URL drawn as '
                                      'grey vector outlines on every page, '
                                      'scripts/fix_xtreme_vector_stamp.py')
        row['rescan_stamp_count'] = 0
    row['clean_sha256'] = sha
    assert row['pages'] == n, (row['file'], row['pages'], n)
json.dump(m, open(MAN, 'w'), indent=1)
print('manifest updated:', len(m), 'rows')
for row in m:
    print(f"  {row['file']}: {row['clean_sha256'][:12]}...",
          'REPAIRED' if row['file'] in REPAIRED else '')
