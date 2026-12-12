"""Survey the WPH02 June 2015 QP (P44925A) geometry for the solved-paper build.

Per page: dotted answer rows, MCQ boxes, question labels, first words, and the
draw-space offset probe. Diagram pages get a drawings dump (line segments and
curves) plus numeric-ish span positions for axis calibration.
"""
import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2015-june.pdf'
GRAPH_PAGES = [7, 8, 11, 12, 15, 16, 19, 21, 24]   # Q12 axes+particles, Q16 map,
                                                   # Q18 table+grid, Q19 dish photo,
                                                   # Q21 ray diagrams (1-based)


def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.6


doc = fitz.open(SRC)

probe = fitz.open(SRC)
probe[6].insert_text((50, 50), 'QQZZQ', fontsize=6, fontname='helv')
seen = None
for blk in probe[6].get_text('dict')['blocks']:
    for ln in blk.get('lines', []):
        for s in ln['spans']:
            if s['text'] == 'QQZZQ':
                seen = s['origin']
print('probe origin:', seen, '=> DX,DY =', round(50 - seen[0], 3), round(50 - seen[1], 3))
probe.close()

for pno in range(len(doc)):
    page = doc[pno]
    rows = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    rows.append((round(sp['origin'][1], 2), round(sp['bbox'][0], 1),
                                 round(sp['bbox'][2], 1)))
    rows.sort()
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    boxes.sort(key=lambda b: b[1])
    labels = []
    head = page.get_text().strip().splitlines()[:2]
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                x0, y0 = sp['bbox'][0], sp['bbox'][1]
                if (t in ('11', '12', '13', '14', '15', '16', '17', '18', '19',
                          '20', '21') and x0 < 50) or t in (
                        '(a)', '(b)', '(c)', '(d)', '(i)', '(ii)', '(iii)', '(iv)'):
                    labels.append((t, round(y0, 1), round(x0, 1)))
    if rows or boxes or labels or pno in [g - 1 for g in GRAPH_PAGES]:
        print(f'--- page {pno+1} (idx {pno}) head={head} ---')
        if labels:
            print('  labels:', labels)
        if rows:
            print('  dot rows (y, x0, x1):', rows)
        if boxes:
            print('  boxes:', boxes)
        if pno in [g - 1 for g in GRAPH_PAGES]:
            segs = []
            for dr in page.get_drawings():
                r = dr['rect']
                n = len(dr.get('items', []))
                if n == 0:
                    continue
                kinds = ''.join(it[0] for it in dr.get('items', []))
                segs.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1),
                             round(r.y1, 1), n, kinds[:14]))
            print('  drawings (x0,y0,x1,y1,n,items):')
            for s in sorted(segs):
                print('   ', s)
            print('  numeric-ish spans (text, x0, y0):')
            out = []
            for blk in page.get_text('dict')['blocks']:
                for ln in blk.get('lines', []):
                    for sp in ln['spans']:
                        t = sp['text'].strip()
                        if t and any(c.isdigit() for c in t):
                            out.append((t[:16], round(sp['bbox'][0], 1),
                                        round(sp['bbox'][1], 1)))
            for o in sorted(out, key=lambda z: (z[2], z[1])):
                print('   ', o)
doc.close()
