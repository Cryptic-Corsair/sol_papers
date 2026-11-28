"""
WPH02/01 January 2017 (P48361A) - solved paper generator, Unit 2 Physics at Work.
House standard of the January 2020 WPH12 paper and the June 2016 WPH02 paper.

Methodology (unchanged):
  * the original Pearson question paper (xtremepapers copy, watermark free) with
    an LXGW WenKai ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (WPH02_01 1701)
    linked with because / so / and, nothing self-invented
  * every number is asserted with code before it is written
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink
"""
import math
import shutil

import fitz

SRC = '/home/z/my-project/work/sources/wph02-2017-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2017-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2017-jan-solved.pdf'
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
assert 'P48361A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Thursday 19 January 2017' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'WPH02' in _all_ms and 'January 2017' in _all_ms
assert len(doc) == 28 and len(ms_doc) == 15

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
MARKS = {11: 6, 12: 6, 13: 7, 14: 9, 15: 9, 16: 12, 17: 10, 18: 11}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 1 + 3 + 2
assert MARKS[12] == 2 + 2 + 2
assert MARKS[13] == 3 + 2 + 2
assert MARKS[14] == 3 + 2 + 4
assert MARKS[15] == 2 + 5 + 2
assert MARKS[16] == 2 + 2 + 3 + 3 + 2
assert MARKS[17] == 5 + 2 + 3
assert MARKS[18] == 4 + 4 + 3
MS_MCQ = {1: 'A', 2: 'D', 3: 'B', 4: 'C', 5: 'C', 6: 'D', 7: 'D', 8: 'D',
          9: 'C', 10: 'B'}
