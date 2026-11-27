"""Survey geometry of wph12-2020-jan-qp.pdf: dotted rows, boxes, key anchors."""
import fitz

QP = '/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf'
doc = fitz.open(QP)


def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8


for pno in range(1, 20):  # pages 2..20 (0-indexed 1..19)
    page = doc[pno]
    print('===== PAGE %d =====' % (pno + 1))
    rows = {}
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text']
                if is_dots(t):
                    y = round(sp['origin'][1], 2)
                    x0 = round(sp['bbox'][0], 1)
                    x1 = round(sp['bbox'][2], 1)
                    key = (x0, y)
                    if key in rows:
                        rows[key] = (rows[key][0], max(rows[key][1], x1))
                    else:
                        rows[key] = (x0, x1)
    for (x0, y), (xa, xb) in sorted(rows.items(), key=lambda kv: kv[0][1]):
        print('  row y=%7.2f  x %.1f .. %.1f' % (y, xa, xb))
    # MCQ boxes
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    if boxes:
        print('  boxes:', boxes)
    # key text anchors (short labels of interest)
    wants = ('Wavelength', 'Speed =', 'Maximum energy', 'Work function', 'r =',
             'Internal resistance', 'Total charge', 'Power dissipated', 'Intensity',
             'Distance', 'A', 'B', 'deep', 'shallow', 'X', 'Y', 'Z', 'i', 'r',
             'length L', '(a)', '(b)', '(c)', '(i)', '(ii)', '(iii)', '(iv)',
             'Total for Question')
    seen = set()
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text'].strip()
                if t and len(t) < 42 and any(w in t for w in wants) and t not in seen:
                    x0, y0, x1, y1 = sp['bbox']
                    seen.add(t)
                    print('  txt  (%6.1f,%6.1f)-(%6.1f,%6.1f) %r' % (x0, y0, x1, y1, t[:40]))
