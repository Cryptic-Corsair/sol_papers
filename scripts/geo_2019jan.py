"""Precise geometry for Jan 2019 drawn ink:
- Q15 v-t graph axis calibration (page idx 11)
- Q16 F-x graph axis calibration (page idx 15)
- Q17(b)(i) free-body dot position (page idx 20)
"""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2019-jan-qp.pdf')


def spans(pno):
    out = []
    for b in qp[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                out.append((s['text'], s['bbox'], round(s['size'], 1)))
    return out


for pno, want in ((11, 'vt graph'), (15, 'Fx graph')):
    print(f'=== page idx {pno} ({want}) label spans ===')
    for t, bb, sz in spans(pno):
        st = t.strip()
        y0, y1, x0, x1 = bb[1], bb[3], bb[0], bb[2]
        if y1 < 380 and st and sz < 11:
            print(f'   {st!r:14} x0={x0:6.1f} y0={y0:6.1f} x1={x1:6.1f} y1={y1:6.1f}')

print()
for pno, want in ((11, 'vt graph'), (15, 'Fx graph')):
    print(f'=== page idx {pno} ({want}) tick dashes and axis lines ===')
    for d in qp[pno].get_drawings():
        r = d['rect']
        if r.y1 < 380 and (4 <= r.width <= 14 and r.height <= 2.2 or 4 <= r.height <= 14 and r.width <= 2.2):
            items = set(it[0] for it in d['items'])
            print(f'   tick rect=({r.x0:6.1f},{r.y0:6.1f},{r.x1:6.1f},{r.y1:6.1f}) w={r.width:5.1f} h={r.height:4.1f} {items}')
    # the big frame / axes
    for d in qp[pno].get_drawings():
        r = d['rect']
        if r.y1 < 380 and (r.width > 100 or r.height > 60):
            kinds = [it[0] for it in d['items']][:4]
            print(f'   BIG rect=({r.x0:6.1f},{r.y0:6.1f},{r.x1:6.1f},{r.y1:6.1f}) items={kinds} fill={d.get("fill")} color={d.get("color")}')

print()
print('=== page idx 20 free-body: dot + box ===')
for d in qp[20].get_drawings():
    r = d['rect']
    if r.y1 < 400:
        kinds = [it[0] for it in d['items']][:6]
        fills = d.get('fill')
        print(f'   rect=({r.x0:6.1f},{r.y0:6.1f},{r.x1:6.1f},{r.y1:6.1f}) w={r.width:6.1f} h={r.height:6.1f} items={kinds} fill={fills} color={d.get("color")}')
