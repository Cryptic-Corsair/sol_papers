"""Survey the January 2019 WPH01/01 QP and MS: structure, questions, marks,
MCQ answers, and where Section B answer spaces sit (page, dotted rows)."""
import fitz
import re

qp = fitz.open('/home/z/my-project/work/sources/wph01-2019-jan-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph01-2019-jan-ms.pdf')

print('=== QP page count:', qp.page_count, ' MS page count:', ms.page_count)

tqp = ''.join(p.get_text() for p in qp)
tms = ''.join(p.get_text() for p in ms)

print('\n=== identity ===')
print('P55464A in QP:', 'P55464A' in tqp, '| WPH01/01 in QP:', 'WPH01/01' in tqp)
print('date in QP:', 'Thursday 10 January 2019' in tqp)
print('MS code:', re.findall(r'Publications Code (WPH01_\d+_MS_\d+)', tms))

print('\n=== Total-for-question lines in QP ===')
for m in re.finditer(r'Total for Question (\d+) = (\d+) mark', tqp):
    print(f'  Q{m.group(1)}: {m.group(2)} marks')

print('\n=== MCQ answers in MS ===')
seq = re.findall(r'The only correct answer is ([A-D])', tms)
print('  ', {i + 1: a for i, a in enumerate(seq)}, 'count', len(seq))

print('\n=== dotted rows per page ===')


def spans(pno):
    out = []
    for b in qp[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                out.append((s['text'], s['bbox'], round(s['size'], 1), s['font']))
    return out


for pno in range(5, 23):
    page = qp[pno]
    dots, tails = [], []
    for t, bb, sz, fn in spans(pno):
        st = t.strip()
        x0, y0, x1, y1 = bb
        if st and set(st) <= {'.'} and len(st) >= 20:
            dots.append((round(y0, 1), round(y1, 1), round(x0, 1), round(x1, 1)))
        elif ' = ' in t or t.strip().endswith('='):
            tails.append((t.strip()[:60], round(x0, 1), round(y0, 1), round(y1, 1)))
    if not dots and not tails:
        continue
    print(f'\n--- QP PAGE {pno + 1} (idx {pno}) ---')
    if dots:
        ys = sorted(set(d[0] for d in dots))
        rows = []
        for y in ys:
            grp = [d for d in dots if abs(d[0] - y) < 3]
            rows.append((round(min(g[0] for g in grp), 1), round(max(g[1] for g in grp), 1),
                         round(min(g[2] for g in grp), 1), round(max(g[3] for g in grp), 1)))
        for r in rows:
            print(f'   dot row y0={r[0]:7.1f} y1={r[1]:7.1f} x0={r[2]:6.1f} x1={r[3]:7.1f}')
        print('   pitches=' + ', '.join(f'{rows[i + 1][0] - rows[i][0]:.1f}' for i in range(len(rows) - 1)))
    if tails:
        print(' tails/labels:')
        for t in tails:
            print(f'   {t}')

print('\n================ MCQ BOXES ================')
for pno in range(1, 6):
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
    print(f' page idx {pno} (page {pno + 1}): {len(out)} boxes -> {out}')

print('\n================ DRAWINGS (axes / figures / answer boxes) ================')
for pno in (11, 15, 19, 20, 22):
    page = qp[pno]
    print(f'--- page idx {pno} (page {pno + 1}) ---')
    for d in page.get_drawings():
        r = d['rect']
        if r.width > 50 or r.height > 50:
            items = [it[0] for it in d['items']]
            print(f'  rect=({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f}) w={r.width:.1f} h={r.height:.1f} items={items[:6]} fill={d.get("fill")}')
