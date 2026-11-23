"""Dump line/curve segments in diagram regions for annotation anchoring."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2021-june-qp.pdf')

def segs(pno, x0, y0, x1, y1, minlen=8):
    out = []
    for d in doc[pno].get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if x0 <= min(a.x, b.x) and max(a.x, b.x) <= x1 and y0 <= min(a.y, b.y) and max(a.y, b.y) <= y1:
                    if abs(a.x - b.x) + abs(a.y - b.y) > minlen:
                        out.append(('l', round(a.x, 1), round(a.y, 1), round(b.x, 1), round(b.y, 1)))
            elif it[0] == 'c':
                pass
    return out

print('--- p10 Q12 track (region 100-500, 105-215) ---')
for s in segs(9, 100, 105, 500, 215):
    print('  ', s)

print('--- p14 Q14 ramp (region 70-530, 145-290) ---')
for s in segs(13, 70, 145, 530, 290):
    print('  ', s)

print('--- p18 Q16 dragster (region 100-505, 125-305) ---')
for s in segs(17, 100, 125, 505, 305):
    print('  ', s)

print('--- p20 Q17 pulley (region 160-400, 90-305) ---')
for s in segs(19, 160, 90, 400, 305):
    print('  ', s)

print('--- p22 Q18 graph: non-grid strokes in 120-510, 140-400 ---')
for d in doc[21].get_drawings():
    r = d['rect']
    if r.x0 < 125 or r.y0 < 135 or r.y1 > 400 or r.x1 > 512:
        continue
    kinds = [it[0] for it in d['items']]
    if all(k == 'l' for k in kinds):
        pts = [it[1] for it in d['items'] if it[0] == 'l'] + [d['items'][-1][2]]
        print('  stroke:', [(round(p.x, 1), round(p.y, 1)) for p in pts][:12])
