import fitz

QP = '/home/z/my-project/work/sources/wph01-2014-june-qp.pdf'
doc = fitz.open(QP)

print('==================== MCQ answer boxes (pages 2-8) ====================')
for p in range(1, 8):
    pg = doc[p]
    print(f'--- page {p+1} ---')
    for d in pg.get_drawings():
        for it in d['items']:
            if it[0] == 're':
                r = it[1]
                if 4 < r.width < 14 and 4 < r.height < 14:
                    print(f'  box rect x0={r.x0:6.1f} y0={r.y0:6.1f} x1={r.x1:6.1f} y1={r.y1:6.1f}')

print()
print('==================== page 17: sketch axes for Q15(b)(i) ====================')
pg = doc[16]
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t in ('Force', 'Acceleration') or (len(t) <= 2 and t):
                print(f'  text {t!r:14} bbox={[round(v,1) for v in s["bbox"]]}')
for d in pg.get_drawings():
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            if abs(p1.x - p2.x) > 60 or abs(p1.y - p2.y) > 60:
                print(f'  long line ({p1.x:6.1f},{p1.y:6.1f}) -> ({p2.x:6.1f},{p2.y:6.1f})')

print()
print('==================== page 20: beam diagram ====================')
pg = doc[19]
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and len(t) < 20 and ('steel' in t or 'concrete' in t or t in ('(a)', '(i)', '(ii)')):
                print(f'  text {t!r:12} bbox={[round(v,1) for v in s["bbox"]]}')
for d in pg.get_drawings():
    for it in d['items']:
        if it[0] == 'c':
            pts = [(round(p.x, 1), round(p.y, 1)) for p in it[1:]]
            print(f'  curve {pts}')
        elif it[0] == 'l':
            p1, p2 = it[1], it[2]
            if abs(p1.x - p2.x) > 15 or abs(p1.y - p2.y) > 15:
                print(f'  long line ({p1.x:6.1f},{p1.y:6.1f}) -> ({p2.x:6.1f},{p2.y:6.1f})')

print()
print('==================== page 25: FBD dot + W arrow ====================')
pg = doc[24]
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t == 'W':
                print(f'  text W bbox={[round(v,1) for v in s["bbox"]]}')
for d in pg.get_drawings():
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            print(f'  line ({p1.x:6.1f},{p1.y:6.1f}) -> ({p2.x:6.1f},{p2.y:6.1f})')
        elif it[0] == 'c':
            pts = [(round(p.x, 1), round(p.y, 1)) for p in it[1:]]
            xs = [p[0] for p in pts]
            if max(xs) - min(xs) < 12:  # small circle = dot
                print(f'  small curve xs=[{min(xs):.1f}..{max(xs):.1f}] ys=[{min(p[1] for p in pts):.1f}..{max(p[1] for p in pts):.1f}]')
