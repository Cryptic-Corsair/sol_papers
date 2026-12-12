"""Dump drawings and text spans for diagram pages of WPH02 June 2017 QP.

Page 12 (idx 11): circuit for Q14(b)(i)
Page 13 (idx 12): V-I graph for Q14(c)(i)
Page 16 (idx 15): electron diagram for Q16(a)(ii)
Page 7 (idx 6): standing wave diagram (context only)
"""
import fitz

SRC = 'work/sources/wph02-2017-june-qp.pdf'
doc = fitz.open(SRC)

for pno in (6, 11, 12, 15):
    page = doc[pno]
    print('=' * 70)
    print('PAGE', pno + 1)
    print('-- text spans (non dots) --')
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = sp['text']
                if t.strip() and not (t.count('.') / max(len(t), 1) > 0.6 and len(t) >= 8):
                    b = sp['bbox']
                    print('  txt (%.1f, %.1f, %.1f, %.1f) %r' % (b[0], b[1], b[2], b[3], t[:44]))
    print('-- drawings --')
    for dr in page.get_drawings():
        r = dr['rect']
        items = dr['items']
        kinds = ''.join(sorted(set(it[0] for it in items)))
        print('  dr rect (%.1f, %.1f, %.1f, %.1f) type=%s fill=%s n=%d' %
              (r.x0, r.y0, r.x1, r.y1, kinds, dr.get('fill'), len(items)))
        for it in items:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) > 3 or abs(p1.y - p2.y) > 3:
                    print('      line (%.1f,%.1f)-(%.1f,%.1f)' % (p1.x, p1.y, p2.x, p2.y))
            elif it[0] == 'c':
                print('      curve', it[1], it[4])
            elif it[0] == 're':
                rr = it[1]
                print('      rect (%.1f,%.1f,%.1f,%.1f)' % (rr.x0, rr.y0, rr.x1, rr.y1))
doc.close()
