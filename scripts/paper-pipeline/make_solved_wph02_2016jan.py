"""
WPH02/01 January 2016 (P46952A) - solved paper generator, Unit 2 Physics at Work.
House standard of the WPH02 June 2017 / January 2018 solved papers (see the playbook).

Methodology (unchanged):
  * the original Pearson question paper (clean archive copy) with an LXGW WenKai
    ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (January 2016,
    publications code IA043310), linked with because / so / and,
    nothing self-invented
  * every number is asserted with code before it is written, including the
    graph readings, which are extracted live from the printed PDF vectors
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink

Drawing questions (owner instruction, crop-from-mark-scheme rule):
  * Q12(a) asks for the I-V sketch of an NTC thermistor.  The mark scheme
    carries a worked drawing as a raster image.  The curve strokes are
    extracted from that bitmap (axis lines, arrowheads and labels removed),
    checked for the two mark points (spans the positive quadrant, symmetrical
    about the origin) and mapped onto the printed QP axes.  Nothing is
    hand invented.
  * Q14(b)(ii) asks the candidate to add the second energy level.  The mark
    scheme has no drawing, so the level line and its -3.03 eV label are drawn
    directly (the sanctioned fallback).
"""
import math
import shutil

import fitz
import numpy as np

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2016-jan.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2016-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2016-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # printed rows end at 550.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P46952A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Wednesday 20 January 2016' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'Mark Scheme (Results)' in _all_ms
assert 'January 2016' in _all_ms
assert 'IA043310' in _all_ms                    # publications code of this MS
assert 'WPH02' in _all_ms and 'Physics at Work' in _all_ms
assert 'Write your name here' not in _all_ms
assert len(doc) == 24 and len(ms_doc) == 14

# ---------- draw space calibration ----------
_probe = fitz.open(SRC)
_probe[5].insert_text((50, 50), 'QQZZQ', fontsize=6, fontname='helv')
_seen = None
for _blk in _probe[5].get_text('dict')['blocks']:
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
MARKS = {11: 8, 12: 6, 13: 8, 14: 9, 15: 12, 16: 12, 17: 15}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 3 + 2 + 2 + 1
assert MARKS[12] == 2 + 4
assert MARKS[13] == 2 + 4 + 2
assert MARKS[14] == 1 + 2 + 4 + 2
assert MARKS[15] == 2 + 2 + 2 + 1 + 2 + 3
assert MARKS[16] == 2 + 3 + 2 + 3 + 2
assert MARKS[17] == 4 + 2 + 5 + 4
MS_MCQ = {1: 'A', 2: 'C', 3: 'C', 4: 'D', 5: 'C', 6: 'B', 7: 'B', 8: 'C',
          9: 'D', 10: 'C'}
# Q11(a)(i)  solar panel output power
_p11 = 590.0 * 9.5
assert abs(_p11 - 5605.0) < 1e-6 and round(_p11 * 0.26) == 1457
assert round(1457.3, -2) == 1500.0               # about 1500 W (2 s.f.)
# Q11(a)(ii)  maximum output current
_i11 = 2.0 * 1460.0 / 32.0
assert abs(_i11 - 91.25) < 1e-9 and round(_i11, -1) == 90.0   # about 90 A
# Q11(b)(i)  minimum charging time (180 kC at the maximum current)
_t11 = 180000.0 / _i11
assert abs(_t11 - 1972.60) < 0.05 and round(_t11) == 1973
assert round(1973, -3) == 2000                   # 2000 s (2 s.f.)
# Q13(b)(i)  work function and Planck constant (live graph read below)
_h13 = 6.0e-19 / (10.4e14)
assert abs(_h13 - 5.769e-34) < 0.001e-34 and round(_h13 * 1e34, 1) == 5.8
# Q14(b)(ii)  sodium level
_e14 = 6.63e-34 * 5.1e14
assert abs(_e14 - 3.3813e-19) < 1e-23 and round(_e14 * 1e19, 2) == 3.38
_ev14 = _e14 / 1.60e-19
assert abs(_ev14 - 2.1133) < 0.001 and round(_ev14, 2) == 2.11
_lvl14 = -5.14 + 2.11
assert abs(_lvl14 + 3.03) < 1e-9
# Q15(b)(i)  pulse length
_s15 = 3.0e8 * 2.0e-10
assert abs(_s15 - 0.060) < 1e-12 and round(_s15, 3) == 0.060
# Q15(b)(ii)  precision over 40 years
assert 40.0 * 3.8 == 152.0 and 152.0 > 100.0     # over a metre over 40 years
assert 1000.0 / 0.001 == 1e6                     # 1 km against 1 mm
# Q15(c)(i)  laser power
_p15 = 115e-3 / 1.0e-10
assert abs(_p15 - 1.15e9) < 1e3 and round(_p15 * 1e-9, 1) == 1.2
# Q15(c)(ii)  aperture against wavelength
assert 0.75 / 5.32e-7 > 1.0e6                    # over a million wavelengths
# Q16(a)(ii)  internal resistance of one cell
_r16 = (6.9 - 3.3) / 1.5
assert abs(_r16 - 2.4) < 1e-9 and abs(_r16 / 5.0 - 0.48) < 1e-9
# Q16(b)  resistivity of salt water
_a16 = 0.030 * 0.050
assert abs(_a16 - 1.5e-3) < 1e-12
_rho16 = 1200.0 * _a16 / 0.135
assert abs(_rho16 - 13.333) < 0.001 and round(_rho16) == 13
# Q16(c)  energy of a 400 burst attack
_e16 = 45.0 * 0.12 * 5e-3
assert abs(_e16 - 0.027) < 1e-12
assert abs(400.0 * _e16 - 10.8) < 1e-9 and round(10.8) == 11
# Q17(c)(ii)  frequency of the vibration
_f17 = 25.2 / 1.25
assert abs(_f17 - 20.16) < 1e-9 and round(_f17, 1) == 20.2
assert round(_f17, -1) == 20.0                   # 20 Hz (2 s.f.)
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
    for bad in ('\u2014', '\u2013', ':', ';'):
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


