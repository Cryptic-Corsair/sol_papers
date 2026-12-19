"""WPH01/01 January 2014 IAL (P43112A) - solved paper generator, LINKED.

Answers written FRESH from the official mark scheme (January 2014,
publications code IA037830) with the official Pearson examiner report
(WPH01_01_pef_20140306, IA037828) for emphasis.  No existing solved
paper was copied or consulted for wording.  QP and MS came from the
user-directed PMT URLs and were cleaned by
fetch_sources_wph01_2014jan.py (single shared 86-byte (PMT)Tj form
zeroed, word diff drops only the 27 PMT tokens, pixel diff confined to
the top right corner on every page).  Geometry surveyed fresh from
this QP by survey_wph01_2014jan.py.  Printed blank pages 11, 19 and
25 are absent from the PMT booklet, so the solved paper keeps the
source page count of 27.

Rubric: playbook 5.3 incl 5.3.8 pupil route and 5.3.9 examiner
evidence.  Annotation audit: 15(a) not normal and no extra forces,
arrows from the dot; 16(a)(ii) 3 correct for 2 marks; 17(a)(ii)
starts and ends at 0, max 0.2 m, dip; 17(b) first mark plus max 2
others; 18(b) magnitude and direction both needed; 18(d) all 4 for
2 marks.  Exact-question anchors, command words, discriminating
qualifiers, graph method, final lines, symbolic equation before
values, substitution behind every derived value, bridging, plain
linked language, commas near-zero, stacked fractions, signs and
tails exactly as the MS, MCQ notes all explained.

EXPERIMENT this paper only: small margin mark ticks in the right
margin (x 541.5 to 548.5, clear of the printed border) where each
of the 70 Section B marks lands, no ticks for MCQs, plus three trap flags in white space below
Q11, Q14 and Q16.  User verdict before either becomes standard.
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

SRC = '/home/z/my-project/work/sources/wph01-2014-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2014-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph01-2014-jan-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P43112A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Physics on the Go' in _all_qp
assert 'Wednesday 15 January 2014' in _all_qp
assert 'Mark Scheme (Results)' in _all_ms and 'January 2014' in _all_ms
assert 'IA037830' in _all_ms and 'WPH01/01' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 27 and len(ms_doc) == 16, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon',
             'dynamicpapers', 'physicsandmath'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok
for _tok in ('xtreme', 'pmt', 'downloaded', 'shawon',
             'dynamicpapers', 'physicsandmath'):
    assert _tok not in _all_ms.lower(), 'stamp token %r in MS' % _tok

MARKS = {11: 3, 12: 4, 13: 8, 14: 8, 15: 9, 16: 11, 17: 10, 18: 17}
PARTS = {11: (3,), 12: (4,), 13: (4, 3, 1), 14: (1, 2, 3, 2),
         15: (2, 3, 2, 2), 16: (4, 2, 3, 2), 17: (2, 4, 1, 3),
         18: (2, 3, 2, 2, 3, 3, 2)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'D', 3: 'C', 4: 'B', 5: 'B', 6: 'C', 7: 'B',
          8: 'C', 9: 'D', 10: 'C'}

# every printed number asserted with its printed rounding
# MCQ checks
assert round(15 * 9.81 * 25 / 60) == 61 and 15 * 25 / 60 == 6.25
assert round(3.0 / 6.0, 2) == 0.50
assert round(0.5 * 7 * 4.2, 1) == 14.7 and round(0.5 * 7 * 4.2) == 15
# Q11 force, distance, work (MS 350/480 N, 864/636 m, 3.04e5 J)
assert round(85 * 9.81 * math.sin(math.radians(25))) == 352
assert round(85 * 9.81 * math.sin(math.radians(35))) == 478
assert round(365 / math.sin(math.radians(25))) == 864
assert round(365 / math.sin(math.radians(35))) == 636
assert round(85 * 9.81 * 365 / 1e5, 2) == 3.04
assert round(352 * 864 / 1e5, 2) == 3.04
# Q14 time, fall, height (MS 0.42 s, 0.87 m, 0.63 m)
assert round(15 / 36, 2) == 0.42
assert round(0.5 * 9.81 * 0.42 ** 2, 2) == 0.87
assert round(1.5 - 0.87, 2) == 0.63
# Q15 resultant, acceleration, deceleration magnitude (MS 127.5 N,
# 2.13 then 2.1, minus 1.89 then tail 1.9 with no minus)
assert round(73 * 9.81 - 60 * 9.81, 1) == 127.5
assert abs(127.5 / 60 - 2.125) < 1e-9 and round(127.5 / 60, 1) == 2.1
assert round((0 - 10) / 5.3, 2) == -1.89
assert round(10 / 5.3, 1) == 1.9
# Q17 gradient from MS readings, inside MS range 0.052 to 0.068
assert round((0.46 - 0.39) / (1.43 - 0.32), 3) == 0.063
assert 0.052 <= 0.063 <= 0.068
# Q18 tension, work, resultant velocity, proportion
_T18 = 3.3e5 / (2 * math.cos(math.radians(15)))
assert round(_T18 / 1e5, 1) == 1.7
assert round(3.3e5 * 50e3 / 1e10, 2) == 1.65
assert abs(3.3e5 * 50e3 / 1e10 - 1.65) < 1e-9  # MS tail 1.7
assert round(math.hypot(2.6, 0.9), 1) == 2.8
assert round(math.degrees(math.atan2(0.9, 2.6))) == 19
assert 270 - 19 == 251
assert round(920 / 1030, 2) == 0.89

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
# =====================================================================
# geometry surveyed fresh from this QP (rows, tails, MCQ boxes)
# PDF page index to printed page: 8=9, 9=10, 10=12, 11=13, 12=14,
# 13=15, 14=16, 15=17, 16=18, 17=20, 18=21, 19=22, 20=23, 21=24,
# 22=26, 23=27, 24=28, 25=29
# =====================================================================
HARD_ROWS = {
    8: [274.6, 302.77, 330.95, 359.13, 387.3, 415.48, 443.65,
        471.83, 500.01, 528.18, 556.36, 584.53],
    9: [518.66, 544.66, 570.66, 596.66, 622.65, 648.65, 674.65,
        700.65, 726.65, 752.64],
    10: [402.89, 431.07, 459.24, 487.42, 515.6, 543.77, 571.95,
         600.12],
    11: [112.91, 141.09, 169.26, 197.44, 225.62, 253.79,
         319.93, 348.11, 376.28],
    12: [300.86, 329.03, 357.21, 385.39, 413.56,
         503.68, 531.86, 560.03, 588.21, 616.38, 644.56, 672.74,
         700.91],
    13: [126.9, 155.08, 183.25, 211.43, 239.6],
    15: [164.88, 193.06, 221.23, 249.41, 277.58, 305.76, 333.94,
         438.05, 466.22, 494.4, 522.58, 550.75, 578.93],
    17: [395.71, 423.71, 451.71, 479.71, 575.45, 603.62, 631.79],
    18: [112.9, 141.08, 169.25, 197.43, 225.6, 253.78, 281.96,
         310.13, 376.27, 404.44, 432.62, 460.79],
    20: [136.88, 165.06, 193.23, 221.41, 249.58, 725.72],
    21: [164.88, 193.06, 221.23, 249.41, 277.58, 305.76, 333.94],
    22: [638.64, 666.81, 694.99, 723.16, 751.34, 779.52],
    23: [126.9, 155.08, 183.25, 211.43,
         313.75, 341.92, 370.1, 398.27],
    24: [404.66, 432.84, 461.01, 489.19, 517.36, 545.54, 573.72,
         601.89, 630.07],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {12: [729.07], 15: [607.09], 23: [239.59, 778.37]}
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
# EXPERIMENT: margin mark ticks, this paper only
# small tick in the right margin inside the border where each mark
# lands, Section B only, no MCQ ticks.  TICKS asserts total 70.
# =====================================================================
TICKS = []

def tick(pno, y, tag=''):
    x = 541.5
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

def trap_flag(pno, y, text):
    """Occasional trap flag in white space below a question, never on
    answer lines, visually separate note ink."""
    note_at(pno, 45, y, 'Watch out. ' + text)

# =====================================================================
# SECTION A - MCQ cross plus explained margin note, double locked
# =====================================================================
MCQ = [
    # page, box x0, box tops, answer idx, note x, note y, note text
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 3, 300, 205,
     'Mass is a base quantity. Weight and velocity are derived '
     'quantities and force is mass multiplied by acceleration '
     'so D is correct.'),
    (1, 60.5, [518.5, 542.5, 566.5, 590.5], 3, 300, 530,
     'Both balls fall from the same bench height so time of '
     'flight is the same. Launch angle is horizontal for both '
     'and only initial velocity differs so D is correct.'),
    (2, 64.8, [362.4, 398.4, 422.4, 446.5], 2, 280, 375,
     'Loss of gravitational potential energy becomes kinetic '
     'energy. Mass cancels and speed is the square root of '
     '2 multiplied by g multiplied by 0.06 so C is correct. '
     'Weight does not belong in the expression.'),
    (3, 60.5, [122.4, 146.4, 170.4, 194.4], 1, 280, 135,
     'Power is work done divided by time. Work done is mass '
     'multiplied by g multiplied by height so power is 61 W '
     'and B is correct. A misses out g.'),
    (4, 64.8, [410.5, 434.5, 458.5, 482.5], 1, 280, 425,
     'Initial acceleration is the gradient of the first '
     'straight section. Velocity rises by 3.0 in 6.0 seconds '
     'so acceleration is 0.50 and B is correct.'),
    (4, 64.8, [566.5, 590.5, 614.5, 638.5], 2, 280, 580,
     'Displacement is area under the velocity time graph '
     'while decelerating. The triangle area is about 15 m '
     'and displacement is positive so C is correct.'),
    (5, 60.5, [134.4, 182.4, 230.4, 278.4], 1, 300, 150,
     'Young modulus is stress divided by strain. Strain is '
     '0.01 because extension is 1 percent so B is correct. '
     'D multiplies by strain instead of dividing.'),
    (5, 60.5, [614.5, 638.5, 662.5, 686.5], 2, 300, 625,
     'A stiffer spring needs a greater force for the same '
     'extension. The scale can then cover a greater range '
     'of forces so C is correct. Breaking strength is not '
     'the limit here.'),
    (6, None, None, 3, 60, 470,
     'Work done stretching the wire is area under the force '
     'extension graph so D is correct. Area under stress '
     'strain graph C is energy per unit volume.'),
    (7, 60.5, [338.4, 362.4, 386.4, 410.4], 2, 300, 350,
     'Greater mass gives greater weight and smaller '
     'diameter gives less drag at a given speed. Terminal '
     'velocity is greater so time to fall is least and '
     'C is correct.'),
]
# Q9 boxes sit in a row across the page, surveyed separately
Q9_BOXES = [(108.0, 266.5), (223.2, 266.5), (338.4, 266.5),
            (468.0, 266.5)]
CROSSES = []
for _i, (pno, bx, tops, idx, nx, ny, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    if _i == 9:
        for (qx, qy) in Q9_BOXES:
            assert any(abs(qx - b[0]) < 0.8 and abs(qy - b[1]) < 0.8
                       for b in boxes), 'Q9 box missing'
        cx, cy = Q9_BOXES[idx][0] + MCQ_CENTRE_OFF, \
            Q9_BOXES[idx][1] + MCQ_CENTRE_OFF
    else:
        for ty in tops:
            assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8
                       for b in boxes), \
                'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
        cx, cy = bx + MCQ_CENTRE_OFF, tops[idx] + MCQ_CENTRE_OFF
    mcq_mark(pno, cx, cy)
    CROSSES.append((_i, pno + 1, 'ABCD'[idx], round(cx, 1),
                    round(cy, 1)))
    note_at(pno, nx + 0.37, clear_baseline(pno, nx, ny, NOTE), note)
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q]
                                                 for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B
# =====================================================================

# ---- Q11 (3) printed p9: mountain slopes ----
p = 8
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Component of weight along slope = m g sin θ')],
         tag='Q11a')
ink_line(p, R[1], [t_('On 25° slope F = 85 kg × 9.81 N kg'), sup('−1'),
                   t_(' × sin 25° = 352 N')], tag='Q11b')
ink_line(p, R[2], [t_('On 35° slope F = 85 kg × 9.81 N kg'), sup('−1'),
                   t_(' × sin 35° = 478 N')], tag='Q11c')
row_tick(p, R[2], 'Q11 force')
ink_line(p, R[4], [t_('Distance along slope d = '),
                   fr([t_('365 m')], [t_('sin θ')])], tag='Q11d')
ink_line(p, R[5], [t_('On 25° slope d = '),
                   fr([t_('365 m')], [t_('sin 25°')]),
                   t_(' = 864 m')], tag='Q11e')
ink_line(p, R[6], [t_('On 35° slope d = '),
                   fr([t_('365 m')], [t_('sin 35°')]),
                   t_(' = 636 m')], tag='Q11f')
row_tick(p, R[6], 'Q11 distance')
ink_line(p, R[8], [t_('Work done against gravity = m g Δh')],
         tag='Q11g')
ink_line(p, R[9], [t_('Work done = 85 kg × 9.81 N kg'), sup('−1'),
                   t_(' × 365 m = 3.04 × 10'), sup('5'), t_(' J')],
         tag='Q11h')
row_tick(p, R[9], 'Q11 work')
ink_line(p, R[10], [t_('Work done is the same but 25° side needs')],
         tag='Q11i')
ink_line(p, R[11], [t_('smaller force over greater distance so '
                        'it is easier.')], tag='Q11j')
trap_flag(p, 665, 'The work done is the same on both sides. '
                  'Only force and distance change.')

# ---- Q12 (4) printed p10: lava viscosity, QWC ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('As lava cools its temperature falls and '
                        'viscosity increases.')], tag='Q12a')
row_tick(p, R[0], 'Q12 cooling')
ink_line(p, R[2], [t_('At the same surface temperature rhyolite '
                        'viscosity')], tag='Q12b')
ink_line(p, R[3], [t_('is greater than basalt viscosity.')],
         tag='Q12c')
row_tick(p, R[3], 'Q12 compare')
ink_line(p, R[5], [t_('Higher viscosity means rhyolite flows '
                        'more slowly')], tag='Q12d')
ink_line(p, R[6], [t_('than basalt flows.')], tag='Q12e')
row_tick(p, R[6], 'Q12 flow')
ink_line(p, R[7], [t_('Basalt flows a long way before cooling '
                        'and solidifying')], tag='Q12f')
ink_line(p, R[8], [t_('so it spreads into a wide shield volcano.')],
         tag='Q12g')
ink_line(p, R[9], [t_('Rhyolite flows a short distance and builds a cone volcano.')], tag='Q12h')
row_tick(p, R[9], 'Q12 shape')

# ---- Q13(a) (4) printed p12: spring constant apparatus, QWC ----
p = 10
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Measure initial length of spring with no '
                        'masses.')], tag='Q13a1')
row_tick(p, R[0], 'Q13a initial')
ink_line(p, R[1], [t_('Add a mass and measure new length of '
                        'spring.')], tag='Q13a2')
row_tick(p, R[1], 'Q13a new')
ink_line(p, R[2], [t_('Extension = new length − initial length')],
         tag='Q13a3')
ink_line(p, R[3], [t_('Force on spring is weight of added masses.')],
         tag='Q13a4')
ink_line(p, R[4], [t_('Repeat for a range of masses and record '
                        'each')], tag='Q13a5')
ink_line(p, R[5], [t_('force and extension.')], tag='Q13a6')
row_tick(p, R[5], 'Q13a range')
ink_line(p, R[6], [t_('Read ruler at eye level using a set square '
                        'at')], tag='Q13a7')
ink_line(p, R[7], [t_('bottom of spring so parallax does not shift '
                        'reading.')], tag='Q13a8')
row_tick(p, R[7], 'Q13a accuracy')

# ---- Q13(b) (3) and (c) (1) printed p13 ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Plot force against extension graph.')],
         tag='Q13b1')
row_tick(p, R[0], 'Q13b graph')
ink_line(p, R[1], [t_('Draw straight line of best fit through '
                        'linear region.')], tag='Q13b2')
ink_line(p, R[2], [t_('Gradient = '),
                   fr([t_('ΔF')], [t_('Δx')])], tag='Q13b3')
row_tick(p, R[2], 'Q13b gradient')
ink_line(p, R[3], [t_('F = k Δx')], tag='Q13b4')
ink_line(p, R[4], [t_('So k = gradient of force extension graph.')],
         tag='Q13b5')
row_tick(p, R[4], 'Q13b k')
ink_line(p, R[6], [t_('Beyond limit of proportionality k is not '
                        'constant')], tag='Q13c1')
ink_line(p, R[7], [t_('and graph is not a straight line.')],
         tag='Q13c2')
row_tick(p, R[7], 'Q13c')
ink_line(p, R[8], [t_('Gradient would not give one reliable k.')],
         tag='Q13c3')

# ---- Q14(a)(i) (1) printed p14: trajectory on printed diagram ----
p = 12
R = HARD_ROWS[p]
# ground line y 188.5, bow near (112, 132), target centre near
# (483, 150).  Horizontal start, parabolic drop to strike height
# 0.63 m of the 1.5 m start height, so end y about 165.
_pts = []
for _i in range(25):
    _fx = _i / 24
    _pts.append(fitz.Point(112 + 366 * _fx, 132 + 33 * _fx * _fx))
_sh = doc[p].new_shape()
_sh.draw_polyline(_pts)
_sh.finish(color=INK, width=1.6, lineCap=1, lineJoin=1,
           closePath=False)
_sh.commit()
tick(p, 150, 'Q14ai trajectory')

# ---- Q14(a)(ii) (2): show time about 0.4 s ----
ink_line(p, R[0], [t_('Horizontally speed stays 36 m s'), sup('−1'),
                   t_('.')], tag='Q14aii1')
ink_line(p, R[1], [t_('s = v t')], tag='Q14aii2')
row_tick(p, R[1], 'Q14aii equation')
ink_line(p, R[2], [t_('t = '), fr([t_('s')], [t_('v')])],
         tag='Q14aii3')
ink_line(p, R[3], [t_('t = '),
                   fr([t_('15 m')], [t_('36 m s'), sup('−1')]),
                   t_(' = 0.42 s')], tag='Q14aii4')
row_tick(p, R[3], 'Q14aii time')
ink_line(p, R[4], [t_('Time to target is about 0.4 s.')],
         tag='Q14aii5')

# ---- Q14(a)(iii) (3): height at target ----
ink_line(p, R[5], [t_('Vertically initial velocity u = 0.')],
         tag='Q14aiii1')
ink_line(p, R[6], [t_('s = u t + '), HALF, t_(' a t'), sup('2'),
                   t_(' with a = g')], tag='Q14aiii2')
row_tick(p, R[6], 'Q14aiii equation')
ink_line(p, R[7], [t_('s = 0 + '), HALF,
                   t_(' × 9.81 m s'), sup('−2'),
                   t_(' × (0.42 s)'), sup('2')], tag='Q14aiii3')
ink_line(p, R[8], [t_('Vertical fall s = 0.87 m')], tag='Q14aiii4')
row_tick(p, R[8], 'Q14aiii fall')
ink_line(p, R[10], [t_('Height above ground = 1.5 m − 0.87 m')],
         tag='Q14aiii5')
ink_line(p, R[11], [t_('Height above ground = 0.63 m')],
         tag='Q14aiii6')
row_tick(p, R[11], 'Q14aiii height')
tail_write(p, 729.07, [t_('0.63 m')], x=445.0, tag='Q14aiii')

# ---- Q14(b) (2) printed p15 ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Closer archer means shorter horizontal '
                        'distance.')], tag='Q14b1')
ink_line(p, R[1], [t_('Time of flight to target decreases.')],
         tag='Q14b2')
row_tick(p, R[1], 'Q14b time')
ink_line(p, R[2], [t_('Vertical fall in that time is smaller.')],
         tag='Q14b3')
ink_line(p, R[3], [t_('Arrow hits target higher up.')], tag='Q14b4')
ink_line(p, R[4], [t_('Height above ground in (a)(iii) increases.')],
         tag='Q14b5')
row_tick(p, R[4], 'Q14b height')
trap_flag(p, 320, 'The arrow is fired horizontally. '
                  'It does not rise first.')

# ---- Q15(a) (2) printed p16: free body diagram on printed dot ----
p = 14
# printed dot centre (297.8, 679.5).  Only two forces, arrows begin
# on the dot, upward label is reaction force and never normal.
arrow(doc[p], 297.8, 672, 297.8, 618)
note_at(p, 235, 610, 'reaction force from floor')
tick(p, 640, 'Q15a reaction')
arrow(doc[p], 297.8, 687, 297.8, 742)
note_at(p, 275, 760, 'weight')
tick(p, 715, 'Q15a weight')

# ---- Q15(b)(i) (3) printed p17: show acceleration about 2 ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Force from scales = 73 kg × 9.81 N kg'),
                   sup('−1')], tag='Q15bi1')
ink_line(p, R[1], [t_('Weight of student = 60 kg × 9.81 N kg'),
                   sup('−1')], tag='Q15bi2')
ink_line(p, R[2], [t_('Resultant force = (73 − 60) kg × 9.81 N kg'),
                   sup('−1')], tag='Q15bi3')
ink_line(p, R[3], [t_('Resultant force = 127.5 N upwards')],
         tag='Q15bi4')
row_tick(p, R[3], 'Q15bi difference')
ink_line(p, R[4], [t_('F = m a')], tag='Q15bi5')
row_tick(p, R[4], 'Q15bi Fma')
ink_line(p, R[5], [t_('127.5 N = 60 kg × a')], tag='Q15bi6')
ink_line(p, R[6], [t_('a = '),
                   fr([t_('127.5 N')], [t_('60 kg')]),
                   t_(' = 2.13 m s'), sup('−2')], tag='Q15bi7')
row_tick(p, R[6], 'Q15bi acceleration')

# ---- Q15(b)(ii) (2): deceleration magnitude, no minus on tail ----
ink_line(p, R[7], [t_('a = '),
                   fr([t_('v − u')], [t_('t')])], tag='Q15bii1')
row_tick(p, R[7], 'Q15bii equation')
ink_line(p, R[8], [t_('a = '),
                   fr([t_('0 − 10 m s'), sup('−1')], [t_('5.3 s')]),
                   t_(' = −1.89 m s'), sup('−2')], tag='Q15bii2')
ink_line(p, R[9], [t_('Deceleration = 1.9 m s'), sup('−2')],
         tag='Q15bii3')
row_tick(p, R[9], 'Q15bii deceleration')
tail_write(p, 607.09, [t_('1.9 m s'), sup('−2')], x=445.0,
           tag='Q15bii')

# ---- Q15(c) (2) printed p18: streamlines round printed building ----
p = 16
# building outline x 299 to 410, y 204 to 333, wind from left on
# printed arrows y 234.7, 258.7, 282.7, 306.7 ending x 273.6.
# Blue streamlines follow the MS shape on the printed diagram.
def streamline(pts):
    sh = doc[p].new_shape()
    sh.draw_polyline([fitz.Point(x, y) for x, y in pts])
    sh.finish(color=INK, width=1.3, lineCap=1, lineJoin=1,
              closePath=False)
    sh.commit()

streamline([(275, 235), (305, 228), (340, 216), (375, 204),
            (410, 200), (450, 204), (485, 214), (515, 226)])
streamline([(210, 212), (260, 206), (315, 196), (365, 184),
            (410, 180), (455, 184), (490, 194), (520, 206)])
streamline([(275, 307), (305, 314), (340, 326), (375, 338),
            (410, 342), (450, 338), (485, 328), (515, 316)])
streamline([(210, 330), (260, 336), (315, 346), (365, 358),
            (410, 362), (455, 358), (490, 348), (520, 336)])
note_at(p, 360, 168, 'laminar')
note_at(p, 360, 388, 'laminar')
tick(p, 190, 'Q15c laminar')
# turbulent eddies behind the building, crossing streamlines
for _cx, _cy, _r in [(455, 258, 17), (482, 288, 14), (448, 292, 11)]:
    doc[p].draw_circle(fitz.Point(_cx, _cy), _r, color=INK,
                       width=1.2)
streamline([(420, 245), (450, 268), (478, 252), (505, 275)])
streamline([(420, 300), (452, 282), (480, 305), (508, 288)])
note_at(p, 432, 322, 'turbulent')
tick(p, 270, 'Q15c turbulent')

# ---- Q16(a)(i) (4) and (ii) (2) printed p20 ----
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('A')], x=185, tag='Q16ai brittle')
row_tick(p, R[0], 'Q16ai brittle')
ink_line(p, R[1], [t_('B and C')], x=185, tag='Q16ai ductile')
row_tick(p, R[1], 'Q16ai ductile')
ink_line(p, R[2], [t_('A')], x=210, tag='Q16ai strongest')
row_tick(p, R[2], 'Q16ai strongest')
ink_line(p, R[3], [t_('C')], x=212, tag='Q16ai least stiff')
row_tick(p, R[3], 'Q16ai least stiff')
ink_line(p, R[4], [t_('glass')], x=110, tag='Q16aii A')
ink_line(p, R[5], [t_('steel')], x=110, tag='Q16aii B')
row_tick(p, R[5], 'Q16aii first')
ink_line(p, R[6], [t_('copper')], x=110, tag='Q16aii C')
row_tick(p, R[6], 'Q16aii second')
trap_flag(p, 700, 'Strongest means greatest stress. '
                  'It does not mean greatest strain.')

# ---- Q16(b) (3) and (c) (2) printed p21 ----
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Steel is ductile so it can be drawn into '
                        'wire.')], tag='Q16b1')
row_tick(p, R[0], 'Q16b ductile')
ink_line(p, R[1], [t_('Steel is malleable so wire can be bent '
                        'into shape.')], tag='Q16b2')
row_tick(p, R[1], 'Q16b malleable')
ink_line(p, R[2], [t_('Steel is elastic so clip closes after '
                        'being opened.')], tag='Q16b3')
row_tick(p, R[2], 'Q16b elastic')
ink_line(p, R[8], [t_('X is the yield point.')], tag='Q16c1')
row_tick(p, R[8], 'Q16c name')
ink_line(p, R[9], [t_('At X there is a large increase in strain')],
         tag='Q16c2')
ink_line(p, R[10], [t_('for a small increase in stress.')],
         tag='Q16c3')
row_tick(p, R[10], 'Q16c significance')
ink_line(p, R[11], [t_('Steel stretches a lot with little extra '
                         'stress.')], tag='Q16c4')

# ---- Q17(a)(i) gradient guides on printed graph, printed p22 ----
p = 19
# axes origin (183.5, 675.3), 113.4 pt per second, 283.5 pt per
# metre.  MS readings (0.32 s, 0.39 m) and (1.43 s, 0.46 m) sit on
# the plateau curve.  Dashed triangle shows where numbers come from.
def q17_xy(tsec, sm):
    return (183.5 + 113.4 * tsec, 675.3 - 283.5 * sm)

_a = q17_xy(0.32, 0.39)
_b = q17_xy(1.43, 0.39)
_c = q17_xy(1.43, 0.46)
dash(doc[p], _a[0], _a[1], _b[0], _b[1])
dash(doc[p], _b[0], _b[1], _c[0], _c[1])
note_at(p, 250, 585, 'Δt = 1.11 s')
note_at(p, 352, 552, 'Δs = 0.07 m')

# ---- Q17(a)(i) (2), (ii) sketch (4), (iii) (1) printed p23 ----
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Vertical velocity = gradient of graph')],
         tag='Q17ai1')
row_tick(p, R[0], 'Q17ai gradient')
ink_line(p, R[1], [t_('Gradient = '),
                   fr([t_('Δs')], [t_('Δt')])], tag='Q17ai2')
ink_line(p, R[2], [t_('Velocity = '),
                   fr([t_('0.46 m − 0.39 m')],
                      [t_('1.43 s − 0.32 s')])], tag='Q17ai3')
ink_line(p, R[3], [t_('Velocity = 0.063 m s'), sup('−1'),
                   t_(' which is about 0.06 m s'), sup('−1')],
         tag='Q17ai4')
row_tick(p, R[3], 'Q17ai velocity')
# sketch on printed axes: origin x 191.9, y 608.2, 113.4 pt per
# second, 567 pt per metre.  MS shape: flat at 0, straight rise
# to 0.20 m, dip near middle, back to 0 and flat.
def q17_sketch(tsec, sm):
    return fitz.Point(191.9 + 113.4 * tsec, 608.2 - 567 * sm)

_sk = [q17_sketch(0, 0), q17_sketch(0.28, 0), q17_sketch(0.82, 0.20),
       q17_sketch(0.90, 0.16), q17_sketch(0.98, 0.20),
       q17_sketch(1.55, 0), q17_sketch(2.05, 0)]
_sh = doc[p].new_shape()
_sh.draw_polyline(_sk)
_sh.finish(color=INK, width=1.6, lineCap=1, lineJoin=1,
           closePath=False)
_sh.commit()
tick(p, 608, 'Q17aii starts ends zero')
tick(p, 550, 'Q17aii straight rise')
tick(p, 495, 'Q17aii maximum')
tick(p, 520, 'Q17aii dip')
ink_line(p, R[5], [t_('Average horizontal velocity = 0 m s'),
                   sup('−1')], tag='Q17aiii')
row_tick(p, R[5], 'Q17aiii zero')

# ---- Q17(b) (3) printed p24 ----
p = 21
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Video reduces uncertainty in displacement '
                        'and')], tag='Q17b1')
ink_line(p, R[1], [t_('time measurements.')], tag='Q17b2')
row_tick(p, R[1], 'Q17b uncertainty')
ink_line(p, R[2], [t_('There is no reaction time in timing.')],
         tag='Q17b3')
row_tick(p, R[2], 'Q17b reaction')
ink_line(p, R[3], [t_('Recording can be paused and replayed so '
                        'readings')], tag='Q17b4')
ink_line(p, R[4], [t_('can be checked frame by frame.')],
         tag='Q17b5')
row_tick(p, R[4], 'Q17b replay')

# ---- Q18(a)(i) (2) printed p26: label printed force arrows ----
p = 22
R = HARD_ROWS[p]
# printed dot (298.6, 447.2), up arrow tip y 392.5, left tip x 244.2
note_at(p, 262, 386, 'upthrust')
tick(p, 420, 'Q18ai upthrust')
note_at(p, 178, 451, 'tension')
tick(p, 447, 'Q18ai tension')

# ---- Q18(a)(ii) (3): show tension about 2 x 10^5 N ----
ink_line(p, R[0], [t_('Constant speed so resultant force is zero.')],
         tag='Q18aii1')
ink_line(p, R[1], [t_('Forward component from two ropes balances '
                        'drag.')], tag='Q18aii2')
row_tick(p, R[1], 'Q18aii balance')
ink_line(p, R[2], [t_('Each rope is at 15° to direction of motion.')],
         tag='Q18aii3')
ink_line(p, R[3], [t_('2 T cos 15° = 3.3 × 10'), sup('5'),
                   t_(' N')], tag='Q18aii4')
row_tick(p, R[3], 'Q18aii component')
ink_line(p, R[4], [t_('T = '),
                   fr([t_('3.3 × 10'), sup('5'), t_(' N')],
                      [t_('2 cos 15°')]),
                   t_(' = 1.7 × 10'), sup('5'), t_(' N')],
         tag='Q18aii5')
row_tick(p, R[4], 'Q18aii tension')
ink_line(p, R[5], [t_('Tension is about 2 × 10'), sup('5'),
                   t_(' N.')], tag='Q18aii6')

# ---- Q18(a)(iii) (2) and (iv) (2) printed p27 ----
p = 23
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Work done = force × distance')], tag='Q18aiii1')
row_tick(p, R[0], 'Q18aiii equation')
ink_line(p, R[1], [t_('Force against drag is 3.3 × 10'), sup('5'),
                   t_(' N.')], tag='Q18aiii2')
ink_line(p, R[2], [t_('Work done = 3.3 × 10'), sup('5'),
                   t_(' N × 50 × 10'), sup('3'), t_(' m')],
         tag='Q18aiii3')
ink_line(p, R[3], [t_('Work done = 1.65 × 10'), sup('10'),
                   t_(' J')], tag='Q18aiii4')
row_tick(p, R[3], 'Q18aiii work')
tail_write(p, 239.59, [t_('1.7 × 10'), sup('10'), t_(' J')],
           x=445.0, tag='Q18aiii')
ink_line(p, R[4], [t_('Longer ropes lie at smaller angle to '
                        'motion.')], tag='Q18aiv1')
ink_line(p, R[5], [t_('Tension in each rope decreases but forward')],
         tag='Q18aiv2')
ink_line(p, R[6], [t_('component and power stay the same.')],
         tag='Q18aiv3')
row_tick(p, R[6], 'Q18aiv force')
ink_line(p, R[7], [t_('Iceberg travels at same speed so motion '
                        'is unchanged.')], tag='Q18aiv4')
row_tick(p, R[7], 'Q18aiv motion')

# ---- Q18(b) (3): vector diagram to scale on printed grid ----
# grid x 156.8 to 497, y 519.1 to 689.1.  Scale 100 pt for
# 1 km hour-1.  West 2.6 then south 0.9 head to tail, resultant
# from start to finish with arrows and labels.
_v0 = (445, 548)
_v1 = (445 - 260, 548)
_v2 = (185, 548 + 90)
arrow(doc[p], _v0[0], _v0[1], _v1[0], _v1[1])
note_at(p, 285, 540, '2.6 km hour−1 west')
arrow(doc[p], _v1[0], _v1[1], _v2[0], _v2[1])
note_at(p, 192, 600, '0.9 km hour−1 south')
tick(p, 560, 'Q18b vectors')
arrow(doc[p], _v0[0], _v0[1], _v2[0], _v2[1])
note_at(p, 300, 615, 'resultant 2.8 km hour−1')
tick(p, 600, 'Q18b scale')
tail_write(p, 778.37,
           [t_('2.8 km hour'), sup('−1'), t_(' at bearing 251°')],
           x=160.0, tag='Q18b')
tick(p, 772, 'Q18b magnitude direction')

# ---- Q18(c) (3) printed p28: proportion beneath surface ----
p = 24
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Floating iceberg so upthrust = weight of '
                        'iceberg.')], tag='Q18c1')
row_tick(p, R[0], 'Q18c balance')
ink_line(p, R[1], [t_('Upthrust = weight of sea water displaced')],
         tag='Q18c2')
ink_line(p, R[2], [t_('Upthrust = ρ'), sub('sea'),
                   t_(' V'), sub('submerged'), t_(' g')],
         tag='Q18c3')
ink_line(p, R[3], [t_('Weight of iceberg = ρ'), sub('ice'),
                   t_(' V'), sub('iceberg'), t_(' g')],
         tag='Q18c4')
row_tick(p, R[3], 'Q18c density volume')
ink_line(p, R[4], [t_('1030 kg m'), sup('−3'), t_(' V'),
                   sub('submerged'), t_(' g = 920 kg m'), sup('−3'),
                   t_(' V'), sub('iceberg'), t_(' g')],
         tag='Q18c5')
ink_line(p, R[5], [t_('g cancels on both sides.')], tag='Q18c6')
ink_line(p, R[6], [fr([t_('V'), sub('submerged')],
                       [t_('V'), sub('iceberg')]),
                   t_(' = '),
                   fr([t_('920')], [t_('1030')]),
                   t_(' = 0.89')], tag='Q18c7')
row_tick(p, R[6], 'Q18c proportion')
ink_line(p, R[7], [t_('Proportion beneath surface is about 0.9.')],
         tag='Q18c8')

# ---- Q18(d) (2) printed p29: table effects ----
p = 25
# effect column x 262 to 510, rows centred near y 173, 221, 269, 317
for _y, _txt in [(178, 'increases'), (226, 'decreases'),
                 (274, 'decreases'), (322, 'lower in water')]:
    ink_at(p, 330, _y, [t_(_txt)], tag='Q18d ' + _txt)
tick(p, 220, 'Q18d first')
tick(p, 315, 'Q18d second')

print('margin mark ticks', len(TICKS))
assert len(TICKS) == 70, 'Section B ticks must mark all 70 marks, no MCQ ticks'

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
