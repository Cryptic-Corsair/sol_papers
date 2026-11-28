"""Render key figure regions of the WPH02 June 2016 QP for reading checks."""
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

QP = '/home/z/my-project/work/sources/wph02-2016-june-qp.pdf'
OUT = Path('/home/z/my-project/work/pmt_views')
doc = fitz.open(QP)

# (page idx, clip, zoom, label)
specs = [
    (4, (40, 380, 560, 640), 1.5, 'p5 Q10 circuit'),
    (8, (40, 190, 560, 430), 1.5, 'p9 Q13 frequency graph'),
    (9, (40, 240, 560, 420), 1.5, 'p10 Q14a Trace 1'),
    (10, (40, 80, 560, 270), 1.5, 'p11 Q14b Traces 2 and 3'),
]

images = []
for pno, clip, zoom, label in specs:
    pix = doc[pno].get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(*clip), alpha=False)
    images.append((label, Image.frombytes('RGB', (pix.width, pix.height), pix.samples)))

W = max(i.width for _, i in images) + 16
H = sum(i.height + 20 + 6 for _, i in images) + 6
sheet = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(sheet)
y = 6
for label, img in images:
    d.text((8, y), label, fill='black')
    y += 18
    sheet.paste(img, (8, y))
    y += img.height + 6
sheet.save(OUT / 'wph02-figures-1.png')
print('sheet1', sheet.size)

specs2 = [
    (11, (55, 240, 480, 560), 1.7, 'p12 Q15a LED graph'),
    (13, (55, 80, 480, 440), 1.7, 'p14 Q16a thermistor graph'),
]
images2 = []
for pno, clip, zoom, label in specs2:
    pix = doc[pno].get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(*clip), alpha=False)
    images2.append((label, Image.frombytes('RGB', (pix.width, pix.height), pix.samples)))
W = max(i.width for _, i in images2) + 16
H = sum(i.height + 20 + 6 for _, i in images2) + 6
sheet = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(sheet)
y = 6
for label, img in images2:
    d.text((8, y), label, fill='black')
    y += 18
    sheet.paste(img, (8, y))
    y += img.height + 6
sheet.save(OUT / 'wph02-figures-2.png')
print('sheet2', sheet.size)
