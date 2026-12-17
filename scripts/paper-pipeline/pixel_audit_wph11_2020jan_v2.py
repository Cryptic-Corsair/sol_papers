"""Pixel audit for the rebuilt WPH11 January 2020 solved paper (v2 style).

Raster checks on the saved PDF (page masks rendered once and cached):
  * blue ink at the centre of all 10 crossed MCQ boxes
  * blue ink just above a sample of printed dotted rows
  * blue ink on every printed tail row
  * blue ink in the four sketch/diagram areas (Q11 axes, Q13(b) graph,
    Q17 read-off guides, Q19(a) free-body diagram)
  * dark text and blue chips on both annex pages
Writes a montage of key pages to work/jan2020/montage/montage_v2.png.
"""
import fitz
import numpy as np
import sys
import os
from PIL import Image

PDF = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
MONT = '/home/z/my-project/work/jan2020/montage'
os.makedirs(MONT, exist_ok=True)
doc = fitz.open(PDF)

DPI = 120
Z = DPI / 72.0
_masks = {}

def saved(pno):
    return pno if pno < 7 else pno + 2

def blue_mask(pno_saved):
    if pno_saved not in _masks:
        pix = doc[pno_saved].get_pixmap(dpi=DPI)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        r = arr[:, :, 0].astype(int)
        g = arr[:, :, 1].astype(int)
        b = arr[:, :, 2].astype(int)
        _masks[pno_saved] = ((b - r > 60) & (b - g > 40) & (b > 90), arr)
    return _masks[pno_saved]

def has_blue_in(mask, rect, pad=2.0):
    x0, y0, x1, y1 = [int(v * Z) for v in (rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad)]
    x0, y0 = max(0, x0), max(0, y0)
    sub = mask[max(0, y0):y1, max(0, x0):x1]
    return int(sub.sum())

problems = []

# ---- MCQ crosses: (orig 0-based page, cx, cy) in PDF points ----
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
    mask, _ = blue_mask(saved(pno))
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross at page %d (%.1f, %.1f) has only %d blue px' % (qno, pno + 1, cx, cy, n))

# ---- ink rows sample ----
ROWS = [
    (7, 504.17, 45, 200), (8, 164.83, 45, 150), (9, 289.44, 45, 200),
    (10, 122.88, 45, 200), (12, 112.86, 45, 200), (13, 409.5, 45, 200),
    (14, 423.46, 45, 200), (16, 112.86, 45, 200), (17, 587.8, 45, 200),
    (18, 136.85, 45, 200), (19, 174.81, 45, 200), (20, 174.82, 45, 200),
    (22, 122.68, 45, 200),
]
for pno, ry, x0, wdt in ROWS:
    mask, _ = blue_mask(saved(pno))
    n = has_blue_in(mask, (x0, ry - 13.5, x0 + wdt, ry - 0.5))
    if n < 40:
        problems.append('page %d row y=%.2f shows only %d blue px above the dots'
                        % (pno + 1, ry, n))

# ---- tails ----
TAILS = [(13, 616.17), (13, 644.35), (15, 539.61), (16, 253.72), (16, 691.56),
         (18, 362.23), (19, 522.14), (20, 372.04), (22, 529.68)]
for pno, ty in TAILS:
    mask, _ = blue_mask(saved(pno))
    n = has_blue_in(mask, (389, ty - 13.0, 540, ty + 1.0))
    if n < 25:
        problems.append('page %d tail y=%.2f has only %d blue px' % (pno + 1, ty, n))

# ---- sketches ----
SKETCH = [(7, (150, 360, 420, 500)), (9, (180, 600, 420, 700)),
          (17, (220, 300, 470, 460)), (21, (270, 330, 330, 445))]
for pno, rect in SKETCH:
    mask, _ = blue_mask(saved(pno))
    n = has_blue_in(mask, rect)
    if n < 60:
        problems.append('sketch area on page %d %s has only %d blue px' % (pno + 1, rect, n))

# ---- annex pages have real content ----
for saved_pno in (7, 8):
    _, arr = blue_mask(saved_pno)
    dark = int((arr.max(axis=2) < 120).sum())
    blueish = int(((arr[:, :, 2].astype(int) - arr[:, :, 0].astype(int) > 60)).sum())
    if dark < 2000:
        problems.append('annex page %d too sparse (%d dark px)' % (saved_pno + 1, dark))
    if blueish < 300:
        problems.append('annex page %d missing blue chips (%d blue px)' % (saved_pno + 1, blueish))

# ---- montage of key pages ----
shots = [0, 1, 4, 7, 8, 9, 15, 19, 21, 25]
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
grid.save(os.path.join(MONT, 'montage_v2.png'))

if problems:
    print('FAIL %d pixel problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS pixel audit - 10 crosses, %d rows, %d tails, 4 sketches, 2 annex pages'
      % (len(ROWS), len(TAILS)))
