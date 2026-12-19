"""
WPH11/01 January 2021 (P65800A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson mark scheme
(WPH11_01_2101_MS) with the examiner report (WPH11_01_2101_ER) informing
emphasis and structure only.  No wording is copied from any existing
solved paper.  Machinery (ink helpers, stacked fractions, guards) follows
the January 2020 linked generator; geometry was surveyed fresh from this
question paper.  Sources are the official Pearson files fetched by
fetch_sources_wph11_2021jan.py (que/msc/pef 20210304).

Rubric: structure and link MS points, state implied steps, explicit
conclusions, plain candidate language only, commas near-zero and never
before so, varied sentence rhythm, clause per dotted row with surplus
rows spread, stacked fractions, one relation per line.  Q15 is the
starred six-mark explain answer and is staged by stage of the fall.
Examiner-report emphasis: both Newton third law forces named in Q14(b),
resultant force in Q14(c), work done by what in Q15, and explicit final
comparisons in Q13(b) and Q18(c)(ii).

Tick retrofit (Jan 2014 standard, commit 39fa47f on
feat/wph01-2014jan-linked, as applied to Jan 2020 in 04fb38b).  Small
blue ticks in the right margin at x 541.5 to 548.5, clear of the printed
border, Section B only and no MCQ ticks.  One tick where each of the 70
Section B marks lands, at the line or diagram feature that completes the
mark.  Answer wording and layout are unchanged by the retrofit.
"""
import math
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

SRC = '/home/z/my-project/work/sources/wph11-2021-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2021-jan-ms.pdf'
ERF = '/home/z/my-project/work/sources/wph11-2021-jan-er.pdf'
OUT = '/home/z/my-project/download/wph11-2021-jan-solved-linked.pdf'

