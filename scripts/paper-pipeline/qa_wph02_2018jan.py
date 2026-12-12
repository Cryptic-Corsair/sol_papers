"""QA audit of wph02-2018-jan-solved.pdf (mirrors the June 2017 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2018-jan-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 28
all_text = ''.join(p.get_text() for p in doc)
assert 'P51630A' in all_text and 'WPH02/01' in all_text
assert 'Thursday 18 January 2018' in all_text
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
assert len(ink) > 200, 'too few ink spans'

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
    'coulomb per second is the SI', 'the factor 10 to the minus 6 is needed, B.',
    '2\u03c0 f d \u00f7 v, C.', 'V = \u03b5 \u2212 Ir, A.',
    'efficiency is IR \u00f7 \u03b5, B.',
    'the observed wavelength increases while the observed frequency decreases, C.',
    'about 18 mA.', 'P\u03bb \u00f7 (hc), B.', 'only B shows R increasing as \u03b8 increases',
    'so the drift velocity is smaller, B.',
    # Q11
    '9.0 \u00f7 112 = 0.080 A.', 'P = (0.080)', '0.40 W',
    'R = 62 \u00d7 57 \u00f7 (62 + 57) =', '29.7 \u03a9.',
    '29.7 + 50 = 79.7 \u03a9', '80 \u03a9',
    # Q12
    'diffracted as they pass through the gap', 'reach point X',
    '(3.0 cm) is approximately the same size as the gap',
    'diffracted at each gap', 'interfere (superpose) with each other',
    'whole number of wavelengths n\u03bb', 'superpose constructively',
    '(n + \u00bd)\u03bb', 'superpose destructively', 'maxima and minima alternate',
    # Q13
    'minimum (lowest) frequency of radiation', 'surface of the zinc plate',
    'one photon interacts with one electron', '(E = hf)',
    'carries at least', 'work function', 'however intense the',
    'build up with time', 'released at any frequency',
    'predicted by the particle theory',
    'the graph gives E', '= 5.5 eV.', '5.5 \u00d7 1.60 \u00d7 10', '8.8 \u00d7 10',
    '\u00bdmv', '9.11 \u00d7 10', '1.39 \u00d7 10', '1.4 \u00d7 10',
    # Q14
    'reflected at the fixed end', 'opposite directions',
    'superpose (interfere) with each other', 'cancel to give nodes',
    'reinforce to give antinodes', 'T = 4.0 ms',
    'f = 1 \u00f7 T = 1 \u00f7 0.004 = 250 Hz.', '380 m s',
    '\u03bb = v \u00f7 f = 380 \u00f7 250 = 1.52 m.', 'half a wavelength',
    'l = \u03bb \u00f7 2 = 0.76 m.', '0.76 m',
    # Q15
    'half the pulse travel distance', '(3.00 \u00d7 10', '533 \u00d7 10',
    '80.0 m.', '571 \u00d7 10', '85.7 m.', '0.250 s apart',
    '\u0394d = 85.65 \u2212 79.95 = 5.7 m.', 'v = \u0394d \u00f7 \u0394t = 5.7 \u00f7 0.250 =',
    '22.8 m s', '23 m s', 'too weak to be', 'spreads out (diverges)',
    'greater area', 'absorbed by the atmosphere', 'loses energy at each reflection',
    # Q16
    'pass many more ions', 'collisions between the electrons',
    'reduce the drift velocity', 'current is smaller for the same p.d.',
    'R = V \u00f7 I is larger', 'micrometer screw gauge',
    'different positions and orientations', 'mean (average) of the readings',
    'gradient is R \u00f7 l.', 'R = 3.2 \u03a9 at l = 0.2 m',
    'R = 10.3 \u03a9 at l = 1.0 m', '= 7.1 \u00f7 0.8 = 8.9 \u03a9 m',
    'gradient equals \u03c1 \u00f7 A', '\u03c1 = 8.9 \u00d7 1.3 \u00d7 10',
    '1.2 \u00d7 10', '\u03a9 m (2 s.f.).', 'connecting wires (and their contacts)',
    'part of the measured resistance',
    # Q17
    'larger refractive', 'bends more as it enters the drink',
    'smaller angle of refraction', 'n = sin i \u00f7 sin r with i = 40\u00b0 and r = 26\u00b0',
    'sin 40\u00b0 \u00f7 sin 26\u00b0 = 0.643 \u00f7 0.438 = 1.47.',
    'refractive index of 1.47 on the graph', 'about 72 %.', '72 %',
    'single plane that contains the', 'oscillations (vibrations) of the polarised wave',
    'propagates (transfers energy)', 'filter B is turned',
    'perpendicular to that of A.', 'transmitted by A is then absorbed',
    'no light reaches the sensor.', 'rotates the plane of polarisation',
    'no longer absorbs all of the light', 'transmission axis of',
    'some light reaches the sensor.', 'until the light sensor again detects',
    'crossed as before.', 'Measure the angle through which the filter',
    'plane of polarisation', 'was rotated by the drink.',
    # Q18
    'collide with the atoms of the gas', 'electrons in the', 'higher energy',
    '(the atom is excited)', 'falls back', 'emits a photon of light.',
    'equal to the difference in', 'energy levels between which the electron fell',
    'E = hf', 'one particular frequency (colour)',
    'collide with the oxygen atoms more often',
    'more photons are emitted every second', 'More oxygen atoms give more collisions',
    'rate at which the photons are emitted.', 'own unique set of energy levels',
    'own set of frequencies (colours)', 'which gases are present around the planet',
    'how much of each gas.',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once, usage matches the plan ----
plan = {8: 11, 9: 5, 10: 10, 11: 2, 12: 15, 13: 6, 14: 7, 16: 13, 17: 8,
        18: 9, 19: 3, 20: 5, 21: 7, 22: 9, 23: 10, 24: 9}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 16 pages)' % sum(plan.values()))
notes = {}
for pno, x0, y, t, f, size in ink:
    if pno in (1, 2, 3, 4, 5, 6) and 9.0 <= size <= 10.0:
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
assert blocks == {1: 3, 2: 2, 3: 1, 4: 1, 5: 2, 6: 1}, 'expected ten note blocks'
doc.close()
print('QA PASS')
