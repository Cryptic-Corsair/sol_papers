"""Pixel audit for WPH01 January 2014 linked solved paper.

Blue ink at all 10 crossed MCQ box centres, above sampled dotted
rows, on tail rows, in diagram areas, in the margin tick strip,
and no ink in the cleaned PMT corner on any page.  Writes a montage
to work/wph01-2014jan/montage_linked.png.
"""
import os
import sys

import fitz
import numpy as np
from PIL import Image

PDF = '/home/z/my-project/download/wph01-2014-jan-solved-linked.pdf'
MONT = '/home/z/my-project/work/wph01-2014jan'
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
    (1, 64.9, 270.8), (1, 64.9, 594.9), (2, 69.2, 426.8),
    (3, 64.9, 150.8), (4, 69.2, 438.9), (4, 69.2, 618.9),
    (5, 64.9, 186.8), (5, 64.9, 666.9), (6, 472.4, 270.9),
    (7, 64.9, 390.8),
]
for qno, (pno, cx, cy) in enumerate(MCQ_CENTRES, start=1):
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (cx - 4, cy - 4, cx + 4, cy + 4), pad=0)
    if n < 6:
        problems.append('Q%d cross page %d only %d blue px'
                        % (qno, pno + 1, n))

ROWS = [
    (8, 584.53), (9, 752.64), (10, 600.12), (11, 376.28),
    (12, 672.74), (13, 239.6), (15, 494.4), (18, 460.79),
    (20, 725.72), (21, 277.58), (22, 779.52), (23, 398.27),
    (24, 601.89),
]
for pno, ry in ROWS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (45, ry - 14.0, 245, ry - 0.5))
    if n < 40:
        problems.append('page %d row %.2f only %d blue px'
                        % (pno + 1, ry, n))

TAILS = [(12, 729.07), (15, 607.09), (23, 239.59)]
for pno, ty in TAILS:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (445, ty - 14.0, 545, ty + 1.0))
    if n < 25:
        problems.append('page %d tail %.2f only %d blue px'
                        % (pno + 1, ty, n))
mask, _ = blue_mask(23)
if has_blue_in(mask, (160, 764, 420, 780)) < 40:
    problems.append('Q18b resultant tail missing blue ink')

SKETCH = [
    (12, (110, 125, 485, 175), 'Q14 trajectory'),
    (14, (230, 605, 365, 765), 'Q15a force arrows'),
    (16, (200, 165, 525, 395), 'Q15c streamlines'),
    (19, (210, 530, 400, 590), 'Q17 gradient guides'),
    (20, (190, 490, 450, 612), 'Q17 sketch'),
    (22, (170, 380, 390, 510), 'Q18a labels'),
    (23, (180, 540, 450, 645), 'Q18b vectors'),
]
for pno, rect, tag in SKETCH:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, rect)
    if n < 60:
        problems.append('%s page %d only %d blue px'
                        % (tag, pno + 1, n))

# tick strip: blue pixels in right margin on section B pages
for pno in [p for p in range(8, 26) if p != 19]:
    mask, _ = blue_mask(pno)
    n = has_blue_in(mask, (541, 60, 549, 790), pad=0)
    if n < 10:
        problems.append('page %d tick strip only %d blue px'
                        % (pno + 1, n))

# cleaned PMT corner: no dark pixels in stamp bbox on any page
for pno in range(27):
    pix = doc[pno].get_pixmap(dpi=DPI,
                              clip=fitz.Rect(568, 1, 594, 17))
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
        pix.height, pix.width, pix.n)
    dark = int((arr[:, :, :3].astype(int).sum(axis=2) < 600).sum())
    if dark:
        problems.append('page %d PMT corner has %d dark px'
                        % (pno + 1, dark))

shots = list(range(27))
tiles = []
for pno in shots:
    pix = doc[pno].get_pixmap(dpi=42)
    tiles.append(Image.frombytes('RGB', (pix.width, pix.height),
                                 pix.samples))
w, h = tiles[0].size
cols, rows = 9, 3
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
      'tick strip, PMT corner clean on 27 pages'
      % (len(ROWS), len(SKETCH)))
