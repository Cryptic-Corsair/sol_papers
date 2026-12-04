"""Word-level diff: printed QP layer in the solved PDF must be identical
to the original January 2022 question paper (P67154A), word for word, page
by page. Ink spans (LXGW WenKai) are excluded before comparing.
"""
import fitz

QP = 'work/sources/wph11-2022-jan-qp.pdf'
SOLVED = 'download/wph11-2022-jan-solved.pdf'


def words(page, drop_ink):
    out = []
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if drop_ink and ('wk' in sp['font'] or 'LXGW' in sp['font']):
                    continue
                out.extend(sp['text'].split())
    return out


qp = fitz.open(QP)
sv = fitz.open(SOLVED)
assert len(qp) == len(sv) == 28
diffs = []
for i in range(len(qp)):
    wq = words(qp[i], False)
    ws = words(sv[i], True)
    if wq != ws:
        k = 0
        while k < min(len(wq), len(ws)) and wq[k] == ws[k]:
            k += 1
        diffs.append((i + 1, len(wq), len(ws), wq[k:k + 6], ws[k:k + 6]))
print('pages compared:', len(qp))
print('pages with word differences:', len(diffs))
for d in diffs:
    print('  p%d qp %d words vs solved %d words, first diff qp=%s solved=%s' % d)
assert not diffs, 'QP layer was modified'
print('QP printed layer identical word for word on all 28 pages')
qp.close()
sv.close()
