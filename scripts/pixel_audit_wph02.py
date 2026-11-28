"""Pixel audit + montage for wph02-2016-june-solved.pdf."""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph02-2016-june-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

SAMPLE_ROWS = {
    5: [661.96, 690.13],
    6: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91],
    7: [453.51, 478.85, 504.19, 529.52, 554.86, 580.2, 605.54, 630.88],
    8: [408.79, 436.97, 465.14, 493.32, 521.49, 549.67, 577.85, 606.02],
    10: [395.98, 421.31, 446.65, 471.99, 497.33, 522.67, 548.0, 573.34, 598.68, 624.02],
    11: [610.5, 638.67],
    12: [110.02, 136.77, 163.53, 511.56, 538.32, 565.07, 591.82, 618.58, 645.33, 672.09],
    13: [552.39, 580.57, 608.74, 636.92, 665.09, 693.27],
    14: [111.15, 137.63, 164.1, 190.57, 217.04, 243.51, 269.99, 620.01, 646.48, 672.95, 699.42],
    15: [126.86, 155.03, 183.21],
    16: [508.32, 536.5, 564.68],
    17: [202.81, 230.99, 259.16, 489.98, 518.16, 546.33, 574.51],
    18: [174.81, 202.99, 231.16, 259.34, 287.52],
    19: [164.83, 193.01, 221.19, 604.47, 632.64, 660.82],
    20: [150.83, 179.01, 207.19, 452.18, 480.35, 508.53, 536.7],
    21: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89, 348.07, 376.24, 404.42],
}
TAILS = {9: [532.53], 11: [751.36], 14: [778.84], 17: [371.85, 687.19], 20: [348.05]}

gaps = []
for pno, rows in SAMPLE_ROWS.items():
    pix = doc[pno].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    dark = ((r + g + b) / 3.0 < 130) & (~blue)
    for ry in rows:
        band = blue[int((ry - 16) / PT):int((ry - 0.5) / PT), :]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno + 1, ry, 'NO INK'))
            continue
        ink_bottom = ys.max() + int((ry - 16) / PT)
        dot_band = dark[int((ry - 3.0) / PT):int((ry + 1.5) / PT), :]
        dys = np.where(dot_band.sum(axis=1) > 30)[0]
        if len(dys) == 0:
            continue
        dot_top = dys.min() + int((ry - 3.0) / PT)
        gaps.append((pno + 1, ry, round((dot_top - ink_bottom) * PT, 2)))
for pno, tys in TAILS.items():
    pix = doc[pno].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    dark = ((r + g + b) / 3.0 < 130) & (~blue)
    for ty in tys:
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), :]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno + 1, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), :]
        dys = np.where(dot_band.sum(axis=1) > 30)[0]
        if len(dys) == 0:
            continue
        dot_top = dys.min() + int((ty - 3.0) / PT)
        gaps.append((pno + 1, ty, round((dot_top - ink_bottom) * PT, 2)))

vals = [v for _, _, v in gaps if isinstance(v, float)]
bad = [gp for gp in gaps if not isinstance(gp[2], float)]
print('sampled rows:', len(gaps), '| numeric gaps:', len(vals), '| problems:', bad)
if vals:
    print('gap summary: min %.2f  median %.2f  max %.2f' % (min(vals), sorted(vals)[len(vals) // 2], max(vals)))
    assert max(vals) <= 3.0, 'some text floats too high'
    assert min(vals) >= -1.5, 'some text crosses into the dots'
assert not bad, 'rows with no ink found'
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
sheet.save('/home/z/my-project/work/pmt_views/wph02-solved-montage.png')
print('montage saved', sheet.size)