INK = HS.INK_RGB                 # #142985 dark pen blue, one colour for all ink
RIGHT = 553.0                    # printed dotted rows end at 550.1 to 552.2 (surveyed)

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
er_doc = fitz.open(ERF)
F = fitz.Font(fontfile=PAT)      # Patrick Hand, the handwriting ink
G = fitz.Font(fontfile=WKMED)    # WenKai Medium, fallback for Greek/math glyphs

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
_all_er = ''.join(p.get_text() for p in er_doc)
assert 'P65800A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Friday 8 January 2021' in _all_qp
assert 'Mechanics and materials' in _all_qp
assert 'WPH11_01_2101_MS' in _all_ms, 'wrong MS, WPH11_01_2101_MS expected'
assert 'WPH11_01_2101_ER' in _all_er, 'wrong ER, WPH11_01_2101_ER expected'
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 14 and len(er_doc) == 18, \
    (len(doc), len(ms_doc), len(er_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 5, 12: 6, 13: 8, 14: 11, 15: 6, 16: 15, 17: 8, 18: 11}
PARTS = {11: (2, 3), 12: (3, 3), 13: (3, 5), 14: (4, 2, 2, 3), 15: (6,),
         16: (1, 3, 4, 3, 4), 17: (2, 6), 18: (2, 3, 1, 5)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'C', 3: 'D', 4: 'B', 5: 'C', 6: 'A', 7: 'C', 8: 'C',
          9: 'B', 10: 'C'}
# MCQ independent checks
assert 25 ** 2 / 40 == 15.625                       # Q1 option C form
assert abs(2 * 3 - 5 * 2 + 4) < 1e-9                # Q6 total momentum -4
assert abs(8400e3 * 1000 / 70e6 - 120) < 1e-9      # Q10 time 120 s
# Q11 centre of gravity 1.1 m from pivot on the 650 N side
x11 = (950 * 0.90 - 250 * 1.1) / 650
assert abs(x11 - 0.8923) < 1e-3 and round(x11, 2) == 0.89
# Q12
dh12 = 0.51 * math.sin(math.radians(30))
p12 = 72 * 9.81 * dh12
assert abs(dh12 - 0.255) < 1e-9 and round(p12) == 180
assert round(15 * 180 / 0.78) == 3462 and round(15 * 180 / 0.78, -2) == 3500
# Q13
uv13 = math.sqrt(2 * 9.81 * 5.0)
u13 = uv13 / math.sin(math.radians(35))
assert round(uv13, 1) == 9.9 and round(u13, 1) == 17.3
uh13 = 17.0 * math.cos(math.radians(35))
t13 = 22.0 / uh13
uv13b = 17.0 * math.sin(math.radians(35))
h13 = uv13b * t13 - 0.5 * 9.81 * t13 ** 2
assert round(uh13, 1) == 13.9 and round(t13, 2) == 1.58
assert round(uv13b, 2) == 9.75 and round(h13, 1) == 3.2 and h13 > 3.00
# Q14
v14 = (300 / 1030) / (math.pi * 0.050 ** 2)
assert round(300 / 1030, 3) == 0.291
assert abs(math.pi * 0.050 ** 2 - 7.854e-3) < 1e-6
assert round(v14, 1) == 37.1 and round(300 * 37.1, -3) == 11000
# Q16 graph readings inside MS windows
assert 1.15e11 <= 1200e6 / 0.010 <= 1.25e11
a16 = math.pi * (2.525e-3) ** 2
f16 = 1280e6 * a16
assert abs(a16 - 2.00e-5) / 2.00e-5 < 0.01 and round(f16 / 1e4, 1) == 2.6
assert 60 <= 31 * 2 <= 64                            # area 62 MJ m-3
assert abs(0.40 * 2.0e-5 - 8.0e-6) < 1e-12
assert abs(62e6 * 8.0e-6 - 496) < 1 and 480 <= 496 <= 520
# Q17
k17 = 15 / 8.0
w17 = 0.55 * 9.81
th17 = math.degrees(math.atan(w17 / 8.5))
f17 = math.hypot(8.5, w17)
dx17 = f17 / k17
assert round(k17, 1) == 1.9 and round(w17, 1) == 5.4
assert round(th17) == 32 and round(f17, 1) == 10.1 and round(dx17, 1) == 5.4
# Q18
v18 = 4 / 3 * math.pi * (2.00e-3) ** 3
u18 = 930 * v18 * 9.81
d18 = u18 - 1.05e-5
vel18 = d18 / (6 * math.pi * 4.90e-2 * 2.00e-3)
vr18 = 10 * 4.90e-2 / (930 * 4.00e-3)
assert abs(v18 - 3.35e-8) / 3.35e-8 < 0.01
assert round(u18 / 1e-4, 2) == 3.06 and round((3.06e-4 - 1.05e-5) / 1e-4, 2) == 2.96
assert round(vel18, 2) == 0.16 and round(vr18, 2) == 0.13 and vel18 > vr18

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
HARD_ROWS = {
    7: [446.49, 474.67, 502.84, 531.02, 559.19],
    8: [387.42, 415.59, 443.77, 471.94, 500.12,
        602.28, 630.46, 658.63, 686.81, 714.99],
    9: [276.68, 304.86, 333.04, 361.21, 389.39, 417.57],
    10: [315.02, 343.2, 371.37, 399.55, 427.73, 455.9, 484.08, 512.25,
         540.43, 568.61, 596.78, 624.96, 653.13, 681.31],
    11: [523.02, 551.2, 579.37, 607.55, 635.72, 663.9, 692.08, 720.25],
    12: [126.86, 155.03, 183.21,
         301.5, 329.68, 357.86, 386.03,
         542.13, 570.31, 598.48, 626.66, 654.84, 683.01, 711.19],
    14: [126.86, 155.03, 183.21, 211.38, 239.56, 267.74, 295.91, 324.09,
         352.26, 380.44, 408.62, 436.79, 464.97, 493.14, 521.32, 549.5,
         577.67, 605.85, 634.02, 662.2, 690.38],
    15: [160.81],
    16: [112.86, 141.03, 169.21, 197.38, 225.56,
         343.85, 372.03, 400.2, 428.38, 456.55, 484.73],
    17: [275.33, 303.51, 331.68, 359.86, 388.04, 416.21,
         506.33, 534.5, 562.68, 590.86, 619.03, 647.21, 675.38],
    19: [515.43, 543.61, 571.78],
    20: [136.85, 165.02, 193.2, 221.37, 249.55, 277.73, 305.9, 334.08,
         362.25, 390.43, 418.61, 446.78],
    21: [409.45, 437.63, 465.8, 493.98, 522.15, 550.33,
         664.42, 692.6, 720.77],
    22: [243.34, 271.51, 299.69, 327.87, 356.04, 384.22, 412.39, 440.57,
         468.75, 496.92],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {7: [587.36], 8: [743.15], 12: [211.38], 16: [253.72, 512.89],
              17: [703.54], 20: [474.92, 503.1]}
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
    # page, x0, tops, answer idx, note (fresh from MS key and wrong-option reasons)
    (1, 60.6, [230.5, 278.5, 326.5, 374.5], 2,
     'Final speed is zero so 0 = 25\u00b2 \u2212 2 \u00d7 a \u00d7 20 and C follows. '
     'D misses the factor of two in the distance term.'),
    (1, 60.6, [518.5, 542.5, 566.5, 590.5], 2,
     'Energy dissipated is loss of gravitational potential energy minus gain of '
     'kinetic energy so C is correct. A leaves out the kinetic energy.'),
    (2, 65.1, [434.5, 458.5, 482.5, 506.5], 3,
     'Gradient of the velocity graph is acceleration. Acceleration is positive and '
     'growing so the velocity graph gets steeper and D is correct.'),
    (3, 60.6, [170.5, 194.5, 218.5, 242.5], 1,
     'Distance fallen is half g t squared so 2s divided by t squared gives g. '
     'So B has gradient g and A has gradient half g.'),
    (3, 60.6, [362.5, 386.5, 410.5, 434.5], 2,
     'A longer wire is less stiff so stiffness changes and C is correct. '
     'Breaking stress and density and Young modulus are material properties.'),
    (3, 60.6, [578.5, 602.5, 626.5, 650.5], 0,
     'Take right as positive so total momentum is 2 \u00d7 3 \u2212 5 \u00d7 2 = \u22124. '
     'Momentum is conserved so the total stays 4 kg m s\u207b\u00b9 to the left and A is correct.'),
    (4, 65.1, [374.5, 398.5, 422.5, 446.5], 2,
     'The ball bearing needs distance in the oil to reach terminal velocity before '
     'timing starts. So time from X to Y and C is correct.'),
    (5, 60.6, [86.5, 110.5, 134.5, 158.5], 2,
     'Momentum has direction as well as size so momentum is a vector and C is correct. '
     'Density and kinetic energy and viscosity are scalars.'),
    (5, 60.6, [242.5, 266.5, 290.5, 314.5], 1,
     'A third law pair acts on two different bodies so B is the statement that is not '
     'correct. The forces are equal and opposite and of the same type.'),
    (5, 60.6, [458.5, 506.5, 554.5, 602.5], 2,
     'Work done is force times distance and time is work done divided by power. '
     'So C gives 120 s and the other rows mix up the powers of ten.'),
]
CROSSES = []
for _i, (pno, bx, tops, idx, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + MCQ_CENTRE_OFF, tops[idx] + MCQ_CENTRE_OFF
    mcq_mark(pno, cx, cy)
    CROSSES.append((_i, pno + 1, 'ABCD'[idx], round(cx, 1), round(cy, 1)))
    note_at(pno, 300, clear_baseline(pno, 300, tops[0] - 6, NOTE), note)
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B
# =====================================================================

# ---- p8 / Q11 (5): forces on plank drawn on printed diagram, moments ----
p = 7
# plank line y=282.3 from x=180 to 421; pivot x=233; people at x=188 and 278;
# centre of plank x=300.  MS has no separate drawing, so blue ink goes on
# the printed diagram (June 2020 exception) with labels.
arrow(doc[p], 188, 248, 188, 280)          # 950 N person downwards
arrow(doc[p], 278, 248, 278, 280)          # 650 N person downwards
arrow(doc[p], 300, 248, 300, 280)          # plank weight at centre
arrow(doc[p], 233, 332, 233, 313)          # reaction upwards at pivot
ink_at(p, 196, 252, [t_('950 N')], size=NOTE, tag='Q11a1')
ink_at(p, 240, 252, [t_('650 N')], size=NOTE, tag='Q11a2')
ink_at(p, 308, 252, [t_('250 N')], size=NOTE, tag='Q11a3')
ink_at(p, 241, 330, [t_('reaction')], size=NOTE, tag='Q11a4')
note_at(p, 255, 405, '(clockwise moments balance anticlockwise)')
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('moment = F x')], tag='Q11b1')
ink_line(p, R[1], [t_('Centre of gravity of the plank is 1.1 m from the pivot.')],
         tag='Q11b2')
