import fitz
doc = fitz.open('/home/z/my-project/download/wph01-2018-jan-solved.pdf')
print('pages:', doc.page_count)

# 1. ink-text presence per page (spot strings)
EXPECT = {
 1: ['watt'], 2: ['scalar'], 3: ['4F'], 4: ['2.9%'], 5: ['Egrav'],
 6: ['resistance of a material'], 8: ['41.1 N', '103 W'], 9: ['1.5', 'rate of flow'],
 10: ['anomalies', 'viscosity'], 12: ['0.675', '0.45'], 13: ['straight line'],
 14: ['vertical velocity', 'falls short'], 15: ['220 m', '2.75'], 16: ['9.075', '6.05'],
 17: ['Hooke', '0.334 N'], 18: ['0.0197', 'density of the oil'], 19: ['resultant force on her is zero'],
 20: ['325 N', 'frictional force'], 21: ['17% of the original length', '4.3'],
 22: ['310', '280', '17%'],
}
allok = True
for pno, keys in EXPECT.items():
    t = doc[pno].get_text()
    missing = [k for k in keys if k not in t]
    if missing:
        allok = False
        print(f'page {pno+1} MISSING: {missing}')
print('text spot-check:', 'ALL PRESENT' if allok else 'FAILURES above')

# 2. dark-blue ink pixel coverage per rendered page
counts = {}
for pno in range(doc.page_count):
    pix = doc[pno].get_pixmap(dpi=50)
    n = 0
    step = 2
    px = pix.samples
    w, h, nc = pix.width, pix.height, pix.n
    for y in range(0, h, step):
        base = y * w * nc
        for x in range(0, w, step):
            i = base + x * nc
            r, g, b = px[i], px[i+1], px[i+2]
            if b > 100 and r < 90 and g < 90 and b - r > 60:
                n += 1
    counts[pno+1] = n
print('ink pixels/50dpi (sampled):')
for k, v in counts.items():
    print(f'  p{k}: {v}')
no_ink = [k for k, v in counts.items() if v == 0]
expect_no_ink = [1, 8, 12, 24]
print('pages with zero ink:', no_ink, '| expected zero-ink pages:', expect_no_ink)

# 3. drawn ink lines on graph pages
for pno in [12, 14, 22]:
    dl = len(doc[pno].get_drawings())
    print(f'page {pno+1} drawing count: {dl}')
