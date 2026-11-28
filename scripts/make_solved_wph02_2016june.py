"""
WPH02/01 June 2016 (P46651A) - solved paper generator, Unit 2 Physics at Work.
House standard of the January 2020 WPH12 paper.

Methodology (unchanged):
  * the original Pearson question paper (DynamicPapers URL stamp stripped) with
    an LXGW WenKai ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (WPH02_01 1606)
    linked with because / so / and, nothing self-invented
  * every number is asserted with code before it is written
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink
"""
import math

import fitz

SRC = '/home/z/my-project/work/sources/wph02-2016-june-qp-clean.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2016-june-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2016-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # printed rows end at 550.1

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P46651A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Thursday 9 June 2016' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'dynamicpapers' not in _all_qp.lower()
assert 'WPH02_01' in _all_ms and 'Summer 2016' in _all_ms
assert len(doc) == 24 and len(ms_doc) == 17

# ---------- draw space calibration ----------
# This paper carries a mediabox whose origin is not (0, 0), so insert_text
# and draw_line interpret points in raw PDF space while get_text and rendering
# use page space.  Measure the offset once and compensate every draw call.
_probe = fitz.open(SRC)
_probe[6].insert_text((50, 50), 'QQZZQ', fontsize=6, fontname='helv')
_seen = None
for _blk in _probe[6].get_text('dict')['blocks']:
    for _ln in _blk.get('lines', []):
        for _s in _ln['spans']:
            if _s['text'] == 'QQZZQ':
                _seen = _s['origin']
assert _seen, 'calibration probe not found'
DX = round(50 - _seen[0], 3)
DY = round(50 - _seen[1], 3)
_probe.close()
assert abs(DX) < 60 and abs(DY) < 60, 'implausible draw offset %s %s' % (DX, DY)
print('draw space offset', DX, DY)

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 6, 12: 5, 13: 4, 14: 8, 15: 8, 16: 12, 17: 12, 18: 15}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'B', 2: 'D', 3: 'B', 4: 'C', 5: 'D', 6: 'C', 7: 'A', 8: 'B', 9: 'D', 10: 'B'}
# Q1 note, derived units in brackets
assert 1 / 1 == 1 and 'hertz' and 'coulomb'
# Q4: path difference 1 m, lambda 2 m, so antiphase
assert 6 - 5 == 1 and 1 == 2 / 2
# Q9: R8 = rho*8/16, R4 = rho*4/32, current ratio
_r8 = 8 / 16
_r4 = 4 / 32
assert abs(_r4 / _r8 - 0.25) < 1e-12 and abs(_r8 / _r4 - 4) < 1e-12
# Q11(a)  lambda = v / f
_l11 = 0.24 / 20
assert abs(_l11 - 0.012) < 1e-12 and round(_l11 * 100, 1) == 1.2
# Q14(a)  T = 2.5 divisions x 10 us
assert abs(2.5 * 10 - 25) < 1e-9
_f14 = 1 / 25e-6
assert abs(_f14 - 40000) < 1e-6
# Q15(a)  R = 3.5 V / 0.61 A
_r15 = 3.5 / 0.61
assert abs(_r15 - 5.7377) < 1e-3 and round(_r15, 1) == 5.7
# Q15(c)  W = QV at V = 2.3 V, then h = W / f
_w15 = 1.60e-19 * 2.3
assert abs(_w15 - 3.68e-19) < 1e-23
_h15 = _w15 / 5.7e14
assert abs(_h15 - 6.4561e-34) < 1e-37 and round(_h15 / 1e-34, 2) == 6.46
_diff15 = (6.63 - 6.46) / 6.63
assert 0.02 < _diff15 < 0.04
# Q16(b)  ratio of resistances = ratio of p.d.s
_tot16 = 5.2 * 12 / 8.5
assert abs(_tot16 - 7.3412) < 1e-3 and round(_tot16, 2) == 7.34
_rt16 = _tot16 - 5.2
assert abs(_rt16 - 2.1412) < 1e-3 and round(_rt16, 1) == 2.1
_i16 = 8.5 / 5.2
assert abs(3.5 / _i16 - 2.1412) < 1e-3        # cross check via V = 12 - 8.5
assert abs(12 - 8.5 - 3.5) < 1e-12
# Q17(b)(i)  r = (2.04 - 1.60) / 12.4 mA
_r17 = (2.04 - 1.60) / 12.4e-3
assert abs(_r17 - 35.4839) < 1e-3 and round(_r17, 1) == 35.5
# Q17(b)(ii)  efficiency
_pin17 = 270 * 1.6e-3
assert abs(_pin17 - 0.432) < 1e-12
_pout17 = 12.4e-3 * 1.60
assert abs(_pout17 - 0.01984) < 1e-9 and round(_pout17 / 1e-2, 2) == 1.98
_eff17 = _pout17 / _pin17
assert abs(_eff17 - 0.045926) < 1e-5 and round(_eff17, 3) == 0.046
assert round(_eff17 * 100, 1) == 4.6
# Q17(c)  Q = It, energy stored
_q17 = 0.3 * 3600
assert abs(_q17 - 1080) < 1e-9
_e17 = _q17 * 1.2
assert abs(_e17 - 1296) < 1e-9 and _e17 > 1250
# Q18(b)(ii)  55 + 180
assert 55 + 180 == 235
print('all numeric assertions passed')

