"""QA audit of wph02-2016-jan-solved.pdf (mirrors the January 2018 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2016-jan-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 24
all_text = ''.join(p.get_text() for p in doc)
assert 'P46952A' in all_text and 'WPH02/01' in all_text
assert 'Wednesday 20 January 2016' in all_text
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
    'the ampere and the second are SI', 'base units',
    'so Y is a rarefaction,', 'making C correct.',
    'diffraction is wave behaviour, so electrons sometimes behave as',
    'y greater than 45 degrees, D.', 'measured from the boundary',
    '\u03bb = 2L, C.', '2 V \u00f7 2.0 A = 1.0 \u03a9, B.',
    'the heard frequency increases, B.', 'longitudinal sound wave',
    'W = QV = 3.0 \u00d7 6.0 = 18 J, D.', 'from v = f\u03bb the wavelength decreases, C.',
    # Q11
    '590 \u00d7 9.5 = 5605 W.', '5605 \u00d7 0.26 = 1457 W, which is about 1500 W (2 s.f.).',
    '2 \u00d7 1460 = 2920 W', '2920 \u00f7 32 = 91.25 A',
    '180 000 \u00f7 91.25 =', '1973 s, which is about 2000 s (about 33 minutes).',
    '2000 s', 't = Q \u00f7 I, so it is the', 'orbiter draws current,',
    # Q12
    'more energy is transferred to the lattice', 'ions (atoms) of the semiconductor.',
    'releases more charge carriers', 'carriers available (n)',
    'I = nAvq', 'relative increase in', 'R = V \u00f7 I',
    'resistance of the thermistor decreases as the p.d. is increased.',
    'rises more steeply as the p.d. grows', 'symmetrical about the origin.',
    # Q13
    'A photon is absorbed by the metal', 'emitted from the surface as a photoelectron.',
    'of the form E', ' = hf \u2212 \u03c6, so the y intercept',
    'Extrapolating the line back to f = 0 gives',
    '\u03c6 = 6.0 \u00d7 10', 'crosses the f axis at f', ' = 10.4 \u00d7 10',
    'At the threshold hf', ' = \u03c6, so h = \u03c6 \u00f7 f', '5.8 \u00d7 10',
    'no photoelectrons are emitted below a threshold',
    'wave theory says the energy delivered builds up with',
    'emission should happen at any frequency.',
    # Q14
    'discrete (specific, allowed) energy', 'electron in an atom can have.',
    'gain energy and are', 'excited, moving up to a higher energy level.',
    'falls back to a lower level emits the energy as',
    'E = hf = 6.63 \u00d7 10', '3.38 \u00d7 10', '1.60 \u00d7 10', '2.11 eV.',
    '2.11 eV above the \u22125.14 eV', '\u22125.14 + 2.11 = \u22123.03 eV.',
    'own set of energy levels', 'photon energies) differ from element to',
    'light of different', 'so each spectrum is different.',
    '\u22123.03 eV',
    # Q15
    'divide that time by 2 to get the one way travel time.',
    'Multiply this by the speed of light',
    's = vt = 3.0 \u00d7 10', '= 0.060 m, a pulse 6 cm long.', '0.060 m',
    'known to the nearest millimetre', '1 km is a million times larger',
    'quoting the distance to the', 'nearest km is justified.',
    '3.8 cm per year comes from a change of', 'over a metre over 40 years',
    'measured with a 6 cm pulse, so it is', 'justified too.',
    'Short pulses can be told apart', 'returning pulse matches which pulse that was sent out.',
    '115 \u00d7 10', '1.15 \u00d7 10', '1.2 \u00d7 10', 'diffracts) when it',
    'spreading weakens the', 'signal sent to the Moon and the reflected signal',
    'comparable in size', 'to the wavelength.  The 75 cm aperture is more than a million',
    'times the wavelength,', 'so diffraction is minimised and the beam stays narrow enough to',
    'give a detectable reflection.',
    # Q16
    'low load resistance of 0.1 \u03a9', '7.2 A against 2.7 A).',
    '10 \u03a9 the series arrangement gives the larger current (0.55 A',
    'against 0.14 A).', 'Fresh water is a poor conductor',
    'series gives the larger current, so the results support it.',
    '6.9 = 3.3 + (1.5 \u00d7 r),', 'r = (6.9 \u2212 3.3) \u00f7 1.5 = 2.4 \u03a9',
    '2.4 \u00f7 5', '= 0.48 \u03a9.', '0.48 \u03a9',
    'would take a share of the p.d.', 'p.d. across the ammeter as well as across the load.',
    'read less than the terminal p.d. of the cells.',
    'l = 0.135 m and A = 0.030 m \u00d7 0.050 m =', '1.5 \u00d7 10',
    'RA \u00f7 l = 1200 \u00d7 1.5 \u00d7 10', '= 13.3 \u03a9 m, which is 13 \u03a9 m to 2 s.f.',
    '13 \u03a9 m', 'E = VIt = 45 \u00d7 0.12 \u00d7 5 \u00d7 10',
    '400 \u00d7 0.027 = 10.8 J,', 'which is 11 J to 2 s.f.', '11 J',
    # Q17
    'video camera (or phone), with a scale', 'so distances can be measured from the',
    'Play the recording back frame by frame', 'ripple takes to travel a known distance.',
    'observer\u2019s reaction time, so the', 'measured time carries that error.',
    'replayed frame by frame, which removes the reaction time error.',
    'attached to the same vibrating bar', 'oscillate with the same frequency.',
    'constant phase relationship', 'which is what coherent means.',
    'two sets of circular waves that spread out and', 'superpose (interfere) where they cross.',
    'path difference from the two rods is a whole', 'number of wavelengths n\u03bb, the two waves arrive in phase (in step).',
    'superpose constructively, giving a maximum amplitude, so', 'lines like X are lines of maximum disturbance.',
    '(n + \u00bd)\u03bb, the waves arrive in', 'antiphase (exactly out of step).',
    'superpose destructively, giving a minimum (almost zero)', 'amplitude, so regions like Y are almost calm.',
    'Photograph 2 is actual size', 'Measuring across at least 4 waves and dividing by 4 gives',
    'a wavelength of \u03bb = 1.25 cm.', 'v = f\u03bb, so f = v \u00f7 \u03bb = 25.2 \u00f7 1.25 =',
    '20.2 Hz,', 'which is 20 Hz to 2 s.f.', '20 Hz',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once, usage matches the plan ----
plan = {5: 6, 6: 6, 8: 8, 9: 3, 10: 12, 11: 6, 12: 11, 13: 11, 14: 13,
        16: 13, 17: 8, 18: 7, 19: 4, 21: 17}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 14 pages)' % sum(plan.values()))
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
assert blocks == {1: 3, 2: 2, 3: 3, 4: 2}, 'expected ten note blocks'
doc.close()
print('QA PASS')
