"""Pixel audit + montage for wph02-2016-june-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2016-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

# every row the generator writes ink on (row baseline values)
# NOTE rows left deliberately empty after the tightened answers
# (Q13 5 lines, Q14(b) 11 lines, Q17(c) 4 lines) are not sampled.
SAMPLE_ROWS = {
    6: [661.96, 690.13],
    7: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74],
    8: [453.51, 478.85, 504.19, 529.52, 554.86, 580.2, 605.54, 630.88, 656.21,
        681.55, 706.89, 732.23, 757.57],
    9: [408.79, 436.97, 465.14, 493.32, 521.49],
    10: [419.84, 448.02],
    11: [395.98, 421.31, 446.65, 471.99, 497.33, 522.67, 548.0, 573.34, 598.68,
         624.02, 649.36],
    12: [610.5, 638.67],
    13: [110.02, 136.77, 511.56, 538.32, 565.07, 591.82, 618.58, 645.33, 672.09],
    14: [552.39, 580.57, 608.74],
    15: [111.15, 137.63, 164.1, 190.57, 620.01, 646.48, 672.95, 699.42],
    16: [126.86, 155.03, 183.21],
    17: [508.32, 536.5, 564.68],
    18: [202.81, 230.99, 259.16, 489.98, 518.16, 546.33],
    19: [174.81, 202.99, 231.16, 259.34],
    20: [164.83, 193.01, 221.19, 604.47, 632.64],
    21: [150.83, 179.01, 207.19, 452.18, 480.35, 508.53, 536.7],
    22: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71],
}
TAILS = {10: [532.53], 12: [751.36], 15: [778.84], 18: [371.85, 687.19],
         21: [348.05]}
# MCQ answer-box centres (from the generator crosses report)
MCQ_BOXES = {
    2: [(64.9, 222.8), (64.9, 426.8), (64.9, 534.8)],
    3: [(69.3, 282.8), (69.3, 498.9)],
    4: [(64.9, 318.8), (64.9, 462.8), (64.9, 666.8)],
    5: [(69.3, 390.9), (69.3, 666.9)],
}

gaps = []
for pno, rows in SAMPLE_ROWS.items():
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    dark = ((r + g + b) / 3.0 < 130) & (~blue)
    for ry in rows:
        band = blue[int((ry - 16) / PT):int((ry - 0.5) / PT), :]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ry, 'NO INK'))
            continue
        ink_bottom = ys.max() + int((ry - 16) / PT)
        dot_band = dark[int((ry - 3.0) / PT):int((ry + 1.5) / PT), :]
        dys = np.where(dot_band.sum(axis=1) > 30)[0]
        if len(dys) == 0:
            continue
        dot_top = dys.min() + int((ry - 3.0) / PT)
        gaps.append((pno, ry, round((dot_top - ink_bottom) * PT, 2)))
for pno, tys in TAILS.items():
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    dark = ((r + g + b) / 3.0 < 130) & (~blue)
    for ty in tys:
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), 300:]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), 300:]
        dys = np.where(dot_band.sum(axis=1) > 30)[0]
        if len(dys) == 0:
            continue
        dot_top = dys.min() + int((ty - 3.0) / PT)
        gaps.append((pno, ty, round((dot_top - ink_bottom) * PT, 2)))

vals = [v for _, _, v in gaps if isinstance(v, float)]
bad = [gp for gp in gaps if not isinstance(gp[2], float)]
print('sampled rows:', len(gaps), '| numeric gaps:', len(vals), '| problems:', bad)
if vals:
    print('gap summary: min %.2f  median %.2f  max %.2f' % (min(vals), sorted(vals)[len(vals) // 2], max(vals)))
    assert max(vals) <= 3.0, 'some text floats too high'
    assert min(vals) >= -1.5, 'some text crosses into the dots'
assert not bad, 'rows with no ink found'

# ---- MCQ crosses present at each answer box centre ----
for pno, centres in MCQ_BOXES.items():
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    for cx, cy in centres:
        box = blue[int((cy - 6) / PT):int((cy + 6) / PT), int((cx - 6) / PT):int((cx + 6) / PT)]
        assert box.sum() > 30, 'cross missing near (%.1f, %.1f) on p%d' % (cx, cy, pno)
print('all 10 MCQ crosses present in blue ink')

# this paper has no drawn answer graphics (no draw questions)
print('PIXEL AUDIT PASS')

# ---- montage of all pages ----
ZOOM = 0.42
doc2 = fitz.open(OUT)
pages = []
for pno in range(len(doc2)):
    pix = doc2[pno].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), alpha=False)
    pages.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
cols, rows_n = 6, 4
w, h = pages[0].size
pad = 8
sheet = Image.new('RGB', (cols * (w + pad) + pad, rows_n * (h + 18 + pad) + pad), '#dddddd')
d = ImageDraw.Draw(sheet)
for i, img in enumerate(pages):
    cx = (i % cols) * (w + pad) + pad
    cy = (i // cols) * (h + 18 + pad) + pad
    d.text((cx + 2, cy + 1), 'p%d' % (i + 1), fill='black')
    sheet.paste(img, (cx, cy + 16))
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2016june-solved-montage.png')
print('montage saved', sheet.size)
