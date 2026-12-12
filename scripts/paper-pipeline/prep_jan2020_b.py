"""Refined prep: text-only right edges per MCQ block, best-fit line on p18,
tick positions on p10, and '=' spans near every tail."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

def spans(pno):
    out = []
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                out.append(sp)
    return out

print('--- text-only right edges per MCQ block ---')
BLOCKS = [
    (1, 'Q1', 190, 290), (1, 'Q2', 355, 450),
    (2, 'Q3', 340, 440),
    (3, 'Q4', 115, 210), (3, 'Q5', 450, 545),
    (4, 'Q6', 140, 300), (4, 'Q7', 450, 545),
    (5, 'Q8', 115, 280), (5, 'Q9', 555, 660),
    (6, 'Q10', 245, 340),
]
for pno, q, y0, y1 in BLOCKS:
    rows = []
    for sp in spans(pno):
        oy = sp['origin'][1]
        if y0 - 2 <= oy <= y1 + 2:
            rows.append((round(sp['bbox'][0], 1), round(sp['bbox'][2], 1), round(oy, 1), sp['text'][:40]))
    mx = max((r[1] for r in rows), default=0)
    print('  %s page %d y %d-%d: text right edge max = %.1f' % (q, pno + 1, y0, y1, mx))
    for r in sorted(rows, key=lambda t: -t[1])[:3]:
        print('      x %.0f-%.0f y %.0f  %r' % (r[0], r[1], r[2], r[3]))

print('--- p18 all drawings with a long diagonal line (best-fit line) ---')
for dr in doc[17].get_drawings():
    for it in dr['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 30 and dy > 30:
                print('  diagonal (%.1f,%.1f) -> (%.1f,%.1f)' % (p1.x, p1.y, p2.x, p2.y))

print('--- p10 ticks below the x axis (y 747.1) ---')
for dr in doc[9].get_drawings():
    r = dr['rect']
    if 220 <= r.x0 <= 390 and 600 <= r.y0 <= 760:
        for it in dr['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) < 1 and abs(p1.y - p2.y) < 8:
                    print('  tick at x=%.1f y %.1f->%.1f' % (p1.x, p1.y, p2.y))

print('--- = spans near tails (widened) ---')
TAILS = [(13, [616.17, 644.35]), (15, [539.61]), (16, [253.72, 691.56]), (18, [362.23]),
         (19, [522.14]), (20, [372.04]), (22, [529.68])]
for pno, ys in TAILS:
    for ty in ys:
        best = None
        for sp in spans(pno):
            oy = sp['origin'][1]
            if ty - 15 < oy < ty + 6 and '=' in sp['text'] and sp['bbox'][0] > 200:
                if best is None or sp['bbox'][2] > best[0]:
                    best = (sp['bbox'][2], sp['text'][:40])
        print('  page %d tail %.1f -> %s' % (pno + 1, ty, best))
