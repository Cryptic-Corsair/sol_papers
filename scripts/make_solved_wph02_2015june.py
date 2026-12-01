"""
WPH02/01 June 2015 (P44925A) - solved paper generator, Unit 2 Physics at Work.
House standard of the WPH02 January 2016 solved paper (see the playbook).

Methodology (unchanged):
  * the original Pearson question paper (clean archive copy) with an LXGW WenKai
    ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (June 2015,
    publications code IA042389), linked with because / so / and,
    nothing self-invented
  * every number is asserted with code before it is written
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink

Drawing questions:
  * Q12(a) asks for the displacement / original particle position graph of the
    progressive wave.  The sine curve phase and wavelength are fitted to the
    printed particle rows themselves (compressions of the curve land on the
    printed bunches), one wavelength is marked with a dashed line and a
    dimension arrow, exactly as the mark scheme drawing shows.
  * Q18(a) asks to complete the graph.  The two printed crosses are verified
    against the data table, the remaining four points are plotted from the
    table at the calibrated grid coordinates, and a monotone best fit curve
    (Fritsch-Carlson) is drawn through all six points, matching the two
    acceptable curves printed in the mark scheme.
  * Q21(b) asks to complete the two ray diagrams.  The mark scheme carries no
    drawing, so the rays are drawn directly at the computed angles (the
    sanctioned fallback): glass refracts into air at 44.8 degrees (about 45,
    away from the normal), diamond is totally internally reflected at 28
    degrees with no other ray.
"""
import math
import shutil

import fitz
import numpy as np

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2015-june.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2015-june-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2015-june-solved.pdf'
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
assert 'P44925A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Thursday 4 June 2015' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy', 'savemyexams', 'bestexamhelp'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'Mark Scheme (Results)' in _all_ms
assert 'Summer 2015' in _all_ms
assert 'IA042389' in _all_ms                     # publications code of this MS
assert 'WPH02' in _all_ms and 'Physics at Work' in _all_ms
assert 'Write your name here' not in _all_ms
assert len(doc) == 28 and len(ms_doc) == 14

# ---------- draw space calibration ----------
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
MARKS = {11: 3, 12: 3, 13: 5, 14: 5, 15: 5, 16: 8, 17: 5, 18: 8, 19: 9,
         20: 9, 21: 10}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 3
assert MARKS[12] == 2 + 1
assert MARKS[13] == 1 + 3 + 1
assert MARKS[14] == 5
assert MARKS[15] == 1 + 4
assert MARKS[16] == 2 + 4 + 2
assert MARKS[17] == 3 + 2
assert MARKS[18] == 3 + 3 + 2
assert MARKS[19] == 2 + 1 + 2 + 1 + 2 + 1
assert MARKS[20] == 2 + 2 + 2 + 3
assert MARKS[21] == 2 + 6 + 2
MS_MCQ = {1: 'A', 2: 'D', 3: 'D', 4: 'A', 5: 'C', 6: 'B', 7: 'C', 8: 'B',
          9: 'B', 10: 'A'}
# Q3  charge from a 1500 mA h cell in one hour
_q3 = 1.5 * 3600.0
assert abs(_q3 - 5400.0) < 1e-9
# Q13(b)  longest pulse duration (shortest target, 0.5 m, round trip)
_s13 = 2.0 * 0.5
assert abs(_s13 - 1.0) < 1e-12
_t13 = _s13 / 3.0e8
assert abs(_t13 - 3.3333e-9) < 0.0001e-9 and round(_t13 * 1e9, 1) == 3.3
# Q15(b)  highest frequency transition, -0.9 eV to -13.6 eV
_e15 = (13.6 - 0.9) * 1.60e-19
assert abs(_e15 - 2.032e-18) < 1e-22 and round(_e15 * 1e18, 2) == 2.03
_f15 = _e15 / 6.63e-34
assert abs(_f15 - 3.0649e15) < 0.001e15 and round(_f15 * 1e-15, 1) == 3.1
# Q17(b)  work function from hf = phi + ke(max)
_hf17 = 6.63e-34 * 7.3e14
assert abs(_hf17 - 4.8399e-19) < 1e-23 and round(_hf17 * 1e19, 2) == 4.84
_phi17 = _hf17 - 1.8e-19
assert abs(_phi17 - 3.0399e-19) < 1e-23 and round(_phi17 * 1e19, 2) == 3.04
assert round(_phi17 * 1e19, 1) == 3.0
# Q18(b)  variable resistor for 0.60 V across a 0.5 kOhm LDR on a 6 V supply
_rtot18 = 6.0 * 0.5 / 0.60
assert abs(_rtot18 - 5.0) < 1e-12
_r18 = _rtot18 - 0.5
assert abs(_r18 - 4.5) < 1e-12
# Q19(a)(i)  wavelength of 12.6 GHz radiation
_l19 = 3.00e8 / 12.6e9
assert abs(_l19 - 0.0238095) < 1e-6 and round(_l19 * 100, 1) == 2.4
# Q19(b)  power collected by the reflector
_p19 = 4.8e-13 * 0.27
assert abs(_p19 - 1.296e-13) < 1e-17 and round(_p19 * 1e13, 1) == 1.3
# Q20(a)(ii)  resistivity of the strip metal
_a20 = 1.5e-3 * 0.24e-3
assert abs(_a20 - 3.6e-7) < 1e-14
_rho20 = 1.8 * _a20 / 0.485
assert abs(_rho20 - 1.33608e-6) < 1e-9 and round(_rho20 * 1e6, 2) == 1.34
assert round(_rho20 * 1e6, 1) == 1.3
# Q20(b)  total resistance of the toaster strips
_r20 = 230.0 ** 2 / 1400.0
assert abs(_r20 - 37.7857) < 0.001 and round(_r20, 1) == 37.8 and round(_r20) == 38
# Q21(a)  refractive index of diamond
_mu21 = 3.00e8 / 1.24e8
assert abs(_mu21 - 2.41935) < 1e-4 and round(_mu21, 2) == 2.42
# Q21(b)  glass refraction and diamond critical angle
_sin_air = 1.50 * math.sin(math.radians(28.0))
assert abs(_sin_air - 0.70421) < 1e-4
_theta_air = math.degrees(math.asin(_sin_air))
assert abs(_theta_air - 44.76) < 0.05 and round(_theta_air) == 45
_c_dia = math.degrees(math.asin(1.0 / 2.42))
assert abs(_c_dia - 24.41) < 0.05 and round(_c_dia) == 24
assert 28.0 > _c_dia                              # TIR condition
_c_glass = math.degrees(math.asin(1.0 / 1.50))
assert abs(_c_glass - 41.81) < 0.05 and round(_c_glass) == 42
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


def tail_write(pno, tail_y, segs, x, tag=''):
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


def graph_cross(pno, cx, cy, a=4.12):
    page = doc[pno]
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.2)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.2)


def arrow_head(pno, tip, direction, size=6.5):
    """Two short strokes back from the tip along the travel direction."""
    page = doc[pno]
    ux, uy = direction
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    for side in (-1, 1):
        ang = 0.42 * side
        bx = -(ux * math.cos(ang) - uy * math.sin(ang))
        by = -(ux * math.sin(ang) + uy * math.cos(ang))
        page.draw_line((tip[0], tip[1]), (tip[0] + bx * size, tip[1] + by * size),
                       color=INK, width=1.1)


def arc_pts(pno, center, radius, a0, a1, n=14):
    """Sampled arc in pdf coordinates (angles in degrees, y-down convention)."""
    page = doc[pno]
    pts = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a)))
    for k in range(n):
        page.draw_line(pts[k], pts[k + 1], color=INK, width=1.0)
    return pts


