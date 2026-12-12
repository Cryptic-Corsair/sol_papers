"""Check Jan 2018 ink baseline convention vs dot rows; extract June 2018 figure geometry."""
import fitz

jan = fitz.open('/home/z/my-project/work/sources/wph01-2018-jan-qp.pdf')


def dot_rows(page):
    rows = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if len(t) >= 6 and set(t) <= {'.'}:
                    rows.append((round(s['bbox'][1], 1), round(s['bbox'][3], 1)))
    rows.sort()
    merged = []
    for y0, y1 in rows:
        if merged and abs(merged[-1][0] - y0) < 2.5:
            merged[-1] = (merged[-1][0], max(merged[-1][1], y1))
        else:
            merged.append((y0, y1))
    return merged


print('--- Jan 2018 page 7 (Q11 area) dot rows vs script baselines 207.0 / 235.2')
for y0, y1 in dot_rows(jan[6])[:4]:
    print(f'   y_top={y0} y_bot={y1}')
print('--- Jan 2018 page 9 tail 614.3 (Q12 "= ....")')
for y0, y1 in dot_rows(jan[8]):
    if y1 < 470:
        continue
    if y0 > 500 and y0 < 640:
        print(f'   y_top={y0} y_bot={y1}')

print()
print('=== June 2018 figures ===')
qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-june-qp.pdf')

# --- p9 (idx 8): v-t graph grid: find the plotting grid rect (mesh of lines)
print('p9 drawings with many segments (grid):')
for d in qp[8].get_drawings():
    if len(d['items']) > 30:
        print('   rect', d['rect'], 'items', len(d['items']), 'type', d['type'])

# axis text (0.50, 0.00, 0.7 etc.)
sp9 = []
for b in qp[8].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            sp9.append((round(s['bbox'][0], 1), round(s['bbox'][1], 1), round(s['bbox'][2], 1), s['text']))
print('p9 numeric labels near graph (x<520, y<430):')
for x0, y0, x1, t in sorted(sp9, key=lambda v: (v[1], v[0])):
    if y0 < 430 and any(c.isdigit() for c in t):
        print(f'   ({x0},{y0})-({x1}) {t!r}')

# --- p12 (idx 11): path curves + X + answer dot
print('p12 filled dots / curves:')
for d in qp[11].get_drawings():
    r = d['rect']
    if d['type'] == 'f' and r.width < 10 and r.height < 10:
        print('   filled dot', r)
for d in qp[11].get_drawings():
    if d['type'] == 's' and len(d['items']) <= 8:
        r = d['rect']
        if 150 < r.x0 and r.width > 120 and 200 < r.y0 < 400:
            print('   stroke', r, 'items', len(d['items']))

# --- p16 (idx 15): sketch axes
print('p16 axis lines (long strokes):')
for d in qp[15].get_drawings():
    r = d['rect']
    if d['type'] == 's' and (r.width > 100 or r.height > 100):
        print('   ', r, 'items', len(d['items']))

# --- p18 (idx 17): flow diagrams
print('p18 strokes in diagram area (y<450):')
seen = []
for d in qp[17].get_drawings():
    r = d['rect']
    if r.y1 < 460 and (r.width > 8 or r.height > 8):
        seen.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1),
                     len(d['items']), d['type']))
for v in sorted(seen, key=lambda v: (v[1], v[0])):
    print('   ', v)
