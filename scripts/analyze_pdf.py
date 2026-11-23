"""Reverse-engineer the solved-paper PDF: layers, fonts, colors, drawings."""
import fitz, collections

doc = fitz.open('/home/z/my-project/download/wph11-2023-june-solved.pdf')

# ---- 1. Text spans on a worked page (page 9, index 8) ----
page = doc[8]
d = page.get_text('dict')
print('=== PAGE 9 (Q12 worked answers) text spans ===')
seen = collections.Counter()
for block in d['blocks']:
    for line in block.get('lines', []):
        for span in line['spans']:
            key = (span['font'], round(span['size'], 1), span['color'])
            seen[key] += 1
for (font, size, color), n in seen.most_common(20):
    r, g, b = (color >> 16) & 255, (color >> 8) & 255, color & 255
    print(f'font={font!r:45} size={size:5} color=#{r:02x}{g:02x}{b:02x} spans={n}')

# ---- 2. Vector drawings on page 9 ----
drawings = page.get_drawings()
print('\n=== PAGE 9 vector drawing ops ===', len(drawings), 'paths')
byop = collections.Counter()
dash = 0
colors = collections.Counter()
for p in drawings:
    for it in p['items']:
        byop[it[0]] += 1
    if p.get('dashes') and p['dashes'] != '[ ] 0':
        dash += 1
    if p.get('color'):
        colors[tuple(round(c, 2) for c in p['color'])] += 1
print('op counts:', dict(byop))
print('paths with dash pattern:', dash)
print('stroke colors:', dict(colors))

print('\nsample paths:')
for p in drawings[:10]:
    its = [i[0] for i in p['items']]
    print(' type', p['type'], 'ops', its[:8], 'dash', p.get('dashes'), 'w', p.get('width'))

# ---- 3. Whole-document font usage ----
print('\n=== fonts mounted across pages ===')
fonts = collections.Counter()
for i in range(len(doc)):
    for f in doc.get_page_fonts(i):
        fonts[f[3]] += 1
for name, n in fonts.most_common(12):
    print('  ', name, n)

# ---- 4. Blue ink spans with bboxes ----
print('\n=== page 9: ink spans (first 8) ===')
n = 0
for block in d['blocks']:
    for line in block.get('lines', []):
        for span in line['spans']:
            if 'WenKai' in span['font']:
                r = fitz.Rect(span['bbox'])
                print(f"  [{span['font'][:24]:24}] size={span['size']:.1f} '{span['text'][:46]}' y={r.y0:.1f}")
                n += 1
                if n >= 8: break
        if n >= 8: break
    if n >= 8: break
