"""
Joint check on one page of each QP-era PDF:
  * every dotted ('.') text span origin + bbox in pt
  * every VISIBLE dotted band detected in a 300 dpi render (px -> pt)
so we can see exactly where the visible dotted rows sit relative to the
span origins that the generators anchor to.
1 px at 300 dpi = 0.24 pt.
"""
import fitz
import numpy as np
from PIL import Image
import io

DPI = 300
PT = 72.0 / DPI

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

JOBS = [
    ('/home/z/my-project/download/6ph01-2016-june-solved.pdf', 6),    # Q12 Apollo page
    ('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf', 10),    # a mid QP page
]

for pdf, pno in JOBS:
    doc = fitz.open(pdf)
    page = doc[pno]
    print('=' * 76)
    print(pdf.split('/')[-1], 'page', pno + 1, 'rect', page.rect)
    spans = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    spans.append(sp)
    print('dotted spans (origin_y, bbox):')
    for sp in spans:
        print('   origin_y=%7.2f  bbox=%s' % (sp['origin'][1], [round(v, 1) for v in sp['bbox']]))

    pix = page.get_pixmap(dpi=DPI)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
    gray = arr.mean(axis=2)
    w = arr.shape[1]
    print('visible dotted bands (pt):')
    y = 0
    H = arr.shape[0]
    bands = []
    while y < H:
        row = gray[y]
        nm = ((row >= 120) & (row < 240)).sum()
        nd = (row < 120).sum()
        if nm > 0.25 * w and nd < 0.05 * w:
            s = y
            while y + 1 < H:
                row2 = gray[y + 1]
                nm2 = ((row2 >= 120) & (row2 < 240)).sum()
                nd2 = (row2 < 120).sum()
                if nm2 > 0.25 * w and nd2 < 0.05 * w:
                    y += 1
                else:
                    break
            bands.append((s * PT, y * PT))
        y += 1
    for b in bands:
        print('   band %.2f - %.2f pt' % b)