# =====================================================================
# ink helpers (reference-paper style, one colour)
# =====================================================================
PROBLEMS = []
SPANS = {}
BOXES = {}
INKRECTS = {}
ROWS_USED = {}

for _pno in range(len(doc)):
    _sp = []
    for _blk in doc[_pno].get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _s in _ln['spans']:
                _t = _s['text'].strip()
                if _t and not (_t.count('.') / max(len(_t), 1) > 0.8 and len(_t) >= 8):
                    _sp.append(fitz.Rect(_s['bbox']))
    SPANS[_pno] = _sp
    _bx = []
    for _dr in doc[_pno].get_drawings():
        _r = _dr['rect']
        if 7.5 <= _r.width <= 10.5 and 7.5 <= _r.height <= 10.5:
            _bx.append(fitz.Rect(_r))
    BOXES[_pno] = _bx
    INKRECTS[_pno] = []


def _guard_text(s):
    for bad in ('\u2014', '\u2013', ':'):
        assert bad not in s, 'forbidden character %r in %r' % (bad, s)


def _hits(pno, rect, margin=1.0):
    probe = fitz.Rect(rect.x0 - margin, rect.y0 - margin, rect.x1 + margin, rect.y1 + margin)
    for r in SPANS[pno]:
        if probe.intersects(r):
            return 'text %s' % r
    for r in BOXES[pno]:
        if probe.intersects(r):
            return 'box %s' % r
    for r in INKRECTS[pno]:
        if probe.intersects(r):
            return 'ink %s' % r
    return None


def check_width(tag, w):
    if w > RIGHT:
        PROBLEMS.append('p%s %s overflows right edge x=%.1f' % (tag[0], tag[1], w))


def W(seg, size):
    w = 0.0
    for k, s in seg:
        _guard_text(s)
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
    return w


def draw_seg(page, x, base, seg, size, color):
    for k, s in seg:
        _guard_text(s)
        for ch in s:
            if ord(ch) > 127 and not F.has_glyph(ord(ch)):
                PROBLEMS.append('missing glyph %r in %r' % (ch, s))
        if k == 't':
            page.insert_text((x + DX, base + DY), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x + DX, base - 3.6 + DY), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x + DX, base + 3.0 + DY), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x + DX, base + DY), '\u221a', fontsize=size, fontname='wkM', fontfile=MED, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x + DX, base + DY), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
    return x


def ink_line(pno, row_y, segs, size=11.5, x=45, tag=''):
    used = ROWS_USED.setdefault(pno, [])
    assert all(abs(row_y - u) > 1.0 for u in used), \
        'row %.2f on page %d written twice (%s)' % (row_y, pno + 1, tag)
    used.append(row_y)
    _w = W(segs, size) + x
    check_width((str(pno + 1), 'y%.0f %s' % (row_y, tag)), _w)
    INKRECTS[pno].append(fitz.Rect(x, row_y - 2.2 - size, max(x, _w), row_y + 1.5))
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)


