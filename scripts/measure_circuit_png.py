"""Pixel-measure the circuit diagram crop to resolve exact geometry.

Finds vertical and horizontal dark line positions in the rendered crop of
QP page 12 (clip 180,140 - 420,330 at zoom 2.5).
"""
import numpy as np
from PIL import Image

img = np.array(Image.open('/home/z/my-project/work/june2017/qp-circuit.png').convert('L'))
h, w = img.shape
dark = img < 128
print('image size', w, h)

# vertical lines: columns with long dark runs
colcount = dark.sum(axis=0)
for x in range(w):
    if colcount[x] > 40:
        ys = np.where(dark[:, x])[0]
        print('col x=%d pdfx=%.2f count=%d yspan=%d..%d pdfy=%.1f..%.1f' %
              (x, 180 + x / 2.5, colcount[x], ys.min(), ys.max(),
               140 + ys.min() / 2.5, 140 + ys.max() / 2.5))

# horizontal lines: rows with long dark runs
rowcount = dark.sum(axis=1)
for y in range(h):
    if rowcount[y] > 60:
        xs = np.where(dark[y, :])[0]
        print('row y=%d pdfy=%.2f count=%d xspan=%d..%d pdfx=%.1f..%.1f' %
              (y, 140 + y / 2.5, rowcount[y], xs.min(), xs.max(),
               180 + xs.min() / 2.5, 180 + xs.max() / 2.5))
