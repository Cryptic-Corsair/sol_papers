"""Locate MCQ option letters + boxes, table cells, diagram areas for Jan 2015."""
import fitz

doc = fitz.open('/home/z/my-project/work/sources/wph01-2015-jan-qp.pdf')

print('--- option letter spans on MCQ pages ---')
for p in range(1, 6):
    page = doc[p]
    print(f'== page {p+1} ==')
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t in ('A', 'B', 'C', 'D') and s['origin'][0] < 120:
                    print('  opt', t, 'origin', round(s['origin'][0], 1), round(s['origin'][1], 1),
                          'bbox', [round(v, 1) for v in s['bbox']], 'font', s['font'], round(s['size'], 1))

print()
print('--- Q12(a) table area, page 8 ---')
page = doc[7]
for b in page.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t:
                print('  y=%s x=%s %r' % (round(s['origin'][1], 1), round(s['origin'][0], 1), t[:60]))
