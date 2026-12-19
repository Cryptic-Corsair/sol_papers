"""WPH11/01 June 2021 (P66393A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson provisional mark scheme
(WPH11_01_2106_MS, Summer 2021 teacher-assessed-grades series).  No
examiner report was published for this series (probed Pearson April 2021
to January 2022, absent), so emphasis follows the mark scheme alone.
No wording is copied from any existing solved paper; this paper was not
in the site registry.  Machinery follows the January 2021 generator;
geometry was surveyed fresh from this question paper.  Sources are the
official Pearson files fetched by fetch_sources_wph11_2021june.py
(que_20210429, msc_20210517).

Rubric: structure and link MS points, state implied steps, bridge big
mark-scheme jumps with a line or two of route working, explicit
conclusions, plain candidate language only, commas near-zero and never
before so, varied sentence rhythm, clause per dotted row with surplus
rows spread, stacked fractions, one relation per line.  Q15 is the
starred six-mark explain answer and is staged by stage of the flight.

Tick retrofit (Jan 2014 standard, commit 39fa47f, as applied to
Jan 2020 in 04fb38b and Jan 2021 in e33067c).  Small blue ticks in
the right margin at x 541.5 to 548.5, clear of the printed border,
Section B only and no MCQ ticks.  One tick where each of the 70
Section B marks lands, at the line or diagram feature that completes
the mark.  Answer wording and layout are unchanged by the retrofit.
"""
import math
import re
import sys

import fitz

sys.path.insert(0, '/home/z/my-project/scripts/paper-pipeline')
import house_style as HS
from house_style import (BASELINE_UP, FRAC_SIZE, MAIN, MCQ_CENTRE_OFF, MCQ_CROSS_HALF,
                         MCQ_CROSS_WIDTH, NOTE, NOTE_BASELINE_UP, NOTE_GAP,
                         NWS_EM, PATRICK_HAND_TTF as PAT, SSZ, SUB_DN,
                         SUP_UP, TAIL_BASELINE_UP,
                         WENKAI_MEDIUM_TTF as WKMED, WS_EM,
                         chaining_violation)

SRC = '/home/z/my-project/work/sources/wph11-2021-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2021-june-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2021-june-solved-linked.pdf'

INK = HS.INK_RGB                 # #142985 dark pen blue, one colour for all ink
RIGHT = 553.0                    # printed dotted rows end at 550.1 to 552.2 (surveyed)

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)      # Patrick Hand, the handwriting ink
G = fitz.Font(fontfile=WKMED)    # WenKai Medium, fallback for Greek/math glyphs

# ---------- identity checks ----------
_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P66393A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'WPH11_01_2106_MS' in _all_ms, 'wrong MS, WPH11_01_2106_MS expected'
assert 'Mark Scheme (Provisional)' in _all_ms and 'Summer 2021' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 15, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 6, 12: 7, 13: 9, 14: 8, 15: 6, 16: 7, 17: 12, 18: 15}
PARTS = {11: (2, 2, 2), 12: (3, 4), 13: (2, 2, 3, 2), 14: (5, 3),
         15: (6,), 16: (3, 2, 2), 17: (2, 3, 3, 2, 2),
         18: (2, 5, 3, 3, 2)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'C', 3: 'C', 4: 'B', 5: 'D', 6: 'B', 7: 'B',
          8: 'C', 9: 'D', 10: 'C'}
# Q11
p11 = (7.15 + 5.35) * 1e4 * 3.62
v11 = (p11 - 7.15e4 * 4.50) / 5.35e4
ek11i = 0.5 * 7.15e4 * 4.50 ** 2 + 0.5 * 5.35e4 * v11 ** 2  # unrounded v
ek11f = 0.5 * 12.5e4 * 3.62 ** 2
assert round(p11 / 1e5, 2) == 4.53 and round(p11 / 1e5, 1) == 4.5
assert round(v11, 2) == 2.44 and round(v11, 3) == 2.444
# printed Q11(c) substitution keeps the extra digit of v: with 2.44 the
# initial Ek would round to 8.83 x 10^5 J, with 2.444 it rounds to 8.84
ek11i_printed = 0.5 * 7.15e4 * 4.50 ** 2 + 0.5 * 5.35e4 * 2.444 ** 2
assert round(ek11i_printed / 1e5, 2) == 8.84
assert round(ek11i / 1e5, 2) == 8.84 and round(ek11f / 1e5, 2) == 8.19
assert round((ek11f - ek11i) / 1e4, 1) == -6.5
# Q12
v12 = math.sqrt(2 * 9.81 * 0.50)
ab12 = math.hypot(2.0, 0.50)
tab12 = 2 * ab12 / v12
tbc12 = 1.0 / v12
assert round(v12, 2) == 3.13 and round(v12) == 3
assert round(ab12, 2) == 2.06 and round(tab12, 2) == 1.32
assert round(tbc12, 2) == 0.32 and round(tab12 + tbc12, 2) == 1.64
# Q13
u13 = 1.03e3 * 9.81 * 5.83e3
m13 = u13 / 9.81
u13b = 1.01e3 * 9.81 * 5.83e3
dm13 = (u13 - u13b) / 9.81
assert round(u13 / 1e7, 2) == 5.89 and round(u13 / 1e7, 1) == 5.9
assert round(m13 / 1e6, 2) == 6.00
assert round(u13b / 1e7, 2) == 5.78
assert round(dm13 / 1e5, 2) == 1.17 and round(dm13 / 1e5) == 1
# printed Q13(b)(ii) route: mass out is fall in density times volume
assert abs((1.03e3 - 1.01e3) * 5.83e3 - dm13) < 1e-6
# Q14
vh14 = 25 * math.cos(math.radians(10))
vv14 = 25 * math.sin(math.radians(10))
t14 = 30 / vh14
s14 = vv14 * t14 - 0.5 * 9.81 * t14 ** 2
ek14 = 0.5 * 63 * 23 ** 2
f14 = ek14 / 43
assert round(vh14, 1) == 24.6 and round(vv14, 2) == 4.34
assert round(t14, 2) == 1.22 and round(s14, 2) == -1.99
assert round(2.9 + s14, 2) == 0.91 and 2.9 + s14 > 0
assert round(ek14 / 1e4, 2) == 1.67 and round(f14) == 388
# Q16
r1 = 1.80 * 1.23e4 / 6.00
r2 = 4.20 * 1.23e4 / 6.00
f16 = 1.23e4 / 9.81 * 5.50 * 9.81
assert round(r1 / 1e3, 2) == 3.69 and round(r2 / 1e3, 2) == 8.61
assert round((r1 + r2) / 1e4, 2) == 1.23
assert abs(f16 - 67650) < 1 and round(f16 / 1e4, 1) == 6.8
# Q17
k17 = 2.70e9 * 3.00e-4 / 6.00
dx17 = 2500 / k17
e17 = 0.5 * 2500 * dx17
w17 = 5000 * 1.50
assert abs(k17 - 1.35e5) < 1  # printed 1.35, about 1.4 (x10^5)
assert round(dx17 / 1e-2, 2) == 1.85 and round(e17, 1) == 23.1
assert w17 == 7500 and e17 < 0.01 * w17
# Q18
vol18 = 4 / 3 * math.pi * 0.0175 ** 3
u18 = 2.24e-5 * 1.43e3 * 9.81  # printed route uses rounded volume, as MS
w18 = 2.24e-5 * 2.52e3 * 9.81
k18 = 6.0e-3 / 10.0e-4  # triangle corner sits on printed line/data point
eta18 = (2.52 - 1.43) * 1e3 * 9.81 / (18 * k18)
assert round(vol18 / 1e-5, 2) == 2.24
assert round(u18, 3) == 0.314 and round(w18, 3) == 0.554
assert round(w18 - u18, 2) == 0.24
assert 5.8 <= k18 <= 6.2 and round(k18, 1) == 6.0
assert round(eta18) == 99