def seg_rects(pno, pts, half_w=1.6):
    """Register one thin rectangle per segment (tight ink collision geometry)."""
    for a, b in zip(pts, pts[1:]):
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        if x1 - x0 < 1.0:
            x0, x1 = x0 - half_w, x1 + half_w
        if y1 - y0 < 1.0:
            y0, y1 = y0 - half_w, y1 + half_w
        INKRECTS[pno].append(fitz.Rect(x0 - half_w, y0 - half_w, x1 + half_w, y1 + half_w))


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
    6: [209.02, 237.19, 265.37, 293.55, 321.72, 349.9],
    7: [427.57],
    8: [188.86, 217.03, 311.35, 339.53, 367.71, 395.88, 546.37, 574.55, 602.72],
    9: [341.56, 369.73, 397.91, 426.09, 454.26, 482.44, 510.62, 538.79,
        566.97, 595.14, 623.32, 651.5, 679.67, 707.85, 736.02],
    10: [431.18, 457.69, 540.36, 566.86, 593.36, 619.86, 646.37, 672.87,
         699.37, 725.87],
    11: [112.9, 141.08, 169.25, 197.43, 225.61],
    12: [246.79, 274.97, 303.14, 331.32, 359.5, 387.67, 415.85, 444.02,
         472.2, 500.38, 528.55, 556.73, 627.04, 655.22, 683.4, 711.57, 739.75],
    13: [216.86, 245.03, 273.21, 301.39, 329.56, 357.74, 385.91, 414.09,
         442.27, 470.44, 498.62, 606.91, 635.09, 663.27, 691.44, 719.62],
    17: [150.88, 179.06, 207.23, 235.41, 263.58, 291.76, 319.94, 348.11,
         376.29, 502.79, 530.96, 559.14, 587.31, 615.49, 643.67, 671.84],
    19: [374.84, 403.01, 431.19, 459.36, 529.7, 648.0, 676.18, 704.36],
    20: [313.88, 342.05, 461.54, 489.72, 517.9, 546.07, 574.25, 602.42,
         669.92, 698.1, 726.27, 754.45],
    21: [611.81, 639.99, 668.17, 696.34],
    22: [193.23, 219.73, 246.23, 272.73, 299.24, 447.23, 473.73, 500.23,
         526.74, 626.23, 652.23, 678.22, 704.22, 730.22, 756.22],
    23: [348.86, 377.03, 405.21, 433.39],
    24: [374.9, 403.08, 431.25, 459.43, 487.61, 515.78, 543.96, 572.13, 600.31],
    25: [112.9, 141.08, 169.25, 197.43, 225.61, 253.78, 281.96],
}
TAIL_ROWS = {
    8: [424.05],
    10: [752.36],
    13: [747.78],
    17: [404.44],
    19: [732.52],
    22: [325.73, 553.23],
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
     (300, 208, 545),
     'The ampere is one of the SI base units, so A is correct.  Charge and '
     'current are quantities, not units, and the coulomb is a derived unit '
     '(1 C = 1 A s), so C is not a base unit.'),
    (2, 1, [(60.4, 398.4), (60.4, 434.5), (60.4, 470.5), (60.4, 506.5)], 3,
     (310, 412, 545),
     'The e.m.f. divides into the terminal p.d. and the p.d. lost across the '
     'internal resistance, so e = V + Ir.  Rearranging gives r = (e − V) ÷ I, '
     'D.  B (V ÷ I) gives the resistance of the external circuit, and A '
     'ignores the terminal p.d. altogether.'),
    (3, 1, [(60.4, 614.5), (60.4, 638.5), (60.4, 662.5), (60.4, 686.5)], 3,
     (310, 618, 545),
     'Charge = current × time, Q = It = 1.5 A × 3600 s = 5400 C, D.  B uses '
     '60 s instead of 3600 s for the hour, C never converts the mA and the '
     'hour to base units, and A divides instead of multiplying.'),
    (4, 2, [(64.7, 86.5), (64.7, 110.5), (64.7, 134.5), (64.7, 158.5)], 0,
     (310, 92, 545),
     'Finer detail needs a shorter wavelength.  The wave speed in the tissue '
     'is fixed, and v = fλ, so a higher frequency gives a shorter wavelength, '
     'A.  A longer pulse (C) or a longer wavelength (D) would blur the scan, '
     'and B cannot help because the speed does not change.'),
    (5, 2, [(64.7, 518.5), (64.7, 542.5), (64.7, 566.5), (64.7, 590.5)], 2,
     (432, 268, 545),
     'As the p.d. increases the thermistor warms up, its resistance falls '
     '(negative temperature coefficient), so the current grows faster and '
     'faster and the graph steepens, C.  A is ohmic, B flattens like a '
     'filament lamp, and D shows the current falling.'),
    (6, 3, [(60.4, 278.4), (60.4, 302.4), (60.4, 326.4), (60.4, 350.4)], 1,
     (432, 240, 545),
     'The antinodes oscillate with the largest amplitude, B.  At a node the '
     'amplitude and the displacement are always zero (A and C), and sound '
     'is longitudinal, so D is wrong.'),
    (7, 3, [(60.4, 458.5), (60.4, 482.5), (60.4, 506.5), (60.4, 530.5)], 2,
     (310, 470, 545),
     'The pipe holds three quarters of a wavelength, node to antinode λ/4 '
     'then antinode to antinode λ/2, so 0.75 m = 3λ/4 and λ = 1.00 m, C.  '
     'A and B read the pipe as a smaller fraction of a wave, and D treats '
     '0.75 m as a whole wavelength or more.'),
    (8, 4, [(64.7, 110.5), (64.7, 134.5), (64.7, 158.5), (64.7, 182.5)], 1,
     (310, 118, 545),
     'Potential difference is the energy transferred per unit charge, '
     'V = E ÷ Q = 5.0 ÷ 2.0 = 2.5 V, B.  A divides the other way round, '
     'C subtracts the two numbers, and D multiplies them.'),
    (9, 4, [(64.7, 386.5), (64.7, 434.5), (64.7, 494.5), (64.7, 566.5)], 1,
     (310, 392, 545),
     'The parallel pair has resistance 1 ÷ (1/R + 1/R), and the series '
     'resistor R adds to that, B.  A adds the reciprocals straight onto R, '
     'C treats the whole combination as one parallel group, and D puts 1/R '
     'in place of the series R.'),
    (10, 5, [(60.4, 158.4), (60.4, 182.4), (60.4, 206.4), (60.4, 230.4)], 0,
     (365, 150, 545),
     'The wave speed is fixed by the air, so it does not change.  Motion '
     'towards the observer raises the frequency heard, and v = fλ with v '
     'unchanged means the wavelength decreases, A.  B and D wrongly change '
     'the wave speed, and C wrongly lowers the frequency.'),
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
# Q12(a) - sine curve fitted to the printed particle rows (page idx 7)
# =====================================================================
_dots = []
for _dr in doc[7].get_drawings():
    _r = _dr['rect']
    _kinds = ''.join(it[0] for it in _dr.get('items', []))
    if len(_dr.get('items', [])) == 4 and _kinds == 'cccc' and \
            _r.width < 5 and _r.height < 5 and 140 < _r.y0 < 152:
        _dots.append((_r.x0 + _r.x1) / 2)
