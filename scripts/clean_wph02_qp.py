"""Strip the DynamicPapers URL stamp from the WPH02 June 2016 question paper.

The stamp is plain text at a fixed position in the top margin of every page.
Only text is removed (no images or line art), so the Pearson paper itself is
untouched.  Output is the clean base used to build the solved paper.
"""
import os

import fitz

SRC = '/home/z/my-project/work/sources/wph02-2016-june-qp.pdf'
OUT = '/home/z/my-project/work/sources/wph02-2016-june-qp-clean.pdf'

doc = fitz.open(SRC)
removed = 0
for pno in range(doc.page_count):
    page = doc[pno]
    rects = page.search_for('dynamicpapers')
    if not rects:
        continue
    # Safety gate: the stamp must sit in the top margin, clear of content.
    for r in rects:
        if r.y1 > 45:
            raise SystemExit('stamp outside top margin on page %d, abort' % (pno + 1))
        page.add_redact_annot(fitz.Rect(r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2))
    page.apply_redactions(
        images=fitz.PDF_REDACT_IMAGE_NONE,
        graphics=fitz.PDF_REDACT_LINE_ART_NONE,
    )
    removed += len(rects)
tmp = OUT + '.tmp'
doc.save(tmp, garbage=4, deflate=True)
doc.close()
os.replace(tmp, OUT)
print('removed %d stamps' % removed)

check = fitz.open(OUT)
left = sum(len(p.search_for('dynamicpapers')) for p in check)
assert left == 0, 'stamps remain: %d' % left
assert len(check) == 24
print('clean QP verified, 24 pages, no stamps left')
