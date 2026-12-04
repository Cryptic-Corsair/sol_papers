"""QA audit of wph02-2019-june-solved.pdf (mirrors the WPH02 2017 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2019-june-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 28
all_text = ''.join(p.get_text() for p in doc)
assert 'P51605A' in all_text and 'WPH02/01' in all_text
assert 'Friday 17 May 2019' in all_text
for bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
            'pastpaperhub', 'papersdaddy', 'savemyexams', 'bestexamhelp', 'pmt'):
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
assert len(ink) > 220, 'too few ink spans'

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
    'so the graph steepens, D.', 'show the resistor, lamp and diode',
    'Microwaves carry the mobile phone network, A.',
    'gamma rays sterilise hospital equipment',
    'zero displacement at every compression',
    'maximum displacement at a compression',
    'three complete loops', 'distance between alternate nodes',
    'differ by 90\u00b0 or 270\u00b0', 'Only A gives 270\u00b0',
    'diffraction and superposition, B.',
    'reverse biased and does not conduct', 'From I = nAve',
    'unit of h is J s', 'doorway by diffraction, A.',
    # Q11
    'wire radius is r = 2.50 \u00d7 10', '1.96 \u00d7 10',
    'R = \u03c1L \u00f7 A', '1.07 \u00d7 10', 'about 1100 \u03a9',
    'larger diameter and a correspondingly longer length',
    'percentage uncertainty in cutting and measuring a longer length',
    'larger diameter can be measured with a lower percentage uncertainty',
    # Q12
    'happens immediately (instantaneously)',
    'minimum frequency of light below which no electrons',
    'depends on the frequency, not the intensity',
    '\u03c6 = 4.3 eV', '6.88 \u00d7 10', 'f = c \u00f7 \u03bb',
    '= 2.50 \u00d7 10', 'hf = 6.63 \u00d7 10', 'Hz = 1.66 \u00d7 10',
    'the maximum kinetic energy is hf \u2212 \u03c6',
    '= 9.70 \u00d7 10', '= 2.13 \u00d7 10', 'so v = 1.46 \u00d7 10',
    '1.5 \u00d7 10',
    # Q13
    'P = 800 W m', '= 1216 W', 'P = IV = 29 V \u00d7 7.3 A = 212 W',
    '212 W \u00f7 1216 W = 0.174', '0.17, that is 17%',
    'energy supplied to each unit of charge', 'whole circuit',
    '55 V \u2212 29 V = 26 V', 'r = 26 \u00f7 7.3 = 3.56 \u03a9, about 3.6 \u03a9',
    # Q14
    'superpose (interfere) with each other',
    'zero or a whole number of', 'constructive interference takes place',
    'half a wavelength, or 1.5, 2.5 etc times \u03bb',
    '180\u00b0 (\u03c0) out of phase', 'destructive interference takes place',
    'path difference changes', 'never goes completely silent',
    'frequencies are not identical and do not stay constant',
    'phase difference between the two waves keeps changing',
    'coherent and the loudness rises and falls',
    # Q15
    'certain fixed (discrete) energy levels',
    'gains energy (in a collision or by absorbing a photon)',
    'drops back down between levels and emits a photon', '(E = hf)',
    'Only certain energy differences exist', 'sharp lines of the atomic spectrum',
    'Doppler effect', 'moving relative to the observer',
    'top of the line is moving away', 'bottom moves towards the observer',
    # Q16
    'shape, size and orientation', 'nature of the surface',
    'absorb more light', 'distance of the object from the car',
    'rain, fog', 's = vt = 3.0 \u00d7 10', 's = 1.5 m',
    '2.0 m in total', 'less than the 2.0 m round trip',
    'the object can be', 'much more slowly', 'moved a significant distance',
    'map would not show the current position',
    # Q17
    'higher refractive index towards a medium',
    'lower refractive index, so it speeds up',
    'greater than, or equal to, the critical angle',
    'angle of incidence of 45\u00b0',
    '42\u00b0, and 45\u00b0 is greater than 42\u00b0',
    'totally internally reflected', 'second surface',
    'turned through 90\u00b0', 'surface (r = 90\u00b0)',
    'sin c \u00f7 sin 90\u00b0 = 2.0 \u00d7 10', '= 0.870',
    '(0.870) = 60.4\u00b0', '60\u00b0 to 2 s.f.',
    'liquid surrounds the prism', 'does not reach the receiver',
    'sound an alarm or signal the owner', 'stop water entering',
    # Q18
    'filament lattice vibrate with', 'greater amplitude',
    'collide with the vibrating ions more frequently',
    'velocity of the electrons decreases',
    'current through the lamp is reduced', 'From R = V \u00f7 I',
    'resistance is constant, so from V = IR',
    'directly proportional to the current',
    'same current flows through both',
    'graph shows 4.9 V across the 5.1 \u03a9',
    '4.9 \u00f7 5.1 = 0.96 A', '9.0 \u2212 4.9 = 4.1 V',
    '4.1 \u00f7 0.96 = 4.27 \u03a9, about 4.3 \u03a9',
    '\u00f7 5.1 = 4.7 W', 'becoming almost constant',
    'from about 120 ms onwards', 'lamp resistance is constant',
    'constant by 180 ms', 'far too quickly for a person to',
    'very short, regular time intervals',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing expected ink content: %s' % missing
print('all expected answer phrases present (%d checks)' % len(must_have))

# ---- every dotted row written at most once ----
plan = {7: 8, 8: 11, 9: 6, 10: 6, 11: 12, 12: 4, 13: 7, 14: 4, 16: 15,
        17: 8, 18: 8, 20: 7, 21: 9, 22: 11}
rows = {}
for pno, x0, y, t, f, size in ink:
    if size > 11.0:
        rows.setdefault(pno, set()).add(round(y, 1))
got = {p: len(v) for p, v in rows.items()}
assert got == plan, 'row usage mismatch, planned %s got %s' % (plan, got)
print('row usage matches plan exactly (%d ink lines on 14 pages)' % sum(plan.values()))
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
assert blocks == {1: 2, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1}, 'expected ten note blocks'
doc.close()
print('QA PASS')
