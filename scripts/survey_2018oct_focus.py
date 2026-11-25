"""Focused survey: Q15(b) axis labels, Q16(b)(i) ruled area extent, Q13(a) tail labels."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-oct-qp.pdf')

print('--- page 15 (idx 14) all text spans (Q15(b) area) ---')
for b in qp[14].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            if bb[1] > 150:
                print(f'  {s["text"]!r:30} x0={bb[0]:6.1f} y0={bb[1]:6.1f} x1={bb[2]:6.1f} y1={bb[3]:6.1f}')

print('\n--- page 17 (idx 16): ruled strips extent + text spans ---')
ys = []
for d in qp[16].get_drawings():
    r = d['rect']
    if d['items'] and d['items'][0][0] == 're' and r.width > 300:
        ys.append((round(r.y0, 1), round(r.y1, 1)))
ys.sort()
print(f'  strips n={len(ys)} first={ys[0] if ys else None} last={ys[-1] if ys else None}')
gaps = [(round(ys[i + 1][0] - ys[i][0], 2)) for i in range(len(ys) - 1)]
print(f'  pitches: min={min(gaps) if gaps else 0} max={max(gaps) if gaps else 0}')
big_gaps = [(ys[i], ys[i + 1][0] - ys[i][0]) for i in range(len(ys) - 1) if ys[i + 1][0] - ys[i][0] > 8]
print(f'  gaps > 8pt: {big_gaps}')
for b in qp[16].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            t = s['text'].strip()
            if t and bb[1] > 100:
                print(f'  {t[:55]!r:57} x0={bb[0]:6.1f} y0={bb[1]:6.1f} y1={bb[3]:6.1f}')

print('\n--- page 10 (idx 9) text spans near tails ---')
for b in qp[9].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            t = s['text'].strip()
            if t and bb[1] > 560:
                print(f'  {t[:60]!r:62} x0={bb[0]:6.1f} x1={bb[2]:6.1f} y0={bb[1]:6.1f} y1={bb[3]:6.1f}')

print('\n--- page 12 (idx 11) tail region spans ---')
for b in qp[11].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            t = s['text'].strip()
            if t and bb[1] > 745:
                print(f'  {t[:60]!r:62} x0={bb[0]:6.1f} x1={bb[2]:6.1f} y0={bb[1]:6.1f} y1={bb[3]:6.1f}')

print('\n--- page 21 (idx 20) tail region spans ---')
for b in qp[20].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            t = s['text'].strip()
            if t and 320 < bb[1] < 350 or (t and bb[1] > 695):
                print(f'  {t[:60]!r:62} x0={bb[0]:6.1f} x1={bb[2]:6.1f} y0={bb[1]:6.1f} y1={bb[3]:6.1f}')

print('\n--- page 19 (idx 18) tail region spans ---')
for b in qp[18].get_text('dict')['blocks']:
    if b['type'] != 0:
        continue
    for l in b['lines']:
        for s in l['spans']:
            bb = s['bbox']
            t = s['text'].strip()
            if t and 245 < bb[1] < 275:
                print(f'  {t[:60]!r:62} x0={bb[0]:6.1f} x1={bb[2]:6.1f} y0={bb[1]:6.1f} y1={bb[3]:6.1f}')
