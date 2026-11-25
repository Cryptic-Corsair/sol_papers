"""Follow-up geometry for June 2017 (P48421A).

a  exact MCQ box dims
b  Q11(a) graph axes (page 8, 0-idx 7)
c  Q16(a) graph paper grid (page 16, 0-idx 15)
d  Q16(b)(i) free-body diagram (page 17, 0-idx 16) drawings near y 250-400
e  Q18(b) tail line on page 22 (0-idx 21) y 350-385
f  Q14(b) diagram positions page 13 (0-idx 12)
g  page 10 (0-idx 9) Q13 stem rows
h  MS example graphs render for Q11(a)
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2017-june-qp.pdf'
doc = fitz.open(QP)

print('--- a: MCQ box dims (page 2 first box) ---')
for dr in doc[1].get_drawings():
    r = dr['rect']
    if 194 <= r.y0 <= 196 or 242 <= r.y0 <= 244:
        print('   ', dr['type'], [round(v, 2) for v in (r.x0, r.y0, r.x1, r.y1)])

print('\n--- b: Q11(a) axes drawings (page 8, 0-idx 7) ---')
for dr in doc[7].get_drawings():
    r = dr['rect']
    if 200 < r.y0 < 390 and r.x0 < 500:
        print('   ', dr['type'], [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)])

print('\n--- c: Q16(a) page 16 drawings count by type ---')
from collections import Counter
c = Counter(dr['type'] for dr in doc[15].get_drawings())
print('   ', dict(c))
allr = [dr['rect'] for dr in doc[15].get_drawings()]
print('   total rects', len(allr))
xs = [r.x0 for r in allr]
ys = [r.y0 for r in allr]
xe = [r.x1 for r in allr]
ye = [r.y1 for r in allr]
print('   extent x', round(min(xs), 1), round(max(xe), 1), 'y', round(min(ys), 1), round(max(ye), 1))
print('   images:', doc[15].get_images())
# sample of drawings between the stem and the answer lines (y 300-740)
mid = [r for r in allr if 300 < r.y0 < 745]
print('   drawings in graph area:', len(mid))
if mid:
    print('   graph area x', round(min(r.x0 for r in mid), 1), round(max(r.x1 for r in mid), 1),
          'y', round(min(r.y0 for r in mid), 1), round(max(r.y1 for r in mid), 1))
    for r in sorted(mid, key=lambda r: (r.y0, r.x0))[:6]:
        print('     ', [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)])
    for r in sorted(mid, key=lambda r: (r.y0, r.x0))[-6:]:
        print('     ', [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)])

print('\n--- d: Q16(b)(i) free body drawings (page 17, 0-idx 16) ---')
for dr in doc[16].get_drawings():
    r = dr['rect']
    if 100 < r.y0 < 500:
        print('   ', dr['type'], [round(v, 1) for v in (r.x0, r.y0, r.x1, r.y1)])

print('\n--- e: Q18(b) tail (page 22, 0-idx 21) spans y 350-390 ---')
for b in doc[21].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text']
            if t.strip() and 350 < s['origin'][1] < 390:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- f: Q14(b) diagram (page 13, 0-idx 12) spans y<420 ---')
for b in doc[12].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and s['origin'][1] < 420:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:50]!r}")

print('\n--- g: page 10 (0-idx 9) Q13 spans ---')
for b in doc[9].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t and 60 < s['origin'][1] < 490:
                print(f"   y={round(s['origin'][1],1)} x={round(s['bbox'][0],1)}-{round(s['bbox'][2],1)} {t[:60]!r}")

print('\n--- h: render MS page 8 (Q11a example graph) ---')
ms = fitz.open('/home/z/my-project/work/sources/wph01-2017-june-ms.pdf')
p = ms[7]
pix = p.get_pixmap(dpi=110, clip=fitz.Rect(30, 60, 560, 420))
pix.save('/home/z/my-project/work/sources/ms_p8_q11a.png')
print('   saved ms_p8_q11a.png', pix.width, pix.height)
p = ms[11]
pix = p.get_pixmap(dpi=110, clip=fitz.Rect(30, 60, 560, 560))
pix.save('/home/z/my-project/work/sources/ms_p12_q16a.png')
print('   saved ms_p12_q16a.png (Q16 example diagram)')
