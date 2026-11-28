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
    '0.24 m s', '0.012 m', 'about 1 cm', 'which is diffraction', 'much wider than the wavelength',
    'little spreading', 'more pronounced', 'almost semicircularly', 'most of the energy is reflected',
    # Q12
    'shortest wavelength', 'highest frequency', 'E = hf', 'only a single photon',
    'minimum energy is needed', 'fall back and emit light', 'build up gradually',
    'whatever its frequency', 'support the photon model',
    # Q13
    'Doppler effect', 'moving towards him', 'shorter wavelength', 'v = f\u03bb',
    'higher than the emitted frequency', 'moving away', 'frequency heard',
    # Q14
    '2.5 divisions', 'T = 2.5 \u00d7 10', '40 000 Hz', 'in phase (the sources are coherent)',
    'path difference', 'superpose (interfere)', '(n\u03bb) the waves arrive in',
    'large amplitude of trace 2', '(n + \u00bd)\u03bb', 'in antiphase',
    'zero amplitude of', 'switching between constructive',
    # Q15
    '610 mA', '5.7 \u03a9', 'infinite, or very high', 'about 2.25 V', 'falls rapidly',
    'V = 2.3 V', 'W = QV', '3.68', 'E = hf, so h = W \u00f7 f', '6.46', 'within about 3%',
    'judged by eye',
    # Q16
    'not enough for inverse', '1/R against T', 'straight line through the origin',
    'R \u00d7 T would have to be constant', 'gain energy and',
    'charge carriers per unit volume', 'I = nAqv', 'resistance falls',
    'resistances.  So 5.2', 'R(total) = 7.34', 'R(T) = 7.34 k\u03a9 \u2212 5.2 k\u03a9 = 2.1 k\u03a9',
    'about 41 \u00b0C', 'does not heat the thermistor', 'warmer than the water temperature',
    # Q17
    'current it draws is negligible', 'lost volts across the internal resistance',
    '\u03b5 = V + Ir', '2.04 V = 1.60 V', '35.5 \u03a9', 'flux \u00d7 area', '0.432 W',
    'I \u00d7 V = 12.4', '1.98', 'useful output \u00f7 total input', '0.046',
    'about 4.6%', '1080 C, which is indeed nearly 1100 C', 'does not store charge',
    'flows round the circuit', 'stores is energy', '1300 J',
    # Q18
    'one single plane only', 'contains the direction', 'light travels',
    'at 90\u00b0 to the plane of', 'all of the light is absorbed', '55\u00b0 plus any',
    'multiple of 180\u00b0', 'rotation of 235\u00b0', 'hard to judge',
    'light just disappears', 'more precise reading', 'discrete energy levels',
    'lifts electrons up to higher levels', 'fall back down to lower levels',
    'difference between the two levels', 'E = hf, so each transition',
    'only certain', '589.0 nm and 589.6 nm', 'monochromatic source',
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
    ok_row = any(abs(y - (ry - 2.2)) < 0.35 for ry in rowys[p])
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
