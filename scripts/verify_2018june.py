"""QA for wph01-2018-june-solved.pdf:
1. MCQ: locate every drawn cross, match it to the nearest printed box in the QP,
   verify (a) the cross is centred in that box, (b) the box's option letter equals
   the mark-scheme answer, (c) exactly 10 crosses exist.
2. Ink hygiene: bounds and printed-text collisions (like collide_2018jan.py).
"""
import fitz

SOLVED = '/home/z/my-project/download/wph01-2018-june-solved.pdf'
QP = '/home/z/my-project/work/sources/wph01-2018-june-qp.pdf'
MS_ANSWERS = {1: 'D', 2: 'C', 3: 'C', 4: 'C', 5: 'B', 6: 'D', 7: 'C', 8: 'C', 9: 'A', 10: 'C'}
INKFONTS = ('LXGWWenKai-Medium', 'LXGWWenKai-Regular')

qp = fitz.open(QP)
doc = fitz.open(SOLVED)
issues = 0

# ---- 1. MCQ crosses ----
def printed_boxes(pno):
    """Deduplicated printed option boxes on a QP page with their option letters."""
    page = qp[pno]
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        merged = False
        for i, u in enumerate(rects):
            if abs(r.x0 - u[0].x0) < 2.5 and abs(r.y0 - u[0].y0) < 2.5:
                if r.get_area() > u[0].get_area():
                    rects[i] = (fitz.Rect(r), u[1])
                merged = True
                break
        if not merged:
            rects.append((fitz.Rect(r), None))
    out = []
    for r, _ in rects:
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in spans if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        letter = cand[0]['text'].strip() if cand else '?'
        out.append((fitz.Rect(r), letter))
    return out

# collect drawn crosses: pairs of ink-coloured line segments on the MCQ pages
MCQ_PAGE_IDX = [1, 2, 3, 4, 5]
crosses = []
for pno in MCQ_PAGE_IDX:
    segs = []
    for d in doc[pno].get_drawings():
        col = d.get('color')
        if col and abs(col[0] - 0.078) < 0.02 and abs(col[1] - 0.161) < 0.02:
            for it in d['items']:
                if it[0] == 'l':
                    p1, p2 = it[1], it[2]
                    dx, dy = abs(p1.x - p2.x), abs(p1.y - p2.y)
                    if 4.0 < dx < 8.0 and 4.0 < dy < 8.0:   # diagonal cross arm
                        segs.append(((p1.x + p2.x) / 2, (p1.y + p2.y) / 2))
    # a cross = two diagonal segments with the same centre
    used = [False] * len(segs)
    for i, s1 in enumerate(segs):
        if used[i]:
            continue
        for j in range(i + 1, len(segs)):
            if used[j]:
                continue
            s2 = segs[j]
            if abs(s1[0] - s2[0]) < 1.2 and abs(s1[1] - s2[1]) < 1.2:
                crosses.append((pno, s1[0], s1[1]))
                used[i] = used[j] = True
                break
print(f'crosses found: {len(crosses)}')
if len(crosses) != 10:
    issues += 1
    print('  !! expected 10 crosses')

# order crosses by page then y -> question number
crosses.sort(key=lambda c: (c[0], c[1]))
qmap = {1: [1, 2, 3], 2: [4, 5], 3: [6, 7], 4: [8, 9], 5: [10]}
qnums = []
for pno, cx, cy in crosses:
    qnums.append((qmap[pno][0] if True else 0, pno, cx, cy))
# build question numbers by counting crosses per page in order
per_page = {}
for pno, cx, cy in crosses:
    per_page.setdefault(pno, []).append((cy, cx))
qorder = []
for pno in MCQ_PAGE_IDX:
    for _ in sorted(per_page.get(pno, [])):
        qorder.append(qmap[pno][0])
        qmap[pno] = qmap[pno][1:]

for qn, (pno, cx, cy) in zip(qorder, crosses):
    boxes = printed_boxes(pno)
    best, bd = None, 1e9
    for r, letter in boxes:
        bx, by = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        d = abs(bx - cx) + abs(by - cy)
        if d < bd:
            bd, best = d, (r, letter)
    r, letter = best
    ok_letter = letter == MS_ANSWERS[qn]
    ok_centre = bd < 1.0
    status = 'OK ' if (ok_letter and ok_centre) else 'FAIL'
    print(f'  Q{qn:<3} cross({cx:6.1f},{cy:6.1f}) box letter={letter} '
          f'centre offset={bd:.2f}pt expect={MS_ANSWERS[qn]} {status}')
    if not (ok_letter and ok_centre):
        issues += 1

# ---- 2. ink hygiene ----
def spans(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                out.append(s)
    return out

inkcount = 0
for pno in range(1, doc.page_count - 1):
    isp = [s for s in spans(pno) if s['font'] in INKFONTS]
    inkcount += len(isp)
    psp = [s for s in spans(pno)
           if s['font'] not in INKFONTS and set(s['text'].strip()) != {'.'}]
    for a in isp:
        ra = fitz.Rect(a['bbox'])
        if ra.x1 > 553 or ra.y1 > 796 or ra.x0 < 30:
            print(f'p{pno+1} ink out of bounds: {a["text"][:40]!r} bbox={ra}')
            issues += 1
        for b in psp:
            rb = fitz.Rect(b['bbox'])
            inter = ra & rb
            if not inter.is_empty and inter.width > 2 and inter.height > 3:
                print(f'p{pno+1} OVERLAP ink {a["text"][:36]!r} vs print {b["text"][:36]!r} at {inter}')
                issues += 1
print('total ink spans:', inkcount)
print('ISSUES:', issues)
