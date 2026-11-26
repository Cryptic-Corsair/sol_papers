"""
Post-build audit for wph11-2020-jan-solved.pdf.

A. PDF-space checks
   1. anchor delta: every blue span anchored to a dotted row must sit
      2.2 pt above the dot origin (the reference-paper spacing)
   2. MCQ double lock, independent re-read: letters parsed from the mark
      scheme PDF must equal the letters of the crosses written
   3. no banned characters (em dash, colon, en dash) in any blue span
   4. every blue span inside the printed area (x <= 551.5)

B. pixel checks (300 dpi renders)
   5. for sampled dotted rows, ink bottom sits above the dot tops with a
      small gap (target band 0 to 2 pt, like the reference paper)
"""
import fitz
import numpy as np
from PIL import Image
import io
import re
import sys

OUT = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2020-jan-ms.pdf'
DPI = 300
PT = 72.0 / DPI

doc = fitz.open(OUT)
print('pages =', len(doc))
assert len(doc) == 24

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

def blue_spans(pno):
    out = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                c = sp['color']
                r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
                if b - r > 40 and b - g > 25:
                    out.append(sp)
    return out

# ---- 1. anchor deltas ----
deltas = []
n_blue = 0
for pno in range(len(doc)):
    spans = blue_spans(pno)
    n_blue += len(spans)
    dots = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    dots.append(sp['origin'][1])
    for sp in spans:
        if sp['size'] < 10:
            continue          # sup/sub fragments sit at fixed offsets by design
        oy = sp['origin'][1]
        cands = [d for d in dots if oy - 1 < d < oy + 15]
        if cands:
            deltas.append(round(min(cands) - oy, 2))
print('blue spans =', n_blue, ' main-line spans paired =', len(deltas))
hist = {}
for v in deltas:
    hist[v] = hist.get(v, 0) + 1
