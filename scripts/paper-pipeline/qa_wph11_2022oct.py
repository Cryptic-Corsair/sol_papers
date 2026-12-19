"""Content QA for WPH11 October 2022 linked solved paper (Patrick Hand ink).

Checks on the SAVED pdf include exactly 70 margin mark ticks at
x 541.5 to 548.5, Section B only, none on MCQ pages (Jan 2014 standard).
"""
import sys

import fitz

PDF = '/home/z/my-project/download/wph11-2022-oct-solved-linked.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 28:
    problems.append('page count %d != 28' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P71878A', 'Mechanics and Materials'):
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


EXPECT_ROWS = {7: 8, 9: 8, 10: 6, 11: 6, 12: 6, 13: 7, 14: 9,
               15: 6, 16: 7, 17: 9, 18: 5, 19: 6, 20: 13,
               21: 5, 22: 10, 23: 10, 24: 6}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    'vector sum of all forces', '2.4 kN forwards', '0.32',
    'Engine force F is still 5.5 kN', '2.64',
    '3.78', 'can support a weight of 150 N', 'ΔF = 60 N',
    'Δx = 4.6 mm', '1.30', '1.3',
    'moments about G balance', 'P is less than R',
    'Take moments about the centre of the wheel', '0.30 m',
    'weight of air displaced', '0.5886', '0.498 N upwards', '0.5 N',
    'Initially air resistance is zero',
    'constant terminal velocity',
    'about 0.8 s', '2.72 m', 'does not go over wall',
    'no resultant external force', '807.5', '775.0',
    'momentum is not conserved', 'transferred to thermal energy',
    '6.91', '5.65', 'viscosity increases',
    'terminal velocity decreases as foram sinks deeper',
    'force from truck', 'force from rails', 'air resistance 3.0',
    'same type of force', 'different bodies',
    'gravitational force', 'contact force',
    '32250 J', '14.998 m', '13241 J', '19009 J', '1.90',
    'only significant forces', 'no work against gravity',
    'speed increases',
]
joined_lines = []
for pno in range(28):
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans'] if is_ink_font(s['font']))
            if txt.strip():
                joined_lines.append(txt)
joined = '\n'.join(joined_lines)
for phrase in MUST_HAVE:
    if phrase not in joined:
        problems.append('expected ink phrase missing %r' % phrase)

for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('\u2014', '\u2013', ':', ';'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r'
                                % (i, ch, s['text'][:50]))

blue_crosses = 0
for pno in range(1, 7):
    for dr in doc[pno].get_drawings():
        if dr['color'] and abs(dr['color'][0] - 0.078) < 0.02 \
                and abs(dr['color'][2] - 0.522) < 0.02:
            blue_crosses += 1
if blue_crosses < 20:
    problems.append('only %d blue MCQ strokes found' % blue_crosses)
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
            if pno < 7:
                mcq_ticks += 1
print('margin mark ticks found', ticks, 'by page', tick_pages)
if ticks != 70:
    problems.append('margin ticks %d != 70 Section B, no MCQ ticks' % ticks)
if mcq_ticks:
    problems.append('%d margin ticks on MCQ pages, expected none' % mcq_ticks)
mcq_notes = sum(len(ink_spans(p)) for p in range(1, 7))
if mcq_notes < 20:
    problems.append('only %d ink spans on MCQ pages' % mcq_notes)

all_ink = ' '.join(s['text'] for pno in range(28) for s in ink_spans(pno))
if ', so' in all_ink:
    problems.append('comma before so in ink')
if all_ink.count(',') > 4:
    problems.append('too many commas in ink: %d' % all_ink.count(','))
# fancy-word audit: checked words kept only where QP/MS/spec or plain
# English (vector, gradient, viscosity, spherical, displaced,
# gravitational, significant, perpendicular, terminal, resultant)
for word in ('coincide', 'hence', 'thus', 'furthermore', 'moreover',
             'consequently', 'nevertheless', 'utilise', 'utilize',
             'whilst', 'amongst'):
    if word in all_ink.lower():
        problems.append('fancy word %r in ink' % word)
for ch in ('\u00f7', '\u00bd', '/'):
    if ch in all_ink:
        problems.append('inline division glyph %r in ink' % ch)
frac = sum(1 for pno in range(28) for s in ink_spans(pno)
           if abs(s['size'] - 12.5) < 0.05)
if frac < 40:
    problems.append('only %d fraction-size spans' % frac)
print('comma audit: total commas %d comma-so %d; fraction spans %d'
      % (all_ink.count(','), all_ink.count(', so'), frac))

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA - 28 pages, %d ink pages, %d phrases, '
      '70 Section B ticks, no MCQ ticks, colour, crosses + notes OK'
      % (len(EXPECT_ROWS), len(MUST_HAVE)))
