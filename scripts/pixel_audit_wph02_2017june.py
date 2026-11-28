"""Pixel audit + montage for wph02-2017-june-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2017-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    7: [309.03, 337.21, 455.51, 483.68, 511.86, 578.01, 606.18, 634.36,
        662.54, 690.71, 718.89],
    8: [327.54, 355.71, 483.82, 511.99, 540.17, 568.34, 596.52, 624.7],
    9: [197.55, 225.72, 291.87, 320.05],
    10: [261.39, 289.56, 355.71, 383.89, 412.06, 440.24, 468.41, 496.59,
         524.77, 552.94],
    11: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 477.69, 505.86,
         534.04, 562.22],
    12: [394.3, 422.47, 450.65, 582.77, 610.95],
    13: [388.66, 416.84, 445.01, 473.19, 616.82, 645.0, 673.17, 701.35,
         729.53],
    14: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 669.11, 697.28,
         725.46, 753.64],
    15: [319.03, 347.21, 375.38, 403.56, 431.74, 459.91, 488.09, 516.26,
         544.44, 572.62, 600.79, 628.97],
    16: [212.79, 240.97, 269.14, 297.32],
    17: [148.0, 174.75, 201.51, 228.26, 255.02, 281.77, 409.83, 436.58,
         463.34, 490.09, 516.85, 543.6, 570.35, 597.11, 623.86, 701.19,
         727.95, 754.7],
    18: [352.41, 380.58, 408.76, 436.94, 465.11, 493.29, 559.43, 587.6,
         615.78, 643.95, 672.13, 700.31],
    19: [298.84, 327.02, 355.2, 383.37],
    20: [551.07, 579.24, 607.42, 635.59, 663.77, 691.95, 720.12, 748.3],
    21: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69],
    22: [328.61, 356.78, 384.96, 413.14, 441.31, 469.49, 497.66, 525.84,
         554.02],
}
TAILS = {7: [365.38], 8: [652.86], 10: [581.1], 11: [319.87],
         13: [501.35, 529.53, 757.69], 17: [308.53]}
MCQ_BOXES = {
    2: [(64.9, 210.8), (64.9, 438.8)],
    3: [(69.3, 282.8), (69.3, 510.9), (69.3, 654.9)],
    4: [(64.9, 126.8), (64.9, 678.8)],
    5: [(69.3, 102.8), (69.3, 462.9)],
    6: [(64.9, 246.8)],
}
# hand-drawn answer graphics (page, x, y, label)
GRAPHICS = [
    (12, 371.95, 237.0, 'ammeter circle'),
    (12, 306.0, 314.0, 'voltmeter circle'),
    (13, 289.0, 193.7, 'best fit line on graph'),
    (16, 245.5, 409.0, 'electron zigzag path'),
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
print('all 4 drawn answer graphics present (ammeter, voltmeter, best fit line, electron path)')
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
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2017june-solved-montage.png')
print('montage saved', sheet.size)