print('delta histogram (main lines):', dict(sorted(hist.items())))
n_band = sum(v for k, v in hist.items() if 1.7 <= k <= 2.7)
print('row-anchored share in band: %d/%d = %.0f%%' % (n_band, len(deltas), 100 * n_band / len(deltas)))
assert n_band / len(deltas) > 0.85, 'too many ink lines not at the 2.2 pt anchor'
med = sorted(deltas)[len(deltas) // 2]
assert 1.9 <= med <= 2.5, 'median anchor delta %.2f outside the calibrated band' % med

# ---- 2. MCQ lock vs the mark scheme file ----
ms_text = ''.join(ms_p.get_text() for ms_p in fitz.open(MSF))
# map: find each question number followed by its letter
ms_letters2 = {}
for m in re.finditer(r'\n(\d{1,2})\s*\n([A-D])\s*is the correct answer', ms_text):
    q = int(m.group(1))
    if 1 <= q <= 10 and q not in ms_letters2:
        ms_letters2[q] = m.group(2)
print('letters parsed from MS file:', ms_letters2)
letters = ms_letters2
assert len(letters) == 10, 'could not parse all MCQ letters from the MS'

# crosses: re-derive from the output PDF by finding the ink crosses inside
# each printed box (the cross lines were written centred in the boxes)
EXPECT = {
    1: (1, 60.5, [194.4, 218.4, 242.4, 266.4]),
    2: (1, 60.5, [362.4, 386.4, 410.4, 434.4]),
    3: (2, 64.9, [350.5, 374.5, 398.5, 422.5]),
    4: (3, 60.5, [122.4, 146.4, 170.4, 194.4]),
    5: (3, 60.5, [458.4, 482.4, 506.4, 530.4]),
    6: (4, 64.9, [146.4, 194.4, 242.4, 290.4]),
    7: (4, 64.9, [458.5, 482.5, 506.5, 530.5]),
    8: (5, 60.5, [122.4, 170.4, 218.4, 266.4]),
    9: (5, 60.5, [566.4, 590.4, 614.4, 638.4]),
    10: (6, 64.9, [254.4, 278.4, 302.4, 326.4]),
}
def cross_letters():
    out = {}
    for q, (pno, bx, tops) in EXPECT.items():
        boxes = []
        for dr in doc[pno].get_drawings():
            r = dr['rect']
            if 7.0 <= r.width <= 10.0 and 7.0 <= r.height <= 10.0 and abs(r.x0 - bx) < 1.0:
                boxes.append(r)
        found = None
        for i, ty in enumerate(tops):
            cy = ty + 4.4
            cx = bx + 4.4
            hit = 0
            for dr in doc[pno].get_drawings():
                for it in dr['items']:
                    if it[0] == 'l':
                        for pt in (it[1], it[2]):
                            if abs(pt.x - (cx - 2.6)) < 0.3 and abs(pt.y - (cy - 2.6)) < 0.3:
                                hit += 1
                            if abs(pt.x - (cx + 2.6)) < 0.3 and abs(pt.y - (cy + 2.6)) < 0.3:
                                hit += 1
            if hit >= 2:
                found = 'ABCD'[i]
        out[q] = found
    return out

cross = cross_letters()
print('crosses found in output:', cross)
for q in range(1, 11):
    assert cross[q] == letters[q], 'MCQ %d mismatch: cross %s vs MS %s' % (q, cross[q], letters[q])
print('MCQ double lock passed')

# ---- 3 + 4. banned chars and right boundary ----
bad = []
over = []
for pno in range(len(doc)):
    for sp in blue_spans(pno):
        for ch in ('\u2014', ':', '\u2013'):
            if ch in sp['text']:
                bad.append((pno + 1, ch, sp['text'][:30]))
        if sp['bbox'][2] > 551.8:
            over.append((pno + 1, round(sp['bbox'][2], 1), sp['text'][:30]))
assert not bad, 'banned chars: %s' % bad[:5]
assert not over, 'right-edge overflows: %s' % over[:5]
print('no banned characters, no overflows')

# ---- 5. pixel gap check on sampled rows ----
SAMPLE_ROWS = {
    7: [504.17, 532.35, 560.52, 588.7],
    8: [348.94, 377.12, 405.29],
    12: [112.86, 141.03, 225.56],
    13: [409.5, 437.68],
    14: [423.46, 451.63],
    16: [409.83, 438.0],
    17: [587.8, 615.98],
    18: [136.85, 456.38],
    19: [381.27],
    20: [174.82, 494.19],
    22: [122.68, 361.68, 628.68],
}
gaps = []
for pno, rows in SAMPLE_ROWS.items():
    pix = doc[pno].get_pixmap(dpi=DPI)
    arr = np.array(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
    r = arr[:, :, 0].astype(int); g = arr[:, :, 1].astype(int); b = arr[:, :, 2].astype(int)
    blue = (b - r > 40) & (b - g > 25)
    dark = ((r + g + b) / 3.0 < 130) & (~blue)
    for ry in rows:
        band = blue[int((ry - 15) / PT):int((ry - 0.5) / PT), :]
        ys = np.where(band.sum(axis=1) > 4)[0]
        if len(ys) == 0:
            continue
        ink_bottom = ys.max() + int((ry - 15) / PT)
        dot_band = dark[int((ry - 3.0) / PT):int((ry + 1.0) / PT), :]
        dys = np.where(dot_band.sum(axis=1) > 30)[0]
        if len(dys) == 0:
            continue
        dot_top = dys.min() + int((ry - 3.0) / PT)
        gaps.append((pno + 1, ry, round((dot_top - ink_bottom) * PT, 2)))
print('pixel gaps (page, row, pt):')
for gp in gaps:
    print('   ', gp)
vals = [v for _, _, v in gaps]
print('gap summary: min %.2f  median %.2f  max %.2f' % (min(vals), sorted(vals)[len(vals)//2], max(vals)))
assert max(vals) <= 3.0, 'some text floats too high above the dots'
assert min(vals) >= -1.0, 'some text crosses into the dots'
print('AUDIT A+B PASSED')
