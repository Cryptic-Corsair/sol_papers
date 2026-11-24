"""Check MCQ reason regions (x 408-551) for printed content; Q12 graph polyline points."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf')

MCQ = [
    ('Q1', 1, 182.5, 3), ('Q2', 1, 338.5, 3), ('Q3', 1, 518.5, 3),
    ('Q4', 2, 542.5, 3), ('Q5', 3, 222.0, 2), ('Q6', 3, 626.5, 3),
    ('Q7', 4, 374.5, 3), ('Q8', 5, 338.5, 4), ('Q9', 6, 134.5, 3),
    ('Q10', 6, 362.5, 3),
]
for name, pno, y0, n in MCQ:
    page = doc[pno]
    y1 = y0 + n * 12.6 + 6
    hits = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                r = fitz.Rect(s['bbox'])
                if r.x1 > 406 and r.y0 > y0 - 8 and r.y1 < y1:
                    hits.append(('span', round(r.x0,1), round(r.y0,1), s['text'][:40]))
    for d in page.get_drawings():
        r = d['rect']
        if r.x1 > 406 and r.y0 > y0 - 8 and r.y1 < y1 and r.width > 3 and r.height > 3:
            hits.append(('draw', round(r.x0,1), round(r.y0,1), d['type']))
    print(f'{name} idx{pno} y0={y0} n={n}: {"CLEAR" if not hits else hits}')

# Q12 graph: extract the data polyline points
page = doc[9]
for d in page.get_drawings():
    r = d['rect']
    if abs(r.x0 - 181.9) < 1 and abs(r.y0 - 449.1) < 1:
        pts = []
        for it in d['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if not pts or (pts[-1] != (round(p1.x,1), round(p1.y,1))):
                    pts.append((round(p1.x,1), round(p1.y,1)))
                pts.append((round(p2.x,1), round(p2.y,1)))
        print('\nQ12 curve polyline pts (first 40):')
        print(pts[:40])
        break

# crosses on graph (the plotted data crosses)
print('\nsmall stroke drawings on graph page (crosses):')
crosses = []
for d in page.get_drawings():
    r = d['rect']
    if r.width < 8 and r.height < 8 and d['type'] == 's' and r.x0 > 160 and r.y0 > 430:
        crosses.append((round((r.x0+r.x1)/2,1), round((r.y0+r.y1)/2,1)))
print(sorted(set(crosses)))
