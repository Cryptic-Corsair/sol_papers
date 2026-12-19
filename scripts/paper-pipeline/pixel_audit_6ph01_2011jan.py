"""Pixel audit for the fresh MS linked of 6PH01 January 2011 (house style).

Raster checks on the saved PDF: blue ink at all 10 crossed MCQ box
centres, above sampled dotted rows, on every tail row, and in the
two diagram areas (Q14 cable, Q15 flow, Q16 sledge, Q18 graph and centre of gravity),
blue tick strip at x 541 to 549 on every Section B answer page,
and no blue tick strip on the cover, blank or formulae pages
(MCQ margin notes reach into that strip, so no MCQ ticks is proven
by the QA vector check).
Writes a montage to work/6ph01-2011jan/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/6ph01-2011-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/6ph01-2011jan/montage'
os.makedirs(MONT, exist_ok=True)
doc = fitz.open(PDF)

DPI = 120
Z = DPI / 72.0
_masks = {}

def blue_mask(pno):
    if pno not in _masks:
        pix = doc[pno].get_pixmap(dpi=DPI)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        r = arr[:, :, 0].astype(int)
        g = arr[:, :, 1].astype(int)
        b = arr[:, :, 2].astype(int)
        _masks[pno] = ((b - r > 60) & (b - g > 40) & (b > 90), arr)
    return _masks[pno]

def has_blue_in(mask, rect, pad=2.0):
    x0, y0, x1, y1 = [int(v * Z) for v in (rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad)]
    x0, y0 = max(0, x0), max(0, y0)
    sub = mask[max(0, y0):y1, max(0, x0):x1]
    return int(sub.sum())

problems = []
EXPECT_TICK_PAGES = [5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]

MCQ_CENTRES = [
    (1, 64.8, 283.3), (1, 64.8, 547.4), (2, 69.1, 91.4),
    (2, 69.1, 331.4), (2, 69.1, 535.4), (3, 64.8, 175.3),
    (3, 64.8, 355.3), (3, 64.8, 547.4), (4, 69.1, 151.4),
    (4, 69.1, 307.4),
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

ROWS = [
    (5, 456.58, 45, 200), (6, 381.0, 45, 200), (7, 550.46, 45, 200),
    (9, 554.39, 45, 200), (10, 484.05, 45, 200), (11, 389.74, 45, 200),
    (12, 320.43, 45, 200), (13, 720.37, 45, 200), (14, 485.28, 45, 200),
    (15, 753.15, 45, 200), (16, 494.91, 45, 200), (17, 678.74, 45, 200),
    (18, 700.95, 45, 200), (19, 662.76, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

TAILS = [(13, 776.71), (14, 334.6), (14, 541.62), (15, 780.15),
         (16, 235.91), (18, 296.45)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (395, ty - 14.0, 500, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

SKETCH = [(10, (160, 105, 380, 220)), (11, (140, 140, 420, 260)),
          (11, (140, 520, 400, 730)), (13, (230, 230, 420, 380)),
          (17, (80, 130, 550, 240)), (18, (240, 470, 420, 530))]
for pno, rect in SKETCH:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, rect)
    if n < 60:
        problems.append('sketch area on page %d %s has only %d blue px' % (pno + 1, rect, n))

# ---- tick strip: blue pixels in right margin on Section B pages ----
for pno in sorted(EXPECT_TICK_PAGES):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n < 10:
        problems.append('page %d tick strip only %d blue px'
                        % (pno + 1, n))
for pno in (0, 8, 20, 21, 22, 23):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('cover/blank/formulae page %d tick strip has %d blue px'
                        % (pno + 1, n))

shots = [0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 23]
tiles = []
for pno in shots:
    pix = doc[pno].get_pixmap(dpi=42)
    img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    tiles.append(img)
w, h = tiles[0].size
cols = 6
rows = (len(tiles) + cols - 1) // cols
grid = Image.new('RGB', (cols * w, rows * h), 'white')
for k, img in enumerate(tiles):
    r, c = divmod(k, cols)
    grid.paste(img, (c * w, r * h))
grid.save(os.path.join(MONT, 'montage_linked.png'))

if problems:
    print('FAIL %d pixel problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS pixel audit linked - 10 crosses, %d row samples, %d tails, %d sketches, '
      'tick strip on %d Section B pages, none on cover/blank/formulae pages'
      % (len(ROWS), len(TAILS), len(SKETCH), len(EXPECT_TICK_PAGES)))
