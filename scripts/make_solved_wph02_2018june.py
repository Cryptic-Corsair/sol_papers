"""
WPH02/01 June 2018 (P51634A) - solved paper generator, Unit 2 Physics at Work.
House standard of the WPH02 June 2017 / January 2018 solved papers (playbook).

Methodology (unchanged):
  * the original Pearson question paper (clean archive copy) with an LXGW WenKai
    ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (Summer 2018,
    publications code WPH02_01_1806_MS), linked with because / so / and,
    nothing self-invented
  * every number is asserted with code before it is written, including the
    graph reading for Q15(b), which is extracted live from the printed PDF
    vectors and asserted to fall inside the mark scheme window
  * MCQ double lock (box rects verified against the PDF, letters re-checked
    against the mark scheme)
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, no semicolons anywhere in the ink

Owner instruction for drawing questions: no question in this paper asks the
candidate to draw or complete a diagram, and the mark scheme carries no worked
drawings, so this generator adds no diagrams and crops nothing.  The
crop-from-mark-scheme rule applies from this paper onward wherever a drawing
question exists.

Note on 18(a)(ii).  The printed question says "show that the value of R is
about 300 ohm" while the ratio in the official mark scheme gives 270 ohm.
The examiner report (WPH02_01_pef_20180815) resolves this explicitly, page 58,
"the show that value is 300 ohm, the calculated value should be somewhere
between 250 and 349 ohm" and "a candidate giving an answer of 270 on this
question (provided that the working was correct) could score both marks".
The ink therefore carries the mark scheme derivation to 270 ohm, inside the
printed acceptance band.  The mark scheme stays the only source of answers.
"""
import math
import shutil

import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2018-june.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2018-june-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2018-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue
RIGHT = 551.0                    # printed rows end at 550.0
TAIL_X = 413.0                   # every printed tail label ends at x = 407.6

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P51634A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Friday 18 May 2018' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'Mark Scheme (Results)' in _all_ms
assert 'Summer 2018' in _all_ms
assert 'WPH02_01_1806_MS' in _all_ms
assert 'WPH02' in _all_ms and 'Physics at Work' in _all_ms
assert 'Write your name here' not in _all_ms
assert len(doc) == 28 and len(ms_doc) == 17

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
MARKS = {11: 6, 12: 5, 13: 7, 14: 6, 15: 8, 16: 7, 17: 9, 18: 11, 19: 11}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 3 + 3
assert MARKS[12] == 3 + 2
assert MARKS[13] == 2 + 4 + 1
assert MARKS[14] == 2 + 2 + 2
assert MARKS[15] == 5 + 3
assert MARKS[16] == 4 + 3
assert MARKS[17] == 3 + 3 + 3
assert MARKS[18] == 2 + 2 + 2 + 2 + 3
assert MARKS[19] == 4 + 4 + 3
MS_MCQ = {1: 'B', 2: 'D', 3: 'A', 4: 'C', 5: 'C', 6: 'A', 7: 'A', 8: 'B',
          9: 'A', 10: 'D'}
