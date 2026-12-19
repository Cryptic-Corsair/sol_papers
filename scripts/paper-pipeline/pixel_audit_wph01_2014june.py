"""Pixel audit for WPH01 June 2014 linked solved paper.

Blue ink at all 10 crossed MCQ box centres, above sampled dotted
rows, on tail rows, in diagram and graph-guide areas, in the margin
tick strip, and no ink in the cleaned PMT corner on any page.
Writes a montage to work/wph01-2014june/montage_linked.png.
"""
import os
import sys

import fitz
import numpy as np
from PIL import Image

PDF = '/home/z/my-project/download/wph01-2014-june-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph01-2014june'
os.makedirs(MONT, exist_ok=True)
doc = fitz.open(PDF)

DPI = 120
Z = DPI / 72.0
_masks = {}


def blue_mask(pno):
    if pno not in _masks:
        pix = doc[pno].get_pixmap(dpi=DPI)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
            pix.height, pix.width, pix.n)
        r = arr[:, :, 0].astype(int)
        g = arr[:, :, 1].astype(int)
        b = arr[:, :, 2].astype(int)
        _masks[pno] = ((b - r > 60) & (b - g > 40) & (b > 90), arr)
    return _masks[pno]


def has_blue_in(mask, rect, pad=2.0):
    x0, y0, x1, y1 = [int(v * Z) for v in
                      (rect[0] - pad, rect[1] - pad,
                       rect[2] + pad, rect[3] + pad)]
    x0, y0 = max(0, x0), max(0, y0)
    sub = mask[max(0, y0):y1, max(0, x0):x1]
    return int(sub.sum())


problems = []

# crossed box centres: box top plus MCQ_CENTRE_OFF 4.4
MCQ_CENTRES = [
    (1, 64.9, 354.8), (2, 69.2, 306.9), (3, 64.9, 330.8),
    (3, 64.9, 570.9), (4, 69.2, 330.9), (4, 69.2, 642.9),
    (5, 64.9, 114.8), (6, 69.2, 462.9), (6, 69.2, 678.9),
    (7, 468.1, 462.9),
]
for qno, (pno, cx, cy) in enumerate(MCQ_CENTRES, start=1):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross page %d only %d blue px'
                        % (qno, pno + 1, n))

ROWS = [
    (9, 645.86), (10, 738.99), (11, 637.54), (12, 366.13),
    (13, 553.76), (14, 588.73), (15, 699.51), (16, 641.65),
    (17, 718.01), (18, 638.94), (19, 637.36), (20, 636.46),
    (21, 601.41), (22, 291.76), (24, 751.44), (25, 564.23),
]
for pno, ry in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (45, ry - 14.0, 245, ry - 0.5))
    if n < 40:
        problems.append('page %d row %.2f only %d blue px'
                        % (pno + 1, ry, n))

TAILS = [(12, 225.61), (14, 616.89), (18, 305.92), (21, 629.57),
         (24, 779.19), (25, 592.39)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (430, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail %.2f only %d blue px'
                        % (pno + 1, ty, n))

SKETCH = [
    (16, (230, 275, 355, 395), 'Q15b straight line graph'),
    (19, (200, 340, 360, 440), 'Q17a beam labels'),
    (21, (85, 225, 190, 405), 'Q17c gradient guides'),
    (23, (150, 540, 365, 750), 'Q18aiv gradient guides'),
    (24, (230, 105, 330, 230), 'Q18a force arrows'),
]
for pno, rect, tag in SKETCH:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, rect)
    if n < 40:
        problems.append('%s page %d only %d blue px'
                        % (tag, pno + 1, n))

# tick strip: blue pixels in right margin on Section B ink pages
for pno in [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22,
            24, 25]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n < 10:
        problems.append('page %d tick strip only %d blue px'
                        % (pno + 1, n))

# cleaned PMT corner: no dark pixels in stamp bbox on any page
for pno in range(28):
    pix = doc[pno].get_pixmap(dpi=DPI,
                              clip=fitz.Rect(568, 1, 594, 17))
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
        pix.height, pix.width, pix.n)
    dark = int((arr[:, :, :3].astype(int).sum(axis=2) < 600).sum())
    if dark:
        problems.append('page %d PMT corner has %d dark px'
                        % (pno + 1, dark))

shots = list(range(28))
tiles = []
for pno in shots:
    pix = doc[pno].get_pixmap(dpi=42)
    tiles.append(Image.frombytes('RGB', (pix.width, pix.height),
                                 pix.samples))
w, h = tiles[0].size
cols, rows = 7, 4
grid = Image.new('RGB', (cols * w, rows * h), 'white')
for k, img in enumerate(tiles):
    grid.paste(img, ((k % cols) * w, (k // cols) * h))
grid.save(os.path.join(MONT, 'montage_linked.png'))

if problems:
    print('FAIL %d pixel problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS pixel audit - 10 crosses, %d rows, tails, %d diagrams, '
      'tick strip, PMT corner clean on 28 pages'
      % (len(ROWS), len(SKETCH)))
