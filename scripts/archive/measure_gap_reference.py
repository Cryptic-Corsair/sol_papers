"""
Measure the rendered gap between blue ink text bottoms and the dotted answer
rows below them, for:
  * 6ph01-2016-june-solved.pdf   (the paper in the user's screenshot, the target look)
  * wph11-2023-june-solved.pdf   (most recent WPH11 deliverable, what the user says is a bit high)
  * wph11-2023-oct-solved.pdf
Rendered at 150 dpi. 1 px = 0.48 pt.
Dotted row = many light pixels, few dark. Blue ink = blue-dominant pixels.
"""
import fitz
import numpy as np
from PIL import Image
import io

DPI = 150
PX2PT = 72.0 / DPI

PAPERS = [
    ('/home/z/my-project/download/6ph01-2016-june-solved.pdf', [5, 6, 13, 14, 15, 19], '2016june-gce'),
    ('/home/z/my-project/download/wph11-2023-june-solved.pdf', None, 'jun2023'),
    ('/home/z/my-project/download/wph11-2023-oct-solved.pdf', None, 'oct2023'),
]

def row_stats(arr):
    r = arr[:, :, 0].astype(int)
    g = arr[:, :, 1].astype(int)
    b = arr[:, :, 2].astype(int)
    gray = (r + g + b) / 3.0
    blue = (b - r > 40) & (b - g > 25)
    dark = gray < 150
    light = (gray >= 150) & (gray < 240)
    w = arr.shape[1]
    stats = []
    for y in range(arr.shape[0]):
        stats.append((blue[y].sum(), dark[y].sum(), light[y].sum()))
    return stats, w

def group(rows_flag):
    """group consecutive True rows into (start, end) inclusive"""
    out = []
    y = 0
    n = len(rows_flag)
    while y < n:
        if rows_flag[y]:
            s = y
            while y + 1 < n and rows_flag[y + 1]:
                y += 1
            out.append((s, y))
        y += 1
    return out

def analyze_page(arr):
    stats, w = row_stats(arr)
    blue_flag = [s[0] > 8 for s in stats]
    dot_flag = [s[2] > 0.22 * w and s[1] < 0.05 * w for s in stats]
    blue_blocks = group(blue_flag)
    dot_bands = group(dot_flag)
    gaps = []
    for (bs, be) in blue_blocks:
        cands = [d for d in dot_bands if d[0] > be and d[0] - be < 60]
        if cands:
            d = min(cands, key=lambda t: t[0] - be)
            gaps.append((d[0] - be, bs, be))
    return gaps, blue_blocks, dot_bands

for pdf, pages, tag in PAPERS:
    doc = fitz.open(pdf)
    print('=' * 70)
    print(tag, '-', pdf.split('/')[-1], '-', len(doc), 'pages')
    if pages is None:
        pages = list(range(1, len(doc) - 1))   # skip cover and last
    allg = []
    for pno in pages:
        if pno >= len(doc):
            continue
        pix = doc[pno].get_pixmap(dpi=DPI)
        arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
        gaps, bblocks, dbands = analyze_page(arr)
        if gaps:
            for gpx, bs, be in gaps:
                allg.append((pno + 1, gpx * PX2PT))
    if allg:
        vals = [v for _, v in allg]
        print('  pairs found:', len(vals))
        print('  gap pt  min/median/max:  %.2f / %.2f / %.2f' % (min(vals), sorted(vals)[len(vals)//2], max(vals)))
        print('  per page (page, gap pt):', [(p, round(v, 1)) for p, v in allg][:40])
    else:
        print('  no ink-over-dots pairs found')