ink_line(p, R[2], [t_('950 × 0.90 = 250 × 1.1 + 650x')], tag='Q11b3')
ink_line(p, R[3], [t_('650x = 855 − 275 = 580')], tag='Q11b4')
ink_line(p, R[4], [t_('x = '), fr([t_('580')], [t_('650')]), t_(' = 0.89 m')],
         tag='Q11b5')
tail_write(p, 587.36, [t_('0.89 m')], tag='Q11-tail')

# ---- p9 / Q12 (6): moving walkway power and efficiency ----
p = 8
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Height gained each second is 0.51 sin 30° m.')], tag='Q12a1')
ink_line(p, R[1], [t_('Δh = 0.51 × 0.50 = 0.255 m each second')], tag='Q12a2')
ink_line(p, R[2], [t_('ΔE'), sub('grav'), t_(' = mgΔh')], tag='Q12a3')
ink_line(p, R[3], [t_('ΔE'), sub('grav'),
                   t_(' = 72 × 9.81 × 0.255 = 180 J each second')], tag='Q12a4')
ink_line(p, R[4], [t_('So the rate of doing work is 180 W and this is about 200 W.')],
         tag='Q12a5')
ink_line(p, R[5], [t_('Useful power output is 15 × 180 = 2700 W.')], tag='Q12b1')
ink_line(p, R[6], [t_('efficiency = '),
                   fr([t_('useful power output')], [t_('total power input')])],
         tag='Q12b2')
