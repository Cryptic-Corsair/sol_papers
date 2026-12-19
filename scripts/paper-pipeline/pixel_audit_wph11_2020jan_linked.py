"""Pixel audit for the fresh MS linked of WPH11 January 2020 (house style, Patrick Hand ink).

Raster checks on the saved PDF:
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the four sketch/diagram areas (Q11 axes, Q13(b) graph,
    Q17 read-off guides, Q19(a) free-body diagram)
  * blue tick strip at x 541 to 549 on every Section B answer page,
    and no blue tick strip on the blank pages 12 and 24
Writes a montage of key pages to work/jan2020linked/montage/montage_linked.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2020-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/jan2020linked/montage'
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
EXPECT_TICK_PAGES = [7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]

# ---- MCQ crosses: (0-based page, cx, cy) in PDF points ----
MCQ_CENTRES = [
    (1, 64.9, 246.8),   # Q1
    (1, 64.9, 390.8),   # Q2
    (2, 69.3, 378.9),   # Q3
    (3, 64.9, 198.8),   # Q4
    (3, 64.9, 534.8),   # Q5
    (4, 69.3, 150.8),   # Q6
    (4, 69.3, 534.9),   # Q7
    (5, 64.9, 270.8),   # Q8
    (5, 64.9, 618.8),   # Q9
    (6, 69.3, 258.8),   # Q10
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (7, 504.17, 45, 200), (7, 673.23, 45, 200), (8, 164.83, 45, 150), (8, 546.17, 45, 200),
    (9, 289.44, 45, 200), (10, 122.88, 45, 200), (12, 112.86, 45, 200), (12, 394.62, 45, 200),
    (13, 409.5, 45, 200), (13, 465.85, 45, 200), (14, 423.46, 45, 200), (15, 511.44, 45, 200),
    (16, 112.86, 45, 200), (17, 587.8, 45, 200), (17, 728.68, 45, 200), (18, 136.85, 45, 200),
    (18, 249.55, 45, 200), (19, 174.81, 45, 200), (19, 437.62, 45, 200), (20, 174.82, 45, 200),
    (20, 315.7, 45, 200), (22, 122.68, 45, 200), (22, 501.69, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(13, 616.17), (13, 644.35), (15, 539.61), (16, 253.72), (16, 691.56),
         (18, 362.23), (19, 522.14), (20, 372.04), (22, 529.68)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (389, ty - 14.0, 540, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(7, (150, 360, 420, 500)), (9, (180, 600, 420, 700)),
          (17, (220, 300, 470, 460)), (21, (270, 330, 330, 445))]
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
for pno in (11, 23):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank page %d tick strip has %d blue px'
                        % (pno + 1, n))

# ---- montage of key pages ----
shots = [0, 3, 6, 8, 12, 13, 15, 17, 20, 22]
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
print('PASS pixel audit linked - 10 crosses, %d row samples, %d tails, 4 sketches, '
      'tick strip on %d Section B pages'
      % (len(ROWS), len(TAILS), len(EXPECT_TICK_PAGES)))
