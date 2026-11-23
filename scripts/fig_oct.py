"""Figure geometry: Q16(b) axes (p17), Q17(a)(i) flare diagram (p20), Q19(b)(i) stress-strain graph (p25)."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-oct-qp.pdf')

def lines(pno, min_len=15):
    out = []
    for dr in d[pno].get_drawings():
        for item in dr['items']:
            if item[0] == 'l':
                p1, p2 = item[1], item[2]
                if abs(p1.x - p2.x) + abs(p1.y - p2.y) > min_len:
                    out.append((round(p1.x,1), round(p1.y,1), round(p2.x,1), round(p2.y,1)))
            elif item[0] == 'c':
                pass
    return out

def curves(pno):
    out = []
    for dr in d[pno].get_drawings():
        for item in dr['items']:
            if item[0] == 'c':
                p = [round(v,1) for pt in item[1:] for v in (pt.x, pt.y)]
                out.append(p)
    return out

for pno, name in ((15, 'Q16 graph page16'), (16, 'Q16(b) sketch axes p17'),
                  (19, 'Q17 flare diagram p20'), (24, 'Q19 stress-strain graph p25')):
    print(f'===== page {pno+1} {name} =====')
    L = lines(pno)
    for seg in L[:45]:
        print('  L', seg)
    if len(L) > 45: print(f'  ... {len(L)-45} more lines')
    C = curves(pno)
    print('  curves:', len(C))
    for c in C[:6]: print('   C', c[:12])

print('\n===== axis label text positions =====')
for pno in (15, 16, 19, 24):
    print(f'--- page {pno+1} ---')
    for b in d[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans']).strip()
            if txt and len(txt) < 30:
                x, y = round(l['spans'][0]['origin'][0],1), round(l['spans'][0]['origin'][1],1)
                print(f'  ({x},{y}) {txt}')