# Q11(b)  R = rho l / A, A = pi r^2
_a11 = 1.2e-6 * 0.50 / 24
assert abs(_a11 - 2.5e-8) < 1e-10
_r11 = math.sqrt(_a11 / math.pi)
assert abs(_r11 - 8.9201e-5) < 1e-8 and round(_r11 * 1e5, 1) == 8.9
_d11 = 2 * _r11
assert abs(_d11 - 1.7841e-4) < 1e-8 and round(_d11 * 1e5, 0) == 18.0
assert round(_d11 * 1e4, 1) == 1.8
# Q11(c)  ratio of lengths
_v11 = 12.0 * 7.16 / 40.0
assert abs(_v11 - 2.148) < 1e-9 and round(_v11, 2) == 2.15
assert round(_v11, 1) == 2.1
# Q12(a)(i)  flux = E / (t A)
_p12 = 4590.0 / 3600.0
assert abs(_p12 - 1.275) < 1e-9
_f12 = _p12 / 0.005
assert abs(_f12 - 255.0) < 1e-9
# Q12(a)(ii)  efficiency
_e12 = 110.0 / 4590.0
assert abs(_e12 - 0.023965) < 1e-6 and round(_e12, 3) == 0.024
assert round(_e12 * 100, 1) == 2.4
# Q14(a)  r = (emf - V) / I
_r14 = (1.79 - 1.72) / 4.20e-6
assert abs(_r14 - 16666.67) < 1.0 and round(_r14, -2) == 16700.0
assert round(_r14, -4) == 20000.0          # about 20 k ohm to 1 s.f.
# Q14(b)  P = I V
_p14 = 4.20e-6 * 1.72
assert abs(_p14 - 7.224e-6) < 1e-9 and round(_p14 * 1e6, 1) == 7.2
# Q15(b)(ii)  lambda = 2 d
_l15 = 2 * 2.3e-7
assert abs(_l15 - 4.6e-7) < 1e-12 and round(_l15 * 1e9, 0) == 460.0
assert 450 <= 460 <= 495                   # blue band of the table
# Q16(b)(ii)  R = V / I per LED
_i16 = 0.015 / 12
assert abs(_i16 - 1.25e-3) < 1e-12
_r16 = 1.9 / _i16
assert abs(_r16 - 1520.0) < 0.5 and 1500 <= _r16 <= 1520
# Q16(c)(i)  E = QV = hf
_e16 = 2.1 * 1.60e-19
assert abs(_e16 - 3.36e-19) < 1e-23
_f16 = _e16 / 6.63e-34
assert abs(_f16 - 5.0679e14) < 1e11 and round(_f16 * 1e-14, 1) == 5.1
# Q17(b)  hf = phi + KE(max)
_hf17 = 6.63e-34 * 1.20e15
assert abs(_hf17 - 7.956e-19) < 1e-22 and round(_hf17 * 1e19, 2) == 7.96
_phi17 = 4.26 * 1.60e-19
assert abs(_phi17 - 6.816e-19) < 1e-22 and round(_phi17 * 1e19, 2) == 6.82
_ke17 = _hf17 - _phi17
assert abs(_ke17 - 1.14e-19) < 1e-22
_vs17 = _ke17 / 1.60e-19
assert abs(_vs17 - 0.7125) < 1e-4 and round(_vs17, 2) == 0.71
# Q18(b)  lidar speed
_dt18 = 3.333e-7 - 3.315e-7
assert abs(_dt18 - 1.8e-9) < 1e-14
_t18 = _dt18 / 2
assert abs(_t18 - 9.0e-10) < 1e-16
_s18 = 3.00e8 * _t18
assert abs(_s18 - 0.27) < 1e-12
_v18 = _s18 / 0.0091
assert abs(_v18 - 29.6703) < 1e-3 and round(_v18, 1) == 29.7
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
    5: [448.65, 476.83, 624.43, 652.61, 680.78],
    6: [174.81, 202.99, 231.16, 259.34],
    7: [436.03, 464.21, 657.05, 685.23],
    8: [112.86, 141.03, 169.21, 197.38, 225.56],
    9: [136.83, 165.01, 193.19, 221.36, 249.54],
    10: [112.86, 141.03, 169.21, 197.38, 225.56, 547.31, 575.49, 603.66,
         631.84, 660.02, 688.19],
    11: [471.13, 499.31, 527.48, 555.66, 654.17, 682.35],
    12: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89],
    14: [337.57, 365.75],
    15: [445.29, 473.47, 501.64, 529.82, 557.99, 586.17, 614.35, 642.52,
         670.7, 698.87, 727.05],
    # page 17 (idx 16) uses 4 of its 5 rows, page 19 (idx 18) all listed
    16: [221.55, 249.72, 277.9, 306.08],
    17: [683.9, 709.24, 734.57, 759.91],
    18: [112.86, 141.03, 169.21, 197.38, 338.07, 366.24, 394.42],
    19: [174.81, 202.99, 231.16, 259.34, 452.0, 480.18, 508.35, 536.53,
         564.71],
    22: [126.86, 155.03, 183.21, 211.38, 239.56, 267.74, 295.91, 324.09,
         352.26, 380.44, 649.77, 677.95, 706.12, 734.3],
    23: [150.85, 179.02, 207.2, 235.37, 263.55, 291.73],
    24: [216.81, 244.99, 273.16, 301.34, 329.52, 357.69, 385.87, 414.04],
    25: [216.81, 244.99, 273.16, 301.34, 329.52, 357.69, 484.2, 512.37,
         540.55, 568.72, 596.9, 625.08, 653.25],
}
TAIL_ROWS = {
    5: [765.3],
    6: [287.5],
    7: [548.73, 769.74],
    11: [766.86],
    18: [450.76],
    19: [315.68],
    23: [319.88],
    25: [385.85],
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
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 0, (200, 200, 500),
     'Infrared radiation is the wave used in fibre optic telecommunication systems, A.  '
     'Microwaves, radio waves and ultrasound are not used in fibre optic telecommunications.'),
    (1, 60.5, [374.4, 398.4, 422.4, 446.4], 3, (280, 376, 545),
     'The vibrating wire produces a transverse wave, and with the wire fixed at both ends '
     'the wave on it is stationary, D.  It is not longitudinal and not progressive.'),
    (1, 60.5, [530.4, 554.4, 578.4, 602.4], 1, (355, 532, 545),
     'A higher frequency gives a shorter wavelength, and a shorter wavelength gives finer '
     'detail in a scan, B.  The pulse duration and the interval between pulses do not '
     'affect the level of detail.'),
    (2, 64.9, [266.4, 290.4, 314.4, 338.4], 2, (215, 268, 545),
     'For total internal reflection the light must meet the boundary from the optically '
     'denser side, so medium 2 has the lower refractive index, the higher wave speed and '
     'the longer wavelength, \u03bb2 > \u03bb1, C.  The frequency does not change across the '
     'boundary, so A and B cannot apply.'),
    (2, 64.9, [494.5, 518.5, 542.5, 566.5], 2, (310, 496, 545),
     'A negative temperature coefficient thermistor has a lower resistance when it is '
     'warmer, so the current in it increases, C.  The source has no internal resistance, '
     'so the p.d. across the thermistor stays equal to the e.m.f., which rules out B and D.'),
    (2, 64.9, [650.5, 674.5, 698.5, 722.5], 3, (200, 652, 545),
     'Time t is an SI base quantity and current I is an SI base quantity, so A, B and C '
     'all include a base quantity.  W, Q and V are all derived quantities, so D includes '
     'none, D.'),
    (3, 60.5, [314.4, 362.4, 410.4, 458.4], 3, (210, 320, 545),
     'The angles x and y are measured from the boundary, not from the normal.  The ray '
     'travels from glass to water, so the angle of incidence is 90\u00b0 \u2212 y and the '
     'angle of refraction is 90\u00b0 \u2212 x, which gives n = sin(90\u00b0 \u2212 y) '
     '\u00f7 sin(90\u00b0 \u2212 x), D.'),
    (3, 60.5, [614.4, 638.4, 662.4, 686.4], 3, (330, 618, 545),
     'The speed of the wave depends only on the medium (the water) and the frequency '
     'depends only on the source, so neither changes at the gap.  With v = f\u03bb the '
     'wavelength is unchanged too, D.'),
    (4, 64.9, [98.4, 122.4, 146.4, 170.4], 2, (290, 100, 545),
     'Points that are in phase are separated by one whole wavelength, C.  Points with the '
     'same displacement need not be one wavelength apart, every point of the wave has the '
     'same amplitude, and points in antiphase are half a wavelength apart.'),
    (4, 64.9, [326.4, 350.5, 374.5, 398.5], 1, (160, 328, 545),
     'The p.d. across each wire is unchanged, so the current in each wire is unchanged, '
     'and from I = nAqv the drift velocity is still v, B.  Only the total current drawn '
     'from the supply doubles.'),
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

