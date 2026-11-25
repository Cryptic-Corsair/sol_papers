"""Render the busiest ink pages of a solved paper into one montage image.

Usage: python3 scripts/render_montage.py <pdf> <out.jpg> [n_pages]
Pages are ranked by ink span count so the answer-dense pages are checked.
"""
import sys

import fitz
from PIL import Image

pdf, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
doc = fitz.open(pdf)
counts = []
for pno, page in enumerate(doc, 1):
    c = 0
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'wk' in s['font'].lower() or 'wenkai' in s['font'].lower():
                    c += 1
    counts.append((c, pno))
counts.sort(reverse=True)
pages = sorted(p for _, p in counts[:n])
imgs = []
for pn in pages:
    pix = doc[pn - 1].get_pixmap(dpi=60)
    imgs.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
w, h = imgs[0].size
cols = 3
rows = (len(imgs) + cols - 1) // cols
grid = Image.new('RGB', (cols * w, rows * h), 'white')
from PIL import ImageDraw
draw = ImageDraw.Draw(grid)
for k, im in enumerate(imgs):
    gx, gy = (k % cols) * w, (k // cols) * h
    grid.paste(im, (gx, gy))
    draw.rectangle((gx, gy, gx + w - 1, gy + h - 1), outline=(200, 60, 60))
    draw.text((gx + 4, gy + 2), f'p{pages[k]}', fill=(180, 30, 30))
grid.save(out, quality=72)
print('montage pages:', pages)
