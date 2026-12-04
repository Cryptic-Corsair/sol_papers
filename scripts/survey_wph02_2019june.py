"""Survey the WPH02 June 2019 QP (P51605A) geometry for the solved-paper build.

Per page: dotted answer rows (clustered), MCQ boxes, question labels, and the
draw-space offset probe. Extra detail for the diagram pages:
  page 2  (idx 1): Q1 graphs + Q2 options
  page 3  (idx 2): Q3 graph options
  page 4  (idx 3): Q4 standing wave + Q5 polarising filters
  page 5  (idx 4): Q6 electron diffraction photo + Q7 diode circuit
  page 19 (idx 18): Q17 prism diagram (17(c)(ii) sketch goes here)
  page 21 (idx 20): Q18 circuit diagram (resistor value check)
  page 22 (idx 21): Q18(b) p.d.-time graph (start value for 18(b)(ii))
Also renders crops of every diagram to /tmp/wph02_2019june_crops/.
"""
import os

import fitz

SRC = 'work/sources/wph02-2019-june-qp.pdf'
CROPS = '/tmp/wph02_2019june_crops'
os.makedirs(CROPS, exist_ok=True)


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
                                 round(sp['bbox'][2], 1)))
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
                        '(a)', '(b)', '(c)', '(d)', '(i)', '(ii)', '(iii)',
                        '(iv)', '(v)'):
                    labels.append((t, round(y0, 1), round(x0, 1)))
    if rows or boxes or labels:
        print(f'--- page {pno+1} (idx {pno}) ---')
        if labels:
            print('  labels:', labels)
        if rows:
            print('  dot rows (y, x0, x1):', rows)
        if boxes:
            print('  boxes:', boxes)
doc.close()

# crops for visual reading
doc = fitz.open(SRC)
CROPSPEC = {
    'p2_q1_graphs':  (1, (45, 150, 560, 330)),
    'p2_q2_options': (1, (45, 330, 560, 480)),
    'p3_q3_graphs':  (2, (45, 120, 560, 420)),
    'p4_q4_wave':    (3, (45, 110, 560, 260)),
    'p4_q5_filters': (3, (45, 260, 560, 480)),
    'p5_q6_photo':   (4, (45, 110, 560, 330)),
    'p5_q7_circuit': (4, (45, 330, 560, 560)),
    'p19_prism':     (18, (45, 100, 560, 400)),
    'p21_circuit':   (20, (45, 100, 560, 330)),
    'p22_graph':     (21, (45, 140, 560, 560)),
}
for name, (pno, rect) in CROPSPEC.items():
    pix = doc[pno].get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(*rect))
    pix.save(f'{CROPS}/{name}.png')
print('crops written to', CROPS)
doc.close()
