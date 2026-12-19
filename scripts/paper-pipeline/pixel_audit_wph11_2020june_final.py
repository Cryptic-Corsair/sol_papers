"""Pixel audit for the final version of WPH11 June 2020 (benchmark grade).

Raster checks on the saved PDF:
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the three sketch areas (Q16(b) graph, Q17(a)(i) flare
    path, Q19(b)(i) tangent and guides)
  * blue tick strip at x 541 to 549 on every Section B answer page,
    and no blue tick strip on the blank Section B pages
Writes a montage of key pages to work/june2020/montage/montage_final.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2020-june-solved-final.pdf'
MONT = '/home/z/my-project/work/june2020/montage'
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
EXPECT_TICK_PAGES = [6, 7, 9, 10, 11, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25]

# ---- MCQ crosses: (0-based page, cx, cy) in PDF points ----
MCQ_CENTRES = [
    (1, 64.9, 246.8),   # Q1 C
    (1, 64.9, 606.8),   # Q2 B
    (2, 69.3, 390.9),   # Q3 D
    (2, 69.3, 534.9),   # Q4 B
    (3, 64.9, 726.9),   # Q5 D
    (4, 69.3, 210.8),   # Q6 D
    (4, 69.3, 378.9),   # Q7 B
    (4, 69.3, 642.9),   # Q8 C
    (5, 64.9, 258.8),   # Q9 B
    (5, 64.9, 690.8),   # Q10 C
]
for qno, pno, cx, cy in [(q + 1, p, x, y) for q, (p, x, y) in enumerate(MCQ_CENTRES)]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (6, 198.6, 45, 200), (6, 538.1, 45, 200), (7, 451.27, 45, 200),
    (7, 756.81, 45, 200), (9, 603.72, 55, 200), (10, 443.98, 45, 200),
    (11, 328.11, 45, 200), (11, 666.22, 45, 200), (13, 435.67, 45, 200),
    (14, 287.74, 45, 200), (15, 641.96, 45, 200), (16, 112.86, 45, 200),
    (17, 320.64, 45, 200), (19, 395.34, 45, 200), (20, 178.83, 45, 200),
    (21, 372.83, 45, 200), (22, 164.83, 45, 200), (23, 365.27, 45, 200),
    (24, 506.99, 45, 200), (25, 170.45, 45, 200), (25, 616.66, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (x0, ry - 14.0, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(6, 716.93), (21, 513.69), (22, 502.91)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (389, ty - 14.0, 540, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(16, (270, 480, 390, 570)), (19, (220, 215, 470, 275)),
          (24, (160, 265, 215, 405))]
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
for pno in (8, 12, 18, 26, 27):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n:
        problems.append('blank page %d tick strip has %d blue px'
                        % (pno + 1, n))

# ---- montage of key pages ----
shots = [1, 3, 6, 10, 11, 16, 19, 20, 22, 25]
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
grid.save(os.path.join(MONT, 'montage_final.png'))

if problems:
    print('FAIL %d pixel problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS pixel audit final - 10 crosses, %d row samples, %d tails, 3 sketches, '
      'tick strip on %d Section B pages'
      % (len(ROWS), len(TAILS), len(EXPECT_TICK_PAGES)))
