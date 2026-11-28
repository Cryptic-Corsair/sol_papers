"""Render contact sheets: top-right corner of page 2 for every solved paper,
plus the full top and bottom strips of wph01-2019-june for closer inspection."""
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

PAPERS = Path("/home/z/my-project/public/papers")
OUT = Path("/home/z/my-project/work/pmt_views")
OUT.mkdir(parents=True, exist_ok=True)

files = sorted(PAPERS.glob("*.pdf"))
ZOOM = 3.0
mat = fitz.Matrix(ZOOM, ZOOM)


def crop(doc, pno, rect):
    page = doc[pno]
    pix = page.get_pixmap(matrix=mat, clip=fitz.Rect(*rect), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


# Sheet 1 and 2: top-right corner (450, 0, 595, 40) for each file.
half = (len(files) + 1) // 2
for sheet_idx, group in enumerate((files[:half], files[half:]), start=1):
    rows = []
    for f in group:
        doc = fitz.open(f)
        img = crop(doc, 1, (450, 0, 595, 40))  # page 2
        doc.close()
        rows.append((f.stem, img))
    label_h, pad = 18, 6
    W = max(r[1].width for r in rows) + 16
    H = sum(r[1].height + label_h + pad for r in rows) + pad
    sheet = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(sheet)
    y = pad
    for name, img in rows:
        draw.text((8, y + 2), name, fill="black")
        y += label_h
        sheet.paste(img, (8, y))
        y += img.height + pad
    sheet.save(OUT / f"topright-sheet{sheet_idx}.png")
    print(f"sheet{sheet_idx}: {sheet.size}")

# Sheet 3: wph01-2019-june full top strip and full bottom strip of page 2.
doc = fitz.open(PAPERS / "wph01-2019-june-solved.pdf")
top = crop(doc, 1, (0, 0, 595, 115))
bot = crop(doc, 1, (0, 775, 595, 842))
doc.close()
W = top.width + 16
H = top.height + bot.height + 2 * 24 + 24
sheet = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(sheet)
draw.text((8, 2), "wph01-2019-june p2 TOP strip (0..115)", fill="black")
sheet.paste(top, (8, 20))
y2 = 20 + top.height + 24
draw.text((8, y2), "wph01-2019-june p2 BOTTOM strip (775..842)", fill="black")
sheet.paste(bot, (8, y2 + 18))
sheet.save(OUT / "jun2019-strips.png")
print(f"jun2019-strips: {sheet.size}")
