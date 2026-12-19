"""Content QA for WPH01 June 2014 linked solved paper."""
import sys

import fitz

PDF = '/home/z/my-project/download/wph01-2014-june-solved-linked.pdf'
doc = fitz.open(PDF)
problems = []

if doc.page_count != 28:
    problems.append('page count %d != 28' % doc.page_count)

ALL = ''.join(p.get_text() for p in doc)
for token in ('P42926XA', 'Physics on the Go', 'WPH01/01'):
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


EXPECT_ROWS = {1: 3, 2: 2, 3: 5, 4: 5, 5: 2, 6: 5, 7: 2,
               9: 9, 10: 10, 11: 6, 12: 8, 13: 6, 14: 12,
               15: 6, 16: 6, 17: 9, 18: 12, 19: 6, 20: 9,
               21: 5, 22: 5, 24: 14, 25: 10}
for pno, n in EXPECT_ROWS.items():
    spans = ink_spans(pno)
    if len(spans) < n:
        problems.append('page %d: %d ink spans, expected >= %d'
                        % (pno + 1, len(spans), n))

MUST_HAVE = [
    'malleable under compression', 'large plastic deformation',
    'elastic behaviour at low stresses', 'seismic vibrations',
    'independent of', 'same horizontal velocity',
    'Only force on the ball is weight', 'directly above',
    '0.16 N', 'about 0.2 N', '0.055 N', '0.06 N',
    'Newton third law', 'equal and opposite',
    'resultant', '47.5 m', '114.3 N', '5429 J', 'about 5 kJ',
    '452 W', '450 W', 'weight of hanging masses',
    'starts from rest', 'total mass being accelerated',
    'total accelerated mass', 'Human reaction time', 'Parallax',
    '1.06', 'each second', '1.92', 'about 2 GW',
    '1.539', '3.154', '4.85', 'thermal energy',
    'lower flow rate', 'each second',
    'compression', 'tension', 'strong under compression',
    'strong under tension', 'brittle', 'ductile',
    'elastic limit or yield point', 'permanent deformation',
    '150 MPa', '176', '177', 'deforming force is removed',
    'little or no increase in stress',
    'upthrust', 'drag', 'Upthrust', 'Density of air decreases',
    'Envelope volume increases', '4.86', '4.9',
    '491', 'about 500', 'Air resistance acted', '317',
    'Watch out',
]
joined_lines = []
for pno in range(28):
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
# annotation bans: identical magnets must not justify Q13(c), energy
# lost wording must not appear, tough must not appear in Q11
for banned in ('identical magnets', 'energy is lost', 'energy lost',
               'tough'):
    if banned in joined.lower():
        problems.append('banned phrase present %r' % banned)

for i, pg in enumerate(doc, 1):
    for s in ink_spans(i - 1):
        if s['color'] != 0x142985:
            problems.append('page %d ink span not #142985 (%#x) %r'
                            % (i, s['color'], s['text'][:40]))
        for ch in ('\u2014', '\u2013', ':', ';'):
            if ch in s['text']:
                problems.append('page %d banned %r in ink %r'
                                % (i, ch, s['text'][:50]))

# margin mark ticks: blue tick polylines in right margin x 541.5-548.5
ticks = 0
tick_pages = []
for pno in range(28):
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if (dr['color'] and abs(dr['color'][0] - 0.078) < 0.02
                and abs(dr['color'][2] - 0.522) < 0.02
                and 540 < r.x0 < 550 and r.width < 10 and r.height < 12):
            ticks += 1
            tick_pages.append(pno + 1)
print('margin mark ticks found', ticks, 'pages', sorted(set(tick_pages)))
if ticks != 70:
    problems.append('margin ticks %d != 70 Section B, no MCQ ticks' % ticks)
if any(pg <= 8 for pg in tick_pages):
    problems.append('MCQ page carries a margin tick')

mcq_notes = sum(len(ink_spans(p)) for p in range(1, 8))
if mcq_notes < 20:
    problems.append('only %d ink spans on MCQ pages' % mcq_notes)

all_ink = ' '.join(s['text'] for pno in range(28)
                   for s in ink_spans(pno))
if ', so' in all_ink:
    problems.append('comma before so in ink')
if all_ink.count(',') > 4:
    problems.append('too many commas in ink: %d' % all_ink.count(','))
# fancy-word audit: kept words are QP/MS/spec or plain English
# (viscosity, gradient, ductile, malleable, elastic, parallax,
# resultant, displaced, brittle, equilibrium, deformation)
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
if frac < 25:
    problems.append('only %d fraction-size spans' % frac)
print('comma audit: total commas %d comma-so %d; fraction spans %d'
      % (all_ink.count(','), all_ink.count(', so'), frac))

if problems:
    print('FAIL %d content problems' % len(problems))
    for p in problems:
        print('  ', p)
    sys.exit(1)
print('PASS content QA - 28 pages, %d ink pages, %d phrases, '
      '70 Section B ticks, 3 trap flags OK' % (len(EXPECT_ROWS), len(MUST_HAVE)))