# ---- p6 / Q11(a) (1): advantage of the potential divider ----
p = 5
ink_line(p, 448.65, [t_('With the potential divider the p.d. across the component can be reduced all')],
         tag='Q11a')
ink_line(p, 476.83, [t_('the way down to zero, which a variable resistor in series cannot do.')],
         tag='Q11a2')

# ---- p6 / Q11(b) (3): diameter of the wire ----
ink_line(p, 624.43, [t_('R = \u03c1l \u00f7 A, so A = \u03c1l \u00f7 R = (1.2 \u00d7 10'), sup('\u22126'),
                     t_(' \u03a9 m \u00d7 0.50 m) \u00f7 24 \u03a9 = 2.5 \u00d7 10'), sup('\u22128'),
                     t_(' m'), sup('2'), t_('.')], tag='Q11b1')
ink_line(p, 652.61, [t_('A = \u03c0r'), sup('2'), t_(', so r = '), rt('A \u00f7 \u03c0'),
                     t_(' = 8.9 \u00d7 10'), sup('\u22125'), t_(' m.')], tag='Q11b2')
ink_line(p, 680.78, [t_('d = 2r = 2 \u00d7 8.9 \u00d7 10'), sup('\u22125'),
                     t_(' m = 1.78 \u00d7 10'), sup('\u22124'), t_(' m.')], tag='Q11b3')
tail_write(p, 765.3, [t_('1.8 \u00d7 10'), sup('\u22124'), t_(' m')], x=409.0, tag='Q11b-tail')

# ---- p7 / Q11(c) (2): p.d. across 7.16 cm ----
p = 6
ink_line(p, 174.81, [t_('Along a uniform resistance wire the resistance of a length is proportional to')],
         tag='Q11c1')
ink_line(p, 202.99, [t_('that length, so the p.d. across a length is proportional to the length too.')],
         tag='Q11c2')
ink_line(p, 231.16, [t_('V = 12.0 V \u00d7 7.16 cm \u00f7 40.0 cm = 2.148 V.')], tag='Q11c3')
ink_line(p, 259.34, [t_('So the p.d. across 7.16 cm of the wire is 2.1 V (to 2 s.f.).')], tag='Q11c4')
tail_write(p, 287.5, [t_('2.1 V')], x=409.0, tag='Q11c-tail')