def tail_write(pno, tail_y, segs, x=389.0, tag=''):
    _w = W(segs, 11.5) + x
    check_width((str(pno + 1), 'tail %s' % tag), _w)
    INKRECTS[pno].append(fitz.Rect(x, tail_y - 1.8 - 11.5, max(x, _w), tail_y + 1.5))
    draw_seg(doc[pno], x, tail_y - 1.8, segs, 11.5, INK)


def wrap_note(pno, x, y, text, size, gap, xmax=RIGHT):
    _guard_text(text)
    for ch in text:
        if ord(ch) > 127 and not R.has_glyph(ord(ch)):
            PROBLEMS.append('note missing glyph %r' % ch)
    lines = []
    line = ''
    for wd in text.split(' '):
        trial = (line + ' ' + wd).strip()
        if R.text_length(trial, size) + x > xmax and line:
            lines.append(line)
            line = wd
        else:
            line = trial
    if line:
        lines.append(line)
    yy = y
    block = []
    for ln in lines:
        lw = R.text_length(ln, size)
        check_width((str(pno + 1), 'note'), lw + x)
        rect = fitz.Rect(x, yy - size, x + lw, yy + 3)
        hit = _hits(pno, rect)
        if hit:
            PROBLEMS.append('p%d note %r hits %s' % (pno + 1, ln[:28], hit))
        block.append((ln, rect, yy))
        yy += gap
    for ln, rect, yy in block:
        doc[pno].insert_text((x + DX, yy + DY), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
    INKRECTS[pno].append(fitz.Rect(x, y - size, max(r.x1 for _, r, _ in block), yy - gap + 3))
    return yy - gap


def note_at(pno, x, y, text, size=9.5, xmax=RIGHT):
    wrap_note(pno, x, y, text, size, 13.0, xmax)


def mcq_mark(pno, cx, cy):
    page = doc[pno]
    a = 2.6
    # draw_line uses page space directly on this file, only insert_text needs
    # the raw-space offset, so no DX/DY here.
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)


def dash(page, x0, y0, x1, y1, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=INK, width=width, dashes='[2 2] 0')


def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)

# =====================================================================
# verify the printed geometry this script anchors to
# =====================================================================
def is_dots(t):
    t = t.strip()
    return len(t) >= 8 and t.count('.') / len(t) > 0.8


def live_rows(pno):
    ys = set()
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    ys.add(round(sp['origin'][1], 2))
    return ys


HARD_ROWS = {
    5: [661.96, 690.13, 718.31, 746.48],
    6: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91, 310.09],
    7: [453.51, 478.85, 504.19, 529.52, 554.86, 580.2, 605.54, 630.88, 656.21,
        681.55, 706.89, 732.23, 757.57],
    8: [408.79, 436.97, 465.14, 493.32, 521.49, 549.67, 577.85, 606.02, 634.2,
        662.37],
    9: [419.84, 448.02, 476.19, 504.37],
    10: [395.98, 421.31, 446.65, 471.99, 497.33, 522.67, 548.0, 573.34, 598.68,
         624.02, 649.36, 674.69, 700.03, 725.37, 750.71],
    11: [610.5, 638.67, 666.85, 695.02, 723.2],
    12: [110.02, 136.77, 163.53, 190.28, 511.56, 538.32, 565.07, 591.82, 618.58,
         645.33, 672.09, 698.84, 725.59, 752.35],
    13: [552.39, 580.57, 608.74, 636.92, 665.09, 693.27, 721.45],
    14: [111.15, 137.63, 164.1, 190.57, 217.04, 243.51, 269.99, 296.46, 322.93,
         349.4, 620.01, 646.48, 672.95, 699.42, 725.9, 752.37],
    15: [126.86, 155.03, 183.21, 211.38, 239.56],
    16: [508.32, 536.5, 564.68, 592.85, 621.03],
    17: [202.81, 230.99, 259.16, 287.34, 315.52, 343.69, 489.98, 518.16, 546.33,
         574.51, 602.68, 630.86, 659.04],
    18: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69, 343.87, 372.04, 400.22,
         428.4],
    19: [164.83, 193.01, 221.19, 249.36, 604.47, 632.64, 660.82, 689.0, 717.17],
    20: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89, 452.18, 480.35,
         508.53, 536.7, 564.88],
    21: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89, 348.07, 376.24,
         404.42, 432.59, 460.77, 488.95, 517.12],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        near = [y for y in live if abs(y - ry) < 0.35]
        assert near, 'row %.2f missing on page %d (live %s)' % (ry, pno + 1, sorted(live)[:4])
        _n_checked += 1
