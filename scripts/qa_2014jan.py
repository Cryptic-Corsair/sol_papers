"""Render the solved Jan 2014 PDF into contact sheets + automated ink checks."""
import fitz

SRC = '/home/z/my-project/download/wph01-2014-jan-solved.pdf'
doc = fitz.open(SRC)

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

print('== tail values present ==')
for label, page in [('0.63 m', 13), ('1.9 m s', 16), ('1.7', 26), ('2.8 km h', 26)]:
    txt = doc[page - 1].get_text()
    print(f'  {label!r} on p{page}:', label in txt)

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
    'sheetA_mcq': [1, 2, 3, 4, 5, 6, 7],
    'sheetB_q11_13': [9, 10, 12, 13],
    'sheetC_q14_15': [14, 15, 16, 17, 18],
    'sheetD_q16_17': [20, 21, 23, 24],
    'sheetE_q18': [26, 27, 28, 29],
}
Z = 1.35
for name, pages in groups.items():
    cols_n = 2 if len(pages) > 4 else 2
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
