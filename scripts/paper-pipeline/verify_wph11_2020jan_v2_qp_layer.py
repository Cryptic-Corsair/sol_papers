"""Word-for-word proof that the printed QP layer is untouched (v2 rebuild).

Compares the words of every original page of the solved PDF against the
locked blank QP. WenKai ink spans (answers, badge) are excluded. The two
inserted annex pages (saved positions 8 and 9, 1-based) are skipped.
"""
import fitz
import sys

SOLVED = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
QP = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'

sol = fitz.open(SOLVED)
qp = fitz.open(QP)
assert sol.page_count == 26 and qp.page_count == 24

def printed_words(page):
    words = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                n = s['font'].lower()
                if 'wk' in n or 'wenkai' in n:
                    continue
                words.extend(s['text'].split())
    return words

problems = []
for i in range(24):
    saved = i if i < 7 else i + 2
    a = printed_words(sol[saved])
    b = printed_words(qp[i])
    if a != b:
        # locate the first difference for the report
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        problems.append('qp page %d vs solved page %d differs at word %d: %r vs %r'
                        % (i + 1, saved + 1, k,
                           b[k:k + 6], a[k:k + 6]))
if problems:
    print('FAIL printed layer changed')
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS all 24 printed pages identical to the locked QP word for word')
