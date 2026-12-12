"""Render the solved paper to montages (2x2 pages each) at 110 dpi plus one
600 dpi close-up of a written answer row, for visual inspection."""
import fitz
from PIL import Image
import io

OUT = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
doc = fitz.open(OUT)
pages = [doc[i].get_pixmap(dpi=110) for i in range(len(doc))]
imgs = [Image.open(io.BytesIO(p.tobytes('png'))).convert('RGB') for p in pages]

# trim the blank right margin of the last slot if any
import os
os.makedirs('/tmp/render', exist_ok=True)
for m in range(6):
    chunk = imgs[m * 4:(m + 1) * 4]
    w = max(i.width for i in chunk)
    h = max(i.height for i in chunk)
    canvas = Image.new('RGB', (w * 2 + 12, h * 2 + 12), (200, 200, 200))
    pos = [(0, 0), (w + 12, 0), (0, h + 12), (w + 12, h + 12)]
    for i, img in enumerate(chunk):
        canvas.paste(img, pos[i])
    canvas.save('/tmp/render/mont%d.png' % (m + 1))
    print('mont%d.png' % (m + 1), canvas.size)

# close-up: page 9 (Q12b first rows) at 600 dpi
pix = doc[8].get_pixmap(dpi=600, clip=fitz.Rect(40, 340, 560, 420))
Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB').save('/tmp/render/closeup_q12.png')
print('closeup saved')

# close-up 2: page 8 sketch axes area
pix = doc[7].get_pixmap(dpi=300, clip=fitz.Rect(150, 350, 420, 500))
Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB').save('/tmp/render/closeup_q11axes.png')
print('axes closeup saved')
