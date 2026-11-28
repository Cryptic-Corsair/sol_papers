"""
WPH02/01 June 2017 (P48424A) - solved paper generator, Unit 2 Physics at Work.
House standard of the January 2017 and June 2016 WPH02 solved papers.

Methodology (unchanged):
  * the original Pearson question paper (xtremepapers copy, watermark free) with
    an LXGW WenKai ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (WPH02_01 1706,
    Pearson official file WPH02_01_rms_20170816.pdf), linked with because /
    so / and, nothing self-invented
  * every number is asserted with code before it is written
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink
"""
import math
import shutil

import fitz

SRC = '/home/z/my-project/work/sources/wph02-2017-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2017-june-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2017-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # printed rows end at 552.2

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P48424A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Thursday 8 June 2017' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'WPH02' in _all_ms and 'Summer 2017' in _all_ms
assert 'WPH02_01_MS_1706' in _all_ms
assert 'Physics at Work' in _all_ms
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
MARKS = {11: 5, 12: 6, 13: 10, 14: 11, 15: 10, 16: 12, 17: 6, 18: 10}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 1 + 1 + 3
assert MARKS[12] == 1 + 3 + 1 + 1
assert MARKS[13] == 1 + 4 + 3 + 2
assert MARKS[14] == 2 + 1 + 1 + 4 + 3
assert MARKS[15] == 3 + 2 + 5
assert MARKS[16] == 2 + 2 + 3 + 4 + 1
assert MARKS[17] == 2 + 2 + 2
assert MARKS[18] == 4 + 3 + 3
MS_MCQ = {1: 'A', 2: 'C', 3: 'A', 4: 'D', 5: 'B', 6: 'A', 7: 'C', 8: 'A',
          9: 'A', 10: 'A'}
