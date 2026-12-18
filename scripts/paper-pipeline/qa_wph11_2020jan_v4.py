"""Content QA for the v4 rebuild of WPH11 January 2020 (Patrick Hand ink).

Checks on the SAVED pdf:
  * page count 24 (the original QP pages, no annexes)
  * QP identity tokens
  * ink spans present on every Section B page (Patrick Handwriting, dark blue)
  * expected answer phrases from the mark scheme appear in the ink
  * row usage matches the generator plan
  * 10 MCQ crosses AND margin notes present on the MCQ pages
  * no banned punctuation in any ink span
"""
import fitz
import sys

PDF = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 24:
    problems.append('page count %d != 24' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P60480A', 'Monday 13 January 2020', 'Mechanics and Materials'):
    if token not in ALL:
        problems.append('QP identity token missing %r' % token)

def is_ink_font(name):
    n = name.lower()
    return 'pat' in n or 'cav' in n or 'wk' in n or 'wenkai' in n

def ink_spans(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if is_ink_font(s['font']):
                    out.append(s)
    return out

# ink span census (0-based page -> minimum span count on that page)
EXPECT_ROWS = {7: 26, 8: 52, 9: 8, 10: 6, 12: 15, 13: 31, 14: 15, 15: 9, 16: 27,
               17: 36, 18: 34, 19: 31, 20: 46, 21: 5, 22: 29}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    'laminar', 'centre of gravity', 'anticlockwise moment', 'capsule',
    'reach the top', 'does not bounce again',
    'before the pop is zero', 'mass of water turned to steam', 'from 315 g to 465 g',
    '3.4 cm', '0.82 m s', '9.2 m s', '22.7 N m',
    'its limit of', 'W = U + D', '1.6', '0.30 kg', 'upthrust',
    'Newtons third law'.replace('s third', '\u2019s third'),
    'stress \u00f7 strain', 'straight line through the origin',
    'W = mg', 'D = 8.9', 'F = 6', 'l = \u00bd g t', '3.43 m s',
    'E = F x', 'k = 0.300', 'mean diameter = (0.230',
]
joined_lines = []
for pno in EXPECT_ROWS:
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans'] if is_ink_font(s['font']))
            if txt.strip():
                joined_lines.append(txt)
joined = '\n'.join(joined_lines)
for phrase in MUST_HAVE:
    if phrase not in joined:
        problems.append('expected ink phrase missing %r' % phrase)

# colour + banned punctuation across every ink span in the file
for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('\u2014', '\u2013', ':'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r' % (i, ch, s['text'][:50]))

# MCQ pages: 10 crosses AND handwritten margin notes (the usual treatment)
blue_crosses = 0
for pno in range(1, 6):
    for dr in doc[pno].get_drawings():
        if dr['color'] and abs(dr['color'][0] - 0.078) < 0.02 and abs(dr['color'][2] - 0.522) < 0.02:
            blue_crosses += 1
if blue_crosses < 10:
    problems.append('only %d blue MCQ strokes found, expected >= 10' % blue_crosses)
mcq_notes = sum(len(ink_spans(p)) for p in range(1, 6))
if mcq_notes < 30:
    problems.append('only %d ink spans on the MCQ pages, margin notes missing?' % mcq_notes)

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA v4 - 24 pages, %d ink pages, %d phrases, colour, crosses + notes OK'
      % (len(EXPECT_ROWS), len(MUST_HAVE)))
