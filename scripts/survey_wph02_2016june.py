"""Survey WPH02 June 2016 geometry: dotted rows, MCQ boxes, tails per page."""
import fitz

QP = '/home/z/my-project/work/sources/wph02-2016-june-qp.pdf'
doc = fitz.open(QP)


def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8


for pno in range(len(doc)):
    page = doc[pno]
    rows = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    x0, y0, x1, y1 = sp['bbox']
                    rows.append((round(sp['origin'][1], 2), round(x0, 1), round(x1, 1), len(sp['text'])))
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    print(f'--- page {pno+1} (idx {pno}) ---')
    if rows:
        print('  dot rows (y, x0, x1, len):')
        for r in sorted(rows):
            print('   ', r)
    if boxes:
        print('  boxes (x0, y0):', sorted(boxes, key=lambda b: b[1]))
