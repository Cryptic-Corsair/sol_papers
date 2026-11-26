"""
Survey the January 2020 WPH11/01 question paper:
  * page count and page text per page (compact dump)
  * dotted answer row origins per page (the '.' spans)
  * MCQ option box rectangles (vector rects) with nearby option letters
Output: work/jan2020_survey.txt
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
OUT = '/home/z/my-project/work/jan2020_survey.txt'

def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

doc = fitz.open(SRC)
lines = []
lines.append('pages = %d' % len(doc))
for pno in range(len(doc)):
    page = doc[pno]
    lines.append('=' * 78)
    lines.append('PAGE %d  rect=%s' % (pno + 1, [round(v, 1) for v in page.rect]))
    txt = page.get_text()
    lines.append('--- text ---')
    for ln in txt.splitlines():
        s = ln.strip()
        if s:
            lines.append(s)
    rows = []
    tails = []
    for blk in page.get_text('dict')['blocks']:
        for ln2 in blk.get('lines', []):
            for sp in ln2['spans']:
                if is_dots(sp['text']):
                    (tails if sp['bbox'][0] >= 60 else rows).append(round(sp['origin'][1], 2))
    if rows:
        lines.append('dotted rows: %s' % sorted(rows))
    if tails:
        lines.append('tail rows (x>=60): %s' % sorted(tails))
    # MCQ boxes: small rects
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if 5 <= r.width <= 16 and 5 <= r.height <= 16:
            boxes.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
    if boxes:
        lines.append('small rects (possible MCQ boxes): %s' % boxes)

open(OUT, 'w').write('\n'.join(lines))
print('written', OUT, len(lines), 'lines')
