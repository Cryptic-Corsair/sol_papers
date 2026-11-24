"""Survey the January 2016 WPH01/01 QP + MS.

Dumps full text of both PDFs with page markers, collects the MCQ option
checkbox rectangles (small stroked squares) on every page, and prints the
dotted answer-row / tail geometry per page.
"""
import fitz

QP = '/home/z/my-project/work/sources/wph01-2016-jan-qp.pdf'
MS = '/home/z/my-project/work/sources/wph01-2016-jan-ms.pdf'

qp = fitz.open(QP)
ms = fitz.open(MS)

with open('/home/z/my-project/work/sources/qp_2016jan.txt', 'w') as f:
    for i, p in enumerate(qp):
        f.write(f'\n===== QP page {i+1} =====\n')
        f.write(p.get_text())
with open('/home/z/my-project/work/sources/ms_2016jan.txt', 'w') as f:
    for i, p in enumerate(ms):
        f.write(f'\n===== MS page {i+1} =====\n')
        f.write(p.get_text())

print('--- MCQ boxes (small stroked squares) ---')
for pno in range(1, 8):
    page = qp[pno]
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if dr['type'] == 's' and 5.5 < r.width < 13 and 5.5 < r.height < 13:
            boxes.append((round(r.x0, 1), round(r.y0, 1), round(r.width, 1), round(r.height, 1)))
    uniq = sorted(set(boxes))
    print(f'page {pno+1}: {len(uniq)} boxes')
    for b in uniq:
        print('   ', b)

print('\n--- dotted rows and tails per page ---')
def rows_of(pno):
    rows, tails = [], []
    for b in qp[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 250 else rows).append(round(s['origin'][1], 1))
    return sorted(rows), sorted(tails)

for p in range(len(qp)):
    r, t = rows_of(p)
    if r or t:
        print(f'page {p+1}: rows={r}')
        if t:
            print(f'          tails={t}')
