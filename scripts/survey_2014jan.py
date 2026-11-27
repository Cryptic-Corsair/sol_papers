"""Survey the WPH01/01 January 2014 QP (P43112A) geometry for the solved-paper ink.

Dumps per page
  * dotted answer rows  (runs of '.' with x0 < 250)
  * dotted tail lines   (runs of '.' with x0 >= 250, after an '=' sign)
  * part labels (a) (b) (i) (ii) ... with y
  * '(N)' mark labels with y
  * printed answer-box squares on the MCQ pages (Q1-10)
  * key diagram anchors (dot on p15, arrows p17/p25, grid p26, table p28,
    ground line + bow + target on p13, building outline p17)
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2014-jan-qp.pdf'
doc = fitz.open(SRC)

def spans_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                out.append(s)
    return out

def dotted_rows(page):
    rows, tails = [], []
    for s in spans_of(page):
        t = s['text']
        if len(t) >= 8 and t.count('.') / len(t) > 0.8:
            (tails if s['bbox'][0] >= 250 else rows).append(
                (round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1), len(t)))
    return sorted(rows), sorted(tails)

print('==== dotted rows / tails per page ====')
for p in range(8, 29):
    page = doc[p]
    rows, tails = dotted_rows(page)
    if rows or tails:
        print(f'--- page idx {p} (printed {p+1})')
        if rows:
            print('  rows :', rows)
        if tails:
            print('  tails:', tails)

print('==== part labels and (N) marks ====')
import re
for p in range(8, 29):
    page = doc[p]
    hits = []
    for s in spans_of(page):
        t = s['text'].strip()
        if re.fullmatch(r'\(\d\)', t) and s['bbox'][0] > 380:
            hits.append(('marks', t, round(s['bbox'][0], 1), round(s['origin'][1], 1)))
        elif re.fullmatch(r'\((?:a|b|c|d)\)', t):
            hits.append(('part', t, round(s['bbox'][0], 1), round(s['origin'][1], 1)))
        elif re.fullmatch(r'\((?:i{1,3}|iv)\)', t):
            hits.append(('sub', t, round(s['bbox'][0], 1), round(s['origin'][1], 1)))
        elif 'Height above ground' in t or 'Work done =' in t or 'Resultant velocity' in t or 'Deceleration =' in t:
            hits.append(('tail', t, round(s['bbox'][0], 1), round(s['origin'][1], 1)))
    if hits:
        print(f'--- page idx {p}')
        for h in hits:
            print('   ', h)

print('==== MCQ answer boxes (pages 1-7) ====')
for p in range(1, 8):
    page = doc[p]
    boxes = []
    for d in page.get_drawings():
        r = d['rect']
        w, h = r.x1 - r.x0, r.y1 - r.y0
        if 7.5 < w < 11 and 7.5 < h < 11 and d['items'] and d['items'][0][0] == 're':
            boxes.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
    boxes.sort(key=lambda b: (b[1], b[0]))
    print(f'page idx {p}: {len(boxes)} boxes')
    for b in boxes:
        print('   ', b)

print('==== diagram anchors ====')
# p13 archer: ground line, bow, target
pg = doc[13]
print('--- p13 (archer) long horizontal lines')
for d in pg.get_drawings():
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            if abs(p1.y - p2.y) < 0.5 and abs(p2.x - p1.x) > 300:
                print('    line', [round(v, 1) for v in (p1.x, p1.y, p2.x, p2.y)])
print('    images:', [tuple(round(v, 1) for v in pg.get_image_bbox(im)) for im in pg.get_images(full=True)])

# p15 passenger dot
pg = doc[15]
print('--- p15 (passenger dot) filled circles')
for d in pg.get_drawings():
    r = d['rect']
    if 8 < r.width < 16 and 8 < r.height < 16 and d.get('fill'):
        print('    circle fill', d['fill'], [round(v, 1) for v in r])

# p17 burj: building outline bbox + wind arrows
pg = doc[17]
print('--- p17 (burj) drawings with arrows / curves')
for d in pg.get_drawings():
    r = d['rect']
    if r.x1 - r.x0 > 20 or r.y1 - r.y0 > 20:
        kinds = [it[0] for it in d['items']]
        print('    rect', [round(v, 1) for v in r], 'items', len(kinds), set(kinds))

# p25 iceberg fbd arrows
pg = doc[25]
print('--- p25 (iceberg fbd) lines in fbd region (y 700-950)')
for d in pg.get_drawings():
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            if 690 < p1.y < 960 and 690 < p2.y < 960 and abs(p2.x - p1.x) + abs(p2.y - p1.y) > 30:
                print('    line', [round(v, 1) for v in (p1.x, p1.y, p2.x, p2.y)])

# p26 vector grid
pg = doc[26]
print('--- p26 grid drawings')
seen = set()
for d in pg.get_drawings():
    r = d['rect']
    key = (round(r.x0), round(r.y0), round(r.x1), round(r.y1))
    if r.x1 - r.x0 > 100 and r.y1 - r.y0 > 50 and key not in seen:
        seen.add(key)
        print('    rect', key, 'items', len(d['items']), set(it[0] for it in d['items']))

# p28 table rules
pg = doc[28]
print('--- p28 table lines')
for d in pg.get_drawings():
    r = d['rect']
    if 60 < r.x0 < 120 and r.y1 - r.y0 > 10:
        print('    rect', [round(v, 1) for v in r], 'items', len(d['items']))

print('==== Q16(a) label lines (page idx 19) ====')
pg = doc[19]
for s in spans_of(pg):
    t = s['text']
    if t.strip() in ('a brittle material', 'a ductile material', 'the strongest material',
                     'the least stiff material', 'A', 'B', 'C'):
        print('   ', repr(t), round(s['bbox'][0], 1), round(s['origin'][1], 1))

print('==== Q5/Q6 graph anchors (page idx 4) ====')
pg = doc[4]
for s in spans_of(pg):
    t = s['text'].strip()
    if t in ('0', '2', '4', '6', '8', '10', '12', '14', '16', '18', '20') and s['bbox'][1] > 500:
        print('    xtick', t, round(s['bbox'][0], 1), round(s['origin'][1], 1))

print('==== p22 horizontal-displacement axes (for 17(a)(ii)) ====')
pg = doc[22]
for s in spans_of(pg):
    t = s['text'].strip()
    if t in ('0.00', '0.05', '0.10', '0.15', '0.20', '0.25', '0.0', '0.5', '1.0', '1.5', '2.0'):
        print('   ', t, round(s['bbox'][0], 1), round(s['origin'][1], 1))

print('==== p21 vertical graph axes (reading check) ====')
pg = doc[21]
for s in spans_of(pg):
    t = s['text'].strip()
    if t in ('0.0', '0.5', '1.0', '1.5', '2.0') and s['origin'][1] > 600:
        print('    xtick', t, round(s['bbox'][0], 1), round(s['origin'][1], 1))
