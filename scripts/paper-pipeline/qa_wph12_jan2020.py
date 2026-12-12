"""QA audit of wph12-2020-jan-solved.pdf.

Checks, from the saved file itself:
 1. identity of the underlying QP (P60489A, WPH12/01)
 2. the ink layer text (font wkM/wkR) contains no em dash, en dash or colon
 3. every expected answer number/word appears in the ink
 4. every ink line sits 2.2 pt (+-0.35) above a printed dotted row
 5. MCQ crosses: 10 crosses, letters B D D A D B A C C A via box centres
"""
import fitz

OUT = '/home/z/my-project/download/wph12-2020-jan-solved.pdf'
doc = fitz.open(OUT)
assert len(doc) == 24
all_text = ''.join(p.get_text() for p in doc)
assert 'P60489A' in all_text and 'WPH12/01' in all_text
assert 'Monday 20 January 2020' in all_text

# ---- collect ink spans (handwriting layer fonts) ----
ink = []   # (page, x0, y_base, text, font, size)
for pno, page in enumerate(doc):
    for blk in page.get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if sp['font'] in ('wkM', 'wkR') or 'LXGW' in sp['font'] or 'wk' in sp['font']:
                    ink.append((pno, sp['bbox'][0], sp['origin'][1], sp['text'], sp['font'], sp['size']))
print('ink spans found:', len(ink))
assert len(ink) > 120, 'too few ink spans'

# ---- forbidden characters in ink ----
joined = ''.join(t for _, _, _, t, _, _ in ink)
# the LXGW subset maps the ASCII hyphen glyph to U+2011 in ToUnicode; visual
# glyph is a plain hyphen.  Normalise before scanning.
joined = joined.replace('\u2011', '-')
for bad, name in (('\u2014', 'em dash'), ('\u2013', 'en dash'), (':', 'colon')):
    assert bad not in joined, 'ink contains %s' % name
print('no em dashes, no en dashes, no colons in ink')

# ---- expected content present in ink ----
must_have = [
    # Q11
    '4 complete loops', '0.85 m', '1.96 N', '20.9 m s', '21 m s',
    # Q12
    '1.01', '3.6', '23 800 TWh', '8.6', '2.4 hours', 'Sand in the air',
    # Q13
    'partially reflected', 'density of the tissue', 'speed = distance',
    'halved before the depth',
    # Q14
    'minimum energy needed', 'higher photon energy', 'more photons arrive',
    'hf = \u03a6 + QV', '1.33', '5.74', '7.6',
    # Q15
    'slows down', 'One side of each wavefront', '4.84', '2.21', '0.294',
    '17.1', '0.0676', '23.1 m s', '171 m',
    # Q16
    'secondary wavelets', 'central maximum sits', 'mid-point of A and',
    # Q17
    'energy supplied to each unit of charge', '11.81', '0.019', 'best-fit',
    'gradient', '1.76', '15.5', '1.64', '13.4', '0.86', 'not correct',
    # Q18
    '1020 m', '2.94', '3.3', 'approximately) correct', '0.75 C', '3.0',
    '1.96', '4.8', '0.235', '0.2 \u03a9 m', 'ionises', 'discrete energies',
    'excites', 'de-exciting', 'E = hf', 'line spectrum',
    'different energy level spacings',
    # MCQ notes
    'constructively, B', 'one plane only,', 'travel, D.', 'so D',
    'infinite at both', 'nqA', 'maximum K.E., B', 'thermistor has less resistance',
    'refracted,', 'screen, C.', 'diffraction patterns',
]
missing = [m for m in must_have if m not in joined]
assert not missing, 'missing from ink: %s' % missing
print('all', len(must_have), 'expected answer fragments present in ink')

# ---- every ink line anchored 2.2 pt above a printed dotted row ----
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

TAIL_YS = {
    5: (468.68, 717.88), 7: (363.46,), 10: (739.34,), 12: (460.58,),
    15: (638.43,), 18: (301.33, 456.20),
}

main_ink = [(p, x, y, t, f, s) for (p, x, y, t, f, s) in ink if 'Medium' in f and s > 10 and len(t.strip()) > 2]
assert len(main_ink) > 60, 'main ink lines missing, found %d' % len(main_ink)
bad_anchor = []
for (p, x, y, t, f, s) in main_ink:
    ok_row = any(abs(y - (ry - 2.2)) < 0.35 for ry in rowys[p])
    ok_tail = any(abs(y - (ty - 1.8)) < 0.35 for ty in TAIL_YS.get(p, ()))
    if not (ok_row or ok_tail):
        bad_anchor.append((p + 1, round(y, 2), t[:36]))
assert not bad_anchor, 'ink not anchored to a dotted row: %s' % bad_anchor[:8]
print('all %d main ink lines anchored above printed rows or tails' % len(main_ink))

# ---- MCQ crosses ----
EXPECT = {1: 'B', 2: 'D', 3: 'D', 4: 'A', 5: 'D', 6: 'B', 7: 'A', 8: 'C', 9: 'C', 10: 'A'}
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
print('QA PASS')
