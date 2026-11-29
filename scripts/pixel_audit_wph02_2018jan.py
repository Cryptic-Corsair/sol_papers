"""Pixel audit + montage for wph02-2018-jan-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2018-jan-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    9: [304.72, 332.9, 361.07, 389.25, 417.42, 643.17, 671.35, 699.52, 727.7],
    10: [355.54, 383.72, 411.89, 440.07, 468.25],
    11: [360.26, 388.44, 416.61, 444.79, 472.96, 501.14, 529.32, 557.49,
         585.67, 613.84],
    12: [491.14, 519.32],
    13: [126.9, 155.08, 183.25, 211.43, 239.61, 267.78, 295.96, 324.13,
         352.31, 446.61, 474.79, 502.96, 531.14, 559.32],
    14: [259.44, 287.62, 315.79, 343.97, 372.15, 400.32],
    15: [400.24, 428.41, 456.59, 484.76, 512.94, 541.11],
    17: [324.28, 352.45, 380.63, 408.8, 436.98, 465.16, 493.33, 521.51,
         634.01, 662.19, 690.36, 718.54],
    18: [412.19, 440.37, 468.54, 496.72, 524.89, 623.4, 651.58, 679.76],
    19: [136.88, 165.06, 193.23, 221.41, 249.58, 277.76, 428.42, 456.59],
    20: [664.65, 692.83, 721.0],
    21: [192.88, 221.06, 249.23, 277.41],
    22: [364.88, 393.06, 421.23, 571.73, 599.9, 628.08, 656.25],
    23: [164.88, 193.06, 221.23, 249.41, 333.74, 361.92, 390.1, 418.27,
         446.45],
    24: [346.8, 374.98, 403.15, 431.33, 459.51, 487.68, 515.86, 544.03,
         572.21, 600.39],
    25: [178.88, 207.06, 235.23, 263.41, 357.72, 385.9, 414.07, 442.25,
         470.43],
}
TAILS = {9: [445.59, 755.86], 13: [615.65], 15: [597.45], 17: [549.66],
         19: [334.09], 21: [361.92]}
# MCQ answer-box centres (from the generator crosses report)
MCQ_BOXES = {
    2: [(64.8, 234.8), (64.8, 438.9), (64.8, 714.9)],
    3: [(69.1, 354.9), (69.1, 558.9)],
    4: [(64.8, 246.8)],
    5: [(69.1, 582.9)],
    6: [(64.8, 162.8), (223.2, 438.9)],
    7: [(69.1, 222.9)],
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
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2018jan-solved-montage.png')
print('montage saved', sheet.size)
