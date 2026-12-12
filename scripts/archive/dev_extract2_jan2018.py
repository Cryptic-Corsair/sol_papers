"""Careful dev extraction of the Q17 sugar curve read and the Q14 sine period."""
import bisect
import collections
import math

import fitz

doc = fitz.open('/home/z/my-project/work/qp-archive/wph02/wph02-2018-jan.pdf')


def items_of(pno):
    out = []
    for dr in doc[pno].get_drawings():
        path_rect = dr['rect']
        for it in dr.get('items', []):
            if it[0] in ('l', 'c') and len(it) >= 3:
                a, b = it[1], it[2]
                out.append({
                    'kind': it[0], 'a': (a.x, a.y), 'b': (b.x, b.y),
                    'len': math.hypot(b.x - a.x, b.y - a.y),
                    'path': (path_rect.x0, path_rect.y0, path_rect.x1, path_rect.y1),
                })
    return out


# ---------------- idx 19 (Q17) ----------------
items = items_of(19)
print('idx19 total items', len(items))
buckets = collections.Counter(int(i['len'] // 20) * 20 for i in items)
print('length buckets', dict(sorted(buckets.items())))
# what long items exist (potential axes)?
for i in items:
    if i['len'] > 100:
        print('LONG', i['kind'], [round(v, 1) for v in i['a']], [round(v, 1) for v in i['b']],
              'path', [round(v, 1) for v in i['path']])
# medium items inside the plot window
pts = []
for i in items:
    (ax, ay), (bx, by) = i['a'], i['b']
    if 160 < ax < 475 and 125 < ay < 393 and 15 < i['len'] < 100:
        pts.append((ax, ay))
        pts.append((bx, by))
pts = sorted(set(pts))
print('curve pts', len(pts))
if pts:
    print('x range %.1f..%.1f  y range %.1f..%.1f' % (
        min(p[0] for p in pts), max(p[0] for p in pts),
        min(p[1] for p in pts), max(p[1] for p in pts)))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]

    def pct_at(x):
        j = bisect.bisect_left(xs, x)
        j = max(1, min(j, len(xs) - 1))
        x0, x1, y0, y1 = xs[j - 1], xs[j], ys[j - 1], ys[j]
        if x1 == x0:
            return pct_at(x + 0.01)
        y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return (391.65 - y) / 2.835

    for mu in (1.4663, 1.47):
        x = 177.6 + (mu - 1.32) / 0.02 * 28.35
        print('pct(mu=%.4f) = %.2f' % (mu, pct_at(x)))
    print('sample of pts:', [(round(p[0], 1), round(p[1], 1)) for p in pts[::40]])

# ---------------- idx 14 (Q14 sine) ----------------
items = items_of(14)
pts = []
for i in items:
    (ax, ay), (bx, by) = i['a'], i['b']
    if 138 < ax < 484 and 118 < ay < 312 and 4 < i['len'] < 100:
        pts.append((ax, ay))
        pts.append((bx, by))
pts = sorted(set(pts))
print('idx14 curve pts', len(pts))
if pts:
    mid = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    left = min([p for p in pts if p[0] < mid], key=lambda q: q[1])
    right = min([p for p in pts if p[0] >= mid], key=lambda q: q[1])
    print('left peak %.2f right peak %.2f period_ms=%.3f' % (
        left[0], right[0], (right[0] - left[0]) / 56.75))
    lft = max([p for p in pts if p[0] < mid], key=lambda q: q[1])
    rgt = max([p for p in pts if p[0] >= mid], key=lambda q: q[1])
    print('troughs %.2f %.2f' % (lft[0], rgt[0]))
doc.close()
