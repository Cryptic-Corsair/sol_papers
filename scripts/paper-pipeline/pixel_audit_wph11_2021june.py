"""Pixel audit for the fresh MS linked of WPH11 June 2021 (house style, Patrick Hand ink).

Raster checks on the saved PDF:
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the diagram area (Q18 graph gradient triangle)
  * blue tick strip at x 541 to 549 on every Section B answer page,
    and no blue tick strip on the blank pages (MCQ margin notes reach
    into that strip, so no MCQ ticks is proven by the QA vector check)
Writes a montage of key pages to work/wph11-2021june/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2021-june-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph11-2021june/montage'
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
EXPECT_TICK_PAGES = [8, 9, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23]

# ---- MCQ crosses: (0-based page, cx, cy) in PDF points ----
MCQ_CENTRES = [
    (1, 65.0, 270.9),   # Q1 D
    (1, 65.0, 486.9),   # Q2 C
    (2, 69.5, 174.9),   # Q3 C
    (2, 69.5, 390.9),   # Q4 B
    (3, 65.0, 294.9),   # Q5 D
    (3, 65.0, 462.9),   # Q6 B
    (4, 69.5, 522.9),   # Q7 B
    (5, 65.0, 522.9),   # Q8 C
    (6, 69.5, 450.9),   # Q9 D
    (7, 65.0, 378.9),   # Q10 C
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (8, 250.57, 45, 200), (8, 692.79, 45, 200), (9, 330.09, 45, 200),
    (9, 706.17, 45, 200), (11, 442.7, 45, 200), (12, 438.01, 45, 200),
    (13, 375.25, 45, 200), (13, 628.83, 45, 200), (14, 343.87, 45, 200),
    (16, 112.86, 45, 200), (16, 422.79, 45, 200), (17, 420.16, 45, 200),
    (18, 438.18, 45, 200), (19, 495.57, 45, 200), (19, 784.58, 45, 200),
    (20, 136.83, 45, 200), (20, 657.44, 45, 200), (21, 507.29, 45, 200),
    (22, 174.81, 45, 200), (22, 688.01, 45, 200), (23, 112.87, 45, 200),
    (23, 596.15, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(8, 542.11), (8, 720.96), (9, 734.32), (11, 555.39),
         (12, 466.18), (14, 372.02), (17, 645.54), (17, 673.72),
         (18, 263.53), (20, 305.87), (20, 488.74), (23, 281.91),
         (23, 624.31)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(21, (120, 185, 470, 400))]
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
for pno in (10, 15):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank page %d tick strip has %d blue px'
                        % (pno + 1, n))

# ---- montage of key pages ----
shots = [0, 1, 4, 7, 8, 13, 16, 19, 21, 23]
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
      'tick strip on %d Section B pages, none on blank pages'
      % (len(ROWS), len(TAILS), len(EXPECT_TICK_PAGES)))
