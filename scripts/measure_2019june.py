"""Measure tail label lines and graph geometry for June 2019 QP."""
import fitz
import numpy as np
import json

doc = fitz.open('/home/z/my-project/work/june2019/qp.pdf')
DPI = 300
S = DPI / 72.0

def page_gray(pno):
    pm = doc[pno].get_pixmap(matrix=fitz.Matrix(S, S), colorspace=fitz.csGRAY)
    return np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width).astype(int)

def band_x_extent(pno, y_lo, y_hi, thresh=170):
    """x extent of dark ink within a y band (PDF pts)."""
    a = page_gray(pno)
    y0, y1 = int(y_lo * S), int(y_hi * S)
    sub = a[y0:y1, int(45 * S):int(555 * S)]
    cols = (sub < thresh).sum(axis=0)
    xs = np.where(cols > 0)[0]
    if len(xs) == 0:
        return None
    return (round((xs[0] + int(45 * S)) / S, 1), round((xs[-1] + int(45 * S)) / S, 1))

def find_line_y(pno, y_guess, span=14):
    """refine the vertical center of an ink line near y_guess."""
    a = page_gray(pno)
    ys = []
    for y in range(int((y_guess - span) * S), int((y_guess + span) * S)):
        row = a[y, int(45 * S):int(555 * S)]
        if (row < 170).sum() > 3:
            ys.append(y)
    if not ys:
        return None
    return round(((ys[0] + ys[-1]) / 2) / S, 1)

# ---- tail labels: page idx -> list of (label, y_guess) ----
TAILS = {
    9:  [('Time =', 362)],
    12: [('Weight of sphere and disc =', 383)],
    14: [('Initial velocity =', 650), ('Angle to horizontal =', 677)],
    17: [('Work done =', 628)],
    18: [('Transfer to gravitational potential energy =', 414)],
    19: [('Maximum kinetic energy =', 697)],
}
print('== tail labels ==')
for pno, items in TAILS.items():
    for label, yg in items:
        y = find_line_y(pno, yg)
        ext = band_x_extent(pno, yg - 6, yg + 6) if y else None
        print(f'p{pno+1} {label!r}: y_center={y} x_extent={ext}')

# ---- graph calibration ----
def vlines(pno, xmin=0, xmax=595):
    out = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.height > 20 and r.width < 1.6 and xmin < r.x0 < xmax:
            out.append((round(r.x0, 2), round(r.y0, 1), round(r.y1, 1)))
    return sorted(set(out))

def hlines(pno, ymin=0, ymax=842):
    out = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if r.width > 20 and r.height < 1.6 and ymin < r.y0 < ymax:
            out.append((round(r.y0, 2), round(r.x0, 1), round(r.x1, 1)))
    return sorted(set(out))

print('\n== page idx 11 (density graph) vlines/hlines in graph region ==')
for v in vlines(11):
    if 100 < v[0] < 420 and 400 < v[1] < 800:
        print('  V', v)
for h in hlines(11):
    if 400 < h[0] < 800:
        print('  H', h)

print('\n== page idx 17 (pull-back graph) ==')
for v in vlines(17):
    if 200 < v[0] < 520 and 380 < v[1] < 620:
        print('  V', v)
for h in hlines(17):
    if 380 < h[0] < 620:
        print('  H', h)

print('\n== page idx 9 (velocity-time graph) ==')
for v in vlines(9):
    if 300 < v[0] < 500 and 150 < v[1] < 480:
        print('  V', v)
for h in hlines(9):
    if 150 < h[0] < 480:
        print('  H', h)

print('\n== page idx 15 (force-extension curve) ==')
for v in vlines(15):
    if 100 < v[0] < 400 and 200 < v[1] < 480:
        print('  V', v)
for h in hlines(15):
    if 200 < h[0] < 480:
        print('  H', h)

print('\n== page idx 18 (incline diagram) ==')
for d in doc[18].get_drawings():
    r = d['rect']
    if r.y0 > 120 and r.y1 < 220 and (r.width > 8 or r.height > 8):
        print('  item', d['type'], round(r.x0,1), round(r.y0,1), round(r.x1,1), round(r.y1,1))
