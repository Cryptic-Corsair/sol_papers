"""Render the top band of every page of a PDF and stack them vertically
into one tall image so a single Read shows all page tops at once."""
import sys
import fitz
from PIL import Image, ImageDraw

PATH = sys.argv[1]
OUT = sys.argv[2]
Y = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
ZOOM = 3.0

doc = fitz.open(PATH)
strips = []
for pg in doc:
    r = pg.rect
    clip = fitz.Rect(0, 0, r.width, Y)
    pix = pg.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    strips.append((pg.number + 1, img))

w = max(im.width for _, im in strips) + 40
h = sum(im.height + 26 for _, im in strips)
canvas = Image.new('RGB', (w, h), 'white')
d = ImageDraw.Draw(canvas)
y = 0
for n, im in strips:
    d.text((4, y + 6), 'p%d' % n, fill='red')
    canvas.paste(im, (36, y))
    d.rectangle([36, y, 36 + im.width, y + im.height], outline='red')
    y += im.height + 26
canvas.save(OUT)
print('saved', OUT, canvas.size)
