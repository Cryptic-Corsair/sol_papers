"""Survey the WPH02 June 2017 QP (P48424A) geometry for the solved-paper build.

Per page: dotted answer rows (clustered), MCQ boxes, question labels, and the
draw-space offset probe. Extra detail for the three diagram pages:
  page 12 (idx 11): circuit diagram (Q14(b)(i) ammeter/voltmeter)
  page 13 (idx 12): V-I graph (Q14(c)(i) best fit line)
  page 16 (idx 15): electron path diagram (Q16(a)(ii))
"""
import fitz

SRC = 'work/sources/wph02-2017-june-qp.pdf'


def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.6


doc = fitz.open(SRC)

# draw-space probe
probe = fitz.open(SRC)
probe[5].insert_text((50, 50), 'QQZZQ', fontsize=6, fontname='helv')
seen = None
for blk in probe[5].get_text('dict')['blocks']:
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
                                 round(sp['bbox'][1], 1), round(sp['bbox'][2], 1)))
    rows.sort()
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    boxes.sort(key=lambda b: b[1])
    labels = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                x0, y0 = sp['bbox'][0], sp['bbox'][1]
                if (t in ('11', '12', '13', '14', '15', '16', '17', '18')
                        and x0 < 50) or t in (
                        '(a)', '(b)', '(c)', '(i)', '(ii)', '(iii)'):
                    labels.append((t, round(y0, 1), round(x0, 1)))
    if rows or boxes or labels:
        print(f'--- page {pno+1} ---')
        if labels:
            print('  labels:', labels)
        if rows:
            print('  dot rows (y, x0, y0, x1):', rows)
        if boxes:
            print('  boxes:', boxes)
doc.close()