ink_line(p, R[8], [t_('0.78 = '), fr([t_('2700 W')], [t_('power input')])],
         tag='Q12b3')
ink_line(p, R[9], [t_('power input = '), fr([t_('2700')], [t_('0.78')]),
                   t_(' = 3500 W')], tag='Q12b4')
tail_write(p, 743.15, [t_('3500 W')], tag='Q12-tail')

# ---- p10-11 / Q13 (8): projectile ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('At the maximum height the vertical velocity is zero.')],
         tag='Q13a1')
ink_line(p, R[1], [t_('v'), sup('2'), t_(' = u'), sub('V'), sup('2'),
                   t_(' + 2as')], tag='Q13a2')
ink_line(p, R[2], [t_('0 = u'), sub('V'), sup('2'),
                   t_(' − 2 × 9.81 × 5.0')], tag='Q13a3')
ink_line(p, R[3], [t_('u'), sub('V'), t_(' = 9.9 m s'), sup('−1')], tag='Q13a4')
ink_line(p, R[4], [t_('u'), sub('V'), t_(' = u sin 35°')], tag='Q13a5')
ink_line(p, R[5], [t_('u = '), fr([t_('9.9')], [t_('sin 35°')]),
                   t_(' = 17.3 m s'), sup('−1'),
                   t_(' so about 17 m s'), sup('−1'), t_('.')], tag='Q13a6')
p = 10
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('u'), sub('H'), t_(' = u cos 35°')], tag='Q13b1')
ink_line(p, R[1], [t_('u'), sub('H'),
                   t_(' = 17.0 × cos 35° = 13.9 m s'), sup('−1')], tag='Q13b2')
ink_line(p, R[2], [t_('t = '), fr([t_('s')], [t_('u'), sub('H')])], tag='Q13b3')
ink_line(p, R[3], [t_('t = '), fr([t_('22.0 m')], [t_('13.9 m s'), sup('−1')]),
                   t_(' = 1.58 s')], tag='Q13b4')
ink_line(p, R[5], [t_('u'), sub('V'), t_(' = u sin 35°')], tag='Q13b5')
ink_line(p, R[6], [t_('u'), sub('V'),
                   t_(' = 17.0 × sin 35° = 9.75 m s'), sup('−1')], tag='Q13b6')
ink_line(p, R[7], [t_('s = u'), sub('V'), t_('t + '), HALF, t_('at'), sup('2')],
         tag='Q13b7')
ink_line(p, R[8], [t_('height = 9.75 × 1.58 − '), HALF,
                   t_(' × 9.81 × 1.58'), sup('2')], tag='Q13b8')
ink_line(p, R[10], [t_('height = 3.2 m')], tag='Q13b9')
ink_line(p, R[12], [t_('3.2 m is more than 3.00 m so the speed is sufficient to score.')],
         tag='Q13b10')

# ---- p12-13 / Q14 (11): fireboat ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ρ = '), fr([t_('m')], [t_('V')])], tag='Q14ai1')
ink_line(p, R[1], [t_('Volume pumped each second = '),
                   fr([t_('300 kg')], [t_('1030 kg m'), sup('−3')]),
                   t_(' = 0.291 m'), sup('3'), t_(' s'), sup('−1')], tag='Q14ai2')
ink_line(p, R[3], [t_('A = πr'), sup('2')], tag='Q14ai3')
ink_line(p, R[4], [t_('A = π × 0.050'), sup('2'), t_(' = 7.85 × 10'),
                   sup('−3'), t_(' m'), sup('2')], tag='Q14ai4')
