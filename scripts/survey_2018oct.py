"""Survey the October 2018 WPH01/01 QP and MS: structure, questions, marks,
MCQ answers, and where Section B answer spaces sit (page, dotted rows)."""
import fitz
import re

qp = fitz.open('/home/z/my-project/work/sources/wph01-2018-oct-qp.pdf')
ms = fitz.open('/home/z/my-project/work/sources/wph01-2018-oct-ms.pdf')

print('=== QP page count:', qp.page_count, ' MS page count:', ms.page_count)

# full text dumps for reference
with open('/home/z/my-project/work/qp-2018oct.txt', 'w') as f:
    for i, p in enumerate(qp):
        f.write(f'\n========== QP PAGE {i + 1} ==========\n')
        f.write(p.get_text())
with open('/home/z/my-project/work/ms-2018oct.txt', 'w') as f:
    for i, p in enumerate(ms):
        f.write(f'\n========== MS PAGE {i + 1} ==========\n')
        f.write(p.get_text())

tqp = ''.join(p.get_text() for p in qp)
tms = ''.join(p.get_text() for p in ms)

print('\n=== Total-for-question lines in QP ===')
for m in re.finditer(r'Total for Question (\d+) = (\d+) mark', tqp):
    print(f'  Q{m.group(1)}: {m.group(2)} marks')

print('\n=== MCQ answers in MS ===')
for m in re.finditer(r'Question (\d+)\s*\n?.*?The only correct answer is ([A-D])', tms, re.S):
    print(f'  Q{m.group(1)} -> {m.group(2)}')
print('  raw count of "only correct answer":', len(re.findall(r'only correct answer is', tms)))

print('\n=== MCQ question numbers on QP pages (text spans starting with "N" or digit) ===')
for i, p in enumerate(qp[:8]):
    txt = p.get_text()
    heads = re.findall(r'^(\d{1,2})\s*$|^(\d{1,2}) (?=A)', txt, re.M)
    dd = p.get_text('dict')
    qspans = []
    for b in dd['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = s['text'].strip()
                if re.fullmatch(r'\d{1,2}', t) and float(s['size']) > 8:
                    qspans.append((t, round(s['bbox'][0], 1), round(s['bbox'][1], 1)))
    print(f'  page {i + 1}: numeric spans {qspans[:20]}')