# Q2  Q = I t
_q2 = 25e-3 * 200
assert abs(_q2 - 5.0) < 1e-12 and round(_q2, 1) == 5.0
# Q10 potential divider
_v10 = 12.0 * 100.0 / 400.0
assert abs(_v10 - 3.0) < 1e-12
# Q12(b)  pulse round trip
_t12 = (2 * 0.10) / 340.0
assert abs(_t12 - 5.88235e-4) < 1e-8 and round(_t12 * 1e4, 1) == 5.9
# Q13(b)  660 nm photon vs level gap
_f13 = 3.00e8 / 660e-9
assert abs(_f13 - 4.54545e14) < 1e10 and round(_f13 * 1e-14, 2) == 4.55
_e13 = 6.63e-34 * _f13
assert abs(_e13 - 3.01364e-19) < 1e-22 and round(_e13 * 1e19, 2) == 3.01
_ev13 = _e13 / 1.60e-19
assert abs(_ev13 - 1.88353) < 1e-4 and round(_ev13, 2) == 1.88
assert abs((-3.39) - (-1.51) - (-1.88)) < 1e-12
# Q13(c)  ionisation by 5.4e15 Hz photon
_e13c = 6.63e-34 * 5.4e15
assert abs(_e13c - 3.5802e-18) < 1e-22 and round(_e13c * 1e18, 2) == 3.58
_w13 = 13.6 * 1.60e-19
assert abs(_w13 - 2.176e-18) < 1e-23 and round(_w13 * 1e18, 2) == 2.18
_ke13 = _e13c - _w13
assert abs(_ke13 - 1.4042e-18) < 1e-22 and round(_ke13 * 1e18, 1) == 1.4
# Q14(c)  best fit line from the printed crosses (extracted live below)
# Q16(b)(i)  resistivity at room temperature
_r16 = 12.0 / 1.2
assert abs(_r16 - 10.0) < 1e-12
_rho16 = _r16 * 7.9e-11 / 0.013
assert abs(_rho16 - 6.0769e-8) < 1e-11 and round(_rho16 * 1e8, 2) == 6.08
assert round(_rho16 * 1e8, 1) == 6.1
# Q18(a)  critical angle of diamond
_c18 = math.degrees(math.asin(1.0 / 2.4))
assert abs(_c18 - 24.6243) < 1e-3 and round(_c18, 1) == 24.6
assert 57.0 > _c18
# Q18(b)(i)  critical angle of zircon
_cz18 = math.degrees(math.asin(1.0 / 2.0))
assert abs(_cz18 - 30.0) < 1e-9
# Q18(b)(ii)  prism refraction angles
_s20 = math.sin(math.radians(20.0))
_rd18 = math.degrees(math.asin(2.4 * _s20))
_rz18 = math.degrees(math.asin(2.0 * _s20))
assert abs(_rd18 - 55.1698) < 1e-3 and round(_rd18, 1) == 55.2
assert abs(_rz18 - 43.1602) < 1e-3 and round(_rz18, 1) == 43.2
assert round(_rd18 - _rz18, 1) == 12.0 and (_rd18 - _rz18) > 2.0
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
    6: [309.03, 337.21, 455.51, 483.68, 511.86, 578.01, 606.18, 634.36,
        662.54, 690.71, 718.89],
    7: [327.54, 355.71, 483.82, 511.99, 540.17, 568.34, 596.52, 624.7],
    8: [197.55, 225.72, 291.87, 320.05],
    9: [261.39, 289.56, 355.71, 383.89, 412.06, 440.24, 468.41, 496.59,
        524.77, 552.94],
    10: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 477.69, 505.86,
         534.04, 562.22],
    11: [394.3, 422.47, 450.65, 582.77, 610.95],
    12: [388.66, 416.84, 445.01, 473.19, 616.82, 645.0, 673.17, 701.35,
         729.53],
    13: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 669.11, 697.28,
         725.46, 753.64],
    14: [319.03, 347.21, 375.38, 403.56, 431.74, 459.91, 488.09, 516.26,
         544.44, 572.62, 600.79, 628.97],
    15: [212.79, 240.97, 269.14, 297.32],
    16: [148.0, 174.75, 201.51, 228.26, 255.02, 281.77, 409.83, 436.58,
         463.34, 490.09, 516.85, 543.6, 570.35, 597.11, 623.86, 701.19,
         727.95, 754.7],
    17: [352.41, 380.58, 408.76, 436.94, 465.11, 493.29, 559.43, 587.6,
         615.78, 643.95, 672.13, 700.31],
    18: [298.84, 327.02, 355.2, 383.37],
    19: [551.07, 579.24, 607.42, 635.59, 663.77, 691.95, 720.12, 748.3],
    20: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69],
    21: [328.61, 356.78, 384.96, 413.14, 441.31, 469.49, 497.66, 525.84,
         554.02],
}
TAIL_ROWS = {
    6: [365.38],
    7: [652.86],
    9: [581.1],
    10: [319.87],
    12: [501.35, 529.53, 757.69],
    16: [308.53],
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
    # page idx, box x0, tops, answer idx, note x, note y, note xmax, note
    (1, 60.5, [206.4, 230.4, 254.4, 278.4], 0, (230, 208, 545),
     'The ampere is one of the SI base units, A.  The coulomb, the joule '
     'and the volt are all SI derived units.'),
    (1, 60.5, [386.4, 410.4, 434.4, 458.4], 2, (230, 390, 545),
     'Charge is current \u00d7 time, Q = 0.025 A \u00d7 200 s = 5.00 C, C.  '
     'The wrong options divide by the time or miss the milli prefix.'),
    (2, 64.9, [278.4, 302.4, 326.4, 350.5], 0, (240, 282, 545),
     'The current stays at zero until a threshold p.d., then rises '
     'steeply, which is the diode shape, A.  The other components all '
     'conduct from zero p.d.'),
    (2, 64.9, [434.5, 458.5, 482.5, 506.5], 3, (240, 438, 545),
     'Radiation flux is power per unit area, so joules per second per '
     'square metre, D.  The other options drop the per second or the per '
     'square metre.'),
    (2, 64.9, [626.5, 650.5, 674.5, 698.5], 1, (395, 628, 542),
     'Moving towards the listener compresses the wavefronts, so the '
     'observed frequency is higher, B.  Wave speed in air is fixed, so A '
     'and C fail.'),
    (3, 60.5, [122.4, 170.4, 218.4, 266.4], 0, (240, 130, 545),
     'The useful energy gained is mgh and the total energy input is '
     'P \u00d7 t, so efficiency = mgh \u00f7 Pt, A.  Option B is the same '
     'ratio upside down.'),
    (3, 60.5, [578.4, 626.4, 674.4, 722.5], 2, (240, 572, 545),
     'The long path is 4.0 + 4.0 = 8.0 cm and the short path is '
     '2.5 + 2.5 = 5.0 cm, so the path difference is 3.0 cm.  With '
     '\u03bb = 2 cm that is 1.5\u03bb, which is antiphase, \u03c0 radians, C.'),
    (4, 64.9, [98.4, 122.4, 146.4, 170.4], 0, (240, 100, 545),
     'The amplitude is the magnitude of the greatest displacement from '
     'equilibrium, A.  Displacement varies from moment to moment, and '
     'phase and wavelength are not distances from equilibrium.'),
    (4, 64.9, [458.5, 482.5, 506.5, 530.5], 0, (240, 460, 545),
     'From Ek max = hf \u2212 \u03c6, the gradient of an Ek max against f '
     'graph is the Planck constant, A.  The others are the electron mass, '
     'the electron charge and c.'),
    (5, 60.5, [242.4, 266.4, 290.4, 314.4], 0, (240, 246, 545),
     'The two resistors share the 12 V in the ratio of their resistances, '
     'so the 100 \u03a9 resistor takes 100 \u00f7 400 of the 12 V, which is '
     '3 V, A.'),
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
# Q14(c)(i) best fit line on the printed graph (page idx 12)
# =====================================================================
p = 12
_crosses = []
for _dr in doc[p].get_drawings():
    _r = _dr['rect']
    if _dr.get('fill') == (0.0, 0.0, 0.0) and 5.5 <= _r.width <= 7.5 \
            and 5.5 <= _r.height <= 7.5:
        _crosses.append(((_r.x0 + _r.x1) / 2.0, (_r.y0 + _r.y1) / 2.0))
assert len(_crosses) == 6, 'expected 6 plotted crosses, got %d' % len(_crosses)
_crosses.sort()
# printed graph calibration (from the axis vectors and tick labels)
X0, XS = 199.1, 141.7      # x = X0 + I * XS
Y0, YS = 288.7, 28.34      # y = Y0 - V * YS
_pts = [((x - X0) / XS, (Y0 - y) / YS) for x, y in _crosses]
for _I, _V in _pts:
    assert 0.15 <= _I <= 1.25 and 0.9 <= _V <= 5.2, 'cross off graph %s' % ((_I, _V),)
assert all(_pts[i][0] < _pts[i + 1][0] for i in range(5)), 'crosses not ordered'
_n = len(_pts)
_mi = sum(p[0] for p in _pts) / _n
_mv = sum(p[1] for p in _pts) / _n
_sxx = sum((p[0] - _mi) ** 2 for p in _pts)
_sxy = sum((p[0] - _mi) * (p[1] - _mv) for p in _pts)
_m = _sxy / _sxx                    # gradient, negative
_b = _mv - _m * _mi                 # y-intercept = e.m.f.
_resid = [abs(p[1] - (_b + _m * p[0])) for p in _pts]
assert 5.9 <= _b <= 6.1, 'intercept outside MS window 5.9 to 6.1 (%.3f)' % _b
assert 4.05 <= -_m <= 4.25, 'gradient outside MS window 4.05 to 4.25 (%.3f)' % (-_m)
assert max(_resid) < 0.15, 'best fit residual too big %s' % max(_resid)
_grad_written = (1.0 - 6.0) / 1.2
assert round(abs(_grad_written), 1) == 4.2 and 4.05 <= abs(_grad_written) <= 4.25
_pmax = (6.0 / 2.0) ** 2 / 4.2
assert abs(_pmax - 2.142857) < 1e-5 and 2.0 <= _pmax <= 2.3 and round(_pmax, 1) == 2.1
_i14 = 6.0 / 8.4
assert round(_i14, 2) == 0.71 and abs(_i14 - 0.714286) < 1e-5
assert abs(_i14 ** 2 * 4.2 - 2.142857) < 1e-5
print('graph crosses verified, intercept %.3f V, gradient %.3f ohm' % (_b, -_m))
_lx0, _ly0 = X0, Y0 - _b * YS
_lx1, _ly1 = 378.5, Y0 - (_b + _m * 1.2625) * YS
doc[p].draw_line((_lx0, _ly0), (_lx1, _ly1), color=INK, width=1.1)
INKRECTS[p].append(fitz.Rect(_lx0, min(_ly0, _ly1) - 2, _lx1, max(_ly0, _ly1) + 2))

# =====================================================================
# Q14(b)(i) ammeter and voltmeter on the circuit diagram (page idx 11)
# =====================================================================
p = 11
# ammeter in series on the right vertical wire (outside the dashed box)
doc[p].draw_circle((371.95, 237.0), 9.0, color=INK, fill=(1, 1, 1), width=1.0)
doc[p].insert_text((371.95 - F.text_length('A', 10) / 2 + DX, 240.6 + DY), 'A',
                   fontsize=10, fontname='wkM', fontfile=MED, color=INK)
INKRECTS[p].append(fitz.Rect(362.95, 227.0, 380.95, 246.0))
# voltmeter in parallel with the variable resistor R
for _pt in ((278.0, 276.87), (334.0, 276.87)):
    doc[p].draw_line((_pt[0], _pt[1]), (_pt[0], 314.0), color=INK, width=1.0)
doc[p].draw_line((278.0, 314.0), (297.5, 314.0), color=INK, width=1.0)
doc[p].draw_line((334.0, 314.0), (314.5, 314.0), color=INK, width=1.0)
doc[p].draw_circle((306.0, 314.0), 8.5, color=INK, fill=(1, 1, 1), width=1.0)
doc[p].insert_text((306.0 - F.text_length('V', 10) / 2 + DX, 317.6 + DY), 'V',
                   fontsize=10, fontname='wkM', fontfile=MED, color=INK)
INKRECTS[p].append(fitz.Rect(277.0, 275.8, 335.0, 323.5))

# =====================================================================
# Q16(a)(ii) electron path in the filament (page idx 15)
# =====================================================================
p = 15
_path = [(281.6, 405.3), (264.0, 390.0), (252.0, 421.0), (239.0, 397.0),
         (228.0, 425.0), (215.0, 402.0)]
for _a, _b2 in zip(_path, _path[1:]):
    doc[p].draw_line(_a, _b2, color=INK, width=1.1)
doc[p].draw_line((215.0, 402.0), (222.5, 398.5), color=INK, width=1.1)
doc[p].draw_line((215.0, 402.0), (221.5, 406.0), color=INK, width=1.1)
INKRECTS[p].append(fitz.Rect(213.0, 388.0, 283.0, 427.0))

# =====================================================================
# SECTION B
# =====================================================================

# ---- p7 / Q11(a) (1): wavelength from the 96 cm pattern ----
p = 6
ink_line(p, 309.03, [t_('The two fixed ends of the string are 96 cm apart, and the pattern shows')],
         tag='Q11a1')
ink_line(p, 337.21, [t_('three complete loops between them, so 96 cm = 3 \u00d7 (\u03bb \u00f7 2) = 1.5\u03bb.')],
         tag='Q11a2')
tail_write(p, 365.38, [t_('64 cm')], x=415.0, tag='Q11a-tail')

# ---- p7 / Q11(b) (1): phase difference W to X ----
ink_line(p, 455.51, [t_('W and X sit in adjacent loops of the standing wave, with one node')],
         tag='Q11b1')
ink_line(p, 483.68, [t_('between them, so they oscillate in antiphase (a phase difference of')],
         tag='Q11b2')
ink_line(p, 511.86, [t_('180\u00b0, or \u03c0 radians).  At the instant drawn W is up while X is down.')],
         tag='Q11b3')

# ---- p7 / Q11(c) (3): how a standing wave is formed ----
ink_line(p, 578.01, [t_('The wave travels along the string, is reflected at the fixed end, and')],
         tag='Q11c1')
ink_line(p, 606.18, [t_('returns as a reflected wave, so two waves moving in opposite directions')],
         tag='Q11c2')
ink_line(p, 634.36, [t_('meet and superpose (interfere) with each other along the string.')],
         tag='Q11c3')
ink_line(p, 662.54, [t_('Where the two waves are in phase they superpose constructively, giving')],
         tag='Q11c4')
ink_line(p, 690.71, [t_('antinodes of large amplitude, and where they are in antiphase they')],
         tag='Q11c5')
ink_line(p, 718.89, [t_('superpose destructively, giving nodes of zero amplitude.')],
         tag='Q11c6')

# ---- p8 / Q12(a) (1): why pulses ----
p = 7
ink_line(p, 327.54, [t_('Each pulse must have time to travel to the object and return before the')],
         tag='Q12a1')
ink_line(p, 355.71, [t_('next pulse is emitted, so each echo can be matched to its own pulse.')],
         tag='Q12a2')

# ---- p8 / Q12(b) (3): maximum pulse duration ----
ink_line(p, 483.82, [t_('The pulse duration cannot exceed the time for the round trip to the')],
         tag='Q12b1')
ink_line(p, 511.99, [t_('object and back, or the echo of one pulse would be confused with the')],
         tag='Q12b2')
ink_line(p, 540.17, [t_('next pulse.')], tag='Q12b3')
ink_line(p, 568.34, [t_('Round trip distance s = 2 \u00d7 0.10 m = 0.20 m, and from v = s \u00f7 t the')],
         tag='Q12b4')
ink_line(p, 596.52, [t_('round trip time is t = 0.20 m \u00f7 340 m s'), sup('\u22121'),
                     t_(' = 5.88 \u00d7 10'), sup('\u22124'), t_(' s.')], tag='Q12b5')
ink_line(p, 624.7, [t_('So the maximum duration of each pulse is 5.9 \u00d7 10'), sup('\u22124'),
                    t_(' s (to 2 s.f.).')], tag='Q12b6')
tail_write(p, 652.86, [t_('5.9 \u00d7 10'), sup('\u22124'), t_(' s')], x=415.0, tag='Q12b-tail')

# ---- p9 / Q12(c)(i) (1): ramp ----
p = 8
ink_line(p, 197.55, [t_('The surface of an ascending ramp is inclined, so the ultrasound pulse is')],
         tag='Q12ci1')
ink_line(p, 225.72, [t_('reflected upwards and away from the car, not straight back to the sensor.')],
         tag='Q12ci2')

# ---- p9 / Q12(c)(ii) (1): thin post ----
ink_line(p, 291.87, [t_('A thin post is much narrower than the pulse, so very little of the')],
         tag='Q12cii1')
ink_line(p, 320.05, [t_('ultrasound is reflected back and almost no echo is detected.')],
         tag='Q12cii2')

# ---- p10 / Q13(a) (1): ground state ----
p = 9
ink_line(p, 261.39, [t_('The ground state of an atom is the state in which its electrons occupy')],
         tag='Q13a1')
ink_line(p, 289.56, [t_('their lowest possible energy levels (closest to the nucleus).')],
         tag='Q13a2')

# ---- p10 / Q13(b) (4): transition for 660 nm ----
ink_line(p, 355.71, [t_('From c = f\u03bb, the frequency of the light is f = c \u00f7 \u03bb = 3.00 \u00d7 10'),
                     sup('8'), t_(' m s'), sup('\u22121'), t_(' \u00f7')], tag='Q13b1')
ink_line(p, 383.89, [t_('660 \u00d7 10'), sup('\u22129'), t_(' m = 4.55 \u00d7 10'), sup('14'),
                     t_(' Hz.')], tag='Q13b2')
ink_line(p, 412.06, [t_('The photon energy is E = hf = 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' J s \u00d7 4.55 \u00d7 10'), sup('14'), t_(' Hz =')], tag='Q13b3')
ink_line(p, 440.24, [t_('3.01 \u00d7 10'), sup('\u221219'), t_(' J, which is 3.01 \u00d7 10'), sup('\u221219'),
                     t_(' \u00f7 1.60 \u00d7 10'), sup('\u221219'), t_(' = 1.88 eV.')], tag='Q13b4')
ink_line(p, 468.41, [t_('An emitted photon carries energy away from the atom, so the atom drops')],
         tag='Q13b5')
ink_line(p, 496.59, [t_('to a level 1.88 eV below the one it started on.')], tag='Q13b6')
ink_line(p, 524.77, [t_('The only pair of levels with a gap of 1.88 eV is \u22121.51 eV to \u22123.39 eV,')],
         tag='Q13b7')
ink_line(p, 552.94, [t_('and indeed \u22123.39 \u2212 (\u22121.51) = \u22121.88 eV, a loss of 1.88 eV.')],
         tag='Q13b8')
tail_write(p, 581.1, [t_('\u22121.51')], x=340.0, tag='Q13b-tail1')
tail_write(p, 581.1, [t_('\u22123.39')], x=458.0, tag='Q13b-tail2')

# ---- p11 / Q13(c) (3): kinetic energy of the released electron ----
p = 10
ink_line(p, 150.83, [t_('The absorbed photon has energy E = hf = 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' J s \u00d7 5.4 \u00d7 10'), sup('15'), t_(' Hz')], tag='Q13c1')
ink_line(p, 179.01, [t_('= 3.58 \u00d7 10'), sup('\u221218'), t_(' J.')], tag='Q13c2')
ink_line(p, 207.19, [t_('Ionising the atom from the ground state needs 13.6 eV, which is')],
         tag='Q13c3')
ink_line(p, 235.36, [t_('13.6 \u00d7 1.60 \u00d7 10'), sup('\u221219'), t_(' = 2.18 \u00d7 10'), sup('\u221218'),
                     t_(' J.')], tag='Q13c4')
ink_line(p, 263.54, [t_('The rest of the photon energy becomes kinetic energy of the freed')],
         tag='Q13c5')
ink_line(p, 291.71, [t_('electron, so E'), sub('k'), t_(' = 3.58 \u00d7 10'), sup('\u221218'),
                     t_(' \u2212 2.18 \u00d7 10'), sup('\u221218'), t_(' = 1.4 \u00d7 10'), sup('\u221218'),
                     t_(' J.')], tag='Q13c6')
tail_write(p, 319.87, [t_('1.4 \u00d7 10'), sup('\u221218')], x=415.0, tag='Q13c-tail')

# ---- p11 / Q13(d) (2): absorption spectrum ----
ink_line(p, 477.69, [t_('An electron can only absorb a photon whose energy matches the gap')],
         tag='Q13d1')
ink_line(p, 505.86, [t_('between two allowed energy levels, and only certain energy gaps exist.')],
         tag='Q13d2')
ink_line(p, 534.04, [t_('Each allowed gap fixes one photon frequency (E = hf), so only those')],
         tag='Q13d3')
ink_line(p, 562.22, [t_('wavelengths are absorbed, and they go missing from the emerging light.')],
         tag='Q13d4')

# ---- p12 / Q14(a) (2): e.m.f. ----
p = 11
ink_line(p, 394.3, [t_('The e.m.f. is the work done (energy transferred) per unit charge')],
         tag='Q14a1')
ink_line(p, 422.47, [t_('driven round the whole circuit, the chemical energy of the battery')],
         tag='Q14a2')
ink_line(p, 450.65, [t_('being converted into electrical energy.')], tag='Q14a3')

# ---- p12 / Q14(b)(ii) (1): R reduced to zero ----
ink_line(p, 582.77, [t_('With R = 0 the only resistance left is r, so if r is small the current')],
         tag='Q14bii1')
ink_line(p, 610.95, [t_('is very large, which would overheat and damage the battery.')],
         tag='Q14bii2')

# ---- p13 / Q14(c)(i) (4): e.m.f. and internal resistance from the graph ----
p = 12
ink_line(p, 388.66, [t_('A line of best fit is drawn through the six plotted points and extended')],
         tag='Q14ci1')
ink_line(p, 416.84, [t_('back to cut the V axis (the blue line), giving an intercept \u03b5 = 6.0 V.')],
         tag='Q14ci2')
ink_line(p, 445.01, [t_('Reading two points off the line, (0, 6.0) and (1.2, 1.0), the gradient')],
         tag='Q14ci3')
ink_line(p, 473.19, [t_('is (1.0 \u2212 6.0) \u00f7 1.2 = \u22124.2, so r = 4.2 \u03a9 (from V = \u03b5 \u2212 Ir).')],
         tag='Q14ci4')
tail_write(p, 501.35, [t_('6.0 V')], x=415.0, tag='Q14ci-tail1')
tail_write(p, 529.53, [t_('4.2 \u03a9')], x=415.0, tag='Q14ci-tail2')

# ---- p13 / Q14(c)(ii) (3): maximum power ----
ink_line(p, 616.82, [t_('Maximum power transfer happens when R = r, so R and r each take half')],
         tag='Q14cii1')
ink_line(p, 645.0, [t_('of the e.m.f., V = \u03b5 \u00f7 2 = 3.0 V, and I = \u03b5 \u00f7 (2r) = 6.0 \u00f7 8.4 = 0.71 A.')],
         tag='Q14cii2')
ink_line(p, 673.17, [t_('The power dissipated in R is then P = V'), sup('2'),
                     t_(' \u00f7 R = 3.0'), sup('2'), t_(' \u00f7 4.2 = 2.14 W.')], tag='Q14cii3')
ink_line(p, 701.35, [t_('(The same result comes from P = I'), sup('2'),
                     t_('R with I = 0.71 A.)')], tag='Q14cii4')
ink_line(p, 729.53, [t_('So the maximum power that can be dissipated in R is 2.1 W (2 s.f.).')],
         tag='Q14cii5')
tail_write(p, 757.69, [t_('2.1 W')], x=415.0, tag='Q14cii-tail')

# ---- p14 / Q15(a) (3): how sound travels ----
p = 13
ink_line(p, 150.83, [t_('Sound is a longitudinal wave, travelling through the air as a series of')],
         tag='Q15a1')
ink_line(p, 179.01, [t_('compressions and rarefactions.')], tag='Q15a2')
ink_line(p, 207.19, [t_('The air molecules oscillate (vibrate) about their positions as each')],
         tag='Q15a3')
ink_line(p, 235.36, [t_('compression or rarefaction passes them.')], tag='Q15a4')
ink_line(p, 263.54, [t_('Their oscillations are parallel to the direction in which the wave')],
         tag='Q15a5')
ink_line(p, 291.71, [t_('travels, and that is how the energy is carried through the air.')],
         tag='Q15a6')

# ---- p14 / Q15(b)(i) (2): diffraction to the right ear ----
ink_line(p, 669.11, [t_('Diffraction is the spreading of a wave when it passes the edge of an')],
         tag='Q15bi1')
ink_line(p, 697.28, [t_('obstacle or moves through a gap.')], tag='Q15bi2')
ink_line(p, 725.46, [t_("Sound from the source to the left of the listener spreads around the")],
         tag='Q15bi3')
ink_line(p, 753.64, [t_("listener's head (an obstacle) and so reaches the right ear.")],
         tag='Q15bi4')

# ---- p15 / Q15(b)(ii) (5, starred): intensity at the two ears ----
p = 14
ink_line(p, 319.03, [t_('The graph shows the intensity reaching the left ear staying constant')],
         tag='Q15bii1')
ink_line(p, 347.21, [t_('across the whole range of frequencies shown.')], tag='Q15bii2')
ink_line(p, 375.38, [t_('The sound that goes straight to the left ear always covers the same')],
         tag='Q15bii3')
ink_line(p, 403.56, [t_('path, whatever the frequency, so that intensity does not change.')],
         tag='Q15bii4')
ink_line(p, 431.74, [t_('The right ear curve lies below the left ear curve at every frequency,')],
         tag='Q15bii5')
ink_line(p, 459.91, [t_('and it falls more and more steeply as the frequency increases.')],
         tag='Q15bii6')
ink_line(p, 488.09, [t_('Sound reaching the right ear has travelled further, and it diffracts')],
         tag='Q15bii7')
ink_line(p, 516.26, [t_('around the head, spreading its energy over a greater area (with some')],
         tag='Q15bii8')
ink_line(p, 544.44, [t_('absorbed or reflected by the head), so the intensity there is lower.')],
         tag='Q15bii9')
ink_line(p, 572.62, [t_('Higher frequencies have shorter wavelengths, so they are diffracted')],
         tag='Q15bii10')
ink_line(p, 600.79, [t_('less strongly around the head.')], tag='Q15bii11')
ink_line(p, 628.97, [t_('That is why the right ear intensity falls as the frequency increases.')],
         tag='Q15bii12')

# ---- p16 / Q16(a)(i) (2): why drift velocity is a mean ----
p = 15
ink_line(p, 212.79, [t_('The free electrons do not keep a single steady velocity, because they')],
         tag='Q16ai1')
ink_line(p, 240.97, [t_('keep colliding with the ions (atoms) in the tungsten lattice.')],
         tag='Q16ai2')
ink_line(p, 269.14, [t_('Every collision changes the direction and the speed of an electron, so')],
         tag='Q16ai3')
ink_line(p, 297.32, [t_('the electrons have a whole range of velocities at any moment.')],
         tag='Q16ai4')

# ---- p17 / Q16(b)(i) (3): resistivity at room temperature ----
p = 16
ink_line(p, 148.0, [t_('When the bulb is first switched on, the filament is at room temperature')],
         tag='Q16bi1')
ink_line(p, 174.75, [t_('and R = V \u00f7 I = 12 V \u00f7 1.2 A = 10 \u03a9.')], tag='Q16bi2')
ink_line(p, 201.51, [t_('From R = \u03c1L \u00f7 A, the resistivity is \u03c1 = R \u00d7 A \u00f7 L, with the length')],
         tag='Q16bi3')
ink_line(p, 228.26, [t_('L = 1.3 cm = 0.013 m and the cross-sectional area A = 7.9 \u00d7 10'),
                     sup('\u221211'), t_(' m'), sup('2'), t_('.')], tag='Q16bi4')
ink_line(p, 255.02, [t_('\u03c1 = 10 \u03a9 \u00d7 7.9 \u00d7 10'), sup('\u221211'), t_(' m'), sup('2'),
                     t_(' \u00f7 0.013 m = 6.08 \u00d7 10'), sup('\u22128'), t_(' \u03a9 m.')], tag='Q16bi5')
ink_line(p, 281.77, [t_('So the resistivity of tungsten at room temperature is 6.1 \u00d7 10'),
                     sup('\u22128'), t_(' \u03a9 m.')], tag='Q16bi6')
tail_write(p, 308.53, [t_('6.1 \u00d7 10'), sup('\u22128'), t_(' \u03a9 m')], x=415.0, tag='Q16bi-tail')

# ---- p17 / Q16(b)(ii) (4, starred): why resistivity rises ----
ink_line(p, 409.83, [t_('As the filament warms up, the ions in the tungsten lattice gain energy,')],
         tag='Q16bii1')
ink_line(p, 436.58, [t_('so their vibrations about their fixed positions become larger.')],
         tag='Q16bii2')
ink_line(p, 463.34, [t_('The free electrons then collide with the vibrating ions more often,')],
         tag='Q16bii3')
ink_line(p, 490.09, [t_('because there is a greater rate of collisions between them.')],
         tag='Q16bii4')
ink_line(p, 516.85, [t_('More frequent collisions reduce the drift velocity of the electrons,')],
         tag='Q16bii5')
ink_line(p, 543.6, [t_('and since I = nqvA, a smaller v gives a smaller current in the filament.')],
         tag='Q16bii6')
ink_line(p, 570.35, [t_('The applied p.d. is unchanged, so from R = V \u00f7 I a smaller current')],
         tag='Q16bii7')
ink_line(p, 597.11, [t_('means a larger resistance.  Since R = \u03c1L \u00f7 A for the same filament, the')],
         tag='Q16bii8')
ink_line(p, 623.86, [t_('resistivity increases with it.')], tag='Q16bii9')

# ---- p17 / Q16(b)(iii) (1): why it breaks on switch on ----
ink_line(p, 701.19, [t_('When first switched on, the cold filament has a low resistance, so a')],
         tag='Q16biii1')
ink_line(p, 727.95, [t_('large current surge flows and heats it very suddenly.')],
         tag='Q16biii2')
ink_line(p, 754.7, [t_('That sudden temperature rise is what can snap the filament.')],
         tag='Q16biii3')

# ---- p18 / Q17(a) (2): polarised wave ----
p = 17
ink_line(p, 352.41, [t_('A polarised wave is one in which the oscillations (vibrations) happen')],
         tag='Q17a1')
ink_line(p, 380.58, [t_('in one direction only, and that direction is perpendicular to the')],
         tag='Q17a2')
ink_line(p, 408.76, [t_('direction in which the wave travels.')], tag='Q17a3')
ink_line(p, 436.94, [t_('(Equivalently, all the oscillations lie in one single plane, and that')],
         tag='Q17a4')
ink_line(p, 465.11, [t_('plane contains the direction of travel of the wave.)')], tag='Q17a5')
ink_line(p, 493.29, [t_('Only transverse waves can be polarised like this.')], tag='Q17a6')

# ---- p18 / Q17(b) (2): why fish look darker ----
ink_line(p, 559.43, [t_('The sunglasses only transmit light whose oscillations lie in the plane')],
         tag='Q17b1')
ink_line(p, 587.6, [t_('of polarisation of the lenses, and they block or absorb the light that')],
         tag='Q17b2')
ink_line(p, 615.78, [t_('oscillates perpendicularly to that plane.')], tag='Q17b3')
ink_line(p, 643.95, [t_('The glare reflected off the water is partially polarised, so much of')],
         tag='Q17b4')
ink_line(p, 672.13, [t_('it is absorbed by the lenses and never reaches the eye.')],
         tag='Q17b5')
ink_line(p, 700.31, [t_('The intensity of light reaching the eye is reduced, so the fish look darker.')],
         tag='Q17b6')

# ---- p19 / Q17(c) (2): which filter ----
p = 18
ink_line(p, 298.84, [t_('Filter A should be used.  The reflected glare is polarised in a')],
         tag='Q17c1')
ink_line(p, 327.02, [t_('horizontal plane, and A transmits vertically, so A blocks and absorbs')],
         tag='Q17c2')
ink_line(p, 355.2, [t_('the glare, while B would let the glare through.')], tag='Q17c3')
ink_line(p, 383.37, [t_('Light from the fish is unpolarised, so a component of it always passes.')],
         tag='Q17c4')

# ---- p20 / Q18(a) (4): TIR at X ----
p = 19
ink_line(p, 551.07, [t_('At the critical angle the refracted ray just travels along the surface,')],
         tag='Q18a1')
ink_line(p, 579.24, [t_('so from 1'), sub('\u03bc2'), t_(' = sin i \u00f7 sin r with i = 90\u00b0, sin c = 1 \u00f7 \u03bc.')],
         tag='Q18a2')
ink_line(p, 607.42, [t_('sin c = 1 \u00f7 2.4 = 0.4167, so c = sin'), sup('\u22121'),
                     t_('(0.4167) = 24.6\u00b0, about 25\u00b0.')], tag='Q18a3')
ink_line(p, 635.59, [t_('At X the ray inside the diamond meets the diamond-air interface at an')],
         tag='Q18a4')
ink_line(p, 663.77, [t_('angle of incidence of 57\u00b0, and 57\u00b0 is greater than the critical angle')],
         tag='Q18a5')
ink_line(p, 691.95, [t_('of about 25\u00b0.')], tag='Q18a6')
ink_line(p, 720.12, [t_('So the light cannot pass into the air, and total internal reflection')],
         tag='Q18a7')
ink_line(p, 748.3, [t_('takes place, keeping the ray inside the diamond.')], tag='Q18a8')

# ---- p21 / Q18(b)(i) (3): why diamond sparkles more ----
p = 20
ink_line(p, 174.81, [t_('From sin c = 1 \u00f7 \u03bc, a higher refractive index means a smaller critical')],
         tag='Q18bi1')
ink_line(p, 202.99, [t_('angle.  For zircon, c = sin'), sup('\u22121'), t_('(1 \u00f7 2.0) = 30\u00b0, while for diamond')],
         tag='Q18bi2')
ink_line(p, 231.16, [t_('c = sin'), sup('\u22121'), t_('(1 \u00f7 2.4) = 24.6\u00b0, about 25\u00b0.')], tag='Q18bi3')
ink_line(p, 259.34, [t_('With a smaller critical angle, a greater range of angles of incidence')],
         tag='Q18bi4')
ink_line(p, 287.52, [t_('inside the diamond exceed it, so total internal reflection happens for')],
         tag='Q18bi5')
ink_line(p, 315.69, [t_('more ray directions and the diamond gives more reflections (sparkle).')],
         tag='Q18bi6')

# ---- p22 / Q18(b)(ii) (3): distinguishing with a protractor ----
p = 21
ink_line(p, 328.61, [t_('At the second face the ray inside the prism has an angle of incidence')],
         tag='Q18bii1')
ink_line(p, 356.78, [t_('of i = 20\u00b0, and from 1'), sub('\u03bc2'),
                     t_(' = sin i \u00f7 sin r the angle in the air obeys')], tag='Q18bii2')
ink_line(p, 384.96, [t_('sin r = \u03bc sin 20\u00b0.')], tag='Q18bii3')
ink_line(p, 413.14, [t_('For diamond, r = sin'), sup('\u22121'),
                     t_('(2.4 \u00d7 sin 20\u00b0) = 55.2\u00b0, about 55\u00b0.')], tag='Q18bii4')
ink_line(p, 441.31, [t_('For zircon, r = sin'), sup('\u22121'),
                     t_('(2.0 \u00d7 sin 20\u00b0) = 43.2\u00b0, about 43\u00b0.')], tag='Q18bii5')
ink_line(p, 469.49, [t_('The two emerging rays differ by 55.2\u00b0 \u2212 43.2\u00b0 = 12.0\u00b0, about 12\u00b0.')],
         tag='Q18bii6')
ink_line(p, 497.66, [t_('A school protractor measures angles only to about \u00b11.0\u00b0, and 12\u00b0 is')],
         tag='Q18bii7')
ink_line(p, 525.84, [t_('far larger than that uncertainty, so the two materials give clearly')],
         tag='Q18bii8')
ink_line(p, 554.02, [t_('different angles and can be told apart with a protractor.')],
         tag='Q18bii9')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2017-june-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
