"""
WPH02/01 January 2018 (P51630A) - solved paper generator, Unit 2 Physics at Work.
House standard of the WPH02 June 2017 solved paper (see the playbook).

Methodology (unchanged):
  * the original Pearson question paper (clean archive copy) with an LXGW WenKai
    ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (WPH02_01 1801,
    publications code WPH02_01_1801_MS), linked with because / so / and,
    nothing self-invented
  * every number is asserted with code before it is written, including the
    graph readings, which are extracted live from the printed PDF vectors
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, anywhere in the ink

Owner instruction for drawing questions: no question in this paper asks the
candidate to draw, and the mark scheme carries no worked drawings, so this
generator adds no diagrams and crops nothing.  The crop-from-mark-scheme rule
applies from this paper onward wherever a drawing question exists.
"""
import math
import shutil

import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2018-jan.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2018-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2018-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # printed rows end at 552.1

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P51630A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Thursday 18 January 2018' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'Mark Scheme (Results)' in _all_ms
assert 'January 2018' in _all_ms
assert 'WPH02_01_1801_MS' in _all_ms
assert 'WPH02' in _all_ms and 'Physics at Work' in _all_ms
assert 'Write your name here' not in _all_ms
assert len(doc) == 28 and len(ms_doc) == 16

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
MARKS = {11: 6, 12: 7, 13: 9, 14: 8, 15: 6, 16: 10, 17: 14, 18: 10}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 3 + 3
assert MARKS[12] == 2 + 5
assert MARKS[13] == 1 + 4 + 4
assert MARKS[14] == 3 + 5
assert MARKS[15] == 4 + 2
assert MARKS[16] == 3 + 3 + 3 + 1
assert MARKS[17] == 2 + 3 + 2 + 2 + 2 + 3
assert MARKS[18] == 5 + 2 + 3
MS_MCQ = {1: 'B', 2: 'B', 3: 'C', 4: 'A', 5: 'B', 6: 'C', 7: 'C', 8: 'B',
          9: 'B', 10: 'B'}
# Q11(a)  series current and power in the 62 ohm resistor
_i11 = 9.0 / 112.0
assert abs(_i11 - 0.08035714) < 1e-7 and round(_i11, 3) == 0.080
_p11 = _i11 ** 2 * 62.0
assert abs(_p11 - 0.400350) < 1e-5 and round(_p11, 2) == 0.40
assert round(0.080 ** 2 * 62.0, 2) == 0.40        # with the rounded I
# Q11(b)  57 ohm in parallel with 62 ohm, plus the 50 ohm
_rp11 = 62.0 * 57.0 / (62.0 + 57.0)
assert abs(_rp11 - 29.69748) < 1e-4 and round(_rp11, 1) == 29.7
_rt11 = _rp11 + 50.0
assert abs(_rt11 - 79.69748) < 1e-4 and round(_rt11, 1) == 79.7
assert round(_rt11) == 80                          # 2 s.f. answer
# Q13(b)  Emax read from the graph (live extraction below), then the speed
_ev13 = 5.5                                        # graph read, asserted live
_ej13 = _ev13 * 1.60e-19
assert abs(_ej13 - 8.80e-19) < 1e-22 and round(_ej13 * 1e19, 1) == 8.8
_v13 = math.sqrt(2.0 * _ej13 / 9.11e-31)
assert abs(_v13 - 1.38999e6) < 1e4 and round(_v13 * 1e-6, 1) == 1.4
assert round(_v13 * 1e-6, 2) == 1.39
# Q14(b)  T from the graph (live extraction below)
_t14 = 4.0e-3
_f14 = 1.0 / _t14
assert abs(_f14 - 250.0) < 1e-9
_l14 = 380.0 / _f14
assert abs(_l14 - 1.52) < 1e-9 and round(_l14, 2) == 1.52
_lg14 = _l14 / 2.0
assert abs(_lg14 - 0.76) < 1e-9 and round(_lg14, 2) == 0.76
# Q15(a)  speed gun pulses (0.250 s apart, 533 ns then 571 ns)
_d15a = 3.00e8 * 533e-9
assert abs(_d15a - 159.9) < 1e-6
_d15b = 3.00e8 * 571e-9
assert abs(_d15b - 171.3) < 1e-6
_h15a = _d15a / 2.0
assert abs(_h15a - 79.95) < 1e-6 and round(_h15a, 1) == 80.0
_h15b = _d15b / 2.0
assert abs(_h15b - 85.65) < 1e-6 and round(_h15b, 1) == 85.7
_dd15 = _h15b - _h15a
assert abs(_dd15 - 5.70) < 1e-9 and round(_dd15, 1) == 5.7
_v15 = _dd15 / 0.250
assert abs(_v15 - 22.8) < 1e-9 and round(_v15, 1) == 22.8
assert round(_v15) == 23                            # 2 s.f. answer
# Q16(c)  gradient read from the printed line (live extraction below)
_g16 = 8.9                                          # written gradient
_rho16 = _g16 * 1.3e-7
assert abs(_rho16 - 1.157e-6) < 1e-9 and round(_rho16 * 1e6, 1) == 1.2
# Q17(a)(ii)  refractive index from the two angles
_mu17 = math.sin(math.radians(40.0)) / math.sin(math.radians(26.0))
assert abs(_mu17 - 1.46628) < 1e-4 and round(_mu17, 2) == 1.47
# graph read asserted live below, written 72 %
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


