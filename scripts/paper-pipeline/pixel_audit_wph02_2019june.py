"""Pixel audit + montage for wph02-2019-june-solved.pdf."""
import io
import os

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2019-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    8: [342.34, 370.51, 398.69, 426.86, 615.33, 643.51, 671.68, 699.86],
    9: [164.88, 193.06, 221.23, 249.41, 405.68, 433.86, 462.03, 490.21,
        518.38, 546.56],
    10: [230.86, 259.03, 287.21, 315.39, 343.56],
    11: [164.88, 193.06, 287.38, 315.55, 343.73],
    12: [474.73, 502.91, 531.08, 559.26, 587.44, 615.61, 643.79, 671.96,
         700.14, 728.32, 756.49, 784.67],
    13: [164.88, 193.06, 221.23, 249.41],
    14: [357.92, 386.1, 414.28, 442.45, 470.63, 498.8, 526.98],
    15: [421.79, 449.96, 478.14, 506.32],
    17: [171.73, 197.73, 223.72, 249.72, 275.72, 301.72, 384.71, 410.7,
         436.7, 462.7, 488.7, 611.68, 637.68, 663.68, 689.68],
    18: [364.85, 393.03, 421.2, 585.87, 614.04, 642.22, 670.39, 698.57],
    19: [364.31, 391.31, 418.31, 675.31, 702.31, 729.31, 756.31],
    21: [298.51, 326.69, 354.87, 383.04, 411.22, 439.39, 467.57],
    22: [442.84, 471.02, 499.19, 527.37, 593.51, 621.69, 649.86, 678.04],
    23: [126.9, 155.08, 319.75, 347.92, 376.1, 404.27, 470.42, 498.59,
         526.77, 554.94],
}
TAILS = {9: [687.41], 10: [456.24], 11: [456.42], 19: [526.31],
         22: [762.55], 23: [239.59]}
MCQ_BOXES = {
    2: [(381.7, 450.9), (64.9, 546.9)],
    3: [(69.2, 366.9)],
    4: [(64.9, 246.8), (64.9, 606.9)],
    5: [(69.2, 342.9), (69.2, 727.0)],
    6: [(64.9, 210.8), (64.9, 390.8)],
    7: [(69.2, 294.9)],
}
# hand-drawn answer graphics (page, x, y, label)
GRAPHICS = [
    (19, 312.0, 140.0, 'refracted ray with arrow'),
    (19, 293.3, 135.2, 'dashed normal start at interface'),
]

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

# ---- drawn answer graphics present ----
for pno, gx, gy, label in GRAPHICS:
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    box = blue[int((gy - 9) / PT):int((gy + 9) / PT), int((gx - 9) / PT):int((gx + 9) / PT)]
    assert box.sum() > 25, 'graphic %s missing near (%.1f, %.1f) on p%d' % (label, gx, gy, pno)
print('all 2 drawn answer graphics present (refracted ray, dashed normal)')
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
os.makedirs('/home/z/my-project/work/qp-archive/wph02', exist_ok=True)
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2019june-solved-montage.png')
print('montage saved', sheet.size)
