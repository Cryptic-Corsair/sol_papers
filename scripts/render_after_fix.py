"""Post-fix contact sheet: top-right corner of page 1 and page 2 for the 9 fixed files."""
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

PAPERS = Path("/home/z/my-project/public/papers")
OUT = Path("/home/z/my-project/work/pmt_views")

TARGETS = [
    "wph01-2014-june-solved.pdf",
    "wph01-2015-jan-solved.pdf",
    "wph01-2015-june-solved.pdf",
    "wph01-2016-jan-solved.pdf",
    "wph01-2018-jan-solved.pdf",
    "wph01-2018-june-solved.pdf",
    "wph11-2020-jan-solved.pdf",
    "wph11-2023-oct-solved.pdf",
    "wph12-2020-jan-solved.pdf",
]

mat = fitz.Matrix(3.0, 3.0)
rows = []
for name in TARGETS:
    doc = fitz.open(PAPERS / name)
    for pno in (0, 1):
        pix = doc[pno].get_pixmap(matrix=mat, clip=fitz.Rect(450, 0, 595, 40), alpha=False)
        rows.append((f"{name.replace('-solved.pdf','')} p{pno+1}", Image.frombytes("RGB", (pix.width, pix.height), pix.samples)))
    doc.close()

label_h, pad = 16, 4
W = max(r[1].width for r in rows) + 16
H = sum(r[1].height + label_h + pad for r in rows) + pad
sheet = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(sheet)
y = pad
for name, img in rows:
    draw.text((8, y + 1), name, fill="black")
    y += label_h
    sheet.paste(img, (8, y))
    y += img.height + pad
sheet.save(OUT / "after-fix-sheet.png")
print("saved", sheet.size)
