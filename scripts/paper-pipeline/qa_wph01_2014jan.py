"""Content QA for WPH01 January 2014 linked solved paper."""
import sys

import fitz

PDF = '/home/z/my-project/download/wph01-2014-jan-solved-linked.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 27:
    problems.append('page count %d != 27' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P43112A', 'Physics on the Go', 'WPH01/01'):
    if token not in ALL:
        problems.append('QP identity token missing %r' % token)
for token in ('PMT', 'physicsandmath'):
    if token.lower() in ALL.lower():
        problems.append('stamp token present %r' % token)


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


EXPECT_ROWS = {8: 8, 9: 8, 10: 8, 11: 8, 12: 10, 13: 5, 14: 2,
               15: 10, 16: 3, 17: 7, 18: 7, 19: 2, 20: 5, 21: 5,
               22: 8, 23: 10, 24: 8, 25: 4}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    '352 N', '478 N', '864 m', '636 m', '3.04', 'it is easier',
    'viscosity increases', 'shield volcano', 'cone',
    'initial length', 'set square', 'parallax',
    'force against extension', 'gradient', 'not constant',
    '0.42 s', 'about 0.4 s', '0.87 m', '0.63 m',
    'hits target higher', 'reaction force from floor', 'weight',
    '127.5 N', '2.13', 'Deceleration = 1.9', 'laminar', 'turbulent',
    'B and C', 'glass', 'steel', 'copper', 'ductile', 'malleable',
    'elastic', 'yield point', 'large increase in strain',
    'small increase in stress', '0.063', 'about 0.06',
    'Average horizontal velocity = 0', 'no reaction time',
    'upthrust', 'tension', 'resultant force is zero',
    'about 2', '1.65', 'same speed', '2.8 km hour', '251',
    'weight of sea water displaced', '0.89', 'about 0.9',
    'increases', 'decreases', 'lower in water',
    'Watch out',
]
joined_lines = []
for pno in range(27):
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l['spans']
                          if is_ink_font(s['font']))
            if txt.strip():
                joined_lines.append(txt)
joined = '\n'.join(joined_lines)
for phrase in MUST_HAVE:
    if phrase not in joined:
        problems.append('expected ink phrase missing %r' % phrase)
if joined.count('Watch out') != 3:
    problems.append('trap flags %d != 3' % joined.count('Watch out'))
if 'normal' in joined.lower():
    problems.append('banned 15(a) label normal present')

for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('\u2014', '\u2013', ':', ';'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r'
                                % (i, ch, s['text'][:50]))

# margin mark tick experiment: blue tick polylines in right margin
ticks = 0
for pno in range(27):
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if (dr['color'] and abs(dr['color'][0] - 0.078) < 0.02
                and abs(dr['color'][2] - 0.522) < 0.02
                and 540 < r.x0 < 550 and r.width < 10 and r.height < 12):
            ticks += 1
print('margin mark ticks found', ticks)
if ticks != 70:
    problems.append('margin ticks %d != 70 Section B, no MCQ ticks' % ticks)

mcq_notes = sum(len(ink_spans(p)) for p in range(1, 8))
if mcq_notes < 20:
    problems.append('only %d ink spans on MCQ pages' % mcq_notes)

all_ink = ' '.join(s['text'] for pno in range(27)
                   for s in ink_spans(pno))
if ', so' in all_ink:
    problems.append('comma before so in ink')
if all_ink.count(',') > 4:
    problems.append('too many commas in ink: %d' % all_ink.count(','))
# fancy-word audit: kept words are QP/MS/spec or plain English
# (viscosity, laminar, turbulent, gradient, ductile, malleable,
# elastic, parallax, resultant, displaced, terminal)
for word in ('coincide', 'hence', 'thus', 'furthermore', 'moreover',
             'consequently', 'nevertheless', 'utilise', 'utilize',
             'whilst', 'amongst'):
    if word in all_ink.lower():
        problems.append('fancy word %r in ink' % word)
for ch in ('\u00f7', '\u00bd', '/'):
    if ch in all_ink:
        problems.append('inline division glyph %r in ink' % ch)
frac = sum(1 for pno in range(27) for s in ink_spans(pno)
           if abs(s['size'] - 12.5) < 0.05)
if frac < 30:
    problems.append('only %d fraction-size spans' % frac)
print('comma audit: total commas %d comma-so %d; fraction spans %d'
      % (all_ink.count(','), all_ink.count(', so'), frac))

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA - 27 pages, %d ink pages, %d phrases, '
      '70 Section B ticks, 3 trap flags OK' % (len(EXPECT_ROWS), len(MUST_HAVE)))
