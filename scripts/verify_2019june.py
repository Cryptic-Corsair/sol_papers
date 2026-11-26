"""Independent verification of the solved June 2019 paper - v2."""
import fitz
import numpy as np
import statistics

OUT = '/home/z/my-project/download/wph01-2019-june-solved.pdf'
doc = fitz.open(OUT)
print('pages', len(doc))

# 1. PMT gone
_pmt = sum(len(p.search_for('PMT')) for p in doc)
print('PMT occurrences after redaction -', _pmt)
assert _pmt == 0

# 2. pixel audit at 300 dpi, dot rows taken from the output's own vector drawings
DPI = 300
S = DPI / 72.0

def dot_rows_out(pno):
    ys = {}
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width <= 2.0 and r.height <= 2.0:
            ys.setdefault(round(r.y0, 1), 0)
            ys[round(r.y0, 1)] += 1
    return sorted(y for y, n in ys.items() if n >= 100)

def audit(pno):
    pm = doc[pno].get_pixmap(matrix=fitz.Matrix(S, S), colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width).astype(int)
    dots = dot_rows_out(pno)
    x0, x1 = int(45 * S), int(546 * S)
    sub = a[:, x0:x1]
    dark = (sub < 165).sum(axis=1)
    bands = []
    inb = False
    for y, c in enumerate(dark):
        if c > 4 and not inb:
            inb, yb = True, y
        elif c <= 4 and inb:
            inb = False
            if (y - yb) / S >= 3.0:
                bands.append((yb / S, y / S))
    gaps = []
    for b0, b1 in bands:
        for d in dots:
            if b1 < d + 0.5 <= b1 + 22:
                gaps.append(round(d - b1, 2))
                break
    return gaps

allg = []
for pno in range(7, 21):
    g = audit(pno)
    if g:
        allg += g
        print(f'page idx {pno}: {len(g)} pairs, median {statistics.median(g):.2f} pt, '
              f'min {min(g):.2f}, max {max(g):.2f}')
print(f'ALL - {len(allg)} pairs, median {statistics.median(allg):.2f} pt, '
      f'min {min(allg):.2f}, max {max(allg):.2f}')
touching = [g for g in allg if g < 2.0]
print('pairs closer than 2.0 pt -', len(touching), touching[:12])

# 3. MCQ crosses at the true answer-box centres
def cross_ok(pno, cx, cy):
    pm = doc[pno].get_pixmap(matrix=fitz.Matrix(4, 4), clip=fitz.Rect(cx - 6, cy - 6, cx + 6, cy + 6))
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
    r, g, b = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
    blueish = (b > r + 30) & (b > 90) & (r < 150)
    return blueish.sum() > 40

BOX = {1: (1, 60.5, [206.4, 230.4, 254.4, 278.4]), 2: (1, 60.5, [554.4, 578.4, 602.4, 626.4]),
       3: (2, 64.9, [254.4, 278.4, 302.4, 326.5]), 4: (2, 64.9, [650.5, 686.5, 710.5, 734.5]),
       5: (3, 60.5, [146.4, 170.4, 194.4, 218.4]), 6: (3, 60.5, [362.4, 410.4, 458.4, 506.4]),
       8: (4, 64.9, [650.5, 674.5, 698.5, 722.5]), 9: (5, 60.5, [278.4, 374.4, 470.4, 566.4]),
       10: (6, 64.9, [158.4, 290.4, 422.5, 554.5])}
DIA = {7: (4, 362.5, 194.5)}
ANS = {1: 'B', 2: 'A', 3: 'C', 4: 'C', 5: 'D', 6: 'B', 7: 'C', 8: 'B', 9: 'C', 10: 'C'}

ok = 0
for q, letter in ANS.items():
    if q in DIA:
        pno, y0, x0 = DIA[q]
    else:
        pno, x0, rows = BOX[q]
        y0 = rows['ABCD'.index(letter)]
    cx, cy = x0 + 5.2, y0 + 5.2
    good = cross_ok(pno, cx, cy)
    ok += good
    if not good:
        print(f'Q{q} cross MISSING at {(pno, round(cx,1), round(cy,1))}')
print(f'MCQ crosses verified - {ok}/10 at the expected answer positions')

# 4. crosses must NOT be present in the non-answer boxes (spot check: wrong rows)
_bad = 0
for q, (pno, x0, rows) in BOX.items():
    letter = ANS[q]
    for i, ch in enumerate('ABCD'):
        if ch == letter:
            continue
        cy = rows[i] + 5.2
        if cross_ok(pno, x0 + 5.2, cy):
            _bad += 1
            print(f'Q{q} unexpected cross in row {ch}')
print('wrong-row crosses -', _bad)
