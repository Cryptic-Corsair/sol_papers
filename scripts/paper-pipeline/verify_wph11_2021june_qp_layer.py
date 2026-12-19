"""Word-for-word proof that the printed QP layer is untouched (fresh MS linked).

Compares the words of every page of the solved PDF against the official Pearson QP.  Handwriting ink spans (Patrick Hand or WenKai fallback) are excluded.
"""
import fitz
import sys

SOLVED = '/home/z/my-project/download/wph11-2021-june-solved-linked.pdf'
QP = '/home/z/my-project/work/sources/wph11-2021-june-qp.pdf'

sol = fitz.open(SOLVED)
qp = fitz.open(QP)
assert sol.page_count == qp.page_count == 28

def printed_words(page):
    words = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                n = s['font'].lower()
                if 'pat' in n or 'cav' in n or 'wk' in n or 'wenkai' in n:
                    continue
                words.extend(s['text'].split())
    return words

problems = []
for i in range(28):
    a = printed_words(sol[i])
    b = printed_words(qp[i])
    if a != b:
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        problems.append('qp page %d differs at word %d: %r vs %r'
                        % (i + 1, k, b[k:k + 6], a[k:k + 6]))
if problems:
    print('FAIL printed layer changed')
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS linked - all 28 printed pages identical to the official QP word for word')
