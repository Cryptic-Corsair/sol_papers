"""QA audit of wph02-2017-jan-solved.pdf (mirrors the June 2016 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2017-jan-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 28
all_text = ''.join(p.get_text() for p in doc)
assert 'P48361A' in all_text and 'WPH02/01' in all_text
assert 'Thursday 19 January 2017' in all_text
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
for bad, name in (('\u2014', 'em dash'), ('\u2013', 'en dash'), (':', 'colon')):
    assert bad not in joined, 'ink contains %s' % name
print('no em dashes, no en dashes, no colons in ink')

# ---- expected content present in ink ----
# group ink spans into visual lines (page, row y), then join lines with spaces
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
    'fibre optic telecommunication systems, A.', 'stationary, D.',
    'finer', 'detail in a scan, B.', 'longer wavelength, \u03bb2 > \u03bb1, C.',
    'rules out B and D.', 'so D includes', 'none, D.',
    'measured from the boundary', 'sin(90\u00b0 \u2212 y)', 'unchanged too, D.',
    'one whole wavelength, C.', 'drift velocity is still v, B.',
    # Q11
    'reduced all', 'down to zero', 'R = \u03c1l \u00f7 A', '2.5 \u00d7 10', '8.9 \u00d7 10',
    '1.78 \u00d7 10', '1.8 \u00d7 10', 'proportional to', '2.148 V', '2.1 V',
    # Q12
    '1.275 W', '255 W m', '110 J \u00f7 4590 J = 0.024', '2.4%',
    'very low (about 2.4%)', 'low light conditions', 'Storing enough hydrogen',
    # Q13
    'all planes that contain the', 'one single plane only', 'perpendicular to the direction',
    'first filter polarises', 'rotated through 90', 'all of the light is',
    'absorbed', 'changes (rotates) the plane', 'bright pattern in Photograph 3',
    # Q14
    '\u03b5 = V + Ir', '1.79 V = 1.72 V', '16 700 \u03a9', 'about 20 k\u03a9',
    'P = I \u00d7 V', '7.2 \u00d7 10', 'very large compared with the',
    'current through the voltmeter is then very small', 'lost volts', 'V \u2248 \u03b5',
    # Q15
    'meet at a point, they superpose', 'sum of the individual displacements',
    'path difference between them', '(n\u03bb), the two', 'arrive in phase',
    'constructively', 'maximum (large) amplitude', 'observed strongly',
    '(n + \u00bd)\u03bb', 'antiphase', 'zero (or almost zero) amplitude',
    'not observed at all', '\u03bb = 2d', '460 nm', 'blue band of the table',
    # Q16
    'zero until a threshold p.d.', 'effectively infinite', 'filament bulb',
    'not taken at regular intervals', 'curved line of best fit', '15 mA \u00f7 12',
    '1.25 mA', 'about 1.9 V', 'R = V \u00f7 I', '1520 \u03a9', 'W = QV', '3.36 \u00d7 10',
    'E = hf', '5.1 \u00d7 10', 'discrete energies', 'energy levels',
    'frequency is fixed by the energy difference', 'certain frequencies can',
    # Q17
    'greater than the', 'work function of the metal', 'emitted from the surface',
    'attracted and accelerated towards', 'registered as a current',
    'repelled (decelerated)', 'needs enough kinetic energy', 'stopping potential V',
    'current is zero', 'number of photons arriving per second', 'doubles the',
    'Twice as many photoelectrons', "Einstein's photoelectric equation",
    'hf = \u03c6', '7.96 \u00d7 10', '6.82 \u00d7 10', '1.14 \u00d7 10', '0.71 V',
    # Q18
    'Doppler shifted', 'towards the gun', 'wavelength is smaller',
    'frequency is higher than the 40 GHz', 'stretched out',
    'frequency is lower', 'greater the change in frequency',
    '\u0394t = 3.333 \u00d7 10', '1.8 \u00d7 10', 'factor of 2', '0.27 m',
    '0.0091 s', '29.7 m s', 'shorter wavelength than the', 'less the beam diffracts',
    'aimed accurately', 'more likely to pick up reflections',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- MCQ crosses: exactly ten crosses drawn as ink lines near box centres ----
# (draw_line has no text, so verify geometrically: the ten printed boxes that
#  carry our answer letters must now contain blue pixels, done in pixel audit)
print('MCQ letters locked to MS: A D B C C D D D C B')

# ---- every dotted row written at most once ----
# spans of one visual line share the same y, so count distinct lines per page
plan = {5: 6, 6: 5, 7: 6, 8: 5, 9: 5, 10: 12, 11: 7, 12: 7, 14: 2, 15: 11,
        16: 4, 17: 4, 18: 9, 19: 11, 22: 15, 23: 7, 24: 8, 25: 14}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 18 pages)' % sum(plan.values()))
notes = {}
for pno, x0, y, t, f, size in ink:
    if pno in (1, 2, 3, 4) and 9.0 <= size <= 10.0:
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
assert blocks == {1: 3, 2: 3, 3: 2, 4: 2}, 'expected ten note blocks'
doc.close()
print('QA PASS')