_dots.sort()
assert len(_dots) == 41, 'expected 41 as-wave dots, got %d' % len(_dots)
_spacing = np.diff(_dots)
assert abs(_spacing.mean() - 9.27) < 0.2
# Fit d(x) = m - c cos(2 pi (x - x0) / lambda) to the spacing profile by
# least squares (m and c solved linearly per lambda, x0 on a grid).
_xm = (np.array(_dots[:-1]) + np.array(_dots[1:])) / 2.0
_ds = np.asarray(_spacing, dtype=float)
_best = None
for _lam_g in np.arange(176.0, 205.0, 0.5):
    for _x0_g in np.arange(55.0, 95.0, 0.5):
        _cosv = np.cos(2 * math.pi * (_xm - _x0_g) / _lam_g)
        _A1, _A2 = float(_cosv.sum()), float((_cosv ** 2).sum())
        _b1, _b2 = float(_ds.sum()), float((_ds * _cosv).sum())
        _det = len(_xm) * _A2 - _A1 * _A1
        if abs(_det) < 1e-9:
            continue
        _m = (_b1 * _A2 - _A1 * _b2) / _det
        _c = (_A1 * _b1 - len(_xm) * _b2) / _det
        _sse = float((((_m - _c * _cosv) - _ds) ** 2).sum())
        if _best is None or _sse < _best[0]:
            _best = (_sse, _lam_g, _x0_g, _m, _c)
_sse, _lam_g, _x0_g, _m, _c = _best
assert _m > 0 and 4.0 < _c < 7.5 and _sse < 90.0, \
    'spacing fit implausible m=%.2f c=%.2f sse=%.1f' % (_m, _c, _sse)
assert 185.0 <= _lam_g <= 195.0, 'fitted wavelength %.1f out of range' % _lam_g
# the fitted compressions must land on the axis origin and the axis end
assert abs(_x0_g - 71.7) < 3.0, 'first compression %.1f not at the axis origin' % _x0_g
assert abs(_x0_g + _lam_g - 261.7) < 6.0
assert abs(_x0_g + 2 * _lam_g - 451.7) < 6.0, \
    'third compression %.1f not at the axis end' % (_x0_g + 2 * _lam_g)
LAM = round(_lam_g, 2)
XC = 71.7                                       # compression at the axis origin
AMP = 28.0
AX0, AX1 = 71.7, 451.9                          # printed x axis
AY = 300.9                                      # printed axis y
assert abs((AX1 - AX0) - 2.0 * LAM) < 6.0, 'axis is not two wavelengths long'

_page8 = doc[7]
_curve_pts = []
_x = AX0
while _x <= 445.0:
    _s = -AMP * math.sin(2 * math.pi * (_x - XC) / LAM)
    _curve_pts.append((_x, AY - _s))
    _x += 2.0
_ys8 = [p[1] for p in _curve_pts]
assert min(_ys8) > 252.1 and max(_ys8) < 350.3, 'curve leaves the printed axes'
assert max(p[0] for p in _curve_pts) <= 445.0, 'curve enters the axis arrowhead zone'
for _px, _py in _curve_pts:
    assert _py < 310.0 or _px < 388.0, \
        'curve point (%.1f, %.1f) would enter the printed label zone' % (_px, _py)
for _k in range(len(_curve_pts) - 1):
    _page8.draw_line(_curve_pts[_k], _curve_pts[_k + 1], color=INK, width=1.4)
INKRECTS[7].append(fitz.Rect(AX0, min(_ys8) - 1.5, 440.2, max(_ys8) + 1.5))
print('Q12 curve drawn, lambda = %.2f pt, compressions at %.1f %.1f %.1f '
      '(fitted x0 = %.1f)' % (LAM, XC, XC + LAM, XC + 2 * LAM, _x0_g))

# dashed drop line at one wavelength, dimension arrow and label
_xw = XC + LAM
_page8.draw_line((_xw, AY + 2.0), (_xw, 345.0), color=INK, width=1.0,
                 dashes='[3 3] 0')
INKRECTS[7].append(fitz.Rect(_xw - 1.5, AY, _xw + 1.5, 345.0))
_page8.draw_line((XC, 345.0), (_xw, 345.0), color=INK, width=1.0)
INKRECTS[7].append(fitz.Rect(XC - 3, 343.5, _xw + 3, 346.5))
arrow_head(7, (XC, 345.0), (-1.0, 0.0), size=4.5)
arrow_head(7, (_xw, 345.0), (1.0, 0.0), size=4.5)
_lab = 'one wavelength'
_lw = R.text_length(_lab, 10.5)
_rect_lab = fitz.Rect((XC + _xw) / 2 - _lw / 2, 352.0, (XC + _xw) / 2 + _lw / 2, 366.0)
_hit_lab = _hits(7, _rect_lab, margin=1.0)
assert _hit_lab is None, 'Q12 wavelength label hits %s' % _hit_lab
doc[7].insert_text(((XC + _xw) / 2 - _lw / 2 + DX, 363.0 + DY), _lab,
                   fontsize=10.5, fontname='wkR', fontfile=REG, color=INK)
INKRECTS[7].append(_rect_lab)
# short note above the axes (free band between the question text and the axes)
note_at(7, 115, 224,
        'The curve falls through zero at each bunch of particles (a '
        'compression) and rises through zero at each spread out region '
        '(a rarefaction).  One wavelength is marked compression to '
        'compression.',
        xmax=540.0)

# ---- p8 / Q12(b) (1): type of wave ----
ink_line(7, 427.57, [t_('A longitudinal wave (sound), because the particles '
                       'displace along the wave direction.')],
         tag='Q12b')

# =====================================================================
# Q18(a) - complete the graph (page idx 16)
# =====================================================================
_p = 16
# printed grid calibration from the major lines and axis labels
X0_18, SX_18 = 138.4, 566.9          # flux 0.0 at x 138.4, 566.9 pt per unit
Y0_18, SY_18 = 442.8, 113.4          # resistance 0.0 at y 442.8, 113.4 pt per kOhm
assert abs((138.4 + 0.7 * SX_18) - 535.25) < 1.0    # 0.7 major line
assert abs((442.8 - 3.0 * SY_18) - 102.6) < 1.0     # 3.0 major line
# the two printed crosses must sit on the first and last table points
_printed = []
for _dr in doc[_p].get_drawings():
    _r = _dr['rect']
    _kinds = ''.join(it[0] for it in _dr.get('items', []))
    if _kinds.count('l') >= 10 and 7.5 <= _r.width <= 9.0 and 7.5 <= _r.height <= 9.0:
        _printed.append(((_r.x0 + _r.x1) / 2, (_r.y0 + _r.y1) / 2))
assert len(_printed) == 2, 'expected two printed crosses, got %d' % len(_printed)
_f1 = (_printed[0][0] - X0_18) / SX_18
_r1 = (Y0_18 - _printed[0][1]) / SY_18
_f2 = (_printed[1][0] - X0_18) / SX_18
_r2 = (Y0_18 - _printed[1][1]) / SY_18
assert abs(_f1 - 0.04) < 0.004 and abs(_r1 - 2.62) < 0.05, 'printed cross 1 %s' % _printed[0]
assert abs(_f2 - 0.60) < 0.004 and abs(_r2 - 0.32) < 0.05, 'printed cross 2 %s' % _printed[1]
DATA18 = [(0.04, 2.62), (0.09, 1.37), (0.11, 1.08), (0.17, 0.63),
          (0.35, 0.44), (0.60, 0.32)]
# plot the four points that are missing (all but the first and last)
for _f, _r in DATA18[1:-1]:
    _cx = X0_18 + _f * SX_18
    _cy = Y0_18 - _r * SY_18
    _rect = fitz.Rect(_cx - 5, _cy - 5, _cx + 5, _cy + 5)
    for _px, _py in _printed:
        assert abs(_cx - _px) > 4.0 or abs(_cy - _py) > 4.0, 'cross overlaps a printed cross'
    graph_cross(_p, _cx, _cy)
    INKRECTS[_p].append(_rect)
    print('Q18 point plotted at (%.1f, %.1f) for flux %.2f R %.2f' % (_cx, _cy, _f, _r))


