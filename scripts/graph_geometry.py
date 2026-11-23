"""Reconstruct Q5 v-t graphs, Q9 F-x curve + P/Q/R labels, Q10 curve from vectors."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

def lines(pno, filter_fn):
    out = []
    for dr in d[pno].get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if filter_fn(p1, p2):
                    out.append((round(p1.x,1), round(p1.y,1), round(p2.x,1), round(p2.y,1)))
            elif it[0] == 'c':
                p1, p4 = it[1], it[4]
                out.append(('c', round(p1.x,1), round(p1.y,1), round(p4.x,1), round(p4.y,1)))
    return out

print('=== page 4 (Q5): non-axis line segments ===')
seg = lines(3, lambda a, b: abs(b.y - a.y) > 3 or abs(b.x - a.x) > 3)
for s in seg: print(' ', s)

print('\n=== page 6 (Q9): curve segments ===')
seg = lines(5, lambda a, b: abs(b.y - a.y) > 3 or abs(b.x - a.x) > 3)
for s in seg[:30]: print(' ', s)
print('P/Q/R label positions:')
for w in d[5].get_text('words'):
    if w[4] in ('P', 'Q', 'R') and w[1] > 200:
        print(f'  {w[4]} at ({w[0]:.0f},{w[1]:.0f})')

print('\n=== page 7 (Q10): curve segments ===')
seg = lines(6, lambda a, b: abs(b.y - a.y) > 3 or abs(b.x - a.x) > 3)
for s in seg[:30]: print(' ', s)

print('\n=== page 5 (Q6): fraction option internals (text near boxes) ===')
p5 = d[4]
for b in p5.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            x0, y0 = s['bbox'][0], s['bbox'][1]
            if 100 < y0 < 330 and s['text'].strip():
                print(f"  y={y0:.0f} x={x0:.0f} size={s['size']:.1f} '{s['text'][:24]}'")