# =====================================================================
# ink helpers (handwriting font, per-character fallback to WenKai)
# =====================================================================
PROBLEMS = []

def has_glyph(ch):
    return F.has_glyph(ord(ch))

def hand_len(s, size, ws_em=WS_EM):
    """Width of s drawn with the per-character font fallback and the
    extra word spacing the user asked for (ws_em per space)."""
    w = 0.0
    for ch in s:
        w += (F if has_glyph(ch) else G).text_length(ch, size)
        if ch == ' ':
            w += ws_em * size
    return w

def _runs(s):
    """Split s into consecutive runs sharing one font."""
    runs = []
    cur, cur_pat = '', None
    for ch in s:
        pat = has_glyph(ch)
        if cur_pat is None or pat == cur_pat:
            cur += ch
            cur_pat = pat
        else:
            runs.append((cur, cur_pat))
            cur, cur_pat = ch, pat
    if cur:
        runs.append((cur, cur_pat))
    return runs

def draw_text(page, x, base, s, size, color, ws_em=WS_EM):
    """Insert s at the baseline, switching fonts glyph by glyph and giving
    every separating space its natural width plus the extra word spacing."""
    for txt, pat in _runs(s):
        fname = 'patR' if pat else 'wkM'
        ffile = PAT if pat else WKMED
        fnt = F if pat else G
        parts = txt.split(' ')
        for i, part in enumerate(parts):
            if part:
                page.insert_text((x, base), part, fontsize=size, fontname=fname,
                                 fontfile=ffile, color=color)
                x += fnt.text_length(part, size)
            if i < len(parts) - 1:
                x += fnt.text_length(' ', size) + ws_em * size
    return x

def check_width(tag, w):
    if w > RIGHT:
        PROBLEMS.append('p%s %s overflows right edge x=%.1f' % (tag[0], tag[1], w))

def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += hand_len(s, size)
        elif k in ('sup', 'sub'):
            w += hand_len(s, SSZ)
        elif k == 'root':
            w += (F if has_glyph('\u221a') else G).text_length('\u221a', size) + \
                (hand_len(s, size) if isinstance(s, str) else W(s, size))
        elif k == 'frac':
            w += max(W(s[0], FRAC_SIZE), W(s[1], FRAC_SIZE)) + 10
    return w

def draw_seg(page, x, base, seg, size, color, in_den=False):
    for k, s in seg:
        if isinstance(s, str):
            for ch in s:
                if ord(ch) > 127 and not (has_glyph(ch) or G.has_glyph(ord(ch))):
                    PROBLEMS.append('missing glyph %r in %r' % (ch, s))
        if k == 't':
            x = draw_text(page, x, base, s, size, color)
        elif k == 'sup':
            # inside a denominator raise less, so the superscript glyph
            # stays below the fraction rule instead of crossing it
            draw_text(page, x, base - (2.0 if in_den else SUP_UP), s, SSZ, color)
            x += hand_len(s, SSZ)
        elif k == 'sub':
            draw_text(page, x, base + SUB_DN, s, SSZ, color)
            x += hand_len(s, SSZ)
        elif k == 'root':
            r = (F if has_glyph('\u221a') else G).text_length('\u221a', size)
            if isinstance(s, str):
                draw_text(page, x, base, '\u221a', size, color)
                page.draw_line((x + r - 2.5, base - 0.79 * size),
                               (x + r + hand_len(s, size) + 2.5, base - 0.79 * size),
                               color=color, width=0.8)
                x += r
                draw_text(page, x, base, s, size, color)
                x += hand_len(s, size)
            else:
                # root over a stacked fraction: hand-drawn tall root sign
                # (a stretched glyph would report a non-house span size)
                pts = [(x + 3, base - 9), (x + 5, base - 4),
                       (x + 7, base + 4), (x + 12, base - 19.5)]
                sh = page.new_shape()
                for a, b in zip(pts, pts[1:]):
                    sh.draw_line(a, b)
                sh.finish(color=color, width=1.5, lineCap=1, lineJoin=1)
                sh.commit()
                cw = W(s, size)
                page.draw_line((x + 12, base - 19.5),
                               (x + 16 + cw + 2.5, base - 19.5),
                               color=color, width=0.9)
                x += 16
                x = draw_seg(page, x, base, s, size, color)
        elif k == 'frac':
            # proper stacked fraction, June 2020 final geometry: numerator
            # centred above the rule, denominator centred below it
            num, den = s
            nw, dw = W(num, FRAC_SIZE), W(den, FRAC_SIZE)
            bw = max(nw, dw)
            draw_seg(page, x + 5 + (bw - nw) / 2, base - 9.5, num, FRAC_SIZE, color)
            draw_seg(page, x + 5 + (bw - dw) / 2, base + 8.0, den, FRAC_SIZE,
                     color, in_den=True)
            page.draw_line((x + 3.5, base - 3.0), (x + bw + 6.5, base - 3.0),
                           color=color, width=1.0)
            x += bw + 10
    return x

