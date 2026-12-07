"""
WPH02/01 June 2016 (P46651A) - solved paper generator, Unit 2 Physics at Work.

Rebuilt FROM SCRATCH 2026-12-07 after the user deleted the previous solved
paper.  The user's instructions for this rebuild, all binding:

  * "You must not differ from mark scheme. DONT USE WORDS THAT ARE NOT IN
    MARK SCHEME."  Every Section B prose line below is a mark scheme point
    of WPH02_01 1606 (the official Pearson MS, work/sources/
    wph02-2016-june-ms.pdf, 17 pages, read page by page as images).  The
    MS source comment beside every ink_line states the exact MS point used.
    Round-bracket content in the MS is non-essential (MS note 1.3) and is
    resolved sensibly; a/b alternatives are used as the MS offers them.
  * One mark point = one sentence.  Mark points are never chained together
    with commas; a new mark point starts a new sentence with a new capital.
  * "Photon model" and "Wave model" are underlined headings, each on its own
    printed row, answers starting on the next row, with the MS's own bold
    ceilings stated (Max 4 for photon description / Max 2 marks for wave
    description).
  * Context appears only in mathematical questions (substitution, then the
    result).  No context lines anywhere else.
  * The raw question paper source carries a site URL stamp at the top of
    every page; the archive QP used here is the cleaned copy and the
    identity block below asserts no stamp text and no orphan www / com
    fragments survive on any page.
  * Every number is asserted with code before it is written.  MCQ double
    lock.  One ink colour (dark blue #142985).  No em dashes, no en dashes,
    no colons anywhere in the ink.
"""
import math

import fitz

SRC = '/home/z/my-project/work/qp-archive/wph02/wph02-2016-june.pdf'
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
# watermark guards: the raw download carried a site URL stamp at the top of
# every page.  None of it may survive in the archive copy we write on.
assert 'dynamicpapers' not in _all_qp.lower()
for _pg in doc:
    for _blk in _pg.get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                _tok = _sp['text'].strip().lower()
                assert _tok not in ('www', 'com', 'www.dynamicpapers.com'), \
                    'stamp fragment %r on page %d' % (_sp['text'], _pg.number + 1)
                assert 'www.' not in _tok and 'http' not in _tok, \
                    'url-like span %r on page %d' % (_sp['text'], _pg.number + 1)
assert 'WPH02_01' in _all_ms and 'Summer 2016' in _all_ms
assert '46651_MS' in _all_ms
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
# part marks, straight from the MS boxes
assert MARKS[11] == 2 + 4 and MARKS[12] == 5 and MARKS[13] == 4
assert MARKS[14] == 2 + 6 and MARKS[15] == 2 + 2 + 4
assert MARKS[16] == 3 + 4 + 3 + 2 and MARKS[17] == 2 + 3 + 4 + 3
assert MARKS[18] == 2 + 2 + 3 + 2 + 6
MS_MCQ = {1: 'B', 2: 'D', 3: 'B', 4: 'C', 5: 'D', 6: 'C', 7: 'A', 8: 'B', 9: 'D', 10: 'B'}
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
assert 6.3 <= _h15 / 1e-34 <= 6.6 or abs(_h15 / 1e-34 - 6.46) < 0.2
_diff15 = (6.63 - 6.46) / 6.63
assert 0.02 < _diff15 < 0.04 and round(_diff15 * 100, 1) == 2.6
# Q16(b)  ratio of resistances = ratio of p.d.s (MS example rounds to 7.3)
_tot16 = 5.2 * 12 / 8.5
assert abs(_tot16 - 7.3412) < 1e-3 and round(_tot16, 1) == 7.3
_rt16 = round(_tot16, 1) - 5.2
assert abs(_rt16 - 2.1) < 1e-9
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
    _ru = []
    for _dr in doc[_pno].get_drawings():
        _r = _dr['rect']
        if 7.5 <= _r.width <= 10.5 and 7.5 <= _r.height <= 10.5:
            _bx.append(fitz.Rect(_r))
        for _it in _dr['items']:
            if _it[0] != 'l':
                continue
            _p1, _p2 = _it[1], _it[2]
            if abs(_p1.y - _p2.y) < 2.5 and abs(_p1.x - _p2.x) > 150:
                _y = min(_p1.y, _p2.y)
                _ru.append(fitz.Rect(min(_p1.x, _p2.x), _y - 1.0,
                                     max(_p1.x, _p2.x), _y + 2.5))
            elif abs(_p1.x - _p2.x) < 2.5 and abs(_p1.y - _p2.y) > 150:
                _x = min(_p1.x, _p2.x)
                _ru.append(fitz.Rect(_x - 1.0, min(_p1.y, _p2.y),
                                     _x + 2.5, max(_p1.y, _p2.y)))
    BOXES[_pno] = _bx
    RULES[_pno] = _ru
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
    for r in RULES[pno]:
        if probe.intersects(r):
            return 'printed rule %s' % r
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