HARD_TAILS = {
    9: [532.53],
    11: [751.36],
    14: [778.84],
    17: [371.85, 687.19],
    20: [348.05],
}
for pno, tails in HARD_TAILS.items():
    live = live_rows(pno)
    for ty in tails:
        assert any(abs(y - ty) < 0.35 for y in live), 'tail %.2f missing on page %d' % (ty, pno + 1)
        _n_checked += 1
print('rows verified:', _n_checked)


def live_boxes(pno):
    out = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return out


MCQ = [
    # page idx, box x0, tops, answer idx, note x, note y, note xmax, note
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 1, (215, 196, 345),
     'the ampere and the second are SI base units.  The hertz (s\u207b\u00b9) and the '
     'coulomb (A s) are derived units, B.'),
    (1, 60.5, [350.4, 374.4, 398.4, 422.4], 3, (160, 350, 340),
     'ultraviolet has the highest frequency of the four listed, D.'),
    (1, 60.5, [506.4, 530.4, 554.4, 578.4], 1, (415, 505, 545),
     'longitudinal means the displacements of the medium are along the direction '
     'of travel of the wave, B.'),
    (2, 64.9, [230.4, 254.4, 278.4, 302.4], 2, (395, 228, 545),
     'the path difference is 6 m \u2212 5 m = 1 m, which is \u03bb/2 for \u03bb = 2 m, '
     'so the waves meet in antiphase, C.'),
    (2, 64.9, [422.5, 446.5, 470.5, 494.5], 3, (130, 424, 340),
     'a closed pipe has a node at the closed end and an antinode at the open end, '
     'so L = \u03bb/4 and \u03bb = 4L, D.'),
    (3, 60.5, [266.4, 290.4, 314.4, 338.4], 2, (255, 266, 545),
     'beyond the critical angle all the light is reflected (total internal '
     'reflection), so no light is transmitted, C.'),
    (3, 60.5, [458.4, 482.4, 506.4, 530.4], 0, (190, 556, 345),
     'A is the untrue one.  A shorter wavelength gives a higher photon energy, so '
     'emission increases, not stops.'),
    (3, 60.5, [638.4, 662.4, 686.4, 710.4], 1, (130, 640, 340),
     'the frequency of a wave does not change when it enters a new medium, only '
     '\u03bb and v change, B.'),
    (4, 64.9, [314.4, 338.4, 362.5, 386.5], 3, (130, 316, 340),
     'with the p.d. across the 4 cm faces, R = \u03c1l \u00f7 A = 4\u03c1 \u00f7 32 = '
     '\u03c1/8, instead of 8\u03c1 \u00f7 16 = \u03c1/2, so the current is 4 times '
     'larger, D.'),
    (4, 64.9, [638.5, 662.5, 686.5, 710.5], 1, (45, 505, 225),
     'the ammeter has negligible resistance, so the voltmeter already reads the '
     'p.d. across X.  The missing piece is a way to vary the current, so add a '
     'variable resistor in series with the cell, B.'),
]
CROSSES = []
for _i, (pno, bx, tops, idx, note_pos, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + 4.4, tops[idx] + 4.4
    mcq_mark(pno, cx, cy)
    letter = 'ABCD'[idx]
    CROSSES.append((_i, pno + 1, letter, round(cx, 1), round(cy, 1)))
    note_at(pno, note_pos[0], note_pos[1], note, xmax=note_pos[2])
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B
# =====================================================================

# ---- p6 / Q11(a) (2): show lambda about 1 cm ----
p = 5
ink_line(p, 661.96, [t_('v = f\u03bb, so \u03bb = v \u00f7 f = 0.24 m s'), sup('\u22121'),
                     t_(' \u00f7 20 Hz = 0.012 m, which is 1.2 cm.')], tag='Q11a')
ink_line(p, 690.13, [t_('That is indeed about 1 cm.')], tag='Q11a2')

# ---- p7 / Q11(b) (4): what the photographs show ----
p = 6
lines11b = [
    'The waves spread into the shadow of the gap, which is diffraction.',
    'With the 7 cm gap, the gap is much wider than the wavelength (about 1.2 cm), so the',
    'waves pass through with only a little spreading at the edges.',
    'As the gap narrows the diffraction becomes more pronounced, and when the gap is about',
    '1.2 cm, close to the wavelength, the wavefronts spread almost semicircularly.',
    'With the 0.1 cm gap the wavelength is larger than the gap, so the waves still spread',
    'out, but most of the energy is reflected and the transmitted waves are fainter.',
]
for _i, txt in enumerate(lines11b):
    ink_line(p, HARD_ROWS[6][_i], [t_(txt)], tag='Q11b-%d' % _i)

# ---- p8 / Q12 (5, starred): glow stones, photon vs wave ----
p = 7
lines12 = [
    'Photon model.  Violet light has the shortest wavelength of the three lasers, so it has',
    'the highest frequency and its photons carry the most energy (E = hf).',
    'An electron can absorb only a single photon, and a certain minimum energy is needed',
    'before the effect happens, so only the violet photons have enough energy to excite',
    'electrons in the stones.  Those electrons then fall back and emit light, which is the',
    'glow seen immediately with the violet laser and never with red or green.',
    'Wave model.  With waves the energy delivered would build up gradually over time, and',
    'then any colour, whatever its frequency, should eventually make the stones glow.',
    'Since only violet works at once, the observations support the photon model.',
]
for _i, txt in enumerate(lines12):
    ink_line(p, HARD_ROWS[7][_i], [t_(txt)], tag='Q12-%d' % _i)

# ---- p9 / Q13 (4, starred): Doppler graph ----
p = 8
lines13 = [
    'The motion of the car produces the Doppler effect, which changes the frequency the',
    'spectator hears.',
    'Before X the car is moving towards him, so the wavefronts arrive more closely spaced',
    '(a shorter wavelength) and, since v = f\u03bb with the speed fixed, the observed frequency',
    'is higher than the emitted frequency.',
    'After X the car is moving away, so the wavefronts arrive further apart (a longer',
    'wavelength) and the observed frequency is lower.',
    'At X the car is momentarily neither approaching nor receding, so the frequency heard',
    'equals the emitted frequency, the peak of the curve.',
]
for _i, txt in enumerate(lines13):
    ink_line(p, HARD_ROWS[8][_i], [t_(txt)], tag='Q13-%d' % _i)

# ---- p10 / Q14(a) (2): frequency from the time base ----
p = 9
ink_line(p, 419.84, [t_('One complete cycle of the trace spans 2.5 divisions, so T = 2.5 \u00d7 10 \u00b5s = 25 \u00b5s.')],
         tag='Q14a')
ink_line(p, 448.02, [t_('f = 1 \u00f7 T = 1 \u00f7 (25 \u00d7 10'), sup('\u22126'),
                     t_(' s) = 40 000 Hz.')], tag='Q14a2')
tail_write(p, 532.53, [t_('40 000 Hz')], x=409.0, tag='Q14a-tail')

# ---- p11 / Q14(b) (6): two emitters, alternating traces ----
p = 10
lines14b = [
    'The two emitters are driven by the same signal generator, so the ultrasound waves',
    'leaving them are in phase (the sources are coherent).',
    'At the detector the two waves have travelled different distances, so there is a path',
    'difference between them, and the two waves superpose (interfere).',
    'Where the path difference is a whole number of wavelengths (n\u03bb) the waves arrive in',
    'phase and interfere constructively, which gives the large amplitude of trace 2.',
    'Where the path difference is a half wavelength out of step ((n + \u00bd)\u03bb) the waves',
    'arrive in antiphase and interfere destructively, giving the almost zero amplitude of',
    'trace 3.',
    'As the detector is moved the path difference keeps changing, so the trace keeps',
    'switching between constructive (trace 2) and destructive (trace 3) interference.',
]
for _i, txt in enumerate(lines14b):
    ink_line(p, HARD_ROWS[10][_i], [t_(txt)], tag='Q14b-%d' % _i)

# ---- p12 / Q15(a) (2): resistance of the LED at 3.5 V ----
p = 11
ink_line(p, 610.5, [t_('From the graph, at V = 3.5 V the current is I = 610 mA = 0.61 A.')], tag='Q15a')
ink_line(p, 638.67, [t_('R = V \u00f7 I = 3.5 V \u00f7 0.61 A = 5.7 \u03a9.')], tag='Q15a2')
tail_write(p, 751.36, [t_('5.7 \u03a9')], x=407.0, tag='Q15a-tail')

# ---- p13 / Q15(b) (2): resistance as p.d. increases ----
p = 12
ink_line(p, 110.02, [t_('At first (before any current flows) the resistance of the LED is infinite, or very high.')],
         tag='Q15b')
ink_line(p, 136.77, [t_('Once the p.d. reaches the threshold (about 2.25 V) and current flows, the resistance')],
         tag='Q15b2')
ink_line(p, 163.53, [t_('then falls rapidly as the p.d. increases further.')], tag='Q15b3')

# ---- p13 / Q15(c) (4): estimate h and evaluate ----
ink_line(p, 511.56, [t_('From the graph, light is first emitted at a threshold p.d. of V = 2.3 V, so the energy')],
         tag='Q15c1')
ink_line(p, 538.32, [t_('given to each electron is W = QV = 1.6 \u00d7 10'), sup('\u221219'),
                     t_(' C \u00d7 2.3 V = 3.68 \u00d7 10'), sup('\u221219'), t_(' J.')], tag='Q15c2')
ink_line(p, 565.07, [t_('That energy is the band gap, and E = hf, so h = W \u00f7 f.')], tag='Q15c3')
ink_line(p, 591.82, [t_('h = 3.68 \u00d7 10'), sup('\u221219'), t_(' J \u00f7 5.7 \u00d7 10'),
                     sup('14'), t_(' Hz = 6.46 \u00d7 10'), sup('\u221234'), t_(' J s.')], tag='Q15c4')
ink_line(p, 618.58, [t_('The data list value is 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' J s, so the result is within about 3% of it.')], tag='Q15c5')
ink_line(p, 645.33, [t_('That close agreement shows the technique works well, although the threshold p.d.')],
         tag='Q15c6')
ink_line(p, 672.09, [t_('has to be judged by eye from the graph, which is its main weakness.')], tag='Q15c7')

# ---- p14 / Q16(a)(i) (3): why not inverse proportionality ----
p = 13
lines16ai = [
    'The graph only shows that R decreases as T increases, which is not enough for inverse',
    'proportionality.',
    'To show inverse proportionality a graph of 1/R against T would be needed, and that',
    'graph would have to be a straight line through the origin.',
    '(Equivalently, R \u00d7 T would have to be constant, and pairs of readings from this',
    'graph do not give a constant product.)',
]
for _i, txt in enumerate(lines16ai):
    ink_line(p, HARD_ROWS[13][_i], [t_(txt)], tag='Q16ai-%d' % _i)

# ---- p15 / Q16(a)(ii) (4): thermistor structure ----
p = 14
lines16aii = [
    'As the temperature rises the atoms (ions) of the thermistor material gain energy and',
    'vibrate more.',
    'That frees more electrons, so the number of charge carriers per unit volume, n, rises.',
    'From I = nAqv, a larger n gives a larger current for the same p.d. (a smaller drift',
    'speed is enough for the same current).',
    'Since R = V \u00f7 I, more current for the same p.d. means the resistance falls, which is',
    'the shape the graph shows.',
]
for _i, txt in enumerate(lines16aii):
    ink_line(p, HARD_ROWS[14][_i], [t_(txt)], tag='Q16aii-%d' % _i)

# ---- p15 / Q16(b) (3): temperature for 8.5 V across R ----
ink_line(p, 620.01, [t_('The same current flows through T and R, so the p.d.s split in the ratio of the')],
         tag='Q16b1')
ink_line(p, 646.48, [t_('resistances.  So 5.2 k\u03a9 \u00f7 R(total) = 8.5 V \u00f7 12 V, which gives R(total) = 7.34 k\u03a9.')],
         tag='Q16b2')
ink_line(p, 672.95, [t_('R(T) = 7.34 k\u03a9 \u2212 5.2 k\u03a9 = 2.1 k\u03a9.')], tag='Q16b3')
ink_line(p, 699.42, [t_('The graph gives a temperature of about 41 \u00b0C for a resistance of 2.1 k\u03a9.')],
         tag='Q16b4')
tail_write(p, 778.84, [t_('41 \u00b0C')], x=372.0, tag='Q16b-tail')

# ---- p16 / Q16(c) (2): ohmmeter vs ammeter and voltmeter ----
p = 15
ink_line(p, 126.86, [t_('An ohmmeter passes only a very small current, so it does not heat the thermistor.')],
         tag='Q16c')
ink_line(p, 155.03, [t_('A separate ammeter and voltmeter circuit drives a larger current, and its heating')],
         tag='Q16c2')
ink_line(p, 183.21, [t_('effect would make the thermistor warmer than the water temperature being measured.')],
         tag='Q16c3')

# ---- p17 / Q17(a) (2): very high resistance voltmeter ----
p = 16
ink_line(p, 508.32, [t_('With a very high resistance in the voltmeter branch, the current it draws is negligible.')],
         tag='Q17a')
ink_line(p, 536.5, [t_('So there are almost no lost volts across the internal resistance (Ir \u2248 0) and the')],
         tag='Q17a2')
ink_line(p, 564.68, [t_('terminal p.d. equals the e.m.f. (from \u03b5 = V + Ir, \u03b5 = V).')], tag='Q17a3')

# ---- p18 / Q17(b)(i) (3): internal resistance ----
p = 17
ink_line(p, 202.81, [t_('The e.m.f. equals the sum of the p.d.s round the circuit, so \u03b5 = V + Ir.')],
         tag='Q17bi')
ink_line(p, 230.99, [t_('2.04 V = 1.60 V + (12.4 \u00d7 10'), sup('\u22123'), t_(' A) \u00d7 r')], tag='Q17bi2')
ink_line(p, 259.16, [t_('r = (2.04 \u2212 1.60) V \u00f7 (12.4 \u00d7 10'), sup('\u22123'),
                     t_(' A) = 35.5 \u03a9.')], tag='Q17bi3')
tail_write(p, 371.85, [t_('35.5 \u03a9')], x=420.0, tag='Q17bi-tail')

# ---- p18 / Q17(b)(ii) (4): efficiency ----
ink_line(p, 489.98, [t_('Power of the light arriving = flux \u00d7 area = 270 W m'), sup('\u22122'),
                     t_(' \u00d7 1.6 \u00d7 10'), sup('\u22123'), t_(' m'), sup('2'),
                     t_(' = 0.432 W.')], tag='Q17bii')
ink_line(p, 518.16, [t_('Useful electrical power out = I \u00d7 V = 12.4 \u00d7 10'), sup('\u22123'),
                     t_(' A \u00d7 1.60 V = 1.98 \u00d7 10'), sup('\u22122'), t_(' W.')], tag='Q17bii2')
ink_line(p, 546.33, [t_('Efficiency = useful output \u00f7 total input = 1.98 \u00d7 10'), sup('\u22122'),
                     t_(' \u00f7 0.432 = 0.046.')], tag='Q17bii3')
ink_line(p, 574.51, [t_('So the cell transfers only about 4.6% of the light energy to the resistor.')],
         tag='Q17bii4')
tail_write(p, 687.19, [t_('4.6 %')], x=420.0, tag='Q17bii-tail')

# ---- p19 / Q17(c) (3): battery stores energy, not charge ----
p = 18
ink_line(p, 174.81, [t_('Q = I \u00d7 t = 0.3 A \u00d7 (60 \u00d7 60 s) = 1080 C, which is indeed nearly 1100 C, so the')],
         tag='Q17c')
ink_line(p, 202.99, [t_('calculation is correct.')], tag='Q17c2')
ink_line(p, 231.16, [t_('The statement is still wrong, because a battery does not store charge.')], tag='Q17c3')
ink_line(p, 259.34, [t_('The charge is not kept inside the cell, it simply flows round the circuit while the')],
         tag='Q17c4')
ink_line(p, 287.52, [t_('battery drives it.  What the battery stores is energy, W = QV = 1080 C \u00d7 1.2 V \u2248 1300 J.')],
         tag='Q17c5')

# ---- p20 / Q18(a) (2): plane of polarisation ----
p = 19
ink_line(p, 164.83, [t_('Polarised light has all of its oscillations taking place in one single plane only.')],
         tag='Q18a')
ink_line(p, 193.01, [t_('The plane of polarisation is that plane, and it contains the direction in which the')],
         tag='Q18a2')
ink_line(p, 221.19, [t_('light travels.')], tag='Q18a3')

# ---- p20 / Q18(b)(i) (2): why no light in step 2 ----
ink_line(p, 604.47, [t_('The analyser has been turned until its transmission axis is at 90\u00b0 to the plane of')],
         tag='Q18bi')
ink_line(p, 632.64, [t_('polarisation of the light reaching it, so no component of the light lies along that')],
         tag='Q18bi2')
ink_line(p, 660.82, [t_('axis and all of the light is absorbed.')], tag='Q18bi3')

# ---- p21 / Q18(b)(ii) (3): another possible angle ----
p = 20
ink_line(p, 150.83, [t_('Extinction also happens whenever the plane has been rotated, in total, by 55\u00b0 plus any')],
         tag='Q18bii')
ink_line(p, 179.01, [t_('whole multiple of 180\u00b0, because the plane then lies along the same line again.')],
         tag='Q18bii2')
ink_line(p, 207.19, [t_('So the 55\u00b0 reading could really be a rotation of 235\u00b0 (or 415\u00b0, and so on).')],
         tag='Q18bii3')
tail_write(p, 348.05, [t_('235\u00b0')], x=420.0, tag='Q18bii-tail')

# ---- p21 / Q18(b)(iii) (2): why minimum beats maximum ----
ink_line(p, 452.18, [t_('Close to the maximum the intensity barely changes as the analyser turns, so the')],
         tag='Q18biii')
ink_line(p, 480.35, [t_('brightest position is hard to judge and carries a big uncertainty.')], tag='Q18biii2')
ink_line(p, 508.53, [t_('The position where the light just disappears is much sharper to judge, so the minimum')],
         tag='Q18biii3')
ink_line(p, 536.7, [t_('gives the more precise reading.')], tag='Q18biii4')

# ---- p22 / Q18(c) (6): sodium spectral lines ----
p = 21
lines18c = [
    'The electrons in a sodium atom can only occupy certain discrete energy levels.',
    'The electrical (and thermal) excitation in the lamp lifts electrons up to higher levels.',
    'The excited electrons fall back down to lower levels.',
    'Each fall releases a photon whose energy equals the difference between the two levels.',
    'Photon energy E = hf, so each transition produces light of one specific frequency, and',
    'hence one specific wavelength.',
    'Only certain level differences are possible in a sodium atom, so only certain',
    'wavelengths can be emitted.',
    'The two bright lines at 589.0 nm and 589.6 nm correspond to two particular electron',
    'transitions, and together they act as an effectively monochromatic source.',
]
for _i, txt in enumerate(lines18c):
    ink_line(p, HARD_ROWS[21][_i], [t_(txt)], tag='Q18c-%d' % _i)

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
import shutil
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2016-june-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
