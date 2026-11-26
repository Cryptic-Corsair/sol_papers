"""Post-generation verification for the recreated wph01-2019-jan-solved.pdf.
1. lint every added ink span (LXGW handwriting + CM/LM LaTeX) - no colon,
   no em dash, no en dash;
2. MCQ recheck - re-extract the printed option boxes from the OUTPUT file,
   find every drawn cross, map cross centre to box letter, compare with the
   mark scheme answers (fully independent of the generation records);
3. verify the ten dotted-tail answers are present;
4. render every page to jpg for the visual pass.
"""
import re
import fitz

OUT = '/home/z/my-project/download/wph01-2019-jan-solved.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2019-jan-ms.pdf'

out = fitz.open(OUT)
ms = fitz.open(MSF)

# ---- 1. lint added text ------------------------------------------------
BAD = {':', '\u2014', '\u2013'}
bad_hits = []
n_added = 0
for pno in range(len(out)):
    for b in out[pno].get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                font = s['font']
                if 'LXGW' not in font and not (font.startswith('CM') or font.startswith('LM')):
                    continue
                n_added += 1
                t = s['text']
                for ch in BAD:
                    if ch in t:
                        bad_hits.append((pno + 1, font, repr(t[:60])))
print(f'added text spans scanned - {n_added}')
if bad_hits:
    for h in bad_hits:
        print('LINT FAIL', h)
    raise SystemExit('lint failed')
print('lint - no colons, no em dashes, no en dashes in added ink - OK')

# ---- 2. MCQ cross recheck ----------------------------------------------
ms_text = ''.join(p.get_text() for p in ms)
seq = re.findall(r'The only correct answer is ([A-D])', ms_text)
MS_ANSWERS = {i + 1: a for i, a in enumerate(seq)}
print('MS answers -', MS_ANSWERS)

N_EXPECTED = {1: 3, 2: 3, 3: 2, 4: 2}


def option_boxes(page):
    spans = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                spans.append(s)
    rects = []
    for d in page.get_drawings():
        r = d['rect']
        if not (5.5 <= r.width <= 13 and 5.5 <= r.height <= 13 and abs(r.width - r.height) < 2.5):
            continue
        merged = False
        for i, u in enumerate(rects):
            if abs(r.x0 - u.x0) < 2.5 and abs(r.y0 - u.y0) < 2.5:
                if r.get_area() > u.get_area():
                    rects[i] = fitz.Rect(r)
                merged = True
                break
        if not merged:
            rects.append(fitz.Rect(r))
    out_boxes = []
    for r in rects:
        cy = (r.y0 + r.y1) / 2
        cand = [s for s in spans
                if s['bbox'][1] <= cy <= s['bbox'][3] and s['bbox'][0] > r.x1 - 1]
        cand.sort(key=lambda s: s['bbox'][0])
        if not cand:
            continue
        letter = cand[0]['text'].strip()
        if letter not in ('A', 'B', 'C', 'D'):
            continue
        out_boxes.append((fitz.Rect(r), letter))
    out_boxes.sort(key=lambda t: (round(t[0].y0, 1), t[0].x0))
    return out_boxes


def group_questions(boxes):
    groups, cur = [], []
    for rect, letter in boxes:
        if cur and letter == 'A':
            groups.append(cur)
            cur = []
        cur.append((rect, letter))
    if cur:
        groups.append(cur)
    return groups


def cross_centres(page):
    diags = []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] != 'l':
                continue
            p1, p2 = it[1], it[2]
            w, h = abs(p1.x - p2.x), abs(p1.y - p2.y)
            if 4.0 < w < 8.0 and 4.0 < h < 8.0 and abs(w - h) < 1.5:
                diags.append(((p1.x + p2.x) / 2, (p1.y + p2.y) / 2))
    centres = []
    used = set()
    for i, c1 in enumerate(diags):
        if i in used:
            continue
        for j in range(i + 1, len(diags)):
            if j in used:
                continue
            c2 = diags[j]
            if abs(c1[0] - c2[0]) < 1.0 and abs(c1[1] - c2[1]) < 1.0:
                centres.append(((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2))
                used.add(i)
                used.add(j)
                break
    return centres


found = {}
for pno in (1, 2, 3, 4):
    boxes = option_boxes(out[pno])
    groups = group_questions(boxes)
    assert len(groups) == N_EXPECTED[pno], f'page {pno + 1} - {len(groups)} groups'
    flat = [{lt: rect for rect, lt in g} for g in groups]
    centres = cross_centres(out[pno])
    for qidx, qdict in enumerate(flat):
        qnum = sum(N_EXPECTED[p] for p in (1, 2, 3, 4) if p < pno) + qidx + 1
        best, bestd = None, 9e9
        for lt, rect in qdict.items():
            cx, cy = (rect.x0 + rect.x1) / 2, (rect.y0 + rect.y1) / 2
            for c in centres:
                dist = ((c[0] - cx) ** 2 + (c[1] - cy) ** 2) ** 0.5
                if dist < bestd:
                    bestd, best = dist, lt
        assert bestd < 2.0, f'Q{qnum} no cross within 2pt (best {bestd:.2f})'
        found[qnum] = best
print('crosses found -', found)
assert found == MS_ANSWERS, f'MCQ MISMATCH - crosses {found} vs MS {MS_ANSWERS}'
print('MCQ double lock on rendered file - PASS')

# ---- 3. dotted-tail answers present ------------------------------------
EXPECT_TAILS = {
    7: ['50', 'm', 's'],
    11: ['26.9'],
    12: ['0.58', 's', '1.2', 'N'],
    15: ['4.0', '10', 'N', 'm'],
    16: ['0.053', '10', 'J'],
    17: ['320', 'J'],
    20: ['1700', 'N'],
    21: ['170', 'kg'],
}
ok = True
for pno, toks in EXPECT_TAILS.items():
    txt = out[pno].get_text()
    for tk in toks:
        if tk not in txt:
            print(f'TAIL FAIL page {pno + 1} missing {tk!r}')
            ok = False
if ok:
    print('tail answers present - OK')

# ---- 4. render pages ----------------------------------------------------
import os
os.makedirs('/home/z/my-project/work/render19v2', exist_ok=True)
for i in range(len(out)):
    out[i].get_pixmap(dpi=68).save(f'/home/z/my-project/work/render19v2/p{i + 1:02d}.jpg')
print('rendered', len(out), 'pages to work/render19v2')
