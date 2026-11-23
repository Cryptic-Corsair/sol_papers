"""Collect MCQ option boxes on pages 2-7 and locate sketch axes."""
import fitz

d = fitz.open('/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf')

for pno in range(1, 7):
    page = d[pno]
    boxes = []
    for dr in page.get_drawings():
        r = dr['rect']
        if dr['type'] == 's' and 6 < r.width < 12 and 6 < r.height < 12:
            boxes.append((round(r.x0, 1), round(r.y0, 1)))
    # dedupe by (x,y) rounding
    uniq = sorted(set(boxes))
    # group by x (option column) and cluster into questions by y gaps
    print(f'page {pno+1}: {len(uniq)} boxes ->', uniq[:40])
