"""Dump WPH02 June 2016 QP and MS text for verification."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph02-2016-june-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph02-2016-june-ms.pdf')
print('QP pages:', len(qp), '| MS pages:', len(ms))
qp_text = ''.join(p.get_text() for p in qp)
ms_text = ''.join(p.get_text() for p in ms)

for token in ['WPH02/01', 'Thursday 9 June 2016', 'Physics at Work', 'Paper Reference',
              '1 hour 30 minutes']:
    print('QP has %r:' % token, token in qp_text)
print('MS has WPH02:', 'WPH02' in ms_text, '| MS has Mark Scheme:', 'Mark Scheme' in ms_text)
print('MS has Summer 2016:', 'Summer 2016' in ms_text)

with open('/home/z/my-project/work/wph02-2016-june-qp.txt', 'w') as f:
    for i, p in enumerate(qp):
        f.write('\n===== QP PAGE %d =====\n' % (i + 1))
        f.write(p.get_text())
with open('/home/z/my-project/work/wph02-2016-june-ms.txt', 'w') as f:
    for i, p in enumerate(ms):
        f.write('\n===== MS PAGE %d =====\n' % (i + 1))
        f.write(p.get_text())
print('dumped')
