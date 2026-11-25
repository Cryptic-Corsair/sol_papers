"""Inspect Jan 2015 QP geometry - MCQ boxes, rows, tails, tables."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2015-jan-qp.pdf')

print('--- MCQ checkbox squares (pages 1-5) ---')
for p in range(1, 6):
    page = doc[p]
    boxes = []
    for d in page.get_drawings():
        r = d['rect']
        w, h = r.width, r.height
        if 6 < w < 14 and 6 < h < 14 and w == h:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    boxes.sort(key=lambda b: (b[1], b[0]))
    print(f'page {p+1}: {len(boxes)} small squares ->', boxes)

print()
print('--- dotted answer rows and = tails (pages 6-22) ---')
for p in range(6, 23):
    rows, tails = [], []
    for b in doc[p].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    kind = 'tail' if s['bbox'][0] >= 250 else 'row'
                    (tails if kind == 'tail' else rows).append(
                        (round(s['origin'][1], 1), round(s['bbox'][0], 1), round(s['bbox'][2], 1), len(t)))
    if rows or tails:
        print(f'--- page {p+1} ---')
        for r in sorted(rows):
            print('  row y=%s x0=%s x1=%s len=%s' % r)
        for r in sorted(tails):
            print('  TAIL y=%s x0=%s x1=%s len=%s' % r)
