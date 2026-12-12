"""Extract printed MCQ option-box rectangles from a WPH01 QP and check where
the solved-paper crosses land (for Jan 2018 diagnosis; reusable for June 2018)."""
import sys
import fitz

QP = '/home/z/my-project/work/sources/wph01-2018-jan-qp.pdf'
SOLVED = '/home/z/my-project/download/wph01-2018-jan-solved.pdf'

# Jan 2018 script MCQ entries: (page-idx, bx, by) hand-coded in make_solved_2018jan.py
SCRIPT_MCQ = [
    (1, 60.4, 290.4), (1, 60.4, 602.5),
    (2, 64.7, 218.5), (2, 64.7, 434.5), (2, 64.7, 578.5),
    (3, 60.4, 350.4), (3, 60.4, 614.5),
    (4, 64.7, 242.5), (4, 64.7, 470.5),
    (5, 60.4, 578.5),
]
ANSWERS = {1: 'D', 2: 'C', 3: 'D', 4: 'C', 5: 'A', 6: 'C', 7: 'B', 8: 'B', 9: 'C', 10: 'B'}

doc = fitz.open(QP)


def find_boxes(page):
    """Find small square vector rects (the printed answer boxes)."""
    boxes = []
    for d in page.get_drawings():
        r = d['rect']
        w, h = r.width, r.height
        if 5.5 <= w <= 13 and 5.5 <= h <= 13 and abs(w - h) < 2.5:
            boxes.append(fitz.Rect(r))
    return boxes


for pno, bx, by in SCRIPT_MCQ:
    page = doc[pno]
    boxes = find_boxes(page)
    # box that contains the script's box top-left point (cross is drawn at bx+3.15, by+3.15)
    cx, cy = bx + 3.15, by + 3.15
    hit = None
    best = 1e9
    for i, r in enumerate(boxes):
        if r.x0 - 2 <= cx and cx <= r.x1 + 2 and r.y0 - 2 <= cy and cy <= r.y1 + 2:
            d = abs((r.x0 + r.x1) / 2 - cx) + abs((r.y0 + r.y1) / 2 - cy)
            if d < best:
                best, hit = d, i
    print(f'page {pno+1} script box ({bx},{by}) cross({cx:.1f},{cy:.1f}) ->', end=' ')
    if hit is None:
        print('NO BOX FOUND nearby')
        # list all boxes sorted by y to see what's on the page
        for r in sorted(boxes, key=lambda r: r.y0):
            print(f'   box x0={r.x0:.1f} y0={r.y0:.1f} x1={r.x1:.1f} y1={r.y1:.1f}')
    else:
        r = boxes[hit]
        print(f'inside box x0={r.x0:.1f} y0={r.y0:.1f} x1={r.x1:.1f} y1={r.y1:.1f} '
              f'centre=({(r.x0+r.x1)/2:.1f},{(r.y0+r.y1)/2:.1f}) offset={best:.1f}pt')
