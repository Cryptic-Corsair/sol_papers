"""Pixel audit + montage for wph02-2015-june-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2015-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    7: [209.02, 237.19, 265.37, 293.55, 321.72, 349.9],
    8: [427.57],
    9: [188.86, 217.03, 311.35, 339.53, 367.71, 395.88, 546.37, 574.55,
        602.72],
    10: [341.56, 369.73, 397.91, 426.09, 454.26, 482.44, 510.62, 538.79,
         566.97, 595.14, 623.32, 651.5, 679.67],
    11: [431.18, 457.69, 540.36, 566.86, 593.36, 619.86, 646.37, 672.87,
         699.37],
    12: [112.9, 141.08, 169.25],
    13: [246.79, 274.97, 303.14, 331.32, 359.5, 387.67, 415.85, 444.02,
         472.2, 500.38, 627.04, 655.22, 683.4, 711.57],
    14: [216.86, 245.03, 273.21, 301.39, 329.56, 357.74, 385.91, 414.09,
         606.91, 635.09, 663.27, 691.44],
    18: [150.88, 179.06, 207.23, 235.41, 263.58, 291.76, 319.94, 348.11,
         502.79, 530.96, 559.14, 587.31, 615.49],
    20: [374.84, 403.01, 431.19, 529.7, 648.0, 676.18],
    21: [313.88, 342.05, 461.54, 489.72, 517.9, 546.07, 574.25, 602.42,
         669.92, 698.1, 726.27],
    22: [611.81, 639.99, 668.17, 696.34],
    23: [193.23, 219.73, 246.23, 272.73, 299.24, 447.23, 473.73, 500.23,
         626.23, 652.23, 678.22, 704.22, 730.22],
    24: [348.86, 377.03, 405.21],
    25: [374.9, 403.08, 431.25, 459.43, 487.61, 515.78, 543.96, 572.13],
    26: [112.9, 141.08, 169.25, 197.43, 225.61, 253.78, 281.96],
}
TAILS = {9: [424.05], 11: [752.36], 14: [747.78], 18: [404.44], 20: [732.52],
         23: [325.73, 553.23]}
# MCQ answer-box centres (from the generator crosses report)
MCQ_BOXES = {
    2: [(64.8, 198.8), (64.8, 510.9), (64.8, 690.9)],
    3: [(69.1, 90.9), (69.1, 570.9)],
    4: [(64.8, 306.8), (64.8, 510.9)],
    5: [(69.1, 138.9), (69.1, 438.9)],
    6: [(64.8, 162.8)],
}
# drawn graphics: Q12 curve (trough/crest/dashed drop), Q18 plotted crosses and
# curve, Q21 rays, arcs and labels
GRAPHICS = [
    (8, 120, 329, 'Q12 curve first trough'),
    (8, 214, 273, 'Q12 curve first crest'),
    (8, 262, 340, 'Q12 dashed drop line'),
    (8, 166, 372, 'Q12 wavelength arrow'),
    (17, 190, 287, 'Q18 plotted cross 1'),
    (17, 336, 393, 'Q18 plotted cross 4'),
    (17, 212, 336, 'Q18 best fit curve'),
    (25, 158, 240, 'Q21 glass refracted ray'),
    (25, 141, 257, 'Q21 45 label'),
    (25, 452, 200, 'Q21 diamond reflected ray'),
    (25, 442, 195, 'Q21 28 label'),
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
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), 330:]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), 330:]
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
print('curve, crosses and ray graphics present in blue ink')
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
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2015june-solved-montage.png')
print('montage saved', sheet.size)