def tail_write(pno, tail_y, segs, x=453.0, tag=''):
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
    return wrap_note(pno, x, y, text, size, 13.0, xmax)


def mcq_mark(pno, cx, cy):
    page = doc[pno]
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)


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


ROWS = {
    5: [321.48, 349.66, 377.84, 406.01, 434.19, 462.36, 546.52, 574.7, 602.88],
    6: [164.88, 193.06, 221.23, 249.41, 347.74, 375.92],
    8: [373.95, 402.13, 430.3, 458.48, 486.65, 514.83, 543.01, 571.18, 599.36,
        627.53, 655.71, 683.89],
    9: [150.88, 179.06, 207.23, 235.41],
    10: [182.9, 211.08, 239.25, 267.43, 295.6, 323.78, 351.96, 380.13, 408.31,
         436.49, 576.98, 605.16, 633.33, 661.51, 689.68],
    11: [396.39, 424.57, 494.74, 522.92, 551.09, 579.27, 607.45],
    12: [339.41, 367.59, 395.77, 423.94, 452.12, 480.29, 508.47, 578.63, 606.8,
         634.98, 663.16, 691.33, 719.51],
    13: [216.86, 245.03, 273.21, 301.39, 409.53, 437.7, 465.88, 494.06, 606.4,
         634.57, 662.75, 690.92, 719.1],
    14: [150.88, 179.06, 311.18, 339.36, 367.53, 503.85, 532.03, 560.21, 588.38,
         616.56, 644.73, 672.91, 701.08, 729.26, 757.44],
    16: [150.88, 179.06, 207.23, 235.41, 263.58, 418.94, 447.11, 475.29, 503.47,
         531.64, 644.15, 672.33, 700.5, 728.68, 756.86],
    17: [328.71, 356.89, 385.06, 413.24, 441.41, 577.73, 605.9, 634.08, 662.25],
    18: [230.86, 259.03, 287.21, 315.39, 343.56, 371.74, 399.91, 428.09],
    19: [405.83, 434.0, 462.18, 490.35, 518.53],
    21: [112.9, 141.08, 169.25, 197.43, 225.61, 253.78, 281.96, 310.13, 338.31,
         366.49, 474.61, 502.79, 530.96, 559.14, 587.32, 615.49, 643.67],
}
TAIL_ROWS = {
    6: [277.57],
    10: [464.63, 492.81],
    13: [522.22],
    14: [395.7],
    16: [559.81],
    17: [469.58, 690.42],
    21: [671.83],
}
_n_checked = 0
for pno, rows in ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        near = [y for y in live if abs(y - ry) < 0.35]
        assert near, 'row %.2f missing on page %d (live %s)' % (ry, pno + 1, sorted(live)[:4])
        _n_checked += 1