# Q11(a)  resistance of the putty cylinder
_a11 = math.pi * (4.5e-3) ** 2
assert abs(_a11 - 6.3617e-5) < 1e-8 and round(_a11 * 1e5, 2) == 6.36
_r11 = 4.2e-2 * 0.075 / _a11
assert abs(_r11 - 49.516) < 0.05 and round(_r11, 1) == 49.5
assert round(_r11 / 10) * 10 == 50                # 2 s.f. printed answer
# Q12(a)  photon wavelength for the 1.8 eV drop
_e12 = 1.8 * 1.60e-19
assert abs(_e12 - 2.88e-19) < 1e-22 and round(_e12 * 1e19, 2) == 2.88
_l12 = 6.63e-34 * 3.00e8 / _e12
assert abs(_l12 - 6.906e-7) < 0.005e-7 and round(_l12 * 1e7, 1) == 6.9
# Q14(a)  speed of light in ice
_v14 = 3.00e8 / 1.31
assert abs(_v14 - 2.2901e8) < 1e5 and round(_v14 * 1e-8, 2) == 2.29
assert round(_v14 * 1e-8, 1) == 2.3               # printed 2.3e8
# Q14(c)  critical angle in the ice
_sin14 = 1.0 / 1.31
assert abs(_sin14 - 0.76336) < 1e-4 and round(_sin14, 3) == 0.763
_th14 = math.degrees(math.asin(_sin14))
assert abs(_th14 - 49.81) < 0.05 and round(_th14) == 50
# Q15(b)  internal resistance from the graph read (live check below)
_i15 = 0.51                                       # graph read, A
assert 0.50 <= _i15 <= 0.52
_r15 = (6.0 - 4.2) / _i15
assert abs(_r15 - 3.5294) < 1e-3 and round(_r15, 1) == 3.5
# Q16(a)  wavelength and path difference at A
_l16 = 340.0 / 567.0
assert abs(_l16 - 0.59965) < 1e-4 and round(_l16, 2) == 0.60
_pd16 = 4.00 - 3.10
assert abs(_pd16 - 0.90) < 1e-9
assert abs(_pd16 - 1.5 * round(_l16, 2)) < 1e-9   # 0.90 m = 3 lambda / 2
# Q17(a)  pulse echo distance
_rt17 = 3.00e8 * 2.6e-7
assert abs(_rt17 - 78.0) < 1e-6 and round(_rt17, 1) == 78.0
_s17 = _rt17 / 2.0
assert abs(_s17 - 39.0) < 1e-6 and round(_s17, 1) == 39.0
# Q18(a)(i)  p.d. across the 120 ohm resistor
_v18 = 9.0 * 120.0 / (120.0 + 110.0)
assert abs(_v18 - 4.6957) < 1e-3 and round(_v18, 1) == 4.7
# Q18(a)(ii)  bridge balance, mark scheme ratio
_r18 = 295.0 * 110.0 / 120.0
assert abs(_r18 - 270.417) < 0.01 and round(_r18) == 270
assert 250 <= _r18 <= 349                         # printed show-that band
# Q18(b)(i)  variable resistor from the 33.0 cm balance point
_r18b = 300.0 * 33.0 / 67.0
assert abs(_r18b - 147.76) < 0.01 and round(_r18b) == 148
assert round(_r18b / 10) * 10 == 150              # 2 s.f. printed answer
# Q19(a)(i)  photon energy vs work function
_e19 = 6.63e-34 * 2.0e15
assert abs(_e19 - 1.326e-18) < 1e-21 and round(_e19 * 1e18, 1) == 1.3
assert _e19 > 6.9e-19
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
                if _t and not (_t.count('\x11') / max(len(_t), 1) > 0.8
                               or _t.count('.') / max(len(_t), 1) > 0.8):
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


def tail_write(pno, tail_y, segs, x=TAIL_X, tag=''):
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
    return len(t) >= 8 and (t.count('\x11') / len(t) > 0.8
                            or t.count('.') / len(t) > 0.8)


