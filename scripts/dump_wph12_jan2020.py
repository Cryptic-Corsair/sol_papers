"""Dump WPH12 Jan 2020 QP and MS text for verification."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph12-2020-jan-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph12-2020-jan-ms.pdf')
print('QP pages:', len(qp), '| MS pages:', len(ms))
qp_text = ''.join(p.get_text() for p in qp)
ms_text = ''.join(p.get_text() for p in ms)

# identity checks
for token in ['WPH12/01', 'January 2020', 'Waves and Electricity', 'Physics',
              'Paper Reference', '1 hour 30 minutes']:
    print('QP has %r:' % token, token in qp_text)
print('MS has WPH12:', 'WPH12' in ms_text, '| MS has Mark Scheme:', 'Mark Scheme' in ms_text)
print('----- QP page 1 -----')
print(qp[0].get_text()[:1200])
with open('/home/z/my-project/work/wph12-jan2020-qp.txt', 'w') as f:
    for i, p in enumerate(qp):
        f.write('\n===== QP PAGE %d =====\n' % (i + 1))
        f.write(p.get_text())
with open('/home/z/my-project/work/wph12-jan2020-ms.txt', 'w') as f:
    for i, p in enumerate(ms):
        f.write('\n===== MS PAGE %d =====\n' % (i + 1))
        f.write(p.get_text())
print('dumped')