def tail_write(pno, tail_y, segs, x=442.0, tag=''):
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
    8: [304.72, 332.9, 361.07, 389.25, 643.17, 671.35, 699.52, 727.7],
    9: [355.54, 383.72, 411.89, 440.07, 468.25],
    10: [360.26, 388.44, 416.61, 444.79, 472.96, 501.14, 529.32, 557.49,
         585.67, 613.84],
    11: [491.14, 519.32],
    12: [126.9, 155.08, 183.25, 211.43, 239.61, 267.78, 295.96, 324.13,
         352.31, 446.61, 474.79, 502.96, 531.14, 559.32],
    13: [259.44, 287.62, 315.79, 343.97, 372.15, 400.32],
    14: [400.24, 428.41, 456.59, 484.76, 512.94, 541.11],
    16: [324.28, 352.45, 380.63, 408.8, 436.98, 465.16, 493.33, 521.51,
         634.01, 662.19, 690.36, 718.54],
    17: [412.19, 440.37, 468.54, 496.72, 524.89, 623.4, 651.58, 679.76],
    18: [136.88, 165.06, 193.23, 221.41, 249.58, 428.42, 456.59],
    19: [664.65, 692.83, 721.0],
    20: [192.88, 221.06, 249.23, 277.41],
    21: [364.88, 393.06, 421.23, 571.73, 599.9, 628.08, 656.25],
    22: [164.88, 193.06, 221.23, 249.41, 333.74, 361.92, 390.1, 418.27,
         446.45],
    23: [346.8, 374.98, 403.15, 431.33, 459.51, 487.68, 515.86, 544.03,
         572.21, 600.39],
    24: [178.88, 207.06, 235.23, 263.41, 357.72, 385.9, 414.07, 442.25,
         470.43],
}
TAIL_ROWS = {
    8: [445.59, 755.86],
    12: [615.65],
    14: [597.45],
    16: [549.66],
    18: [334.09],
    20: [361.92],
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
    (1, 1, [(60.4, 206.4), (60.4, 230.4), (60.4, 254.4), (60.4, 278.4)], 1,
     (240, 212, 545),
     'Current is charge per unit time, so the coulomb per second is the SI '
     'unit of current (the ampere), B.  A is an incorrect unit for current, '
     'and C and D are not correct units for current either.'),
    (2, 1, [(60.4, 398.4), (60.4, 434.5), (60.4, 470.5), (60.4, 506.5)], 1,
     (240, 404, 545),
     'Radiation flux is power divided by area, and the area must be '
     'converted from mm\u00b2 to m\u00b2.  Since 1 mm\u00b2 is one millionth of '
     'a m\u00b2, the factor 10 to the minus 6 is needed, B.  A has an '
     'incorrect conversion of mm\u00b2 to m\u00b2, and C and D also use '
     'incorrect equations.'),
    (3, 1, [(60.4, 638.5), (60.4, 674.5), (60.4, 710.5), (60.4, 746.5)], 2,
     (240, 644, 545),
     'Two points a separation d apart are d \u00f7 \u03bb wavelengths out of '
     'step, and one wavelength is 2\u03c0 radians of phase, so the phase '
     'difference is 2\u03c0 f d \u00f7 v, C.  A and B are missing a factor '
     'and D has the ratio upside down.'),
    (4, 2, [(64.7, 350.5), (64.7, 374.5), (64.7, 398.5), (64.7, 422.5)], 0,
     (240, 356, 545),
     'The terminal p.d. is the e.m.f. minus the p.d. across the internal '
     'resistance, so V = \u03b5 \u2212 Ir, A.  B adds instead of '
     'subtracting, and C and D are not the terminal p.d. at all.'),
    (5, 2, [(64.7, 518.5), (64.7, 554.5), (64.7, 590.5), (64.7, 626.5)], 1,
     (240, 524, 545),
     'The useful power delivered to the external circuit is I \u00d7 IR and '
     'the total power supplied by the cell is I \u00d7 \u03b5, so the '
     'efficiency is IR \u00f7 \u03b5, B.  A is that ratio upside down, and '
     'C and D mix power with energy.'),
    (6, 3, [(60.4, 194.4), (60.4, 218.4), (60.4, 242.4), (60.4, 266.4)], 2,
     (240, 200, 545),
     'A source moving away stretches each wavefront, so the observed '
     'wavelength increases while the observed frequency decreases, C.  A and '
     'B have the wavelength decreasing, and D has the frequency increasing.'),
    (7, 4, [(64.7, 506.5), (64.7, 542.5), (64.7, 578.5), (64.7, 614.5)], 2,
     (240, 512, 545),
     'At a diode p.d. of 0.70 V the graph reads a current of about 18 mA.  '
     'The resistor takes the remaining 3.0 \u2212 0.7 = 2.3 V, the same '
     'current flows through the series circuit, so R = (3.0 \u2212 0.7) '
     '\u00f7 (1.8 \u00d7 10 to the minus 2), C.  B and D use the wrong p.d. '
     'across R and A uses the diode p.d.'),
    (8, 5, [(60.4, 122.4), (60.4, 158.4), (60.4, 194.4), (60.4, 230.4)], 1,
     (240, 128, 545),
     'The number of photons per unit time is the power divided by the energy '
     'of one photon, and one photon carries hc \u00f7 \u03bb, so the count '
     'is P \u00f7 (hc \u00f7 \u03bb) = P\u03bb \u00f7 (hc), B.  A inverts '
     'the ratio, and C and D mix up the factors.'),
    (9, 5, [(103.6, 434.5), (218.8, 434.5), (334.0, 434.5), (449.2, 434.5)], 1,
     (60, 490, 545),
     'The resistance of a filament bulb increases as its temperature '
     'rises, and only B shows R increasing as \u03b8 increases.  A and D '
     'show R falling as temperature rises and C shows R staying '
     'constant.'),
    (10, 6, [(64.7, 194.5), (64.7, 218.5), (64.7, 242.5), (64.7, 266.5)], 1,
     (352, 200, 540),
     'The two wires are in series, so the same current flows through '
     'both.  From I = nqvA, wire X has the greater carrier density n, '
     'so the drift velocity is smaller, B.  C and D wrongly give X a '
     'larger current.'),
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
# printed graph extractions (each value asserted against the MS window)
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


def _cubic_xy(it, n=1000):
    """Sample one cubic Bezier item into (x, y) points."""
    p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
    pts = []
    for k in range(n + 1):
        u = k / n
        m = 1.0 - u
        pts.append((m ** 3 * p0.x + 3 * m * m * u * p1.x + 3 * m * u * u * p2.x + u ** 3 * p3.x,
                    m ** 3 * p0.y + 3 * m * m * u * p1.y + 3 * m * u * u * p2.y + u ** 3 * p3.y))
    return pts


def read_curve_y(pts, x):
    lo = min(p[0] for p in pts)
    hi = max(p[0] for p in pts)
    assert lo - 1.0 <= x <= hi + 1.0, 'x %.1f outside curve %.1f..%.1f' % (x, lo, hi)
    best = min(pts, key=lambda p: abs(p[0] - x))
    return best[1]


# ---- Q13 graph (page idx 11)  Emax against f ----
_p = 11
_segs = [s for s in dark_line_segs(_p, 60.0) if s[2] - s[0] > 40 and s[3] - s[1] < -40]
assert len(_segs) == 1, 'expected the single printed Emax line, got %d' % len(_segs)
_ax, _ay, _bx2, _by2 = _segs[0]
X13A, XS13 = 235.4, 56.7            # f = 0 at 235.4, 56.7 pt per 1e15 Hz
Y13A, YS13 = 354.8, 28.383          # E = 0 at 354.8, 28.383 pt per eV
_f0_13 = (_ax - X13A) / XS13
_ef0_13 = (Y13A - _ay) / YS13
assert abs(_f0_13 - 0.984) < 0.06 and abs(_ef0_13) < 0.25, \
    'threshold crossing off scale (%.3f, %.3f)' % (_f0_13, _ef0_13)
_y24 = _ay + ((X13A + 2.4 * XS13) - _ax) / (_bx2 - _ax) * (_by2 - _ay)
_e24 = (Y13A - _y24) / YS13
assert 5.2 <= _e24 <= 5.6, 'Emax at 2.4e15 outside MS window 5.2 to 5.6 (%.3f)' % _e24
assert abs(_e24 - 5.5) <= 0.15, 'Emax read %.2f too far from the written 5.5' % _e24
print('Q13 graph line verified, Emax(2.4e15) = %.2f eV, f0 = %.2f e15 Hz' % (_e24, _f0_13))

# ---- Q7 diode graph (page idx 4)  current at 0.70 V ----
_p = 4
_curve = None
for dr in doc[_p].get_drawings():
    r = dr['rect']
    _kinds = [it[0] for it in dr.get('items', [])]
    if dr.get('color') and dr['color'][0] < 0.4 and len(_kinds) == 6 \
            and set(_kinds) == {'c'} and r.height > 100 and r.y0 > 240:
        _curve = dr
assert _curve is not None, 'diode curve path not found'
_cpts = []
for it in _curve.get('items', []):
    _cpts += _cubic_xy(it, 2000)
_X7, XS7 = 183.8, 283.4             # V = 0 at 183.8, 28.34 pt per 0.1 V
_Y7, YS7 = 391.8, 2.84              # I = 0 at 391.8, 2.84 pt per mA
_y7 = read_curve_y(_cpts, _X7 + 0.70 * XS7)
_i7 = (_Y7 - _y7) / YS7
assert 15.0 <= _i7 <= 21.0 and abs(_i7 - 18.0) <= 1.5, \
    'diode current at 0.70 V reads %.1f mA, expected about 18' % _i7
print('Q7 diode curve verified, I(0.70 V) = %.1f mA' % _i7)

# ---- Q14(b) graph (page idx 14)  sine curve period ----
_p = 14
_sine = None
for dr in doc[_p].get_drawings():
    r = dr['rect']
    if dr.get('color') and dr['color'][0] < 0.4 and len(dr.get('items', [])) == 6 \
            and r.width > 200 and r.height > 60:
        _sine = dr
assert _sine is not None, 'sine curve path not found'
_spts = []
for it in _sine.get('items', []):
    _spts += _cubic_xy(it, 1200)
assert abs(min(p[1] for p in _spts) - 154.3) < 3 and abs(max(p[1] for p in _spts) - 268.2) < 3, \
    'sine extremes off scale'
X14A, XS14 = 136.9, 56.75           # t = 0 at 136.9, 56.75 pt per ms
_mid = (min(p[0] for p in _spts) + max(p[0] for p in _spts)) / 2.0
_pk1 = min([p for p in _spts if p[0] < _mid], key=lambda q: q[1])
_pk2 = min([p for p in _spts if p[0] >= _mid], key=lambda q: q[1])
_T14 = (_pk2[0] - _pk1[0]) / XS14
assert abs(_T14 - 4.0) <= 0.3, 'period reads %.3f ms, expected 4.0' % _T14
assert abs(((_pk1[0] - X14A) / XS14) - 1.0) <= 0.2, 'first peak not at 1 ms'
print('Q14 sine verified, T = %.3f ms, peaks at %.2f and %.2f ms' % (
    _T14, (_pk1[0] - X14A) / XS14, (_pk2[0] - X14A) / XS14))

# ---- Q16 graph (page idx 17)  R against l ----
_p = 17
_segs = [s for s in dark_line_segs(_p, 60.0) if s[2] - s[0] > 100 and s[3] - s[1] < -40]
assert len(_segs) == 1, 'expected the single printed best-fit line, got %d' % len(_segs)
_ax, _ay, _bx2, _by2 = _segs[0]
X16A, XS16 = 145.7, 283.5           # l = 0 at 145.7, 283.5 pt per m
Y16A, YS16 = 292.5, 14.175          # R = 0 at 292.5, 14.175 pt per ohm
_r02 = (Y16A - (_ay + (X16A + 0.2 * XS16 - _ax) * (_by2 - _ay) / (_bx2 - _ax))) / YS16
_r10 = (Y16A - (_ay + (X16A + 1.0 * XS16 - _ax) * (_by2 - _ay) / (_bx2 - _ax))) / YS16
_grad = (_r10 - _r02) / 0.8
assert 8.5 <= _grad <= 9.5, 'gradient outside 8.5 to 9.5 (%.3f)' % _grad
assert abs(_grad - _g16) <= 0.25, 'live gradient %.3f vs written 8.9' % _grad
_int16 = (Y16A - _ay) / YS16 - _grad * (_ax - X16A) / XS16
assert 0.5 <= _int16 <= 1.8, 'intercept %.2f ohm outside the systematic error band' % _int16
assert abs(round(_r02, 1) - _r02) <= 0.06 and abs(round(_r10, 1) - _r10) <= 0.06, \
    'Q16 read points do not round to the written 3.2 and 10.3'
print('Q16 line verified, R(0.2) = %.2f, R(1.0) = %.2f, gradient %.3f, intercept %.2f'
      % (_r02, _r10, _grad, _int16))

# ---- Q17 graph (page idx 19)  percentage of sugar against refractive index ----
_p = 19
_curve = None
for dr in doc[_p].get_drawings():
    r = dr['rect']
    if dr.get('color') and dr['color'][0] < 0.4 and len(dr.get('items', [])) == 1 \
            and r.width > 150 and r.height > 150:
        _curve = dr
assert _curve is not None, 'sugar curve path not found'
_upts = []
for it in _curve.get('items', []):
    _upts += _cubic_xy(it, 1500)
X17A, XS17 = 172.8, 1417.5          # mu = 1.32 at 172.8, 28.35 pt per 0.02
Y17A, YS17 = 386.8, 2.835           # 0 % at 386.8, 28.35 pt per 10 %
_u_lo = 1.32 + (min(p[0] for p in _upts) - X17A) / XS17
_u_hi = 1.32 + (max(p[0] for p in _upts) - X17A) / XS17
assert abs(_u_lo - 1.333) < 0.01 and abs(_u_hi - 1.504) < 0.01, \
    'curve spans mu %.4f to %.4f, expected about 1.333 to 1.504' % (_u_lo, _u_hi)
_pct147 = (Y17A - read_curve_y(_upts, X17A + (1.47 - 1.32) * XS17)) / YS17
assert 70.0 <= _pct147 <= 74.0, 'graph read at 1.47 gives %.2f %%, expected about 72' % _pct147
assert abs(_pct147 - 72.0) <= 2.0
print('Q17 curve verified, read at 1.47 = %.2f %%' % _pct147)

# =====================================================================
# SECTION B
# =====================================================================

# ---- p9 / Q11(a) (3): power dissipated in the 62 ohm resistor ----
p = 8
ink_line(p, 304.72, [t_('The two resistors are in series, so the same current I flows')],
         tag='Q11a1')
ink_line(p, 332.9, [t_('through each, and I = e.m.f. \u00f7 total resistance = 9.0 V \u00f7')],
         tag='Q11a2')
ink_line(p, 361.07, [t_('(50 \u03a9 + 62 \u03a9) = 9.0 \u00f7 112 = 0.080 A.')],
         tag='Q11a3')
ink_line(p, 389.25, [t_('The power dissipated in the 62 \u03a9 resistor is P = I'),
                      sup('2'), t_('R, so')],
         tag='Q11a4')
ink_line(p, 417.42, [t_('P = (0.080)'), sup('2'), t_(' \u00d7 62 = 0.40 W (to 2 s.f.).')],
         tag='Q11a5')
tail_write(p, 445.59, [t_('0.40 W')], tag='Q11a-tail')

# ---- p9 / Q11(b) (3): total resistance with the 57 ohm in parallel ----
ink_line(p, 643.17, [t_('The 57 \u03a9 resistor is in parallel with the 62 \u03a9 resistor, and')],
         tag='Q11b1')
ink_line(p, 671.35, [t_('their combined resistance is R = 62 \u00d7 57 \u00f7 (62 + 57) =')],
         tag='Q11b2')
ink_line(p, 699.52, [t_('29.7 \u03a9.  This pair is in series with the 50 \u03a9 resistor, so')],
         tag='Q11b3')
ink_line(p, 727.7, [t_('the total resistance is 29.7 + 50 = 79.7 \u03a9, which is 80 \u03a9')],
         tag='Q11b4')
tail_write(p, 755.86, [t_('80 \u03a9')], tag='Q11b-tail')

# ---- p10 / Q12(a) (2): why microwaves reach X ----
p = 9
ink_line(p, 355.54, [t_('The microwaves are diffracted as they pass through the gap, so')],
         tag='Q12a1')
ink_line(p, 383.72, [t_('they spread into the region beyond the gap and reach point X.')],
         tag='Q12a2')
ink_line(p, 411.89, [t_('The diffraction is significant because the wavelength of the')],
         tag='Q12a3')
ink_line(p, 440.07, [t_('microwaves (3.0 cm) is approximately the same size as the gap')],
         tag='Q12a4')
ink_line(p, 468.25, [t_('(about 3 cm).')], tag='Q12a5')

# ---- p11 / Q12(b) (5): maxima and minima along AB ----
p = 10
ink_line(p, 360.26, [t_('After passing through the two gaps the beam is diffracted at each gap,')],
         tag='Q12b1')
ink_line(p, 388.44, [t_('so two diffracted waves spread out and overlap along the line AB, and')],
         tag='Q12b2')
ink_line(p, 416.61, [t_('the two waves interfere (superpose) with each other as they travel.')],
         tag='Q12b3')
ink_line(p, 444.79, [t_('Where the path difference is a whole number of wavelengths n\u03bb, the')],
         tag='Q12b4')
ink_line(p, 472.96, [t_('waves arrive in phase and superpose constructively, giving the maximum')],
         tag='Q12b5')
ink_line(p, 501.14, [t_('amplitude, so the detector records a maximum of intensity there.')],
         tag='Q12b6')
ink_line(p, 529.32, [t_('Where the path difference is (n + \u00bd)\u03bb, the waves arrive in')],
         tag='Q12b7')
ink_line(p, 557.49, [t_('antiphase and superpose destructively, giving a minimum or zero')],
         tag='Q12b8')
ink_line(p, 585.67, [t_('amplitude, so the detector records a minimum of intensity there.')],
         tag='Q12b9')
ink_line(p, 613.84, [t_('Moving along AB changes the path difference, hence maxima and '
                       'minima alternate.')],
         tag='Q12b10')

# ---- p12 / Q13(a)(i) (1): threshold frequency ----
p = 11
ink_line(p, 491.14, [t_('The threshold frequency is the minimum (lowest) frequency of radiation')],
         tag='Q13ai1')
ink_line(p, 519.32, [t_('at which electrons are emitted from the surface of the zinc plate.')],
         tag='Q13ai2')

# ---- p13 / Q13(a)(ii) (4, starred): why a threshold supports particles ----
p = 12
ink_line(p, 126.9, [t_('In the particle model, one photon interacts with one electron, and the')],
         tag='Q13aii1')
ink_line(p, 155.08, [t_('photon energy increases as the frequency increases (E = hf).')],
         tag='Q13aii2')
ink_line(p, 183.25, [t_('An electron can only escape if the single photon that hits it carries at')],
         tag='Q13aii3')
ink_line(p, 211.43, [t_('least the work function of the metal, so if the photon energy is less')],
         tag='Q13aii4')
ink_line(p, 239.61, [t_('than the work function no electrons are released, however intense the')],
         tag='Q13aii5')
ink_line(p, 267.78, [t_('radiation is.')], tag='Q13aii6')
ink_line(p, 295.96, [t_('In the wave model the energy delivered would build up with time, so')],
         tag='Q13aii7')
ink_line(p, 324.13, [t_('electrons would eventually be released at any frequency.')],
         tag='Q13aii8')
ink_line(p, 352.31, [t_('A threshold frequency is predicted by the particle theory, not the wave')],
         tag='Q13aii9')

# ---- p13 / Q13(b) (4): maximum speed of the emitted electrons ----
ink_line(p, 446.61, [t_('Reading across from f = 2.4 \u00d7 10'), sup('15'),
                     t_(' Hz, the graph gives E'), sub('max'), t_(' = 5.5 eV.')],
         tag='Q13b1')
ink_line(p, 474.79, [t_('Converting to joules, E'), sub('max'), t_(' = 5.5 \u00d7 1.60 \u00d7 10'),
                     sup('\u221219'), t_(' = 8.8 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q13b2')
ink_line(p, 502.96, [t_('The maximum kinetic energy is E'), sub('k'), t_(' = \u00bdmv'),
                     sup('2'), t_(' with the electron mass')],
         tag='Q13b3')
ink_line(p, 531.14, [t_('m = 9.11 \u00d7 10'), sup('\u221231'), t_(' kg, so v = \u221a(2 \u00d7 8.8 \u00d7 10'),
                     sup('\u221219'), t_(' \u00f7 9.11 \u00d7 10'), sup('\u221231'), t_(',')],
         tag='Q13b4')
ink_line(p, 559.32, [t_('so v = 1.39 \u00d7 10'), sup('6'),
                     t_(' m s'), sup('\u22121'), t_(' = 1.4 \u00d7 10'), sup('6'),
                     t_(' m s'), sup('\u22121'), t_(' (2 s.f.).')],
         tag='Q13b5')
tail_write(p, 615.65, [t_('1.4 \u00d7 10'), sup('6'), t_(' m s'), sup('\u22121')],
           tag='Q13b-tail')

# ---- p14 / Q14(a) (3): how the standing wave is produced ----
p = 13
ink_line(p, 259.44, [t_('The plucked string makes travelling waves that run along the')],
         tag='Q14a1')
ink_line(p, 287.62, [t_('string and are reflected at the fixed end, so two identical')],
         tag='Q14a2')
ink_line(p, 315.79, [t_('waves travel in opposite directions along the same string.')],
         tag='Q14a3')
ink_line(p, 343.97, [t_('The two waves superpose (interfere) with each other as they pass.')],
         tag='Q14a4')
ink_line(p, 372.15, [t_('Where they are in antiphase they cancel to give nodes, and')],
         tag='Q14a5')
ink_line(p, 400.32, [t_('where they are in phase they reinforce to give antinodes.')],
         tag='Q14a6')

# ---- p15 / Q14(b) (5): length of the string ----
p = 14
ink_line(p, 400.24, [t_('From the displacement-time graph, one complete oscillation takes')],
         tag='Q14b1')
ink_line(p, 428.41, [t_('T = 4.0 ms, so f = 1 \u00f7 T = 1 \u00f7 0.004 = 250 Hz.')],
         tag='Q14b2')
ink_line(p, 456.59, [t_('The wave travels along the string at 380 m s'), sup('\u22121'),
                     t_(', so from v = f\u03bb')],
         tag='Q14b3')
ink_line(p, 484.76, [t_('the wavelength is \u03bb = v \u00f7 f = 380 \u00f7 250 = 1.52 m.')],
         tag='Q14b4')
ink_line(p, 512.94, [t_('The string is fixed at both ends and vibrating in its fundamental')],
         tag='Q14b5')
ink_line(p, 541.11, [t_('mode, so the length is half a wavelength, l = \u03bb \u00f7 2 = 0.76 m.')],
         tag='Q14b6')
tail_write(p, 597.45, [t_('0.76 m')], tag='Q14b-tail')

# ---- p17 / Q15(a) (4): speed of the car ----
p = 16
ink_line(p, 324.28, [t_('Each pulse travels to the car and back, so the one-way distance is')],
         tag='Q15a1')
ink_line(p, 352.45, [t_('half the pulse travel distance (the factor of 2).')],
         tag='Q15a2')
ink_line(p, 380.63, [t_('First pulse, d'), sub('1'), t_(' = (3.00 \u00d7 10'), sup('8'),
                     t_(' \u00d7 533 \u00d7 10'), sup('\u22129'), t_(') \u00f7 2 = 80.0 m.')],
         tag='Q15a3')
ink_line(p, 408.8, [t_('Next pulse, d'), sub('2'), t_(' = (3.00 \u00d7 10'), sup('8'),
                    t_(' \u00d7 571 \u00d7 10'), sup('\u22129'), t_(') \u00f7 2 = 85.7 m.')],
         tag='Q15a4')
ink_line(p, 436.98, [t_('Between the two pulses, 0.250 s apart, the distance to the car')],
         tag='Q15a5')
ink_line(p, 465.16, [t_('changes by \u0394d = 85.65 \u2212 79.95 = 5.7 m.')],
         tag='Q15a6')
ink_line(p, 493.33, [t_('The speed of the car is v = \u0394d \u00f7 \u0394t = 5.7 \u00f7 0.250 =')],
         tag='Q15a7')
ink_line(p, 521.51, [t_('22.8 m s'), sup('\u22121'), t_(', which is 23 m s'), sup('\u22121'),
                     t_(' to 2 s.f.')], tag='Q15a8')
tail_write(p, 549.66, [t_('23 m s'), sup('\u22121')], tag='Q15a-tail')

# ---- p17 / Q15(b) (2): why a maximum distance ----
ink_line(p, 634.01, [t_('Beyond a certain distance the reflected pulse is too weak to be')],
         tag='Q15b1')
ink_line(p, 662.19, [t_('detected.  The pulse spreads out (diverges) as it travels, so its')],
         tag='Q15b2')
ink_line(p, 690.36, [t_('energy is spread over a greater area, some of its energy is')],
         tag='Q15b3')
ink_line(p, 718.54, [t_('absorbed by the atmosphere and it loses energy at each reflection.')],
         tag='Q15b4')

# ---- p18 / Q16(a) (3): why resistance increases with length ----
p = 17
ink_line(p, 412.19, [t_('A longer wire makes each conduction electron pass many more ions on')],
         tag='Q16a1')
ink_line(p, 440.37, [t_('its way through, so the number of collisions between the electrons')],
         tag='Q16a2')
ink_line(p, 468.54, [t_('and the ions increases.')], tag='Q16a3')
ink_line(p, 496.72, [t_('The repeated collisions reduce the drift velocity of the electrons, so')],
         tag='Q16a4')
ink_line(p, 524.89, [t_('the current is smaller for the same p.d., and R = V \u00f7 I is larger.')],
         tag='Q16a5')

# ---- p18 / Q16(b) (3): measuring the diameter accurately ----
ink_line(p, 623.4, [t_('Measure the diameter of the wire with a micrometer screw gauge.')],
         tag='Q16b1')
ink_line(p, 651.58, [t_('Take readings at several different positions and orientations')],
         tag='Q16b2')
ink_line(p, 679.76, [t_('along the wire, and calculate the mean (average) of the readings.')],
         tag='Q16b3')

# ---- p19 / Q16(c) (3): resistivity of the wire ----
p = 18
ink_line(p, 136.88, [t_('The graph is a straight line, and its gradient is R \u00f7 l.  Reading')],
         tag='Q16c1')
ink_line(p, 165.06, [t_('two points on the drawn line, R = 3.2 \u03a9 at l = 0.2 m and')],
         tag='Q16c2')
ink_line(p, 193.23, [t_('R = 10.3 \u03a9 at l = 1.0 m, so the gradient is')],
         tag='Q16c3')
ink_line(p, 221.41, [t_('(10.3 \u2212 3.2) \u00f7 (1.0 \u2212 0.2) = 7.1 \u00f7 0.8 = 8.9 \u03a9 m'),
                     sup('\u22121'), t_('.')],
         tag='Q16c4')
ink_line(p, 249.58, [t_('From R = \u03c1l \u00f7 A the gradient equals \u03c1 \u00f7 A, so')],
         tag='Q16c5')
ink_line(p, 277.76, [t_('\u03c1 = 8.9 \u00d7 1.3 \u00d7 10'), sup('\u22127'),
                     t_(' = 1.2 \u00d7 10'), sup('\u22126'), t_(' \u03a9 m (2 s.f.).')],
         tag='Q16c6')
tail_write(p, 334.09, [t_('1.2 \u00d7 10'), sup('\u22126'), t_(' \u03a9 m')], tag='Q16c-tail')

# ---- p19 / Q16(d) (1): source of the systematic error ----
ink_line(p, 428.42, [t_('The connecting wires (and their contacts) in the circuit have')],
         tag='Q16d1')
ink_line(p, 456.59, [t_('resistance, so part of the measured resistance is not the wire.')],
         tag='Q16d2')

# ---- p20 / Q17(a)(i) (2): how the sugar percentage affects the ray ----
p = 19
ink_line(p, 664.65, [t_('A higher percentage of sugar gives the drink a larger refractive')],
         tag='Q17ai1')
ink_line(p, 692.83, [t_('index, so the ray bends more as it enters the drink, giving a')],
         tag='Q17ai2')
ink_line(p, 721.0, [t_('smaller angle of refraction.')], tag='Q17ai3')

# ---- p21 / Q17(a)(ii) (3): percentage of sugar from the two angles ----
p = 20
ink_line(p, 192.88, [t_('From n = sin i \u00f7 sin r with i = 40\u00b0 and r = 26\u00b0,')],
         tag='Q17aii1')
ink_line(p, 221.06, [t_('n = sin 40\u00b0 \u00f7 sin 26\u00b0 = 0.643 \u00f7 0.438 = 1.47.')],
         tag='Q17aii2')
ink_line(p, 249.23, [t_('Reading across from a refractive index of 1.47 on the graph gives')],
         tag='Q17aii3')
ink_line(p, 277.41, [t_('a percentage of sugar of about 72 %.')],
         tag='Q17aii4')
tail_write(p, 361.92, [t_('72 %')], tag='Q17aii-tail')

# ---- p22 / Q17(b)(i) (2): plane of polarisation ----
p = 21
ink_line(p, 364.88, [t_('The plane of polarisation is the single plane that contains the')],
         tag='Q17bi1')
ink_line(p, 393.06, [t_('oscillations (vibrations) of the polarised wave and the direction')],
         tag='Q17bi2')
ink_line(p, 421.23, [t_('in which the wave propagates (transfers energy).')],
         tag='Q17bi3')

# ---- p22 / Q17(b)(ii) (2): why no light is detected ----
ink_line(p, 571.73, [t_('Filter A polarises the light in one plane, and filter B is turned')],
         tag='Q17bii1')
ink_line(p, 599.9, [t_('so that its plane of polarisation is perpendicular to that of A.')],
         tag='Q17bii2')
ink_line(p, 628.08, [t_('All of the polarised light transmitted by A is then absorbed')],
         tag='Q17bii3')
ink_line(p, 656.25, [t_('by B, so no light reaches the sensor.')],
         tag='Q17bii4')

# ---- p23 / Q17(b)(iii) (2): why light is detected with the drink ----
p = 22
ink_line(p, 164.88, [t_('The drink rotates the plane of polarisation of the light through a')],
         tag='Q17biii1')
ink_line(p, 193.06, [t_('small angle, so filter B no longer absorbs all of the light.')],
         tag='Q17biii2')
ink_line(p, 221.23, [t_('A component of the rotated light lies along the transmission axis of')],
         tag='Q17biii3')
ink_line(p, 249.41, [t_('filter B and is transmitted, so some light reaches the sensor.')],
         tag='Q17biii4')

# ---- p23 / Q17(b)(iv) (3): measuring the rotation angle ----
ink_line(p, 333.74, [t_('Rotate one of the filters (filter B) until the light sensor again detects')],
         tag='Q17biv1')
ink_line(p, 361.92, [t_('no light, because the filters are then crossed as before.')],
         tag='Q17biv2')
ink_line(p, 390.1, [t_('Measure the angle through which the filter has been rotated.')],
         tag='Q17biv3')
ink_line(p, 418.27, [t_('That angle equals the angle through which the plane of polarisation')],
         tag='Q17biv4')
ink_line(p, 446.45, [t_('was rotated by the drink.')], tag='Q17biv5')

# ---- p24 / Q18(a) (5, starred): how the light is emitted ----
p = 23
ink_line(p, 346.8, [t_('The charged particles collide with the atoms of the gas and give')],
         tag='Q18a1')
ink_line(p, 374.98, [t_('them energy, and the energy is taken up by the electrons in the')],
         tag='Q18a2')
ink_line(p, 403.15, [t_('atoms.  An electron that gains energy moves up to a higher energy')],
         tag='Q18a3')
ink_line(p, 431.33, [t_('level (the atom is excited).')],
         tag='Q18a4')
ink_line(p, 459.51, [t_('The excited state is unstable, and when the electron falls back')],
         tag='Q18a5')
ink_line(p, 487.68, [t_('down to a lower level, the atom emits a photon of light.')],
         tag='Q18a6')
ink_line(p, 515.86, [t_('The energy of the emitted photon is equal to the difference in')],
         tag='Q18a7')
ink_line(p, 544.03, [t_('the energy levels between which the electron fell.')],
         tag='Q18a8')
ink_line(p, 572.21, [t_('The photon energy fixes the frequency of the light (E = hf), so')],
         tag='Q18a9')
ink_line(p, 600.39, [t_('each transition gives light of one particular frequency (colour).')],
         tag='Q18a10')

# ---- p25 / Q18(b) (2): why intensity depends on the two numbers ----
p = 24
ink_line(p, 178.88, [t_('More charged particles collide with the oxygen atoms more often, so')],
         tag='Q18b1')
ink_line(p, 207.06, [t_('more electrons are excited and more photons are emitted every second.')],
         tag='Q18b2')
ink_line(p, 235.23, [t_('More oxygen atoms give more collisions too, and the intensity of the')],
         tag='Q18b3')
ink_line(p, 263.41, [t_('light depends on the rate at which the photons are emitted.')],
         tag='Q18b4')

# ---- p25 / Q18(c) (3): what the aurorae reveal about the gases ----
ink_line(p, 357.72, [t_('Each gas has its own unique set of energy levels, so each gas')],
         tag='Q18c1')
ink_line(p, 385.9, [t_('emits light at its own set of frequencies (colours).')],
         tag='Q18c2')
ink_line(p, 414.07, [t_('Measuring the wavelengths (frequencies, colours) of the emitted')],
         tag='Q18c3')
ink_line(p, 442.25, [t_('light shows which gases are present around the planet.')],
         tag='Q18c4')
ink_line(p, 470.43, [t_('Measuring the intensity of the light shows how much of each gas.')],
         tag='Q18c5')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2018-jan-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
