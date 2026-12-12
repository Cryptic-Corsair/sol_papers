"""Debug row profiles: dump per-row pixel stats for chosen pages so thresholds
for dotted-row and blue-ink detection can be tuned against reality."""
import fitz
import numpy as np
from PIL import Image
import io

DPI = 150
PAGES = [
    ('/home/z/my-project/download/6ph01-2016-june-solved.pdf', 14),   # screenshot page
    ('/home/z/my-project/download/wph11-2023-june-solved.pdf', 8),    # ink page
]

for pdf, pno in PAGES:
    doc = fitz.open(pdf)
    pix = doc[pno].get_pixmap(dpi=DPI)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
    r = arr[:, :, 0].astype(int); g = arr[:, :, 1].astype(int); b = arr[:, :, 2].astype(int)
    gray = (r + g + b) / 3.0
    blue = (b - r > 40) & (b - g > 25)
    dark = gray < 150
    light = (gray >= 150) & (gray < 240)
    mid = (gray >= 100) & (gray < 240)
    w = arr.shape[1]
    print('=' * 72)
    print(pdf.split('/')[-1], 'page', pno + 1, 'size', arr.shape)
    prev = None
    for y in range(arr.shape[0]):
        nb, nd, nl, nm = blue[y].sum(), dark[y].sum(), light[y].sum(), mid[y].sum()
        kind = None
        if nb > 8: kind = 'BLUE'
        elif nm > 0.25 * w and nd < 0.06 * w: kind = 'dots?'
        elif nd > 8: kind = 'dark'
        if kind:
            print('%4d %s  blue=%4d dark=%4d light=%4d mid=%4d' % (y, kind, nb, nd, nl, nm))
