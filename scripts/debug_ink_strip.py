"""Debug: locate remaining blue pixels in the ink-stripped wph11-2023-june QP."""
import fitz
import numpy as np

src = 'public/papers/wph11-2023-june-solved.pdf'
doc = fitz.open(src)
INK_SIGNS = (b'/wkM', b'/wkR', b'.078 .161 .522')

for pno, page in enumerate(doc):
    xrefs = page.get_contents()
    keep, drop = [], []
    for x in xrefs:
        s = doc.xref_stream(x)
        (drop if any(sig in s for sig in INK_SIGNS) else keep).append(x)
    if not drop:
        continue
    # rebuild page in memory: temp copy with contents array trimmed
    arr = ' '.join(f'{x} 0 R' for x in keep)
    doc.xref_set_key(page.xref, 'Contents', f'[ {arr} ]')

# find blue pixels
for pno in range(doc.page_count):
    pix = doc[pno].get_pixmap(alpha=False)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(int)
    m = ((np.abs(img[:, :, 0] - 20) < 30) &
         (np.abs(img[:, :, 1] - 41) < 30) &
         (np.abs(img[:, :, 2] - 133) < 40))
    if m.sum():
        ys, xs = np.where(m)
        print(f'p{pno + 1}: {m.sum()} blue px, bbox pt x={xs.min()/2:.0f}-{xs.max()/2:.0f} '
              f'y={ys.min()/2:.0f}-{ys.max()/2:.0f} (page {pix.width/2:.0f}x{pix.height/2:.0f})')

# what colours do the kept streams paint with?
print('--- kept stream colour ops sample ---')
seen = set()
for pno in range(doc.page_count):
    page = doc[pno]
    for x in page.get_contents():
        s = doc.xref_stream(x)
        import re
        for mm in re.finditer(rb'([\d.]+ [\d.]+ [\d.]+) (rg|RG|sc|scn)\b', s):
            key = mm.group(0)
            if key not in seen:
                seen.add(key)
                print(f'  p{pno + 1} xref {x}: {key.decode()}')
doc.close()
