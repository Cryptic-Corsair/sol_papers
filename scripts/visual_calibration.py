"""
High-dpi (600) visual calibration of the ink-to-dots gap for three states:
  A. 6ph01-2016-june-solved.pdf  delta 2.2  (the screenshot reference, the target)
  B. wph11-2023-june-solved.pdf  delta ~1.0 (text touching the dots)
  C. upload/wph01-2019-jan-solved.pdf delta ~10.5 (text floating)
For each we crop one answer row region and measure
  ink_bottom (max y of blue pixels) vs dot_top (min y of dark dot pixels below),
plus save the crops for visual inspection.
"""
import fitz
import numpy as np
from PIL import Image
import io

DPI = 600
PT = 72.0 / DPI

def render(doc, pno, clip):
    pix = doc[pno].get_pixmap(dpi=DPI, clip=fitz.Rect(*clip))
    return np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))

def measure(arr, tag):
    r = arr[:, :, 0].astype(int); g = arr[:, :, 1].astype(int); b = arr[:, :, 2].astype(int)
    gray = (r + g + b) / 3.0
    blue = (b - r > 40) & (b - g > 25)
    dark = gray < 130
    ys_blue = np.where(blue.sum(axis=1) > 3)[0]
    if len(ys_blue) == 0:
        print(tag, 'no blue found'); return
    # text rows: blue-dominant rows; take contiguous blue blocks
    ink_bottom = ys_blue.max()
    # dot rows below the last blue row: dark pixels forming a wide-ish pattern
    dot_top = None
    for y in range(ink_bottom + 1, arr.shape[0]):
        if dark[y].sum() > 25:      # a row of dots / printed rule
            # make sure it is a dot row and not continuation of printed text:
            dot_top = y
            break
    gap_px = (dot_top - ink_bottom) if dot_top is not None else None
    print('%-28s ink_bottom_px=%4d dot_top_px=%s gap=%s px = %s pt'
          % (tag, ink_bottom, dot_top, gap_px, round(gap_px * PT, 2) if gap_px else 'n/a'))
    return gap_px

# --- A. reference: page 7 (0-idx 6), ink baseline 383.24, dots 385.44
docA = fitz.open('/home/z/my-project/download/6ph01-2016-june-solved.pdf')
arrA = render(docA, 6, (40, 372, 560, 398))
measure(arrA, 'A ref delta2.2 line1')
arrA2 = render(docA, 6, (40, 400, 560, 426))   # next row 411.41 dots
measure(arrA2, 'A ref delta2.2 line2')
Image.fromarray(arrA).save('/home/z/my-project/work/calib_A.png')

# --- B. jun2023: find a blue span with dot span ~1.0 below on page 10
docB = fitz.open('/home/z/my-project/download/wph11-2023-june-solved.pdf')
def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8
def find_pair(doc, pno):
    spans = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            spans.extend(ln['spans'])
    dots = [sp for sp in spans if is_dots(sp['text'])]
    for sp in spans:
        c = sp['color']; r_, g_, b_ = (c >> 16) & 255, (c >> 8) & 255, c & 255
        if b_ - r_ > 40 and b_ - g_ > 25:
            for dp in dots:
                d = dp['origin'][1] - sp['origin'][1]
                if 0.5 < d < 1.6:
                    return sp, dp
    return None, None
spB, dpB = find_pair(docB, 9)
if spB:
    y0 = spB['origin'][1] - 14
    y1 = dpB['origin'][1] + 6
    arrB = render(docB, 9, (40, y0, 560, y1))
    measure(arrB, 'B jun2023 delta1.0')
    Image.fromarray(arrB).save('/home/z/my-project/work/calib_B.png')
    print('   B pair: ink origin', round(spB['origin'][1], 2), 'dot origin', round(dpB['origin'][1], 2))

# --- C. Jan 2019: locate a blue text block and the dotted band below, in pixels at 600 dpi
docC = fitz.open('/home/z/my-project/upload/wph01-2019-jan-solved.pdf')
pix = docC[8].get_pixmap(dpi=DPI)
arrC = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
r = arrC[:, :, 0].astype(int); g = arrC[:, :, 1].astype(int); b = arrC[:, :, 2].astype(int)
gray = (r + g + b) / 3.0
blue = (b - r > 40) & (b - g > 25)
darkish = gray < 150
rows = []
H = arrC.shape[0]
y = 0
while y < H:
    nb = blue[y].sum(); nd = darkish[y].sum()
    kind = 'blue' if nb > 6 else ('dot?' if nd > 60 else None)
    rows.append(kind)
    y += 1
# find last blue block then first dot band after it
blue_blocks = []
y = 0
while y < H:
    if rows[y] == 'blue':
        s = y
        while y + 1 < H and rows[y + 1] == 'blue':
            y += 1
        blue_blocks.append((s, y))
    y += 1
for s, e in blue_blocks:
    yy = e + 1
    while yy < H and rows[yy] != 'dot?':
        if rows[yy] == 'blue':
            break
        yy += 1
    if yy < H and rows[yy] == 'dot?':
        gap = yy - e
        print('C jan2019 (p9) blue block %d-%d, next dot band at %d, gap %d px = %.2f pt'
              % (s, e, yy, gap, gap * PT))
        crop = arrC[max(0, s - 6):yy + 10, 200:2200]
        Image.fromarray(crop).save('/home/z/my-project/work/calib_C.png')
        break