# ---- p8 / Q12(a)(i) (2): radiation flux ----
p = 7
ink_line(p, 436.03, [t_('Energy arriving per second = E \u00f7 t = 4590 J \u00f7 (60 \u00d7 60 s) = 1.275 W.')],
         tag='Q12ai1')
ink_line(p, 464.21, [t_('Radiation flux = power \u00f7 area = 1.275 W \u00f7 5.00 \u00d7 10'), sup('\u22123'),
                     t_(' m'), sup('2'), t_(' = 255 W m'), sup('\u22122'), t_('.')], tag='Q12ai2')
tail_write(p, 548.73, [t_('255 W m'), sup('\u22122')], x=409.0, tag='Q12ai-tail')

# ---- p8 / Q12(a)(ii) (2): efficiency ----
ink_line(p, 657.05, [t_('Efficiency = useful energy out \u00f7 total energy in = 110 J \u00f7 4590 J = 0.024.')],
         tag='Q12aii1')
ink_line(p, 685.23, [t_('As a percentage that is 0.024 \u00d7 100 = 2.4%.')], tag='Q12aii2')
tail_write(p, 769.74, [t_('2.4 %')], x=409.0, tag='Q12aii-tail')

# ---- p9 / Q12(b) (2): why not viable in a full sized car ----
p = 8
ink_line(p, 112.86, [t_('The efficiency of the arrangement is very low (about 2.4%), so most of the')],
         tag='Q12b1')
ink_line(p, 141.03, [t_('light energy is wasted and a full sized car needs far more power than this.')],
         tag='Q12b2')
ink_line(p, 169.21, [t_('The solar cell also needs bright light, so the car would not work in low')],
         tag='Q12b3')
ink_line(p, 197.38, [t_('light conditions, and the time to produce enough gas would be very long.')],
         tag='Q12b4')
ink_line(p, 225.56, [t_('Storing enough hydrogen and oxygen gas on board would be difficult as well.')],
         tag='Q12b5')

# ---- p10 / Q13(a) (3): unpolarised vs polarised ----
p = 9
ink_line(p, 136.83, [t_('Unpolarised light has oscillations (vibrations) in all planes that contain the')],
         tag='Q13a1')
ink_line(p, 165.01, [t_('direction of travel of the light.')], tag='Q13a2')
ink_line(p, 193.19, [t_('Polarised light has oscillations in one single plane only.')], tag='Q13a3')
ink_line(p, 221.36, [t_('That single plane contains the direction in which the light travels, so the')],
         tag='Q13a4')
ink_line(p, 249.54, [t_('oscillations are perpendicular to the direction of energy transfer.')], tag='Q13a5')

# ---- p11 / Q13(b)(i) (2): why Photograph 2 is dark ----
p = 10
ink_line(p, 112.86, [t_('The first filter polarises the light, so after it all the light oscillates in one')],
         tag='Q13bi1')
ink_line(p, 141.03, [t_('plane only.')], tag='Q13bi2')
ink_line(p, 169.21, [t_('The second filter has been rotated through 90\u00b0, so its transmission axis is')],
         tag='Q13bi3')
ink_line(p, 197.38, [t_('perpendicular to the plane of the polarised light.')], tag='Q13bi4')
ink_line(p, 225.56, [t_('No component of the light then lies along that axis, so all of the light is')],
         tag='Q13bi5')
ink_line(p, 253.74, [t_('absorbed and none is transmitted, which is why Photograph 2 is dark.')], tag='Q13bi6')

# ---- p11 / Q13(b)(ii) (2): stretched plastic pattern ----
ink_line(p, 547.31, [t_('The stretched plastic changes (rotates) the plane of polarisation of the light')],
         tag='Q13bii1')
ink_line(p, 575.49, [t_('passing through it.')], tag='Q13bii2')
ink_line(p, 603.66, [t_('The light reaching the second filter is then no longer crosswise to its')],
         tag='Q13bii3')
ink_line(p, 631.84, [t_('transmission axis, so a component of the light lies along that axis and can')],
         tag='Q13bii4')
