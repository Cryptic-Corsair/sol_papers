"""QA audit of wph02-2015-june-solved.pdf (mirrors the January 2016 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2015-june-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 28
all_text = ''.join(p.get_text() for p in doc)
assert 'P44925A' in all_text and 'WPH02/01' in all_text
assert 'Thursday 4 June 2015' in all_text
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
    'The ampere is one of the SI base units', '1 C = 1 A s)',
    'r = (e \u2212 V) \u00f7 I, D.', 'resistance of the external circuit',
    'Q = It = 1.5 A \u00d7 3600 s = 5400 C, D.', '60 s instead of 3600 s',
    'Finer detail needs a shorter wavelength', 'v = f\u03bb, so a higher frequency gives a shorter wavelength, A.',
    'its resistance falls', 'graph steepens, C.', 'B flattens like a filament lamp',
    'The antinodes oscillate with the largest amplitude, B.',
    'amplitude and the displacement are always zero (A and C)',
    'sound is longitudinal, so D is wrong.',
    'The pipe holds three quarters of a wavelength', '0.75 m = 3\u03bb/4 and \u03bb = 1.00 m, C.',
    'V = E \u00f7 Q = 5.0 \u00f7 2.0 = 2.5 V, B.', 'A divides the other way round',
    'The parallel pair has resistance 1 \u00f7 (1/R + 1/R)', 'the series resistor R adds to that, B.',
    'The wave speed is fixed by the air', 'v = f\u03bb with v unchanged means the wavelength decreases, A.',
    # Q11
    'n is the number of charge carriers per unit volume', 'q is charge in coulombs (C)',
    'the cross sectional area in m', 'the units of nqvA are m',
    'The metre terms cancel', 'which leaves C s', '1 A = 1 C s', 'so the units match.',
    # Q12
    'A longitudinal wave (sound), because the particles displace along the wave direction.',
    'one wavelength',
    # Q13
    'which returning reflection belongs', 'pulses are sent one at a time.',
    'The limiting case is the shortest distance, 50 cm = 0.5 m',
    'The whole pulse must have left the', 't = s \u00f7 v = (2 \u00d7 0.5) \u00f7 3.0 \u00d7 10',
    '3.3 \u00d7 10', 'Ultrasound has a much longer wavelength', 'diffracts (spreads out) far more over 1 km',
    'the reflected signal is too weak.',
    # Q14
    'Polarisation means the oscillations of a wave are confined to a single',
    'plane, and that plane contains the direction of energy transfer.',
    'Light from ordinary sources is unpolarised', 'in all planes perpendicular to the direction of travel.',
    'A polarising filter transmits only the oscillations in one plane.',
    'In Photograph 1 the transmission planes of the two filters are',
    'parallel, so the light polarised by the first filter', 'only slightly darker than one filter alone.',
    'In Photograph 2 one filter has been rotated through 90', 'transmission planes are perpendicular (crossed).',
    'absorbed by the second', 'passes the overlap, which looks much darker.',
    # Q15
    'An electron is excited when it gains energy', 'energy level, further from the nucleus.',
    'The highest frequency needs the largest energy drop', 'highest level, \u22120.9 eV',
    'ground state at \u221213.6 eV.', '\u0394E = 13.6 \u2212 0.9 = 12.7 eV.',
    '12.7 \u00d7 1.60 \u00d7 10', '2.03 \u00d7 10', 'E = hf, so f = E \u00f7 h.',
    'f = 2.03 \u00d7 10', '6.63 \u00d7 10', '3.06 \u00d7 10', 'which is 3.1 \u00d7 10', 'Hz to 2 s.f.',
    '3.1 \u00d7 10', 'Hz',
    # Q16
    'When two (or more) waves meet at a point', 'The resultant displacement is the sum',
    '(a vector sum).',
    'At L1, the path difference is 2.4 \u2212 1.6 = 0.8 m', 'exactly one wavelength',
    'X to L1 = 1.6 m = 2\u03bb and Y to L1 = 2.4 m = 3\u03bb.',
    'arrive at L1 in phase (in step)', 'superpose constructively', 'so the sound is loud.',
    'At Q1, the path difference is 2.1 \u2212 1.7 = 0.4 m', 'half a wavelength', '0.4 m = \u03bb/2',
    'arrive at Q1 in antiphase', 'superpose destructively', 'the sound is quiet.',
    'Music contains many different frequencies', 'not the single note used before.',
    'its own pattern of loud and quiet positions', 'do not stay in step with one another',
    'no fixed overall pattern',
    # Q17
    'Fewer electrons are emitted every second', 'The maximum kinetic energy of the electrons',
    'unchanged, because the frequency has not changed.',
    'On the wave model, a lower intensity means the energy', 'takes longer to collect enough energy',
    'Emission would continue, but more slowly', 'On the particle (photon) model, light arrives in packets',
    'each photon releases one electron', 'fewer photons arrive', 'fewer electrons are released each second.',
    'The photoelectric equation is hf = \u03c6 + ke', 'so \u03c6 = hf \u2212 ke',
    'hf = 6.63 \u00d7 10', '7.3 \u00d7 10', '4.84 \u00d7 10',
    '\u03c6 = 4.84 \u00d7 10', '1.8 \u00d7 10', '3.04 \u00d7 10', 'which is 3.0 \u00d7 10', 'J to 2 s.f.',
    '3.0 \u00d7 10', 'J',
    # Q18
    'At a radiation flux of 0.25 W m', 'the graph gives a resistance of', '0.5 k\u03a9 for the LDR (500 \u03a9).',
    'The same current flows through the LDR', 'in the ratio of their resistances.',
    'The p.d. across XY is the p.d. across the LDR', 'switches on when this reaches 0.60 V, so',
    '0.60 \u00f7 6.0 = 0.5 \u00f7 (R + 0.5)', '(R + 0.5) = 6.0 \u00d7 0.5 \u00f7 0.60 = 5.0 k\u03a9',
    'R = 5.0 \u2212 0.5 = 4.5 k\u03a9', '4.5 k\u03a9',
    'Sensors and a data logger can record continuously', 'much smaller increments between them.',
    'captured and stored digitally', 'plot the graph automatically.',
    'The four missing points are plotted from the table', 'best fit curve passes through every point',
    # Q19
    'The wave equation gives c = f\u03bb', '\u03bb = 3.00 \u00d7 10', '12.6 \u00d7 10', '0.024 m,',
    'which is 2.4 cm, about 2 cm as stated.',
    'Microwaves (a wavelength of a few centimetres is the microwave region).',
    'The power intercepted is the flux multiplied by the area', 'P = 4.8 \u00d7 10',
    '0.27 = 1.3 \u00d7 10', '1.3 \u00d7 10', 'W',
    'Estimating from the printed photograph', '2 mm across (about 1.9 mm).',
    'Diffraction is strongest when the wavelength', 'about the same size as the gap',
    'The holes are only about 2 mm across', 'far smaller than the 2.4 cm',
    'diffracted through a very large angle', 'intensity is spread extremely thin.',
    'the dish reflects as if it were solid.',
    'The holes reduce the weight of the dish', 'quantity of metal used',
    'let rain drain through', 'lower the wind force', 'lighter supporting structure',
    # Q20
    'The width of the strip (about 1.5 mm)', 'one small division on the millimetre rule.',
    'large percentage uncertainty', 'parallax when viewing the rule',
    'The cross sectional area is A = width \u00d7 thickness', '1.5 \u00d7 10', '\u00d7 0.24',
    '3.6 \u00d7 10', 'From R = \u03c1l \u00f7 A', '\u03c1 = RA \u00f7 l.',
    '\u03c1 = 1.8 \u00d7 3.6 \u00d7 10', '0.485 = 1.34 \u00d7 10', 'so \u03c1 = 1.3 \u00d7 10', '\u03a9 m to 2 s.f.',
    '1.3 \u00d7 10',
    'The rating 1400 W at 230 V', 'P = V', 'R = V', '230', '52 900 \u00f7 1400 = 37.8 \u03a9,',
    'which is 38 \u03a9 to 2 s.f.', '38 \u03a9',
    'the ions in the metal lattice vibrate', 'greater amplitude.',
    'collide with the vibrating ions more often', 'drift velocity v of the electrons decreases.',
    'I = nqvA is smaller for the same p.d.', 'R = V \u00f7 I increases.',
    # Q21
    'The refractive index is the ratio of the two speeds', '\u03bc = c \u00f7 c',
    '\u03bc = 3.00 \u00d7 10', '1.24 \u00d7 10', '= 2.42,', 'which is about 2.4 as stated.',
    'For the glass, from n sin \u03b8 = constant at the boundary', '1.50 \u00d7 sin 28\u00b0 =',
    '1.00 \u00d7 sin \u03b8', 'so sin \u03b8', '= 1.50 \u00d7 sin 28\u00b0 = 0.704 and',
    '= 44.8\u00b0, about 45\u00b0.',
    'The ray refracts into the air, bending away from the normal',
    '(45\u00b0 is greater than the 28\u00b0 angle of incidence), as drawn.',
    'For the diamond, the critical angle follows from', 'sin c = 1 \u00f7 \u03bc = 1 \u00f7 2.42 =',
    '0.413, so c = 24.4\u00b0, about 24\u00b0.', 'The angle of incidence, 28\u00b0, is',
    'greater than c, so the light cannot leave the diamond.', 'It is totally',
    'internally reflected at 28\u00b0 to the normal, with no refracted ray, as drawn.',
    'Diamond has a much smaller critical angle (about 24\u00b0) than glass',
    '(about 42\u00b0).', 'meets a facet at angles well above the', 'a much wider range of incident',
    'angles is totally internally reflected.', 'trapped and sent back out of chosen',
    'facets towards the eye, so the diamond looks brighter (sparkles more).',
    '45\u00b0', '28\u00b0',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once, usage matches the plan ----
# (answer rows plus tail values plus the two drawn angle labels)
plan = {6: 6, 7: 1, 8: 10, 9: 13, 10: 10, 11: 3, 12: 15, 13: 14, 17: 14,
        19: 7, 20: 12, 21: 4, 22: 16, 23: 3, 24: 11, 25: 7}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 16 pages)' % sum(plan.values()))

tails = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0 and x0 > 300:
        tails.setdefault(pno, []).append((round(y, 1), t))
print('tail values:', {p + 1: v for p, v in sorted(tails.items())})
tail_join = ' '.join(t for v in tails.values() for _, t in v)
for expect in ('3.3 \u00d7 10', '3.1 \u00d7 10', '3.0 \u00d7 10', '4.5 k\u03a9',
               '1.3 \u00d7 10', '1.3 \u00d7 10', '38 \u03a9'):
    assert expect in tail_join, 'missing tail value %s' % expect
print('QA PASS')
