"""Pixel audit for the fresh MS linked of WPH11 January 2023 (house style).

Raster checks on the saved PDF: blue ink at all 10 crossed MCQ box
centres, above sampled dotted rows, on every tail row, and in the
two diagram areas (Q13 force arrows, Q14 graph guides),
blue tick strip at x 541 to 549 on every Section B answer page,
and no blue tick strip on the blank or formulae pages
(MCQ margin notes reach into that strip, so no MCQ ticks is proven
by the QA vector check).
Writes a montage to work/wph11-2023jan/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2023-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph11-2023jan/montage'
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
EXPECT_TICK_PAGES = [8, 9, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24]

MCQ_CENTRES = [
    (1, 65.0, 234.9), (1, 65.0, 342.9), (2, 69.5, 390.9),
    (3, 65.0, 222.9), (3, 65.0, 570.9), (4, 69.5, 690.9),
    (5, 65.0, 582.9), (6, 69.5, 186.9), (6, 69.5, 438.9),
    (7, 65.0, 138.9),
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

ROWS = [
    (8, 573.12, 45, 200), (9, 444.38, 45, 200), (11, 578.87, 45, 200),
    (12, 704.63, 45, 200), (13, 292.17, 45, 200), (14, 512.97, 45, 200),
    (15, 549.68, 45, 200), (16, 615.76, 45, 200), (17, 512.75, 45, 200),
    (19, 743.17, 45, 200), (20, 542.31, 45, 200), (21, 572.7, 45, 200),
    (22, 669.01, 45, 200), (23, 693.61, 45, 200), (24, 684.46, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

TAILS = [(8, 629.45), (9, 751.31), (12, 732.79), (15, 577.83),
         (16, 643.93), (19, 771.33), (20, 570.48), (23, 749.95)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

SKETCH = [(12, (140, 190, 340, 245)), (13, (200, 460, 470, 720))]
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
for pno in (10, 18, 25, 26, 27):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank/formulae page %d tick strip has %d blue px'
                        % (pno + 1, n))

shots = [0, 1, 4, 7, 8, 12, 13, 17, 19, 22, 24, 27]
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
      'tick strip on %d Section B pages, none on blank/formulae pages'
      % (len(ROWS), len(TAILS), len(SKETCH), len(EXPECT_TICK_PAGES)))