for pno, tails in TAIL_ROWS.items():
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
    # (q, page idx, four option boxes as (x0, y0), answer idx, note x, y, xmax, note)
    (1, 1, [(60.4, 194.4), (60.4, 218.4), (60.4, 242.4), (60.4, 266.4)], 0,
     (262, 200, 545),
     'The coulomb is the ampere second, and the ampere and the second are SI '
     'base units, so A expresses a derived unit in base units.  B, C and D '
     'all use derived units (volt, joule, coulomb, watt) in their '
     'definitions.'),
    (2, 1, [(60.4, 518.5), (60.4, 542.5), (60.4, 566.5), (60.4, 590.5)], 2,
     (292, 524, 545),
     'A compression forms where the displacement falls through zero, so X '
     'and Z are compressions.  Where the displacement rises through zero the '
     'particles are spread apart, a rarefaction, so Y is a rarefaction, '
     'making C correct.  B wrongly calls Z a rarefaction, and A and D '
     'wrongly call Y a compression.'),
    (3, 1, [(60.4, 674.5), (60.4, 698.5), (60.4, 722.5), (60.4, 746.5)], 2,
     (315, 680, 545),
     'Electrons form a diffraction pattern when they pass through a crystal, '
     'and diffraction is wave behaviour, so electrons sometimes behave as '
     'waves, C.  A is the opposite claim, and B and D are about photons, not '
     'electrons.'),
    (4, 2, [(64.7, 254.5), (64.7, 278.5), (64.7, 302.5), (64.7, 326.5)], 3,
     (160, 260, 545),
     'Total internal reflection requires the angle of incidence, measured '
     'from the normal, to exceed the critical angle of 45 degrees.  y is the '
     'angle to the normal, so the condition is y greater than 45 degrees, D.  '
     'x is measured from the boundary, so A and B use the wrong angle, and C '
     'gives equality, not exceedance.'),
    (5, 2, [(64.7, 446.5), (64.7, 470.5), (64.7, 494.5), (64.7, 518.5)], 2,
     (140, 452, 545),
     'With an antinode at each open end, the lowest frequency standing wave '
     'has one loop, so the pipe length is half a wavelength and \u03bb = 2L, C.  '
     'A and B are too short to reach both antinodes, and D would need two '
     'loops.'),
    (6, 3, [(60.4, 242.4), (60.4, 266.4), (60.4, 290.4), (60.4, 314.4)], 1,
     (155, 248, 545),
     'The 5 \u03a9 resistor takes 12 \u2212 2 = 10 V, so the series current is '
     '10 \u00f7 5 = 2.0 A.  The resistance of R is then 2 V \u00f7 2.0 A = 1.0 '
     '\u03a9, B.  A uses a current found from the full 12 V across the 5 \u03a9, '
     'and C and D use the wrong p.d. or the wrong current.'),
    (7, 3, [(60.4, 494.5), (60.4, 518.5), (60.4, 542.5), (60.4, 566.5)], 1,
     (270, 500, 545),
     'The source is moving towards O, so each wavefront reaches O a little '
     'sooner and O hears a frequency greater than fS.  The source is '
     'accelerating, so the approach speed grows and the heard frequency '
     'increases, B.  C and D wrongly put the frequency below fS, and A '
     'wrongly has it decreasing.'),
    (8, 3, [(60.4, 650.5), (60.4, 674.5), (60.4, 698.5), (60.4, 722.5)], 2,
     (180, 656, 545),
     'Only transverse waves can be plane polarised.  Light, microwaves and '
     'ultraviolet are transverse electromagnetic waves, but ultrasound is a '
     'longitudinal sound wave, so it cannot be plane polarised, C.'),
    (9, 4, [(64.7, 110.5), (64.7, 134.5), (64.7, 158.5), (64.7, 182.5)], 3,
     (145, 116, 545),
     'Four cells in series give an e.m.f. of 4 \u00d7 1.5 = 6.0 V, and the '
     'energy transferred is W = QV = 3.0 \u00d7 6.0 = 18 J, D.  C uses the e.m.f. '
     'of a single cell, and A and B use the wrong relationship.'),
    (10, 4, [(64.7, 350.5), (64.7, 374.5), (64.7, 398.5), (64.7, 422.5)], 2,
     (292, 356, 545),
     'The frequency of the light depends on the source and does not change on '
     'entering the new medium.  In the medium with the higher refractive '
     'index the light travels more slowly, so from v = f\u03bb the wavelength '
     'decreases, C.  A and B wrongly change the frequency, and D wrongly '
     'increases the wavelength.'),
]
CROSSES = []
for _q, _pno, _boxes, _idx, _npos, _note in MCQ:
    _live = live_boxes(_pno)
    for _b in _boxes:
        assert any(abs(_b[0] - x) < 0.8 and abs(_b[1] - y) < 0.8 for x, y in _live), \
            'box %s for Q%d missing on page %d' % (_b, _q, _pno + 1)
    _cx, _cy = _boxes[_idx][0] + 4.4, _boxes[_idx][1] + 4.4
    mcq_mark(_pno, _cx, _cy)
    CROSSES.append((_q, _pno + 1, 'ABCD'[_idx], round(_cx, 1), round(_cy, 1)))
    note_at(_pno, _npos[0], _npos[1], _note, xmax=_npos[2])
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# printed graph extraction (Q13, page idx 9) - values asserted against
# the mark scheme windows before they are written
# =====================================================================
def dark_line_segs(pno, min_len):
    out = []
    for dr in doc[pno].get_drawings():
        if dr.get('color') is not None and dr['color'][0] > 0.4:
            continue                     # skip light grey grid lines
        for it in dr.get('items', []):
            if it[0] == 'l':
                a, b = it[1], it[2]
                if math.hypot(b.x - a.x, b.y - a.y) > min_len:
                    out.append((a.x, a.y, b.x, b.y))
    return out


# ---- Q13 graph (page idx 9)  Emax against f ----
_p = 9
_segs = [s for s in dark_line_segs(_p, 60.0) if s[2] - s[0] > 100 and abs(s[3] - s[1]) > 40]
assert len(_segs) == 1, 'expected the single printed Emax line, got %d' % len(_segs)
_x1, _y1, _x2, _y2 = _segs[0]
if _x1 > _x2:
    _x1, _y1, _x2, _y2 = _x2, _y2, _x1, _y1
X13A, XS13 = 91.5, 28.35            # f = 0 at 91.5, 28.35 pt per 1e14 Hz
Y13A, YS13 = 418.7, 28.34           # E = 0 at 418.7, 28.34 pt per 1e-19 J
_f0_13 = (_x1 - X13A) / XS13        # line meets E = 0 at the low f end
assert abs(_y1 - Y13A) < 3.0, 'line low end not on the axis (%.1f)' % _y1
assert 10.0 <= _f0_13 <= 10.7, 'threshold crossing %.3f outside 10.0 to 10.7' % _f0_13
assert abs(_f0_13 - 10.4) < 0.15, 'live f0 %.3f too far from the written 10.4' % _f0_13
_y_intercept = _y1 + (X13A - _x1) * (_y2 - _y1) / (_x2 - _x1)
_phi13 = (Y13A - _y_intercept) / YS13
assert -6.25 <= _phi13 <= -5.9, 'live work function %.3f outside 6.0 to 6.2 window' % _phi13
assert abs(_phi13 + 6.0) < 0.2, 'live phi %.3f too far from the written 6.0' % _phi13
_grad13 = ((_y1 - _y2) / YS13) / ((_x2 - _x1) / XS13) * 1e-33   # (1e-19 J) / (1e14 Hz) = 1e-33 J s
assert 5.6e-34 <= _grad13 <= 6.2e-34, 'live gradient %.3f outside 5.6 to 6.2' % (_grad13 * 1e34)
print('Q13 graph verified, f0 = %.3f e14 Hz, phi = %.3f e-19 J, gradient = %.3f e-34 J s'
      % (_f0_13, -_phi13, _grad13 * 1e34))

