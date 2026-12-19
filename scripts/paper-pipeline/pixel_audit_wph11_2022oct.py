"""Pixel audit for the fresh MS linked of WPH11 October 2022 (house style).

Raster checks on the saved PDF: blue ink at all 10 crossed MCQ box
centres, above sampled dotted rows, on every tail row, and in the
two diagram areas (Q12 graph guides, Q18 force arrows),
blue tick strip at x 541 to 549 on every Section B answer page,
and no blue tick strip on the Q12 stem, blank or formulae pages
(MCQ margin notes reach into that strip, so no MCQ ticks is proven
by the QA vector check).
Writes a montage to work/wph11-2022oct/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2022-oct-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph11-2022oct/montage'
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
EXPECT_TICK_PAGES = [7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]

MCQ_CENTRES = [
    (1, 65.0, 210.9), (1, 65.0, 390.9), (1, 65.0, 570.9),
    (2, 69.5, 546.9), (3, 65.0, 186.9), (3, 65.0, 654.9),
    (4, 69.5, 426.9), (5, 65.0, 438.9), (6, 69.6, 138.9),
    (6, 69.6, 426.9),
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

ROWS = [
    (7, 266.3, 45, 200), (9, 373.63, 45, 200), (10, 199.82, 45, 200),
    (11, 507.17, 45, 200), (12, 491.47, 45, 200), (13, 625.21, 45, 200),
    (14, 484.75, 45, 200), (15, 544.48, 45, 200), (16, 310.09, 45, 200),
    (17, 784.33, 45, 200), (18, 263.54, 45, 200), (19, 596.23, 45, 200),
    (20, 625.43, 45, 200), (22, 418.42, 45, 200), (23, 672.02, 45, 200),
    (24, 347.88, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

TAILS = [(7, 493.1), (7, 695.92), (10, 496.51), (12, 519.63),
         (13, 653.37), (20, 263.53), (23, 728.36)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

SKETCH = [(9, (160, 540, 295, 720)), (21, (130, 375, 385, 445))]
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
for pno in (8, 25, 26, 27):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('stem/blank/formulae page %d tick strip has %d blue px'
                        % (pno + 1, n))

shots = [0, 1, 4, 7, 9, 12, 16, 17, 19, 21, 23, 25]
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
      'tick strip on %d Section B pages, none on stem/blank/formulae pages'
      % (len(ROWS), len(TAILS), len(SKETCH), len(EXPECT_TICK_PAGES)))
