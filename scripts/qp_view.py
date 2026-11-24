"""Render selected QP pages side by side for inspection."""
import sys

import fitz
from PIL import Image, ImageDraw

pdf = '/home/z/my-project/work/sources/wph01-2015-june-qp.pdf'
doc = fitz.open(pdf)
pages = [int(a) for a in sys.argv[1:]]  # 1-based printed page numbers
imgs = []
for pn in pages:
    pix = doc[pn - 1].get_pixmap(dpi=82)
    imgs.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
w, h = imgs[0].size
cols = len(imgs) if len(imgs) <= 3 else 3
rows = (len(imgs) + cols - 1) // cols
grid = Image.new('RGB', (cols * w, rows * h), 'white')
draw = ImageDraw.Draw(grid)
for k, im in enumerate(imgs):
    gx, gy = (k % cols) * w, (k // cols) * h
    grid.paste(im, (gx, gy))
    draw.rectangle((gx, gy, gx + w - 1, gy + h - 1), outline=(200, 60, 60))
    draw.text((gx + 6, gy + 4), f'page {pages[k]}', fill=(180, 30, 30))
out = '/tmp/qp_montage_' + '_'.join(str(p) for p in pages) + '.jpg'
grid.save(out, quality=76)
print(out, grid.size)
