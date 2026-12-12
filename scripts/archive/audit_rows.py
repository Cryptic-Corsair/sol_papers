"""Audit every inked page: dotted rows vs ink y positions vs part headings."""
import fitz, re

doc = fitz.open('/home/z/my-project/download/wph11-2020-jan-solved.pdf')

for pno in range(7, 22):  # QP pages 8..22 (0-idx 7..21)
    p = doc[pno]
    rows, heads, ink = [], [], []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                y = s['origin'][1]
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    rows.append(round(y, 1))
                elif 'WenKai' in s['font']:
                    ink.append(round(y, 1))
                elif re.match(r'^\(?[a-c]\)?\s|^\((?:i{1,3}|iv)\)\s|^\*', t) and len(t) > 3:
                    heads.append((round(y, 1), t[:60]))
    if not ink:
        continue
    print(f'== page {pno+1} ==')
    print('  dotted rows:', sorted(rows))
    print('  ink ys     :', sorted(ink))
    for y, t in sorted(heads):
        print(f'   head y={y:>6}: {t}')