ink_line(p, R[5], [t_('Volume each second = A × speed')], tag='Q14ai5')
ink_line(p, R[6], [t_('speed = '),
                   fr([t_('0.291 m'), sup('3'), t_(' s'), sup('−1')],
                      [t_('7.85 × 10'), sup('−3'), t_(' m'), sup('2')]),
                   t_(' = 37.1 m s'), sup('−1')], tag='Q14ai6')
ink_line(p, R[7], [t_('So the speed is about 37 m s'), sup('−1'), t_('.')],
         tag='Q14ai7')
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('p = mv')], tag='Q14aii1')
ink_line(p, R[1], [t_('Momentum given to water each second is 300 × 37.1.')],
         tag='Q14aii2')
ink_line(p, R[2], [t_('Rate of change of momentum = 1.1 × 10'), sup('4'),
                   t_(' kg m s'), sup('−2')], tag='Q14aii3')
tail_write(p, 211.38, [t_('1.1 × 10'), sup('4'), t_(' N')], tag='Q14-tail')
ink_line(p, R[3], [t_('The pump pushes the water forwards.')], tag='Q14b1')
ink_line(p, R[4], [t_('So the pump applies a forward force to the water.')],
         tag='Q14b2')
ink_line(p, R[5], [t_('By Newton’s third law the water applies an equal force')],
         tag='Q14b3')
ink_line(p, R[6], [t_('backwards on the pump so the force on the pump is backwards.')],
         tag='Q14b4')
ink_line(p, R[7], [t_('The engine gives a constant forward force and drag acts backwards.')],
         tag='Q14c1')
ink_line(p, R[8], [t_('At first these forces balance so the speed is constant.')],
         tag='Q14c2')
ink_line(p, R[9], [t_('Turning on the pump adds a backward force on the boat.')],
         tag='Q14c3')
ink_line(p, R[10], [t_('So there is a resultant force backwards and the boat slows down.')],
         tag='Q14c4')
ink_line(p, R[11], [t_('Drag becomes smaller as the boat slows down.')], tag='Q14c5')
ink_line(p, R[12], [t_('Drag falls until the forward force balances drag and the pump force.')],
         tag='Q14c6')
ink_line(p, R[13], [t_('Therefore, the boat then moves at a lower constant speed.')],
         tag='Q14c7')

# ---- p15 / Q15 (6, starred): bungee, staged by stage of the fall ----
p = 14
STAGES15 = [
    'Stage 1. The cord is not stretching yet and the jumper is in free fall. '
    'Weight does work on the jumper so kinetic energy increases and the jumper speeds up.',
    'Stage 2. The cord starts to stretch so work is done on the cord as well. '
    'Kinetic energy still increases but at a decreasing rate because some of the work '
    'done by weight is now stretching the cord.',
    'Stage 3. The cord stretches further and work is done on the cord at a greater rate '
    'than weight does work on the jumper. So kinetic energy decreases until the jumper '
    'is momentarily at rest.',
    'Overall, the total work done by weight is then equal to the work done stretching '
    'the cord.',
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

# ---- p16-18 / Q16 (15): titanium alloy ----
p = 15
ink_line(p, HARD_ROWS[p][0], [t_('Micrometer screw gauge')], tag='Q16a')
# graph guides on printed graph: axes origin (157, 602), strain 0.01 at
# x=214, stress 1200 MPa at y=262.  Dashed extension of straight section.
dash(doc[p], 157, 602, 214, 262, width=1.1)
dash(doc[p], 214, 602, 214, 262, width=0.8)
dash(doc[p], 157, 262, 214, 262, width=0.8)
note_at(p, 230, 300, '(straight section extended to strain 0.01)')
note_at(p, 160, 680, '(about 31 large squares counted under the curve)')
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Young modulus is the gradient of the straight section.')],
         tag='Q16bi1')
ink_line(p, R[1], [t_('Extending the straight section gives 1200 MPa at strain 0.010.')],
         tag='Q16bi2')
ink_line(p, R[3], [t_('gradient = '),
                   fr([t_('1200 × 10'), sup('6'), t_(' Pa')], [t_('0.010')])],
         tag='Q16bi3')
ink_line(p, R[4], [t_('E = 1.2 × 10'), sup('11'), t_(' Pa')], tag='Q16bi4')
tail_write(p, 253.72, [t_('1.2 × 10'), sup('11'), t_(' Pa')], tag='Q16bi-tail')
ink_line(p, R[5], [t_('Breaking stress at B is about 1280 MPa.')], tag='Q16bii1')
ink_line(p, R[6], [t_('A = πr'), sup('2')], tag='Q16bii2')
ink_line(p, R[7], [t_('A = π × (2.525 × 10'), sup('−3'), t_(')'), sup('2'),
                   t_(' = 2.00 × 10'), sup('−5'), t_(' m'), sup('2')],
         tag='Q16bii3')
