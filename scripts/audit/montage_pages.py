"""Montage explicit page ranges of a PDF into grid images.

Usage: python3 montage_pages.py <pdf> <out.jpg> <p1> <p2> ... (1-based)
"""
import sys

import fitz
from PIL import Image, ImageDraw

pdf, out = sys.argv[1], sys.argv[2]
pages = [int(v) for v in sys.argv[3:]]
doc = fitz.open(pdf)
imgs = []
for pn in pages:
    pix = doc[pn - 1].get_pixmap(dpi=62)
    imgs.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
w, h = imgs[0].size
cols = 3
rows = (len(imgs) + cols - 1) // cols
grid = Image.new('RGB', (cols * w, rows * h), 'white')
draw = ImageDraw.Draw(grid)
for k, im in enumerate(imgs):
    gx, gy = (k % cols) * w, (k // cols) * h
    grid.paste(im, (gx, gy))
    draw.rectangle((gx, gy, gx + w - 1, gy + h - 1), outline=(200, 60, 60))
    draw.text((gx + 4, gy + 2), f'p{pages[k]}', fill=(180, 30, 30))
grid.save(out, quality=74)
print('montage pages:', pages, grid.size)
