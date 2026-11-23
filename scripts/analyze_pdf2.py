"""Deeper forensics: MCQ crosses, blue graph path, page composition."""
import fitz, collections, zlib, re

doc = fitz.open('/home/z/my-project/download/wph11-2023-june-solved.pdf')

# ---- 1. Page 2 (MCQ Q1): what makes the cross in the box? ----
p2 = doc[1]
d = p2.get_text('dict')
print('=== PAGE 2 spans near Q1 options (y 300-380) ===')
for block in d['blocks']:
    for line in block.get('lines', []):
        for span in line['spans']:
            r = fitz.Rect(span['bbox'])
            if 280 < r.y0 < 400 and span['bbox'][0] < 200:
                col = span['color']
                r_, g_, b_ = (col >> 16) & 255, (col >> 8) & 255, col & 255
                print(f"  font={span['font'][:26]:26} #{r_:02x}{g_:02x}{b_:02x} x={r.x0:6.1f} y={r.y0:6.1f} '{span['text'][:14]}'")

# ---- 2. Page 9: the blue stroked paths (the drawn graph) ----
p9 = doc[8]
print('\n=== PAGE 9 blue stroke paths (graph + rules) ===')
for p in p9.get_drawings():
    c = p.get('color')
    if c and abs(c[0] - 0.08) < 0.05 and abs(c[2] - 0.52) < 0.06:
        pts = []
        for it in p['items']:
            if it[0] == 'l':
                pts.append(('l', tuple(round(v, 1) for v in it[1]), tuple(round(v, 1) for v in it[2])))
            elif it[0] == 'c':
                pts.append(('c',))
        print(f"  path w={p.get('width')} dashes={p.get('dashes')} items={len(p['items'])}")
        for t in pts[:6]:
            print('   ', t)

# ---- 3. Page composition: how many form XObjects / content layers ----
print('\n=== page 2 xobjects ===', p2.get_xobjects())
cont = p2.read_contents()
print('page2 content stream length:', len(cont))
# count q/Q nesting and XObject invocations
print('Do ops:', len(re.findall(rb'/\w+ Do', cont)), ' q ops:', cont.count(b'\nq') + cont.count(b' q'))

# ---- 4. Which pages use WenKai (ink) ----
pages_with_ink = [i + 1 for i in range(len(doc)) if any('WenKai' in f[3] for f in doc.get_page_fonts(i))]
print('\npages with WenKai ink layer:', pages_with_ink)

# ---- 5. lighter-ink (allow/ecf) color check on page 9/10 ----
for idx in (8, 9):
    dd = doc[idx].get_text('dict')
    cols = collections.Counter()
    for b in dd['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'WenKai' in s['font']:
                    cols[s['color']] += 1
    print(f'page {idx+1} WenKai colors:', {f'#{c>>16:02x}{(c>>8)&255:02x}{c&255:02x}': n for c, n in cols.items()})