# =====================================================================
# Q12(a) curve - extracted from the mark scheme drawing, mapped onto
# the printed axes (crop-from-mark-scheme rule)
# =====================================================================
from PIL import Image

_qp_axes_x, _qp_axes_y = 296.8, 222.2       # printed axes cross on page idx 8
_qp_x_lo, _qp_x_hi = 236.0, 357.5           # arms with a 2 pt margin
_qp_y_lo, _qp_y_hi = 161.5, 283.0

_img = Image.open('/home/z/my-project/work/jan2016/ms_curve.jpeg').convert('L')
_arr = np.asarray(_img)
_dark = _arr < 140
_h, _w = _dark.shape
_col_counts = _dark.sum(axis=0)
_row_counts = _dark.sum(axis=1)
_col_v = int(_col_counts.argmax())          # vertical axis column
_row_v = int(_row_counts.argmax())          # horizontal axis row
assert _col_counts[_col_v] > _h * 0.5 and _row_counts[_row_v] > _w * 0.5, \
    'axes not found in the MS bitmap (%d, %d)' % (_col_counts[_col_v], _row_counts[_row_v])

_mask = _dark.copy()
# remove the axis lines themselves
_mask[:, _col_v - 2:_col_v + 3] = False
_mask[_row_v - 2:_row_v + 3, :] = False
# remove the I and V labels and the four arrowheads (boxes around the axis
# ends, sized to leave both curve arms untouched)
_mask[:_row_v - 35, _col_v - 16:_col_v + 17] = False      # I label above
_mask[0:40, _col_v - 14:_col_v + 15] = False              # top arrowhead
_mask[_h - 40:, _col_v - 14:_col_v + 15] = False          # bottom arrowhead
_mask[_row_v - 14:_row_v + 15, 0:40] = False              # left arrowhead
_mask[_row_v - 20:_row_v + 21, _w - 45:] = False          # right arrowhead + V
_ys, _xs = np.nonzero(_mask)
assert len(_xs) > 120, 'too few curve pixels (%d)' % len(_xs)

# drop leftover fragments adjacent to the axis bands
_keep = []
for _x, _y in zip(_xs, _ys):
    if abs(_x - _col_v) < 5 or abs(_y - _row_v) < 5:
        _keep.append(False)               # axis neighbourhood
    else:
        _keep.append(True)
_xs = _xs[np.array(_keep)]
_ys = _ys[np.array(_keep)]
assert len(_xs) > 100, 'curve pixels lost in filtering (%d)' % len(_xs)
# every remaining pixel must sit on the single diagonal stroke that crosses
# both arms, so their x range may not reach the bitmap edges
assert min(_xs) > 20 and max(_xs) < _w - 20, \
    'curve x span %d..%d leaves the axes area' % (min(_xs), max(_xs))

# order the curve by column and take the mean y per column
_pts = {}
for _x, _y in zip(_xs, _ys):
    _pts.setdefault(int(_x), []).append(_y)
_curve_pts = [(float(_x), float(np.mean(_pts[_x]))) for _x in sorted(_pts)
              if len(_pts[_x]) <= 14]     # a near vertical jump is not one column

def _longest_run(seq):
    """Keep only the columns of the longest contiguous run (gap <= 6 px)."""
    if not seq:
        return seq
    runs, cur = [], [seq[0]]
    for a, b in zip(seq, seq[1:]):
        if b[0] - a[0] <= 6.0:
            cur.append(b)
        else:
            runs.append(cur)
            cur = [b]
    runs.append(cur)
    return max(runs, key=len)

# split into the two quadrants
_left = [p for p in _curve_pts if p[0] < _col_v - 2]
_right = [p for p in _curve_pts if p[0] > _col_v + 2]
assert _left and _right, 'curve does not span both quadrants'
_left = _longest_run(_left)
_right = _longest_run(_right)
assert _left and _right, 'curve arms lost in run filtering'
assert _left[0][0] < _col_v - 20 and _right[-1][0] > _col_v + 20, \
    'curve too short (%.0f to %.0f around %d)' % (_left[0][0], _right[-1][0], _col_v)
# in the positive quadrant the current must rise with p.d. (y falls)
_rx = [p[0] for p in _right]
_ry = [p[1] for p in _right]
_n = len(_rx)
_cov = np.corrcoef(_rx, _ry)[0, 1]
assert _cov < -0.85, 'positive quadrant not rising (corr %.2f)' % _cov
# symmetry about the origin (mark scheme point 2)
_near = 0
for _x, _y in _right[::3]:
    _mx, _my = 2 * _col_v - _x, 2 * _row_v - _y
    _d = min(math.hypot(_x0 - _mx, _y0 - _my) for _x0, _y0 in _left)
    if _d < 6.0:
        _near += 1
assert _near >= 0.8 * len(_right[::3]), 'curve not symmetrical about the origin (%d)' % _near

# map onto the printed axes and draw
_span_x = max(max(p[0] for p in _right) - _col_v, _col_v - min(p[0] for p in _left))
_span_y = max(_row_v - min(p[1] for p in _right), max(p[1] for p in _left) - _row_v)
_s = min((_qp_x_hi - _qp_axes_x - 2.0) / _span_x, (_qp_axes_x - _qp_x_lo - 2.0) / _span_x,
         (_qp_axes_y - _qp_y_lo - 2.0) / _span_y, (_qp_y_hi - _qp_axes_y - 2.0) / _span_y)
_all_pts = sorted(_curve_pts, key=lambda p: p[0])
_mapped = [( _qp_axes_x + (p[0] - _col_v) * _s, _qp_axes_y + (p[1] - _row_v) * _s)
           for p in _all_pts]
