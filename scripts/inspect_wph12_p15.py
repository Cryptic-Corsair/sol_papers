"""Inspect page 15 axes drawings of wph12-2020-jan-qp.pdf for the Q16(b) sketch."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf')
page = doc[14]  # page 15
print('--- drawings (page 15) ---')
for dr in page.get_drawings():
    r = dr['rect']
    items = dr['items']
    kinds = [it[0] for it in items]
    # only show sizable / line-ish drawings below the photo region
    if r.y0 < 350 and r.y1 > 340:
        print('SKIP photo-ish rect', r)
        continue
    print('rect (%.1f,%.1f)-(%0.1f,%.1f) kinds=%s' % (r.x0, r.y0, r.x1, r.y1, kinds))
    for it in items[:8]:
        if it[0] == 'l':
            print('   line (%.1f,%.1f)-(%.1f,%.1f)' % (it[1].x, it[1].y, it[2].x, it[2].y))
        elif it[0] == 're':
            print('   rect', it[1])
        elif it[0] == 'c':
            print('   curve', [str(p) for p in it[1:]])
# text spans with positions in the graph area
print('--- text spans y>380 ---')
for blk in page.get_text('dict')['blocks']:
    for ln in blk.get('lines', []):
        for sp in ln['spans']:
            x0, y0, x1, y1 = sp['bbox']
            if y0 > 380 and sp['text'].strip():
                print('  (%6.1f,%6.1f)-(%6.1f,%6.1f) %r' % (x0, y0, x1, y1, sp['text'][:36]))
