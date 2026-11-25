import fitz
qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-jan-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph01-2018-jan-ms.pdf')
print('QP pages:', qp.page_count, '| MS pages:', ms.page_count)
qtxt = ''.join(p.get_text() for p in qp)
mtxt = ''.join(p.get_text() for p in ms)
print('--- QP identity ---')
for key in ['WPH01/01', 'January 2018', 'International Advanced', 'Physics on the Go', 'Tuesday', 'Wednesday', 'Thursday']:
    print(key, ':', key in qtxt)
import re
m = re.findall(r'([A-Z]\d{5}A)', qtxt)
print('publication code:', set(m))
print('--- MS identity ---')
for key in ['WPH01', 'January 2018', 'Mark Scheme']:
    print(key, ':', key in mtxt)
# write full text dumps
with open('/home/z/my-project/work/sources/qp_2018jan.txt','w') as f: f.write(qtxt)
with open('/home/z/my-project/work/sources/ms_2018jan.txt','w') as f: f.write(mtxt)
print('page sizes qp:', qp[1].rect)
