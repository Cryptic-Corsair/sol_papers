"""Dev extraction of the four printed-graph values for WPH02 Jan 2018.
1. idx 11 (Q13): Emax at f = 2.4e15 Hz from the printed line.
2. idx 14 (Q14b): period of the sine curve.
3. idx 17 (Q16): gradient of the printed R-l line.
4. idx 19 (Q17): percentage of sugar at refractive index 1.47 from the curve.
"""
import math

import fitz

doc = fitz.open('/home/z/my-project/work/qp-archive/wph02/wph02-2018-jan.pdf')


def line_items(pno):
    out = []
    for dr in doc[pno].get_drawings():
        for it in dr.get('items', []):
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                out.append(((p1.x, p1.y), (p2.x, p2.y)))
    return out


def re_items(pno):
    out = []
    for dr in doc[pno].get_drawings():
        for it in dr.get('items', []):
            if it[0] == 're':
                r = it[1]
                out.append((r.x0, r.y0, r.x1, r.y1))
    return out


def curve_points(pno):
    pts = []
    for dr in doc[pno].get_drawings():
        for it in dr.get('items', []):
            if it[0] == 'l':
                pts.append((it[1].x, it[1].y))
                pts.append((it[2].x, it[2].y))
            elif it[0] == 'c':
                pts.append((it[1].x, it[1].y))
                pts.append((it[4].x, it[4].y))
    return pts


# ---------- 1. Q13 graph (idx 11) ----------
p = 11
# major horizontal gridlines (from survey): y=354.8 -> 0 eV ... y=184.5 -> 6 eV
Y0, YS = 354.8, (354.8 - 184.5) / 6.0
# x labels 2.0@340.8, 2.5@369.1, 3.0@397.5 origins; tick 3.0 at axis end 405.4
XS = (405.4 - 235.3) / 3.0     # per 1e15 Hz
X0 = 235.3
segs = [s for s in line_items(p)
        if abs(s[0][1] - s[1][1]) > 50 and abs(s[0][0] - s[1][0]) > 50]
print('Q13 line segs:', [(tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in b))
                         for a, b in segs])
# build the line from the two segments (they should be collinear)
pts = []
for a, b in segs:
    pts += [a, b]
pts = sorted(set(pts))
(xs_p, ys_p) = zip(*pts)
# fit a straight line in PDF space
n = len(pts)
mx = sum(xs_p) / n
my = sum(ys_p) / n
sxx = sum((x - mx) ** 2 for x in xs_p)
sxy = sum((x - mx) * (y - my) for x, y in pts)
m = sxy / sxx
c = my - m * mx
f_target = 2.4
y_at = c + m * (X0 + f_target * XS)
emax = (Y0 - y_at) / YS
print('Q13: slope=%.4f intercept_pdf=%.2f  Emax(2.4e15)=%.3f eV  f0=%.3f' % (
    m, c, emax, (Y0 - c) / (YS * -m * XS / 1.0) if m else 0))
# threshold frequency: where line crosses E=0
x_zero = (Y0 - c) / m
print('Q13 f0 = %.3f e15 Hz' % ((x_zero - X0) / XS))

# ---------- 2. Q14(b) sine curve (idx 14) ----------
p = 14
pts = curve_points(p)
print('Q14 curve points:', len(pts))
# find zero crossings: curve y relative to axis y (axis ~ where displacement 0)
ys_ = [y for x, y in pts]
xs_ = [x for x, y in pts]
# axis y: the mean of curve extremes
ymax, ymin = min(ys_), max(ys_)
ymid = (ymax + ymin) / 2
# detect upward crossings: y goes from below ymid+band to above? use sign change
signs = []
for x, y in pts:
    signs.append(y < ymid)
cross = []
for i in range(1, len(pts)):
    if signs[i] != signs[i - 1]:
        cross.append(pts[i][0])
cross = sorted(set(cross))
print('Q14 crossings x:', [round(c, 1) for c in cross])
# gridline calibration: cluster vertical re lines
verts = sorted(set(round(r[0], 1) for r in re_items(p)
                   if r[3] - r[1] > 150 and 1.0 > r[2] - r[0] >= 0))
print('Q14 vertical gridlines:', verts[:40])
horiz = sorted(set(round(r[1], 1) for r in re_items(p)
                   if r[2] - r[0] > 150 and 1.0 > r[3] - r[1] >= 0))
print('Q14 horizontal gridlines:', horiz[:30])

# ---------- 3. Q16 graph (idx 17) ----------
p = 17
segs = [s for s in line_items(p)
        if abs(s[0][1] - s[1][1]) > 40 and abs(s[0][0] - s[1][0]) > 40]
print('Q16 line segs:', [(tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in b))
                         for a, b in segs])
verts = sorted(set(round(r[0], 1) for r in re_items(p)
                   if r[3] - r[1] > 100 and 1.0 > r[2] - r[0] >= 0))
horiz = sorted(set(round(r[1], 1) for r in re_items(p)
                   if r[2] - r[0] > 100 and 1.0 > r[3] - r[1] >= 0))
print('Q16 verticals:', verts[:60])
print('Q16 horizontals:', horiz[:40])

# ---------- 4. Q17 curve (idx 19) ----------
p = 19
pts = curve_points(p)
print('Q17 curve points:', len(pts))
verts = sorted(set(round(r[0], 1) for r in re_items(p)
                   if r[3] - r[1] > 100 and 1.0 > r[2] - r[0] >= 0))
horiz = sorted(set(round(r[1], 1) for r in re_items(p)
                   if r[2] - r[0] > 100 and 1.0 > r[3] - r[1] >= 0))
print('Q17 verticals:', verts[:60])
print('Q17 horizontals:', horiz[:50])
doc.close()
