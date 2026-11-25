#!/usr/bin/env python3
"""Geometric audit of a solved paper's ink layer.

For every LXGW WenKai (ink) span in the output PDF:
  1. bounds check - the span must sit inside the writable area
     (x1 <= 556.5, fully inside the page)
  2. printed-text collision - the span must not overlap any printed QP
     text span, except the dotted answer lines themselves (writing ON the
     printed dots is the design)
  3. ink-ink collision - ink spans of different lines must not overlap
  4. anchoring info - for each ink baseline, the nearest printed dotted-row
     baseline and the gap (gap > 6 pt is only reported as info, because
     MCQ notes, tails and graph labels are intentionally not on rows)

Exit 1 on any real problem, exit 0 with only info lines.
"""
import sys
import fitz

PATH = sys.argv[1] if len(sys.argv) > 1 else '/home/z/my-project/download/wph01-2017-june-solved.pdf'
RIGHT_EDGE = 556.5                     # June 2017 boundary; --right for wider papers
for i, a in enumerate(sys.argv):
    if a == '--right' and i + 1 < len(sys.argv):
        RIGHT_EDGE = float(sys.argv[i + 1])
doc = fitz.open(PATH)
problems = []
info = []

def is_dots(t):
    t = t.strip()
    return t and set(t) <= set('.\u2026\u00b7')


for pno, page in enumerate(doc, 1):
    spans = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                spans.append(s)
    ink = [s for s in spans if 'wenkai' in s['font'].lower() or 'wk' in s['font'].lower()]
    printed = [s for s in spans if not ('wenkai' in s['font'].lower() or 'wk' in s['font'].lower())]
    printed_text = [s for s in printed if not is_dots(s['text'])]
    dotrows = [round(s['origin'][1], 1) for s in printed if is_dots(s['text']) and len(s['text'].strip()) >= 20]
    dotrows = sorted(set(dotrows))

    for s in ink:
        r = fitz.Rect(s['bbox'])
        if r.x1 > RIGHT_EDGE:
            problems.append(f'page {pno}: ink past right edge x1={round(r.x1,1)} -> {s["text"][:40]!r}')
        if r.y0 < 20 or r.y1 > 830:
            problems.append(f'page {pno}: ink outside page vertically -> {s["text"][:40]!r}')
        for q in printed_text:
            rq = fitz.Rect(q['bbox'])
            inter = fitz.Rect(r) & rq
            if not inter.is_empty and inter.get_area() > 1.5:
                problems.append(f'page {pno}: ink overlaps printed text -> {s["text"][:36]!r} vs {q["text"][:36]!r}')

    for i in range(len(ink)):
        for j in range(i + 1, len(ink)):
            a, b = fitz.Rect(ink[i]['bbox']), fitz.Rect(ink[j]['bbox'])
            inter = a & b
            if not inter.is_empty and inter.get_area() > 1.5:
                problems.append(f'page {pno}: two ink spans overlap -> {ink[i]["text"][:30]!r} vs {ink[j]["text"][:30]!r}')

    # anchoring info per distinct ink baseline
    baselines = sorted(set(round(s['origin'][1], 1) for s in ink))
    for bl in baselines:
        if dotrows:
            gap, row = min((abs(bl - r), r) for r in dotrows)
            if gap > 6:
                texts = [s['text'][:28] for s in ink if abs(s['origin'][1] - bl) < 0.6]
                info.append(f'page {pno}: ink baseline {bl} not near a dotted row (nearest {row}, gap {round(gap,1)}) -> {" ".join(texts)[:60]!r}')

print(f'{PATH}: {len(ink if "ink" in dir() else [])} ink spans on last page checked' if False else '')
if problems:
    print(f'FAIL  {len(problems)} geometric problems')
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS  no bounds or collision problems in the ink layer')
for i in info:
    print('  info:', i)
