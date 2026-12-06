"""QA audit of wph02-2016-june-solved.pdf (mirrors the Jan 2020 QA)."""
import fitz

OUT = '/home/z/my-project/download/wph02-2016-june-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 24
all_text = ''.join(p.get_text() for p in doc)
assert 'P46651A' in all_text and 'WPH02/01' in all_text
assert 'Thursday 9 June 2016' in all_text
assert 'dynamicpapers' not in all_text.lower()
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
assert len(ink) > 120, 'too few ink spans'

joined = ''.join(t for _, _, _, t, _, _ in ink)
joined = joined.replace('\u2011', '-')
for bad, name in (('\u2014', 'em dash'), ('\u2013', 'en dash'), (':', 'colon')):
    assert bad not in joined, 'ink contains %s' % name
print('no em dashes, no en dashes, no colons in ink')

# ---- expected content present in ink ----
must_have = [
    # MCQ notes
    'derived units, B.', 'the four listed, D.', 'direction of travel of',
    'meet in antiphase,', '4L, D.', 'total internal', 'transmitted, C.',
    'emission increases', 'only \u03bb and v', 'change, B.',
    '4 times larger, D.', 'in series with the cell, B.',
    # Q11
    '0.012 m, which is 1.2 cm.', 'indeed about 1 cm',
    'Diffraction occurs as the waves pass through the gap',
    'At 7 cm the gap is much wider than the wavelength.',
    'So the wave passes through with little diffraction.',
    'As the gap narrows the diffraction becomes more significant.',
    'The diffraction is a maximum when the gap size equals the wavelength.',
    'greater than the gap size, diffraction occurs at a lower intensity',
    # Q12
    'Photon model', 'Wave model',
    'A photon description would score a maximum of 4 marks.',
    'A wave description would score a maximum of 2 marks.',
    'excited to a higher energy level', 'falls back down, light is emitted',
    'lowest wavelength of the three lasers', 'highest frequency',
    'photons have the highest energy (E = hf)',
    'single photon for a single electron',
    'minimum amount of energy that must be absorbed',
    'Only the violet photons have sufficient energy for the effect.',
    'With waves the energy would build up over time.',
    'any frequency, wavelength or colour',
    # Q13
    'The motion of the source produces the Doppler effect.',
    'This causes a change in the frequency heard.',
    'moving towards the observer, so the frequency is increased',
    'moving away from the observer, so the frequency is decreased',
    'wavefronts get closer before X and further apart after X',
    'Since v = f\u03bb, the decrease in wavelength before X causes the increase in frequency',
    'frequency observed is the frequency of the sound emitted',
    # Q14
    '2.5 divisions', 'T = 2.5 \u00d7 10', '40 000 Hz',
    'in phase (the emitters are coherent sources)',
    'path difference between the waves arriving from each source',
    'superpose, so interference takes place',
    'path difference is n\u03bb, the waves are in phase.',
    '(n + \u00bd)\u03bb, the waves are in antiphase.',
    'Constructive interference occurs when the waves are in phase.',
    'Destructive interference occurs when the waves are in antiphase.',
    'maximum amplitude of trace 2', 'almost zero amplitude of trace 3',
    'path difference keeps changing between these values',
    'trace keeps changing from trace 2 to trace 3',
    # Q15
    '610 mA', '5.7 \u03a9', 'zero current, so the resistance of the LED is infinite',
    'Once current flows the resistance decreases rapidly.',
    'V = 2.3 V', 'W = QV', '3.68',
    'energy equal to the gap between the conduction band and the valence band',
    'E = hf with f = 5.7', '6.46', 'about 2.6% lower', 'close to the accepted value',
    # Q16
    'resistance decreases with increasing temperature',
    '1/resistance against temperature', 'straight line through the origin',
    'atoms (ions) of the thermistor vibrate more', 'charge carriers) become free',
    'I = nAqv this allows a greater current', 'Since I increases and R = V/I, R decreases',
    'resistances are in the ratio of the p.d.s', 'R(total) = 7.34',
    'R(T) = 7.34 k\u03a9 \u2212 5.2 k\u03a9 = 2.1 k\u03a9', 'temperature of 41 \u00b0C',
    'very small current, so it will not have a heating effect',
    'A separate ammeter and voltmeter would pass a larger current',
    'Its temperature could then be higher than the recorded temperature of the water.',
    # Q17
    'current it draws is zero (negligible)', 'lost volts (Ir) are very low (zero)',
    'terminal p.d. equals the e.m.f.', '\u03b5 = V + Ir with Ir = 0, \u03b5 = V',
    'sum of the p.d.s round the circuit', '2.04 V = 1.60 V', '35.5 \u03a9',
    'intensity \u00d7 area', '0.432 W', 'I \u00d7 V = 12.4', '1.98',
    'useful output \u00f7 input', '0.046',
    '(60 \u00d7 60 s) = 1080 C.',
    'calculation is correct, but the statement is not', 'does not store charge',
    'charge that flows round the circuit', 'stores is energy',
    'What the battery stores is energy.',
    'W = QV = 1080 C', 'which is about 1300 J',
    # Q18
    'oscillations in a single plane.', 'That plane is the plane of polarisation',
    'includes the direction of propagation', 'at 90\u00b0 to the polariser',
    'light is absorbed by the analyser',
    'an additional 180\u00b0 leaves the plane the same again',
    'again at 90\u00b0 to the plane, so the light is again absorbed',
    'possible angle of rotation is 235\u00b0',
    'nearly maximum and maximum intensity is small',
    'easier to judge when no light is seen', 'greater (percentage) uncertainty',
    'discrete (specific) energy levels', 'excited and move to higher energy levels',
    'fall (rapidly) to lower levels',
    'photons with energy equal to the difference in levels',
    'photon energy is hf (or hc \u00f7 \u03bb)',
    'Only specific energy changes are possible, so only specific wavelengths are emitted',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing from ink: %s' % missing
print('all', len(must_have), 'expected answer fragments present in ink')

# ---- anchoring: main ink lines sit above printed dotted rows ----
def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8

rowys = {}
for pno, page in enumerate(doc):
    ys = set()
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    ys.add(round(sp['origin'][1], 2))
    rowys[pno] = ys

TAIL_YS = {9: (532.53,), 11: (751.36,), 14: (778.84,), 17: (371.85, 687.19), 20: (348.05,)}
main_ink = [(p, x, y, t, f, s) for (p, x, y, t, f, s) in ink if 'Medium' in f and s > 10 and len(t.strip()) > 2]
assert len(main_ink) > 70, 'main ink lines missing, found %d' % len(main_ink)
bad_anchor = []
for (p, x, y, t, f, s) in main_ink:
    ok_row = any(abs(y - (ry - 2.2)) < 0.35 or abs(y - (ry - 5.0)) < 0.35
                 for ry in rowys[p])
    ok_tail = any(abs(y - (ty - 1.8)) < 0.35 for ty in TAIL_YS.get(p, ()))
    if not (ok_row or ok_tail):
        bad_anchor.append((p + 1, round(y, 2), t[:36]))
assert not bad_anchor, 'ink not anchored to a dotted row: %s' % bad_anchor[:8]
print('all %d main ink lines anchored above printed rows or tails' % len(main_ink))

# ---- right boundary ----
over = []
for pno in range(len(doc)):
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if sp['font'] in ('wkM', 'wkR') or 'LXGW' in sp['font'] or 'wk' in sp['font']:
                    if sp['bbox'][2] > 551.8:
                        over.append((pno + 1, round(sp['bbox'][2], 1), sp['text'][:30]))
assert not over, 'right-edge overflows: %s' % over[:5]
print('no right-edge overflows')

# ---- MCQ crosses ----
EXPECT_LET = 'BDBCDCABDB'
INKC = (0.078, 0.161, 0.522)
cross_count = 0
for pno in (1, 2, 3, 4):
    page = doc[pno]
    for dr in page.get_drawings():
        c = dr.get('color')
        if c and all(abs(a - b) < 0.01 for a, b in zip(c, INKC)):
            r = dr['rect']
            if 4.5 <= r.width <= 6.0 and 4.5 <= r.height <= 6.0:
                cross_count += 1
assert cross_count == 20, 'expected 20 cross strokes (10 crosses), found %d' % cross_count
print('10 MCQ crosses present (20 strokes)')

# crosses at the MS letters' boxes: re-derive by position
BOX_POS = {
    1: (1, 60.5, [194.4, 218.4, 242.4, 266.4]), 2: (1, 60.5, [350.4, 374.4, 398.4, 422.4]),
    3: (1, 60.5, [506.4, 530.4, 554.4, 578.4]), 4: (2, 64.9, [230.4, 254.4, 278.4, 302.4]),
    5: (2, 64.9, [422.5, 446.5, 470.5, 494.5]), 6: (3, 60.5, [266.4, 290.4, 314.4, 338.4]),
    7: (3, 60.5, [458.4, 482.4, 506.4, 530.4]), 8: (3, 60.5, [638.4, 662.4, 686.4, 710.4]),
    9: (4, 64.9, [314.4, 338.4, 362.5, 386.5]), 10: (4, 64.9, [638.5, 662.5, 686.5, 710.5]),
}
for q, (pno, bx, tops) in BOX_POS.items():
    want = 'ABCD'.index(EXPECT_LET[q - 1])
    cy = tops[want] + 4.4
    cx = bx + 4.4
    hit = 0
    for dr in doc[pno].get_drawings():
        c = dr.get('color')
        if not (c and all(abs(a - b) < 0.01 for a, b in zip(c, INKC))):
            continue
        for it in dr['items']:
            if it[0] == 'l':
                for pt in (it[1], it[2]):
                    if abs(pt.x - (cx - 2.6)) < 0.3 and abs(pt.y - (cy - 2.6)) < 0.3:
                        hit += 1
                    if abs(pt.x - (cx + 2.6)) < 0.3 and abs(pt.y - (cy + 2.6)) < 0.3:
                        hit += 1
    assert hit >= 2, 'cross for Q%d not found at the MS letter box' % q
print('MCQ double lock passed (letters %s)' % EXPECT_LET)
print('QA PASS')
