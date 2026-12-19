"""Content QA for the final version of WPH11 June 2020 (benchmark grade).

Checks on the SAVED pdf:
  * page count 28 (the original QP pages, no annexes)
  * QP identity tokens
  * ink spans present on every Section B page (Patrick Hand, dark blue)
  * expected answer phrases from the mark scheme appear in the ink
  * stacked fractions present (12.5 pt fraction spans) and no inline
    a/b fraction or division sign survives in the main ink
  * 10 MCQ crosses AND margin notes present on the MCQ pages
  * no banned punctuation in any ink span
  * exactly 70 margin mark ticks at x 541.5, Section B only, none on MCQ pages
"""
import fitz
import sys

PDF = '/home/z/my-project/download/wph11-2020-june-solved-final.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 28:
    problems.append('page count %d != 28' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P62591', 'Tuesday 12 May 2020', 'Mechanics and Materials'):
    if token not in ALL:
        problems.append('QP identity token missing %r' % token)

def is_ink_font(name):
    n = name.lower()
    return 'pat' in n or 'wk' in n or 'wenkai' in n

def ink_spans(pno):
    out = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if is_ink_font(s['font']):
                    out.append(s)
    return out

# ink span census (0-based page -> minimum span count on that page)
EXPECT_ROWS = {6: 40, 7: 9, 9: 3, 10: 12, 11: 11, 13: 9, 14: 5, 15: 2,
               16: 8, 17: 12, 19: 16, 20: 24, 21: 11, 22: 28, 23: 14,
               24: 14, 25: 30}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    '72.2 kW', '53.2 kW', 'efficiency = 0.74',
    'not a Newton’s third law pair', 'resultant force in the vertical',
    'force of the wire', 'force of the hinge', 'weight of the flagpole',
    '323 N < 350 N', 'will not break',
    'second terminal velocity is lower',
    'reached terminal velocity before the timing begins',
    'weight of the solid sphere', 'viscous drag force',
    'temperature of the oil was greater',
    'limit of proportionality', 'behaves plastically',
    'same force acts through both springs', 'k is halved',
    '57 m s', 't = 5.85 s', 's = 49.7 × 5.85 = 291 m',
    '7.9 km', 'flare can be seen', 'taken to be negligible',
    'Momentum is conserved', '6.3 m s', '6.6 N',
    'Mg = 2T sin θ', 'tension T',
    'gradient of the steel graph', '72.8 MPa',
    'steel core increases the stiffness',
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

# stacked fractions: fraction-size spans exist, and no main ink span
# carries an inline slash fraction or a division sign
frac_spans = 0
for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if abs(s['size'] - 12.5) < 0.05 and s['text'].strip():
            frac_spans += 1
        if abs(s['size'] - 17.5) < 0.05 and ('/' in s['text'] or '÷' in s['text']):
            problems.append('page %d inline fraction/division in main ink %r'
                            % (i, s['text'][:50]))
if frac_spans < 30:
    problems.append('only %d stacked-fraction spans found, expected >= 30'
                    % frac_spans)

# colour + banned punctuation across every ink span in the file
for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('—', '–', ':', ';'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r'
                                % (i, ch, s['text'][:50]))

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
for pno in range(28):
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if (dr['color'] and abs(dr['color'][0] - 0.078) < 0.02
                and abs(dr['color'][2] - 0.522) < 0.02
                and 540 < r.x0 < 550 and r.width < 10 and r.height < 12):
            ticks += 1
            tick_pages[pno + 1] = tick_pages.get(pno + 1, 0) + 1
            if pno < 6:
                mcq_ticks += 1
print('margin mark ticks found', ticks, 'by page', tick_pages)
if ticks != 70:
    problems.append('margin ticks %d != 70 Section B, no MCQ ticks' % ticks)
if mcq_ticks:
    problems.append('%d margin ticks on MCQ pages, expected none' % mcq_ticks)

mcq_notes = sum(len(ink_spans(p)) for p in range(1, 6))
if mcq_notes < 30:
    problems.append('only %d ink spans on the MCQ pages, margin notes missing?' % mcq_notes)

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA final - 28 pages, %d ink pages, %d phrases, %d fraction '
      'spans, 70 Section B ticks, no MCQ ticks, colour, crosses + notes OK'
      % (len(EXPECT_ROWS), len(MUST_HAVE), frac_spans))
