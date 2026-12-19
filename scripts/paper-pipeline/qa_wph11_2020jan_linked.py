"""Content QA for the fresh MS linked of WPH11 January 2020 (Patrick Hand ink).

Checks on the SAVED pdf:
  * page count 24 (the original QP pages, no annexes)
  * QP identity tokens
  * ink spans present on every Section B page (Patrick Handwriting, dark blue)
  * expected answer phrases from the mark scheme appear in the ink
  * row usage matches the generator plan
  * 10 MCQ crosses AND margin notes present on the MCQ pages
  * no banned punctuation in any ink span
  * exactly 70 margin mark ticks at x 541.5, Section B only, none on MCQ pages
"""
import fitz
import sys

PDF = '/home/z/my-project/download/wph11-2020-jan-solved-linked.pdf'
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
EXPECT_ROWS = {7: 30, 8: 40, 9: 6, 10: 6, 12: 10, 13: 20, 14: 25, 15: 9, 16: 25,
               17: 40, 18: 30, 19: 25, 20: 45, 21: 4, 22: 25}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    'laminar', 'Centre of gravity is the point', 'anticlockwise moment', 'capsule',
    'Measured rise on the page', 'does not bounce on the ramp again',
    'Initial total momentum is zero', 'Steam mass', 'Therefore the balance reading increases',
    '3.4 cm', '0.82 m s', '9.2 m s', '22.7 N m',
    'limit of proportionality', 'W = U + D', '1.6', '0.30 kg', 'upthrust',
    'Newton\u2019s third law',
    'Therefore, there is a net clockwise moment', 'same line', 'straight line through the origin',
    'W = mg', 'D = 8.9', 'F = 6', '3.43 m s', 'can absorb',
    'k = 0.300', 'Mean diameter =',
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
# margin mark ticks (Jan 2014 standard): blue tick polylines in the
# right margin at x 541.5 to 548.5, Section B only, no MCQ ticks
ticks = 0
mcq_ticks = 0
tick_pages = {}
for pno in range(24):
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if (dr['color'] and abs(dr['color'][0] - 0.078) < 0.02
                and abs(dr['color'][2] - 0.522) < 0.02
                and 540 < r.x0 < 550 and r.width < 10 and r.height < 12):
            ticks += 1
            tick_pages[pno + 1] = tick_pages.get(pno + 1, 0) + 1
            if pno < 7:
                mcq_ticks += 1
print('margin mark ticks found', ticks, 'by page', tick_pages)
if ticks != 70:
    problems.append('margin ticks %d != 70 Section B, no MCQ ticks' % ticks)
if mcq_ticks:
    problems.append('%d margin ticks on MCQ pages, expected none' % mcq_ticks)

mcq_notes = sum(len(ink_spans(p)) for p in range(1, 6))
if mcq_notes < 30:
    problems.append('only %d ink spans on the MCQ pages, margin notes missing?' % mcq_notes)

# comma rule: minimal commas, only sometimes.  No inline division glyphs.
_non6 = ' '.join(s['text'] for pno in range(24) if pno != 12
                 for s in ink_spans(pno))
_q14 = ' '.join(s['text'] for s in ink_spans(12))
if ', so' in _non6 or ', so' in _q14:
    problems.append('comma before so in ink')
if _non6.count(',') + _q14.count(',') > 4:
    problems.append('too many commas in ink')
if 'coincide' in (_non6+_q14).lower():
    problems.append('fancy word coincide in ink')
for ch in ('\u00f7', '\u00bd'):
    if ch in _non6 or ch in _q14:
        problems.append('inline division glyph %r in ink' % ch)
_frac = sum(1 for pno in range(24) for s in ink_spans(pno)
            if abs(s['size'] - 12.5) < 0.05)
if _frac < 60:
    problems.append('only %d fraction-size spans, stacked fractions missing?' % _frac)
print('comma audit: total commas %d comma-so %d; fraction spans %d'
      % (_non6.count(',') + _q14.count(','), _non6.count(', so') + _q14.count(', so'), _frac))


if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA linked - 24 pages, %d ink pages, %d phrases, '
      '70 Section B ticks, no MCQ ticks, colour, crosses + notes OK'
      % (len(EXPECT_ROWS), len(MUST_HAVE)))