ink_line(p, R[8], [t_('σ = '), fr([t_('F')], [t_('A')])], tag='Q16bii4')
ink_line(p, R[9], [t_('F = σA')], tag='Q16bii5')
ink_line(p, R[10], [t_('F = 1280 × 10'), sup('6'), t_(' × 2.00 × 10'),
                    sup('−5'), t_(' = 2.6 × 10'), sup('4'), t_(' N')],
         tag='Q16bii6')
tail_write(p, 512.89, [t_('2.6 × 10'), sup('4'), t_(' N')], tag='Q16bii-tail')
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Area under the graph = '), HALF, t_('σε')], tag='Q16biii1')
ink_line(p, R[1], [t_('σ = '), fr([t_('F')], [t_('A')]),
                   t_(' and ε = '), fr([t_('Δx')], [t_('x')])], tag='Q16biii2')
ink_line(p, R[2], [t_('Area = '), HALF, t_(' × '), fr([t_('F')], [t_('A')]),
                   t_(' × '), fr([t_('Δx')], [t_('x')])], tag='Q16biii3')
ink_line(p, R[3], [t_('Area = '),
                   fr([HALF, t_('FΔx')], [t_('Ax')])], tag='Q16biii4')
ink_line(p, R[4], [t_('ΔW = '), HALF, t_('FΔx and V = Ax')], tag='Q16biii5')
ink_line(p, R[5], [t_('So area = '), fr([t_('ΔW')], [t_('V')]),
                   t_(' and this is work done per unit volume.')],
         tag='Q16biii6')
ink_line(p, R[6], [t_('One large square is 200 × 10'), sup('6'),
                   t_(' × 0.01 = 2 × 10'), sup('6'), t_(' J m'), sup('−3')],
         tag='Q16biv1')
ink_line(p, R[7], [t_('Area under the graph is about 31 large squares.')],
         tag='Q16biv2')
ink_line(p, R[8], [t_('Area = 31 × 2 × 10'), sup('6'), t_(' = 62 × 10'),
                   sup('6'), t_(' J m'), sup('−3')], tag='Q16biv3')
ink_line(p, R[9], [t_('V = Ax')], tag='Q16biv4')
ink_line(p, R[10], [t_('V = 2.00 × 10'), sup('−5'), t_(' × 0.40 = 8.0 × 10'),
                    sup('−6'), t_(' m'), sup('3')], tag='Q16biv5')
ink_line(p, R[12], [t_('Work = 62 × 10'), sup('6'), t_(' × 8.0 × 10'),
                    sup('−6'), t_(' = 500 J')], tag='Q16biv6')
tail_write(p, 703.54, [t_('500 J')], tag='Q16biv-tail')

# ---- p20-21 / Q17 (8): force meter spring ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ΔF = kΔx')], tag='Q17a1')
ink_line(p, R[1], [t_('k = '), fr([t_('15 N')], [t_('8.0 cm')]),
                   t_(' = 1.9 N cm'), sup('−1')], tag='Q17a2')
ink_line(p, R[2], [t_('So the stiffness is about 2 N cm'), sup('−1'), t_('.')],
         tag='Q17a3')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('W = mg')], tag='Q17b1')
ink_line(p, R[1], [t_('W = 0.55 × 9.81 = 5.4 N')], tag='Q17b2')
ink_line(p, R[2], [t_('Weight acts downwards and P acts horizontally so the')],
         tag='Q17b3')
ink_line(p, R[3], [t_('upper string force F is the hypotenuse of the force triangle.')],
         tag='Q17b4')
ink_line(p, R[4], [t_('tan θ = '), fr([t_('W')], [t_('P')])], tag='Q17b5')
ink_line(p, R[5], [t_('tan θ = '), fr([t_('5.4')], [t_('8.5')]),
                   t_(' so θ = 32°')], tag='Q17b6')
ink_line(p, R[7], [t_('F'), sup('2'), t_(' = P'), sup('2'), t_(' + W'), sup('2')],
         tag='Q17b7')
