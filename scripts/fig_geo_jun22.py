import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph11-2022-june-qp.pdf')

def dump_items(pno, filt):
    print(f'--- idx{pno} drawings ---')
    for d in doc[pno].get_drawings():
        r = d['rect']
        if filt(r):
            items = []
            for it in d['items'][:4]:
                kind = it[0]
                pts = []
                for obj in it[1:]:
                    if hasattr(obj, 'x'):
                        pts.append((round(obj.x, 1), round(obj.y, 1)))
                    elif hasattr(obj, 'point0') if hasattr(obj, 'point0') else False:
                        pts.append((round(obj.point0.x, 1), round(obj.point0.y, 1)))
                    elif isinstance(obj, fitz.Rect):
                        pts.append((round(obj.x0, 1), round(obj.y0, 1), round(obj.x1, 1), round(obj.y1, 1)))
                items.append((kind, pts))
            print(' ', d['type'], [round(v, 1) for v in r], items)

dump_items(8, lambda r: 150 < r.y0 < 500 and r.x0 > 200 and r.width < 100)

def dump_spans(pno, y0, y1, x0=0):
    print(f'--- idx{pno} spans y {y0}-{y1} ---')
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                y = s['origin'][1]; x = s['origin'][0]
                if y0 < y < y1 and x >= x0 and s['text'].strip():
                    out.append((round(y, 1), round(x, 1), s['text']))
    for o in sorted(out):
        print(' ', o)

dump_spans(8, 200, 300)
dump_spans(12, 100, 480, 60)
dump_spans(17, 300, 460, 60)
dump_spans(14, 170, 500, 60)

# curve objects on idx14 (the efficiency graph line)
print('--- idx14 long polylines (graph) ---')
for d in doc[14].get_drawings():
    r = d['rect']
    if r.y0 > 170 and r.y1 < 500:
        kinds = [it[0] for it in d['items']]
        pts = []
        for it in d['items']:
            for obj in it[1:]:
                if hasattr(obj, 'x'):
                    pts.append((round(obj.x, 1), round(obj.y, 1)))
        print(' ', d['type'], [round(v, 1) for v in r], 'nitems', len(d['items']), 'kinds', set(kinds))
        if len(pts) <= 14:
            print('    pts:', pts)
