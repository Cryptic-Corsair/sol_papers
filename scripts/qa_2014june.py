"""Render the solved June 2014 PDF into contact sheets + automated ink checks."""
import fitz

SRC = '/home/z/my-project/download/wph01-2014-june-solved.pdf'
doc = fitz.open(SRC)
print('pages:', len(doc))

# ---- automated checks ----
print('== ink span bounds / counts ==')
bad = []
for i, pg in enumerate(doc):
    spans = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'wk' in s['font'].lower() or 'wenkai' in s['font'].lower():
                    spans.append(s)
    for s in spans:
        x0, y0, x1, y1 = s['bbox']
        if x0 < 38 or x1 > 558 or y0 < 55 or y1 > 805:
            bad.append((i + 1, s['text'][:40], [round(v, 1) for v in s['bbox']]))
    if spans:
        print(f'  page {i+1}: {len(spans)} ink spans')
print('  out-of-bounds ink spans:', bad if bad else 'none')

print('== key values present ==')
checks = [
    ('0.16 N', 12), ('about 0.2 N', 12), ('0.055 N', 13), ('0.06 N', 13),
    ('5429 J', 15), ('450 W', 15), ('2s', 16), ('114.3 N', 15),
    ('1.06', 18), ('1.92', 18), ('4.9', 19), ('176.5', 22), ('1.8', 22),
    ('490.5', 26), ('317', 26), ('Compression', 20), ('Tension', 20),
    ('Upthrust', 25), ('Drag', 25), ('35,000', 25), ('malleable', 10), ('Brittle', 21),
]
for label, page in checks:
    txt = doc[page - 1].get_text()
    print(f'  {label!r} on p{page}:', label in txt)

print('== MCQ crosses present (10 boxes) ==')
# crosses are drawings; count X-ink via drawing lines near each answer box
mcq_expect = [(2, 65.2, 355.1), (3, 69.5, 307.2), (4, 65.2, 331.1), (4, 65.2, 571.2),
               (5, 69.5, 331.2), (5, 69.5, 643.2), (6, 65.2, 115.1),
               (7, 69.5, 463.2), (7, 69.5, 679.2), (8, 468.4, 463.2)]
found = 0
for page, cx, cy in mcq_expect:
    pg = doc[page - 1]
    ok = False
    for d in pg.get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) > 5 and abs((p1.x + p2.x) / 2 - cx) < 3 \
                   and abs((p1.y + p2.y) / 2 - cy) < 3:
                    ok = True
    found += ok
    if not ok:
        print(f'  MISSING cross near p{page} ({cx},{cy})')
print(f'  crosses found: {found} / 10')

print('== ink colours ==')
cols = set()
for pg in doc:
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'wk' in s['font'].lower():
                    cols.add(hex(s['color']))
print(' ', cols)

# ---- contact sheets ----
import math
from PIL import Image

groups = {
    'sheetA_mcq': [2, 3, 4, 5, 6, 7, 8],
    'sheetB_q11_13': [10, 11, 12, 13],
    'sheetC_q14_15': [14, 15, 16, 17],
    'sheetD_q16_17': [18, 19, 20, 21],
    'sheetE_q17_18': [22, 23, 24, 25, 26],
}
Z = 1.35
import os
os.makedirs('/tmp/render', exist_ok=True)
for name, pages in groups.items():
    cols_n = 2
    rows_n = math.ceil(len(pages) / cols_n)
    pix0 = doc[pages[0] - 1].get_pixmap(matrix=fitz.Matrix(Z, Z))
    w, h = pix0.width, pix0.height
    sheet = Image.new('RGB', (cols_n * w + (cols_n - 1) * 12, rows_n * h + (rows_n - 1) * 12), (210, 210, 210))
    for k, p in enumerate(pages):
        pix = doc[p - 1].get_pixmap(matrix=fitz.Matrix(Z, Z))
        img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        r, c = divmod(k, cols_n)
        sheet.paste(img, (c * (w + 12), r * (h + 12)))
    sheet.save(f'/tmp/render/{name}.png')
    print('saved', name, sheet.size)
