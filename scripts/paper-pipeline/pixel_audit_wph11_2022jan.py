"""Pixel audit + montage for wph11-2022-jan-solved.pdf.

Checks, at 300 dpi: every written dotted row carries blue ink that sits on
the dots, every tail value sits after its '=', all ten MCQ crosses are
present at the MS answer boxes, and every drawn graphic (13a component
arrow, 14 force arrows, 16d sketch, 18a component triangle) exists.
"""
import io

import fitz
import numpy as np
from PIL import Image, ImageDraw

OUT = '/home/z/my-project/download/wph11-2022-jan-solved.pdf'
doc = fitz.open(OUT)
PT = 72.0 / 300.0

# dotted-row origins that carry ink (from the generator's row plan)
SAMPLE_ROWS = {
    8: [343.01, 371.19, 531.68, 559.86],
    9: [150.86, 179.03, 207.21, 235.38, 263.56, 291.74, 319.91, 348.09],
    10: [452.73, 480.91, 509.09],
    11: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69, 343.87,
         462.15, 490.33, 518.51],
    12: [614.78, 642.96, 671.14, 699.31, 727.49],
    13: [300.03, 328.2, 356.38, 384.56, 412.73,
         559.24, 587.42, 615.59, 643.77, 671.94, 700.12],
    14: [379.8, 407.98, 436.15, 464.33, 492.51, 520.68, 548.86, 577.03,
         605.21],
    16: [361.36, 389.54, 417.71, 536.03, 564.21, 592.38, 620.56, 648.74,
         676.91, 705.09],
    17: [164.86, 193.03, 221.21, 249.38, 277.56, 305.74],
    18: [473.45, 501.63, 624.12, 652.3, 680.47, 708.65],
    19: [112.86, 141.03, 169.21, 197.38],
    20: [160.81, 188.99, 369.29, 397.46, 425.64, 453.82, 481.99,
         604.5, 632.68, 660.85, 689.03],
    21: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71],
    22: [344.94, 373.11],
    23: [136.83, 165.01, 193.19, 221.36, 249.54, 277.71, 305.89,
         456.54, 484.72, 512.9, 541.07, 569.25],
}
TAILS = {9: [376.24], 11: [574.85], 13: [469.07, 728.28], 18: [736.81],
         19: [225.55], 20: [538.33, 745.37], 22: [401.28, 429.46]}
# (page, box_x0, box_y0) of the option box the MS answers, i.e. the cross centre
MCQ_BOXES = {
    2: [(60.6 + 3.4, 446.5 + 3.4), (60.6 + 3.4, 734.5 + 3.4)],
    3: [(65.1 + 3.4, 566.5 + 3.4)],
    4: [(60.6 + 3.4, 506.5 + 3.4)],
    5: [(65.1 + 3.4, 206.5 + 3.4), (65.1 + 3.4, 566.5 + 3.4)],
    6: [(60.6 + 3.4, 374.5 + 3.4), (60.6 + 3.4, 554.5 + 3.4)],
    7: [(65.1 + 3.4, 314.5 + 3.4), (65.1 + 3.4, 482.5 + 3.4)],
}
# hand-drawn answer graphics (page, x, y, label)
GRAPHICS = [
    (12, 335, 424, 'T cos 76 component arrow'),
    (14, 225, 247, 'R force arrow'),
    (14, 240, 250, 'W force arrow'),
    (19, 360, 372, '16d sketch flat section'),
    (19, 315, 445, '16d L-5 tick'),
    (22, 350, 152, '18a vx arrow'),
    (22, 380, 138, '18a vy arrow'),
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
        band = blue[int((ty - 16) / PT):int((ty - 0.2) / PT), int(280 / PT):]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            gaps.append((pno, ty, 'NO INK TAIL'))
            continue
        ink_bottom = ys.max() + int((ty - 16) / PT)
        dot_band = dark[int((ty - 3.0) / PT):int((ty + 1.5) / PT), int(280 / PT):]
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
n_cross = 0
for pno, centres in MCQ_BOXES.items():
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    for cx, cy in centres:
        box = blue[int((cy - 6) / PT):int((cy + 6) / PT), int((cx - 6) / PT):int((cx + 6) / PT)]
        assert box.sum() > 30, 'cross missing near (%.1f, %.1f) on p%d' % (cx, cy, pno)
        n_cross += 1
print('all %d MCQ crosses present in blue ink' % n_cross)

# ---- drawn answer graphics present ----
for pno, gx, gy, label in GRAPHICS:
    pix = doc[pno - 1].get_pixmap(dpi=300)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = (b - r > 40) & (b - g > 25)
    box = blue[int((gy - 9) / PT):int((gy + 9) / PT), int((gx - 9) / PT):int((gx + 9) / PT)]
    assert box.sum() > 25, 'graphic %s missing near (%.1f, %.1f) on p%d' % (label, gx, gy, pno)
print('all %d drawn answer graphics present' % len(GRAPHICS))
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
    cx = pad + (i % cols) * (w + pad)
    cy = pad + (i // cols) * (h + 18 + pad)
    sheet.paste(img, (cx, cy))
    d.text((cx + 4, cy + h + 2), 'page %d' % (i + 1), fill='#333333')
sheet.save('/tmp/shots/wph11-2022jan-montage.png')
print('montage written to /tmp/shots/wph11-2022jan-montage.png')
