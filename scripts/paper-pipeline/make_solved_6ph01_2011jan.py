"""6PH01/01 January 2011 (N37964A) - solved paper generator, LINKED.

Legacy GCE AS Unit 1 Physics on the Go.  QP and MS are the files the
user supplied to avoid watermarks (copied unchanged to work/sources);
identity, page counts and totals are asserted below and no QP/MS was
fetched online.  The examiner report is the official Pearson report
6PH01_01_pef_20110309.pdf, used for emphasis only.  Answers are
written FRESH from the mark scheme; no existing solved paper was
copied or consulted for wording.  Machinery follows the WPH11
January 2023 generator; geometry was surveyed fresh from this QP.

Format surveyed fresh: 24 pages, Section A Q1-Q10 MCQ (10 marks),
Section B Q11-Q18 (70 marks), total 80.  Dotted rows end at x 545.8.
Q12 is the long explain answer (5 marks, QWC) and is staged; Q11
and Q18(b)(iii)(1) are also QWC.

Rubric: playbook 5.3 incl 5.3.8 pupil-route lessons.  Symbolic
equation before values, substitution behind every derived value,
bridge big jumps, plain linked language, commas near-zero, stacked
fractions, one relation per line, signs and tails exactly as the MS,
MCQ notes all explained, gap rows contextual (short text in tight
space on consecutive rows, equations and stages breathe).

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

SRC = '/home/z/my-project/work/sources/6ph01-2011-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/6ph01-2011-jan-ms.pdf'
OUT = '/home/z/my-project/download/6ph01-2011-jan-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 546.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'N37964A' in _all_qp and '6PH01/01' in _all_qp
assert 'Unit 1: Physics on the Go' in _all_qp
assert 'Wednesday 12 January 2011' in _all_qp
assert 'GCE Physics 6PH01/01 Results Mark Scheme January 2011' in _all_ms
assert 'Mark Scheme (Results)' in _all_ms and 'January 2011' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert 'TOTAL FOR PAPER = 80 MARKS' in _all_qp
assert len(doc) == 24 and len(ms_doc) == 14, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

MARKS = {11: 5, 12: 5, 13: 4, 14: 10, 15: 9, 16: 11, 17: 11, 18: 15}
PARTS = {11: (5,), 12: (5,), 13: (2, 2), 14: (4, 1, 2, 3),
         15: (3, 2, 1, 1, 1, 1), 16: (2, 2, 2, 2, 3),
         17: (1, 1, 4, 2, 1, 2), 18: (2, 3, 3, 2, 1, 3, 1)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'C', 3: 'A', 4: 'B', 5: 'D', 6: 'D', 7: 'D',
          8: 'C', 9: 'B', 10: 'B'}
# MCQ7 printed route reproduces the key value
assert round(math.sqrt(2 * 9.81 * 35.0), 1) == 26.2
# Q14 height fall and speed; tension with guard-digit weight
assert round(2.8 - 2.2, 1) == 0.6
assert round(math.sqrt(2 * 9.81 * 0.6), 1) == 3.4
assert round(40 * 9.81, 1) == 392.4
assert round(392.4 / (2 * math.sin(math.radians(2)))) == 5622
assert round(392 / (2 * math.sin(math.radians(2)))) == 5616
# MS example prints W = 392 N and T = 5621 N; the printed
# substitution below carries 392.4 N so it reproduces 5622 N,
# which is about 6000 N and rounds to the MS 5600 N.
# Q16 guard digits: printed a = 0.916 reproduces F = 36.6 N
_a16 = 2 * 11 / 4.9 ** 2
assert round(_a16, 3) == 0.916 and round(_a16, 2) == 0.92
assert round(40 * 0.916, 1) == 36.6 and round(40 * _a16) == 37
_h16 = 200 * math.cos(math.radians(20))
assert round(_h16, 1) == 187.9
assert round(187.9 - 36.6, 1) == 151.3 and round(_h16 - 40 * _a16) == 151
assert round(187.9 * 11, 0) == 2067.0
assert round(2067 / 4.9) == 422
# Q17 components and the MS printed route to the range
assert round(7.5 * math.cos(math.radians(50)), 1) == 4.8
assert round(7.5 * math.sin(math.radians(50)), 1) == 5.7
assert round(5.7 / 9.81, 2) == 0.58 and round(2 * 0.58, 2) == 1.16
assert round(4.8 * 1.16, 1) == 5.6
assert round(2.24 - 0.79, 2) == 1.45
assert round(0.5 * 1.45 * 7.5 ** 2, 1) == 40.8
assert round(0.5 * 1.45 * 7.5 ** 2) == 41
# Q18 graph readings follow the MS example exactly
assert round(2.70 - 1.60, 2) == 1.10
assert round(0.80 / 1.10, 2) == 0.73
assert round(2.55 - 1.60, 2) == 0.95
assert round(0.5 * 0.70 * 0.95, 2) == 0.33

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

def tail_write(pno, tail_y, segs, x=400.0, tag=''):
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
# =====================================================================
HARD_ROWS = {
    5: [231.17, 259.35, 287.53, 315.7, 343.88, 372.05, 400.23,
        428.41, 456.58, 484.76],
    6: [127.41, 155.59, 183.76, 211.94, 240.11, 268.29, 296.47,
        324.64, 352.82, 381.0, 409.17],
    7: [241.41, 269.59, 297.76, 325.94,
        494.1, 522.28, 550.46, 578.63],
    9: [347.37, 375.54, 403.72, 431.89, 460.07,
        526.21, 554.39],
    10: [371.34, 399.52, 427.7, 455.87, 484.05],
    11: [333.39, 361.56, 389.74],
    12: [113.41, 141.59, 169.76, 197.94,
         264.08, 292.26, 320.43, 348.61],
    13: [489.37, 517.54, 545.72, 573.89,
         664.02, 692.19, 720.37, 748.54],
    14: [137.39, 165.56, 193.74, 221.92, 250.09, 278.27, 306.44,
         400.75, 428.93, 457.1, 485.28, 513.46],
    15: [420.19, 447.19, 512.17, 539.17,
         618.15, 645.15, 672.15, 699.15, 726.15, 753.15],
    16: [151.39, 179.56, 207.74, 235.91,
         316.06, 344.24,
         410.38, 438.56, 466.74, 494.91],
    17: [415.37, 443.54, 471.72, 499.89,
         566.04, 594.21, 622.39, 650.56, 678.74, 706.92],
    18: [127.41, 155.59, 183.76, 211.94, 240.11, 268.29,
         644.6, 672.78, 700.95, 729.13],
    19: [385.39, 413.56, 441.74, 469.92, 498.09, 526.27,
         606.41, 634.58, 662.76],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {13: [776.71], 14: [334.6, 541.62], 15: [780.15],
              16: [235.91], 18: [296.45]}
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
    (1, 60.4, [206.9, 230.9, 254.9, 278.9], 3, 295, 205,
     'Acceleration is change in velocity divided by time. '
     'That is the gradient of a velocity time graph so D is correct. '
     'Area under a velocity time graph gives distance so B is wrong.'),
    (1, 60.4, [375.0, 459.0, 543.0, 627.0], 2, 60, 738,
     'A scalar has magnitude but no direction and a vector has both. '
     'Only table C says that so C is correct. '
     'Table A wrongly gives a scalar a direction.'),
    (2, 64.7, [87.0, 111.0, 135.0, 159.0], 0, 205, 95,
     'Work done is force multiplied by distance so N m is the joule. '
     'kW h and W s are power multiplied by time. '
     'N s-1 is not an energy unit so A is correct.'),
    (2, 64.7, [303.0, 327.0, 351.0, 375.0], 1, 235, 310,
     'Draw the 32 N horizontal and 18 N vertical forces as a triangle. '
     'Tan of the angle is 18 divided by 32 so B is correct. '
     'D swaps the two sides of the triangle.'),
    (2, 64.7, [459.0, 483.0, 507.0, 531.0], 3, 235, 468,
     'The two forces are at right angles so use Pythagoras. '
     'Resultant squared is 32 squared plus 18 squared so D is correct. '
     'A just adds the forces as if they acted in one line.'),
    (3, 60.4, [98.9, 122.9, 146.9, 170.9], 3, 435, 88,
     'Third law forces are equal and opposite and the same type. '
     'They act on different bodies '
     'so D is correct. B uses one body and C changes the type.'),
    (3, 60.4, [278.9, 302.9, 326.9, 350.9], 3, 215, 288,
     'Use v squared equals u squared plus 2 a s with u zero. '
     'That gives v squared equals 2 multiplied by 9.81 multiplied by 35.0. '
     'So v is 26.2 m s-1 and D is correct.'),
    (3, 60.4, [495.0, 519.0, 543.0, 567.0], 2, 205, 505,
     'Large plastic deformation under compression is malleable. '
     'Ductile is large plastic deformation under tension. '
     'The question says compression so C is correct and A is wrong.'),
    (4, 64.7, [123.0, 147.0, 171.0, 195.0], 1, 290, 132,
     'Greater viscosity gives a greater drag force on the ball. '
     'The ball then falls more slowly and takes longer so B is correct. '
     'Hotter oil has lower viscosity so A works the wrong way.'),
    (4, 64.7, [279.0, 303.0, 327.0, 351.0], 1, 195, 288,
     'Force has magnitude and direction so force is a vector. '
     'Distance and speed and work have magnitude only. '
     'Work has no direction so D is wrong and B is correct.'),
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

# ---- p6 / Q11 (5, QWC): Newton first and second laws ----
p = 5
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Newton’s first law says a body has no acceleration and')],
         tag='Q11a1')
ink_line(p, R[1], [t_('keeps constant velocity unless a resultant force acts.')],
         tag='Q11a2')
ink_line(p, R[3], [t_('Newton’s second law says the acceleration of a body is')],
         tag='Q11b1')
ink_line(p, R[4], [t_('proportional to the resultant force acting on the body.')],
         tag='Q11b2')
ink_line(p, R[5], [t_('This is written as ΣF = m a.')], tag='Q11b3')
ink_line(p, R[7], [t_('If the resultant force is zero then ΣF = 0 gives a = 0.')],
         tag='Q11c1')
ink_line(p, R[8], [t_('So the second law already includes the first law.')],
         tag='Q11c2')

# ---- p7 / Q12 (5, QWC): long thin wire, staged ----
p = 6
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('A thin wire has a small cross sectional area A.')],
         tag='Q12a1')
ink_line(p, R[1], [t_('Stress = '), fr([t_('force F')], [t_('area A')])],
         tag='Q12a2')
ink_line(p, R[2], [t_('For a given force a smaller area gives a larger stress.')],
         tag='Q12a3')
ink_line(p, R[3], [t_('E is fixed for copper and E = '),
                   fr([t_('stress')], [t_('strain')]),
                   t_(' so extension is larger.')], tag='Q12a4')
ink_line(p, R[5], [t_('Strain = '),
                   fr([t_('extension Δx')], [t_('original length x')])],
         tag='Q12b1')
ink_line(p, R[6], [t_('For the same strain a longer wire gives a greater')],
         tag='Q12b2')
ink_line(p, R[7], [t_('extension.')], tag='Q12b3')
ink_line(p, R[9], [t_('A greater extension is easier to measure accurately.')],
         tag='Q12c1')
ink_line(p, R[10], [t_('It also gives a smaller percentage uncertainty.')],
         tag='Q12c2')

# ---- p8 / Q13 (4): brittle and ductile, porcelain vases ----
p = 7
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('A brittle material undergoes little or no plastic')],
         tag='Q13a1')
ink_line(p, R[1], [t_('deformation before it breaks.')], tag='Q13a2')
ink_line(p, R[2], [t_('A ductile material undergoes large plastic deformation')],
         tag='Q13a3')
ink_line(p, R[3], [t_('before it breaks.')], tag='Q13a4')
ink_line(p, R[4], [t_('Porcelain is brittle so the vases did not permanently')],
         tag='Q13b1')
ink_line(p, R[5], [t_('deform or change shape when they broke.')], tag='Q13b2')
ink_line(p, R[6], [t_('The pieces kept their shape so they fitted back perfectly.')],
         tag='Q13b3')

# ---- p10-11 / Q14 (10): playground cable ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Height fallen Δh = 2.8 m − 2.2 m = 0.6 m')],
         tag='Q14ai1')
ink_line(p, R[1], [t_('Loss in gravitational potential energy = gain in')],
         tag='Q14ai2')
ink_line(p, R[2], [t_('kinetic energy so m g Δh = '), HALF, t_(' m v'),
                   sup('2')], tag='Q14ai3')
ink_line(p, R[3], [t_('Mass m cancels and 9.81 N kg'), sup('−1'),
                   t_(' × 0.6 m = '), HALF, t_(' v'), sup('2')],
         tag='Q14ai4')
ink_line(p, R[4], [t_('v = '),
                   rt([t_('2 × 9.81 N kg'), sup('−1'), t_(' × 0.6 m')]),
                   t_(' = 3.4 m s'), sup('−1'), t_(' which is about 3 m s'),
                   sup('−1')], tag='Q14ai5')
ink_line(p, R[5], [t_('No friction or air resistance acts so all the potential')],
         tag='Q14aii1')
ink_line(p, R[6], [t_('energy becomes kinetic energy.')], tag='Q14aii2')
# (b)(i) arrows at P (267.2, 130.1): tension away from P along both
# sides of the cable and weight vertically down from P.
p = 10
R = HARD_ROWS[p]
arrow(doc[p], 267.2, 130.1, 192.0, 123.9)
note_at(p, 196, 116, 'tension T')
arrow(doc[p], 267.2, 130.1, 342.0, 123.9)
note_at(p, 312, 116, 'tension T')
arrow(doc[p], 267.2, 132.0, 267.2, 214.0)
note_at(p, 274, 208, 'weight W')
ink_line(p, R[0], [t_('Weight W = m g')], tag='Q14bii1')
ink_line(p, R[1], [t_('W = 40 kg × 9.81 N kg'), sup('−1'), t_(' = 392.4 N')],
         tag='Q14bii2')
ink_line(p, R[2], [t_('Two tension forces act at 2° so 2 T sin 2° = W.')],
         tag='Q14bii3')
ink_line(p, R[3], [t_('T = '),
                   fr([t_('392.4 N')], [t_('2 × sin 2°')]),
                   t_(' = 5622 N')], tag='Q14bii4')
ink_line(p, R[4], [t_('5622 N is about 6000 N as required.')],
         tag='Q14bii5')

# ---- p12-13 / Q15 (9): particle, laminar and turbulent flow ----
p = 11
R = HARD_ROWS[p]
# (a)(i) particle centre (290.4, 188.2), radius 14 pt
arrow(doc[p], 290.4, 190.0, 290.4, 248.0)
note_at(p, 297, 244, 'weight W')
arrow(doc[p], 276.0, 216.0, 276.0, 158.0)
note_at(p, 188, 166, 'viscous drag D')
arrow(doc[p], 305.0, 216.0, 305.0, 158.0)
note_at(p, 312, 166, 'upthrust U')
ink_line(p, R[0], [t_('Upthrust plus drag equals weight so U + D = W.')],
         tag='Q15aii1')
ink_line(p, R[1], [t_('Resultant force is zero so the forces are balanced.')],
         tag='Q15aii2')
ink_line(p, R[2], [t_('Acceleration is zero and velocity stays constant.')],
         tag='Q15aii3')
# (b)(i) path from the particle dot (180.0, 543.5) down and along
_sh = doc[p].new_shape()
_pts = [(180.0, 543.5), (205.0, 552.0), (240.0, 563.0),
        (285.0, 572.0), (318.0, 576.5)]
for _a, _b in zip(_pts, _pts[1:]):
    _sh.draw_line(_a, _b)
_sh.finish(color=INK, width=1.5, lineCap=1, lineJoin=1)
_sh.commit()
arrow(doc[p], 318.0, 576.5, 350.0, 579.0)
# (b)(ii) turbulent flow between y 664.2 and y 719.5, x 149.8 to 383.7
for _y0, _amp in ((680.0, 7.0), (694.0, 9.0), (708.0, 7.0)):
    _sh = doc[p].new_shape()
    _pts = []
    for _k in range(25):
        _x = 155.0 + _k * 9.0
        _y = _y0 + _amp * math.sin((_x - 155.0) / 26.0 + _y0 / 9.0)
        _pts.append((_x, _y))
    for _a, _b in zip(_pts, _pts[1:]):
        _sh.draw_line(_a, _b)
    _sh.finish(color=INK, width=1.3, lineCap=1, lineJoin=1)
    _sh.commit()
doc[p].draw_circle((215.0, 692.0), 10.0, color=INK, width=1.3)
arrow(doc[p], 225.0, 692.0, 218.0, 682.5, head=6.0, width=1.3)
doc[p].draw_circle((315.0, 700.0), 9.0, color=INK, width=1.3)
arrow(doc[p], 306.0, 700.0, 312.0, 691.5, head=6.0, width=1.3)
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('In laminar flow velocity at a point stays constant and')],
         tag='Q15biii1')
ink_line(p, R[1], [t_('the flow lines do not cross.')], tag='Q15biii2')
ink_line(p, R[2], [t_('In turbulent flow velocity at a point keeps changing')],
         tag='Q15biii3')
ink_line(p, R[3], [t_('and eddies form so the flow lines cross.')],
         tag='Q15biii4')
ink_line(p, R[4], [t_('Eddies keep changing direction in turbulent flow.')],
         tag='Q15biv1')
ink_line(p, R[5], [t_('They disturb the particle back into the flow and lift it.')],
         tag='Q15biv2')
ink_line(p, R[6], [t_('So the particle does not just keep moving downwards.')],
         tag='Q15biv3')

# ---- p14-15 / Q16 (11): sledge ----
p = 13
R = HARD_ROWS[p]
# (a) free body diagram from the printed dot (265.4, 304.1); slope
# rises to the right at about 15 degrees, so friction acts up the
# slope and the normal contact force acts perpendicular to it.
arrow(doc[p], 265.4, 306.0, 265.4, 372.0)
note_at(p, 272, 366, 'weight W')
arrow(doc[p], 267.0, 303.0, 330.0, 286.0)
note_at(p, 300, 278, 'friction')
arrow(doc[p], 266.5, 302.0, 283.0, 240.0)
note_at(p, 288, 252, 'normal contact force')
ink_line(p, R[0], [t_('s = u t + '), HALF, t_(' a t'), sup('2'),
                   t_(' and the sledge starts from rest so u = 0.')],
         tag='Q16bi1')
ink_line(p, R[1], [t_('So s = '), HALF, t_(' a t'), sup('2')],
         tag='Q16bi2')
ink_line(p, R[2], [t_('11 m = '), HALF, t_(' × a × (4.9 s)'), sup('2')],
         tag='Q16bi3')
ink_line(p, R[3], [t_('a = '),
                   fr([t_('2 × 11 m')], [t_('(4.9 s)'), sup('2')]),
                   t_(' = 0.916 m s'), sup('−2'), t_(' which is about 1 m s'),
                   sup('−2')], tag='Q16bi4')
ink_line(p, R[4], [t_('Resultant force ΣF = m a')], tag='Q16bii1')
ink_line(p, R[6], [t_('ΣF = 40 kg × 0.916 m s'), sup('−2'),
                   t_(' = 36.6 N')], tag='Q16bii2')
tail_write(p, 776.71, [t_('37 N')], tag='Q16bii')
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal component of the adult force = 200 N × cos 20°')],
         tag='Q16ci1')
ink_line(p, R[1], [t_('Horizontal component = 187.9 N')], tag='Q16ci2')
ink_line(p, R[3], [t_('Resultant force = horizontal component − resistive force')],
         tag='Q16ci3')
ink_line(p, R[4], [t_('36.6 N = 187.9 N − resistive force')], tag='Q16ci4')
ink_line(p, R[5], [t_('Resistive force = 187.9 N − 36.6 N = 151.3 N')],
         tag='Q16ci5')
tail_write(p, 334.6, [t_('151 N')], tag='Q16ci')
ink_line(p, R[7], [t_('Work done by the adult ΔW = horizontal component × distance')],
         tag='Q16cii1')
ink_line(p, R[8], [t_('ΔW = 187.9 N × 11 m = 2067 J')], tag='Q16cii2')
ink_line(p, R[9], [t_('Average power P = '),
                   fr([t_('ΔW')], [t_('t')])], tag='Q16cii3')
ink_line(p, R[10], [t_('P = '),
                    fr([t_('2067 J')], [t_('4.9 s')]),
                    t_(' = 422 W')], tag='Q16cii4')
tail_write(p, 541.62, [t_('422 W')], tag='Q16cii')

# ---- p16-17 / Q17 (11): fizzy drink fluid ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal component u'), sub('x'),
                   t_(' = 7.5 m s'), sup('−1'), t_(' × cos 50°')],
         tag='Q17ai1')
ink_line(p, R[1], [t_('u'), sub('x'), t_(' = 4.8 m s'), sup('−1'),
                   t_(' which is about 5 m s'), sup('−1')],
         tag='Q17ai2')
ink_line(p, R[2], [t_('Vertical component u'), sub('y'),
                   t_(' = 7.5 m s'), sup('−1'), t_(' × sin 50°')],
         tag='Q17aii1')
ink_line(p, R[3], [t_('u'), sub('y'), t_(' = 5.7 m s'), sup('−1'),
                   t_(' which is about 6 m s'), sup('−1')],
         tag='Q17aii2')
ink_line(p, R[4], [t_('Vertically v = u'), sub('y'),
                   t_(' + a t with a = −9.81 m s'), sup('−2'),
                   t_(' upwards positive.')], tag='Q17aiii1')
ink_line(p, R[5], [t_('At the top v = 0 so 0 = 5.7 m s'), sup('−1'),
                   t_(' − 9.81 m s'), sup('−2'), t_(' × t')],
         tag='Q17aiii2')
ink_line(p, R[6], [t_('t = '),
                   fr([t_('5.7 m s'), sup('−1')],
                      [t_('9.81 m s'), sup('−2')]),
                   t_(' = 0.58 s to reach the top.')], tag='Q17aiii3')
ink_line(p, R[7], [t_('Time of flight = 2 × 0.58 s = 1.16 s')],
         tag='Q17aiii4')
ink_line(p, R[8], [t_('Horizontal distance = u'), sub('x'),
                   t_(' × time of flight')], tag='Q17aiii5')
ink_line(p, R[9], [t_('Horizontal distance = 4.8 m s'), sup('−1'),
                   t_(' × 1.16 s = 5.6 m')], tag='Q17aiii6')
tail_write(p, 780.15, [t_('5.6 m')], tag='Q17aiii')
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Mass of fluid m = 2.24 kg − 0.79 kg = 1.45 kg')],
         tag='Q17bi1')
ink_line(p, R[1], [t_('Kinetic energy E'), sub('k'), t_(' = '), HALF,
                   t_(' m v'), sup('2')], tag='Q17bi2')
ink_line(p, R[2], [t_('E'), sub('k'), t_(' = '), HALF,
                   t_(' × 1.45 kg × (7.5 m s'), sup('−1'), t_(')'),
                   sup('2'), t_(' = 40.8 J')], tag='Q17bi3')
tail_write(p, 235.91, [t_('41 J')], x=400.0, tag='Q17bi')
ink_line(p, R[4], [t_('The speed 7.5 m s'), sup('−1'),
                   t_(' is the maximum speed and not all')],
         tag='Q17bii1')
ink_line(p, R[5], [t_('the fluid left the bottle at that speed.')],
         tag='Q17bii2')
ink_line(p, R[6], [t_('Air resistance makes the fluid lose energy as it moves.')],
         tag='Q17biii1')
ink_line(p, R[7], [t_('So the true initial speed was greater than the speed')],
         tag='Q17biii2')
ink_line(p, R[8], [t_('worked out from the measured distance.')],
         tag='Q17biii3')
ink_line(p, R[9], [t_('The true kinetic energy was therefore greater as well.')],
         tag='Q17biii4')

# ---- p18-20 / Q18 (15): Slinky ----
p = 17
R = HARD_ROWS[p]
# gradient guides exactly on the printed line: it runs from
# (89.2, 214.7) at F = 0 to (541.9, 152.3) at F = 0.80 N.
dash(doc[p], 89.2, 214.7, 541.9, 214.7)
dash(doc[p], 541.9, 152.3, 541.9, 214.7)
ink_at(p, 300, 232, [t_('Δx = 2.70 m − 1.60 m')], size=NOTE,
       tag='Q18graph1')
ink_at(p, 430, 140, [t_('ΔF = 0.80 N')], size=NOTE, tag='Q18graph2')
ink_line(p, R[0], [t_('The graph is a straight line with constant gradient.')],
         tag='Q18ai1')
ink_line(p, R[1], [t_('So change in length Δx is proportional to force F.')],
         tag='Q18ai2')
ink_line(p, R[2], [t_('Therefore the results do follow Hooke’s law.')],
         tag='Q18ai3')
ink_line(p, R[4], [t_('Stiffness k = '), fr([t_('F')], [t_('Δx')])],
         tag='Q18aii1')
ink_line(p, R[5], [t_('At F = 0 length is 1.60 m and at F = 0.80 N length')],
         tag='Q18aii2')
ink_line(p, R[6], [t_('is 2.70 m so Δx = 2.70 m − 1.60 m = 1.10 m.')],
         tag='Q18aii3')
ink_line(p, R[7], [t_('k = '),
                   fr([t_('0.80 N')], [t_('1.10 m')]),
                   t_(' = 0.73 N m'), sup('−1')], tag='Q18aii4')
ink_line(p, R[8], [t_('0.73 N m'), sup('−1'),
                   t_(' is about 0.7 N m'), sup('−1'),
                   t_(' as required.')], tag='Q18aii5')
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Elastic strain energy E'), sub('el'), t_(' = '),
                   HALF, t_(' F Δx')], tag='Q18aiii1')
ink_line(p, R[1], [t_('At F = 0.70 N length is 2.55 m from the graph.')],
         tag='Q18aiii2')
ink_line(p, R[2], [t_('Extension Δx = 2.55 m − 1.60 m = 0.95 m')],
         tag='Q18aiii3')
ink_line(p, R[3], [t_('E'), sub('el'), t_(' = '), HALF,
                   t_(' × 0.70 N × 0.95 m = 0.33 J')],
         tag='Q18aiii4')
tail_write(p, 296.45, [t_('0.33 J')], tag='Q18aiii')
# (b)(ii) centre of gravity on the photograph axis, below the
# centre of the hanging Slinky and well above its bottom.
doc[p].draw_line((266.0, 494.0), (278.0, 506.0), color=INK, width=1.8)
doc[p].draw_line((266.0, 506.0), (278.0, 494.0), color=INK, width=1.8)
note_at(p, 286, 504, 'centre of gravity')
ink_line(p, R[6], [t_('Coils at the top support the coils below them.')],
         tag='Q18bi1')
ink_line(p, R[7], [t_('A greater force therefore acts on the top coils.')],
         tag='Q18bi2')
ink_line(p, R[8], [t_('Greater force gives greater extension at the top.')],
         tag='Q18bi3')
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The ball is acted on by its weight alone.')],
         tag='Q18biii11')
ink_line(p, R[1], [t_('Top coils are acted on by their weight and by the')],
         tag='Q18biii12')
ink_line(p, R[2], [t_('elastic force from the stretched coils below them.')],
         tag='Q18biii13')
ink_line(p, R[3], [t_('Both forces act downwards on the top coils.')],
         tag='Q18biii14')
ink_line(p, R[4], [t_('Resultant force and acceleration are therefore greater')],
         tag='Q18biii15')
ink_line(p, R[5], [t_('for the top coils so they fall faster than the ball.')],
         tag='Q18biii16')
ink_line(p, R[6], [t_('Bottom coils have weight acting downwards and elastic')],
         tag='Q18biii21')
ink_line(p, R[7], [t_('force acting upwards and the forces stay balanced.')],
         tag='Q18biii22')
ink_line(p, R[8], [t_('Resultant force is zero so they stay in position.')],
         tag='Q18biii23')

# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature or a printed tail, or
# stagger a grouped mark where two marks complete on the same line
# (Q14(a)(i) Ep to Ek and mgh = half mv squared).  Use marks are
# ticked at the substitution that demonstrates the use where formula
# and substitution are on separate rows.  Either/or points follow
# the printed route and are ticked once where the route completes
# them.  Q12 is capped: two measurement points plus max 4 from six
# wire points, max 5 in total, and the printed answer gives all
# eight points, so the five ticks are spread over the whole answer
# with grouped points ticked once where the group completes (small
# area with stress = force/area, strain with greater extension from
# the longer wire, easier accurate measurement with smaller
# percentage uncertainty).  Q16(a) gives 2 marks for three correct
# forces, so the friction and normal contact arrows carry one
# grouped tick between them and the weight arrow the other.  There
# is no six-marker in this paper; Q11 and Q12 are 5-mark QWC
# answers and Q18(b)(iii)(1) is 3-mark QWC, ticked point by point
# as above with no separate QWC tick.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (5): first law, second law, second includes first
_rt(5, 0, 'Q11 no acceleration')
_rt(5, 1, 'Q11 constant velocity unless resultant force')
_rt(5, 4, 'Q11 acceleration proportional to resultant force')
_rt(5, 5, 'Q11 sum F equals m a qualifier')
_rt(5, 7, 'Q11 resultant force zero gives a zero')
# Q12 (5): capped, grouped as explained above
_rt(6, 1, 'Q12 small area with stress equals force over area')
_rt(6, 2, 'Q12 larger stress for a given force')
_rt(6, 3, 'Q12 greater extension from thinner wire')
_rt(6, 7, 'Q12 strain with greater extension from longer wire')
_rt(6, 10, 'Q12 easier accurate measurement smaller percentage uncertainty')
# Q13 (4): brittle, ductile, porcelain brittle and undeformed
_rt(7, 1, 'Q13a brittle little plastic deformation')
_rt(7, 3, 'Q13a ductile large plastic deformation')
_rt(7, 4, 'Q13b porcelain is brittle')
_rt(7, 5, 'Q13b vases did not permanently deform')
# Q14 (10): energy route, assumption, cable arrows, tension
_rt(9, 2, 'Q14ai potential energy becomes kinetic energy')
tick(9, HARD_ROWS[9][2] + 4.0, 'Q14ai m g dh equals half m v squared')
_rt(9, 3, 'Q14ai use of energy equation substitution')
_rt(9, 4, 'Q14ai speed value about 3')
_rt(9, 6, 'Q14aii no friction all potential becomes kinetic')
tick(10, 122, 'Q14bi tension arrows along cable away from P')
tick(10, 204, 'Q14bi weight arrow vertically down')
_rt(10, 1, 'Q14bii use of W equals m g substitution')
_rt(10, 2, 'Q14bii two T sin 2 equals W')
_rt(10, 4, 'Q14bii tension about 6000 as required')
# Q15 (9): particle arrows, balance, path, turbulent flow
tick(11, 162, 'Q15ai upthrust arrow up')
tick(11, 178, 'Q15ai viscous drag arrow up')
tick(11, 240, 'Q15ai weight arrow down')
_rt(11, 0, 'Q15aii upthrust plus drag equals weight')
_rt(11, 1, 'Q15aii forces balanced no resultant force')
tick(11, 565, 'Q15bi path down and along')
tick(11, 695, 'Q15bii eddies and crossing flow lines')
_rt(12, 3, 'Q15biii laminar against turbulent comparison')
_rt(12, 6, 'Q15biv particle does not keep moving downwards')
# Q16 (11): sledge arrows grouped, acceleration, forces, power
tick(13, 278, 'Q16a friction and normal contact arrows grouped')
tick(13, 360, 'Q16a weight arrow vertical')
_rt(13, 2, 'Q16bi use of equations of motion substitution')
_rt(13, 3, 'Q16bi acceleration value about 1')
_rt(13, 6, 'Q16bii use of resultant force equals m a substitution')
row_tick(13, 776.71, 'Q16bii resultant force value')
_rt(14, 0, 'Q16ci resolve force with cos 20')
row_tick(14, 334.6, 'Q16ci resistive force value')
_rt(14, 8, 'Q16cii use of work equals force times distance')
_rt(14, 10, 'Q16cii use of power equals work over time')
row_tick(14, 541.62, 'Q16cii power value')
# Q17 (11): components, flight, kinetic energy, losses
_rt(15, 1, 'Q17ai horizontal component value about 5')
_rt(15, 3, 'Q17aii vertical component value about 6')
_rt(15, 5, 'Q17aiii use of v equals u plus a t substitution')
_rt(15, 7, 'Q17aiii time of flight doubled')
_rt(15, 9, 'Q17aiii use of distance equals speed times time')
row_tick(15, 780.15, 'Q17aiii horizontal distance value')
_rt(16, 2, 'Q17bi use of kinetic energy equals half m v squared')
row_tick(16, 235.91, 'Q17bi kinetic energy value')
_rt(16, 5, 'Q17bii maximum speed not all fluid at that speed')
_rt(16, 6, 'Q17biii air resistance loses energy')
_rt(16, 8, 'Q17biii true initial speed greater')
# Q18 (15): Hooke law, stiffness, strain energy, Slinky fall
_rt(17, 0, 'Q18ai straight line constant gradient')
_rt(17, 1, 'Q18ai extension proportional to force')
_rt(17, 4, 'Q18aii stiffness equals force over extension')
_rt(17, 7, 'Q18aii substitution of force over extension')
_rt(17, 8, 'Q18aii stiffness value about 0.7 as required')
_rt(18, 0, 'Q18aiii use of strain energy equals half F dx')
_rt(18, 2, 'Q18aiii correct extension identified')
row_tick(18, 296.45, 'Q18aiii strain energy value')
_rt(18, 6, 'Q18bi top coils support coils below')
_rt(18, 7, 'Q18bi greater force on top coils')
tick(18, 500, 'Q18bii centre of gravity below centre above bottom')
_rt(19, 0, 'Q18biiiA ball acted on by weight alone')
_rt(19, 2, 'Q18biiiA top coils weight and elastic force')
_rt(19, 4, 'Q18biiiA resultant force and acceleration greater')
_rt(19, 7, 'Q18biiiB bottom coils forces stay balanced')

print('margin mark ticks', len(TICKS))
assert len(TICKS) == 70, 'Section B ticks must mark all 70 marks, no MCQ ticks'
assert all(_pg >= 6 for _pg, _y, _tag in TICKS), 'tick on an MCQ page'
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