ink_line(p, 660.02, [t_('be transmitted through the plastic and the second filter, which gives the')],
         tag='Q13bii5')
ink_line(p, 688.19, [t_('bright pattern in Photograph 3.')], tag='Q13bii6')

# ---- p12 / Q14(a) (3): show r is about 20 k ohm ----
p = 11
ink_line(p, 471.13, [t_('The e.m.f. equals the sum of the p.d.s round the circuit, so \u03b5 = V + Ir.')],
         tag='Q14a1')
ink_line(p, 499.31, [t_('1.79 V = 1.72 V + (4.20 \u00d7 10'), sup('\u22126'), t_(' A) \u00d7 r')], tag='Q14a2')
ink_line(p, 527.48, [t_('r = (1.79 V \u2212 1.72 V) \u00f7 4.20 \u00d7 10'), sup('\u22126'),
                     t_(' A = 16 700 \u03a9')], tag='Q14a3')
ink_line(p, 555.66, [t_('That is 2 \u00d7 10'), sup('4'),
                     t_(' \u03a9 to 1 s.f., so the internal resistance is about 20 k\u03a9.')], tag='Q14a4')

# ---- p12 / Q14(b) (2): output power ----
ink_line(p, 654.17, [t_('The output power delivered to the clock is P = I \u00d7 V with the p.d. across the')],
         tag='Q14b1')
ink_line(p, 682.35, [t_('clock, so P = 4.20 \u00d7 10'), sup('\u22126'), t_(' A \u00d7 1.72 V = 7.2 \u00d7 10'),
                     sup('\u22126'), t_(' W.')], tag='Q14b2')
tail_write(p, 766.86, [t_('7.2 \u00d7 10'), sup('\u22126'), t_(' W')], x=409.0, tag='Q14b-tail')

# ---- p13 / Q14(c) (4): suitability of the voltmeter method ----
p = 12
ink_line(p, 150.83, [t_('The resistance of the voltmeter, 1.0 \u00d7 10'), sup('7'),
                     t_(' \u03a9, is very large compared with the')], tag='Q14c1')
ink_line(p, 179.01, [t_('internal resistance of the cell (about 1.7 \u00d7 10'), sup('4'),
                     t_(' \u03a9), so R >> r.')], tag='Q14c2')
ink_line(p, 207.19, [t_('The current through the voltmeter is then very small.')], tag='Q14c3')
ink_line(p, 235.36, [t_('The lost volts across the internal resistance, Ir, are very small too (almost')],
         tag='Q14c4')
ink_line(p, 263.54, [t_('zero).')], tag='Q14c5')
ink_line(p, 291.71, [t_('So the voltmeter reading V is very close to the e.m.f. (from \u03b5 = V + Ir,')],
         tag='Q14c6')
ink_line(p, 319.89, [t_('V \u2248 \u03b5), which makes the method suitable.')], tag='Q14c7')

# ---- p15 / Q15(a) (2): principle of superposition ----
p = 14
ink_line(p, 337.57, [t_('When two (or more) waves meet at a point, they superpose, and the resultant')],
         tag='Q15a1')
ink_line(p, 365.75, [t_('displacement is the sum of the individual displacements of the waves.')],
         tag='Q15a2')

# ---- p16 / Q15(b)(i) (5, starred): why some wavelengths survive ----
p = 15
ink_line(p, 445.29, [t_('Light reflected from ridge X and light reflected from ridge Y travel different')],
         tag='Q15bi1')
ink_line(p, 473.47, [t_('distances, so the two reflected waves have a path difference between them.')],
         tag='Q15bi2')
ink_line(p, 501.64, [t_('Where the path difference is a whole number of wavelengths (n\u03bb), the two')],
         tag='Q15bi3')
ink_line(p, 529.82, [t_('waves arrive in phase and superpose constructively.')], tag='Q15bi4')
ink_line(p, 557.99, [t_('Constructive interference gives a resultant of maximum (large) amplitude, so')],
         tag='Q15bi5')
ink_line(p, 586.17, [t_('that wavelength is observed strongly.')], tag='Q15bi6')
ink_line(p, 614.35, [t_('Where the path difference is (n + \u00bd)\u03bb, the waves arrive in antiphase and')],
         tag='Q15bi7')
