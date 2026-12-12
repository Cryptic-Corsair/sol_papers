"""
WPH02/01 June 2019 (P51605A) - solved paper generator, Unit 2 Physics at Work.
House standard of the WPH02 June 2017 / January 2018 solved papers.

Methodology (unchanged):
  * the original Pearson question paper (PMT copy, PMT corner stamp removed by
    byte surgery on the (PMT)Tj Form XObject, scripts/clean_wph02_2019june_pmt.py)
    with an LXGW WenKai ink layer aligned to the printed dotted answer rows
  * every answer line is built from the mark-scheme points (WPH02_01_MS_1906,
    Pearson official file WPH02_01_rms_20190815.pdf), linked with because /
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

SRC = '/home/z/my-project/work/sources/wph02-2019-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph02-2019-june-ms.pdf'
OUT = '/home/z/my-project/download/wph02-2019-june-solved.pdf'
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
assert 'P51605A' in _all_qp and 'WPH02/01' in _all_qp
assert 'Friday 17 May 2019' in _all_qp
assert 'Physics at Work' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
for _bad in ('dynamicpapers', 'shawonnotes', 'physicsandmaths', 'xtremepapers',
             'pastpaperhub', 'papersdaddy', 'pmt'):
    assert _bad not in _all_qp.lower(), 'source stamp found in QP'
assert 'WPH02' in _all_ms and 'June 2019' in _all_ms
assert 'WPH02_01_MS_1906' in _all_ms
assert 'Physics at Work' in _all_ms
assert len(doc) == 28 and len(ms_doc) == 13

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
MARKS = {11: 5, 12: 6, 13: 8, 14: 8, 15: 8, 16: 8, 17: 12, 18: 15}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks, from the mark scheme
assert MARKS[11] == 3 + 2
assert MARKS[12] == 2 + 4
assert MARKS[13] == 4 + 1 + 3
assert MARKS[14] == 6 + 2
assert MARKS[15] == 5 + 3
assert MARKS[16] == 3 + 3 + 2
assert MARKS[17] == 2 + 3 + 3 + 2 + 2
assert MARKS[18] == 4 + 2 + 3 + 2 + 2 + 2
MS_MCQ = {1: 'D', 2: 'A', 3: 'B', 4: 'B', 5: 'A', 6: 'B', 7: 'C', 8: 'B',
          9: 'B', 10: 'A'}
# Q11(a)  resistance of the nichrome wire, show that about 1100 ohm
_r11 = 0.0500e-3 / 2.0
assert abs(_r11 - 2.50e-5) < 1e-10
_a11 = math.pi * _r11 ** 2
assert abs(_a11 - 1.96350e-9) < 1e-13 and round(_a11 * 1e9, 2) == 1.96
_R11 = 1.50e-6 * 1.40 / _a11
assert abs(_R11 - 1069.51) < 0.5 and round(_R11 * 1e-3, 2) == 1.07
assert round(_R11, -2) == 1100.0
# Q12(b)  photoelectric maximum velocity, MS target 1.5e6 m/s
_phi12 = 4.3 * 1.60e-19
assert abs(_phi12 - 6.88e-19) < 1e-23 and round(_phi12 * 1e19, 2) == 6.88
_f12 = 3.00e8 / 1.2e-7
assert abs(_f12 - 2.50e15) < 1e11 and round(_f12 * 1e-15, 2) == 2.50
_hf12 = 6.63e-34 * _f12
assert abs(_hf12 - 1.6575e-18) < 1e-23 and round(_hf12 * 1e18, 2) == 1.66
_ek12 = _hf12 - _phi12
assert abs(_ek12 - 9.695e-19) < 1e-22
# the printed rounded form 9.70e-19 (round half up, as the MS prints it)
from decimal import Decimal, ROUND_HALF_UP
assert Decimal(repr(_ek12 * 1e19)).quantize(Decimal('0.01'),
                                            rounding=ROUND_HALF_UP) == Decimal('9.70')
_v12 = math.sqrt(2.0 * _ek12 / 9.11e-31)
assert abs(_v12 - 1.45891e6) < 1e3 and round(_v12 * 1e-6, 2) == 1.46
assert round(_v12 * 1e-6, 1) == 1.5
_vsq12 = 2.0 * _ek12 / 9.11e-31
assert abs(_vsq12 - 2.12843e12) < 1e6 and round(_vsq12 * 1e-12, 2) == 2.13
# Q13(a)  solar panel efficiency, MS target 0.17 or 17 percent
_pin13 = 800.0 * 1.6 * 0.95
assert abs(_pin13 - 1216.0) < 1e-9
_pout13 = 29.0 * 7.3
assert abs(_pout13 - 211.7) < 1e-9 and round(_pout13) == 212
_eff13 = _pout13 / _pin13
assert abs(_eff13 - 0.174098) < 1e-5 and round(_eff13, 3) == 0.174
assert round(_eff13, 2) == 0.17
# Q13(b)(ii)  internal resistance, MS target 3.6 ohm
_r13 = (55.0 - 29.0) / 7.3
assert abs(_r13 - 3.56164) < 1e-4 and round(_r13, 2) == 3.56
assert round(_r13, 1) == 3.6
# Q16(b)  pulse length vs round trip
_s16 = 3.0e8 * 5.0e-9
assert abs(_s16 - 1.5) < 1e-12
_rt16 = 2.0 / 3.0e8
assert abs(_rt16 - 6.6667e-9) < 1e-12 and round(_rt16 * 1e9, 1) == 6.7
assert _s16 < 2.0
# Q17(c)(i)  critical angle plastic to liquid, MS target 60 degrees (60.4)
_sc17 = 2.0 / 2.3
assert abs(_sc17 - 0.869565) < 1e-5 and round(_sc17, 3) == 0.87
_c17 = math.degrees(math.asin(_sc17))
assert abs(_c17 - 60.4082) < 1e-3 and round(_c17, 1) == 60.4
assert round(_c17) == 60
# Q17(c)(ii)  refraction into the liquid, drawn from the printed geometry
# (angles extracted live from the printed hypotenuse below)
# Q18(b)(ii)  lamp resistance at switch closure, MS window 4.3 to 4.5 ohm
# (V1 = the printed curve start, extracted live below, MS window 4.80 to 4.90)
# Q18(b)(iii)  power in the 5.1 ohm resistor at switch closure
print('base numeric assertions passed')

# =====================================================================
# ink helpers (reference-paper style, one colour)
# =====================================================================
PROBLEMS = []
SPANS = {}
BOXES = {}
RULES = {}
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
    # printed horizontal rules (full-width strokes under Total lines). Notes
    # must never cross one, but drawn answer graphics may legitimately touch
    # diagram strokes, so this list is only consulted by wrap_note.
    RULES[_pno] = [fitz.Rect(_dr['rect']) for _dr in doc[_pno].get_drawings()
                   if _dr['rect'].height < 2.5 and _dr['rect'].width > 80]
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


def tail_write(pno, tail_y, segs, x=415.0, tag=''):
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
        for rr in RULES[pno]:
            if rect.intersects(rr):
                PROBLEMS.append('p%d note %r crosses printed rule %s'
                                % (pno + 1, ln[:28], rr))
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
    7: [342.34, 370.51, 398.69, 426.86, 615.33, 643.51, 671.68, 699.86],
    8: [164.88, 193.06, 221.23, 249.41, 405.68, 433.86, 462.03, 490.21,
        518.38, 546.56],
    9: [230.86, 259.03, 287.21, 315.39, 343.56],
    10: [164.88, 193.06, 287.38, 315.55, 343.73],
    11: [474.73, 502.91, 531.08, 559.26, 587.44, 615.61, 643.79, 671.96,
         700.14, 728.32, 756.49, 784.67],
    12: [164.88, 193.06, 221.23, 249.41],
    13: [357.92, 386.1, 414.28, 442.45, 470.63, 498.8, 526.98],
    14: [421.79, 449.96, 478.14, 506.32],
    16: [171.73, 197.73, 223.72, 249.72, 275.72, 301.72, 384.71, 410.7,
         436.7, 462.7, 488.7, 611.68, 637.68, 663.68, 689.68],
    17: [364.85, 393.03, 421.2, 585.87, 614.04, 642.22, 670.39, 698.57],
    18: [364.31, 391.31, 418.31, 675.31, 702.31, 729.31, 756.31],
    20: [298.51, 326.69, 354.87, 383.04, 411.22, 439.39, 467.57],
    21: [442.84, 471.02, 499.19, 527.37, 593.51, 621.69, 649.86, 678.04],
    22: [126.9, 155.08, 319.75, 347.92, 376.1, 404.27, 470.42, 498.59,
         526.77, 554.94],
}
TAIL_ROWS = {
    8: [687.41],
    9: [456.24],
    10: [456.42],
    18: [526.31],
    21: [762.55],
    22: [239.59],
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
    # (page idx, [(box x, box top) for A-D], answer idx, (note x, note y, note xmax), note)
    (1, [(190.1, 314.4), (377.3, 314.4), (190.1, 446.5), (377.3, 446.5)], 3,
     (266, 240, 372),
     'The thermistor conducts better as it warms, so the graph steepens, '
     'D.  A, B and C show the resistor, lamp and diode.'),
    (1, [(60.5, 542.5), (60.5, 566.5), (60.5, 590.5), (60.5, 614.5)], 0,
     (325, 548, 545),
     'Microwaves carry the mobile phone network, A.  X-rays image broken '
     'bones, gamma rays sterilise hospital equipment and light is used to '
     'test eyesight for short sight.'),
    (2, [(64.8, 230.5), (64.8, 362.5), (64.8, 494.5), (64.8, 626.5)], 1,
     (60, 742, 545),
     'The graph must have zero displacement at every compression and a '
     'wavelength equal to the spacing of the compressions, B.  A and D show '
     'too great a wavelength and C puts maximum displacement at a '
     'compression.'),
    (3, [(60.5, 206.4), (60.5, 242.4), (60.5, 278.4), (60.5, 314.4)], 1,
     (140, 218, 545),
     'The pattern shows three complete loops, so l = 3 \u00d7 (\u03bb \u00f7 2) = '
     '1.5\u03bb, which gives \u03bb = 2l \u00f7 3, B.  The wavelength is the '
     'distance between alternate nodes.'),
    (3, [(60.5, 602.5), (60.5, 626.5), (60.5, 650.5), (60.5, 674.5)], 0,
     (438, 606, 545),
     'The two rotations must differ by 90\u00b0 or 270\u00b0 for parallel '
     'filters.  Only A gives 270\u00b0 (315 \u2212 45).  B gives 180\u00b0, C '
     'and D 225\u00b0.'),
    (4, [(64.8, 314.5), (64.8, 338.5), (64.8, 362.5), (64.8, 386.5)], 1,
     (255, 322, 545),
     'The electron diffraction pattern needs diffraction and superposition, '
     'B.  Refraction and polarisation are not occurring, so A, C and D are '
     'wrong.'),
    (4, [(64.8, 674.5), (64.8, 698.6), (64.8, 722.6), (64.8, 746.6)], 2,
     (135, 690, 545),
     'The two equal resistors make a potential divider, so the p.d. at the '
     'junction is half of 3.0 V, giving 1.5 V, C.  The diode is reverse '
     'biased and does not conduct.'),
    (5, [(60.5, 170.4), (60.5, 206.4), (60.5, 242.4), (60.5, 278.4)], 1,
     (120, 175, 545),
     'From I = nAve with the same material, doubling I and doubling A leaves '
     'the drift velocity v unchanged, B.'),
    (5, [(60.5, 362.4), (60.5, 386.4), (60.5, 410.4), (60.5, 434.5)], 1,
     (150, 374, 545),
     'The unit of h is J s, and J = kg m\u00b2 s\u207b\u00b2, so h is in '
     'kg m\u00b2 s\u207b\u00b9, B.'),
    (6, [(64.8, 290.5), (64.8, 314.5), (64.8, 338.5), (64.8, 362.5)], 0,
     (175, 296, 545),
     'The sound spreads around through the doorway by diffraction, A.  '
     'Polarisation, refraction and superposition do not spread the sound '
     'into the room.'),
]
CROSSES = []
for _i, (pno, boxes, idx, note_pos, note) in enumerate(MCQ, start=1):
    live = live_boxes(pno)
    for bx, ty in boxes:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in live), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    mcq_mark(pno, boxes[idx][0] + 4.4, boxes[idx][1] + 4.4)
    letter = 'ABCD'[idx]
    CROSSES.append((_i, pno + 1, letter, round(boxes[idx][0] + 4.4, 1),
                    round(boxes[idx][1] + 4.4, 1)))
    note_at(pno, note_pos[0], note_pos[1], note, xmax=note_pos[2])
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# Q18(b)(ii) read the printed graph curve start (page idx 21)
# =====================================================================
p = 21
_curve = None
for _dr in doc[p].get_drawings():
    _r = _dr['rect']
    if _dr['type'] == 's' and 185 <= _r.x0 <= 200 and 135 <= _r.y0 <= 155 \
            and _r.x1 > 400 and len(_dr['items']) >= 3:
        _curve = _dr
assert _curve is not None, 'printed graph curve not found on page 22'
_X0_18, _XS_18 = 170.4, 32.46 / 20.0    # x = X0 + ms * XS (ticks every 20 ms)
_Y0_18, _YS_18 = 302.6, 32.46           # y = Y0 - V * YS (major gridlines)
assert abs(_curve['rect'].x0 - 193.2) < 1.0, 'curve does not start at the switch arrow'
assert abs((_curve['rect'].x0 - _X0_18) / _XS_18 - 14.05) < 0.3
_V1_printed = (_Y0_18 - _curve['rect'].y0) / _YS_18
assert 4.80 <= _V1_printed <= 4.90, 'graph start outside MS window (%.3f V)' % _V1_printed
assert round(_V1_printed, 1) == 4.9
_last_pt = _curve['items'][-1]
assert _last_pt[0] == 'c', 'unexpected curve tail item'
_Vend18 = (_Y0_18 - _last_pt[4].y) / _YS_18
assert 1.4 <= _Vend18 <= 1.8, 'unexpected curve end value %.2f V' % _Vend18
# the printed curve carries the vertical step at switch closure (0 V to V1)
_step = _curve['items'][0]
assert _step[0] == 'l' and abs(_step[1].x - _curve['rect'].x0) < 0.5
assert abs(_step[1].y - _Y0_18) < 1.0 and abs(_step[2].y - _curve['rect'].y0) < 1.0
print('graph curve start %.3f V (written as 4.9 V), end %.2f V' % (_V1_printed, _Vend18))
assert round(4.9 / 5.1, 2) == 0.96
assert abs(4.9 / 5.1 - 0.960784) < 1e-5
_R18 = (9.0 - 4.9) / (4.9 / 5.1)
assert abs(_R18 - 4.26735) < 1e-4 and round(_R18, 2) == 4.27
assert round(_R18, 1) == 4.3 and 4.3 <= round(_R18, 1) <= 4.5
_P18 = 4.9 ** 2 / 5.1
assert abs(_P18 - 4.70784) < 1e-4 and round(_P18, 1) == 4.7
assert 4.5 <= round(_P18, 1) <= 4.7
print('Q18 numbers verified, lamp R = %.3f ohm, power = %.3f W' % (_R18, _P18))

# =====================================================================
# Q17(c)(ii) refracted ray at the plastic-liquid interface (page idx 18)
# geometry extracted live from the printed prism and ray
# =====================================================================
p = 18
_hyp = None
for _dr in doc[p].get_drawings():
    _its = _dr['items']
    if _dr['type'] == 's' and len(_its) == 3 and all(i[0] == 'l' for i in _its) \
            and 320 <= _dr['rect'].x1 <= 330 and 110 <= _dr['rect'].y0 <= 115:
        _hyp = _its
assert _hyp is not None, 'printed prism triangle not found on page 19'
_ptop = (_hyp[1][1].x, _hyp[1][1].y)
_papex = (_hyp[1][2].x, _hyp[1][2].y)
_ray = None
for _dr in doc[p].get_drawings():
    _its = _dr['items']
    if _dr['type'] == 's' and len(_its) == 1 and _its[0][0] == 'l' \
            and 292 <= _dr['rect'].x1 <= 296 and 133 <= _dr['rect'].y0 <= 137 \
            and 264 <= _dr['rect'].x0 <= 266:
        _ray = _its[0]
assert _ray is not None, 'printed ray not found on page 19'
assert abs(_ray[1].y - _ray[2].y) < 0.1, 'printed ray is not horizontal'
_pint = (max(_ray[1].x, _ray[2].x), _ray[1].y)
# interface point must sit on the printed hypotenuse
_hy = _ptop[1] + (_pint[0] - _ptop[0]) * (_papex[1] - _ptop[1]) / (_papex[0] - _ptop[0])
assert abs(_hy - _pint[1]) < 0.5, 'interface point not on the hypotenuse'
_d = ((_papex[0] - _ptop[0]), (_papex[1] - _ptop[1]))
_dl = math.hypot(*_d)
_du = (_d[0] / _dl, _d[1] / _dl)
_nu = (_du[1], -_du[0])                       # outward normal, into the liquid
assert _nu[1] < 0, 'normal must point up the page'
_theta_i = math.degrees(math.acos(_nu[0]))    # incident ray is horizontal
assert abs(_theta_i - 52.24) < 0.5, 'unexpected incidence angle %.2f' % _theta_i
_sin_r = math.sin(math.radians(_theta_i)) * 2.3 / 2.0
_theta_r = math.degrees(math.asin(_sin_r))
assert 65.0 <= _theta_r <= 66.5, 'unexpected refraction angle %.2f' % _theta_r
assert _theta_r > _theta_i, 'ray must bend away from the normal'
assert _theta_r < 90.0, 'refracted ray must not travel along the surface'
_vdir = (_sin_r * _du[0] + math.cos(math.radians(_theta_r)) * _nu[0],
         _sin_r * _du[1] + math.cos(math.radians(_theta_r)) * _nu[1])
_vl = math.hypot(*_vdir)
_vdir = (_vdir[0] / _vl, _vdir[1] / _vl)
print('interface (%.2f, %.2f), incidence %.2f deg, refraction %.2f deg, dir %s'
      % (_pint[0], _pint[1], _theta_i, _theta_r, tuple(round(v, 3) for v in _vdir)))
_L = 36.0
_end = (_pint[0] + _vdir[0] * _L, _pint[1] + _vdir[1] * _L)
# dashed normal, both sides of the interface
_n1 = (_pint[0] - _nu[0] * 13.0, _pint[1] - _nu[1] * 13.0)
_n2 = (_pint[0] + _nu[0] * 8.0, _pint[1] + _nu[1] * 8.0)
assert _n2[1] >= 128.5, 'normal tip must stay inside the printed liquid area'
doc[p].draw_line(_n1, _n2, color=INK, width=0.8, dashes='[2 2] 0')
doc[p].draw_line(_pint, _end, color=INK, width=1.1)
# arrowhead on the refracted ray
_perp = (-_vdir[1], _vdir[0])
_base = (_end[0] - _vdir[0] * 6.0, _end[1] - _vdir[1] * 6.0)
doc[p].draw_line(_end, (_base[0] + _perp[0] * 2.2, _base[1] + _perp[1] * 2.2),
                 color=INK, width=1.1)
doc[p].draw_line(_end, (_base[0] - _perp[0] * 2.2, _base[1] - _perp[1] * 2.2),
                 color=INK, width=1.1)
INKRECTS[p].append(fitz.Rect(min(_n1[0], _n2[0]) - 1, _n2[1] - 1,
                             max(_end[0], _n2[0]) + 1, max(_end[1], _n1[1]) + 1))
print('refracted ray drawn from (%.1f, %.1f) to (%.1f, %.1f) with arrow and dashed normal'
      % (_pint[0], _pint[1], _end[0], _end[1]))

# =====================================================================
# SECTION B
# =====================================================================

# ---- p8 / Q11(a) (3): show that R is about 1100 ohm ----
p = 7
ink_line(p, 342.34, [t_('The diameter is 0.0500 mm, so the wire radius is r = 2.50 \u00d7 10'),
                     sup('\u22125'), t_(' m.')], tag='Q11a1')
ink_line(p, 370.51, [t_('The cross-sectional area is A = \u03c0r'), sup('2'),
                     t_(' = \u03c0 \u00d7 (2.50 \u00d7 10'), sup('\u22125'), t_(' m)'),
                     sup('2'), t_(' = 1.96 \u00d7 10'), sup('\u22129'), t_(' m'),
                     sup('2'), t_('.')], tag='Q11a2')
ink_line(p, 398.69, [t_('From R = \u03c1L \u00f7 A, R = 1.50 \u00d7 10'), sup('\u22126'),
                     t_(' \u03a9 m \u00d7 1.40 m \u00f7 1.96 \u00d7 10'), sup('\u22129'),
                     t_(' m'), sup('2'), t_(' = 1.07 \u00d7 10'), sup('3'), t_(' \u03a9.')],
         tag='Q11a3')
ink_line(p, 426.86, [t_('which is about 1100 \u03a9, as required.')], tag='Q11a4')

# ---- p8 / Q11(b) (2): better accuracy with a different combination ----
ink_line(p, 615.33, [t_('A larger diameter and a correspondingly longer length keeps '
                        'R = \u03c1L \u00f7 A at the')], tag='Q11b1')
ink_line(p, 643.51, [t_('required value while making both quantities easier to measure.')],
         tag='Q11b2')
ink_line(p, 671.68, [t_('The percentage uncertainty in cutting and measuring a longer '
                        'length is lower, and a')], tag='Q11b3')
ink_line(p, 699.86, [t_('larger diameter can be measured with a lower percentage '
                        'uncertainty as well.')], tag='Q11b4')

# ---- p9 / Q12(a) (2): two photon-model observations ----
p = 8
ink_line(p, 164.88, [t_('The emission of the photoelectrons happens immediately '
                        '(instantaneously), which')], tag='Q12a1')
ink_line(p, 193.06, [t_('the wave model cannot explain.')], tag='Q12a2')
ink_line(p, 221.23, [t_('There is also a minimum frequency of light below which no '
                        'electrons are emitted, and the')], tag='Q12a3')
ink_line(p, 249.41, [t_('maximum kinetic energy of the electrons depends on the '
                        'frequency, not the intensity.')], tag='Q12a4')

# ---- p9 / Q12(b) (4): maximum velocity of the photoelectrons ----
ink_line(p, 405.68, [t_('The work function is \u03c6 = 4.3 eV = 4.3 \u00d7 1.60 \u00d7 10'),
                     sup('\u221219'), t_(' = 6.88 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q12b1')
ink_line(p, 433.86, [t_('The frequency of the light is f = c \u00f7 \u03bb = 3.00 \u00d7 10'),
                     sup('8'), t_(' \u00f7 1.2 \u00d7 10'), sup('\u22127'),
                     t_(' = 2.50 \u00d7 10'), sup('15'), t_(' Hz.')], tag='Q12b2')
ink_line(p, 462.03, [t_('The photon energy is hf = 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' J s \u00d7 2.50 \u00d7 10'), sup('15'),
                     t_(' Hz = 1.66 \u00d7 10'), sup('\u221218'), t_(' J.')], tag='Q12b3')
ink_line(p, 490.21, [t_('From hf = \u03c6 + \u00bdmv'), sup('2'), sub('max'),
                     t_(', the maximum kinetic energy is hf \u2212 \u03c6 =')],
         tag='Q12b4')
ink_line(p, 518.38, [t_('1.66 \u00d7 10'), sup('\u221218'), t_(' \u2212 6.88 \u00d7 10'),
                     sup('\u221219'), t_(' = 9.70 \u00d7 10'), sup('\u221219'), t_(' J.')],
         tag='Q12b5')
ink_line(p, 546.56, [t_('v'), sup('2'), t_(' = 2 \u00d7 9.70 \u00d7 10'), sup('\u221219'),
                     t_(' \u00f7 9.11 \u00d7 10'), sup('\u221231'), t_(' = 2.13 \u00d7 10'),
                     sup('12'), t_(', so v = 1.46 \u00d7 10'), sup('6'),
                     t_(' m s'), sup('\u22121')], tag='Q12b6')
tail_write(p, 687.41, [t_('1.5 \u00d7 10'), sup('6'), t_(' m s'), sup('\u22121')],
           tag='Q12b-tail')

# ---- p10 / Q13(a) (4): efficiency of the solar panel ----
p = 9
ink_line(p, 230.86, [t_('The total power arriving is the radiation flux times the '
                        'panel area, P'), sub('in'), t_(' = 800 W m'), sup('\u22122'),
                     t_(' \u00d7')], tag='Q13a1')
ink_line(p, 259.03, [t_('1.6 m \u00d7 0.95 m = 1216 W.')], tag='Q13a2')
ink_line(p, 287.21, [t_('The useful electrical power output is P = IV = 29 V \u00d7 '
                        '7.3 A = 212 W.')], tag='Q13a3')
ink_line(p, 315.39, [t_('Efficiency = useful power output \u00f7 total power input = '
                        '212 W \u00f7 1216 W = 0.174.')], tag='Q13a4')
ink_line(p, 343.56, [t_('So the efficiency is 0.17, that is 17% (to 2 s.f.).')],
         tag='Q13a5')
tail_write(p, 456.24, [t_('0.17')], tag='Q13a-tail')

# ---- p11 / Q13(b)(i) (1): meaning of e.m.f. ----
p = 10
ink_line(p, 164.88, [t_('The e.m.f. is the amount of energy supplied to each unit of '
                        'charge passing through the')], tag='Q13bi1')
ink_line(p, 193.06, [t_('panel (the work done moving one coulomb round the whole '
                        'circuit).')], tag='Q13bi2')

# ---- p11 / Q13(b)(ii) (3): internal resistance ----
ink_line(p, 287.38, [t_('When the panel drives the same 7.3 A through the resistor, '
                        'the lost volts are the')], tag='Q13bii1')
ink_line(p, 315.55, [t_('difference between the e.m.f. and the terminal p.d., '
                        '55 V \u2212 29 V = 26 V.')], tag='Q13bii2')
ink_line(p, 343.73, [t_('From \u03b5 = V + Ir, r = 26 \u00f7 7.3 = 3.56 \u03a9, about '
                        '3.6 \u03a9.')], tag='Q13bii3')
tail_write(p, 456.42, [t_('3.6 \u03a9')], tag='Q13bii-tail')

# ---- p12 / Q14(a) (6, starred): superposition of the two speakers ----
p = 11
ink_line(p, 474.73, [t_('The sound waves from the two loudspeakers superpose '
                        '(interfere) with each other as')], tag='Q14a1')
ink_line(p, 502.91, [t_('they travel across the hall.')], tag='Q14a2')
ink_line(p, 531.08, [t_('Where the path difference from the two speakers is zero or a '
                        'whole number of')], tag='Q14a3')
ink_line(p, 559.26, [t_('wavelengths (n\u03bb), the waves arrive in phase, so '
                        'constructive interference takes place')], tag='Q14a4')
ink_line(p, 587.44, [t_('and the sound is loud.')], tag='Q14a5')
ink_line(p, 615.61, [t_('Where the path difference is half a wavelength, or 1.5, 2.5 '
                        'etc times \u03bb ((n + \u00bd)\u03bb),')], tag='Q14a6')
ink_line(p, 643.79, [t_('the waves arrive 180\u00b0 (\u03c0) out of phase, so '
                        'destructive interference takes place')], tag='Q14a7')
ink_line(p, 671.96, [t_('and the sound is quiet.')], tag='Q14a8')
ink_line(p, 700.14, [t_('As the student walks along XY, the path difference changes, '
                        'so the loudness alternates')], tag='Q14a9')
ink_line(p, 728.32, [t_('between loud and quiet.  The sound never goes completely '
                        'silent, because one wave')], tag='Q14a10')
ink_line(p, 756.49, [t_('has travelled further than the other, and sound also '
                        'reflects off the walls, so the')], tag='Q14a11')
ink_line(p, 784.67, [t_('waves never fully cancel.')], tag='Q14a12')

# ---- p13 / Q14(b) (2): why the loudness drifts ----
p = 12
ink_line(p, 164.88, [t_('The two separate sources are only set to approximately the '
                        'same frequency, so the')], tag='Q14b1')
ink_line(p, 193.06, [t_('frequencies are not identical and do not stay constant.')],
         tag='Q14b2')
ink_line(p, 221.23, [t_('The phase difference between the two waves keeps changing, '
                        'so the waves are not')], tag='Q14b3')
ink_line(p, 249.41, [t_('coherent and the loudness rises and falls.')], tag='Q14b4')

# ---- p14 / Q15(a) (5, starred): how an atomic line spectrum is formed ----
p = 13
ink_line(p, 357.92, [t_('The electrons in an atom can only exist in certain fixed '
                        '(discrete) energy levels.')], tag='Q15a1')
ink_line(p, 386.1, [t_('An electron gains energy (in a collision or by absorbing a '
                        'photon) and moves up to')], tag='Q15a2')
ink_line(p, 414.28, [t_('a higher energy level.')], tag='Q15a3')
ink_line(p, 442.45, [t_('The electron drops back down between levels and emits a '
                        'photon, so the photon energy')], tag='Q15a4')
ink_line(p, 470.63, [t_('equals the difference between the two energy levels '
                        '(E = hf).')], tag='Q15a5')
ink_line(p, 498.8, [t_('Only certain energy differences exist, so only certain '
                       'frequencies and wavelengths')], tag='Q15a6')
ink_line(p, 526.98, [t_('of light are emitted or absorbed, giving the sharp lines of '
                        'the atomic spectrum.')], tag='Q15a7')

# ---- p15 / Q15(b) (3): Doppler and the rotating galaxy ----
p = 14
ink_line(p, 421.79, [t_('The shift in wavelength is the Doppler effect.')], tag='Q15b1')
ink_line(p, 449.96, [t_('The galaxy is rotating, so each side of it is moving '
                        'relative to the observer.')], tag='Q15b2')
ink_line(p, 478.14, [t_('The side at the top of the line is moving away from the '
                        'observer, which stretches')], tag='Q15b3')
ink_line(p, 506.32, [t_('the wavelength, while the side at the bottom moves towards '
                        'the observer.')], tag='Q15b4')

# ---- p17 / Q16(a) (3): factors deciding the reflected fraction ----
p = 16
ink_line(p, 171.73, [t_('The shape, size and orientation of the object, since these '
                        'decide how much of the')], tag='Q16a1')
ink_line(p, 197.73, [t_('pulse is reflected back towards the car.')], tag='Q16a2')
ink_line(p, 223.72, [t_('The nature of the surface of the object (the material it is '
                        'made from), because')], tag='Q16a3')
ink_line(p, 249.72, [t_('some materials absorb more light than others.')], tag='Q16a4')
ink_line(p, 275.72, [t_('The distance of the object from the car.')], tag='Q16a5')
ink_line(p, 301.72, [t_('Absorption of the light by rain, fog or other material '
                        'between the car and the object.')], tag='Q16a6')

# ---- p17 / Q16(b) (3): is a 1.0 m object detected ----
ink_line(p, 384.71, [t_('The length of the pulse is s = vt = 3.0 \u00d7 10'), sup('8'),
                     t_(' m s'), sup('\u22121'), t_(' \u00d7 5.0 \u00d7 10'),
                     sup('\u22129'), t_(' s = 1.5 m.')], tag='Q16b1')
ink_line(p, 410.7, [t_('Light reflected from an object 1.0 m from the car must travel '
                       '2.0 m in total.')], tag='Q16b2')
ink_line(p, 436.7, [t_('The pulse is 1.5 m long, which is less than the 2.0 m round '
                       'trip, so the whole pulse')], tag='Q16b3')
ink_line(p, 462.7, [t_('has finished being emitted before the reflection returns, and '
                       'the object can be')], tag='Q16b4')
ink_line(p, 488.7, [t_('detected.')], tag='Q16b5')

# ---- p17 / Q16(c) (2): why ultrasound will not do ----
ink_line(p, 611.68, [t_('An ultrasound pulse travels much more slowly, so it takes '
                        'much longer to return from')], tag='Q16c1')
ink_line(p, 637.68, [t_('a given object.')], tag='Q16c2')
ink_line(p, 663.68, [t_('By the time the echo returns the car may have moved a '
                        'significant distance or already')], tag='Q16c3')
ink_line(p, 689.68, [t_('hit the obstacle, so the map would not show the current '
                        'position.')], tag='Q16c4')

# ---- p18 / Q17(a) (2): conditions for total internal reflection ----
p = 17
ink_line(p, 364.85, [t_('The wave must be travelling from a medium of higher '
                        'refractive index towards a medium')], tag='Q17a1')
ink_line(p, 393.03, [t_('of lower refractive index, so it speeds up at the boundary.')],
         tag='Q17a2')
ink_line(p, 421.2, [t_('The angle of incidence must be greater than, or equal to, the '
                       'critical angle.')], tag='Q17a3')

# ---- p18 / Q17(b) (3): why the light reaches the receiver ----
ink_line(p, 585.87, [t_('The light meets each surface of the prism at an angle of '
                        'incidence of 45\u00b0.')], tag='Q17b1')
ink_line(p, 614.04, [t_('The critical angle for plastic to air is 42\u00b0, and '
                        '45\u00b0 is greater than 42\u00b0, so the light')], tag='Q17b2')
ink_line(p, 642.22, [t_('is totally internally reflected and cannot refract out into '
                        'the air.')], tag='Q17b3')
ink_line(p, 670.39, [t_('The angle of incidence is 45\u00b0 at the second surface as '
                        'well, so the light reflects')], tag='Q17b4')
ink_line(p, 698.57, [t_('again and is turned through 90\u00b0, which sends it to the '
                        'receiver.')], tag='Q17b5')

# ---- p19 / Q17(c)(i) (3): critical angle plastic to liquid ----
p = 18
ink_line(p, 364.31, [t_('At the critical angle the refracted ray just travels along '
                        'the surface (r = 90\u00b0), so')], tag='Q17ci1')
ink_line(p, 391.31, [t_('i = c.  From n = sin i \u00f7 sin r = v'), sub('1'),
                     t_(' \u00f7 v'), sub('2'), t_(', sin c \u00f7 sin 90\u00b0 = '
                     '2.0 \u00d7 10'), sup('8'), t_(' \u00f7 2.3 \u00d7 10'), sup('8'),
                     t_(' = 0.870.')], tag='Q17ci2')
ink_line(p, 418.31, [t_('c = sin'), sup('\u22121'), t_('(0.870) = 60.4\u00b0, which is '
                       '60\u00b0 to 2 s.f.')], tag='Q17ci3')
tail_write(p, 526.31, [t_('60.4\u00b0')], tag='Q17ci-tail')

# ---- p19 / Q17(d) (2): how the sensor prevents pollution ----
ink_line(p, 675.31, [t_('When the tank is full the liquid surrounds the prism, so the '
                        'light no longer')], tag='Q17d1')
ink_line(p, 702.31, [t_('totally internally reflects and does not reach the receiver.')],
         tag='Q17d2')
ink_line(p, 729.31, [t_('The sensor can then sound an alarm or signal the owner to '
                        'stop water entering')], tag='Q17d3')
ink_line(p, 756.31, [t_('the tank.')], tag='Q17d4')

# ---- p21 / Q18(a) (4): temperature and lamp resistance ----
p = 20
ink_line(p, 298.51, [t_('As the temperature rises, the metal ions (atoms) in the '
                        'filament lattice vibrate with')], tag='Q18a1')
ink_line(p, 326.69, [t_('greater amplitude.')], tag='Q18a2')
ink_line(p, 354.87, [t_('The free electrons collide with the vibrating ions more '
                        'frequently, and the drift')], tag='Q18a3')
ink_line(p, 383.04, [t_('velocity of the electrons decreases.')], tag='Q18a4')
ink_line(p, 411.22, [t_('A smaller drift velocity means the current through the lamp '
                        'is reduced.')], tag='Q18a5')
ink_line(p, 439.39, [t_('From R = V \u00f7 I, with the p.d. unchanged and the current '
                        'smaller, the resistance')], tag='Q18a6')
ink_line(p, 467.57, [t_('increases as the temperature increases.')], tag='Q18a7')

# ---- p22 / Q18(b)(i) (2): why the graph shape gives the current ----
p = 21
ink_line(p, 442.84, [t_('For the 5.1 \u03a9 resistor the resistance is constant, so '
                        'from V = IR the p.d. across it is')], tag='Q18bi1')
ink_line(p, 471.02, [t_('directly proportional to the current through it.')],
         tag='Q18bi2')
ink_line(p, 499.19, [t_('The lamp and the resistor are in series, so the same current '
                        'flows through both,')], tag='Q18bi3')
ink_line(p, 527.37, [t_('and the resistor p.d. rises and falls exactly as the lamp '
                        'current does.')], tag='Q18bi4')

# ---- p22 / Q18(b)(ii) (3): lamp resistance at switch closure ----
ink_line(p, 593.51, [t_('At the moment the switch closes the graph shows 4.9 V across '
                        'the 5.1 \u03a9 resistor,')], tag='Q18bii1')
ink_line(p, 621.69, [t_('so the current is I = V'), sub('1'), t_(' \u00f7 R = 4.9 '
                       '\u00f7 5.1 = 0.96 A.')], tag='Q18bii2')
ink_line(p, 649.86, [t_('The p.d. across the filament lamp is 9.0 \u2212 4.9 = 4.1 V.')],
         tag='Q18bii3')
ink_line(p, 678.04, [t_('The resistance of the lamp is R = V \u00f7 I = 4.1 \u00f7 '
                        '0.96 = 4.27 \u03a9, about 4.3 \u03a9.')], tag='Q18bii4')
tail_write(p, 762.55, [t_('4.3 \u03a9')], tag='Q18bii-tail')

# ---- p23 / Q18(b)(iii) (2): power in the resistor ----
p = 22
ink_line(p, 126.9, [t_('Immediately after the switch closes there is 4.9 V across the '
                        '5.1 \u03a9 resistor, so')], tag='Q18biii1')
ink_line(p, 155.08, [t_('the rate of transfer of energy is P = V'), sup('2'),
                     t_(' \u00f7 R = 4.9'), sup('2'), t_(' \u00f7 5.1 = 4.7 W.')],
         tag='Q18biii2')
tail_write(p, 239.59, [t_('4.7 W')], tag='Q18biii-tail')

# ---- p23 / Q18(b)(iv) (2): constant temperature after 180 ms ----
ink_line(p, 319.75, [t_('The graph shows the resistor p.d., and so the current, '
                        'becoming almost constant')], tag='Q18biv1')
ink_line(p, 347.92, [t_('from about 120 ms onwards.')], tag='Q18biv2')
ink_line(p, 376.1, [t_('A constant current means the lamp resistance is constant, so '
                       'the lamp temperature')], tag='Q18biv3')
ink_line(p, 404.27, [t_('has stopped rising and is constant by 180 ms.')], tag='Q18biv4')

# ---- p23 / Q18(b)(v) (2): why a data logger ----
ink_line(p, 470.42, [t_('The lamp reaches its steady state within about 120 ms, far '
                        'too quickly for a person to')], tag='Q18bv1')
ink_line(p, 498.59, [t_('take readings by hand.')], tag='Q18bv2')
ink_line(p, 526.77, [t_('The data logger records the p.d. automatically at very '
                        'short, regular time intervals,')], tag='Q18bv3')
ink_line(p, 554.94, [t_('so the whole rapid change is captured.')], tag='Q18bv4')

# =====================================================================
# save and report
# =====================================================================
assert not PROBLEMS, 'PROBLEMS:\n' + '\n'.join(PROBLEMS[:20])
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
shutil.copyfile(OUT, '/home/z/my-project/public/papers/wph02-2019-june-solved.pdf')
print('saved', OUT)
print('crosses', CROSSES)
