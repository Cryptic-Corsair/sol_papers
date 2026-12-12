"""Pixel audit + montage for wph02-2018-june-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2018-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    8: [476.84, 505.01, 533.19],
    9: [164.82, 193.0, 221.18, 249.35, 277.53, 305.71],
    11: [408.84, 437.02, 465.2, 493.37, 662.23, 690.41, 718.58, 746.76],
    12: [340.69, 368.87, 397.04],
    13: [352.27, 380.45, 408.62, 436.8, 464.97, 493.15, 521.33, 549.5,
         633.83, 662.0],
    14: [580.77, 608.95],
    15: [112.85, 141.02, 169.2, 197.37, 291.69, 319.87],
    16: [286.49, 314.67, 342.85, 371.02, 399.2, 427.37],
    17: [559.06, 587.24, 615.41, 643.59],
    18: [459.75, 487.93, 516.1, 544.28, 572.45],
    19: [178.82, 207.0, 235.18, 263.35, 291.53],
    20: [419.31, 447.49, 475.66],
    21: [150.82, 179.0, 207.18, 235.35, 263.53, 428.19, 456.36, 484.54,
         512.72, 540.89, 569.07],
    22: [258.47, 286.65, 314.83, 696.09, 724.27, 752.44, 780.62],
    23: [330.86, 359.03, 501.22, 529.4, 557.57, 585.75, 650.25, 678.43,
         706.6, 734.78],
    24: [417.7, 445.87, 474.05, 502.23, 530.4, 558.58],
    25: [126.85, 155.02, 183.2, 211.37, 239.55, 267.73, 295.9, 432.38,
         460.56, 488.74, 516.91, 545.09, 573.26, 601.44],
}
TAILS = {8: [617.7], 11: [577.88], 14: [693.46], 15: [404.38], 17: [699.93],
         20: [588.35], 22: [371.17], 23: [387.2]}
# MCQ answer-box centres (from the generator crosses report)
MCQ_BOXES = {
    2: [(64.8, 258.8), (64.8, 654.8)],
    3: [(69.1, 162.8), (69.1, 426.9)],
    4: [(64.8, 306.8), (64.8, 450.8)],
    5: [(69.1, 210.8)],
    6: [(64.8, 462.8), (64.8, 606.8)],
    7: [(69.1, 198.8)],
}
# no hand-drawn graphics in this paper (no draw questions, MS has no drawings)
GRAPHICS = []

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
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), :]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), :]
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

# ---- drawn answer graphics present (none expected for this paper) ----
for pno, gx, gy, label in GRAPHICS:
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    box = blue[int((gy - 9) / PT):int((gy + 9) / PT), int((gx - 9) / PT):int((gx + 9) / PT)]
    assert box.sum() > 25, 'graphic %s missing near (%.1f, %.1f) on p%d' % (label, gx, gy, pno)
print('no hand-drawn graphics expected (no draw questions in this paper)')
print('PIXEL AUDIT PASS')

# ---- montage of all pages ----
ZOOM = 0.42
doc2 = fitz.open(OUT)
pages = []
for pno in range(len(doc2)):
    pix = doc2[pno].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), alpha=False)
    pages.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
cols, rows_n = 6, 5
w, h = pages[0].size
pad = 8
sheet = Image.new('RGB', (cols * (w + pad) + pad, rows_n * (h + 18 + pad) + pad), '#dddddd')
d = ImageDraw.Draw(sheet)
for i, img in enumerate(pages):
    cx = (i % cols) * (w + pad) + pad
    cy = (i // cols) * (h + 18 + pad) + pad
    d.text((cx + 2, cy + 1), 'p%d' % (i + 1), fill='black')
    sheet.paste(img, (cx, cy + 16))
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2018june-solved-montage.png')
print('montage saved', sheet.size)
