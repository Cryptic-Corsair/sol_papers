"""Focused extraction: MCQ box rects, curve beziers (p11, p13), ball diagram (p9)."""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2017-oct-qp.pdf'
doc = fitz.open(QP)

print('--- MCQ true checkbox rects (union per cluster) ---')
for pno in range(1, 7):
    smalls = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 5.0 <= r.width <= 9.5 and 5.0 <= r.height <= 9.5 and r.x0 > 60 and 150 < r.y0 < 720:
            smalls.append((round(r.x0, 2), round(r.y0, 2), round(r.width, 2), round(r.height, 2),
                           dr['type'], dr.get('fill'), dr.get('color')))
    # cluster by (x,y) within 2pt
    clusters = []
    for s in smalls:
        placed = False
        for c in clusters:
            if abs(c[0][0] - s[0]) < 2.5 and abs(c[0][1] - s[1]) < 2.5:
                c.append(s)
                placed = True
                break
        if not placed:
            clusters.append([s])
    print(f'page {pno+1}:')
    for c in clusters:
        x0 = min(s[0] for s in c); y0 = min(s[1] for s in c)
        x1 = max(s[0] + s[2] for s in c); y1 = max(s[1] + s[3] for s in c)
        print(f'   box ({round(x0,1)},{round(y0,1)}) - ({round(x1,1)},{round(y1,1)})  size {round(x1-x0,2)}x{round(y1-y0,2)}')

print('\n--- p11 (0-idx 10) loading curve bezier items ---')
for dr in doc[10].get_drawings():
    r = dr['rect']
    if r.width > 100 and r.height > 100 and 'c' in set(i[0] for i in dr['items']):
        print('curve drawing rect', r, 'width', dr.get('width'), 'color', dr.get('color'))
        for it in dr['items']:
            if it[0] == 'c':
                p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
                print('   c: (%.2f,%.2f) ctrl (%.2f,%.2f) ctrl (%.2f,%.2f) end (%.2f,%.2f)'
                      % (p0.x, p0.y, p1.x, p1.y, p2.x, p2.y, p3.x, p3.y))

print('\n--- p13 (0-idx 12) displacement curve bezier items ---')
for dr in doc[12].get_drawings():
    r = dr['rect']
    if 150 < r.width < 300 and 100 < r.height < 200:
        print('curve drawing rect', r, 'width', dr.get('width'))
        for it in dr['items']:
            if it[0] == 'c':
                p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
                print('   c: (%.2f,%.2f) ctrl (%.2f,%.2f) ctrl (%.2f,%.2f) end (%.2f,%.2f)'
                      % (p0.x, p0.y, p1.x, p1.y, p2.x, p2.y, p3.x, p3.y))

print('\n--- p9 (0-idx 8) part (b) diagram details ---')
for dr in doc[8].get_drawings():
    r = dr['rect']
    if r.y0 > 450 and (r.width > 10 or r.height > 10):
        items = dr['items']
        kinds = set(i[0] for i in items)
        print(f"kinds={kinds} rect=({round(r.x0,1)},{round(r.y0,1)},{round(r.x1,1)},{round(r.y1,1)}) n={len(items)}")
        for it in items[:8]:
            if it[0] == 'l':
                print(f"    l ({round(it[1].x,1)},{round(it[1].y,1)}) -> ({round(it[2].x,1)},{round(it[2].y,1)})")
            elif it[0] == 'c':
                print(f"    c ({round(it[1].x,1)},{round(it[1].y,1)}) ... ({round(it[4].x,1)},{round(it[4].y,1)})")
            elif it[0] == 're':
                print(f"    re {it[1]}")