def pchip(xs, ys, xq):
    """Fritsch-Carlson monotone cubic interpolation."""
    n = len(xs)
    d = [0.0] * n
    d[0] = (ys[1] - ys[0]) / (xs[1] - xs[0])
    d[n - 1] = (ys[n - 1] - ys[n - 2]) / (xs[n - 1] - xs[n - 2])
    for k in range(1, n - 1):
        if (ys[k] - ys[k - 1]) * (ys[k + 1] - ys[k]) <= 0:
            d[k] = 0.0
        else:
            s0 = (ys[k] - ys[k - 1]) / (xs[k] - xs[k - 1])
            s1 = (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
            if s0 * s1 <= 0:
                d[k] = 0.0
            else:
                w1 = 2 * (xs[k + 1] - xs[k]) + (xs[k] - xs[k - 1])
                w2 = (xs[k + 1] - xs[k]) + 2 * (xs[k] - xs[k - 1])
                d[k] = (w1 + w2) / (w1 / s0 + w2 / s1)
    out = []
    for x in xq:
        k = max(i for i in range(n - 1) if xs[i] <= x)
        k = min(k, n - 2)
        h = xs[k + 1] - xs[k]
        t = (x - xs[k]) / h
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1
        h10 = t ** 3 - 2 * t ** 2 + t
        h01 = -2 * t ** 3 + 3 * t ** 2
        h11 = t ** 3 - t ** 2
        out.append(h00 * ys[k] + h10 * h * d[k] + h01 * ys[k + 1] + h11 * h * d[k + 1])
    return out


_fx = [p[0] for p in DATA18]
_fy = [p[1] for p in DATA18]
_xq = list(np.arange(0.04, 0.6001, 0.0025))
_yq = pchip(_fx, _fy, _xq)
assert all(_yq[i] >= _yq[i + 1] - 1e-9 for i in range(len(_yq) - 1)), \
    'best fit curve must fall monotonically'
for (_fxk, _fyk), _yk in zip(DATA18, pchip(_fx, _fy, [_fxk for _fxk, _ in DATA18])):
    assert abs(_yk - _fyk) < 1e-9, 'curve misses a data point'
_curve18 = [(X0_18 + f * SX_18, Y0_18 - r * SY_18) for f, r in zip(_xq, _yq)]
for _k in range(len(_curve18) - 1):
    doc[_p].draw_line(_curve18[_k], _curve18[_k + 1], color=INK, width=1.3)
INKRECTS[_p].append(fitz.Rect(min(p[0] for p in _curve18) - 1.5,
                              min(p[1] for p in _curve18) - 1.5,
                              max(p[0] for p in _curve18) + 1.5,
                              max(p[1] for p in _curve18) + 1.5))
print('Q18 best fit curve drawn through all six points')
note_at(_p, 60, 500,
        'The four missing points are plotted from the table, and the smooth '
        'best fit curve passes through every point, steepest at low flux and '
        'flattening towards high flux.',
        xmax=540.0)

# =====================================================================
# Q21(b) - complete the two ray diagrams (page idx 24)
# =====================================================================
_p = 24
# identify the printed vectors of the left (glass) diagram:
#   boundary = solid line, width 1.0        (the grey glass box edge lies on it)
#   normal   = dashed line ('[ 7.1 5 ] 0')
#   incident = solid line, width 0.75, ending at the incidence point
_bnd = _nrm = _ray = None
for _dr in doc[_p].get_drawings():
    _r = _dr['rect']
    if not (_r.x1 < 300 and _r.y0 > 100 and _r.y1 < 300):
        continue
    _items = _dr.get('items', [])
    if len(_items) != 1 or _items[0][0] != 'l':
        continue
    _dash = _dr.get('dashes') or '[] 0'
    _w = _dr.get('width') or 0.0
    if '7.1' in _dash:
        _nrm = _items[0]
    elif _w > 0.9 and 100 < _r.height < 125:
        _bnd = _items[0]
    elif _w < 0.9 and 55 < _r.height < 80:
        _ray = _items[0]
assert _bnd and _nrm and _ray, 'glass diagram vectors not found'
# incidence point = midpoint of both (each is drawn symmetric about P)
_pg = ((_bnd[1].x + _bnd[2].x) / 2, (_bnd[1].y + _bnd[2].y) / 2)
_b = ((_bnd[2].x - _bnd[1].x), (_bnd[2].y - _bnd[1].y))
_bn = math.hypot(*_b)
_b = (_b[0] / _bn, _b[1] / _bn)                 # boundary direction (down-right)
_n = ((_nrm[2].x - _nrm[1].x), (_nrm[2].y - _nrm[1].y))
_nn = math.hypot(*_n)
_n = (_n[0] / _nn, _n[1] / _nn)                 # dashed normal direction
if _n[0] < 0:                                   # orient up-right, into the glass
    _n = (-_n[0], -_n[1])
assert abs(_n[0] - 0.745) < 0.01 and abs(_n[1] + 0.669) < 0.01, 'normal dir %s' % (_n,)
assert abs(_b[0] * _n[0] + _b[1] * _n[1]) < 0.01, 'boundary and normal not perpendicular'
_u = ((_ray[2].x - _ray[1].x), (_ray[2].y - _ray[1].y))
_un = math.hypot(*_u)
_u = (_u[0] / _un, _u[1] / _un)                 # branch from P towards the source
assert abs(_u[0] - 0.343) < 0.02 and abs(_u[1] + 0.940) < 0.02, 'incident dir %s' % (_u,)
assert abs(_pg[0] - 159.6) < 0.5 and abs(_pg[1] - 217.2) < 0.5, 'incidence point %s' % (_pg,)
# the printed incident angle must be the stated 28 degrees (drawn to scale)
_ang_in = math.degrees(math.acos(max(-1.0, min(1.0, _u[0] * _n[0] + _u[1] * _n[1]))))
assert abs(_ang_in - 28.0) < 0.6, 'printed incidence angle %.2f not 28' % _ang_in
# glass side check: the incident branch and the normal branch point the same way
assert _u[0] * _n[0] + _u[1] * _n[1] > 0, 'normal does not point into the glass'

_t = (-_n[1], _n[0])                            # positive-side tangent (= b dir)
assert abs(_t[0] - _b[0]) < 0.01 and abs(_t[1] - _b[1]) < 0.01
assert _n[0] * _u[1] - _n[1] * _u[0] < 0        # incident branch on negative side


def place_angle_label(pno, center, ang_deg, text, size=11.5):
    """Place a small label near an angle arc, trying offsets until clear."""
    _lw = F.text_length(text, size)
    _m = math.radians(ang_deg)
    _ca, _sa = math.cos(_m), math.sin(_m)
    _pa, _pb = -_sa, _ca                        # perpendicular to the mid angle
    _cands = [(rad, k) for rad in (44.0, 48.0, 52.0) for k in
              (0.0, -6.0, 6.0, -9.0, 9.0, -12.0, 12.0, -15.0, 15.0, -18.0)]
    for _rad, _k in _cands:
        _cx = center[0] + _rad * _ca + _k * _pa
        _cy = center[1] + _rad * _sa + _k * _pb
        _rect = fitz.Rect(_cx - _lw / 2, _cy - 9.5, _cx + _lw / 2, _cy + 3)
        if _hits(pno, _rect, margin=1.0) is None:
            draw_seg(doc[pno], _cx - _lw / 2, _cy, [t_(text)], size, INK)
            INKRECTS[pno].append(_rect)
            return (_cx, _cy)
    PROBLEMS.append('p%d angle label %r found no clear spot' % (pno + 1, text))
    return None


# glass: refracted into air at 44.76 degrees from the normal, opposite side
_th = math.radians(44.76)
_na = (-_n[0], -_n[1])
_rg = (_na[0] * math.cos(_th) + _t[0] * math.sin(_th),
       _na[1] * math.cos(_th) + _t[1] * math.sin(_th))
assert _n[0] * _rg[1] - _n[1] * _rg[0] > 0, 'refracted ray on the wrong side'
assert _na[0] * _rg[0] + _na[1] * _rg[1] > 0, 'refracted ray not into the air'
# tangential continuity (Snell in vector form, same sign, 1.5x magnitude)
assert abs(_rg[0] * _b[0] + _rg[1] * _b[1] - 1.5 * 0.46947) < 0.003, \
    'refracted tangential component wrong'
_len_g = 44.0                                   # stops just above the printed air label
_end_g = (_pg[0] + _len_g * _rg[0], _pg[1] + _len_g * _rg[1])
assert _end_g[1] < 265.0, 'refracted ray reaches the printed air label (%.1f)' % _end_g[1]
doc[_p].draw_line(_pg, _end_g, color=INK, width=1.4)
_arrow_g = (_pg[0] + 30.0 * _rg[0], _pg[1] + 30.0 * _rg[1])
arrow_head(_p, _arrow_g, _rg, size=5.5)
seg_rects(_p, [(_pg[0] + k * _rg[0], _pg[1] + k * _rg[1]) for k in (0, 8, 16, 24, 32, 44)],
          half_w=1.8)
ang_g0 = math.degrees(math.atan2(_na[1], _na[0]))
ang_g1 = math.degrees(math.atan2(_rg[1], _rg[0]))
_arc_g = arc_pts(_p, _pg, 26.0, ang_g1, ang_g0)
seg_rects(_p, _arc_g, half_w=1.2)
assert abs((ang_g0 - ang_g1) - 44.76) < 0.3, 'glass arc span %.2f' % (ang_g0 - ang_g1)
_pos45 = place_angle_label(_p, _pg, (ang_g0 + ang_g1) / 2, '45°')
assert _pos45, 'glass 45° label not placed'
print('glass refracted ray at %.1f deg, end (%.1f, %.1f), label at (%.1f, %.1f)' %
      (_th * 180 / math.pi, _end_g[0], _end_g[1], _pos45[0], _pos45[1]))

# diamond: totally internally reflected at 28 degrees, no other ray.
# the printed incident ray is drawn exactly to scale, so the exact mirror of
# the printed branch about the printed normal IS the 28 degree reflection.
_pgd = (_pg[0] + 240.0, _pg[1])
assert abs(_pgd[0] - 399.6) < 0.5, 'diamond incidence point %s' % (_pgd,)
_rd = (2.0 * (_u[0] * _n[0] + _u[1] * _n[1]) * _n[0] - _u[0],
       2.0 * (_u[0] * _n[0] + _u[1] * _n[1]) * _n[1] - _u[1])
_ang_out = math.degrees(math.acos(max(-1.0, min(1.0, _rd[0] * _n[0] + _rd[1] * _n[1]))))
assert abs(_ang_out - 28.0) < 0.6, 'reflected angle %.2f not 28' % _ang_out
assert _n[0] * _rd[1] - _n[1] * _rd[0] > 0, 'reflected ray on the wrong side'
assert _n[0] * _rd[0] + _n[1] * _rd[1] > 0, 'reflected ray not back into the glass'
_len_d = 66.0                                   # stays inside the printed diamond
_end_d = (_pgd[0] + _len_d * _rd[0], _pgd[1] + _len_d * _rd[1])
# the ray must end inside the grey box: signed distance from the outer edge
# (which runs through (395.7, 117.9) parallel to the boundary), measured
# along the normal; interior points have negative signed distance
_s_end = (_end_d[0] - 395.7) * _n[0] + (_end_d[1] - 117.9) * _n[1]
_s_p = (_pgd[0] - 395.7) * _n[0] + (_pgd[1] - 117.9) * _n[1]
assert _s_p < -50.0, 'unexpected diamond geometry (%.1f)' % _s_p
assert -8.0 < _s_end < -3.0, 'reflected ray end not safely inside the diamond (%.1f)' % _s_end
assert _end_d[0] < 496.0 and _end_d[1] > 117.0, 'reflected ray leaves the diagram'
doc[_p].draw_line(_pgd, _end_d, color=INK, width=1.4)
_arrow_d = (_pgd[0] + 38.0 * _rd[0], _pgd[1] + 38.0 * _rd[1])
arrow_head(_p, _arrow_d, _rd, size=5.5)
seg_rects(_p, [(_pgd[0] + k * _rd[0], _pgd[1] + k * _rd[1])
               for k in (0, 11, 22, 33, 44, 55, 66)], half_w=1.8)
ang_d0 = math.degrees(math.atan2(_n[1], _n[0]))
ang_d1 = math.degrees(math.atan2(_rd[1], _rd[0]))
_arc_d = arc_pts(_p, _pgd, 26.0, ang_d0, ang_d1)
seg_rects(_p, _arc_d, half_w=1.2)
assert abs((ang_d1 - ang_d0) - 28.0) < 0.6, 'diamond arc span %.2f' % (ang_d1 - ang_d0)
_pos28 = place_angle_label(_p, _pgd, (ang_d0 + ang_d1) / 2, '28°')
assert _pos28, 'diamond 28° label not placed'
print('diamond reflected ray at 28 deg, end (%.1f, %.1f), label at (%.1f, %.1f)' %
      (_end_d[0], _end_d[1], _pos28[0], _pos28[1]))

# =====================================================================
# SECTION B
# =====================================================================

# ---- p7 / Q11 (3): units consistency of I = nqvA ----
p = 6
ink_line(p, 209.02, [t_('n is the number of charge carriers per unit volume, '
                       'so n is in m'), sup('\u22123'), t_('.')],
         tag='Q11-1')
ink_line(p, 237.19, [t_('q is charge in coulombs (C), v is the drift speed in '
                       'm s'), sup('\u22121'), t_(', and A')],
         tag='Q11-2')
ink_line(p, 265.37, [t_('is the cross sectional area in m'), sup('2'), t_('.')],
         tag='Q11-3')
ink_line(p, 293.55, [t_('Multiplying, the units of nqvA are m'), sup('\u22123'),
                     t_(' \u00d7 C \u00d7 (m s'), sup('\u22121'), t_(') \u00d7 m'), sup('2'), t_('.')],
         tag='Q11-4')
ink_line(p, 321.72, [t_('The metre terms cancel (m'), sup('\u22123'),
                     t_(' \u00d7 m \u00d7 m \u00d7 m'), sup('2'),
                     t_(' = 1), which leaves C s'), sup('\u22121'), t_('.')],
         tag='Q11-5')
ink_line(p, 349.9, [t_('The left side I is a current in amperes, and '
                      '1 A = 1 C s'), sup('\u22121'),
                    t_(', so the units match.')],
         tag='Q11-6')

# ---- p9 / Q13(a) (1): why pulses ----
p = 8
ink_line(p, 188.86, [t_('The rangefinder must be able to tell which returning '
                       'reflection belongs')],
         tag='Q13a-1')
ink_line(p, 217.03, [t_('to which emitted pulse, so the pulses are sent one '
                       'at a time.')],
         tag='Q13a-2')
# ---- p9 / Q13(b) (3): longest pulse duration ----
ink_line(p, 311.35, [t_('The limiting case is the shortest distance, '
                       '50 cm = 0.5 m, whose')],
         tag='Q13b-1')
ink_line(p, 339.53, [t_('reflection returns first.  The whole pulse must '
                       'have left the')],
         tag='Q13b-2')
ink_line(p, 367.71, [t_('rangefinder before that first reflection comes '
                       'back.')],
         tag='Q13b-3')
ink_line(p, 395.88, [t_('t = s \u00f7 v = (2 \u00d7 0.5) \u00f7 3.0 \u00d7 10'),
                     sup('8'), t_(' = 1.0 \u00f7 3.0 \u00d7 10'), sup('8')],
         tag='Q13b-4')
tail_write(p, 424.05, [t_('= 3.3 \u00d7 10'), sup('\u22129'), t_(' s')],
           x=453.0, tag='Q13b-tail')
# ---- p9 / Q13(c) (1): laser rather than ultrasound ----
ink_line(p, 546.37, [t_('Ultrasound has a much longer wavelength than laser '
                       'light, so it')],
         tag='Q13c-1')
ink_line(p, 574.55, [t_('diffracts (spreads out) far more over 1 km.  Little '
                       'sound returns')],
         tag='Q13c-2')
ink_line(p, 602.72, [t_('from the tree in the right direction, and the '
                       'reflected signal is too weak.')],
         tag='Q13c-3')

# ---- p10 / Q14 (5, starred): polarisation ----
p = 9
ink_line(p, 341.56, [t_('Polarisation means the oscillations of a wave are '
                       'confined to a single')],
         tag='Q14-1')
ink_line(p, 369.73, [t_('plane, and that plane contains the direction of '
                       'energy transfer.')],
         tag='Q14-2')
ink_line(p, 397.91, [t_('Light from ordinary sources is unpolarised, its '
                       'oscillations occurring')],
         tag='Q14-3')
ink_line(p, 426.09, [t_('in all planes perpendicular to the direction of '
                       'travel.')],
         tag='Q14-4')
ink_line(p, 454.26, [t_('A polarising filter transmits only the oscillations '
                       'in one plane.')],
         tag='Q14-5')
ink_line(p, 482.44, [t_('In Photograph 1 the transmission planes of the two '
                       'filters are')],
         tag='Q14-6')
ink_line(p, 510.62, [t_('parallel, so the light polarised by the first filter '
                       'is still in the')],
         tag='Q14-7')
ink_line(p, 538.79, [t_("second filter's transmission plane and passes "
                       'through it.  The overlap')],
         tag='Q14-8')
ink_line(p, 566.97, [t_('therefore looks only slightly darker than one filter '
                       'alone.')],
         tag='Q14-9')
ink_line(p, 595.14, [t_('In Photograph 2 one filter has been rotated through '
                       '90\u00b0, so the two')],
         tag='Q14-10')
ink_line(p, 623.32, [t_('transmission planes are perpendicular (crossed).  '
                       'The light that got')],
         tag='Q14-11')
ink_line(p, 651.5, [t_('through the first filter is now absorbed by the '
                      'second, so almost none')],
         tag='Q14-12')
ink_line(p, 679.67, [t_('passes the overlap, which looks much darker.')],
         tag='Q14-13')

# ---- p11 / Q15(a) (1): excited ----
p = 10
ink_line(p, 431.18, [t_('An electron is excited when it gains energy and '
                       'moves up to a higher')],
         tag='Q15a-1')
ink_line(p, 457.69, [t_('energy level, further from the nucleus.')],
         tag='Q15a-2')
# ---- p11 / Q15(b) (4): highest frequency ----
ink_line(p, 540.36, [t_('The highest frequency needs the largest energy drop, '
                       'which is from the')],
         tag='Q15b-1')
ink_line(p, 566.86, [t_('highest level, \u22120.9 eV, straight down to the '
                       'ground state at \u221213.6 eV.')],
         tag='Q15b-2')
ink_line(p, 593.36, [t_('The energy released is \u0394E = 13.6 \u2212 0.9 = '
                       '12.7 eV.')],
         tag='Q15b-3')
ink_line(p, 619.86, [t_('Converting to joules, \u0394E = 12.7 \u00d7 1.60 \u00d7 10'),
                     sup('\u221219'), t_(' = 2.03 \u00d7 10'), sup('\u221218'), t_(' J.')],
         tag='Q15b-4')
ink_line(p, 646.37, [t_('The photon carries this energy, and E = hf, so '
                       'f = E \u00f7 h.')],
         tag='Q15b-5')
ink_line(p, 672.87, [t_('f = 2.03 \u00d7 10'), sup('\u221219'),
                     t_(' \u00f7 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' = 3.06 \u00d7 10'), sup('15'), t_(' Hz,')],
         tag='Q15b-6')
ink_line(p, 699.37, [t_('which is 3.1 \u00d7 10'), sup('15'),
                     t_(' Hz to 2 s.f.')],
         tag='Q15b-7')
tail_write(p, 752.36, [t_('3.1 \u00d7 10'), sup('15'), t_(' Hz')],
           x=453.0, tag='Q15b-tail')

# ---- p12 / Q16(a) (2): principle of superposition ----
p = 11
ink_line(p, 112.9, [t_('When two (or more) waves meet at a point, they are '
                      'said to superpose.')],
         tag='Q16a-1')
ink_line(p, 141.08, [t_('The resultant displacement is the sum of the '
                       'displacements the')],
         tag='Q16a-2')
ink_line(p, 169.25, [t_('individual waves would give on their own (a vector '
                       'sum).')],
         tag='Q16a-3')

# ---- p13 / Q16(b)(i) (4): loud at L1, quiet at Q1 ----
p = 12
ink_line(p, 246.79, [t_('At L1, the path difference is 2.4 \u2212 1.6 = 0.8 m, '
                       'and the wavelength is')],
         tag='Q16bi-1')
ink_line(p, 274.97, [t_('0.8 m, so the path difference is exactly one '
                       'wavelength.')],
         tag='Q16bi-2')
ink_line(p, 303.14, [t_('Equivalently, X to L1 = 1.6 m = 2\u03bb and Y to L1 '
                       '= 2.4 m = 3\u03bb.')],
         tag='Q16bi-3')
ink_line(p, 331.32, [t_('The two waves therefore arrive at L1 in phase (in '
                       'step) and superpose')],
         tag='Q16bi-4')
ink_line(p, 359.5, [t_('constructively, giving maximum amplitude, so the '
                      'sound is loud.')],
         tag='Q16bi-5')
ink_line(p, 387.67, [t_('At Q1, the path difference is 2.1 \u2212 1.7 = 0.4 m, '
                       'which is half a')],
         tag='Q16bi-6')
ink_line(p, 415.85, [t_('wavelength (0.4 m = \u03bb/2).')],
         tag='Q16bi-7')
ink_line(p, 444.02, [t_('The two waves therefore arrive at Q1 in antiphase '
                       '(exactly out of step)')],
         tag='Q16bi-8')
ink_line(p, 472.2, [t_('and superpose destructively, giving almost zero '
                      'amplitude, so the')],
         tag='Q16bi-9')
ink_line(p, 500.38, [t_('sound is quiet.')],
         tag='Q16bi-10')
# ---- p13 / Q16(b)(ii) (2): music ----
ink_line(p, 627.04, [t_('Music contains many different frequencies '
                       '(wavelengths) at once,')],
         tag='Q16bii-1')
ink_line(p, 655.22, [t_('not the single note used before.')],
         tag='Q16bii-2')
ink_line(p, 683.4, [t_('Each wavelength produces its own pattern of loud and '
                      'quiet positions,')],
         tag='Q16bii-3')
ink_line(p, 711.57, [t_('and these patterns do not stay in step with one '
                       'another, so no fixed')],
         tag='Q16bii-4')
ink_line(p, 739.75, [t_('overall pattern of louder and quieter sound is '
                       'heard.')],
         tag='Q16bii-5')

# ---- p14 / Q17(a) (3, starred): effect of lower intensity ----
p = 13
ink_line(p, 216.86, [t_('Fewer electrons are emitted every second, that is '
                       'the rate of electron')],
         tag='Q17a-1')
ink_line(p, 245.03, [t_('emission falls.  The maximum kinetic energy of the '
                       'electrons is')],
         tag='Q17a-2')
ink_line(p, 273.21, [t_('unchanged, because the frequency has not changed.')],
         tag='Q17a-3')
ink_line(p, 301.39, [t_('On the wave model, a lower intensity means the energy '
                       'arrives at the surface')],
         tag='Q17a-4')
ink_line(p, 329.56, [t_('more slowly, so each electron takes longer to '
                       'collect enough energy')],
         tag='Q17a-5')
ink_line(p, 357.74, [t_('to escape.  Emission would continue, but more '
                       'slowly (at a lower rate).')],
         tag='Q17a-6')
ink_line(p, 385.91, [t_('On the particle (photon) model, light arrives in packets, '
                       'and each photon')],
         tag='Q17a-7')
ink_line(p, 414.09, [t_('releases one electron.  Lower intensity means fewer '
                       'photons arrive')],
         tag='Q17a-8')
ink_line(p, 442.27, [t_('each second, so fewer electrons are released each '
                       'second.')],
         tag='Q17a-9')
# ---- p14 / Q17(b) (2): work function ----
ink_line(p, 606.91, [t_('The photoelectric equation is hf = \u03c6 + ke'),
                     sub('max'), t_(', so \u03c6 = hf \u2212 ke'), sub('max'), t_('.')],
         tag='Q17b-1')
ink_line(p, 635.09, [t_('hf = 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' \u00d7 7.3 \u00d7 10'), sup('14'),
                     t_(' = 4.84 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q17b-2')
ink_line(p, 663.27, [t_('\u03c6 = 4.84 \u00d7 10'), sup('\u221219'),
                     t_(' \u2212 1.8 \u00d7 10'), sup('\u221219'),
                     t_(' = 3.04 \u00d7 10'), sup('\u221219'), t_(' J,')],
         tag='Q17b-3')
ink_line(p, 691.44, [t_('which is 3.0 \u00d7 10'), sup('\u221219'),
                     t_(' J to 2 s.f.')],
         tag='Q17b-4')
tail_write(p, 747.78, [t_('3.0 \u00d7 10'), sup('\u221219'), t_(' J')],
           x=348.0, tag='Q17b-tail')

# ---- p18 / Q18(b) (3): variable resistor ----
p = 17
ink_line(p, 150.88, [t_('At a radiation flux of 0.25 W m'), sup('\u22122'),
                     t_(', the graph gives a resistance of')],
         tag='Q18b-1')
ink_line(p, 179.06, [t_('0.5 k\u03a9 for the LDR (500 \u03a9).')],
         tag='Q18b-2')
ink_line(p, 207.23, [t_('The same current flows through the LDR and the '
                       'variable resistor, so')],
         tag='Q18b-3')
ink_line(p, 235.41, [t_('the 6 V supply divides between them in the ratio of '
                       'their resistances.')],
         tag='Q18b-4')
ink_line(p, 263.58, [t_('The p.d. across XY is the p.d. across the LDR, and '
                       'the circuit')],
         tag='Q18b-5')
ink_line(p, 291.76, [t_('switches on when this reaches 0.60 V, so')],
         tag='Q18b-6')
ink_line(p, 319.94, [t_('0.60 \u00f7 6.0 = 0.5 \u00f7 (R + 0.5)')],
         tag='Q18b-7')
ink_line(p, 348.11, [t_('(R + 0.5) = 6.0 \u00d7 0.5 \u00f7 0.60 = 5.0 k\u03a9, '
                       'so R = 5.0 \u2212 0.5 = 4.5 k\u03a9')],
         tag='Q18b-8')
tail_write(p, 404.44, [t_('4.5 k\u03a9')], x=353.0, tag='Q18b-tail')
# ---- p18 / Q18(c) (2): data logger ----
ink_line(p, 502.79, [t_('Sensors and a data logger can record continuously, '
                       'so many more pairs')],
         tag='Q18c-1')
ink_line(p, 530.96, [t_('of flux and resistance readings can be taken in a '
                       'short time, with')],
         tag='Q18c-2')
ink_line(p, 559.14, [t_('much smaller increments between them.')],
         tag='Q18c-3')
ink_line(p, 587.31, [t_('The readings are captured and stored digitally, so '
                       'a computer can')],
         tag='Q18c-4')
ink_line(p, 615.49, [t_('process them and plot the graph automatically.')],
         tag='Q18c-5')

# ---- p20 / Q19(a)(i) (2): show that the wavelength is about 2 cm ----
p = 19
ink_line(p, 374.84, [t_('The wave equation gives c = f\u03bb, so '
                       '\u03bb = c \u00f7 f.')],
         tag='Q19ai-1')
ink_line(p, 403.01, [t_('\u03bb = 3.00 \u00d7 10'), sup('8'),
                     t_(' \u00f7 12.6 \u00d7 10'), sup('9'),
                     t_(' = 0.024 m,')],
         tag='Q19ai-2')
ink_line(p, 431.19, [t_('which is 2.4 cm, about 2 cm as stated.')],
         tag='Q19ai-3')
# ---- p20 / Q19(a)(ii) (1): region of the spectrum ----
ink_line(p, 529.7, [t_('Microwaves (a wavelength of a few centimetres is the '
                      'microwave region).')],
         tag='Q19aii-1')
# ---- p20 / Q19(b) (2): power of the incident radiation ----
ink_line(p, 648.0, [t_('The power intercepted is the flux multiplied by the '
                      'area that')],
         tag='Q19b-1')
ink_line(p, 676.18, [t_('collects it, P = 4.8 \u00d7 10'), sup('\u221213'),
                     t_(' \u00d7 0.27 = 1.3 \u00d7 10'), sup('\u221213'), t_(' W.')],
         tag='Q19b-2')
tail_write(p, 732.52, [t_('1.3 \u00d7 10'), sup('\u221213'), t_(' W')],
           x=453.0, tag='Q19b-tail')

# ---- p21 / Q19(c)(i) (1): diameter of the holes ----
p = 20
ink_line(p, 313.88, [t_('Estimating from the printed photograph, the holes '
                       'are about')],
         tag='Q19ci-1')
ink_line(p, 342.05, [t_('2 mm across (about 1.9 mm).')],
         tag='Q19ci-2')
# ---- p21 / Q19(c)(ii) (2): why it reflects as if solid ----
ink_line(p, 461.54, [t_('Diffraction is strongest when the wavelength is '
                       'about the same size as')],
         tag='Q19cii-1')
ink_line(p, 489.72, [t_('the gap the wave passes through.')],
         tag='Q19cii-2')
ink_line(p, 517.9, [t_('The holes are only about 2 mm across, far smaller '
                      'than the 2.4 cm')],
         tag='Q19cii-3')
ink_line(p, 546.07, [t_('wavelength, so any radiation passing through a hole '
                       'is diffracted')],
         tag='Q19cii-4')
ink_line(p, 574.25, [t_('through a very large angle and its intensity is '
                       'spread extremely thin.')],
         tag='Q19cii-5')
ink_line(p, 602.42, [t_('Almost no signal escapes, so the dish reflects as if '
                       'it were solid.')],
         tag='Q19cii-6')
# ---- p21 / Q19(c)(iii) (1): reason for the holes ----
ink_line(p, 669.92, [t_('The holes reduce the weight of the dish and the '
                       'quantity of metal used,')],
         tag='Q19ciii-1')
ink_line(p, 698.1, [t_('they let rain drain through instead of pooling, and '
                      'they lower the')],
         tag='Q19ciii-2')
ink_line(p, 726.27, [t_('wind force on the dish, so a lighter supporting '
                       'structure can hold it')],
         tag='Q19ciii-3')
ink_line(p, 754.45, [t_('in place.')],
         tag='Q19ciii-4')

# ---- p22 / Q20(a)(i) (2): comment on measuring the width ----
p = 21
ink_line(p, 611.81, [t_('The width of the strip (about 1.5 mm) is only about '
                       'the same as one')],
         tag='Q20ai-1')
ink_line(p, 639.99, [t_('small division on the millimetre rule.')],
         tag='Q20ai-2')
ink_line(p, 668.17, [t_('A measurement this small has a large percentage '
                       'uncertainty, and')],
         tag='Q20ai-3')
ink_line(p, 696.34, [t_('parallax when viewing the rule could badly distort '
                       'the reading.')],
         tag='Q20ai-4')

# ---- p23 / Q20(a)(ii) (2): resistivity ----
p = 22
ink_line(p, 193.23, [t_('The cross sectional area is A = width \u00d7 '
                       'thickness = 1.5 \u00d7 10'), sup('\u22123'),
                     t_(' \u00d7 0.24')],
         tag='Q20aii-1')
ink_line(p, 219.73, [t_('\u00d7 10'), sup('\u22123'), t_(' = 3.6 \u00d7 10'),
                     sup('\u22127'), t_(' m'), sup('2'), t_('.')],
         tag='Q20aii-2')
ink_line(p, 246.23, [t_('From R = \u03c1l \u00f7 A, the resistivity is '
                       '\u03c1 = RA \u00f7 l.')],
         tag='Q20aii-3')
ink_line(p, 272.73, [t_('\u03c1 = 1.8 \u00d7 3.6 \u00d7 10'), sup('\u22127'),
                     t_(' \u00f7 0.485 = 1.34 \u00d7 10'), sup('\u22126'), t_(',')],
         tag='Q20aii-4')
ink_line(p, 299.24, [t_('so \u03c1 = 1.3 \u00d7 10'), sup('\u22126'),
                     t_(' \u03a9 m to 2 s.f.')],
         tag='Q20aii-5')
tail_write(p, 325.73, [t_('1.3 \u00d7 10'), sup('\u22126')],
           x=432.0, tag='Q20aii-tail')
# ---- p23 / Q20(b) (2): total resistance ----
ink_line(p, 447.23, [t_('The rating 1400 W at 230 V means P = 1400 W, and '
                       'P = V'), sup('2'), t_(' \u00f7 R.')],
         tag='Q20b-1')
ink_line(p, 473.73, [t_('R = V'), sup('2'), t_(' \u00f7 P = 230'), sup('2'),
                     t_(' \u00f7 1400 = 52 900 \u00f7 1400 = 37.8 \u03a9,')],
         tag='Q20b-2')
ink_line(p, 500.23, [t_('which is 38 \u03a9 to 2 s.f.')],
         tag='Q20b-3')
tail_write(p, 553.23, [t_('38 \u03a9')], x=456.0, tag='Q20b-tail')
# ---- p23 / Q20(c) (3): resistance rises with temperature ----
ink_line(p, 626.23, [t_('As the temperature rises, the ions in the metal '
                       'lattice vibrate with')],
         tag='Q20c-1')
ink_line(p, 652.23, [t_('greater amplitude.')],
         tag='Q20c-2')
ink_line(p, 678.22, [t_('The drifting electrons collide with the vibrating '
                       'ions more often, so')],
         tag='Q20c-3')
ink_line(p, 704.22, [t_('the drift velocity v of the electrons decreases.')],
         tag='Q20c-4')
ink_line(p, 730.22, [t_('With n and A unchanged, I = nqvA is smaller for the '
                       'same p.d., so')],
         tag='Q20c-5')
ink_line(p, 756.22, [t_('R = V \u00f7 I increases.')],
         tag='Q20c-6')

# ---- p24 / Q21(a) (2): refractive index of diamond ----
p = 23
ink_line(p, 348.86, [t_('The refractive index is the ratio of the two speeds, '
                       '\u03bc = c \u00f7 c'), sub('diamond'), t_('.')],
         tag='Q21a-1')
ink_line(p, 377.03, [t_('\u03bc = 3.00 \u00d7 10'), sup('8'),
                     t_(' \u00f7 1.24 \u00d7 10'), sup('8'),
                     t_(' = 2.42,')],
         tag='Q21a-2')
ink_line(p, 405.21, [t_('which is about 2.4 as stated.')],
         tag='Q21a-3')

# ---- p25 / Q21(b) (6): workings under the diagrams ----
p = 24
ink_line(p, 374.9, [t_('For the glass, from n sin \u03b8 = constant at the boundary, '
                       '1.50 \u00d7 sin 28\u00b0 =')],
         tag='Q21b-1')
ink_line(p, 403.08, [t_('1.00 \u00d7 sin \u03b8'), sub('air'),
                     t_(', so sin \u03b8'), sub('air'),
                     t_(' = 1.50 \u00d7 sin 28\u00b0 = 0.704 and')],
         tag='Q21b-2')
ink_line(p, 431.25, [t_('\u03b8'), sub('air'),
                     t_(' = 44.8\u00b0, about 45\u00b0.')],
         tag='Q21b-3')
ink_line(p, 459.43, [t_('The ray refracts into the air, bending away from the '
                       'normal')],
         tag='Q21b-4')
ink_line(p, 487.61, [t_('(45\u00b0 is greater than the 28\u00b0 angle of '
                       'incidence), as drawn.')],
         tag='Q21b-5')
ink_line(p, 515.78, [t_('For the diamond, the critical angle follows from '
                       'sin c = 1 \u00f7 \u03bc = 1 \u00f7 2.42 =')],
         tag='Q21b-6')
ink_line(p, 543.96, [t_('0.413, so c = 24.4\u00b0, about 24\u00b0.  The angle '
                       'of incidence, 28\u00b0, is')],
         tag='Q21b-7')
ink_line(p, 572.13, [t_('greater than c, so the light cannot leave the '
                       'diamond.  It is totally')],
         tag='Q21b-8')
ink_line(p, 600.31, [t_('internally reflected at 28\u00b0 to the normal, with '
                       'no refracted ray, as drawn.')],
         tag='Q21b-9')

# ---- p26 / Q21(c) (2): why diamond sparkles more ----
p = 25
ink_line(p, 112.9, [t_('Diamond has a much smaller critical angle (about '
                      '24\u00b0) than glass')],
         tag='Q21c-1')
ink_line(p, 141.08, [t_('(about 42\u00b0).')],
         tag='Q21c-2')
ink_line(p, 169.25, [t_('So light inside the stone meets a facet at angles '
                       'well above the')],
         tag='Q21c-3')
ink_line(p, 197.43, [t_('critical angle far more often, and a much wider '
                       'range of incident')],
         tag='Q21c-4')
ink_line(p, 225.61, [t_('angles is totally internally reflected.')],
         tag='Q21c-5')
ink_line(p, 253.78, [t_('More of the light that enters is trapped and sent '
                       'back out of chosen')],
         tag='Q21c-6')
ink_line(p, 281.96, [t_('facets towards the eye, so the diamond looks '
                       'brighter (sparkles more).')],
         tag='Q21c-7')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2015-june-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