ink_line(p, 642.52, [t_('superpose destructively, giving a resultant of zero (or almost zero) amplitude.')],
         tag='Q15bi8')
ink_line(p, 670.7, [t_('That wavelength is not observed at all.')], tag='Q15bi9')
ink_line(p, 698.87, [t_('The condition depends on the wavelength, so only the wavelengths that meet the')],
         tag='Q15bi10')
ink_line(p, 727.05, [t_('constructive condition are seen strongly and the rest are cancelled.')], tag='Q15bi11')

# ---- p17 / Q15(b)(ii) (2): show the colour is blue ----
p = 16
ink_line(p, 221.55, [t_('For constructive interference the path difference 2d must be a whole number of')],
         tag='Q15bii1')
ink_line(p, 249.72, [t_('wavelengths, so \u03bb = 2d = 2 \u00d7 2.3 \u00d7 10'), sup('\u22127'),
                     t_(' m = 4.6 \u00d7 10'), sup('\u22127'), t_(' m = 460 nm.')], tag='Q15bii2')
ink_line(p, 277.9, [t_('460 nm falls inside the blue band of the table (450 nm to 495 nm), so the')],
         tag='Q15bii3')
ink_line(p, 306.08, [t_('colour observed would be blue, as stated.')], tag='Q15bii4')

# ---- p18 / Q16(a) (2): why the graph shows LEDs ----
p = 17
ink_line(p, 683.9, [t_('The current is zero until a threshold p.d. is reached, which is the behaviour of a')],
         tag='Q16a1')
ink_line(p, 709.24, [t_('diode (the resistance is effectively infinite at small p.d.s).')], tag='Q16a2')
ink_line(p, 734.57, [t_('A filament bulb would carry a current from zero p.d. and its resistance would')],
         tag='Q16a3')
ink_line(p, 759.91, [t_('increase as it warms, giving a gradually rising curve instead.')], tag='Q16a4')

# ---- p19 / Q16(b)(i) (2): distribution of readings ----
p = 18
ink_line(p, 112.86, [t_('The readings are not taken at regular intervals of potential difference, they')],
         tag='Q16bi1')
ink_line(p, 141.03, [t_('are clustered more closely where the current starts to rise quickly.')], tag='Q16bi2')
ink_line(p, 169.21, [t_('That gives enough points in the fast changing region to draw an accurate')],
         tag='Q16bi3')
ink_line(p, 197.38, [t_('curved line of best fit, and to pin down the threshold p.d.')], tag='Q16bi4')

# ---- p19 / Q16(b)(ii) (3): resistance of one LED ----
ink_line(p, 338.07, [t_('The 12 LEDs are identical and in parallel, so each one carries I = 15 mA \u00f7 12')],
         tag='Q16bii1')
ink_line(p, 366.24, [t_('= 1.25 mA.')], tag='Q16bii2')
ink_line(p, 394.42, [t_('From the graph the p.d. across one LED at 1.25 mA is about 1.9 V, so')],
         tag='Q16bii3')
ink_line(p, 422.6, [t_('R = V \u00f7 I = 1.9 V \u00f7 1.25 \u00d7 10'), sup('\u22123'), t_(' A = 1520 \u03a9.')],
         tag='Q16bii4')
tail_write(p, 450.76, [t_('1520 \u03a9')], x=409.0, tag='Q16bii-tail')

# ---- p20 / Q16(c)(i) (3): frequency of the orange light ----
p = 19
ink_line(p, 174.81, [t_('Work done on each electron by the applied p.d. is W = QV = 1.60 \u00d7 10'), sup('\u221219')],
         tag='Q16ci1')
ink_line(p, 202.99, [t_('C \u00d7 2.1 V = 3.36 \u00d7 10'), sup('\u221219'), t_(' J.')], tag='Q16ci2')
ink_line(p, 231.16, [t_('That energy becomes the photon energy, and E = hf.')], tag='Q16ci3')
ink_line(p, 259.34, [t_('f = E \u00f7 h = 3.36 \u00d7 10'), sup('\u221219'), t_(' J \u00f7 6.63 \u00d7 10'),
                     sup('\u221234'), t_(' J s = 5.1 \u00d7 10'), sup('14'), t_(' Hz.')], tag='Q16ci4')
