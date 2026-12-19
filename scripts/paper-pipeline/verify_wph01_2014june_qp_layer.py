"""Word-for-word proof that the printed QP layer is untouched.

Compares every page of the solved PDF against the cleaned QP.
Handwriting ink spans are excluded.  The cleaned QP itself was
proven against the raw PMT file by fetch_sources_wph01_2014june.py:
word diff drops exactly the 28 PMT stamp tokens and adds nothing.
"""
import sys

import fitz

SOLVED = '/home/z/my-project/download/wph01-2014-june-solved-linked.pdf'
QP = '/home/z/my-project/work/sources/wph01-2014-june-qp.pdf'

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
print('PASS linked - all 28 printed pages identical to the cleaned '
      'QP word for word, no PMT token present')