ink_line(p, R[8], [t_('F = '), rt('8.5² + 5.4²'), t_(' = 10.1 N')], tag='Q17b8')
ink_line(p, R[9], [t_('Δx = '), fr([t_('ΔF')], [t_('k')])], tag='Q17b9')
ink_line(p, R[11], [t_('Δx = '), fr([t_('10.1 N')], [t_('1.88 N cm'), sup('−1')]),
                    t_(' = 5.4 cm')], tag='Q17b10')
tail_write(p, 474.92, [t_('32°')], tag='Q17-theta-tail')
tail_write(p, 503.1, [t_('5.4 cm')], tag='Q17-dx-tail')

# ---- p22-23 / Q18 (11): bead in oil ----
p = 21
# bead centre (298, 226), printed upthrust arrow upwards.  MS has no
# separate drawing, so blue ink completes the printed diagram.
arrow(doc[p], 290, 232, 290, 262)          # weight, short, downwards
arrow(doc[p], 306, 232, 306, 282)          # drag, longer, downwards
ink_at(p, 252, 258, [t_('weight')], size=NOTE, tag='Q18a1')
ink_at(p, 314, 272, [t_('drag')], size=NOTE, tag='Q18a2')
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('V = '), fr([t_('4')], [t_('3')]), t_('πr'), sup('3')],
         tag='Q18b1')
ink_line(p, R[1], [t_('V = '), fr([t_('4')], [t_('3')]),
                   t_(' × π × (2.00 × 10'), sup('−3'), t_(')'), sup('3'),
                   t_(' = 3.35 × 10'), sup('−8'), t_(' m'), sup('3')],
         tag='Q18b2')
ink_line(p, R[2], [t_('Upthrust is the weight of oil displaced by the bead.')],
         tag='Q18b3')
ink_line(p, R[4], [t_('Upthrust = 930 × 3.35 × 10'), sup('−8'),
                   t_(' × 9.81')], tag='Q18b4')
ink_line(p, R[5], [t_('Upthrust = 3.06 × 10'), sup('−4'),
                   t_(' N so about 3.1 × 10'), sup('−4'), t_(' N.')],
         tag='Q18b5')
ink_line(p, R[7], [t_('The flow around the bead must be laminar and not turbulent.')],
         tag='Q18ci')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Velocity is constant so the forces on the bead balance.')],
         tag='Q18cii1')
ink_line(p, R[1], [t_('D = U − W')], tag='Q18cii2')
ink_line(p, R[2], [t_('D = 3.06 × 10'), sup('−4'), t_(' − 1.05 × 10'),
                   sup('−5'), t_(' = 2.96 × 10'), sup('−4'), t_(' N')],
         tag='Q18cii3')
ink_line(p, R[3], [t_('F = 6πηrv')], tag='Q18cii4')
ink_line(p, R[4], [t_('v = '),
                   fr([t_('2.96 × 10'), sup('−4')],
                      [t_('6π × 4.90 × 10'), sup('−2'),
                       t_(' × 2.00 × 10'), sup('−3')])], tag='Q18cii5')
ink_line(p, R[5], [t_('v = 0.16 m s'), sup('−1')], tag='Q18cii6')
ink_line(p, R[6], [t_('v'), sub('R'), t_(' = '),
                   fr([t_('10 × 4.90 × 10'), sup('−2')],
                      [t_('930 × 4.00 × 10'), sup('−3')])], tag='Q18cii7')
ink_line(p, R[7], [t_('v'), sub('R'), t_(' = 0.13 m s'), sup('−1')],
         tag='Q18cii8')
ink_line(p, R[8], [t_('v is greater than v'), sub('R'),
                   t_(' so the bead moves too fast.')], tag='Q18cii9')
ink_line(p, R[9], [t_('Therefore, Stokes’ law cannot be applied to this bead.')],
         tag='Q18cii10')

# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature, or stagger a grouped
# mark (Q15 stage 1, where kinetic energy increasing and work done by
# weight complete on the same line).  Q15 is the starred six-marker:
# six indicative-content points are ticked where each completes, as in
# Jan 2020 Q14.  The MS caps the final mark at 4 indicative marks plus
# 2 linkage marks, so these six ticks show the points that secure full
# marks rather than six separate indicative marks.  The overall
# work equality line is the MS alternative to the stage 3 greater-rate
# point and is not ticked separately.  Q12 follows the first MS route
# (gravitational energy), not the alternative work route.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (5): diagram forces, then moments
tick(7, 265, 'Q11a three downward forces')
tick(7, 322, 'Q11a reaction up')
_rt(7, 0, 'Q11b moment F x')
_rt(7, 2, 'Q11b principle of moments')
_rt(7, 4, 'Q11b x value')
# Q12 (6): power, then efficiency
_rt(8, 1, 'Q12a trig height gained')
_rt(8, 2, 'Q12a grav energy equation')
_rt(8, 4, 'Q12a power 180 about 200')
_rt(8, 5, 'Q12b useful power output')
_rt(8, 6, 'Q12b efficiency equation')
_rt(8, 9, 'Q12b power input')
# Q13 (8): projectile speed, then height at the goal
_rt(9, 1, 'Q13a v squared equation')
_rt(9, 4, 'Q13a vertical component')
_rt(9, 5, 'Q13a speed value')
_rt(10, 1, 'Q13b horizontal component')
_rt(10, 3, 'Q13b time value')
_rt(10, 8, 'Q13b vertical displacement use')
_rt(10, 10, 'Q13b height value')
_rt(10, 12, 'Q13b comparison conclusion')
# Q14 (11): jet speed, momentum rate, third law, boat motion
_rt(11, 1, 'Q14ai volume from density')
_rt(11, 4, 'Q14ai area value')
_rt(11, 5, 'Q14ai volume area speed')
_rt(11, 6, 'Q14ai speed value')
_rt(12, 0, 'Q14aii p mv')
_rt(12, 2, 'Q14aii momentum rate')
_rt(12, 4, 'Q14b pump force on water')
_rt(12, 6, 'Q14b water force backwards')
_rt(12, 8, 'Q14c drag balances forward force')
_rt(12, 10, 'Q14c resultant backwards slows')
_rt(12, 12, 'Q14c drag falls to balance again')
# Q15 (6): starred explain, indicative points by stage
_rt(14, 1, 'Q15 stage 1 kinetic energy increasing')
tick(14, HARD_ROWS[14][1] + 4.0, 'Q15 stage 1 work done by weight')
_rt(14, 5, 'Q15 stage 2 kinetic energy increasing slower')
_rt(14, 6, 'Q15 stage 2 work done on cord')
_rt(14, 10, 'Q15 stage 3 work on cord greater rate')
_rt(14, 11, 'Q15 stage 3 kinetic energy decreasing')
# Q16 (15): micrometer, Young modulus, breaking force, area meaning, energy
_rt(15, 0, 'Q16a micrometer')
_rt(16, 1, 'Q16bi linear section reading')
_rt(16, 3, 'Q16bi gradient attempt')
_rt(16, 4, 'Q16bi Young modulus value')
_rt(16, 5, 'Q16bii breaking stress')
_rt(16, 7, 'Q16bii area value')
_rt(16, 9, 'Q16bii force stress area')
_rt(16, 10, 'Q16bii force value')
_rt(17, 0, 'Q16biii area half stress strain')
_rt(17, 2, 'Q16biii force extension substitution')
_rt(17, 5, 'Q16biii work per unit volume')
_rt(17, 7, 'Q16biv squares counted')
_rt(17, 8, 'Q16biv area value')
_rt(17, 10, 'Q16biv volume value')
_rt(17, 12, 'Q16biv work value')
# Q17 (8): stiffness, then force triangle and extension
_rt(19, 0, 'Q17a force stiffness extension')
_rt(19, 1, 'Q17a stiffness value')
_rt(20, 1, 'Q17b weight value')
_rt(20, 5, 'Q17b trig angle')
_rt(20, 6, 'Q17b angle value')
_rt(20, 8, 'Q17b Pythagoras force value')
_rt(20, 9, 'Q17b extension equation')
_rt(20, 11, 'Q17b extension value')
# Q18 (11): bead forces, upthrust, laminar, Stokes comparison
tick(21, 255, 'Q18a weight down')
tick(21, 275, 'Q18a drag down')
_rt(21, 1, 'Q18b volume value')
_rt(21, 4, 'Q18b displaced weight substitution')
_rt(21, 5, 'Q18b upthrust value')
_rt(21, 7, 'Q18ci laminar flow')
_rt(22, 1, 'Q18cii drag upthrust weight')
_rt(22, 3, 'Q18cii Stokes equation')
_rt(22, 5, 'Q18cii velocity value')
_rt(22, 7, 'Q18cii limiting velocity value')
_rt(22, 9, 'Q18cii comparison conclusion')

print('margin mark ticks', len(TICKS))
assert len(TICKS) == 70, 'Section B ticks must mark all 70 marks, no MCQ ticks'
assert all(_pg >= 8 for _pg, _y, _tag in TICKS), 'tick on an MCQ page'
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
