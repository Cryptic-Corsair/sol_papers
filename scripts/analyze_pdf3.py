"""Final checks: fraction bars, MCQ cross glyphs, ink placement precision."""
import fitz, collections

doc = fitz.open('/home/z/my-project/download/wph11-2023-june-solved.pdf')

# ---- fraction bar: blue fills on page 9 ----
p9 = doc[8]
print('=== PAGE 9 fills (re) with blue stroke/fill ===')
for p in p9.get_drawings():
    if p['type'] in ('f', 'fs'):
        col = p.get('fill')
        if col and (col[2] > 0.4 and col[0] < 0.4):
            r = p['rect']
            print(f'  blue fill rect x={r.x0:.1f} y={r.y0:.1f} w={r.width:.1f} h={r.height:.1f}')

# ---- MCQ cross: page 2 small blue items near option boxes ----
p2 = doc[1]
print('\n=== PAGE 2 blue drawings (crosses / ink) ===')
cnt = 0
for p in p2.get_drawings():
    c = p.get('color') or p.get('fill')
    if c and c[2] > 0.4 and c[0] < 0.4:
        r = p['rect']
        print(f"  type={p['type']} x={r.x0:6.1f} y={r.y0:6.1f} w={r.width:4.1f} h={r.height:4.1f} ops={[i[0] for i in p['items']][:5]}")
        cnt += 1
        if cnt > 10: break

# ---- how far does ink reach? count WenKai spans per page ----
print('\n=== WenKai ink spans per page ===')
tot = 0
for i in range(len(doc)):
    dd = doc[i].get_text('dict')
    n = sum(1 for b in dd['blocks'] for l in b.get('lines', []) for s in l['spans'] if 'WenKai' in s['font'])
    tot += n
    if n:
        print(f'  page {i+1}: {n} spans')
print('total ink spans:', tot)

# ---- ink line positions vs answer lines: sample page 10 (Q13) ----
print('\n=== PAGE 10 ink spans with y positions (vs dotted rules) ===')
p10 = doc[9]
dd = p10.get_text('dict')
rules_y = sorted({round(p['rect'].y0, 1) for p in p10.get_drawings()
                  if p.get('dashes') and p['dashes'] not in ('[ ] 0',) and p['rect'].width > 300})
print('long dotted rules at y:', rules_y[:10])
for b in dd['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if 'WenKai' in s['font'] and s['size'] > 10:
                print(f"  ink y={s['bbox'][1]:6.1f} '{s['text'][:60]}'")