tail_write(p, 315.68, [t_('5.1 \u00d7 10'), sup('14'), t_(' Hz')], x=409.0, tag='Q16ci-tail')

# ---- p20 / Q16(c)(ii) (2): limited frequencies from sodium ----
ink_line(p, 452.0, [t_('The electrons in sodium atoms can only have certain discrete energies (they')],
         tag='Q16cii1')
ink_line(p, 480.18, [t_('exist in energy levels).')], tag='Q16cii2')
ink_line(p, 508.35, [t_('A photon is emitted when an electron falls from one level to another, and its')],
         tag='Q16cii3')
ink_line(p, 536.53, [t_('frequency is fixed by the energy difference between the levels (E = hf).')],
         tag='Q16cii4')
ink_line(p, 564.71, [t_('Only certain energy differences are possible, so only certain frequencies can')],
         tag='Q16cii5')
ink_line(p, 592.88, [t_('be emitted.')], tag='Q16cii6')

# ---- p23 / Q17(a)(i) (5, starred): current and stopping potential ----
p = 22
ink_line(p, 126.86, [t_('Each photon carries energy E = hf, and here the photon energy is greater than')],
         tag='Q17ai1')
ink_line(p, 155.03, [t_('the work function of the metal.')], tag='Q17ai2')
ink_line(p, 183.21, [t_('So electrons are emitted from the surface of the metal.')], tag='Q17ai3')
ink_line(p, 211.38, [t_('With Q positive the emitted electrons are attracted and accelerated towards')],
         tag='Q17ai4')
ink_line(p, 239.56, [t_('Q, so they reach it and their flow is registered as a current.')], tag='Q17ai5')
ink_line(p, 267.74, [t_('With Q negative the electrons are repelled (decelerated) as they cross the')],
         tag='Q17ai6')
ink_line(p, 295.91, [t_('tube, so an electron needs enough kinetic energy to reach Q.')], tag='Q17ai7')
ink_line(p, 324.09, [t_('As the reverse p.d. is made larger, fewer electrons have sufficient energy to')],
         tag='Q17ai8')
ink_line(p, 352.26, [t_('get across.  At the stopping potential V'), sub('S'),
                     t_(' even the most energetic')], tag='Q17ai9')
ink_line(p, 380.44, [t_('electrons fall short, so none of them reaches Q and the current is zero.')],
         tag='Q17ai10')

# ---- p23 / Q17(a)(ii) (2): intensity 2I ----
ink_line(p, 649.77, [t_('Intensity is related to the number of photons arriving per second, so doubling')],
         tag='Q17aii1')
ink_line(p, 677.95, [t_('the intensity doubles the number of photons per second (each photon has the')],
         tag='Q17aii2')
ink_line(p, 706.12, [t_('same energy).')], tag='Q17aii3')
ink_line(p, 734.3, [t_('Twice as many photoelectrons are emitted per second, so the current at')],
         tag='Q17aii4')
ink_line(p, 762.47, [t_('positive p.d.s is doubled.')], tag='Q17aii5')

# ---- p24 / Q17(b) (3): value of VS ----
p = 23
ink_line(p, 150.85, [t_("Einstein's photoelectric equation is hf = \u03c6 + \u00bdmv"), sup('2'),
                     sub('max'), t_(', so \u00bdmv'), sup('2'), sub('max'),
                     t_(' = hf \u2212 \u03c6.')], tag='Q17b1')
ink_line(p, 179.02, [t_('hf = 6.63 \u00d7 10'), sup('\u221234'), t_(' J s \u00d7 1.20 \u00d7 10'),
                     sup('15'), t_(' Hz = 7.96 \u00d7 10'), sup('\u221219'), t_(' J.')], tag='Q17b2')
ink_line(p, 207.2, [t_('\u03c6 = 4.26 eV = 4.26 \u00d7 1.60 \u00d7 10'), sup('\u221219'),
                    t_(' J = 6.82 \u00d7 10'), sup('\u221219'), t_(' J.')], tag='Q17b3')
ink_line(p, 235.37, [t_('\u00bdmv'), sup('2'), sub('max'), t_(' = 7.96 \u00d7 10'), sup('\u221219'),
                     t_(' J \u2212 6.82 \u00d7 10'), sup('\u221219'), t_(' J = 1.14 \u00d7 10'),
                     sup('\u221219'), t_(' J.')], tag='Q17b4')
