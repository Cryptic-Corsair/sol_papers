"""Survey 2: diagram anchor spans + drawings on selected Jan 2022 QP pages."""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
doc = fitz.open(SRC)

PAGES = [2, 6, 11, 13, 15, 18, 21]   # p3 v-t, p7 beam, p12 freebody, p14 lift, p16 cylinder, p19 graph, p22 ramp

for p in PAGES:
    print(f'===== page idx {p} (paper p{p+1}) =====')
    spans = []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t:
                    spans.append((round(s['origin'][1], 1), round(s['origin'][0], 1), t[:28]))
    spans.sort()
    print('  TEXT:')
    for y, x, t in spans:
        if 40 < y < 780:
            print(f'    y={y:7.1f} x={x:6.1f} {t!r}')
    print('  DRAWINGS (lines/rects, first 40):')
    n = 0
    for d in doc[p].get_drawings():
        r = d['rect']
        if r.width < 1 and r.height < 1:
            continue
        kinds = ''.join(it[0] for it in d['items'])
        print(f'    type={d["type"]} rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) items={kinds[:8]}')
        n += 1
        if n >= 40:
            print('    ... more')
            break
