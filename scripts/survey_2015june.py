"""Survey June 2015 WPH01 QP geometry.

1. MCQ checkbox squares on pages 2-7 with option letters/text.
2. Dotted answer rows and = tails on pages 8-25.
3. Sketch axes (long printed lines) on pages 9, 11, 17, 24 and the rock
   diagram on page 12, the answer space on page 13.
4. Label spans needed for ink placement (X is / Y is / Z is, Work done =,
   Acceleration =, Height =, Speed =, Time taken =, Magnitude ...).
"""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2015-june-qp.pdf')

print('=== MCQ checkbox squares, pages 2-7 ===')
for p in range(1, 7):
    page = doc[p]
    boxes = []
    for d in page.get_drawings():
        r = d['rect']
        w, h = r.width, r.height
        if 6 < w < 14 and 6 < h < 14 and abs(w - h) < 1.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    boxes.sort(key=lambda b: (b[1], b[0]))
    print(f'page {p+1}: {len(boxes)} squares ->', boxes)

print()
print('=== option letter spans (A/B/C/D) pages 2-7 ===')
for p in range(1, 7):
    page = doc[p]
    spans = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t in ('A', 'B', 'C', 'D') and s['bbox'][0] < 100:
                    spans.append((t, round(s['bbox'][0], 1), round(s['origin'][1], 1)))
    print(f'page {p+1}:', spans)

print()
print('=== question number spans pages 2-7 ===')
for p in range(1, 7):
    page = doc[p]
    spans = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t.isdigit() and s['bbox'][0] < 45 and len(t) <= 2:
                    spans.append((t, round(s['origin'][1], 1)))
    print(f'page {p+1}:', spans)

print()
print('=== dotted rows and = tails, pages 8-25 ===')
for p in range(7, 25):
    rows, tails = [], []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    kind = 'tail' if s['bbox'][0] >= 250 else 'row'
                    (tails if kind == 'tail' else rows).append(
                        (round(s['origin'][1], 1), round(s['bbox'][0], 1),
                         round(s['bbox'][2], 1), len(t)))
    if rows or tails:
        print(f'--- page {p+1} ---')
        for r in sorted(rows):
            print('  row y=%s x0=%s x1=%s len=%s' % r)
        for r in sorted(tails):
            print('  TAIL y=%s x0=%s x1=%s len=%s' % r)

print()
print('=== long printed lines (axes etc) on sketch pages ===')
for p in (8, 10, 11, 12, 16, 23):
    page = doc[p]
    hlines, vlines = [], []
    for d in page.get_drawings():
        for item in d['items']:
            if item[0] == 'l':
                p1, p2 = item[1], item[2]
                if abs(p1.y - p2.y) < 0.7 and abs(p2.x - p1.x) > 90:
                    hlines.append((round(min(p1.x, p2.x), 1), round(max(p1.x, p2.x), 1), round(p1.y, 1)))
                if abs(p1.x - p2.x) < 0.7 and abs(p2.y - p1.y) > 90:
                    vlines.append((round(p1.x, 1), round(min(p1.y, p2.y), 1), round(max(p1.y, p2.y), 1)))
            elif item[0] == 're':
                r = item[1]
                if r.width > 90 and r.height > 60:
                    hlines.append(('RECT', round(r.x0, 1), round(r.y0, 1), round(r.width, 1), round(r.height, 1)))
    print(f'--- page {p+1} hlines ---')
    for h in sorted(set(hlines), key=lambda z: (z[-1] if isinstance(z[-1], float) else 0)):
        print('   ', h)
    print(f'    vlines:', sorted(set(vlines)))

print()
print('=== key label spans ===')
KEYS = ('X is', 'Y is', 'Z is', 'Work done =', 'Acceleration =', 'Height =',
        'Speed =', 'Time taken =', 'Magnitude of actual velocity',
        'Vertical acceleration', 'Vertical displacement', 'Distance travelled',
        'Stress', 'Strain', 'Extension / m', 'Applied force / kN', 'rock',
        'riverbank', 'Time', 'elastic deformation', 'plastic deformation')
for p in range(7, 25):
    found = []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                for k in KEYS:
                    if t.strip().startswith(k):
                        found.append((k, round(s['bbox'][0], 1), round(s['bbox'][2], 1), round(s['origin'][1], 1)))
    if found:
        print(f'page {p+1}:', found)
