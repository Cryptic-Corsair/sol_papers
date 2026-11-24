import fitz

qp = fitz.open('/home/z/my-project/work/sources/wph11-2022-june-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph11-2022-june-ms.pdf')
print('QP pages:', qp.page_count, ' MS pages:', ms.page_count)
for i in range(qp.page_count):
    p = qp[i]
    print(f'--- QP p{i} size: {p.rect.width:.2f} x {p.rect.height:.2f}')

with open('/home/z/my-project/work/sources/qp_jun22_full.txt', 'w') as f:
    for i in range(qp.page_count):
        f.write(f'\n===== QP PAGE {i} =====\n')
        f.write(qp[i].get_text())
with open('/home/z/my-project/work/sources/ms_jun22_full.txt', 'w') as f:
    for i in range(ms.page_count):
        f.write(f'\n===== MS PAGE {i} =====\n')
        f.write(ms[i].get_text())
print('done')