ink_line(p, 263.55, [t_('At the stopping potential, eV'), sub('S'), t_(' = \u00bdmv'), sup('2'),
                     sub('max'), t_(', so V'), sub('S')], tag='Q17b5')
ink_line(p, 291.73, [t_('= 1.14 \u00d7 10'), sup('\u221219'), t_(' J \u00f7 1.60 \u00d7 10'),
                     sup('\u221219'), t_(' C = 0.71 V.')], tag='Q17b6')
tail_write(p, 319.88, [t_('0.71 V')], x=418.0, tag='Q17b-tail')

# ---- p25 / Q18(a) (4): radar Doppler ----
p = 24
ink_line(p, 216.81, [t_('The microwaves reflected from the moving car are Doppler shifted.')], tag='Q18a1')
ink_line(p, 244.99, [t_('When the car travels towards the gun, each successive wavefront is reflected')],
         tag='Q18a2')
ink_line(p, 273.16, [t_('from a shorter distance, so the detected wavelength is smaller and the')],
         tag='Q18a3')
ink_line(p, 301.34, [t_('detected frequency is higher than the 40 GHz emitted.')], tag='Q18a4')
ink_line(p, 329.52, [t_('When the car travels away, the reflected wavefronts are stretched out, so the')],
         tag='Q18a5')
ink_line(p, 357.69, [t_('detected wavelength is larger and the detected frequency is lower.')], tag='Q18a6')
ink_line(p, 385.87, [t_('The faster the car moves, the greater the change in frequency, so the size of')],
         tag='Q18a7')
ink_line(p, 414.04, [t_('the frequency shift measures the speed of the car.')], tag='Q18a8')

# ---- p26 / Q18(b) (4): lidar speed ----
p = 25
ink_line(p, 216.81, [t_('The difference in the two return times is \u0394t = 3.333 \u00d7 10'), sup('\u22127'),
                     t_(' s \u2212 3.315 \u00d7 10'), sup('\u22127'), t_(' s')], tag='Q18b1')
ink_line(p, 244.99, [t_('= 1.8 \u00d7 10'), sup('\u22129'), t_(' s.')], tag='Q18b2')
ink_line(p, 273.16, [t_('That is the extra time for the light to travel to the car and back, so the')],
         tag='Q18b3')
ink_line(p, 301.34, [t_('extra distance to the car uses half of it (factor of 2), t = 9 \u00d7 10'),
                     sup('\u221210'), t_(' s.')], tag='Q18b4')
ink_line(p, 329.52, [t_('Extra distance = c \u00d7 t = 3.00 \u00d7 10'), sup('8'),
                     t_(' m s'), sup('\u22121'), t_(' \u00d7 9 \u00d7 10'), sup('\u221210'),
                     t_(' s = 0.27 m.')], tag='Q18b5')
ink_line(p, 357.69, [t_('The car covers that 0.27 m in 0.0091 s, so v = s \u00f7 t = 0.27 m \u00f7 0.0091 s')],
         tag='Q18b6')
tail_write(p, 385.85, [t_('29.7 m s'), sup('\u22121')], x=418.0, tag='Q18b-tail')

# ---- p26 / Q18(c) (3): why lidar suits nearby vehicles ----
ink_line(p, 484.2, [t_('Lidar uses infrared radiation, which has a much shorter wavelength than the')],
         tag='Q18c1')
ink_line(p, 512.37, [t_('microwaves used by radar speed guns.')], tag='Q18c2')
ink_line(p, 540.55, [t_('The shorter the wavelength, the less the beam diffracts (spreads out) as it')],
         tag='Q18c3')
ink_line(p, 568.72, [t_('travels, so the lidar beam stays narrow and can be aimed accurately at one')],
         tag='Q18c4')
ink_line(p, 596.9, [t_('particular vehicle.')], tag='Q18c5')
ink_line(p, 625.08, [t_('A radar beam spreads out much more, so it is more likely to pick up reflections')],
         tag='Q18c6')
ink_line(p, 653.25, [t_('from other nearby cars and record speeds of vehicles that were never targeted.')],
         tag='Q18c7')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2017-jan-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
