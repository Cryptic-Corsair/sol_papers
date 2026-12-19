"""Pixel audit for the fresh MS linked of WPH11 January 2021 (house style, Patrick Hand ink).

Raster checks on the saved PDF:
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the diagram areas (Q11 plank forces, Q16 graph guides,
    Q18 bead forces)
  * blue tick strip at x 541 to 549 on every Section B answer page,
    and no blue tick strip on the blank pages (MCQ margin notes reach
    into that strip, so no MCQ ticks is proven by the QA vector check)
Writes a montage of key pages to work/wph11-2021jan/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2021-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph11-2021jan/montage'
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
EXPECT_TICK_PAGES = [7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 21, 22]

# ---- MCQ crosses: (0-based page, cx, cy) in PDF points ----
MCQ_CENTRES = [
    (1, 65.0, 330.9),   # Q1 C
    (1, 65.0, 570.9),   # Q2 C
    (2, 69.5, 510.9),   # Q3 D
    (3, 65.0, 198.9),   # Q4 B
    (3, 65.0, 414.9),   # Q5 C
    (3, 65.0, 582.9),   # Q6 A
    (4, 69.5, 426.9),   # Q7 C
    (5, 65.0, 138.9),   # Q8 C
    (5, 65.0, 270.9),   # Q9 B
    (5, 65.0, 558.9),   # Q10 C
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (7, 446.49, 45, 200), (7, 559.19, 45, 200), (8, 387.42, 45, 200),
    (8, 714.99, 45, 200), (9, 276.68, 45, 200), (10, 315.02, 45, 200),
    (11, 523.02, 45, 200), (12, 301.5, 45, 200), (12, 711.19, 45, 200),
    (14, 126.86, 45, 200), (15, 160.81, 45, 200), (16, 112.86, 45, 200),
    (17, 275.33, 45, 200), (17, 675.38, 45, 200), (19, 515.43, 45, 200),
    (20, 136.85, 45, 200), (21, 409.45, 45, 200), (22, 243.34, 45, 200),
    (22, 496.92, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(7, 587.36), (8, 743.15), (12, 211.38), (16, 253.72),
         (16, 512.89), (17, 703.54), (20, 474.92), (20, 503.1)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(7, (170, 235, 340, 325)), (15, (150, 250, 230, 610)),
          (21, (245, 225, 345, 290))]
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
for pno in (13, 18):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank page %d tick strip has %d blue px'
                        % (pno + 1, n))

# ---- montage of key pages ----
shots = [0, 1, 5, 7, 11, 14, 15, 17, 20, 22]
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
print('PASS pixel audit linked - 10 crosses, %d row samples, %d tails, 3 sketches, '
      'tick strip on %d Section B pages, none on blank pages'
      % (len(ROWS), len(TAILS), len(EXPECT_TICK_PAGES)))