ROWS_USED = set()
def ink_line(pno, row_y, segs, size=MAIN, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline (BASELINE_UP above)."""
    assert (pno, round(row_y, 2)) not in ROWS_USED, 'row written twice %s' % tag
    ROWS_USED.add((pno, round(row_y, 2)))
    check_width((str(pno + 1), 'y%.0f %s' % (row_y, tag)), W(segs, size) + x)
    draw_seg(doc[pno], x, row_y - BASELINE_UP, segs, size, INK)

def ink_at(pno, x, y, segs, size=MAIN, tag=''):
    check_width((str(pno + 1), 'at %s' % tag), W(segs, size) + x)
    draw_seg(doc[pno], x, y, segs, size, INK)

def wrap_note(pno, x, y, text, size, gap, xmax=RIGHT):
    """Plain handwritten note, wrapped at word boundaries."""
    words = text.split(' ')
    line = ''
    for wd in words:
        trial = (line + ' ' + wd).strip()
        if hand_len(trial, size, NWS_EM) + x > xmax and line:
            check_width((str(pno + 1), 'note'), hand_len(line, size, NWS_EM) + x)
            draw_text(doc[pno], x, y, line, size, INK, NWS_EM)
            y += gap
            line = wd
        else:
            line = trial
    if line:
        check_width((str(pno + 1), 'note'), hand_len(line, size, NWS_EM) + x)
        draw_text(doc[pno], x, y, line, size, INK, NWS_EM)
    return y

def note_line(pno, row_y, text, x=45, size=NOTE):
    wrap_note(pno, x, row_y - NOTE_BASELINE_UP, text, size, NOTE_GAP)

def note_at(pno, x, y, text, size=NOTE, xmax=RIGHT):
    wrap_note(pno, x, y, text, size, NOTE_GAP, xmax)

def clear_baseline(pno, x, want_y, size):
    """Push the start baseline below any printed text reaching the note band."""
    asc = 0.80 * size
    y = want_y
    for r in PRINTED[pno]:
        if r.x1 > x - 2 and r.y0 < want_y + size and r.y1 > y - asc - 1.0:
            y = max(y, r.y1 + asc + 1.5)
    return y

def tail_write(pno, tail_y, segs, x=445.0, tag=''):
    """Final value written on the printed dotted tail after the prompt."""
    check_width((str(pno + 1), 'tail %s' % tag), W(segs, MAIN) + x)
    draw_seg(doc[pno], x, tail_y - TAIL_BASELINE_UP, segs, MAIN, INK)

def mcq_mark(pno, cx, cy):
    """Bold cross centred in the printed option box."""
    page = doc[pno]
    a = MCQ_CROSS_HALF
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=MCQ_CROSS_WIDTH)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=MCQ_CROSS_WIDTH)

def arrow(page, x0, y0, x1, y1, head=7.0, width=1.5):
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    page.draw_line((x0, y0), (bx, by), color=INK, width=width)
    left = (bx - uy * head * 0.55, by + ux * head * 0.55)
    right = (bx + uy * head * 0.55, by - ux * head * 0.55)
    page.draw_line(left, (x1, y1), color=INK, width=width)
    page.draw_line(right, (x1, y1), color=INK, width=width)

def dash(page, x0, y0, x1, y1, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=INK, width=width, dashes='[2 2] 0')

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([t_('1')], [t_('2')])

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


# =====================================================================
# geometry surveyed fresh from this QP (rows, tails, MCQ boxes)
# =====================================================================

# =====================================================================
# geometry surveyed fresh from this QP (rows, tails, MCQ boxes)
# =====================================================================
HARD_ROWS = {
    8: [250.57, 278.75, 306.93, 335.1,
        401.24, 429.42, 457.6, 485.77, 513.95,
        608.26, 636.44, 664.61, 692.79],
    9: [330.09, 358.27, 386.45, 414.62, 442.8,
        508.94, 537.11, 565.29, 593.47, 621.64, 649.82, 677.99, 706.17],
    11: [442.7, 470.88, 499.05, 527.23,
         621.55, 649.72, 677.9, 706.07],
    12: [164.83, 193.01, 221.19, 249.36,
         353.48, 381.66, 409.83, 438.01],
    13: [375.25, 403.42, 431.6, 459.78, 487.95, 516.13, 544.3, 572.48,
         600.66, 628.83],
    14: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69, 343.87],
    16: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91, 310.09,
         338.26, 366.44, 394.62, 422.79],
    17: [420.16, 448.33, 476.51, 504.68, 532.86, 561.04, 589.21, 617.39],
    18: [150.83, 179.01, 207.19, 235.36,
         353.66, 381.83, 410.01, 438.18],
    19: [495.57, 523.57, 551.57, 579.57,
         644.57, 672.57, 700.57, 728.57, 756.58, 784.58],
    20: [136.83, 165.01, 193.19, 221.36, 249.54, 277.71,
         376.05, 404.22, 432.4, 460.57,
         572.91, 601.09, 629.26, 657.44],
    21: [507.29, 535.47, 563.64, 591.82],
    22: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69, 343.87, 372.04,
         400.22,
         575.3, 603.48, 631.65, 659.83, 688.01, 716.18],
    23: [112.87, 141.04, 169.22, 197.4, 225.57, 253.75,
         511.62, 539.79, 567.97, 596.15],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {8: [542.11, 720.96], 9: [734.32], 11: [555.39],
              12: [466.18], 14: [372.02], 17: [645.54, 673.72],
              18: [263.53], 20: [305.87, 488.74], 23: [281.91, 624.31]}
for pno, tails in HARD_TAILS.items():
    live = live_rows(pno)
    for ty in tails:
        assert any(abs(y - ty) < 0.35 for y in live), \
            'tail %.2f missing on page %d' % (ty, pno + 1)
        _n_checked += 1
print('rows verified', _n_checked)

# printed text spans, snapshotted BEFORE any ink is drawn (collision gate)
PRINTED = {}
for _p in range(len(doc)):
    _spans = []
    for _blk in doc[_p].get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                if not is_dots(_sp['text']):
                    _spans.append(fitz.Rect(_sp['bbox']))
    PRINTED[_p] = _spans

def live_boxes(pno):
    out = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return out

# =====================================================================
# margin mark ticks (Jan 2014 standard)
# small tick in the right margin clear of the border where each mark
# lands, Section B only, no MCQ ticks.  The tick plan after Section B
# asserts total 70 and the per-question totals in MARKS.
# =====================================================================
TICKS = []

def tick(pno, y, tag=''):
    x = 541.5
    assert 541.5 <= x and x + 7.0 <= 548.5, 'tick outside x 541.5 to 548.5'
    page = doc[pno]
    sh = page.new_shape()
    sh.draw_polyline([fitz.Point(x, y), fitz.Point(x + 2.5, y + 3.5),
                      fitz.Point(x + 7.0, y - 4.5)])
    sh.finish(color=INK, width=1.2, lineCap=1, lineJoin=1,
              closePath=False)
    sh.commit()
    TICKS.append((pno + 1, round(y, 1), tag))

def row_tick(pno, row_y, tag=''):
    tick(pno, row_y - 6.0, tag)

MCQ = [
    # page, x0, tops, answer idx, note x, note y, note text (fresh from MS)
    (1, 60.6, [194.5, 218.5, 242.5, 266.5], 3, 300, 200,
     'Weight and momentum and velocity have direction so are vectors. '
     'Kinetic energy is a scalar so D is correct.'),
    (1, 60.6, [386.5, 434.5, 482.5, 530.5], 2, 300, 392,
     'Mass is weight divided by g. Density is mass divided by volume so C is correct.'),
    (2, 65.1, [110.5, 134.5, 170.5, 206.5], 2, 60, 242,
     'Forces balance and road friction drives the van forwards so C is correct.'),
    (2, 65.1, [350.5, 386.5, 434.5, 482.5], 1, 300, 356,
     'Useful power is energy divided by 3600 s and input power is useful power '
     'divided by 0.32. So B is correct and C would give input below output.'),
    (3, 60.6, [146.5, 194.5, 242.5, 290.5], 3, 300, 152,
     'Extension is F x divided by A E and the force is compressive. '
     'So the length falls by that amount and D is correct.'),
    (3, 60.6, [410.5, 458.5, 506.5, 554.5], 1, 300, 416,
     'Power is work done divided by time and work done is F times s. '
     'So P is F s divided by t and B gives F.'),
    (4, 65.1, [494.5, 518.5, 542.5, 566.5], 1, 300, 612,
     'Both fall with acceleration g and gain the same kinetic energy. '
     'Their final velocities differ in direction so B is correct.'),
    (5, 60.6, [470.5, 494.5, 518.5, 542.5], 2, 300, 580,
     'Drag grows with speed so the resultant force and acceleration fall. '
     'Acceleration reaches zero at constant speed so C is correct.'),
    (6, 65.1, [374.5, 398.5, 422.5, 446.5], 3, 300, 492,
     'Past X strain grows fast while stress even dips. '
     'That is yielding so D is correct.'),
    (7, 60.6, [230.5, 302.5, 374.5, 446.5], 2, 360, 250,
     'Tip to tail forces give R closing the triangle in C.'),
]
CROSSES = []
for _i, (pno, bx, tops, idx, nx, ny, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + MCQ_CENTRE_OFF, tops[idx] + MCQ_CENTRE_OFF
    mcq_mark(pno, cx, cy)
    CROSSES.append((_i, pno + 1, 'ABCD'[idx], round(cx, 1), round(cy, 1)))
    note_at(pno, nx + 0.37, clear_baseline(pno, nx, ny, NOTE), note)
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B
# =====================================================================

# ---- p9 / Q11 (6): railway carriages ----
p = 8
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('p = mv')], tag='Q11a1')
ink_line(p, R[1], [t_('Total mass = 7.15 × 10'), sup('4'),
                   t_(' + 5.35 × 10'), sup('4'), t_(' = 12.5 × 10'),
                   sup('4'), t_(' kg.')], tag='Q11a2')
ink_line(p, R[2], [t_('p = 12.5 × 10'), sup('4'), t_(' × 3.62')], tag='Q11a3')
ink_line(p, R[3], [t_('p = 4.53 × 10'), sup('5'), t_(' kg m s'), sup('−1'),
                   t_(' so about 4.5 × 10'), sup('5'), t_(' kg m s'),
                   sup('−1'), t_('.')], tag='Q11a4')
ink_line(p, R[4], [t_('Total momentum before the collision equals the total after it.')],
         tag='Q11b1')
# symbolic equation before substitution (user rule, 2026-12-19)
ink_line(p, R[5], [t_('m'), sub('1'), t_('u'), sub('1'), t_(' + m'), sub('2'),
                   t_('u'), sub('2'), t_(' = (m'), sub('1'), t_(' + m'),
                   sub('2'), t_(')V')], tag='Q11b2')
ink_line(p, R[6], [t_('7.15 × 10'), sup('4'), t_(' × 4.50 + 5.35 × 10'),
                   sup('4'), t_('v = 4.53 × 10'), sup('5')], tag='Q11b3')
ink_line(p, R[7], [t_('5.35 × 10'), sup('4'), t_('v = 4.53 × 10'), sup('5'),
                   t_(' − 3.22 × 10'), sup('5'), t_(' = 1.31 × 10'), sup('5')],
         tag='Q11b4')
ink_line(p, R[8], [t_('v = '),
                   fr([t_('1.31 × 10'), sup('5')], [t_('5.35 × 10'), sup('4')]),
                   t_(' = 2.44 m s'), sup('−1')], tag='Q11b5')
tail_write(p, 542.11, [t_('2.44 m s'), sup('−1')], tag='Q11b-tail')
# bridging: show both substitutions, the MS states only the two Ek values.
# Initial Ek is the sum for the two carriages before they join and the
# speed 2.444 keeps an extra digit so the printed route rounds to 8.84.
ink_line(p, R[9], [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'),
                   t_(' for each carriage.')], tag='Q11c1')
ink_line(p, R[10], [t_('Initial E'), sub('k'), t_(' = '), HALF,
                    t_(' (7.15 × 10'), sup('4'), t_(' × 4.50'), sup('2'),
                    t_(' + 5.35 × 10'), sup('4'), t_(' × 2.444'), sup('2'),
                    t_(') = 8.84 × 10'), sup('5'), t_(' J')], tag='Q11c2')
ink_line(p, R[11], [t_('Final E'), sub('k'), t_(' = '), HALF,
                    t_(' × 12.5 × 10'), sup('4'), t_(' × 3.62'), sup('2'),
                    t_(' = 8.19 × 10'), sup('5'), t_(' J')], tag='Q11c3')
# MS gives the magnitude of the loss with no minus sign; never sign an
# answer the MS leaves unsigned (user rule, 2026-12-19). Direction in words.
ink_line(p, R[12], [t_('Loss of E'), sub('k'), t_(' = 8.84 × 10'), sup('5'),
                    t_(' − 8.19 × 10'), sup('5'),
                    t_(' = 6.5 × 10'), sup('4'), t_(' J.')], tag='Q11c4')
tail_write(p, 720.96, [t_('6.5 × 10'), sup('4'), t_(' J')], x=445.0,
           tag='Q11c-tail')

# ---- p10 / Q12 (7): trolley down track ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Loss of gravitational potential energy equals gain of kinetic energy.')],
         tag='Q12a1')
ink_line(p, R[1], [t_('mgΔh = '), HALF, t_('mv'), sup('2')], tag='Q12a2')
ink_line(p, R[2], [t_('The mass cancels so '), HALF, t_('v'), sup('2'),
                   t_(' = gΔh.')], tag='Q12a3')
ink_line(p, R[3], [t_('v = '), rt('2 × 9.81 × 0.50')], tag='Q12a4')
ink_line(p, R[4], [t_('v = 3.13 m s'), sup('−1'),
                   t_(' so about 3 m s'), sup('−1'), t_('.')], tag='Q12a5')
ink_line(p, R[5], [t_('AB'), sup('2'), t_(' = 2.0'), sup('2'),
                   t_(' + 0.50'), sup('2'), t_(' by Pythagoras.')], tag='Q12b1')
ink_line(p, R[6], [t_('AB = '), rt('4.25'), t_(' = 2.06 m')],
         tag='Q12b2')
ink_line(p, R[7], [t_('s = '), HALF, t_('(u + v)t')], tag='Q12b3')
ink_line(p, R[8], [t_('u = 0 so 2.06 = '), HALF,
                   t_(' × (0 + 3.13) × t'), sub('AB')],
         tag='Q12b4')
ink_line(p, R[9], [t_('t'), sub('AB'), t_(' = '),
                   fr([t_('2 × 2.06')], [t_('3.13')]), t_(' = 1.32 s')],
         tag='Q12b5')
ink_line(p, R[10], [t_('Speed stays at 3.13 m s'), sup('−1'),
                    t_(' from B to C.')], tag='Q12b6')
ink_line(p, R[11], [t_('t'), sub('BC'), t_(' = '),
                    fr([t_('1.0 m')], [t_('3.13 m s'), sup('−1')]),
                    t_(' = 0.32 s')], tag='Q12b7')
ink_line(p, R[12], [t_('Total time = 1.32 + 0.32 = 1.64 s')], tag='Q12b8')
tail_write(p, 734.32, [t_('1.64 s')], tag='Q12-tail')

# ---- p12-13 / Q13 (9): submarine ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Upthrust is the weight of seawater displaced.')],
         tag='Q13ai1')
ink_line(p, R[1], [t_('ρ = '), fr([t_('m')], [t_('V')]),
                   t_(' and W = mg')], tag='Q13ai2')
ink_line(p, R[2], [t_('So upthrust U = ρVg.')], tag='Q13ai3')
ink_line(p, R[3], [t_('U = 1.03 × 10'), sup('3'), t_(' × 5.83 × 10'),
                   sup('3'), t_(' × 9.81 = 5.89 × 10'), sup('7'), t_(' N')],
         tag='Q13ai4')
tail_write(p, 555.39, [t_('5.9 × 10'), sup('7'), t_(' N')], x=445.0,
           tag='Q13ai-tail')
ink_line(p, R[4], [t_('The submarine is stationary so the resultant force is zero.')],
         tag='Q13aii1')
ink_line(p, R[5], [t_('So its weight equals the upthrust.')], tag='Q13aii2')
ink_line(p, R[6], [t_('W = mg')], tag='Q13aii3')
ink_line(p, R[7], [t_('m = '),
                   fr([t_('5.89 × 10'), sup('7'), t_(' N')],
                      [t_('9.81 N kg'), sup('−1')]),
                   t_(' = 6.00 × 10'), sup('6'), t_(' kg')], tag='Q13aii4')
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Volume displaced stays the same but density is lower.')],
         tag='Q13bi1')
ink_line(p, R[1], [t_('So the upthrust becomes less than the weight.')],
         tag='Q13bi2')
ink_line(p, R[2], [t_('There is a resultant force downwards.')], tag='Q13bi3')
ink_line(p, R[3], [t_('So the submarine begins to sink.')], tag='Q13bi4')
ink_line(p, R[4], [t_('U = ρVg with the lower density.')], tag='Q13bii1')
ink_line(p, R[5], [t_('New upthrust = 1.01 × 10'), sup('3'),
                   t_(' × 5.83 × 10'), sup('3'),
                   t_(' × 9.81 = 5.78 × 10'), sup('7'), t_(' N')],
         tag='Q13bii2')
# weight must fall by the fall in upthrust; use density difference for
# that fall so rounded upthrusts are not subtracted from each other
ink_line(p, R[6], [t_('Fall in upthrust = (1.03 − 1.01) × 10'), sup('3'),
                   t_(' × 5.83 × 10'), sup('3'), t_(' × 9.81 = 1.14 × 10'), sup('6'), t_(' N')],
         tag='Q13bii3')
ink_line(p, R[7], [t_('Mass out = '),
                   fr([t_('1.14 × 10'), sup('6'), t_(' N')],
                      [t_('9.81 N kg'), sup('−1')]),
                   t_(' = 1.17 × 10'), sup('5'), t_(' kg')], tag='Q13bii4')
tail_write(p, 466.18, [t_('1 × 10'), sup('5'), t_(' kg out')], x=445.0,
           tag='Q13bii-tail')

# ---- p14-15 / Q14 (8): skier ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal component of velocity is 25 cos 10°.')],
         tag='Q14a1')
ink_line(p, R[1], [t_('v'), sub('H'), t_(' = 24.62 m s'), sup('−1')],
         tag='Q14a2')
ink_line(p, R[2], [t_('Vertical component of velocity is 25 sin 10°.')],
         tag='Q14a3')
ink_line(p, R[3], [t_('v'), sub('V'), t_(' = 4.341 m s'), sup('−1')],
         tag='Q14a4')
ink_line(p, R[4], [t_('s = vt')], tag='Q14a5')
ink_line(p, R[5], [t_('t = '),
                   fr([t_('30 m')], [t_('24.62 m s'), sup('−1')]),
                   t_(' = 1.2185 s')], tag='Q14a6')
ink_line(p, R[6], [t_('Take upwards as positive so a = −g.')], tag='Q14a7')
ink_line(p, R[7], [t_('s = ut + '), HALF, t_('at'), sup('2')], tag='Q14a8')
ink_line(p, R[8], [t_('s = 4.341 × 1.2185 − '), HALF,
                   t_(' × 9.81 × 1.2185'), sup('2'), t_(' = −1.99 m')],
         tag='Q14a9')
ink_line(p, R[9], [t_('Height above flat surface = 2.9 − 1.99 = 0.91 m so she reaches it.')],
         tag='Q14a10')
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2')],
         tag='Q14b1')
ink_line(p, R[1], [t_('E'), sub('k'), t_(' = '), HALF,
                   t_(' × 63 × 23'), sup('2')], tag='Q14b2')
ink_line(p, R[2], [t_('E'), sub('k'), t_(' = 1.67 × 10'), sup('4'), t_(' J')],
         tag='Q14b3')
ink_line(p, R[3], [t_('Work done against the force removes this kinetic energy.')],
         tag='Q14b4')
ink_line(p, R[4], [t_('ΔW = FΔs')], tag='Q14b5')
ink_line(p, R[5], [t_('1.67 × 10'), sup('4'), t_(' = F × 43')], tag='Q14b6')
ink_line(p, R[6], [t_('F = '),
                   fr([t_('1.67 × 10'), sup('4'), t_(' J')], [t_('43 m')]),
                   t_(' = 388 N')], tag='Q14b7')
tail_write(p, 372.02, [t_('388 N')], x=445.0, tag='Q14b-tail')

# ---- p17 / Q15 (6, starred): spacecraft stages, staged ----
p = 16
STAGES15 = [
    'At first the astronaut accelerates with the spacecraft. The seat pushes '
    'the astronaut forwards and by Newton’s third law the astronaut pushes '
    'back on the seat so the seat back is compressed.',
    'Fuel is used up so mass decreases but rocket force is constant. '
    'Acceleration increases so the seat must push harder and is compressed '
    'further and further.',
    'At shut-down the rocket force becomes zero. The seat decompresses and '
    'pushes the astronaut forwards. The safety strap then holds the '
    'astronaut in place.',
]
_rows15 = HARD_ROWS[p]
_i15 = 0
for _si, _stage in enumerate(STAGES15):
    if _si:
        _i15 += 1                      # blank dotted row between stages
    _line = ''
    for _wd in _stage.split(' '):
        _trial = (_line + ' ' + _wd).strip()
        if hand_len(_trial, MAIN) + 45 > 481 and _line:
            ink_line(p, _rows15[_i15], [t_(_line)], tag='Q15-s%d' % _si)
            _i15 += 1
            _line = _wd
        else:
            _line = _trial
    if _line:
        ink_line(p, _rows15[_i15], [t_(_line)], tag='Q15-s%d' % _si)
        _i15 += 1
print('Q15 rows used', _i15, 'of', len(_rows15))

# ---- p18-19 / Q16 (7): dragster ----
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('moment = F x')], tag='Q16a1')
ink_line(p, R[1], [t_('The dragster is stationary so moments balance.')],
         tag='Q16a2')
ink_line(p, R[2], [t_('Moments about rear axle balance so R'), sub('1'),
                   t_(' × 6.00 = W × 1.80.')], tag='Q16a3')
ink_line(p, R[3], [t_('R'), sub('1'), t_(' × 6.00 = 1.23 × 10'), sup('4'),
                   t_(' × 1.80')], tag='Q16a4')
ink_line(p, R[4], [t_('R'), sub('1'), t_(' = '),
                   fr([t_('1.23 × 10'), sup('4'), t_(' × 1.80')], [t_('6.00')]),
                   t_(' = 3.69 × 10'), sup('3'), t_(' N')], tag='Q16a5')
ink_line(p, R[5], [t_('Moments about front axle balance so R'), sub('2'),
                   t_(' × 6.00 = W × 4.20.')], tag='Q16a6')
ink_line(p, R[6], [t_('R'), sub('2'), t_(' × 6.00 = 1.23 × 10'), sup('4'),
                   t_(' × 4.20')], tag='Q16a7')
ink_line(p, R[7], [t_('R'), sub('2'), t_(' = '),
                   fr([t_('1.23 × 10'), sup('4'), t_(' × 4.20')], [t_('6.00')]),
                   t_(' = 8.61 × 10'), sup('3'), t_(' N')], tag='Q16a8')
tail_write(p, 645.54, [t_('3.7 kN')], x=445.0, tag='Q16a-R1-tail')
tail_write(p, 673.72, [t_('8.6 kN')], x=445.0, tag='Q16a-R2-tail')
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ΣF = ma')], tag='Q16b1')
ink_line(p, R[1], [t_('Mass is weight divided by g and drag is zero at the start.')], tag='Q16b2')
ink_line(p, R[2], [t_('ΣF = '),
                   fr([t_('1.23 × 10'), sup('4'), t_(' N')], [t_('g')]),
                   t_(' × 5.50g')], tag='Q16b3')
ink_line(p, R[3], [t_('ΣF = 6.77 × 10'), sup('4'),
                   t_(' N so this is the driving force.')], tag='Q16b4')
tail_write(p, 263.53, [t_('6.77 × 10'), sup('4'), t_(' N')], x=445.0,
           tag='Q16b-tail')
ink_line(p, R[4], [t_('P = '), fr([t_('W')], [t_('t')]),
                   t_(' and ΔW = FΔs')], tag='Q16c1')
ink_line(p, R[5], [t_('Δs divided by t is v so power is P = Fv.')], tag='Q16c2')
ink_line(p, R[6], [t_('Power is constant and velocity increases as the car accelerates.')],
         tag='Q16c3')
ink_line(p, R[7], [t_('So the force from the engine decreases.')], tag='Q16c4')

# ---- p20-21 / Q17 (12): pulley and nylon rope ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Same force gives the same stress and the same strain.')],
         tag='Q17a1')
ink_line(p, R[1], [t_('Extension is strain times length so a longer rope extends more.')],
         tag='Q17a2')
ink_line(p, R[2], [t_('k = '), fr([t_('F')], [t_('Δx')])], tag='Q17a3')
ink_line(p, R[3], [t_('Greater extension for the same force means smaller stiffness.')],
         tag='Q17a4')
ink_line(p, R[4], [t_('E = '), fr([t_('σ')], [t_('ε')]),
                   t_(' with σ = '), fr([t_('F')], [t_('A')]),
                   t_(' and ε = '), fr([t_('Δx')], [t_('x')])], tag='Q17bi1')
ink_line(p, R[5], [t_('Putting these together gives E = '),
                   fr([t_('Fx')], [t_('AΔx')]), t_('.')], tag='Q17bi2')
ink_line(p, R[6], [t_('ΔF = kΔx so k = '), fr([t_('F')], [t_('Δx')]), t_('.')],
         tag='Q17bi3')
ink_line(p, R[7], [t_('So k = '), fr([t_('EA')], [t_('x')]), t_('.')],
         tag='Q17bi4')
ink_line(p, R[8], [t_('k = '),
                   fr([t_('2.70 × 10'), sup('9'), t_(' × 3.00 × 10'), sup('−4')],
                      [t_('6.00')])], tag='Q17bi5')
ink_line(p, R[9], [t_('k = 1.35 × 10'), sup('5'), t_(' N m'), sup('−1'),
                   t_(' so about 1.4 × 10'), sup('5'), t_(' N m'), sup('−1'),
                   t_('.')], tag='Q17bi6')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The moving pulley is supported by two lengths of rope.')],
         tag='Q17bii1')
ink_line(p, R[1], [t_('So tension in the rope is half the load.')], tag='Q17bii2')
ink_line(p, R[2], [t_('Tension = '), fr([t_('5000 N')], [t_('2')]),
                   t_(' = 2500 N')], tag='Q17bii3')
ink_line(p, R[3], [t_('ΔF = kΔx')], tag='Q17bii4')
ink_line(p, R[4], [t_('Δx = '),
                   fr([t_('2500 N')],
                      [t_('1.35 × 10'), sup('5'), t_(' N m'), sup('−1')])],
         tag='Q17bii5')
ink_line(p, R[5], [t_('Δx = 1.85 × 10'), sup('−2'), t_(' m')], tag='Q17bii6')
tail_write(p, 305.87, [t_('1.85 × 10'), sup('−2'), t_(' m')], x=445.0,
           tag='Q17bii-tail')
ink_line(p, R[6], [t_('ΔE'), sub('el'), t_(' = '), HALF, t_('FΔx')],
         tag='Q17biii1')
ink_line(p, R[7], [t_('ΔE'), sub('el'), t_(' = '), HALF,
                   t_(' × 2500 × 1.85 × 10'), sup('−2')], tag='Q17biii2')
ink_line(p, R[8], [t_('ΔE'), sub('el'), t_(' = 23.1 J')], tag='Q17biii3')
tail_write(p, 488.74, [t_('23.1 J')], x=445.0, tag='Q17biii-tail')
ink_line(p, R[10], [t_('Work done lifting the load is W = FΔs.')], tag='Q17c1')
ink_line(p, R[11], [t_('W = 5000 × 1.50 = 7500 J')], tag='Q17c2')
ink_line(p, R[12], [t_('23.1 J is far smaller than 7500 J.')], tag='Q17c3')
ink_line(p, R[13], [t_('Therefore, stretching has no significant effect on efficiency.')],
         tag='Q17c4')

# ---- p22-24 / Q18 (15): viscosity ----
p = 21
# gradient triangle guides on the printed graph: origin (123.7, 395.4),
# 28.35 pt per unit on both axes. Corner at d2 = 10.0, v = 6.0 sits on
# the printed line and a data point; 7.2 at 12.0 would miss the line.
dash(doc[p], 407.2, 225.3, 407.2, 395.4, width=0.9)
dash(doc[p], 123.7, 225.3, 407.2, 225.3, width=0.9)
note_at(p, 250.37, 216, '(large triangle for gradient)')
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Terminal velocity is the constant maximum velocity through liquid.')],
         tag='Q18a1')
ink_line(p, R[1], [t_('It is reached when the resultant force is zero.')],
         tag='Q18a2')
ink_line(p, R[2], [t_('So drag plus upthrust equals the weight.')], tag='Q18a3')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('r is half of 35 mm so r = 0.0175 m and V = '), fr([t_('4')], [t_('3')]), t_('πr'), sup('3')],
         tag='Q18b1')
ink_line(p, R[1], [t_('V = '), fr([t_('4')], [t_('3')]),
                   t_(' × π × 0.0175'), sup('3'),
                   t_(' = 2.24 × 10'), sup('−5'), t_(' m'), sup('3')],
         tag='Q18b2')
ink_line(p, R[2], [t_('Upthrust is the weight of liquid displaced.')], tag='Q18b3')
ink_line(p, R[3], [t_('U = ρ'), sub('s'), t_('Vg')], tag='Q18b4')
ink_line(p, R[4], [t_('U = 1.43 × 10'), sup('3'), t_(' × 2.24 × 10'),
                   sup('−5'), t_(' × 9.81 = 0.314 N')], tag='Q18b5')
ink_line(p, R[5], [t_('W = ρ'), sub('g'), t_('Vg')], tag='Q18b6')
ink_line(p, R[6], [t_('W = 2.52 × 10'), sup('3'), t_(' × 2.24 × 10'),
                   sup('−5'), t_(' × 9.81 = 0.554 N')], tag='Q18b7')
ink_line(p, R[7], [t_('At terminal velocity the resultant force is zero so D = W − U.')],
         tag='Q18b8')
ink_line(p, R[8], [t_('D = 0.554 − 0.314 = 0.240 N so about 0.2 N.')],
         tag='Q18b9')
ink_line(p, R[9], [t_('Points lie close to a straight line through the origin.')],
         tag='Q18ci1')
ink_line(p, R[10], [t_('So v is proportional to d'), sup('2'), t_('.')],
         tag='Q18ci2')
ink_line(p, R[11], [t_('That is consistent with Stokes’ law being obeyed.')],
         tag='Q18ci3')
ink_line(p, R[12], [t_('Stokes’ law applies when flow is laminar.')], tag='Q18ci4')
ink_line(p, R[13], [t_('Therefore, the flow around the spheres was laminar.')],
         tag='Q18ci5')
p = 23
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('k is the gradient of the graph.')], tag='Q18cii1')
ink_line(p, R[1], [t_('Use a large triangle on the straight line.')],
         tag='Q18cii2')
ink_line(p, R[2], [t_('gradient = '),
                   fr([t_('Δv')], [t_('Δ(d'), sup('2'), t_(')')])],
         tag='Q18cii3')
ink_line(p, R[3], [t_('gradient = '),
                   fr([t_('6.0 × 10'), sup('−3'), t_(' m s'), sup('−1')],
                      [t_('10.0 × 10'), sup('−4'), t_(' m'), sup('2')])],
         tag='Q18cii4')
ink_line(p, R[4], [t_('k = 6.0 m'), sup('−1'), t_(' s'), sup('−1')],
         tag='Q18cii5')
tail_write(p, 281.91, [t_('6.0 m'), sup('−1'), t_(' s'), sup('−1')],
           x=445.0, tag='Q18cii-tail')
ink_line(p, R[6], [t_('k = '),
                   fr([t_('(ρ'), sub('g'), t_(' − ρ'), sub('s'), t_(')g')],
                      [t_('18η')])], tag='Q18ciii1')
ink_line(p, R[7], [t_('η = '),
                   fr([t_('(ρ'), sub('g'), t_(' − ρ'), sub('s'), t_(')g')],
                      [t_('18k')])], tag='Q18ciii2')
ink_line(p, R[8], [t_('η = '),
                   fr([t_('(2.52 − 1.43) × 10'), sup('3'), t_(' × 9.81')],
                      [t_('18 × 6.0')])], tag='Q18ciii3')
ink_line(p, R[9], [t_('η = 99 Pa s')], tag='Q18ciii4')
tail_write(p, 624.31, [t_('99 Pa s')], x=445.0, tag='Q18ciii-tail')


# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature, or stagger a grouped
# mark (Q14(a), where the height value and the comparison conclusion
# complete on the same line).  Either/or routes follow the printed
# route only: Q12(a) energy not suvat, Q12(b) Pythagoras not trig,
# Q14(a) height at 30 m not distance in fall time, Q14(b) kinetic
# energy and work not suvat and F = ma, Q16(c) both P = W/t and
# delta W = F delta s are printed on one line for one tick, Q18(a)
# both resultant zero and drag plus upthrust are printed and the
# tick lands where the second completes the mark, and Q18(c)(i)
# points close to the line not best-fit wording.  Q15 is the starred
# six-marker: six indicative-content points are ticked where each
# completes.  The MS caps the final mark at 4 indicative marks plus
# 2 linkage marks, so these six ticks show the points that secure
# full marks rather than six separate indicative marks.  The safety
# strap line is the MS alternative ending and is not ticked
# separately.  Q18(c)(ii) large triangle is ticked beside the graph
# triangle guides, not on the row that states it.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (6): momentum, conservation, kinetic energy loss
_rt(8, 0, 'Q11a p mv')
_rt(8, 3, 'Q11a momentum value')
_rt(8, 5, 'Q11b equates initial final momentum')
_rt(8, 8, 'Q11b v value')
_rt(8, 9, 'Q11c kinetic energy equation')
_rt(8, 12, 'Q11c kinetic energy loss value')
# Q12 (7): energy route speed, then total time
_rt(9, 0, 'Q12a gpe loss equals ke gain')
_rt(9, 1, 'Q12a ke and grav energy equations')
_rt(9, 4, 'Q12a speed value')
_rt(9, 6, 'Q12b Pythagoras distance value')
_rt(9, 7, 'Q12b s half u v t')
_rt(9, 11, 'Q12b s u t time BC')
_rt(9, 12, 'Q12b total time value')
# Q13 (9): upthrust, mass, sinking, mass out
_rt(11, 1, 'Q13ai density and weight equations')
_rt(11, 3, 'Q13ai upthrust value')
_rt(11, 5, 'Q13aii weight equals upthrust')
_rt(11, 7, 'Q13aii mass value from W mg')
_rt(12, 1, 'Q13bi upthrust less than weight')
_rt(12, 2, 'Q13bi resultant force downwards')
_rt(12, 3, 'Q13bi begins to sink')
_rt(12, 5, 'Q13bii new upthrust value')
_rt(12, 7, 'Q13bii mass out value')
# Q14 (8): projectile height, then work and force
_rt(13, 3, 'Q14a resolves velocity components')
_rt(13, 4, 'Q14a s u t horizontal')
_rt(13, 7, 'Q14a vertical suvat equation')
_rt(13, 9, 'Q14a height value')
tick(13, HARD_ROWS[13][9] + 4.0, 'Q14a comparison conclusion')
_rt(14, 0, 'Q14b kinetic energy equation')
_rt(14, 4, 'Q14b work force distance')
_rt(14, 6, 'Q14b force value')
# Q15 (6): starred explain, indicative points by stage
_rt(16, 0, 'Q15 astronaut accelerates with spacecraft')
_rt(16, 3, 'Q15 seat force compresses seat')
_rt(16, 5, 'Q15 fuel used mass decreases')
_rt(16, 6, 'Q15 acceleration increases')
_rt(16, 7, 'Q15 seat force increases compression')
_rt(16, 10, 'Q15 seat decompresses force zero')
# Q16 (7): moments, resultant force, power
_rt(17, 0, 'Q16a moment F x')
_rt(17, 2, 'Q16a moments balance equation')
_rt(17, 7, 'Q16a R1 and R2 values')
_rt(18, 0, 'Q16b resultant force m a')
_rt(18, 3, 'Q16b resultant force value')
_rt(18, 4, 'Q16c power work references')
_rt(18, 7, 'Q16c force decreases velocity increases')
# Q17 (12): stiffness, derivation, extension, energy, efficiency
_rt(19, 1, 'Q17a longer rope greater extension')
_rt(19, 3, 'Q17a stiffness decreases')
_rt(19, 4, 'Q17bi Young modulus equations')
_rt(19, 6, 'Q17bi F k delta x')
_rt(19, 9, 'Q17bi stiffness value')
_rt(20, 2, 'Q17bii factor two tension value')
_rt(20, 3, 'Q17bii delta F k delta x')
_rt(20, 5, 'Q17bii extension value')
_rt(20, 6, 'Q17biii elastic energy equation')
_rt(20, 8, 'Q17biii elastic energy value')
_rt(20, 10, 'Q17c work F delta s')
_rt(20, 13, 'Q17c comparison conclusion')
# Q18 (15): terminal velocity, drag, Stokes, gradient, viscosity
_rt(21, 0, 'Q18a constant maximum velocity')
_rt(21, 2, 'Q18a drag upthrust equals weight')
_rt(22, 0, 'Q18b sphere volume equation')
_rt(22, 2, 'Q18b upthrust weight displaced')
_rt(22, 5, 'Q18b density weight equations')
_rt(22, 7, 'Q18b D W minus U')
_rt(22, 8, 'Q18b drag value')
_rt(22, 9, 'Q18ci points close line through origin')
_rt(22, 11, 'Q18ci consistent Stokes law')
_rt(22, 13, 'Q18ci flow was laminar')
tick(21, 220.0, 'Q18cii large triangle')
_rt(23, 2, 'Q18cii determines gradient')
_rt(23, 4, 'Q18cii k value')
_rt(23, 6, 'Q18ciii k viscosity equation')
_rt(23, 9, 'Q18ciii viscosity value')

print('margin mark ticks', len(TICKS))
assert len(TICKS) == 70, 'Section B ticks must mark all 70 marks, no MCQ ticks'
assert all(_pg >= 9 for _pg, _y, _tag in TICKS), 'tick on an MCQ page'
_tick_counts = {}
for _pg, _y, _tag in TICKS:
    _q = int(''.join(_c for _c in _tag.split()[0][1:] if _c.isdigit()))
    _tick_counts[_q] = _tick_counts.get(_q, 0) + 1
assert _tick_counts == MARKS, ('tick counts by question', _tick_counts, MARKS)
print('tick counts by question', _tick_counts)

# =====================================================================
# collision gate - no ink span may overlap printed question text
# =====================================================================
_bad_collisions = []
for _pg in doc:
    for _blk in _pg.get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                _n = _sp['font'].lower()
                if 'cav' not in _n and 'wk' not in _n and 'pat' not in _n:
                    continue
                # the font bbox of Patrick/WenKai carries generous internal
                # leading - collide on the VISIBLE ink (0.82 em above the
                # baseline to 0.32 em below it), not on the raw span bbox
                _base = _sp['origin'][1]
                _sz = _sp['size']
                r = fitz.Rect(_sp['bbox'][0], _base - 0.82 * _sz,
                              _sp['bbox'][2], _base + 0.32 * _sz)
                for _pr in PRINTED[_pg.number]:
                    if r.intersects(_pr):
                        _bad_collisions.append((_pg.number + 1, _sp['text'][:40],
                                                tuple(round(v, 1) for v in _pr),
                                                tuple(round(v, 1) for v in r)))
                        break
if _bad_collisions:
    print('COLLISIONS - ink bbox touches printed text bbox (build is invalid)')
    for c in _bad_collisions:
        print('   p%d %r printed=%s ink=%s' % c)
    raise SystemExit('collision gate failed - %d ink spans touch printed text' % len(_bad_collisions))
print('collision gate passed - no ink touches printed text')

# =====================================================================
# banned-character lint on the ink we just wrote
# =====================================================================
_bad = []
for _pg in doc:
    for _blk in _pg.get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                _c = _sp['color']
                _r, _g, _b = (_c >> 16) & 255, (_c >> 8) & 255, _c & 255
                if _b - _r > 40 and _b - _g > 25:
                    for _ch in ('\u2014', ':', '\u2013'):
                        if _ch in _sp['text']:
                            _bad.append((_pg.number + 1, _ch, _sp['text'][:40]))
assert not _bad, 'banned characters in ink %s' % _bad

# =====================================================================
# one-relation-per-line lint on the main ink (house standard, same
# check scripts/audit/check_house_style.py applies to the shipped bytes)
# =====================================================================
_chain_lines = {}
for _pg in doc:
    for _blk in _pg.get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                _c = _sp['color']
                _r, _g, _b = (_c >> 16) & 255, (_c >> 8) & 255, _c & 255
                if _b - _r > 40 and _b - _g > 25 and abs(_sp['size'] - MAIN) < 0.05 \
                        and _sp['text'].strip():
                    _key = (_pg.number, round(_sp['origin'][1], 1))
                    _chain_lines.setdefault(_key, []).append(_sp)
_chained = []
for (_pno, _y), _sps in sorted(_chain_lines.items()):
    _txt = ' '.join(s['text'] for s in sorted(_sps, key=lambda s: s['bbox'][0]))
    _bad_line = chaining_violation(_txt)
    if _bad_line:
        _chained.append((_pno + 1, _bad_line))
assert not _chained, ('one-relation-per-line violation in main ink %s - write the '
                      'relation on its own line, then repeat the subject for the '
                      'substitution' % _chained)
print('chaining lint passed - no formula fused into numbers')

# =====================================================================
# comma rule + fraction audit (user, 2026-12-18)
# =====================================================================
_ink_text = {}
for _pg in doc:
    for _blk in _pg.get_text('dict')['blocks']:
        for _ln in _blk.get('lines', []):
            for _sp in _ln['spans']:
                _c = _sp['color']
                _r, _g, _b = (_c >> 16) & 255, (_c >> 8) & 255, _c & 255
                if _b - _r > 40 and _b - _g > 25:
                    _ink_text.setdefault(_pg.number, []).append(_sp)
_all_ink = ' '.join(sp['text'] for sps in _ink_text.values() for sp in sps)
assert ', so' not in _all_ink, 'comma before so in ink'
assert _all_ink.count(',') <= 4, 'too many commas in ink'
for _ch in ('\u00f7', '\u00bd', '/'):
    assert _ch not in _all_ink, 'inline division glyph %r in ink' % _ch
for _w in ('coincide', 'hence', 'thus', 'furthermore', 'moreover',
           'consequently', 'nevertheless', 'utilise', 'utilize'):
    assert _w not in _all_ink.lower(), 'fancy word %r in ink' % _w
_frac_spans = sum(1 for sps in _ink_text.values() for sp in sps
                  if abs(sp['size'] - FRAC_SIZE) < 0.05)
print('comma audit total commas %d comma-so 0' % _all_ink.count(','))
print('fraction audit %d fraction-size ink spans' % _frac_spans)

# =====================================================================
# save
# =====================================================================
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
import os
print('saved', OUT)
print('size =', os.path.getsize(OUT))
print('pages =', len(doc))
if PROBLEMS:
    print('POSITIONING PROBLEMS - build is invalid')
    for pr in PROBLEMS:
        print('  ', pr)
    raise SystemExit('width/glyph gate failed - %d positioning problems' % len(PROBLEMS))
print('width checks passed - every ink line fits the right boundary')
