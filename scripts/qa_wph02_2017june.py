"""QA audit of wph02-2017-june-solved.pdf (mirrors the January 2017 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2017-june-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 24
all_text = ''.join(p.get_text() for p in doc)
assert 'P48424A' in all_text and 'WPH02/01' in all_text
assert 'Thursday 8 June 2017' in all_text
for bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
            'pastpaperhub', 'papersdaddy', 'savemyexams', 'bestexamhelp'):
    assert bad not in all_text.lower(), 'stamp text found'
print('identity OK, no source stamps')

# ---- collect ink spans ----
ink = []
for pno, page in enumerate(doc):
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                f = sp['font']
                if f in ('wkM', 'wkR') or 'LXGW' in f or 'wk' in f:
                    ink.append((pno, sp['bbox'][0], sp['origin'][1], sp['text'], f, sp['size']))
print('ink spans found:', len(ink))
assert len(ink) > 250, 'too few ink spans'

joined = ''.join(t for _, _, _, t, _, _ in ink)
joined = joined.replace('\u2011', '-')
for bad, name in (('\u2014', 'em dash'), ('\u2013', 'en dash'), (':', 'colon'),
                  (';', 'semicolon')):
    assert bad not in joined, 'ink contains %s' % name
print('no em dashes, no en dashes, no colons, no semicolons in ink')

# ---- expected content present in ink ----
line_map = {}
for pno, x0, y, t, f, size in ink:
    line_map.setdefault((pno, round(y, 1)), []).append((x0, t))
line_texts = []
for key in sorted(line_map):
    segs = sorted(line_map[key])
    line_texts.append(''.join(t for _, t in segs))
joined = ' '.join(line_texts)
joined = joined.replace('\u2011', '-')
must_have = [
    # MCQ notes
    'SI base units, A.', 'miss the milli prefix', 'the diode shape, A.',
    'joules per second per square metre, D.',
    'the observed frequency is higher, B.', 'so efficiency = mgh \u00f7 Pt, A.',
    'antiphase, \u03c0 radians, C.', 'greatest displacement from',
    'the Planck constant, A.', 'which is 3 V, A.',
    # Q11
    'three complete loops', '1.5\u03bb', '64 cm', 'adjacent loops',
    '180\u00b0, or \u03c0 radians', 'reflected at the fixed end',
    'superpose constructively', 'nodes of zero amplitude',
    # Q12
    'matched to its own pulse', 's = 2 \u00d7 0.10 m', '5.88 \u00d7 10',
    '5.9 \u00d7 10', 'inclined, so the ultrasound pulse',
    'away from the car, not straight back', 'much narrower than the pulse',
    # Q13
    'lowest possible energy levels', 'f = c \u00f7 \u03bb', '4.55 \u00d7 10',
    'E = hf', '1.88 eV', '\u22121.51 eV to \u22123.39 eV', 'a loss of 1.88 eV',
    '3.58 \u00d7 10', '13.6 eV', '2.18 \u00d7 10', '1.4 \u00d7 10',
    'matches the gap', 'certain energy gaps exist',
    'go missing from the emerging light',
    # Q14
    'per unit charge', 'whole circuit', 'overheat and damage the battery',
    'six plotted points', 'intercept \u03b5 = 6.0 V',
    '(0, 6.0) and (1.2, 1.0)', 'so r = 4.2 \u03a9', '6.0 V', '4.2 \u03a9',
    'R and r each take half', '= 3.0 V', '= 0.71 A', 'P = V', '2.14 W',
    '2.1 W',
    # Q15
    'longitudinal wave', 'compressions and rarefactions',
    'air molecules oscillate', 'parallel to the direction',
    'spreading of a wave', "listener's head", 'left ear staying constant',
    'right ear curve lies below', 'travelled further', 'greater area',
    'shorter wavelengths, so they are diffracted',
    'falls as the frequency increases',
    # Q16
    'colliding with the ions', 'range of velocities', '= 10 \u03a9',
    'R = \u03c1L \u00f7 A', '6.08 \u00d7 10', '6.1 \u00d7 10',
    'ions in the tungsten lattice gain energy',
    'vibrations about their fixed positions', 'greater rate of collisions',
    'I = nqvA', 'smaller current', 'resistivity increases with it',
    'low resistance', 'current surge', 'snap the filament',
    # Q17
    'oscillations (vibrations) happen', 'perpendicular to the',
    'one single plane', 'Only transverse waves',
    'plane of polarisation of the lenses', 'partially polarised, so much of',
    'never reaches the eye', 'fish look darker', 'Filter A should be used',
    'A transmits vertically', 'so a component of it always passes',
    # Q18
    'sin c = 1 \u00f7 \u03bc', '0.4167', '24.6\u00b0, about 25\u00b0',
    'angle of incidence of 57\u00b0', 'total internal reflection',
    'inside the diamond', '(1 \u00f7 2.0) = 30\u00b0',
    'greater range of angles of incidence', 'more reflections (sparkle)',
    'sin r = \u03bc sin 20\u00b0', '55.2\u00b0, about 55\u00b0',
    '43.2\u00b0, about 43\u00b0', '12.0\u00b0, about 12\u00b0', '\u00b11.0\u00b0',
    'told apart with a protractor',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once ----
plan = {6: 12, 7: 9, 8: 4, 9: 11, 10: 11, 11: 5, 12: 12, 13: 10, 14: 12,
        15: 4, 16: 19, 17: 12, 18: 4, 19: 8, 20: 6, 21: 9}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 16 pages)' % sum(plan.values()))
notes = {}
for pno, x0, y, t, f, size in ink:
    if pno in (1, 2, 3, 4, 5) and 9.0 <= size <= 10.0:
        notes.setdefault(pno, []).append(round(y, 1))
blocks = {}
for p, ys in notes.items():
    ys = sorted(set(ys))
    n = 1
    for a, b in zip(ys, ys[1:]):
        if b - a > 20.0:
            n += 1
    blocks[p] = n
print('MCQ note blocks per page:', {p + 1: v for p, v in sorted(blocks.items())})
assert blocks == {1: 2, 2: 3, 3: 2, 4: 2, 5: 1}, 'expected ten note blocks'
doc.close()
print('QA PASS')
