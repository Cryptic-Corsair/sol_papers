"""Extract June 2015 WPH01 QP and MS text with page markers."""
import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph01-2015-june-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph01-2015-june-ms.pdf')

with open('/home/z/my-project/work/qp-2015-june.txt', 'w') as f:
    for i, p in enumerate(qp, 1):
        f.write(f'===== QP PAGE {i} =====\n')
        f.write(p.get_text())
        f.write('\n')

with open('/home/z/my-project/work/ms-2015-june.txt', 'w') as f:
    for i, p in enumerate(ms, 1):
        f.write(f'===== MS PAGE {i} =====\n')
        f.write(p.get_text())
        f.write('\n')

print('qp pages', len(qp), 'ms pages', len(ms))
