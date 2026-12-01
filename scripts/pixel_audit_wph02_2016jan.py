"""Pixel audit + montage for wph02-2016-jan-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2016-jan-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    6: [321.48, 349.66, 377.84, 406.01, 546.52, 574.7],
    7: [164.88, 193.06, 221.23, 347.74, 375.92],
    9: [373.95, 402.13, 430.3, 458.48, 486.65, 514.83, 543.01, 571.18],
    10: [150.88, 179.06, 207.23],
    11: [182.9, 211.08, 239.25, 267.43, 295.6, 323.78, 351.96,
         576.98, 605.16, 633.33],
    12: [396.39, 424.57, 494.74, 522.92, 551.09, 579.27],
    13: [339.41, 367.59, 395.77, 423.94, 452.12, 480.29, 578.63, 606.8,
         634.98, 663.16],
    14: [216.86, 245.03, 273.21, 409.53, 437.7, 606.4, 634.57, 662.75,
         690.92, 719.1],
    15: [150.88, 179.06, 311.18, 339.36, 503.85, 532.03, 560.21, 588.38,
         616.56, 644.73, 672.91, 701.08],
    17: [150.88, 179.06, 207.23, 235.41, 263.58, 418.94, 447.11, 475.29,
         503.47, 644.15, 672.33, 700.5],
    18: [328.71, 356.89, 385.06, 577.73, 605.9, 634.08],
    19: [230.86, 259.03, 287.21, 315.39, 343.56, 371.74, 399.91],
    20: [405.83, 434.0, 462.18, 490.35],
    22: [112.9, 141.08, 169.25, 197.43, 225.61, 253.78, 281.96, 310.13,
         338.31, 366.49, 474.61, 502.79, 530.96, 559.14, 587.32, 615.49],
}
TAILS = {7: [277.57], 11: [464.63, 492.81], 14: [522.22], 15: [395.7],
         17: [559.81], 18: [469.58, 690.42], 22: [671.83]}
# MCQ answer-box centres (from the generator crosses report)
MCQ_BOXES = {
    2: [(64.8, 198.8), (64.8, 570.9), (64.8, 726.9)],
    3: [(69.1, 330.9), (69.1, 498.9)],
    4: [(64.8, 270.8), (64.8, 522.9), (64.8, 702.9)],
    5: [(69.1, 186.9), (69.1, 402.9)],
}
# drawn graphics: the Q12 curve on the printed axes (page 9) and the added
# -3.03 eV level with its label (page 13)
GRAPHICS = [
    (9, 326, 190, 'Q12 curve upper arm'),
    (9, 268, 254, 'Q12 curve lower arm'),
    (13, 298, 115, 'Q14 added level line'),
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
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), 440:]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), 440:]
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
print('curve and level graphics present in blue ink')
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
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2016jan-solved-montage.png')
print('montage saved', sheet.size)
