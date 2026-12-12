"""Sweep page 1 top-right corner of the 11 files with no text hits,
and dump document metadata for every solved paper."""
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

PAPERS = Path("/home/z/my-project/public/papers")
OUT = Path("/home/z/my-project/work/pmt_views")

with_text = {
    "wph01-2014-june-solved.pdf",
    "wph01-2015-jan-solved.pdf",
    "wph01-2015-june-solved.pdf",
    "wph01-2016-jan-solved.pdf",
    "wph01-2018-jan-solved.pdf",
    "wph01-2018-june-solved.pdf",
    "wph11-2020-jan-solved.pdf",
    "wph11-2023-oct-solved.pdf",
    "wph12-2020-jan-solved.pdf",
}
targets = sorted(f for f in PAPERS.glob("*.pdf") if f.name not in with_text)

mat = fitz.Matrix(3.0, 3.0)
rows = []
for f in targets:
    doc = fitz.open(f)
    pix = doc[0].get_pixmap(matrix=mat, clip=fitz.Rect(450, 0, 595, 40), alpha=False)
    rows.append((f.stem, Image.frombytes("RGB", (pix.width, pix.height), pix.samples)))
    doc.close()

label_h, pad = 18, 6
W = max(r[1].width for r in rows) + 16
H = sum(r[1].height + label_h + pad for r in rows) + pad
sheet = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(sheet)
y = pad
for name, img in rows:
    draw.text((8, y + 2), name + " (page 1)", fill="black")
    y += label_h
    sheet.paste(img, (8, y))
    y += img.height + pad
sheet.save(OUT / "page1-sweep.png")
print("sheet saved", sheet.size)

print("\n--- metadata ---")
for f in sorted(PAPERS.glob("*.pdf")):
    doc = fitz.open(f)
    meta = {k: v for k, v in (doc.metadata or {}).items() if v}
    flagged = {k: v for k, v in meta.items() if "pmt" in str(v).lower() or "mathstutor" in str(v).lower()}
    xmp = ""
    try:
        xmp = doc.get_xml_metadata() or ""
    except Exception:
        xmp = "<none>"
    xmp_flag = "pmt" in xmp.lower() or "mathstutor" in xmp.lower()
    print(f"{f.name}")
    print(f"   meta: {json.dumps(meta)}")
    print(f"   flagged fields: {flagged or 'none'} | xmp flagged: {xmp_flag} | xmp len: {len(xmp)}")
    doc.close()
