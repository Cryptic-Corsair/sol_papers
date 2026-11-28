"""Complete unfiltered drawing dump for pages 12 and 16 of WPH02 June 2017 QP."""
import fitz

SRC = 'work/sources/wph02-2017-june-qp.pdf'
doc = fitz.open(SRC)

for pno in (11, 15):
    page = doc[pno]
    print('=' * 70)
    print('PAGE', pno + 1)
    for dr in page.get_drawings():
        r = dr['rect']
        # skip page-border and margin artefacts
        if r.x1 - r.x0 > 500 and r.y1 - r.y0 > 700:
            continue
        print('dr rect (%.2f, %.2f, %.2f, %.2f) dashes=%r width=%s fill=%s color=%s' %
              (r.x0, r.y0, r.x1, r.y1, dr.get('dashes'), dr.get('width'),
               dr.get('fill'), dr.get('color')))
        for it in dr['items']:
            if it[0] == 'l':
                p1, p2 = it[1], it[2]
                print('    line (%.2f,%.2f)-(%.2f,%.2f)' % (p1.x, p1.y, p2.x, p2.y))
            elif it[0] == 're':
                rr = it[1]
                print('    rect (%.2f,%.2f,%.2f,%.2f)' % (rr.x0, rr.y0, rr.x1, rr.y1))
            elif it[0] == 'c':
                print('    curve %.2f,%.2f -> %.2f,%.2f' %
                      (it[1].x, it[1].y, it[4].x, it[4].y))
doc.close()