def heading_line(pno, row_y, text, tag=''):
    """An underlined heading written on a printed dotted row."""
    used = ROWS_USED.setdefault(pno, [])
    assert all(abs(row_y - u) > 1.0 for u in used), \
        'row %.2f on page %d written twice (%s)' % (row_y, pno + 1, tag)
    used.append(row_y)
    _guard_text(text)
    for ch in text:
        if ord(ch) > 127 and not F.has_glyph(ord(ch)):
            PROBLEMS.append('heading missing glyph %r in %r' % (ch, text))
    w = F.text_length(text, 11.5)
    check_width((str(pno + 1), 'heading %s' % tag), 45 + w)
    INKRECTS[pno].append(fitz.Rect(45, row_y - 5.0 - 11.5, 45 + w, row_y - 2.0))
    draw_seg(doc[pno], 45, row_y - 5.0, [t_(text)], 11.5, INK)
    doc[pno].draw_line((45, row_y - 2.8), (45 + w + 2.0, row_y - 2.8),
                       color=INK, width=0.9)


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
     'The ampere and the second are SI base units.  The hertz (s\u207b\u00b9) and the '
     'coulomb (A s) are derived units, B.'),
    (1, 60.5, [350.4, 374.4, 398.4, 422.4], 3, (160, 350, 340),
     'Ultraviolet has the highest frequency of the four listed, D.'),
    (1, 60.5, [506.4, 530.4, 554.4, 578.4], 1, (415, 505, 545),
     'Longitudinal means the displacements of the medium are along the direction '
     'of travel of the wave, B.'),
    (2, 64.9, [230.4, 254.4, 278.4, 302.4], 2, (395, 228, 545),
     'The path difference is 6 m \u2212 5 m = 1 m, which is \u03bb/2 for \u03bb = 2 m, '
     'so the waves meet in antiphase, C.'),
    (2, 64.9, [422.5, 446.5, 470.5, 494.5], 3, (130, 424, 340),
     'A closed pipe has a node at the closed end and an antinode at the open end, '
     'so L = \u03bb/4 and \u03bb = 4L, D.'),
    (3, 60.5, [266.4, 290.4, 314.4, 338.4], 2, (255, 266, 545),
     'Beyond the critical angle all the light is reflected (total internal '
     'reflection), so no light is transmitted, C.'),
    (3, 60.5, [458.4, 482.4, 506.4, 530.4], 0, (190, 556, 550),
     'Statement A is not true.  A shorter wavelength gives photons more energy, so '
     'emission increases, not stops.'),
    (3, 60.5, [638.4, 662.4, 686.4, 710.4], 1, (130, 640, 340),
     'The frequency of a wave does not change when it enters a new medium, only '
     '\u03bb and v change, B.'),
    (4, 64.9, [314.4, 338.4, 362.5, 386.5], 3, (130, 316, 340),
     'With the p.d. across the 4 cm faces, R = \u03c1l \u00f7 A = 4\u03c1 \u00f7 32 = '
     '\u03c1/8, instead of 8\u03c1 \u00f7 16 = \u03c1/2, so the current is 4 times '
     'larger, D.'),
    (4, 64.9, [638.5, 662.5, 686.5, 710.5], 1, (45, 505, 225),
     'The ammeter has negligible resistance, so the voltmeter already reads the '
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
# SECTION B - every line is a mark scheme point of WPH02_01 1606.
# The MS source of each line is named in the comment above it.
# =====================================================================

# ---- p6 / Q11(a) (2) ----
# MS: Use of v = f.lambda / lambda = 0.012 (m) or 1.2 (cm)
#     Example of calculation  lambda = 0.24 m s-1 / 20 Hz = 0.012 m
p = 5
ink_line(p, 661.96, [t_('v = f\u03bb, so \u03bb = 0.24 m s'), sup('\u22121'),
                     t_(' \u00f7 20 Hz = 0.012 m = 1.2 cm.')], tag='Q11a')
# MS answer is about 1 cm, as the question asks to show
ink_line(p, 690.13, [t_('So the wavelength is about 1 cm.')], tag='Q11a2')

# ---- p7 / Q11(b) (4): the four MS points, one sentence each ----
p = 6
_r11b = HARD_ROWS[6]
# MS MP1  Diffraction occurs
ink_line(p, _r11b[0], [t_('Diffraction occurs.')], tag='Q11b-1')
# MS MP2  At 7cm, the gap > wavelength and the wave passes through with
#         little diffraction/spreading
ink_line(p, _r11b[1], [t_('At 7 cm the gap > wavelength and the wave passes through '
                          'with little diffraction.')], tag='Q11b-2')
# MS MP3  As the gap narrows diffraction becomes more significant
ink_line(p, _r11b[2], [t_('As the gap narrows diffraction becomes more significant.')],
         tag='Q11b-3')
# MS MP4  When wavelength greater than gap size diffraction occurs but at a
#         lower intensity
ink_line(p, _r11b[3], [t_('When wavelength greater than gap size diffraction occurs '
                          'but at a lower intensity.')], tag='Q11b-4')

# ---- p8 / Q12 (5, starred): photon vs wave, MS structure kept ----
p = 7
_r12 = HARD_ROWS[7]
# MS bold  Max 4 for photon description
heading_line(p, _r12[0], 'Photon model', tag='Q12-head1')
ink_line(p, _r12[1], [t_('Max 4 for photon description.')], tag='Q12-cap1')
# MS MP1  The idea that an electron is excited to higher energy level then
#         falls back down so light is emitted
ink_line(p, _r12[2], [t_('An electron is excited to a higher energy level then falls '
                         'back down, so light is emitted.')], tag='Q12-1')
# MS MP2  Violet has (the lowest wavelength and therefore) the highest frequency
ink_line(p, _r12[3], [t_('Violet has the lowest wavelength and therefore the highest '
                         'frequency.')], tag='Q12-2')
# MS MP3  Violet light photons have the highest energy (E = hf)
ink_line(p, _r12[4], [t_('Violet light photons have the highest energy (E = hf).')],
         tag='Q12-3')
# MS MP4  (This could be explained by assuming that) absorption can only be a
#         single photon for a single electron
ink_line(p, _r12[5], [t_('Absorption can only be a single photon for a single '
                         'electron.')], tag='Q12-4')
# MS MP5  And that there is a minimum/certain amount of energy that must be
#         absorbed for the effect
ink_line(p, _r12[6], [t_('There is a minimum amount of energy that must be absorbed '
                         'for the effect.')], tag='Q12-5')
# MS bold  Max 2 marks for wave description
heading_line(p, _r12[7], 'Wave model', tag='Q12-head2')
ink_line(p, _r12[8], [t_('Max 2 marks for wave description.')], tag='Q12-cap2')
# MS MP6  With waves energy would build up over time
ink_line(p, _r12[9], [t_('With waves energy would build up over time.')], tag='Q12-6')
# MS MP7  So it should work with any frequency/wavelength/colour
ink_line(p, _r12[10], [t_('So it should work with any frequency, wavelength or '
                          'colour.')], tag='Q12-7')

# ---- p9 / Q13 (4, starred): Doppler ----
p = 8
_r13 = HARD_ROWS[8]
# MS MP1  Doppler effect causes a change in frequency/wavelength
ink_line(p, _r13[0], [t_('The Doppler effect causes a change in frequency.')],
         tag='Q13-1')
# MS MP2 first half  (Before X) the car is moving towards the observer so the
#                    frequency is increased
ink_line(p, _r13[1], [t_('Before X the car is moving towards the observer so the '
                         'frequency is increased.')], tag='Q13-2')
# MS MP2 second half  and (after X) the car is moving away from the observer so
#                     the frequency is decreased
ink_line(p, _r13[2], [t_('After X the car is moving away from the observer so the '
                         'frequency is decreased.')], tag='Q13-3')
# MS Maximum 2 from  the wavefronts get closer/further respectively
ink_line(p, _r13[3], [t_('The wavefronts get closer before X and further apart after '
                         'X.')], tag='Q13-4')
# MS Maximum 2 from  At X the frequency observed is the frequency of the sound
#                    emitted
ink_line(p, _r13[4], [t_('At X the frequency observed is the frequency of the sound '
                         'emitted.')], tag='Q13-5')

# ---- p10 / Q14(a) (2) ----
# MS: Determines time period = 25 (us) / Frequency = 40 000 Hz
p = 9
ink_line(p, 419.84, [t_('One complete cycle of the trace spans 2.5 divisions, so '
                        'T = 2.5 \u00d7 10 \u00b5s = 25 \u00b5s.')], tag='Q14a')
ink_line(p, 448.02, [t_('f = 1 \u00f7 T = 1 \u00f7 (25 \u00d7 10'), sup('\u22126'),
                     t_(' s) = 40 000 Hz.')], tag='Q14a2')
tail_write(p, 532.53, [t_('40 000 Hz')], x=409.0, tag='Q14a-tail')

# ---- p11 / Q14(b) (6): the MS points in order ----
p = 10
_r14b = HARD_ROWS[10]
# MS MP1  The signals from the emitters are in phase
ink_line(p, _r14b[0], [t_('The signals from the emitters are in phase.')], tag='Q14b-1')
# MS MP2  Idea of a path/phase difference between the waves arriving from each
#         source
ink_line(p, _r14b[1], [t_('There is a path difference between the waves arriving '
                          'from each source.')], tag='Q14b-2')
# MS MP3  Superposition / interference takes place
ink_line(p, _r14b[2], [t_('Superposition takes place.')], tag='Q14b-3')
# MS MP4  If the path difference is n.lambda, they are in phase
ink_line(p, _r14b[3], [t_('If the path difference is n\u03bb, they are in phase.')],
         tag='Q14b-4')
# MS MP4 (Or)  If the path difference is ( n + 1/2 ) .lambda, they are in
#              antiphase
ink_line(p, _r14b[4], [t_('If the path difference is (n + \u00bd)\u03bb, they are in '
                          'antiphase.')], tag='Q14b-5')
# MS MP5  When in phase constructive interference occurs
ink_line(p, _r14b[5], [t_('When in phase constructive interference occurs.')],
         tag='Q14b-6')
# MS MP5 (Or)  When in antiphase destructive interference occurs
ink_line(p, _r14b[6], [t_('When in antiphase destructive interference occurs.')],
         tag='Q14b-7')
# MS MP6  Constructive interference creates maximum amplitude
ink_line(p, _r14b[7], [t_('Constructive interference creates maximum amplitude.')],
         tag='Q14b-8')
# MS MP6 (Or)  Destructive interference creates minimum amplitude
ink_line(p, _r14b[8], [t_('Destructive interference creates minimum amplitude.')],
         tag='Q14b-9')

# ---- p12 / Q15(a) (2) ----
# MS: Use of R = V/I with V = 3.5 V / R = 5.6 to 6.0 ohm
#     Example of calculation  R = 3.5 V / 610 mA = 5.7 ohm
p = 11
ink_line(p, 610.5, [t_('From the graph, at V = 3.5 V the current is I = 610 mA = '
                       '0.61 A.')], tag='Q15a')
ink_line(p, 638.67, [t_('R = V \u00f7 I = 3.5 V \u00f7 0.61 A = 5.7 \u03a9.')],
         tag='Q15a2')
tail_write(p, 751.36, [t_('5.7 \u03a9')], x=407.0, tag='Q15a-tail')

# ---- p13 / Q15(b) (2) ----
p = 12
# MS MP1  Initially (there is zero current, so) the resistance is infinite /
#         very high
ink_line(p, 110.02, [t_('Initially there is zero current, so the resistance is '
                        'infinite.')], tag='Q15b')
# MS MP2  Once current flows the resistance decreases (rapidly)
ink_line(p, 136.77, [t_('Once current flows the resistance decreases rapidly.')],
         tag='Q15b2')

# ---- p13 / Q15(c) (4) ----
# MS: Use of W = QV / Use of E = hf / h = 6.3e-34 to 6.6e-34 Or V = 2.26 (V) /
#     Comparison of candidate's value to value of h from data list
#     Example  W = 1.6e-19 C x 2.3 V = 3.68e-19 J / h = 3.68e-19 J / 5.7e14 Hz
#              = 6.46e-34 J s
ink_line(p, 511.56, [t_('From the graph the threshold p.d. is V = 2.3 V.')],
         tag='Q15c1')
ink_line(p, 538.32, [t_('W = QV = 1.6 \u00d7 10'), sup('\u221219'),
                     t_(' C \u00d7 2.3 V = 3.68 \u00d7 10'), sup('\u221219'),
                     t_(' J.')], tag='Q15c2')
ink_line(p, 565.07, [t_('Use E = hf with f = 5.7 \u00d7 10'), sup('14'),
                     t_(' Hz, so h = E \u00f7 f.')], tag='Q15c3')
ink_line(p, 591.82, [t_('h = 3.68 \u00d7 10'), sup('\u221219'), t_(' J \u00f7 5.7 \u00d7 10'),
                     sup('14'), t_(' Hz = 6.46 \u00d7 10'), sup('\u221234'), t_(' J s.')],
         tag='Q15c4')
# MS MP4  Comparison of candidate's value to value of h from data list
#         (Also accept % difference calculations)
ink_line(p, 618.58, [t_('The data list value of h is 6.63 \u00d7 10'), sup('\u221234'),
                     t_(' J s.')], tag='Q15c5')
ink_line(p, 645.33, [t_('The calculated value is about 2.6% lower than the data '
                        'list value.')], tag='Q15c6')

# ---- p14 / Q16(a)(i) (3) ----
p = 13
_r16ai = HARD_ROWS[13]
# MS MP1  The graph (only) shows that resistance decreases with increasing
#         temperature
ink_line(p, _r16ai[0], [t_('The graph only shows that resistance decreases with '
                           'increasing temperature.')], tag='Q16ai-1')
# MS MP2  A graph of 1/resistance against temperature would be required
ink_line(p, _r16ai[1], [t_('A graph of 1/resistance against temperature would be '
                           'required.')], tag='Q16ai-2')
# MS MP3  This would be a straight line through the origin if inverse
#         proportionality
ink_line(p, _r16ai[2], [t_('This would be a straight line through the origin if '
                           'inverse proportionality.')], tag='Q16ai-3')

# ---- p15 / Q16(a)(ii) (4) ----
p = 14
_r16aii = HARD_ROWS[14]
# MS MP1  As temperature increases the atoms/molecules/particles/ions vibrate
#         more
ink_line(p, _r16aii[0], [t_('As temperature increases the atoms vibrate more.')],
         tag='Q16aii-1')
# MS MP2  (So,) as temperature increases, more electrons/charge carriers become
#         free
ink_line(p, _r16aii[1], [t_('So as temperature increases, more electrons become '
                            'free.')], tag='Q16aii-2')
# MS MP3  Since I = nAqv this allows a greater current (for the same p.d.)
ink_line(p, _r16aii[2], [t_('Since I = nAqv this allows a greater current for the '
                            'same p.d.')], tag='Q16aii-3')
# MS MP4  Since I increases and R = V/I, R decreases
ink_line(p, _r16aii[3], [t_('Since I increases and R = V/I, R decreases.')],
         tag='Q16aii-4')

# ---- p15 / Q16(b) (3) ----
# MS: Use of ratio of resistors = ratio of p.d.s / Resistance of thermistor =
#     2.1 (kohm) / Temperature (from graph) = 40 to 41 C
#     Example  5.2 kohm / total = 8.5 V / 12 V / Total resistance = 7.3 kohm /
#              Resistance of thermistor = 7.3 kohm - 5.2 kohm = 2.1 kohm
ink_line(p, 620.01, [t_('The ratio of the resistors equals the ratio of the p.d.s, '
                        'so 5.2 k\u03a9 \u00f7 total = 8.5 V \u00f7 12 V.')],
         tag='Q16b1')
ink_line(p, 646.48, [t_('Total resistance = 7.3 k\u03a9, so resistance of thermistor '
                        '= 7.3 k\u03a9 \u2212 5.2 k\u03a9 = 2.1 k\u03a9.')],
         tag='Q16b2')
# MS MP3  Temperature (from graph) = 40 C to 41 C
ink_line(p, 672.95, [t_('The graph gives a temperature of 41 \u00b0C for a resistance '
                        'of 2.1 k\u03a9.')], tag='Q16b3')
tail_write(p, 778.84, [t_('41 \u00b0C')], x=372.0, tag='Q16b-tail')

# ---- p16 / Q16(c) (2) ----
p = 15
# MS MP1  The ohmmeter uses a very small current, so it will not have a heating
#         effect
ink_line(p, 126.86, [t_('The ohmmeter uses a very small current, so it will not have '
                        'a heating effect.')], tag='Q16c')
# MS MP2  A larger current's heating effect could mean that the temperature of
#         the thermistor was higher than the recorded temperature of the water
ink_line(p, 155.03, [t_('A larger current\'s heating effect could mean that the '
                        'temperature of the')], tag='Q16c2')
ink_line(p, 183.21, [t_('thermistor was higher than the recorded temperature of the '
                        'water.')], tag='Q16c3')

# ---- p17 / Q17(a) (2) ----
p = 16
# MS MP1  With a very high resistance the current is zero/negligible
ink_line(p, 508.32, [t_('With a very high resistance the current is zero.')],
         tag='Q17a')
# MS MP2  Therefore the lost volts / Ir is very low / zero and terminal pd =
#         e.m.f.
ink_line(p, 536.5, [t_('Therefore the lost volts Ir is very low and the terminal '
                       'p.d. = e.m.f.')], tag='Q17a2')

# ---- p18 / Q17(b)(i) (3) ----
# MS: Use of e.m.f. = sum of p.d.s / Use of V = IR (Use of e = V + Ir gains
#     MP1 and MP2) / r = 35.5 ohm
#     Example  2.04 V = 1.60 V + (12.4e-3 A x r) / r = 35.5 ohm
p = 17
ink_line(p, 202.81, [t_('The e.m.f. equals the sum of the p.d.s, so \u03b5 = V + Ir.')],
         tag='Q17bi')
ink_line(p, 230.99, [t_('2.04 V = 1.60 V + (12.4 \u00d7 10'), sup('\u22123'),
                     t_(' A \u00d7 r)')], tag='Q17bi2')
ink_line(p, 259.16, [t_('r = (2.04 \u2212 1.60) V \u00f7 (12.4 \u00d7 10'), sup('\u22123'),
                     t_(' A) = 35.5 \u03a9.')], tag='Q17bi3')
tail_write(p, 371.85, [t_('35.5 \u03a9')], x=420.0, tag='Q17bi-tail')

# ---- p18 / Q17(b)(ii) (4) ----
# MS: Use of power = intensity x area / Use of power = IV / Use of efficiency =
#     useful output / input / Efficiency = 0.046 Or 4.6 %
#     Example  power = intensity x area = 270 W m-2 x 1.6e-3 m2 = 0.432 W /
#              power = IV = 12.4 mA x 1.60 V = 1.98e-2 W / Efficiency =
#              1.98e-2 W / 0.432 W = 0.046
ink_line(p, 489.98, [t_('power = intensity \u00d7 area = 270 W m'), sup('\u22122'),
                     t_(' \u00d7 1.6 \u00d7 10'), sup('\u22123'), t_(' m'), sup('2'),
                     t_(' = 0.432 W.')], tag='Q17bii')
ink_line(p, 518.16, [t_('power = IV = 12.4 \u00d7 10'), sup('\u22123'),
                     t_(' A \u00d7 1.60 V = 1.98 \u00d7 10'), sup('\u22122'),
                     t_(' W.')], tag='Q17bii2')
ink_line(p, 546.33, [t_('efficiency = useful output \u00f7 input = 1.98 \u00d7 10'),
                     sup('\u22122'), t_(' W \u00f7 0.432 W = 0.046.')], tag='Q17bii3')
tail_write(p, 687.19, [t_('4.6 %')], x=420.0, tag='Q17bii-tail')

# ---- p19 / Q17(c) (3) ----
# MS: Use of Q = It / Q = 1080 (C) / It doesn't store charge - this is the
#     charge that flows  Or  it doesn't store charge, it stores energy  Or
#     it stores 1080 C x 1.2 V = 1300 J
#     Example  Q = 0.3 A x (60 x 60) s = 1080 C
p = 18
ink_line(p, 174.81, [t_('Q = It = 0.3 A \u00d7 (60 \u00d7 60) s = 1080 C.')],
         tag='Q17c')
ink_line(p, 202.99, [t_('It doesn\'t store charge, it stores energy.')], tag='Q17c2')
ink_line(p, 231.16, [t_('The 1080 C is the charge that flows.')], tag='Q17c3')
ink_line(p, 259.34, [t_('It stores 1080 C \u00d7 1.2 V = 1300 J.')], tag='Q17c4')

# ---- p20 / Q18(a) (2) ----
p = 19
_r18a = HARD_ROWS[19]
# MS MP1  polarised light has all oscillations in a single plane and that is
#         the plane of polarisation
ink_line(p, _r18a[0], [t_('Polarised light has all oscillations in a single plane '
                          'and that is the plane of polarisation.')], tag='Q18a')
# MS MP2  the plane includes the direction of propagation of the light
ink_line(p, _r18a[1], [t_('The plane includes the direction of propagation of the '
                          'light.')], tag='Q18a2')

# ---- p20 / Q18(b)(i) (2) ----
# MS MP1  The idea that the analyser is at 90 degrees to the polariser
ink_line(p, 604.47, [t_('The analyser is at 90\u00b0 to the polariser.')], tag='Q18bi')
# MS MP2  So the light is absorbed
ink_line(p, 632.64, [t_('So the light is absorbed.')], tag='Q18bi2')

# ---- p21 / Q18(b)(ii) (3) ----
p = 20
_r18bii = HARD_ROWS[20]
# MS MP1  If the (plane of polarisation of the) light is rotated (additionally)
#         by a multiple of 180 degrees the plane of polarisation will be the
#         same again
ink_line(p, _r18bii[0], [t_('If the plane of polarisation of the light is rotated by '
                            'a multiple of 180\u00b0')], tag='Q18bii-1')
ink_line(p, _r18bii[1], [t_('the plane of polarisation will be the same again.')],
         tag='Q18bii-2')
# MS MP2  So this will also be at 90 degrees so the light will again be absorbed
ink_line(p, _r18bii[2], [t_('So this will also be at 90\u00b0 so the light will again '
                            'be absorbed.')], tag='Q18bii-3')
# MS MP3  States a suitable angle, e.g. 235, 415 etc
ink_line(p, _r18bii[3], [t_('A suitable angle of rotation is 235\u00b0 (55\u00b0 + '
                            '180\u00b0).')], tag='Q18bii-4')
tail_write(p, 348.05, [t_('235\u00b0')], x=420.0, tag='Q18bii-tail')

# ---- p21 / Q18(b)(iii) (2) ----
# MS MP1  The difference in intensity between nearly maximum intensity and
#         maximum intensity is small
ink_line(p, 452.18, [t_('The difference in intensity between nearly maximum '
                        'intensity')], tag='Q18biii')
ink_line(p, 480.35, [t_('and maximum intensity is small.')], tag='Q18biii2')
# MS MP2  So there will be a greater (percentage) uncertainty when position for
#         maximum intensity is used
ink_line(p, 508.53, [t_('So there will be a greater (percentage) uncertainty')],
         tag='Q18biii3')
ink_line(p, 536.7, [t_('when position for maximum intensity is used.')],
         tag='Q18biii4')

# ---- p22 / Q18(c) (6) ----
p = 21
_r18c = HARD_ROWS[21]
# MS MP1  The electrons are found in discrete/specific energy levels
ink_line(p, _r18c[0], [t_('The electrons are found in discrete energy levels.')],
         tag='Q18c-1')
# MS MP2  Electrons are excited / electrons move to higher levels
ink_line(p, _r18c[1], [t_('The electrons are excited and move to higher levels.')],
         tag='Q18c-2')
# MS MP3  Electrons (rapidly) fall to lower levels
ink_line(p, _r18c[2], [t_('The electrons fall rapidly to lower levels.')],
         tag='Q18c-3')
# MS MP4  They emit the energy as photons with energy equal to the difference
#         in levels
ink_line(p, _r18c[3], [t_('They emit the energy as photons with energy equal to the '
                          'difference in levels.')], tag='Q18c-4')
# MS MP5  Photon energy = hf
ink_line(p, _r18c[4], [t_('Photon energy = hf.')], tag='Q18c-5')
# MS MP6  Only specific energy changes/differences are possible, so only
#         specific wavelengths/frequencies are possible
ink_line(p, _r18c[5], [t_('Only specific energy changes are possible, so only '
                          'specific wavelengths are possible.')], tag='Q18c-6')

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
