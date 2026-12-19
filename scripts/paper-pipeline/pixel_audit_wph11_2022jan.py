"""Pixel audit for the fresh MS linked of WPH11 January 2022 (house style, Patrick Hand ink).

Raster checks on the saved PDF:
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the diagram area (Q16 graph)
  * blue tick strip at x 541 to 549 on every Section B answer page,
    and no blue tick strip on the blank or formulae pages (MCQ margin
    notes reach into that strip, so no MCQ ticks is proven by the QA
    vector check)
Writes a montage of key pages to work/wph11-2022jan/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2022-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph11-2022jan/montage'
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
EXPECT_TICK_PAGES = [7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22]

# ---- MCQ crosses: (0-based page, cx, cy) in PDF points ----
MCQ_CENTRES = [
    (1, 65.0, 450.9), (1, 65.0, 738.9), (2, 69.5, 570.9),
    (3, 65.0, 510.9), (4, 69.5, 210.9), (4, 69.5, 570.9),
    (5, 65.0, 378.9), (5, 65.0, 558.9), (6, 69.5, 318.9),
    (6, 69.5, 486.9),
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (7, 343.01, 45, 200), (8, 348.09, 45, 200), (9, 537.26, 45, 200),
    (10, 546.68, 45, 200), (11, 755.66, 45, 200), (12, 671.94, 45, 200),
    (13, 379.8, 45, 200), (15, 733.26, 45, 200), (16, 305.74, 45, 200),
    (17, 708.65, 45, 200), (18, 169.21, 45, 200), (19, 689.03, 45, 200),
    (20, 348.07, 45, 200), (21, 373.11, 45, 200), (22, 569.25, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(8, 376.24), (10, 574.85), (12, 469.07), (12, 728.28),
         (17, 736.81), (18, 225.55), (19, 538.33), (19, 745.37),
         (21, 401.28), (21, 429.46)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(18, (200, 340, 400, 450))]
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
for pno in (14, 23, 24, 25, 26, 27):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank/formulae page %d tick strip has %d blue px'
                        % (pno + 1, n))

# ---- montage of key pages ----
shots = [0, 1, 4, 7, 10, 13, 15, 18, 19, 22]
tiles = []
for pno in shots:
    pix = doc[pno].get_pixmap(dpi=42)
    img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    tiles.append(img)
w, h = tiles[0].size
cols = 5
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
print('PASS pixel audit linked - 10 crosses, %d row samples, %d tails, 1 sketch, '
      'tick strip on %d Section B pages, none on blank/formulae pages'
      % (len(ROWS), len(TAILS), len(EXPECT_TICK_PAGES)))
