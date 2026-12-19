"""WPH11/01 January 2023 (P71864A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson mark scheme
(WPH11_01_MS_2301) with the examiner report (WPH11_01_ER_2301) for
emphasis.  No existing solved paper was copied or consulted for
wording.  Machinery follows the October 2022 generator; geometry
surveyed fresh from this QP.  Official sources fetched by
fetch_sources_wph11_2023jan.py (que 20230111, rms 20230302,
pef 20230302).  Note the examiner report flags MCQ 3 as containing
an error and removes it from its table; the mark scheme key B is
crossed and explained from the mark scheme reasoning.

Rubric: playbook 5.3 incl 5.3.8 pupil-route lessons.  Symbolic
equation before values, substitution behind every derived value,
bridge big jumps, plain linked language, commas near-zero, staged
Q15(c), stacked fractions, one relation per line, signs and tails
exactly as the MS, MCQ notes all explained.

Tick retrofit (Jan 2014 standard, commit 39fa47f, as applied to
Jan 2020 in 04fb38b).  Small blue ticks in the right margin at
x 541.5 to 548.5, clear of the printed border, Section B only and
no MCQ ticks.  One tick where each of the 70 Section B marks
lands, at the line or diagram feature that completes the mark.
Answer wording and layout are unchanged.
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

SRC = '/home/z/my-project/work/sources/wph11-2023-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2023-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2023-jan-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P71864A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'WPH11_01_MS_2301' in _all_ms and 'P71864A' in _all_ms
assert 'Mark Scheme (Results)' in _all_ms and 'January 2023' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 15, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

MARKS = {11: 3, 12: 6, 13: 8, 14: 7, 15: 14, 16: 10, 17: 10, 18: 12}
PARTS = {11: (3,), 12: (4, 2), 13: (2, 1, 2, 3), 14: (1, 2, 4),
         15: (4, 2, 2, 6), 16: (4, 3, 3), 17: (3, 5, 2),
         18: (5, 2, 2, 3)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'A', 3: 'B', 4: 'D', 5: 'C', 6: 'B', 7: 'B',
          8: 'B', 9: 'B', 10: 'B'}
# Q11 guard digits: printed t = 1.564 s reproduces 5.94 m
_t11 = math.sqrt(2 * 12 / 9.81)
assert round(_t11, 3) == 1.564 and round(3.8 * 1.564, 2) == 5.94
assert round(3.8 * _t11, 1) == 5.9
# Q12
_eta = 1.1e-2 / (6 * math.pi * 0.50e-2 * 5.4e-4)
assert round(_eta) == 216 and round(_eta / 100, 1) == 2.2
# Q13 geometry and moment
assert round(0.90 / 2, 2) == 0.45 and round(0.90 - 0.50, 2) == 0.40
assert round(0.45 - 0.40, 2) == 0.05
assert round(415 * 0.05 / 0.40, 1) == 51.9 and round(415 * 0.05 / 0.40) == 52
# stone diagram: left edge 238.09, right edge 336.67, CoG x 287.38
assert abs((238.09 + 336.67) / 2 - 287.38) < 0.01
_step_x = 238.09 + (0.40 / 0.90) * (336.67 - 238.09)
assert round(_step_x, 1) == 281.9 and 238.09 < _step_x < 287.38
# Q14 graph line endpoints read from the live QP drawings; the guide
# point at strain 2.0e-3 sits on that line at stress 4.2e8 Pa
_gx = 206.97 + 2.0 * 113.5
_gy = 712.32 - (_gx - 206.97) * (712.32 - 459.10) / (447.04 - 206.97)
assert round(_gx, 1) == 434.0 and round(_gy, 1) == 472.9
assert round((712.32 - _gy) / 56.7, 1) == 4.2
assert round(4.2e8 / 2.0e-3 / 1e11, 1) == 2.1
_sig = 9.5e5 / 4.8e-3
assert round(_sig / 1e8, 3) == 1.979
_eps = 1.979e8 / 2.10e11
assert round(_eps / 1e-4, 2) == 9.42
_dx = 9.42e-4 * 0.84
assert round(_dx / 1e-4, 2) == 7.91 and round(_dx * 1000, 2) == 0.79
assert 0.79 > 0.60
# Q15 guard digits reproduce the printed sum and tail
assert round(58 * 9.81, 2) == 568.98 and round(58 * 14.2, 1) == 823.6
assert round(823.6 + 569.0, 1) == 1392.6
assert round(58 * (14.2 + 9.81) / 1000, 2) == 1.39
_T15 = 68 / math.sin(math.radians(14))
assert round(_T15) == 281 and round(281 / 4.6e-2 / 1000, 2) == 6.11
assert round(_T15 / 4.6e-2 / 1000, 1) == 6.1
# Q16 exact momenta; sign gives direction, tail magnitude is MS 0.04
assert 1350 * 0.82 == 1107.0 and 2100 * 0.58 == 1218.0
assert 1107 - 1218 == -111 and round(-111 / 2950, 4) == -0.0376
assert round(111 / 2950, 2) == 0.04
assert round(0.58 / 5.0, 3) == 0.116 and round(2950 * 0.116, 1) == 342.2
assert round(2950 * 0.116 / 100, 1) == 3.4
# Q17 guard digits: useful output printed as 2.78 J reproduces 1.89 m
assert round(58 * 1.2, 1) == 69.6 and round(0.040 * 69.6, 2) == 2.78
assert round(2.78 / (0.15 * 9.81), 2) == 1.89 and 1.9 < 2.7
assert 2 ** 2 == 4
# Q18 guard digits: D printed as 181.7 N reproduces v = 9.1 m s-1
_m18 = 1.03e3 * 1.60e-2
assert round(_m18, 2) == 16.48 and round(_m18 * 9.81, 1) == 161.7
assert round(35 * 9.81, 2) == 343.35
assert round(343.4 - 161.7, 1) == 181.7
assert round(math.sqrt(181.7 / 2.2), 1) == 9.1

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
        if r.x0 < RIGHT and r.x1 > x - 2 and r.y0 < want_y + size and r.y1 > y - asc - 1.0:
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
HARD_ROWS = {
    8: [432.24, 460.41, 488.59, 516.77, 544.94, 573.12, 601.29],
    9: [247.15, 275.32, 303.5, 331.67, 359.85, 388.03, 416.2,
        444.38, 472.55,
        638.62, 666.79, 694.97, 723.14],
    11: [371.85, 400.02, 428.2, 456.37, 484.55,
         550.69, 578.87],
    12: [591.93, 620.1, 648.28, 676.46, 704.63],
    13: [264.0, 292.17, 320.35, 348.52],
    14: [115.29, 143.46, 171.64, 199.82,
         343.91, 372.09, 400.27, 428.44, 456.62, 484.79,
         512.97, 541.15],
    15: [380.62, 408.8, 436.97, 465.15, 493.32, 521.5, 549.68],
    16: [384.76, 412.93, 441.11, 469.29,
         559.41, 587.58, 615.76],
    17: [202.81, 230.99, 259.16, 287.34, 315.52, 343.69, 371.87,
         400.04, 428.22, 456.4, 484.57, 512.75],
    19: [602.29, 630.46, 658.64, 686.81, 714.99, 743.17],
    20: [188.81, 216.99, 245.16, 273.34, 301.52, 329.69,
         457.78, 485.96, 514.14, 542.31],
    21: [431.82, 460.0, 488.18, 516.35, 544.53, 572.7],
    22: [226.79, 254.97, 283.14, 311.32, 339.49, 367.67, 395.85,
         424.02, 452.2, 480.37,
         584.48, 612.65, 640.83, 669.01],
    23: [212.79, 240.97, 269.14, 297.32, 325.49, 353.67, 381.85,
         410.02, 438.2, 466.37,
         637.26, 665.43, 693.61, 721.79],
    24: [126.86, 155.03, 183.21, 211.38,
         543.58, 571.76, 599.93, 628.11, 656.28, 684.46],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {8: [629.45], 9: [751.31], 12: [732.79], 15: [577.83],
              16: [643.93], 19: [771.33], 20: [570.48], 23: [749.95]}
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
    # page, x0, tops, answer idx, note x, note y, note text (fresh from MS/ER)
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 2, 220, 190,
     'Power is scalar because it has no direction. '
     'Displacement and weight and moment of a force '
     'have direction so C is correct.'),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 0, 70, 475,
     'Gravitational field strength is weight divided by mass. '
     'It is not acceleration per unit mass and it is not '
     'gravitational potential energy per unit mass so A is correct.'),
    (2, 65.1, [350.5, 386.5, 422.5, 458.5], 1, 265, 380,
     'Elastic energy stored is half F multiplied by Δx. '
     'As the spring returns the object gains kinetic energy '
     'and gravitational potential energy so B is correct.'),
    (3, 60.6, [146.5, 170.5, 194.5, 218.5], 3, 415, 142,
     'Free fall needs air resistance and upthrust '
     'both negligible. Laminar flow still gives '
     'drag so D is correct.'),
    (3, 60.6, [506.5, 542.5, 566.5, 590.5], 2, 265, 525,
     'Distance is average speed multiplied by time. Average '
     'speed is half of 35 plus 50 so C is correct. Using g '
     'is wrong because the acceleration is not g.'),
    (4, 65.1, [662.5, 686.5, 710.5, 734.5], 1, 185, 675,
     'Place P and W − U nose to tail to add the vectors. '
     'Resultant F runs from the start of P to the tip of '
     'W − U so B is correct.'),
    (5, 60.6, [554.5, 578.5, 602.5, 626.5], 1, 185, 570,
     'Acceleration is downwards and constant while the ball '
     'is in the air. The displacement graph gradient falls '
     'steadily so B is correct and A has the wrong sign.'),
    (6, 65.1, [146.5, 182.5, 218.5, 254.5], 1, 235, 165,
     'Work done is mass multiplied by g multiplied by height. '
     'Time is work divided by power in watts so B is correct. '
     'A misses g and D misses the factor of 1000.'),
    (6, 65.1, [410.5, 434.5, 458.5, 482.5], 1, 70, 540,
     'Diameter gives the area for stress and original length '
     'gives strain. Radius is not measured directly and the '
     'mass of the wire is not needed so B is correct.'),
    (7, 60.6, [110.5, 134.5, 158.5, 182.5], 1, 70, 285,
     'Third law pair forces are the same type and equal and '
     'opposite. They act on different bodies so B is correct '
     'and A puts both forces on the same body.'),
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

# ---- p9 / Q11 (3): stone from cliff ----
p = 8
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Vertically the stone starts from rest and accelerates at g.')],
         tag='Q11a')
ink_line(p, R[1], [t_('s = u t + '), HALF, t_(' a t'), sup('2'),
                   t_(' with u = 0 and a = g')], tag='Q11b')
ink_line(p, R[2], [t_('12 m = '), HALF,
                   t_(' × 9.81 m s'), sup('−2'), t_(' × t'), sup('2')],
         tag='Q11c')
ink_line(p, R[3], [t_('t = '),
                   rt([fr([t_('2 × 12 m')], [t_('9.81 m s'), sup('−2')])]),
                   t_(' = 1.564 s')], tag='Q11d')
ink_line(p, R[4], [t_('Horizontally there is no acceleration so speed stays 3.8 m s'),
                   sup('−1'), t_('.')], tag='Q11e')
ink_line(p, R[5], [t_('Horizontal distance = 3.8 m s'), sup('−1'),
                   t_(' × 1.564 s = 5.94 m')], tag='Q11f')
tail_write(p, 629.45, [t_('5.9 m')], tag='Q11')

# ---- p10 / Q12 (6): falling ball viscosity ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Use the balance to measure the mass m of the ball.')],
         tag='Q12a1')
ink_line(p, R[1], [t_('Weight of ball W = m g')], tag='Q12a2')
ink_line(p, R[2], [t_('Use the calliper to measure the diameter d of the ball.')],
         tag='Q12a3')
ink_line(p, R[3], [t_('Radius r = '), fr([t_('d')], [t_('2')]),
                   t_(' and volume V = '), fr([t_('4')], [t_('3')]),
                   t_(' π r'), sup('3')], tag='Q12a4')
ink_line(p, R[4], [t_('Upthrust U equals the weight of liquid displaced.')],
         tag='Q12a5')
ink_line(p, R[5], [t_('Mass of liquid displaced = ρ V where ρ is liquid density.')],
         tag='Q12a6')
ink_line(p, R[6], [t_('So U = ρ V g')], tag='Q12a7')
ink_line(p, R[7], [t_('At terminal velocity drag force = W − U.')],
         tag='Q12a8')
ink_line(p, R[9], [t_('F = 6 π η r v')], tag='Q12b1')
ink_line(p, R[10], [t_('η = '), fr([t_('F')], [t_('6 π r v')])], tag='Q12b2')
ink_line(p, R[11], [t_('η = '),
                    fr([t_('1.1 × 10'), sup('−2'), t_(' N')],
                       [t_('6 π × 0.50 × 10'), sup('−2'), t_(' m × 5.4 × 10'),
                        sup('−4'), t_(' m s'), sup('−1')])], tag='Q12b3')
ink_line(p, R[12], [t_('η = 216 Pa s = 2.2 × 10'), sup('2'), t_(' Pa s')],
         tag='Q12b4')
tail_write(p, 751.31, [t_('2.2 × 10'), sup('2'), t_(' Pa s')], tag='Q12b')

# ---- p12-13 / Q13 (8): builder and stone ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('In equilibrium the resultant force is zero in any direction.')],
         tag='Q13ai1')
ink_line(p, R[2], [t_('The resultant moment is also zero about any point.')],
         tag='Q13ai2')
ink_line(p, R[5], [t_('Centre of gravity is the point through which the weight')],
         tag='Q13aii1')
ink_line(p, R[6], [t_('of the object may be taken to act.')], tag='Q13aii2')
p = 12
R = HARD_ROWS[p]
# (b)(i) arrows on the printed stone: weight down from the centre of
# gravity dot (287.38, 191.70); force from step up at the step edge
# x = 281.9, just left of the centre of gravity, between P and it.
arrow(doc[p], 287.38, 193.0, 287.38, 238.0)
note_at(p, 293, 232, 'weight')
arrow(doc[p], 281.9, 238.0, 281.9, 201.5)
note_at(p, 148, 232, 'force from step')
ink_line(p, R[0], [t_('Distance of centre of gravity from left end = '),
                   fr([t_('0.90 m')], [t_('2')]), t_(' = 0.45 m')],
         tag='Q13bii1')
ink_line(p, R[1], [t_('Step edge is 0.90 m − 0.50 m = 0.40 m from left end.')],
         tag='Q13bii2')
ink_line(p, R[2], [t_('So weight acts 0.45 m − 0.40 m = 0.05 m beyond the edge.')],
         tag='Q13bii3')
ink_line(p, R[3], [t_('Moment = force × distance and moments about the edge balance.')],
         tag='Q13bii4')
ink_line(p, R[4], [t_('P × 0.40 m = 415 N × 0.05 m so P = '),
                   fr([t_('415 N × 0.05 m')], [t_('0.40 m')]),
                   t_(' = 51.9 N')], tag='Q13bii5')
tail_write(p, 732.79, [t_('52 N')], tag='Q13bii')

# ---- p14-15 / Q14 (7): machine part ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The material returns to its original shape and size')],
         tag='Q14a1')
ink_line(p, R[1], [t_('when the compressive force is removed.')], tag='Q14a2')
# gradient guides exactly to the printed line at strain 2.0 x 10-3,
# stress 4.2 x 10^8 Pa; origin is the other point on the line
_gp = doc[p]
dash(_gp, 206.97, 472.9, 434.0, 472.9)
dash(_gp, 434.0, 472.9, 434.0, 712.32)
ink_at(p, 238, 466, [t_('Δσ = 4.2 × 10'), sup('8'), t_(' Pa')], size=NOTE, tag='Q14graph1')
ink_at(p, 440, 700, [t_('Δε = 2.0 × 10'), sup('−3')], size=NOTE, tag='Q14graph2')
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('E is the graph gradient so E = '), fr([t_('Δσ')], [t_('Δε')])],
         tag='Q14bi1')
ink_line(p, R[1], [t_('From more than half the line Δσ = 4.2 × 10'), sup('8'),
                   t_(' Pa and Δε = 2.0 × 10'), sup('−3')], tag='Q14bi2')
ink_line(p, R[2], [t_('E = '),
                   fr([t_('4.2 × 10'), sup('8'), t_(' Pa')],
                      [t_('2.0 × 10'), sup('−3')]),
                   t_(' = 2.1 × 10'), sup('11'), t_(' Pa')], tag='Q14bi3')
ink_line(p, R[3], [t_('This is about 2 × 10'), sup('11'), t_(' Pa as required.')],
         tag='Q14bi4')
ink_line(p, R[4], [t_('σ = '), fr([t_('F')], [t_('A')])], tag='Q14bii1')
ink_line(p, R[5], [t_('σ = '),
                   fr([t_('9.5 × 10'), sup('5'), t_(' N')],
                      [t_('4.8 × 10'), sup('−3'), t_(' m'), sup('2')]),
                   t_(' = 1.979 × 10'), sup('8'), t_(' Pa')], tag='Q14bii2')
ink_line(p, R[6], [t_('E = '), fr([t_('σ')], [t_('ε')]),
                   t_(' so ε = '), fr([t_('σ')], [t_('E')])], tag='Q14bii3')
ink_line(p, R[7], [t_('ε = '),
                   fr([t_('1.979 × 10'), sup('8'), t_(' Pa')],
                      [t_('2.10 × 10'), sup('11'), t_(' Pa')]),
                   t_(' = 9.42 × 10'), sup('−4')], tag='Q14bii4')
ink_line(p, R[8], [t_('ε = '), fr([t_('Δx')], [t_('x')]),
                   t_(' so Δx = ε x')], tag='Q14bii5')
ink_line(p, R[9], [t_('Δx = 9.42 × 10'), sup('−4'),
                    t_(' × 0.84 m = 7.91 × 10'), sup('−4'),
                    t_(' m = 0.79 mm')], tag='Q14bii6')
ink_line(p, R[10], [t_('0.79 mm is greater than 0.60 mm so the metal is not suitable.')],
         tag='Q14bii7')

# ---- p16-18 / Q15 (14): trampoline, staged six-marker in (c) ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Let P be the upward push from the trampoline and W the weight.')],
         tag='Q15a1')
ink_line(p, R[1], [t_('Resultant force ΣF = P − W')], tag='Q15a2')
ink_line(p, R[2], [t_('ΣF = m a and W = m g')], tag='Q15a3')
ink_line(p, R[3], [t_('W = 58 kg × 9.81 N kg'), sup('−1'), t_(' = 569.0 N')],
         tag='Q15a4')
ink_line(p, R[4], [t_('ΣF = 58 kg × 14.2 m s'), sup('−2'), t_(' = 823.6 N')],
         tag='Q15a5')
ink_line(p, R[5], [t_('So P = ΣF + W')], tag='Q15a6')
ink_line(p, R[6], [t_('P = 823.6 N + 569.0 N = 1392.6 N = 1.39 × 10'), sup('3'),
                   t_(' N')], tag='Q15a7')
tail_write(p, 577.83, [t_('1.4 × 10'), sup('3'), t_(' N')], tag='Q15a')
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Vertical component of tension = T sin 14°')], tag='Q15bi1')
ink_line(p, R[1], [t_('68 N = T sin 14°')], tag='Q15bi2')
ink_line(p, R[2], [t_('T = '), fr([t_('68 N')], [t_('sin 14°')]),
                   t_(' = 281 N')], tag='Q15bi3')
ink_line(p, R[3], [t_('281 N is about 300 N as required.')], tag='Q15bi4')
ink_line(p, R[4], [t_('F = k Δx so k = '), fr([t_('F')], [t_('Δx')])],
         tag='Q15bii1')
ink_line(p, R[5], [t_('k = '),
                   fr([t_('281 N')], [t_('4.6 × 10'), sup('−2'), t_(' m')])],
         tag='Q15bii2')
ink_line(p, R[6], [t_('k = 6.11 × 10'), sup('3'), t_(' N m'), sup('−1')],
         tag='Q15bii3')
tail_write(p, 643.93, [t_('6.1 × 10'), sup('3'), t_(' N m'), sup('−1')],
           tag='Q15bii')
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Weight acts downwards on the gymnast and the normal')],
         tag='Q15c1')
ink_line(p, R[1], [t_('contact force from the trampoline acts upwards.')],
         tag='Q15c2')
ink_line(p, R[2], [t_('Resultant force is the difference between the two forces.')],
         tag='Q15c3')
ink_line(p, R[4], [t_('As she moves down the normal contact force increases')],
         tag='Q15c4')
ink_line(p, R[5], [t_('and it is maximum at the bottom of the bounce.')],
         tag='Q15c5')
ink_line(p, R[6], [t_('When it is greater than the weight the resultant force')],
         tag='Q15c6')
ink_line(p, R[7], [t_('and acceleration act upwards.')], tag='Q15c7')
ink_line(p, R[9], [t_('As she moves up the normal contact force decreases.')],
         tag='Q15c8')
ink_line(p, R[10], [t_('When it is less than the weight acceleration acts downwards.')],
         tag='Q15c9')
ink_line(p, R[11], [t_('Normal contact force falls to zero as she loses contact.')],
         tag='Q15c10')

# ---- p20-21 / Q16 (10): spaceship ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Take movement to the right as positive.')], tag='Q16a1')
ink_line(p, R[1], [t_('Momentum p = m v in kg m s'), sup('−1'),
                   t_(' and total momentum is conserved.')],
         tag='Q16a2')
ink_line(p, R[2], [t_('Total momentum before separation is zero.')], tag='Q16a3')
ink_line(p, R[3], [t_('0 = −1350 × 0.82 + 2950 v + 2100 × 0.58')], tag='Q16a4')
ink_line(p, R[4], [t_('0 = −1107 + 2950 v + 1218')], tag='Q16a5')
ink_line(p, R[5], [t_('2950 v = 1107 − 1218 = −111 so v = '),
                   fr([t_('−111')], [t_('2950')]),
                   t_(' = −0.0376 m s'), sup('−1')], tag='Q16a6')
tail_write(p, 771.33, [t_('0.04 m s'), sup('−1')], x=250.0, tag='Q16a-mag')
tail_write(p, 771.33, [t_('towards O')], x=452.0, tag='Q16a-dir')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The rocket motor exerts a force on the hot gases.')],
         tag='Q16bi1')
ink_line(p, R[1], [t_('By Newton’s third law the gases exert an equal and opposite')],
         tag='Q16bi2')
ink_line(p, R[2], [t_('force on the rocket motor and descent module.')],
         tag='Q16bi3')
ink_line(p, R[3], [t_('This is the resultant force on the descent module so it')],
         tag='Q16bi4')
ink_line(p, R[4], [t_('accelerates by Newton’s second law and its velocity changes.')],
         tag='Q16bi5')
ink_line(p, R[6], [t_('Δv = a t so a = '), fr([t_('Δv')], [t_('t')])],
         tag='Q16bii1')
ink_line(p, R[7], [t_('a = '),
                   fr([t_('0.58 m s'), sup('−1')], [t_('5.0 s')]),
                   t_(' = 0.116 m s'), sup('−2')], tag='Q16bii2')
ink_line(p, R[8], [t_('ΣF = m a for the module and the force on the gas is equal in size.')],
         tag='Q16bii3')
ink_line(p, R[9], [t_('ΣF = 2950 kg × 0.116 m s'), sup('−2'),
                   t_(' = 342.2 N')], tag='Q16bii4')
tail_write(p, 570.48, [t_('3.4 × 10'), sup('2'), t_(' N')], tag='Q16bii')

# ---- p22-23 / Q17 (10): High Striker ----
p = 21
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The person exerts a force on the hammer head as it moves')],
         tag='Q17a1')
ink_line(p, R[1], [t_('down so the hammer head is not in free fall.')],
         tag='Q17a2')
ink_line(p, R[2], [t_('The person does work on the hammer head and this work')],
         tag='Q17a3')
ink_line(p, R[3], [t_('transfers additional energy to kinetic energy.')],
         tag='Q17a4')
ink_line(p, R[4], [t_('So the kinetic energy gain is greater than the loss in')],
         tag='Q17a5')
ink_line(p, R[5], [t_('gravitational potential energy.')], tag='Q17a6')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ΔW = F Δs')], tag='Q17b1')
ink_line(p, R[1], [t_('ΔW = 58 N × 1.2 m = 69.6 J')], tag='Q17b2')
ink_line(p, R[2], [t_('Efficiency = '),
                   fr([t_('useful energy output')], [t_('total energy input')])],
         tag='Q17b3')
ink_line(p, R[3], [t_('Useful energy output = 0.040 × 69.6 J = 2.78 J')],
         tag='Q17b4')
ink_line(p, R[4], [t_('ΔE'), sub('grav'), t_(' = m g Δh')], tag='Q17b5')
ink_line(p, R[5], [t_('2.78 J = 0.15 kg × 9.81 N kg'), sup('−1'), t_(' × Δh')],
         tag='Q17b6')
ink_line(p, R[6], [t_('Δh = '),
                   fr([t_('2.78 J')],
                      [t_('0.15 kg × 9.81 N kg'), sup('−1')]),
                   t_(' = 1.89 m')], tag='Q17b7')
ink_line(p, R[7], [t_('1.9 m is less than 2.7 m so the cylinder will not hit the bell.')],
         tag='Q17b8')
ink_line(p, R[10], [t_('E'), sub('k'), t_(' = '), HALF, t_(' m v'), sup('2'),
                    t_(' so kinetic energy is proportional to v'), sup('2')],
         tag='Q17c1')
ink_line(p, R[11], [t_('Doubling v multiplies kinetic energy by 2'), sup('2'),
                    t_(' = 4.')], tag='Q17c2')
ink_line(p, R[12], [t_('Useful energy and gravitational potential energy gain also')],
         tag='Q17c3')
ink_line(p, R[13], [t_('multiply by four so the height gained does not double.')],
         tag='Q17c4')

# ---- p24-25 / Q18 (12): lift bag ----
p = 23
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ρ = '), fr([t_('m')], [t_('V')]),
                   t_(' so m = ρ V for the seawater displaced')], tag='Q18ai1')
ink_line(p, R[1], [t_('m = 1.03 × 10'), sup('3'), t_(' kg m'), sup('−3'),
                   t_(' × 1.60 × 10'), sup('−2'), t_(' m'), sup('3'),
                   t_(' = 16.48 kg')], tag='Q18ai2')
ink_line(p, R[2], [t_('Upthrust U equals the weight of seawater displaced.')],
         tag='Q18ai3')
ink_line(p, R[3], [t_('U = m g')], tag='Q18ai4')
ink_line(p, R[4], [t_('U = 16.48 kg × 9.81 N kg'), sup('−1'), t_(' = 161.7 N')],
         tag='Q18ai5')
ink_line(p, R[5], [t_('Weight of object W = m g')], tag='Q18ai6')
ink_line(p, R[6], [t_('W = 35 kg × 9.81 N kg'), sup('−1'), t_(' = 343.4 N')],
         tag='Q18ai7')
ink_line(p, R[7], [t_('At terminal velocity drag D and upthrust balance weight.')],
         tag='Q18ai8')
ink_line(p, R[8], [t_('D = W − U')], tag='Q18ai9')
ink_line(p, R[9], [t_('D = 343.4 N − 161.7 N = 181.7 N which is about 200 N')],
         tag='Q18ai10')
ink_line(p, R[10], [t_('D = k v'), sup('2')], tag='Q18aii1')
ink_line(p, R[11], [t_('181.7 N = 2.2 N s'), sup('2'), t_(' m'), sup('−2'),
                    t_(' × v'), sup('2')], tag='Q18aii2')
ink_line(p, R[12], [t_('v = '),
                    rt([fr([t_('181.7 N')],
                          [t_('2.2 N s'), sup('2'), t_(' m'), sup('−2')])]),
                    t_(' = 9.1 m s'), sup('−1')], tag='Q18aii3')
tail_write(p, 749.95, [t_('9.1 m s'), sup('−1')], tag='Q18aii')
p = 24
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Stokes’ law is for a spherical object but this object')],
         tag='Q18aiii1')
ink_line(p, R[1], [t_('might not be spherical.')], tag='Q18aiii2')
ink_line(p, R[2], [t_('Stokes’ law needs laminar flow but the flow around the')],
         tag='Q18aiii3')
ink_line(p, R[3], [t_('object might not be laminar.')], tag='Q18aiii4')
ink_line(p, R[4], [t_('The lift bag and object move up so drag acts downwards.')],
         tag='Q18b1')
ink_line(p, R[5], [t_('Drag force increases as the velocity increases.')],
         tag='Q18b2')
ink_line(p, R[6], [t_('Weight acts downwards and upthrust acts upwards.')],
         tag='Q18b3')
ink_line(p, R[7], [t_('Drag plus weight grows until it equals the upthrust.')],
         tag='Q18b4')
ink_line(p, R[8], [t_('Resultant force is then zero so acceleration is zero.')],
         tag='Q18b5')
ink_line(p, R[9], [t_('Velocity then stays at its maximum value.')],
         tag='Q18b6')

# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature or a printed tail.
# Grouped marks are ticked once where the group completes: Q12(a)
# mass with weight and diameter with volume, Q14(b)(ii) use of
# E = sigma/epsilon and epsilon = dx/x together, Q16(a) direction
# dependent on the speed.  Use marks are ticked at the substitution
# that demonstrates the use where formula and substitution are on
# separate rows.  Q15(c) six indicative-content points are ticked
# where each first completes, as in the Jan 2020 precedent.  The MS
# caps that final mark at 4 indicative marks plus 2 linkage marks,
# so these six ticks show the points that secure full marks rather
# than six separate indicative marks; later repeats of a point in
# the downward and upward stages are not ticked again.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (3): vertical suvat, horizontal motion, distance
_rt(8, 2, 'Q11 vertical suvat substitution u zero a g')
_rt(8, 4, 'Q11 horizontal no acceleration')
_rt(8, 5, 'Q11 distance value')
# Q12 (6): mass and weight, diameter and volume, upthrust, Stokes
_rt(9, 1, 'Q12a mass multiplied by g for weight')
_rt(9, 3, 'Q12a diameter to volume')
_rt(9, 4, 'Q12a upthrust weight of liquid displaced')
_rt(9, 6, 'Q12a weight of liquid displaced calculated')
_rt(9, 11, 'Q12b use Stokes law substitution')
_rt(9, 12, 'Q12b viscosity value')
# Q13 (8): equilibrium, centre of gravity, arrows, moments
_rt(11, 0, 'Q13ai resultant force zero')
_rt(11, 2, 'Q13ai resultant moment zero')
_rt(11, 6, 'Q13aii centre of gravity definition')
tick(12, 210, 'Q13bi weight arrow down at centre of gravity')
tick(12, 228, 'Q13bi force from step arrow up')
_rt(12, 3, 'Q13bii moment force times distance')
_rt(12, 4, 'Q13bii principle of moments')
row_tick(12, 732.79, 'Q13bii force P value')
# Q14 (7): elastic recovery, gradient, stress and strain route
_rt(13, 1, 'Q14a returns to original shape and size')
_rt(14, 1, 'Q14bi gradient from more than half the line')
_rt(14, 2, 'Q14bi Young modulus value')
_rt(14, 5, 'Q14bii use stress equals force over area')
_rt(14, 8, 'Q14bii use Young modulus and strain grouped')
_rt(14, 9, 'Q14bii compression value')
_rt(14, 10, 'Q14bii comparison and conclusion not suitable')
# Q15 (14): trampoline push, tension, spring constant, six-marker
_rt(15, 1, 'Q15a resultant force push minus weight')
_rt(15, 3, 'Q15a use weight equals m g')
_rt(15, 4, 'Q15a use resultant force equals m a')
_rt(15, 6, 'Q15a push value')
_rt(16, 1, 'Q15bi tension vertical component')
_rt(16, 2, 'Q15bi tension value')
_rt(16, 5, 'Q15bii use force equals k dx substitution')
_rt(16, 6, 'Q15bii spring constant value')
_rt(17, 0, 'Q15c IC1 weight acts downwards')
_rt(17, 1, 'Q15c IC2 normal contact force acts upwards')
_rt(17, 2, 'Q15c IC3 resultant force is difference')
_rt(17, 4, 'Q15c IC4 normal contact force increases downwards')
_rt(17, 5, 'Q15c IC5 normal contact force maximum at bottom')
_rt(17, 7, 'Q15c IC6 acceleration upwards when force exceeds weight')
# Q16 (10): momentum and direction, third and second laws, force
_rt(19, 1, 'Q16a use momentum equals m v')
_rt(19, 3, 'Q16a momentum conservation equation')
_rt(19, 5, 'Q16a speed value')
row_tick(19, 771.33, 'Q16a direction towards O')
_rt(20, 1, 'Q16bi equal and opposite third law')
_rt(20, 2, 'Q16bi gases exert force on motor')
_rt(20, 4, 'Q16bi resultant force accelerates second law')
_rt(20, 7, 'Q16bii acceleration from change in velocity')
_rt(20, 8, 'Q16bii use resultant force equals m a')
_rt(20, 9, 'Q16bii force value')
# Q17 (10): work and energy gain, efficiency route, doubling speed
_rt(21, 1, 'Q17a hammer head not in free fall')
_rt(21, 2, 'Q17a work done on hammer head')
_rt(21, 3, 'Q17a additional energy to kinetic energy')
_rt(22, 1, 'Q17b use work equals force times distance')
_rt(22, 3, 'Q17b efficiency useful energy output')
_rt(22, 5, 'Q17b use gravitational energy m g dh')
_rt(22, 6, 'Q17b height value')
_rt(22, 7, 'Q17b conclusion will not hit bell')
_rt(22, 11, 'Q17c kinetic energy multiplies by four')
_rt(22, 13, 'Q17c height gained does not double')
# Q18 (12): upthrust and drag, terminal speed, Stokes limits, maximum
_rt(23, 1, 'Q18ai use density mass volume')
_rt(23, 2, 'Q18ai upthrust weight of seawater displaced')
_rt(23, 6, 'Q18ai use weight equals m g')
_rt(23, 8, 'Q18ai drag equals weight minus upthrust')
_rt(23, 9, 'Q18ai drag value about 200 N')
_rt(23, 11, 'Q18aii use drag equals k v squared substitution')
_rt(23, 12, 'Q18aii terminal speed value')
_rt(24, 1, 'Q18aiii object might not be spherical')
_rt(24, 3, 'Q18aiii flow might not be laminar')
_rt(24, 5, 'Q18b drag increases as velocity increases')
_rt(24, 7, 'Q18b drag plus weight equals upthrust')
_rt(24, 8, 'Q18b resultant force zero acceleration zero')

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
