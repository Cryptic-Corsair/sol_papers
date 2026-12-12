"""QA audit of wph02-2018-june-solved.pdf (mirrors the Jan 2018 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2018-june-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 28
all_text = ''.join(p.get_text() for p in doc)
assert 'P51634A' in all_text and 'WPH02/01' in all_text
assert 'Friday 18 May 2018' in all_text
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
    '4 \u03a9 \u00f7 2 = 2 \u03a9, B.', 'reciprocal of the correct answer',
    'motion of one point in time only, D.',
    '41.1 cm reading is anomalous', '49.8 cm to the nearest 0.1 cm, A.',
    'not determined by the pulse length.',
    'diffracted by the graphite crystal, C.',
    '500 \u00d7 0.30 \u00f7 2.0 = 75 W m', 'uses the efficiency incorrectly.',
    'I = nqvA', 'four times the cross sectional area', 'v \u00f7 4, A.',
    'readings in short time intervals, B.',
    'area under the current time graph equals It',
    'greatest impact on its resistance, D.',
    # Q11
    'A = \u03c0r', '= 6.36 \u00d7 10', 'R = \u03c1L \u00f7 A',
    '= 49.5 \u03a9.', '50 \u03a9',
    'lower resistance (R = \u03c1L \u00f7 A)', 'same p.d. V is across each',
    'P = V', 'dissipates more power', 'higher temperature than the other cylinder.',
    # Q12
    '\u22125.85 eV to \u22127.65 eV', '= 1.8 eV', '2.88 \u00d7 10',
    'E = hc \u00f7 \u03bb', '6.9 \u00d7 10', 'own unique set of energy levels',
    'certain differences are possible', 'own colours in the flame.',
    # Q13
    'oscillations (vibrations)', 'in one plane only',
    'contains the direction in', 'which the wave travels.',
    'maximum at 0\u00b0, 180\u00b0 and 360\u00b0', 'parallel to the filter is',
    'falls to a minimum at 90\u00b0 and 270\u00b0', 'never falls to zero',
    'not completely polarised.', 'unpolarised (much less polarised',
    # Q14
    'n = c \u00f7 v, so 1.31', '2.29 \u00d7 10', '2.3 \u00d7 10',
    'less than the critical angle', 'refracts away from the normal',
    'speeds up as it enters the air',
    'sin \u03b8 \u00f7 sin 90\u00b0 = 1 \u00f7 1.31.', '0.763', '49.8\u00b0.', '50\u00b0',
    # Q15
    'makes the filament of the lamp hotter', 'greater amplitude',
    'collide with the ions at a greater rate', 'rate of increase of current',
    'I = 0.51 A.', '6.0 V = 4.2 V + (0.51 A \u00d7 r)', '= 3.5 \u03a9.', '3.5 \u03a9',
    # Q16
    '\u03bb = v \u00f7 f = 340 \u00f7 567 = 0.60 m.', '4.00 \u2212 3.10 = 0.90 m',
    'in antiphase with the wave from S', 'superpose destructively',
    'almost nothing is heard at A',
    'Soft fabrics absorb the energy', 'Tiles placed at varying angles',
    'standing waves cannot form.',
    # Q17
    '2s = v \u00d7 t', '2.6 \u00d7 10', '78 m, so s = 39 m.', '39 m',
    'frequency changed', '(Doppler effect)', 'relative motion',
    'gap between the car', 'frequency received by the car is higher',
    'applies the brakes more', 'negligible reaction time',
    'maintains its distance', 'stopping distances are less',
    # Q18
    'ratio of the resistances', '9.0 \u00d7 120 \u00f7 (120 + 110) = 9.0 \u00d7 120 \u00f7 230 = 4.7 V.',
    '4.7 V', 'p.d. across the variable resistor',
    'equals the p.d. across the 120 \u03a9', 'p.d. across the 110 \u03a9 resistor',
    '295 \u00f7 R = 120 \u00f7 110', 'R = 295 \u00d7 110 \u00f7 120 = 270 \u03a9.',
    'p.d. across XW equals the p.d. across the', 'R \u00f7 300 \u03a9 = 33.0 \u00f7 67.0, so R = 148 \u03a9.',
    '150 \u03a9', 'thinner section of wire', 'greater resistance',
    'actual resistance of the variable resistor is greater',
    'micrometer screw gauge', 'digital calipers', 'different places along the wire',
    'different orientations', 'same or similar, the wire is uniform.',
    # Q19
    'E = hf = 6.63 \u00d7 10', '= 1.3 \u00d7 10', 'work function of zinc',
    '(6.9 \u00d7 10', 'free electrons', 'carry away the',
    'electroscope loses charge', 'gold leaf falls.',
    'One photon interacts with one electron', 'photon energy remains',
    'constant however intense', 'fewer photons arrive each second',
    'fewer electrons are released each second', 'reduces more slowly',
    'emitted instantaneously, even', 'after a time delay.',
    'minimum frequency below which no electrons', 'any frequency.',
    'does not increase the kinetic energy', 'predicts that it would.',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once, usage matches the plan ----
plan = {7: 4, 8: 6, 10: 9, 11: 3, 12: 10, 13: 3, 14: 7, 15: 6, 16: 5,
        17: 5, 18: 5, 19: 4, 20: 11, 21: 8, 22: 11, 23: 6, 24: 14}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 17 pages)' % sum(plan.values()))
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
assert blocks == {1: 2, 2: 2, 3: 2, 4: 1, 5: 2, 6: 1}, 'expected ten note blocks'
doc.close()
print('QA PASS')
