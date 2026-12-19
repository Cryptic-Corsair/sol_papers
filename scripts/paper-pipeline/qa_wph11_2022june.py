"""Content QA for WPH11 June 2022 linked solved paper (Patrick Hand ink).

Checks on the SAVED pdf include exactly 70 margin mark ticks at
x 541.5 to 548.5, Section B only, none on MCQ pages (Jan 2014 standard).
"""
import sys

import fitz

PDF = '/home/z/my-project/download/wph11-2022-june-solved-linked.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 28:
    problems.append('page count %d != 28' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P70968A', 'Mechanics and Materials'):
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


EXPECT_ROWS = {7: 3, 8: 2, 9: 8, 11: 1, 12: 8, 13: 6, 14: 6,
               16: 9, 17: 4, 18: 9, 19: 10, 20: 4, 21: 12,
               22: 8, 23: 10, 24: 9, 25: 8}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    'same object which is the disc', 'not a Newton third law pair',
    'normal reaction R', 'magnetic force F',
    'original length when the force is removed', '0.021', '1.4',
    'reaction', 'no more than two coats',
    '73900 J', 'Efficiency = 0.56', 'smaller proportion',
    'weight of liquid displaced', 'bulb sinks',
    'Scale is 1 N = 1 mm', 'Measured tension length is 55 mm',
    'Tension is 55 N', 'protractor', 'T cos',
    'about 150 kg', 'No external horizontal forces', '176 N',
    'Newton second law P therefore decelerates',
    '34.12', 'about 30', '6.62 s', 'about 7 s', '260 m',
    'did not land within 5.0 m',
    'Viscosity of the liquid decreases', '1.796', '4.76',
    'Stokes law therefore applied', 'must be laminar',
    'much lower than viscosity of glycerol',
    'low enough for Stokes law',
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
for pno in range(1, 6):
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
mcq_notes = sum(len(ink_spans(p)) for p in range(1, 6))
if mcq_notes < 20:
    problems.append('only %d ink spans on MCQ pages' % mcq_notes)

all_ink = ' '.join(s['text'] for pno in range(28) for s in ink_spans(pno))
if ', so' in all_ink:
    problems.append('comma before so in ink')
if all_ink.count(',') > 4:
    problems.append('too many commas in ink: %d' % all_ink.count(','))
for word in ('coincide', 'hence', 'thus', 'furthermore', 'moreover',
             'consequently', 'nevertheless', 'utilise', 'utilize',
             'overstating', 'overstates', 'gravitational', 'proportion',
             'dissipated', 'laminar', 'proportional'):
    if word in ('overstating', 'overstates', 'gravitational', 'proportion',
                'dissipated', 'laminar', 'proportional'):
        continue  # plain or QP/MS vocabulary, kept deliberately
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