for _px, _py in _mapped:
    assert _qp_x_lo <= _px <= _qp_x_hi and _qp_y_lo <= _py <= _qp_y_hi, \
        'mapped curve point (%.1f, %.1f) outside the printed axes' % (_px, _py)
_page12 = doc[8]
for _px, _py in _mapped:
    _hit12 = _hits(8, fitz.Rect(_px - 1.2, _py - 1.2, _px + 1.2, _py + 1.2), margin=0.0)
    assert _hit12 is None, 'Q12 curve point (%.1f, %.1f) hits %s' % (_px, _py, _hit12)
for _k in range(len(_mapped) - 1):
    _page12.draw_line(_mapped[_k], _mapped[_k + 1], color=INK, width=1.5)
_rect12 = fitz.Rect(min(p[0] for p in _mapped) - 1.5, min(p[1] for p in _mapped) - 1.5,
                    max(p[0] for p in _mapped) + 1.5, max(p[1] for p in _mapped) + 1.5)
INKRECTS[8].append(_rect12)
print('Q12 curve transplanted from the MS drawing, %d points, scale %.2f' % (len(_mapped), _s))

# short margin note for Q12(a), left of the printed axes
note_at(8, 60, 268,
        'The current rises more steeply as the p.d. grows, and the curve is '
        'symmetrical about the origin.',
        xmax=228.0)

# =====================================================================
# Q14(b)(ii) energy level added to the printed diagram (page idx 12)
# =====================================================================
_lvl_y = 115.0                              # printed -5.14 eV line sits at y 161.5
_rect_lvl = fitz.Rect(160.0, _lvl_y - 2.0, 436.0, _lvl_y + 2.0)
_hit_lvl = _hits(12, _rect_lvl, margin=1.5)
assert _hit_lvl is None, 'Q14 level line hits %s' % _hit_lvl
doc[12].draw_line((161.5, _lvl_y), (434.5, _lvl_y), color=INK, width=0.9)
INKRECTS[12].append(_rect_lvl)
_lab = '\u22123.03 eV'
_lw = F.text_length(_lab, 11.5)
_rect_lab = fitz.Rect(131.0 - _lw, _lvl_y - 1.0, 131.0, _lvl_y + 12.0)
_hit_lab = _hits(12, _rect_lab, margin=1.0)
assert _hit_lab is None, 'Q14 level label hits %s' % _hit_lab
draw_seg(doc[12], 131.0 - _lw, _lvl_y + 4.4, [t_(_lab)], 11.5, INK)
INKRECTS[12].append(_rect_lab)
print('Q14 level drawn at y %.1f with label' % _lvl_y)

# =====================================================================
# SECTION B
# =====================================================================

# ---- p6 / Q11(a)(i) (3): show that one panel gives about 1500 W ----
p = 5
ink_line(p, 321.48, [t_('Each panel receives a radiation flux of 590 W m'), sup('\u22122'),
                     t_(' over an area of 9.5 m'), sup('2'), t_(',')],
         tag='Q11ai1')
ink_line(p, 349.66, [t_('so the power captured is 590 \u00d7 9.5 = 5605 W.')],
         tag='Q11ai2')
ink_line(p, 377.84, [t_('The panels are 26 % efficient, so the useful output power is')],
         tag='Q11ai3')
ink_line(p, 406.01, [t_('5605 \u00d7 0.26 = 1457 W, which is about 1500 W (2 s.f.).')],
         tag='Q11ai4')

# ---- p6 / Q11(a)(ii) (2): show that the maximum current is about 90 A ----
ink_line(p, 546.52, [t_('The two panels together give 2 \u00d7 1460 = 2920 W, and P = IV, so')],
         tag='Q11aii1')
ink_line(p, 574.7, [t_('I = P \u00f7 V = 2920 \u00f7 32 = 91.25 A, about 90 A as stated.')],
         tag='Q11aii2')

# ---- p7 / Q11(b)(i) (2): minimum time to charge the batteries ----
p = 6
ink_line(p, 164.88, [t_('The charge needed to fill the batteries is 180 kC = 180 000 C, and')],
         tag='Q11bi1')
ink_line(p, 193.06, [t_('charge = current \u00d7 time, so t = Q \u00f7 I = 180 000 \u00f7 91.25 =')],
         tag='Q11bi2')
ink_line(p, 221.23, [t_('1973 s, which is about 2000 s (about 33 minutes).')],
         tag='Q11bi3')
tail_write(p, 277.57, [t_('2000 s')], tag='Q11bi-tail')

# ---- p7 / Q11(b)(ii) (1): why the time is a minimum ----
ink_line(p, 347.74, [t_('The time uses the maximum charging current, and t = Q \u00f7 I, so it is the')],
         tag='Q11bii1')
ink_line(p, 375.92, [t_('smallest possible.  If the flux falls, or the orbiter draws current,')],
         tag='Q11bii2')

# ---- p9 / Q12(a) (2): sketch curve (transplanted above) + note ----
# ---- p9 / Q12(b) (4, starred): why the resistance falls ----
p = 8
ink_line(p, 373.95, [t_('As the applied p.d. increases, more energy is transferred to the lattice')],
         tag='Q12b1')
ink_line(p, 402.13, [t_('ions (atoms) of the semiconductor.')],
         tag='Q12b2')
ink_line(p, 430.3, [t_('This releases more charge carriers, so the number of carriers available (n)')],
         tag='Q12b3')
ink_line(p, 458.48, [t_('increases.')],
         tag='Q12b4')
ink_line(p, 486.65, [t_('From I = nAvq, the larger number density n gives a relative increase in')],
         tag='Q12b5')
