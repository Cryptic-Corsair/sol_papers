"""Reconstruct Q5/Q9/Q10 graphs in their regions only."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

def segs(pno, ymin, ymax):
    out = []
    for dr in d[pno].get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if ymin <= a.y <= ymax and (abs(b.x-a.x) + abs(b.y-a.y)) > 6 and a.x < 570:
                    out.append((round(a.x,1), round(a.y,1), round(b.x,1), round(b.y,1)))
    return sorted(set(out))

print('=== page 4 (Q5) graphs region y 200-420 ===')
for s in segs(3, 200, 420): print(' ', s)
print('labels:')
for w in d[3].get_text('words'):
    if 200 < w[1] < 420 and w[4] in ('object','P','Q','v','/','m','s−1','t','/','s','1','0','−1','2','3','4'):
        print(f"  '{w[4]}' ({w[0]:.0f},{w[1]:.0f})")

print('\n=== page 6 (Q9) curve region y 130-330 ===')
for s in segs(5, 130, 330): print(' ', s)
print('PQR labels + Force/Extension:')
for w in d[5].get_text('words'):
    if 130 < w[1] < 330 and w[4] in ('P','Q','R','Force','Extension'):
        print(f"  '{w[4]}' ({w[0]:.0f},{w[1]:.0f})")

print('\n=== page 7 (Q10) curve region y 70-240 ===')
for s in segs(6, 70, 240): print(' ', s)
