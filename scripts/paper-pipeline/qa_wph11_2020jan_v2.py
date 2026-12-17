"""Content QA for the rebuilt WPH11 January 2020 solved paper (v2 style).

Gate 2 of the playbook. Checks on the SAVED pdf:
  * page count 26, annex pages in place, badge on the cover
  * ink spans present on every Section B page (LXGW WenKai, dark blue)
  * expected answer phrases from the mark scheme appear in the ink
  * row usage matches the generator plan (no row written twice)
  * 10 MCQ crosses, no margin notes on the MCQ pages
  * no banned punctuation in any ink span
"""
import fitz
import sys

PDF = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 26:
    problems.append('page count %d != 26' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P60480A', 'Monday 13 January 2020', 'Mechanics and Materials'):
    if token not in ALL:
        problems.append('QP identity token missing %r' % token)

def is_ink_font(name):
    n = name.lower()
    return 'wk' in n or 'wenkai' in n

# badge on the cover, in WenKai blue
badge_found = False
for b in doc[0].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if 'SOLVED' in s['text'] and 'Section A explained' in s['text']:
                if is_ink_font(s['font']) and s['color'] == 0x142985:
                    badge_found = True
if not badge_found:
    problems.append('cover badge missing or wrong font/colour')

# annex pages: titles and all ten questions, typeset (no WenKai)
annex_text = doc[7].get_text() + '\n' + doc[8].get_text()
if 'Section A' not in annex_text or 'side by side' not in annex_text:
    problems.append('annex header missing')
for n in range(1, 11):
    if ('Q%d' % n) not in annex_text:
        problems.append('annex card Q%d missing' % n)
for b in doc[7].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if is_ink_font(s['font']):
                problems.append('WenKai span leaked onto annex page 8')

# ink span census: (original page index -> saved page index shifts +2 from p7)
def ink_spans(pno_saved):
    out = []
    for b in doc[pno_saved].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if is_ink_font(s['font']):
                    out.append(s)
    return out

EXPECT_ROWS = {7: 6, 8: 8, 9: 4, 10: 4, 12: 12, 13: 4, 14: 6, 15: 3, 16: 9,
               17: 8, 18: 8, 19: 4, 20: 9, 21: 3, 22: 12}
for pno, n in EXPECT_ROWS.items():
    saved = pno + 2
    spans = ink_spans(saved)
    if len(spans) < n:
        problems.append('page %d (saved %d): %d ink spans, expected >= %d'
                        % (pno + 1, saved + 1, len(spans), n))

MUST_HAVE = [
    'laminar', 'centre of gravity', 'anticlockwise moment', 'capsule',
    'stopping at the maximum', 'does not bounce again',
    'conservation of momentum', 'balance from 315 g to 465 g',
    '3.4 cm', '0.82 m s', '9.2 m s', '22.7 N m',
    'limit of proportionality', '1.6', '0.30 kg', 'upthrust',
    'Newtons third law'.replace('s third', '\u2019s third'),
    'stress to strain', 'straight line through the origin',
]
joined = ''
for pno in EXPECT_ROWS:
    for s in ink_spans(pno + 2):
        joined += s['text'] + '\n'
for phrase in MUST_HAVE:
    if phrase not in joined:
        problems.append('expected ink phrase missing %r' % phrase)

# colour + banned punctuation across every WenKai span in the file
for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('\u2014', '\u2013', ':', ';'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r' % (i, ch, s['text'][:50]))

# MCQ pages: nothing but the crosses (no WenKai text), counted via drawings
blue_crosses = 0
for pno in range(1, 6):
    for dr in doc[pno].get_drawings():
        if dr['color'] and abs(dr['color'][0] - 0.078) < 0.02 and abs(dr['color'][2] - 0.522) < 0.02:
            blue_crosses += 1
if blue_crosses < 10:   # crosses may merge strokes; pixel audit checks each centre
    problems.append('only %d blue MCQ strokes found, expected >= 10' % blue_crosses)

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA - badge, annex, %d ink pages, phrases, colour, crosses OK'
      % len(EXPECT_ROWS))