ink_line(p, 514.83, [t_('the current I.')],
         tag='Q12b6')
ink_line(p, 543.01, [t_('Since R = V \u00f7 I, the current rising faster than the p.d. means the')],
         tag='Q12b7')
ink_line(p, 571.18, [t_('resistance of the thermistor decreases as the p.d. is increased.')],
         tag='Q12b8')

# ---- p10 / Q13(a) (2): how the photoelectric effect takes place ----
p = 9
ink_line(p, 150.88, [t_('A photon is absorbed by the metal and transfers its energy to an')],
         tag='Q13a1')
ink_line(p, 179.06, [t_('electron in the metal.')],
         tag='Q13a2')
ink_line(p, 207.23, [t_('The electron is then emitted from the surface as a photoelectron.')],
         tag='Q13a3')

# ---- p11 / Q13(b)(i) (4): Planck constant and work function from the graph ----
p = 10
ink_line(p, 182.9, [t_('The graph is a straight line of the form E'), sub('max'),
                     t_(' = hf \u2212 \u03c6, so the y intercept')],
         tag='Q13bi1')
ink_line(p, 211.08, [t_('gives the work function.  Extrapolating the line back to f = 0 gives')],
         tag='Q13bi2')
ink_line(p, 239.25, [t_('\u03c6 = 6.0 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q13bi3')
ink_line(p, 267.43, [t_('The maximum kinetic energy is zero at the threshold, so the line')],
         tag='Q13bi4')
ink_line(p, 295.6, [t_('crosses the f axis at f'), sub('0'), t_(' = 10.4 \u00d7 10'), sup('14'), t_(' Hz.')],
         tag='Q13bi5')
ink_line(p, 323.78, [t_('At the threshold hf'), sub('0'), t_(' = \u03c6, so h = \u03c6 \u00f7 f'), sub('0'),
                     t_(' = 6.0 \u00d7 10'), sup('\u221219'), t_(' \u00f7 10.4 \u00d7 10'), sup('14')],
         tag='Q13bi6')
ink_line(p, 351.96, [t_('= 5.8 \u00d7 10'), sup('\u221234'), t_(' J s.')],
         tag='Q13bi7')
tail_write(p, 464.63, [t_('5.8 \u00d7 10'), sup('\u221234'), t_(' J s')], tag='Q13bi-h-tail')
tail_write(p, 492.81, [t_('6.0 \u00d7 10'), sup('\u221219'), t_(' J')], tag='Q13bi-phi-tail')

# ---- p11 / Q13(b)(ii) (2): why wave theory fails ----
ink_line(p, 576.98, [t_('The graph shows that no photoelectrons are emitted below a threshold')],
         tag='Q13bii1')
ink_line(p, 605.16, [t_('frequency, but wave theory says the energy delivered builds up with')],
         tag='Q13bii2')
ink_line(p, 633.33, [t_('time and intensity, so emission should happen at any frequency.')],
         tag='Q13bii3')

# ---- p12 / Q14(a) (1): energy level ----
p = 11
ink_line(p, 396.39, [t_('An energy level is a discrete (specific, allowed) energy that an')],
         tag='Q14a1')
ink_line(p, 424.57, [t_('electron in an atom can have.')],
         tag='Q14a2')

# ---- p12 / Q14(b)(i) (2): why light is emitted ----
ink_line(p, 494.74, [t_('When the compound is vaporised the electrons gain energy and are')],
         tag='Q14bi1')
ink_line(p, 522.92, [t_('excited, moving up to a higher energy level.')],
         tag='Q14bi2')
ink_line(p, 551.09, [t_('An electron that falls back to a lower level emits the energy as')],
         tag='Q14bi3')
ink_line(p, 579.27, [t_('a photon of light.')],
         tag='Q14bi4')

# ---- p13 / Q14(b)(ii) (4): the other energy level (working + drawing above) ----
p = 12
ink_line(p, 339.41, [t_('The photon energy is E = hf = 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' \u00d7 5.1 \u00d7 10'), sup('14')],
         tag='Q14bii1')
ink_line(p, 367.59, [t_('= 3.38 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q14bii2')
ink_line(p, 395.77, [t_('Converting to electronvolts, E = 3.38 \u00d7 10'), sup('\u221219'),
                     t_(' \u00f7 1.60 \u00d7 10'), sup('\u221219')],
         tag='Q14bii3')
ink_line(p, 423.94, [t_('= 2.11 eV.')],
         tag='Q14bii4')
ink_line(p, 452.12, [t_('The level drawn on the diagram sits 2.11 eV above the \u22125.14 eV')],
         tag='Q14bii5')
ink_line(p, 480.29, [t_('level, so its energy is \u22125.14 + 2.11 = \u22123.03 eV.')],
         tag='Q14bii6')

# ---- p13 / Q14(c) (2): why different elements give different spectra ----
ink_line(p, 578.63, [t_('Each element has its own set of energy levels, so the differences')],
         tag='Q14c1')
ink_line(p, 606.8, [t_('between levels (and so the photon energies) differ from element to')],
         tag='Q14c2')
ink_line(p, 634.98, [t_('element.  Photons of different energies give light of different')],
         tag='Q14c3')
ink_line(p, 663.16, [t_('frequencies (wavelengths), so each spectrum is different.')],
         tag='Q14c4')

# ---- p14 / Q15(a) (2): how the distance is found ----
p = 13
ink_line(p, 216.86, [t_('Time how long a pulse takes to travel to the Moon and back, and')],
         tag='Q15a1')
ink_line(p, 245.03, [t_('divide that time by 2 to get the one way travel time.')],
         tag='Q15a2')
ink_line(p, 273.21, [t_('Multiply this by the speed of light (3.0 \u00d7 10'), sup('8'),
                     t_(' m s'), sup('\u22121'), t_(') to get the distance.')],
         tag='Q15a3')

# ---- p14 / Q15(b)(i) (2): pulse length ----
ink_line(p, 409.53, [t_('The pulse travels at the speed of light, so s = vt = 3.0 \u00d7 10'), sup('8'),
                     t_(' \u00d7 2.0 \u00d7 10'), sup('\u221210')],
         tag='Q15bi1')
ink_line(p, 437.7, [t_('= 0.060 m, a pulse 6 cm long.')],
         tag='Q15bi2')
tail_write(p, 522.22, [t_('0.060 m')], tag='Q15bi-tail')

# ---- p14 / Q15(b)(ii) (2): are the quoted precisions justified ----
ink_line(p, 606.4, [t_('The pulse length of 6 cm is known to the nearest millimetre, and')],
         tag='Q15bii1')
ink_line(p, 634.57, [t_('1 km is a million times larger, so quoting the distance to the')],
         tag='Q15bii2')
ink_line(p, 662.75, [t_('nearest km is justified.  The 3.8 cm per year comes from a change of')],
         tag='Q15bii3')
ink_line(p, 690.92, [t_('over a metre over 40 years, measured with a 6 cm pulse, so it is')],
         tag='Q15bii4')
ink_line(p, 719.1, [t_('justified too.')],
         tag='Q15bii5')

# ---- p15 / Q15(b)(iii) (1): why pulses rather than a continuous beam ----
p = 14
ink_line(p, 150.88, [t_('Short pulses can be told apart, so the observatory knows which')],
         tag='Q15biii1')
ink_line(p, 179.06, [t_('returning pulse matches which pulse that was sent out.')],
         tag='Q15biii2')

# ---- p15 / Q15(c)(i) (2): power of the laser ----
ink_line(p, 311.18, [t_('Power = energy \u00f7 time = 115 \u00d7 10'), sup('\u22123'),
                     t_(' \u00f7 1.0 \u00d7 10'), sup('\u221210')],
         tag='Q15ci1')
ink_line(p, 339.36, [t_('= 1.15 \u00d7 10'), sup('9'), t_(' W, which is 1.2 \u00d7 10'), sup('9'),
                     t_(' W to 2 s.f.')],
         tag='Q15ci2')
tail_write(p, 395.7, [t_('1.2 \u00d7 10'), sup('9'), t_(' W')], tag='Q15ci-tail')

# ---- p15 / Q15(c)(ii) (3): why such a large aperture ----
ink_line(p, 503.85, [t_('Laser light of wavelength 5.32 \u00d7 10'), sup('\u22127'),
                     t_(' m spreads out (diffracts) when it')],
         tag='Q15cii1')
ink_line(p, 532.03, [t_('passes through a narrow aperture, and the spreading weakens the')],
         tag='Q15cii2')
ink_line(p, 560.21, [t_('signal sent to the Moon and the reflected signal that returns.')],
         tag='Q15cii3')
ink_line(p, 588.38, [t_('Diffraction is significant when the aperture is comparable in size')],
         tag='Q15cii4')
ink_line(p, 616.56, [t_('to the wavelength.  The 75 cm aperture is more than a million')],
         tag='Q15cii5')
ink_line(p, 644.73, [t_('times the wavelength,')],
         tag='Q15cii6')
ink_line(p, 672.91, [t_('so diffraction is minimised and the beam stays narrow enough to')],
         tag='Q15cii7')
ink_line(p, 701.08, [t_('give a detectable reflection.')],
         tag='Q15cii8')

# ---- p17 / Q16(a)(i) (2): do the results support the suggestion ----
p = 16
ink_line(p, 150.88, [t_('For the low load resistance of 0.1 \u03a9 the parallel arrangement gives')],
         tag='Q16ai1')
ink_line(p, 179.06, [t_('the larger current (7.2 A against 2.7 A).  For the high load of')],
         tag='Q16ai2')
ink_line(p, 207.23, [t_('10 \u03a9 the series arrangement gives the larger current (0.55 A')],
         tag='Q16ai3')
ink_line(p, 235.41, [t_('against 0.14 A).  Fresh water is a poor conductor (a high resistance')],
         tag='Q16ai4')
ink_line(p, 263.58, [t_('load), where series gives the larger current, so the results support it.')],
         tag='Q16ai5')

# ---- p17 / Q16(a)(ii) (3): internal resistance of one cell ----
ink_line(p, 418.94, [t_('The e.m.f. equals the sum of the p.d.s, so 6.9 = 3.3 + (1.5 \u00d7 r),')],
         tag='Q16aii1')
ink_line(p, 447.11, [t_('giving r = (6.9 \u2212 3.3) \u00f7 1.5 = 2.4 \u03a9 for the five cells together.')],
         tag='Q16aii2')
ink_line(p, 475.29, [t_('One cell therefore has an internal resistance of 2.4 \u00f7 5')],
         tag='Q16aii3')
ink_line(p, 503.47, [t_('= 0.48 \u03a9.')],
         tag='Q16aii4')
tail_write(p, 559.81, [t_('0.48 \u03a9')], tag='Q16aii-tail')

# ---- p17 / Q16(a)(iii) (2): why the ammeter must have negligible resistance ----
ink_line(p, 644.15, [t_('An ammeter with resistance would take a share of the p.d., so there')],
         tag='Q16aiii1')
ink_line(p, 672.33, [t_('would be a p.d. across the ammeter as well as across the load.')],
         tag='Q16aiii2')
ink_line(p, 700.5, [t_('The voltmeter would then read less than the terminal p.d. of the cells.')],
         tag='Q16aiii3')

# ---- p18 / Q16(b) (3): resistivity of salt water ----
p = 17
ink_line(p, 328.71, [t_('R = \u03c1l \u00f7 A with l = 0.135 m and A = 0.030 m \u00d7 0.050 m =')],
         tag='Q16b1')
ink_line(p, 356.89, [t_('1.5 \u00d7 10'), sup('\u22123'), t_(' m'), sup('2'),
                     t_('.  So \u03c1 = RA \u00f7 l = 1200 \u00d7 1.5 \u00d7 10'), sup('\u22123'),
                     t_(' \u00f7 0.135')],
         tag='Q16b2')
ink_line(p, 385.06, [t_('= 13.3 \u03a9 m, which is 13 \u03a9 m to 2 s.f.')],
         tag='Q16b3')
tail_write(p, 469.58, [t_('13 \u03a9 m')], tag='Q16b-tail')

# ---- p18 / Q16(c) (2): energy transferred in a 400 burst attack ----
ink_line(p, 577.73, [t_('One burst transfers E = VIt = 45 \u00d7 0.12 \u00d7 5 \u00d7 10'), sup('\u22123')],
         tag='Q16c1')
ink_line(p, 605.9, [t_('= 0.027 J, so 400 bursts transfer 400 \u00d7 0.027 = 10.8 J,')],
         tag='Q16c2')
ink_line(p, 634.08, [t_('which is 11 J to 2 s.f.')],
         tag='Q16c3')
tail_write(p, 690.42, [t_('11 J')], tag='Q16c-tail')

# ---- p19 / Q17(a) (4): alternative timing method and why it is better ----
p = 18
ink_line(p, 230.86, [t_('Film the moving ripple with a video camera (or phone), with a scale')],
         tag='Q17a1')
ink_line(p, 259.03, [t_('(ruler) placed in the tank so distances can be measured from the')],
         tag='Q17a2')
ink_line(p, 287.21, [t_('recording.  Play the recording back frame by frame to find the time')],
         tag='Q17a3')
ink_line(p, 315.39, [t_('the ripple takes to travel a known distance.')],
         tag='Q17a4')
ink_line(p, 343.56, [t_('Timing with a stopwatch includes the observer\u2019s reaction time, so the')],
         tag='Q17a5')
ink_line(p, 371.74, [t_('measured time carries that error.  With video the recording is')],
         tag='Q17a6')
ink_line(p, 399.91, [t_('replayed frame by frame, which removes the reaction time error.')],
         tag='Q17a7')

# ---- p20 / Q17(b) (2): why the rods are coherent ----
p = 19
ink_line(p, 405.83, [t_('The two rods are attached to the same vibrating bar, so they')],
         tag='Q17b1')
ink_line(p, 434.0, [t_('oscillate with the same frequency.')],
         tag='Q17b2')
ink_line(p, 462.18, [t_('The waves they produce therefore keep a constant phase relationship')],
         tag='Q17b3')
ink_line(p, 490.35, [t_('(constant phase difference), which is what coherent means.')],
         tag='Q17b4')

# ---- p22 / Q17(c)(i) (5, starred): how the interference pattern is produced ----
p = 21
ink_line(p, 112.9, [t_('The two rods produce two sets of circular waves that spread out and')],
         tag='Q17ci1')
ink_line(p, 141.08, [t_('overlap, and the waves superpose (interfere) where they cross.')],
         tag='Q17ci2')
ink_line(p, 169.25, [t_('At a point where the path difference from the two rods is a whole')],
         tag='Q17ci3')
ink_line(p, 197.43, [t_('number of wavelengths n\u03bb, the two waves arrive in phase (in step).')],
         tag='Q17ci4')
ink_line(p, 225.61, [t_('They then superpose constructively, giving a maximum amplitude, so')],
         tag='Q17ci5')
ink_line(p, 253.78, [t_('lines like X are lines of maximum disturbance.')],
         tag='Q17ci6')
ink_line(p, 281.96, [t_('Where the path difference is (n + \u00bd)\u03bb, the waves arrive in')],
         tag='Q17ci7')
ink_line(p, 310.13, [t_('antiphase (exactly out of step).')],
         tag='Q17ci8')
ink_line(p, 338.31, [t_('They superpose destructively, giving a minimum (almost zero)')],
         tag='Q17ci9')
ink_line(p, 366.49, [t_('amplitude, so regions like Y are almost calm.')],
         tag='Q17ci10')

# ---- p22 / Q17(c)(ii) (4): frequency of the vibration ----
ink_line(p, 474.61, [t_('Photograph 2 is actual size, so wavelengths can be measured on it')],
         tag='Q17cii1')
ink_line(p, 502.79, [t_('directly.  Measuring across at least 4 waves and dividing by 4 gives')],
         tag='Q17cii2')
ink_line(p, 530.96, [t_('a wavelength of \u03bb = 1.25 cm.')],
         tag='Q17cii3')
ink_line(p, 559.14, [t_('The wave equation gives v = f\u03bb, so f = v \u00f7 \u03bb = 25.2 \u00f7 1.25 =')],
         tag='Q17cii4')
ink_line(p, 587.32, [t_('20.2 Hz,')],
         tag='Q17cii5')
ink_line(p, 615.49, [t_('which is 20 Hz to 2 s.f.')],
         tag='Q17cii6')
tail_write(p, 671.83, [t_('20 Hz')], tag='Q17cii-tail')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2016-jan-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
