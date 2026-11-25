"""Geometric survey of the Oct 2018 WPH01 QP for ink placement:
- dotted answer-row baselines ('.' spans) per page
- printed answer tails ('... = ' labels)
- MCQ option boxes + letters on Section A pages
- graph axes / picture regions (Q15(b), Q16(b)(i))
- free rectangles (drawings) that mark answer areas
"""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-oct-qp.pdf')


def spans(pno):
    out = []
    for b in qp[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                out.append((s['text'], s['bbox'], round(s['size'], 1), s['font']))
    return out


for pno in range(1, 22):
    page = qp[pno]
    print(f'\n================ QP PAGE {pno + 1} ================')
    dots, tails, labels = [], [], []
    for t, bb, sz, fn in spans(pno):
        st = t.strip()
        x0, y0, x1, y1 = bb
        if st and set(st) <= {'.'} and len(st) >= 20:
            dots.append((round(y0, 1), round(y1, 1), round(x0, 1), round(x1, 1)))
        elif ' = ' in t or t.strip().endswith('='):
            tails.append((t.strip()[:60], round(x0, 1), round(y0, 1), round(y1, 1)))
    if dots:
        print(' dotted rows (y0,y1,x0,x1):')
        ys = sorted(set(d[0] for d in dots))
        # cluster by y0
        rows = []
        for y in ys:
            grp = [d for d in dots if abs(d[0] - y) < 3]
            rows.append((round(min(g[0] for g in grp), 1), round(max(g[1] for g in grp), 1),
                         round(min(g[2] for g in grp), 1), round(max(g[3] for g in grp), 1)))
        for r in rows:
            print(f'   y0={r[0]:7.1f} y1={r[1]:7.1f} x0={r[2]:6.1f} x1={r[3]:7.1f}')
        print(f'   n_rows={len(rows)}  pitches=' +
              ', '.join(f'{rows[i + 1][0] - rows[i][0]:.1f}' for i in range(len(rows) - 1)))
    if tails:
        print(' tails/labels:')
        for t in tails:
            print(f'   {t}')

# MCQ boxes on pages 2-7 (idx 1..6)
print('\n================ MCQ BOXES ================')
for pno in range(1, 7):
    page = qp[pno]
    sp = spans(pno)
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if 5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5:
            merged = False
            for i, u in enumerate(rects):
                if abs(r.x0 - u.x0) < 2.5 and abs(r.y0 - u.y0) < 2.5:
                    if r.get_area() > u.get_area():
                        rects[i] = fitz.Rect(r)
                    merged = True
                    break
            if not merged:
                rects.append(fitz.Rect(r))
    out = []
    for r in rects:
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in sp if s[1][1] <= cy <= s[1][3] and s[1][0] > r.x1 - 1
                and s[0].strip() in ('A', 'B', 'C', 'D')]
        cand.sort(key=lambda s: s[1][0])
        if cand:
            out.append((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1), cand[0][0].strip()))
    out.sort(key=lambda t: (t[1], t[0]))
    print(f' page {pno + 1}: {len(out)} boxes -> {out}')

# graph/picture drawings on selected pages
print('\n================ DRAWINGS (axes / figures) ================')
for pno in (14, 16):
    page = qp[pno]
    print(f'--- page {pno + 1} ---')
    for d in page.get_drawings():
        r = d['rect']
        if r.width > 60 or r.height > 60:
            items = [it[0] for it in d['items']]
            print(f'  rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) w={r.width:.1f} h={r.height:.1f} items={items[:8]} fill={d.get("fill")} color={d.get("color")}')
