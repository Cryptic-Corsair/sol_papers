"""Zoom into the faint corner pattern on the non-text-PMT files."""
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

PAPERS = Path("/home/z/my-project/public/papers")
OUT = Path("/home/z/my-project/work/pmt_views")

targets = [
    "6ph01-2016-june-solved.pdf",
    "wph01-2014-jan-solved.pdf",
    "wph01-2016-june-solved.pdf",
    "wph01-2017-jan-solved.pdf",
    "wph01-2017-june-solved.pdf",
    "wph01-2017-oct-solved.pdf",
    "wph01-2018-oct-solved.pdf",
    "wph01-2019-jan-solved.pdf",
    "wph11-2020-june-solved.pdf",
    "wph11-2023-june-solved.pdf",
]

ZOOM = 6.0
mat = fitz.Matrix(ZOOM, ZOOM)
rows = []
for name in targets:
    doc = fitz.open(PAPERS / name)
    page = doc[1]  # page 2
    pix = page.get_pixmap(matrix=mat, clip=fitz.Rect(480, 0, 595, 22), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    rows.append((name.replace("-solved.pdf", ""), img))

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
sheet.save(OUT / "faint-pattern-zoom.png")
print("saved", sheet.size)