def live_rows(pno):
    ys = set()
    for blk in doc[pno].get_text('dict')['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                if is_dots(sp['text']):
                    ys.add(round(sp['origin'][1], 2))
    return ys


ROWS = {
    7: [476.84, 505.01, 533.19, 561.37, 589.54, 617.7],
    8: [164.82, 193.0, 221.18, 249.35, 277.53, 305.71],
    10: [408.84, 437.02, 465.2, 493.37, 521.55, 549.72, 577.88, 662.23,
         690.41, 718.58, 746.76],
    11: [340.69, 368.87, 397.04, 425.22],
    12: [352.27, 380.45, 408.62, 436.8, 464.97, 493.15, 521.33, 549.5,
         633.83, 662.0],
    13: [580.77, 608.95, 637.12, 665.3, 693.46],
    14: [112.85, 141.02, 169.2, 197.37, 291.69, 319.87, 348.04, 376.22,
         404.38],
    15: [286.49, 314.67, 342.85, 371.02, 399.2, 427.37, 455.55, 483.73,
         511.9, 540.08],
    16: [559.06, 587.24, 615.41, 643.59, 671.77, 699.93],
    17: [459.75, 487.93, 516.1, 544.28, 572.45, 600.63, 628.8, 656.98],
    18: [178.82, 207.0, 235.18, 263.35, 291.53, 319.71],
    19: [419.31, 447.49, 475.66, 503.84, 532.01, 560.19, 588.35],
    20: [150.82, 179.0, 207.18, 235.35, 263.53, 291.71, 319.88, 428.19,
         456.36, 484.54, 512.72, 540.89, 569.07],
    21: [258.47, 286.65, 314.83, 343.0, 371.17, 696.09, 724.27, 752.44,
         780.62],
    22: [330.86, 359.03, 387.2, 501.22, 529.4, 557.57, 585.75, 650.25,
         678.43, 706.6, 734.78, 762.96],
    23: [417.7, 445.87, 474.05, 502.23, 530.4, 558.58],
    24: [126.85, 155.02, 183.2, 211.37, 239.55, 267.73, 295.9, 324.08,
         432.38, 460.56, 488.74, 516.91, 545.09, 573.26, 601.44, 629.61],
}
TAIL_ROWS = {
    7: [617.7],
    10: [577.88],
    13: [693.46],
    14: [404.38],
    16: [699.93],
    19: [588.35],
    21: [371.17],
    22: [387.2],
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

# every printed tail label must end at the x the tail writes assume
for _pno, _tails in TAIL_ROWS.items():
    for _ty in _tails:
        _found = False
        for _blk in doc[_pno].get_text('dict')['blocks']:
            for _ln in _blk.get('lines', []):
                for _s in _ln['spans']:
                    _y = _s['origin'][1]
                    _t = _s['text'].strip()
                    if abs(_y - _ty) < 5 and _s['bbox'][0] > 150 and '=' in _t \
                            and _t.count('\x11') / max(len(_t), 1) < 0.5:
                        assert abs(_s['bbox'][2] - 407.6) < 1.0, \
                            'tail label on p%d ends at %.1f, expected 407.6' % (_pno + 1, _s['bbox'][2])
                        _found = True
        assert _found, 'tail label not found on page %d at y %.1f' % (_pno + 1, _ty)
print('tail labels verified at x 407.6')

# =====================================================================
# MCQ: boxes verified live, crosses and margin notes
# =====================================================================
def live_boxes(pno):
    out = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return out


MCQ = [
    # (q, page idx, four option boxes as (x0, y0), answer idx, note x, y, xmax, note)
    (1, 1, [(60.4, 230.4), (60.4, 254.4), (60.4, 278.4), (60.4, 302.4)], 1,
     (240, 236, 545),
     'Two equal resistors R in parallel give R \u00f7 2, so 4 \u03a9 \u00f7 2 = 2 \u03a9, '
     'B.  A is the reciprocal of the correct answer, C is the resistance of a '
     'single 4 \u03a9 resistor, and D is the overall resistance of the two in '
     'series (8 \u03a9).'),
    (2, 1, [(60.4, 578.4), (60.4, 602.4), (60.4, 626.4), (60.4, 650.4)], 3,
     (240, 584, 545),
     'The amplitude (A), the time period (C) and the frequency (B, the '
     'reciprocal of the time period) can all be read from this displacement '
     'time graph.  The wavelength cannot, because the graph describes the '
     'motion of one point in time only, D.'),
    (3, 2, [(64.7, 158.4), (64.7, 182.4), (64.7, 206.4), (64.7, 230.4)], 0,
     (240, 165, 545),
     'The 41.1 cm reading is anomalous and is discarded.  The mean of the '
     'other three is (50.2 + 49.9 + 49.4) \u00f7 3 = 49.83, which is 49.8 cm to '
     'the nearest 0.1 cm, A.  C and D include the anomalous reading, and B is '
     'not given to the nearest 0.1 cm.'),
    (4, 2, [(64.7, 374.4), (64.7, 398.4), (64.7, 422.5), (64.7, 446.5)], 2,
     (60, 497, 545),
     'A short pulse duration is needed to enable more detail to be seen, C.  '
     'A larger number of pulses is not relevant (A), and the wavelength (B) '
     'and the energy (D) of the ultrasound are not determined by the pulse '
     'length.'),
    (5, 3, [(60.4, 254.4), (60.4, 278.4), (60.4, 302.4), (60.4, 326.4)], 2,
     (60, 569, 545),
     'The pattern on the screen is an interference pattern, which shows the '
     'electrons being diffracted by the graphite crystal, C.  Attraction (A), '
     'scattering (B) and refraction (D) would not produce an interference '
     'pattern.'),
    (6, 3, [(60.4, 446.4), (60.4, 470.4), (60.4, 494.4), (60.4, 518.4)], 0,
     (60, 648, 545),
     'Radiation flux is useful power per unit area, so flux = 500 \u00d7 0.30 '
     '\u00f7 2.0 = 75 W m\u207b\u00b2, A.  B (500 \u00d7 0.30) calculates '
     'power rather than intensity, C (500 \u00f7 2.0) omits the efficiency, '
     'and D (500 \u00f7 2.0 \u00f7 0.30) uses the efficiency incorrectly.'),
    (7, 4, [(64.7, 206.4), (64.7, 242.4), (64.7, 278.4), (64.7, 302.4)], 0,
     (240, 212, 545),
     'The bars are in series, so they carry the same current, and I = nqvA '
     'makes the drift velocity inversely proportional to the cross sectional '
     'area.  Bar N has sides of 2x and so four times the cross sectional area '
     'of bar M, giving v \u00f7 4, A.  B would be right if N had twice the '
     'area, and C and D are the reciprocals of B and A.'),
    (8, 5, [(60.4, 434.4), (60.4, 458.4), (60.4, 482.4), (60.4, 506.4)], 1,
     (60, 761, 545),
     'The lamp current changes rapidly at switch-on, so the reason for the '
     'data logger is that it can take readings in short time intervals, B.  '
     'An ammeter could have a similar precision (A), the experiment does not '
     'take a long time (C), and a graph can be plotted without a data logger '
     '(D).'),
    (9, 5, [(60.4, 602.4), (60.4, 638.4), (60.4, 674.4), (60.4, 710.4)], 0,
     (340, 612, 545),
     'Work done W = VIt, and the area under the current time graph equals '
     'It, so the work done is V \u00d7 (area under graph), A.  B divides the '
     'area by V, and C and D use the gradient of the graph, which is not '
     'equal to It.'),
    (10, 6, [(64.7, 122.4), (64.7, 146.4), (64.7, 170.4), (64.7, 194.4)], 3,
     (60, 290, 545),
     'Heating the thermistor releases many more conduction electrons, and '
     'this has the greatest impact on its resistance, D.  The increased '
     'kinetic energy of the electrons (A) would not on its own affect the '
     'resistance, and more lattice vibrations (B) or more collisions (C) are '
     'not as significant a factor as D.'),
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
# printed graph extraction (Q15b filament lamp curve, live read)
# =====================================================================
def _cubic_xy(it, n=1000):
    p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
    pts = []
    for k in range(n + 1):
        u = k / n
        m = 1.0 - u
        pts.append((m ** 3 * p0.x + 3 * m * m * u * p1.x + 3 * m * u * u * p2.x + u ** 3 * p3.x,
                    m ** 3 * p0.y + 3 * m * m * u * p1.y + 3 * m * u * u * p2.y + u ** 3 * p3.y))
    return pts


# ---- Q15(b) graph (page idx 16)  filament lamp I against V ----
# calibration is taken live from the printed axes and tick marks
_p = 16
_page = doc[_p]
_xticks, _yticks, _haxis_y, _vaxis_x = [], [], None, None
for dr in _page.get_drawings():
    r = dr['rect']
    _col = dr.get('color') or dr.get('fill')
    _dark = _col is not None and _col[0] < 0.4
    if not _dark:
        continue
    if 5.5 < r.width < 7.0 and r.height < 1.0 and 177 < r.x0 < 180 and 85 < r.y0 < 240:
        _yticks.append((r.y0 + r.y1) / 2.0)          # 600 mA down to 100 mA
    if r.width < 1.0 and 5.5 < r.height < 7.0 and 263 < r.y0 < 271 and 180 < r.x0 < 415:
        _xticks.append((r.x0 + r.x1) / 2.0)          # 8.0 V down to 1.0 V
    if len(dr['items']) == 2 and r.width > 200 and r.height > 150:
        assert abs(r.y1 - 263.0) < 1.0 and abs(r.x0 - 185.0) < 1.0, \
            'printed axes moved (%.1f, %.1f)' % (r.x0, r.y1)
assert len(_yticks) == 6, 'expected 6 y tick marks, got %d' % len(_yticks)
assert len(_xticks) == 8, 'expected 8 x tick marks, got %d' % len(_xticks)
_yticks.sort()                           # 600 mA ... 100 mA (top to bottom)
_xticks.sort()                           # 1.0 V ... 8.0 V (left to right)
_yspace = sum(_yticks[_k + 1] - _yticks[_k] for _k in range(5)) / 5.0
_xspace = sum(_xticks[_k + 1] - _xticks[_k] for _k in range(7)) / 7.0
Y0 = _yticks[5] + _yspace                # I = 0, one tick spacing below 100 mA
YmA = _yspace / 100.0                    # pt per mA
X0 = _xticks[0] - _xspace                # V = 0, one tick spacing left of 1.0 V
XSV = _xspace                            # pt per volt
assert abs(YmA - 0.2835) < 0.004 and abs(XSV - 28.34) < 0.2, \
    'graph scale implausible (%.4f pt/mA, %.3f pt/V)' % (YmA, XSV)
print('graph calibration I0 y=%.1f, %.4f pt/mA, V0 x=%.1f, %.3f pt/V'
      % (Y0, YmA, X0, XSV))
_curve = None
for dr in _page.get_drawings():
    r = dr['rect']
    _kinds = [it[0] for it in dr.get('items', [])]
    if dr.get('color') and dr['color'][0] < 0.4 and len(_kinds) >= 3 \
            and set(_kinds) <= {'c', 'l'} and 170 < r.x0 < 200 \
            and 80 < r.y0 < 110 and r.width > 180 and 120 < r.height < 190:
        _curve = dr
assert _curve is not None, 'filament lamp curve path not found'
_cpts = []
for it in _curve.get('items', []):
    if it[0] == 'c':
        _cpts += _cubic_xy(it, 1500)
    elif it[0] == 'l':
        _a, _b = it[1], it[2]
        _cpts += [(_a.x, _a.y), (_b.x, _b.y)]
assert len(_cpts) > 200, 'curve sampling failed (%d pts)' % len(_cpts)
_x_read = X0 + 4.2 * XSV
_best = min(_cpts, key=lambda p: abs(p[0] - _x_read))
_i_read = (Y0 - _best[1]) / YmA
assert 500.0 <= _i_read <= 520.0, \
    'graph read at 4.2 V gives %.1f mA, outside the MS window 500 to 520' % _i_read
assert abs(_i_read - 510.0) <= 5.0, \
    'graph read %.1f mA too far from the written 510 mA' % _i_read
print('Q15b curve verified, I(4.2 V) = %.1f mA' % _i_read)

# =====================================================================
# SECTION B
# =====================================================================

# ---- p8 / Q11(a) (3): resistance of the putty cylinder ----
p = 7
ink_line(p, 476.84, [t_('The cross sectional area is A = \u03c0r'), sup('2'),
                     t_(' = \u03c0 \u00d7 (4.5 \u00d7 10'), sup('\u22123'), t_(' m)'), sup('2'),
                     t_(' = 6.36 \u00d7 10'), sup('\u22125'), t_(' m'), sup('2'), t_('.')],
         tag='Q11a1')
ink_line(p, 505.01, [t_('From R = \u03c1L \u00f7 A with \u03c1 = 4.2 \u00d7 10'),
                     sup('\u22122'), t_(' \u03a9 m and L = 0.075 m,')],
         tag='Q11a2')
ink_line(p, 533.19, [t_('R = (4.2 \u00d7 10'), sup('\u22122'), t_(' \u00d7 0.075) \u00f7 (6.36 \u00d7 10'),
                     sup('\u22125'), t_(') = 49.5 \u03a9.')], tag='Q11a3')
tail_write(p, 617.7, [t_('50 \u03a9')], tag='Q11a-tail')

# ---- p9 / Q11(b) (3): why the fatter cylinder gets hotter ----
p = 8
ink_line(p, 164.82, [t_('The larger cross sectional area gives the bigger cylinder a lower')],
         tag='Q11b1')
ink_line(p, 193.0, [t_('resistance (R = \u03c1L \u00f7 A), and the cylinders are in parallel across')],
         tag='Q11b2')
ink_line(p, 221.18, [t_('the battery, so the same p.d. V is across each of them.')],
         tag='Q11b3')
ink_line(p, 249.35, [t_('From P = V'), sup('2'), t_(' \u00f7 R, the lower resistance cylinder dissipates')],
         tag='Q11b4')
ink_line(p, 277.53, [t_('more power, so it transfers energy at a greater rate and reaches a')],
         tag='Q11b5')
ink_line(p, 305.71, [t_('higher temperature than the other cylinder.')], tag='Q11b6')

# ---- p11 / Q12(a) (3): wavelength of the emitted radiation ----
p = 10
ink_line(p, 408.84, [t_('The electron falls from \u22125.85 eV to \u22127.65 eV, so \u0394E = '
                       '(\u22125.85 \u2212 (\u22127.65)) eV')],
         tag='Q12a1')
ink_line(p, 437.02, [t_('= 1.8 eV = 1.8 \u00d7 1.60 \u00d7 10'), sup('\u221219'),
                      t_(' = 2.88 \u00d7 10'), sup('\u221219'), t_(' J.')], tag='Q12a2')
ink_line(p, 465.2, [t_('From E = hc \u00f7 \u03bb, \u03bb = (6.63 \u00d7 10'), sup('\u221234'),
                    t_(' \u00d7 3.00 \u00d7 10'), sup('8'), t_(') \u00f7 (2.88 \u00d7 10'),
                    sup('\u221219'), t_(')')],
         tag='Q12a3')
ink_line(p, 493.37, [t_('= 6.9 \u00d7 10'), sup('\u22127'), t_(' m.')], tag='Q12a4')
tail_write(p, 577.88, [t_('6.9 \u00d7 10'), sup('\u22127'), t_(' m')], tag='Q12a-tail')

# ---- p11 / Q12(b) (2): why different metals give different colours ----
ink_line(p, 662.23, [t_('Each metal has its own unique set of energy levels, so the energy')],
         tag='Q12b1')
ink_line(p, 690.41, [t_('differences possible in its atoms are unique to that metal.')],
         tag='Q12b2')
ink_line(p, 718.58, [t_('Only certain differences are possible, so only certain wavelengths of')],
         tag='Q12b3')
ink_line(p, 746.76, [t_('light are emitted, and each metal gives its own colours in the flame.')],
         tag='Q12b4')

# ---- p12 / Q13(a) (2): plane polarised light ----
p = 11
ink_line(p, 340.69, [t_('Plane polarised light is a light wave whose oscillations (vibrations)')],
         tag='Q13a1')
ink_line(p, 368.87, [t_('are in one plane only, and that plane contains the direction in')],
         tag='Q13a2')
ink_line(p, 397.04, [t_('which the wave travels.')], tag='Q13a3')

# ---- p13 / Q13(b) (4, starred): why the transmitted intensity varies ----
p = 12
ink_line(p, 352.27, [t_('The transmitted intensity is a maximum at 0\u00b0, 180\u00b0 and '
                       '360\u00b0, where the filter')],
         tag='Q13b1')
ink_line(p, 380.45, [t_('is parallel to the plane of the polarised light.  As the filter is')],
         tag='Q13b2')
ink_line(p, 408.62, [t_('rotated, only the component of the light parallel to the filter is')],
         tag='Q13b3')
ink_line(p, 436.8, [t_('transmitted (the perpendicular component is absorbed), so the intensity')],
         tag='Q13b4')
ink_line(p, 464.97, [t_('falls to a minimum at 90\u00b0 and 270\u00b0, where the filter is')],
         tag='Q13b5')
ink_line(p, 493.15, [t_('perpendicular to the plane of the polarised light.')], tag='Q13b6')
ink_line(p, 521.33, [t_('The intensity never falls to zero, because the light from the sky is')],
         tag='Q13b7')
ink_line(p, 549.5, [t_('not completely polarised.')], tag='Q13b8')

# ---- p13 / Q13(c) (1): why the clouds do not darken ----
ink_line(p, 633.83, [t_('The light from the clouds is unpolarised (much less polarised than the')],
         tag='Q13c1')
ink_line(p, 662.0, [t_('light from the sky), so the filter cannot reduce it as much.')],
         tag='Q13c2')

# ---- p14 / Q14(a) (2): speed of light in ice ----
p = 13
ink_line(p, 580.77, [t_('The refractive index is n = c \u00f7 v, so 1.31 = 3.00 \u00d7 10'),
                      sup('8'), t_(' \u00f7 v.')], tag='Q14a1')
ink_line(p, 608.95, [t_('v = 3.00 \u00d7 10'), sup('8'), t_(' \u00f7 1.31 = 2.29 \u00d7 10'),
                     sup('8'), t_(' m s'), sup('\u22121'), t_('.')],
         tag='Q14a2')
tail_write(p, 693.46, [t_('2.3 \u00d7 10'), sup('8'), t_(' m s'), sup('\u22121')],
           tag='Q14a-tail')

# ---- p15 / Q14(b) (2): why ray B refracts into the bubble ----
p = 14
ink_line(p, 112.85, [t_('The angle of incidence of ray B at the bubble surface is less than the')],
         tag='Q14b1')
ink_line(p, 141.02, [t_('critical angle, so the ray refracts away from the normal instead of')],
         tag='Q14b2')
ink_line(p, 169.2, [t_('totally internally reflecting, and it speeds up as it enters the air')],
         tag='Q14b3')
ink_line(p, 197.37, [t_('(air has a lower refractive index than ice).')], tag='Q14b4')

# ---- p15 / Q14(c) (2): minimum size of the angle theta ----
ink_line(p, 291.69, [t_('At the critical angle the angle of refraction is 90\u00b0, so '
                       'sin \u03b8 \u00f7 sin 90\u00b0 = 1 \u00f7 1.31.')],
         tag='Q14c1')
ink_line(p, 319.87, [t_('sin \u03b8 = 1 \u00f7 1.31 = 0.763, so \u03b8 = sin'),
                     sup('\u22121'), t_('(0.763) = 49.8\u00b0.')], tag='Q14c2')
tail_write(p, 404.38, [t_('50\u00b0')], tag='Q14c-tail')

# ---- p16 / Q15(a) (5, starred): shape of the lamp graph ----
p = 15
ink_line(p, 286.49, [t_('As the p.d. increases the current increases, and the larger current')],
         tag='Q15a1')
ink_line(p, 314.67, [t_('makes the filament of the lamp hotter, so its temperature rises.')],
         tag='Q15a2')
ink_line(p, 342.85, [t_('In the hotter lattice the ions vibrate with greater amplitude, and the')],
         tag='Q15a3')
ink_line(p, 371.02, [t_('conduction electrons collide with the ions at a greater rate.')],
         tag='Q15a4')
ink_line(p, 399.2, [t_('These more frequent collisions make the rate of increase of current')],
         tag='Q15a5')
ink_line(p, 427.37, [t_('with p.d. decrease, so the graph curve levels off at higher p.d.')],
         tag='Q15a6')

# ---- p17 / Q15(b) (3): internal resistance of the battery ----
p = 16
ink_line(p, 559.06, [t_('Reading across from V = 4.2 V on the graph, the current is I = 0.51 A.')],
         tag='Q15b1')
ink_line(p, 587.24, [t_('The sum of the p.d.s round the circuit equals the e.m.f., so')],
         tag='Q15b2')
ink_line(p, 615.41, [t_('6.0 V = 4.2 V + (0.51 A \u00d7 r), giving r = (6.0 \u2212 4.2) \u00f7 0.51')],
         tag='Q15b3')
ink_line(p, 643.59, [t_('= 3.5 \u03a9.')], tag='Q15b4')
tail_write(p, 699.93, [t_('3.5 \u03a9')], tag='Q15b-tail')

# ---- p18 / Q16(a) (4): why the sound at A is quiet ----
p = 17
ink_line(p, 459.75, [t_('The wavelength of the sound is \u03bb = v \u00f7 f = 340 \u00f7 567 = 0.60 m.')],
         tag='Q16a1')
ink_line(p, 487.93, [t_('The path difference at A is 4.00 \u2212 3.10 = 0.90 m, which is')],
         tag='Q16a2')
ink_line(p, 516.1, [t_('3\u03bb \u00f7 2, so the wave from S'), sub('2'),
                    t_(' arrives at A in antiphase with the wave from S'), sub('1'), t_('.')],
         tag='Q16a3')
ink_line(p, 544.28, [t_('The two waves superpose destructively, giving a minimum (zero)')],
         tag='Q16a4')
ink_line(p, 572.45, [t_('amplitude, so almost nothing is heard at A (a quiet sound).')],
         tag='Q16a5')

# ---- p19 / Q16(b) (3): how the two methods stop standing waves ----
p = 18
ink_line(p, 178.82, [t_('Soft fabrics absorb the energy of the sound waves, so less sound is')],
         tag='Q16b1')
ink_line(p, 207.0, [t_('reflected around the hall to superpose with the incident waves.')],
         tag='Q16b2')
ink_line(p, 235.18, [t_('Tiles placed at varying angles reflect the sound in many different')],
         tag='Q16b3')
ink_line(p, 263.35, [t_('directions, so the reflected waves no longer superpose with the incident')],
         tag='Q16b4')
ink_line(p, 291.53, [t_('waves in one place, and standing waves cannot form.')],
         tag='Q16b5')

# ---- p20 / Q17(a) (3): distance from the pulse echo ----
p = 19
ink_line(p, 419.31, [t_('The pulse travels from the car to the truck and back, so 2s = v \u00d7 t')],
         tag='Q17a1')
ink_line(p, 447.49, [t_('with v = 3.00 \u00d7 10'), sup('8'), t_(' m s'), sup('\u22121'),
                     t_(' and t = 2.6 \u00d7 10'), sup('\u22127'), t_(' s.')], tag='Q17a2')
ink_line(p, 475.66, [t_('2s = 3.00 \u00d7 10'), sup('8'), t_(' \u00d7 2.6 \u00d7 10'),
                     sup('\u22127'), t_(' = 78 m, so s = 39 m.')], tag='Q17a3')
tail_write(p, 588.35, [t_('39 m')], tag='Q17a-tail')

# ---- p21 / Q17(b)(i) (3): Doppler detection of the slower truck ----
p = 20
ink_line(p, 150.82, [t_('The microwaves reflected from the truck have their frequency changed')],
         tag='Q17bi1')
ink_line(p, 179.0, [t_('(Doppler effect) whenever there is relative motion between the car')],
         tag='Q17bi2')
ink_line(p, 207.18, [t_('and the truck.  When the truck slows down, the gap between the car')],
         tag='Q17bi3')
ink_line(p, 235.35, [t_('and the truck closes, so the frequency received by the car is higher')],
         tag='Q17bi4')
ink_line(p, 263.53, [t_('(the reflected wavelength is shorter) than before.')],
         tag='Q17bi5')

# ---- p21 / Q17(b)(ii) (3): why accidents are less likely ----
ink_line(p, 428.19, [t_('The new car detects the decrease in speed and applies the brakes more')],
         tag='Q17bii1')
ink_line(p, 456.36, [t_('quickly than a conventional driver could, because the car has')],
         tag='Q17bii2')
ink_line(p, 484.54, [t_('negligible reaction time (a driver needs time to react).')],
         tag='Q17bii3')
ink_line(p, 512.72, [t_('It therefore maintains its distance from the vehicle in front, and the')],
         tag='Q17bii4')
ink_line(p, 540.89, [t_('thinking and stopping distances are less, so collisions are less')],
         tag='Q17bii5')
ink_line(p, 569.07, [t_('likely.')], tag='Q17bii6')

# ---- p22 / Q18(a)(i) (2): p.d. across the 120 ohm resistor ----
p = 21
ink_line(p, 258.47, [t_('The 120 \u03a9 and 110 \u03a9 resistors are in series across the battery, so')],
         tag='Q18ai1')
ink_line(p, 286.65, [t_('the p.d. divides in the ratio of the resistances,')],
         tag='Q18ai2')
ink_line(p, 314.83, [t_('V = 9.0 \u00d7 120 \u00f7 (120 + 110) = 9.0 \u00d7 120 \u00f7 230 = 4.7 V.')],
         tag='Q18ai3')
tail_write(p, 371.17, [t_('4.7 V')], tag='Q18ai-tail')

# ---- p22 / Q18(a)(ii) (2): show that R is about 300 ohm ----
ink_line(p, 696.09, [t_('The voltmeter reads zero, so the p.d. across the variable resistor')],
         tag='Q18aii1')
ink_line(p, 724.27, [t_('equals the p.d. across the 120 \u03a9 resistor, and the p.d. across R')],
         tag='Q18aii2')
ink_line(p, 752.44, [t_('equals the p.d. across the 110 \u03a9 resistor.  Dividing gives')],
         tag='Q18aii3')
ink_line(p, 780.62, [t_('295 \u00f7 R = 120 \u00f7 110, so R = 295 \u00d7 110 \u00f7 120 = 270 \u03a9.'),
         ], tag='Q18aii4')

# ---- p23 / Q18(b)(i) (2): resistance of the variable resistor ----
p = 22
ink_line(p, 330.86, [t_('The voltmeter reads zero, so the p.d. across XW equals the p.d. across the')],
         tag='Q18bi1')
ink_line(p, 359.03, [t_('variable resistor, and R \u00f7 300 \u03a9 = 33.0 \u00f7 67.0, so R = 148 \u03a9.')],
         tag='Q18bi2')
tail_write(p, 387.2, [t_('150 \u03a9')], tag='Q18bi-tail')

# ---- p23 / Q18(b)(ii) (2): the error from the thinner wire ----
ink_line(p, 501.22, [t_('The thinner section of wire between X and W has a greater resistance')],
         tag='Q18bii1')
ink_line(p, 529.4, [t_('than an equal length of the rest of the wire, so more of the total')],
         tag='Q18bii2')
ink_line(p, 557.57, [t_('p.d. is dropped across XW than the length ratio suggests, and the')],
         tag='Q18bii3')
ink_line(p, 585.75, [t_('actual resistance of the variable resistor is greater (measured value lower).')],
         tag='Q18bii4')

# ---- p23 / Q18(b)(iii) (3): checking that the wire is uniform ----
ink_line(p, 650.25, [t_('Measure the diameter of the wire with a micrometer screw gauge')],
         tag='Q18biii1')
ink_line(p, 678.43, [t_('(or digital calipers), at several different places along the wire')],
         tag='Q18biii2')
ink_line(p, 706.6, [t_('and at different orientations (turn the micrometer between readings).')],
         tag='Q18biii3')
ink_line(p, 734.78, [t_('If the values are the same or similar, the wire is uniform.')],
         tag='Q18biii4')

# ---- p24 / Q19(a)(i) (4): why the gold leaf falls ----
p = 23
ink_line(p, 417.7, [t_('The energy of one photon is E = hf = 6.63 \u00d7 10'), sup('\u221234'),
                    t_(' \u00d7 2.0 \u00d7 10'), sup('15')],
         tag='Q19ai1')
ink_line(p, 445.87, [t_('= 1.3 \u00d7 10'), sup('\u221218'), t_(' J, which is greater than the '
                       'work function of zinc')],
         tag='Q19ai2')
ink_line(p, 474.05, [t_('(6.9 \u00d7 10'), sup('\u221219'), t_(' J), so photons have enough energy '
                       'to free electrons')],
         tag='Q19ai3')
ink_line(p, 502.23, [t_('from the zinc surface, and the released electrons carry away the')],
         tag='Q19ai4')
ink_line(p, 530.4, [t_('negative charge, so the electroscope loses charge and the gold')],
         tag='Q19ai5')
ink_line(p, 558.58, [t_('leaf falls.')], tag='Q19ai6')

# ---- p25 / Q19(a)(ii) (4): lower intensity, same frequency ----
p = 24
ink_line(p, 126.85, [t_('One photon interacts with one electron, and with the same frequency')],
         tag='Q19aii1')
ink_line(p, 155.02, [t_('each photon carries the same energy, so the photon energy remains')],
         tag='Q19aii2')
ink_line(p, 183.2, [t_('constant however intense the ultraviolet is.')], tag='Q19aii3')
ink_line(p, 211.37, [t_('At the lower intensity fewer photons arrive each second, so fewer')],
         tag='Q19aii4')
ink_line(p, 239.55, [t_('electrons are released each second (a slower rate of emission), and')],
         tag='Q19aii5')
ink_line(p, 267.73, [t_('the gold leaf deflection reduces more slowly (the leaf takes more')],
         tag='Q19aii6')
ink_line(p, 295.9, [t_('time to fall).')], tag='Q19aii7')

# ---- p25 / Q19(b) (3): why the wave model fails ----
ink_line(p, 432.38, [t_('In the photoelectric effect electrons are emitted instantaneously, even')],
         tag='Q19b1')
ink_line(p, 460.56, [t_('at low intensity, while the wave model predicts that electrons would')],
         tag='Q19b2')
ink_line(p, 488.74, [t_('only be emitted after a time delay.')], tag='Q19b3')
ink_line(p, 516.91, [t_('There is also a minimum frequency below which no electrons are emitted')],
         tag='Q19b4')
ink_line(p, 545.09, [t_('at all, while the wave model would allow emission at any frequency.')],
         tag='Q19b5')
ink_line(p, 573.26, [t_('Brighter light does not increase the kinetic energy of the emitted')],
         tag='Q19b6')
ink_line(p, 601.44, [t_('electrons, while the wave model predicts that it would.')],
         tag='Q19b7')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2018-june-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
