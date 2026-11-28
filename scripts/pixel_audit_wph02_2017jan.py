"""Pixel audit + montage for wph02-2017-jan-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2017-jan-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    6: [448.65, 476.83, 624.43, 652.61, 680.78],
    7: [174.81, 202.99, 231.16, 259.34],
    8: [436.03, 464.21, 657.05, 685.23],
    9: [112.86, 141.03, 169.21, 197.38, 225.56],
    10: [136.83, 165.01, 193.19, 221.36, 249.54],
    11: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 547.31, 575.49,
         603.66, 631.84, 660.02, 688.19],
    12: [471.13, 499.31, 527.48, 555.66, 654.17, 682.35],
    13: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89],
    15: [337.57, 365.75],
    16: [445.29, 473.47, 501.64, 529.82, 557.99, 586.17, 614.35, 642.52,
         670.7, 698.87, 727.05],
    17: [221.55, 249.72, 277.9, 306.08],
    18: [683.9, 709.24, 734.57, 759.91],
    19: [112.86, 141.03, 169.21, 197.38, 338.07, 366.24, 394.42, 422.6],
    20: [174.81, 202.99, 231.16, 259.34, 452.0, 480.18, 508.35, 536.53,
         564.71, 592.88],
    23: [126.86, 155.03, 183.21, 211.38, 239.56, 267.74, 295.91, 324.09,
         352.26, 380.44, 649.77, 677.95, 706.12, 734.3, 762.47],
    24: [150.85, 179.02, 207.2, 235.37, 263.55, 291.73],
    25: [216.81, 244.99, 273.16, 301.34, 329.52, 357.69, 385.87, 414.04],
    26: [216.81, 244.99, 273.16, 301.34, 329.52, 357.69, 484.2, 512.37,
         540.55, 568.72, 596.9, 625.08, 653.25],
}
TAILS = {6: [765.3], 7: [287.5], 8: [548.73, 769.74], 12: [766.86],
         19: [450.76], 20: [315.68], 24: [319.88], 26: [385.85]}
MCQ_BOXES = {
    2: [(64.9, 198.8), (64.9, 450.8), (64.9, 558.8)],
    3: [(69.3, 318.8), (69.3, 546.9), (69.3, 726.9)],
    4: [(64.9, 462.8), (64.9, 690.8)],
    5: [(69.3, 150.8), (69.3, 354.9)],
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
sheet.save('/home/z/my-project/work/qp-archive/wph02/wph02-2017jan-solved-montage.png')
print('montage saved', sheet.size)
