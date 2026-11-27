"""Second survey pass: diagram anchors needed for ink placement."""
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2014-jan-qp.pdf'
doc = fitz.open(SRC)

def spans(p):
    out = []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            out.extend(l['spans'])
    return out

print('=== p15 passenger FBD: all drawings y 550-750 ===')
for d in doc[15].get_drawings():
    r = d['rect']
    if 550 < r.y0 < 750 and r.width < 200 and r.height < 200:
        print('   rect', [round(v, 1) for v in r], 'fill', d.get('fill'),
              'types', set(it[0] for it in d['items']), 'n', len(d['items']))

print('=== p25 iceberg FBD: all drawings y 360-540, x 180-420 ===')
for d in doc[25].get_drawings():
    r = d['rect']
    if 360 < r.y0 < 560 and 150 < r.x0 < 450:
        segs = []
        for it in d['items']:
            if it[0] == 'l':
                segs.append(('l', [round(v, 1) for v in (*it[1], *it[2])]))
            elif it[0] == 'c':
                segs.append(('c', [round(v, 1) for v in (*it[1], *it[4])]))
            elif it[0] == 'qu':
                segs.append(('qu', [round(v, 1) for v in (*it[1].ul, *it[1].lr, *it[2], *it[3])]))
        print('   rect', [round(v, 1) for v in r], 'fill', d.get('fill'), segs[:4], 'n', len(d['items']))

print('=== p26 vector grid region: drawings y 490-680 x 140-490 ===')
segs = []
for d in doc[26].get_drawings():
    r = d['rect']
    if 480 < r.y0 < 700 and 100 < r.x0 < 500:
        for it in d['items']:
            if it[0] == 'l':
                segs.append((round(it[1].x, 1), round(it[1].y, 1), round(it[2].x, 1), round(it[2].y, 1)))
print('   n line segments', len(segs))
if segs:
    xs = sorted(set(round(s[0], 1) for s in segs))
    ys = sorted(set(round(s[1], 1) for s in segs))
    print('   sample x coords', xs[:12], '...', xs[-4:])
    print('   sample y coords', ys[:12], '...', ys[-4:])
print('   North label spans:', [(s['text'], round(s['bbox'][0],1), round(s['origin'][1],1)) for s in spans(26) if 'North' in s['text']])

print('=== p26 grid region text (drag/tug labels) ===')
for s in spans(26):
    if s['bbox'][1] > 480 and s['bbox'][0] < 200:
        t = s['text'].strip()
        if t:
            print('   ', repr(t), round(s['bbox'][0], 1), round(s['origin'][1], 1))

print('=== p28 table: text spans y 100-350 ===')
for s in spans(28):
    y = s['origin'][1]
    if 100 < y < 350:
        print('   ', repr(s['text']), round(s['bbox'][0], 1), round(y, 1))
print('--- p28 all drawing lines/rects y 100-360')
for d in doc[28].get_drawings():
    r = d['rect']
    if 100 < r.y0 < 360:
        kinds = []
        for it in d['items']:
            if it[0] == 'l':
                kinds.append(('l', round(it[1].x,1), round(it[1].y,1), round(it[2].x,1), round(it[2].y,1)))
            elif it[0] == 're':
                kinds.append(('re', [round(v,1) for v in it[1]]))
        print('   ', [round(v,1) for v in r], kinds)

print('=== p13 archer/target drawings y 50-190 (excluding border) ===')
for d in doc[13].get_drawings():
    r = d['rect']
    if 45 < r.y0 < 195 and not (r.x0 < 40):
        kinds = set(it[0] for it in d['items'])
        print('   rect', [round(v, 1) for v in r], 'types', kinds, 'n', len(d['items']))

print('=== p17 building outline curve points (first/last) ===')
for d in doc[17].get_drawings():
    r = d['rect']
    if 290 < r.x0 < 310 and 195 < r.y0 < 215:
        pts = []
        for it in d['items']:
            if it[0] == 'c':
                pts.append((round(it[1].x,1), round(it[1].y,1)))
            elif it[0] == 'l':
                pts.append((round(it[1].x,1), round(it[1].y,1)))
        print('   outline pts', pts[:6], '...', pts[-3:])
        print('   arrow heads on wind lines: rects in 270-300 x 220-320')
        for d2 in doc[17].get_drawings():
            r2 = d2['rect']
            if 265 < r2.x0 < 310 and 215 < r2.y0 < 320 and r2.width < 12:
                print('      small', [round(v,1) for v in r2], set(it[0] for it in d2['items']))

print('=== p4 v-t curve ===')
for d in doc[4].get_drawings():
    r = d['rect']
    if r.width > 200 and 200 < r.y0 < 560:
        pts = []
        for it in d['items']:
            if it[0] == 'l':
                pts.append((round(it[1].x,1), round(it[1].y,1)))
        print('   rect', [round(v,1) for v in r], 'line pts', pts[:10])
print('   p4 axis labels:')
for s in spans(4):
    t = s['text'].strip()
    if t and (s['bbox'][0] < 110 or 550 < s['bbox'][0]) and 200 < s['origin'][1] < 620:
        print('   ', repr(t), round(s['bbox'][0],1), round(s['origin'][1],1))

print('=== p2 Q3 option formulas (spans y 300-520) ===')
for s in spans(2):
    y = s['origin'][1]
    if 290 < y < 530:
        print('   ', repr(s['text']), round(s['bbox'][0],1), round(y,1))

print('=== p5 Q7 option formulas (spans y 110-330) ===')
for s in spans(5):
    y = s['origin'][1]
    if 100 < y < 340 and s['bbox'][0] < 350:
        print('   ', repr(s['text']), round(s['bbox'][0],1), round(y,1))

print('=== p22 y-axis labels of horizontal displacement graph ===')
for s in spans(22):
    t = s['text'].strip()
    if t.startswith('0.') and s['bbox'][0] < 190 and s['origin'][1] > 300:
        print('   ', repr(t), round(s['bbox'][0],1), round(s['origin'][1],1))
