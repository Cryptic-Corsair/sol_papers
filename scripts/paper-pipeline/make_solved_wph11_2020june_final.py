"""
WPH11/01 June 2020 (P62591A) - solved paper generator, final.

Recreation to the January 2020 benchmark standard (user instruction
2026-12-18, updating all Unit 1 papers).  The May/June 2020 series was
cancelled because of Covid.  The paper written for Tuesday 12 May 2020 was
sat on 8 October 2020 by the postponed candidates and published by Pearson
as the October 2020 paper, so the QP used here (P62591A, cover dated
Tuesday 12 May 2020) is the June 2020 paper and the mark scheme is the
October 2020 publication WPH11_01_2010_MS.  Sources are the frozen archive
copies in public/qp and public/ms, staged into work/sources.

Presentation: the house style - Patrick Hand ink 17.5 pt, notes 13 pt,
super/subscripts 11 pt, word spacing +0.12 em (notes +0.10 em), one ink
colour #142985, one relation per line, surplus dotted rows used, MCQ
crosses with margin notes.  Every constant is imported from
house_style.py and none is redefined locally.

New in this recreation (user instruction 2026-12-18): fractions are drawn
as proper stacked fractions (numerator over a rule over denominator at
FRAC_SIZE 12.5 pt) instead of inline a/b or division signs, wherever a
fraction or division appears in the ink.  The benchmark segment renderer
already carried a 'frac' segment type that no ink had ever used.  Its
geometry is kept and verified for the 28.2 pt row pitch (numerator
baseline 9.5 pt above the line baseline, denominator baseline 8.0 pt
below it, rule 3.0 pt above it) and the width, collision and chaining
gates all account for the fraction spans.  Superscripts are never placed
in a denominator, where they would cross the rule.  Units such as
m s^-1 keep the superscript form, as they are not fractions.

Final version (user decision 2026-12-18): identical to the v2 recreation
everywhere except Q14, the 6-mark explain question.  Q14 alone uses the
staged low-comma style: four chronological stages separated by blank
dotted rows, short declarative sentences, one mark-scheme indicative
point per sentence, zero commas, wrapped at the 481 pt cap so a right
margin remains.  Structure follows the examiner report
(WPH11_01_2010_ER): key events tied to graph sections, resultant force
throughout, initial maximum acceleration equal to g anchored first,
second lower terminal velocity explicit last, drag never called
upthrust.  Q18(b), the 6-mark calculation, is unchanged from v2.

Methodology (house standard):
  * answers are the mark-scheme points (WPH11_01_2010_MS) linked with
    because / so / and; nothing self-invented
  * every number is asserted with code before it is written, including
    the rounded form that is printed
  * MCQ double lock: cross centres computed from the printed box rects,
    verified against the rects found in the PDF, letters checked against
    the mark scheme
  * sketches in ink where the paper asks for them (Q16(b) loading graph
    starting from an extension above zero, Q17(a)(i) parabolic flare
    path, Q19(b)(i) tangent and read-off guides on the steel graph).
    The mark scheme carries small versions of the Q16(b) and Q17(a)(i)
    drawings, but both duplicate the printed QP axes and boat, so the
    ink curve is drawn on the printed axes and diagram instead of
    pasting a black raster crop over them.  The shape, start point and
    angle follow the mark scheme wording.
  * one ink colour (dark blue #142985) for everything
  * no em dashes, no en dashes, no colons, no semicolons in the ink

Tick retrofit (Jan 2014 standard, commit 39fa47f on
feat/wph01-2014jan-linked, as applied to Jan 2020 in 04fb38b).  Small
blue ticks in the right margin at x 541.5 to 548.5, clear of the
printed border, Section B only and no MCQ ticks.  One tick where each
of the 70 Section B marks lands, at the line or diagram feature that
completes the mark.  Answer wording and layout are unchanged by the
retrofit, including the commas outside Q14, which stay as they are.
"""
import math
import os
import sys

import fitz

sys.path.insert(0, '/home/z/my-project/scripts/paper-pipeline')
import house_style as HS
from house_style import (BASELINE_UP, FRAC_SIZE, MAIN, MCQ_CENTRE_OFF,
                         MCQ_CROSS_HALF, MCQ_CROSS_WIDTH, NOTE,
                         NOTE_BASELINE_UP, NOTE_GAP, NWS_EM,
                         PATRICK_HAND_TTF as PAT, SSZ, SUB_DN, SUP_UP,
                         TAIL_BASELINE_UP, WENKAI_MEDIUM_TTF as WKMED,
                         WS_EM, chaining_violation)

SRC = '/home/z/my-project/work/sources/wph11-2020-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2020-june-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2020-june-solved-final.pdf'

INK = HS.INK_RGB                 # #142985 dark pen blue, one colour for all ink
RIGHT = 551.0                    # printed dotted rows end at 550.1 (surveyed)

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)      # Patrick Hand, the handwriting ink
G = fitz.Font(fontfile=WKMED)    # WenKai Medium, fallback for Greek/math glyphs

# ---------- identity checks ----------
assert len(doc) == 28, len(doc)
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P62591' in _all_qp and 'WPH11/01' in _all_qp
assert 'Tuesday 12 May 2020' in _all_qp
assert 'Unit 1: Mechanics and Materials' in _all_qp
assert 'The total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert 'Mark Scheme (Results)' in _all_ms and 'October 2020' in _all_ms
assert 'WPH11_01_2010_MS' in _all_ms and 'Mechanics and Materials' in _all_ms
# zero third-party stamp tokens in the QP that will carry the ink
for _tok in ('www', 'xtremepape', 'shawonnotes', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 7, 12: 5, 13: 6, 14: 6, 15: 8, 16: 9, 17: 9, 18: 9, 19: 11}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
# part marks transcribed from the mark scheme
assert MARKS[11] == 2 + 3 + 2
assert MARKS[12] == 3 + 2
assert MARKS[13] == 3 + 3
assert MARKS[14] == 6
assert MARKS[15] == 2 + 2 + 1 + 1 + 1 + 1
assert MARKS[16] == 1 + 2 + 1 + 1 + 4
assert MARKS[17] == 1 + 3 + 4 + 1
assert MARKS[18] == 3 + 6
assert MARKS[19] == 1 + 3 + 2 + 2 + 3
MS_MCQ = {1: 'C', 2: 'B', 3: 'D', 4: 'B', 5: 'D',
          6: 'D', 7: 'B', 8: 'C', 9: 'B', 10: 'C'}
# Q3  drop 75 - 30 = 45 m, v^2 = 2 g x 45 = 90 g
assert 75 - 30 == 45 and 2 * 45 == 90
# Q4  change in velocity = (+20) - (+50) = -30
assert 20 - 50 == -30
# Q11(a)  P = 32e6 x 65 / (8 x 3600) = 72.2 kW
P11a = 32e6 * 65 / (8 * 3600)
assert abs(P11a - 72222.2) < 1.0 and round(P11a / 1000, 1) == 72.2
# Q11(b)  dW = 2.1e3 x 730e3 = 1.53e9 J, P = 53.2 kW
W11b = 2.1e3 * 730e3
P11b = W11b / (8 * 3600)
assert abs(W11b - 1.533e9) < 1e6 and round(W11b / 1e9, 2) == 1.53
assert round(P11b / 1000, 1) == 53.2
# Q11(c)  efficiency = 53.2 / 72.2 = 0.74
eff11 = 53.2 / 72.2
assert round(eff11, 2) == 0.74 and round(eff11 * 100) == 74
# Q13(b)  moment of weight = 15 x 9.81 x 0.6 = 88.3 N m
M13 = 15 * 9.81 * 0.6
T13 = M13 / (0.8 * math.sin(math.radians(20)))
assert round(M13, 1) == 88.3
assert abs(T13 - 322.7) < 0.5 and round(T13) == 323 and T13 < 350
# Q17(a)(ii)  (u sin 30)^2 = 2 x 9.81 x 42 = 824, u = 57.4
uv17 = math.sqrt(2 * 9.81 * 42)
u17 = uv17 / math.sin(math.radians(30))
assert round(2 * 9.81 * 42) == 824
assert round(uv17, 1) == 28.7 and round(u17, 1) == 57.4 and round(u17) == 57
# Q17(a)(iii)  horizontal component, time of flight, range, visibility
uh17 = 57.4 * math.cos(math.radians(30))
t17 = 2 * uv17 / 9.81
s17 = uh17 * t17
assert round(uh17, 1) == 49.7 and round(t17, 2) == 5.85
assert round(s17) == 291
assert round(8.2 - s17 / 1000, 1) == 7.9 and 8.2 - s17 / 1000 < 8.0
# Q18(a)  momentum conservation
assert abs(0.17 * 1.6 - 0.272) < 1e-9 and abs(0.17 * 0.3 - 0.051) < 1e-9
v18 = (0.272 - 0.051) / 0.035
assert round(v18, 1) == 6.3
# Q18(b)  energy method
Ek18 = 0.5 * 0.035 * 5.0 ** 2
h18 = 0.065 * math.sin(math.radians(30))
Eg18 = 0.035 * 9.81 * h18
W18 = Ek18 - Eg18
F18 = W18 / 0.065
assert round(Ek18, 2) == 0.44 and round(h18, 4) == 0.0325
assert round(Eg18, 3) == 0.011 and round(W18, 2) == 0.43
assert abs(F18 - 6.56) < 0.02 and round(F18, 1) == 6.6
assert round(0.43 / 0.065, 1) == 6.6
# Q19(b)(i)  gradient of steel graph, 300 MPa at strain 0.0020
E19 = 300e6 / 0.0020
assert abs(E19 - 1.5e11) < 1e9 and 1.5e11 <= E19 <= 1.8e11
# Q19(b)(ii)  F = 0.62 x 270 = 167.4 N, stress = 72.8 MPa
F19 = 0.62 * 270
sig19 = F19 / 2.3e-6
assert round(F19, 1) == 167.4
assert round(sig19 / 1e6, 1) == 72.8 and round(167.4 / 2.3, 1) == 72.8
# Q19(b)(iii)  steel extension at strain 0.0005 over 270 m
assert round(0.0005 * 270, 2) == 0.14 and 0.14 < 0.95

# =====================================================================
# ink helpers (handwriting font, per-character fallback to WenKai)
# =====================================================================
PROBLEMS = []
ROWS_USED = set()
INKRECTS = []          # (page, rect) of every drawn sketch, for the record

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
            w += (F if has_glyph('√') else G).text_length('√', size) + hand_len(s, size)
        elif k == 'frac':
            # stacked fraction width: widest of numerator and denominator
            # at FRAC_SIZE, plus 5 pt padding each side of the rule
            w += max(W(s[0], FRAC_SIZE), W(s[1], FRAC_SIZE)) + 10
    return w

def draw_seg(page, x, base, seg, size, color):
    for k, s in seg:
        if isinstance(s, str):
            for ch in s:
                if ord(ch) > 127 and not (has_glyph(ch) or G.has_glyph(ord(ch))):
                    PROBLEMS.append('missing glyph %r in %r' % (ch, s))
        if k == 't':
            x = draw_text(page, x, base, s, size, color)
        elif k == 'sup':
            draw_text(page, x, base - SUP_UP, s, SSZ, color)
            x += hand_len(s, SSZ)
        elif k == 'sub':
            draw_text(page, x, base + SUB_DN, s, SSZ, color)
            x += hand_len(s, SSZ)
        elif k == 'root':
            r = (F if has_glyph('√') else G).text_length('√', size)
            draw_text(page, x, base, '√', size, color)
            page.draw_line((x + r - 2.5, base - 0.79 * size),
                           (x + r + hand_len(s, size) + 2.5, base - 0.79 * size),
                           color=color, width=0.8)
            x += r
            draw_text(page, x, base, s, size, color)
            x += hand_len(s, size)
        elif k == 'frac':
            # proper stacked fraction: numerator centred above the rule,
            # denominator centred below it, both at FRAC_SIZE.  Geometry
            # verified against the 28.2 pt row pitch: the numerator top
            # stays below the previous dotted row and the denominator
            # bottom stays above the next line of ink.
            num, den = s
            nw, dw = W(num, FRAC_SIZE), W(den, FRAC_SIZE)
            bw = max(nw, dw)
            draw_seg(page, x + 5 + (bw - nw) / 2, base - 9.5, num, FRAC_SIZE, color)
            draw_seg(page, x + 5 + (bw - dw) / 2, base + 8.0, den, FRAC_SIZE, color)
            page.draw_line((x + 3.5, base - 3.0), (x + bw + 6.5, base - 3.0),
                           color=color, width=1.0)
            x += bw + 10
    return x

def ink_line(pno, row_y, segs, size=MAIN, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline (BASELINE_UP above)."""
    key = (pno, round(row_y, 2))
    assert key not in ROWS_USED, 'row written twice p%d y=%.2f %s' % (pno + 1, row_y, tag)
    ROWS_USED.add(key)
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
    key = (pno, round(row_y, 2))
    assert key not in ROWS_USED, 'row written twice p%d y=%.2f note' % (pno + 1, row_y)
    ROWS_USED.add(key)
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

def tail_write(pno, tail_y, segs, x=389.0, tag=''):
    """Final value written on the printed dotted tail after the prompt."""
    check_width((str(pno + 1), 'tail %s' % tag), W(segs, MAIN) + x)
    draw_seg(doc[pno], x, tail_y - TAIL_BASELINE_UP, segs, MAIN, INK)

def mcq_mark(pno, cx, cy):
    """Bold cross centred in the printed option box."""
    page = doc[pno]
    a = MCQ_CROSS_HALF
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=MCQ_CROSS_WIDTH)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=MCQ_CROSS_WIDTH)

def dash(page, x0, y0, x1, y1, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=INK, width=width, dashes='[2 2] 0')

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))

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

# dotted rows surveyed fresh from this QP (origin.y), pages 0-based
HARD_ROWS = {
    6: [198.6, 226.77, 254.95, 283.12, 397.22, 425.4, 453.57, 481.75,
        509.93, 538.1, 604.24, 632.42, 660.59, 688.77],
    7: [451.27, 479.44, 507.62, 535.8, 563.97, 592.15,
        672.29, 700.46, 728.64, 756.81],
    9: [603.72, 631.89, 660.07],
    10: [246.75, 274.92, 303.1, 331.27, 359.45, 387.63, 415.8, 443.98],
    11: [328.11, 356.29, 384.46, 412.64, 440.81, 468.99, 497.17, 525.34,
         553.52, 581.69, 609.87, 638.05, 666.22],
    13: [435.67, 463.85, 492.02, 520.2, 624.32, 652.5, 680.67, 708.85, 737.02],
    14: [287.74, 353.89, 420.05, 562.15, 590.33],
    15: [641.96, 670.14],
    16: [112.86, 141.03, 169.21, 197.38, 287.5, 315.68],
    17: [320.64, 348.82, 376.99, 405.17, 433.34, 461.52],
    19: [395.34, 423.52, 451.7, 479.87, 508.05, 536.22],
    20: [178.83, 207.01, 235.19, 263.36, 291.54, 319.71, 347.89, 376.07,
         404.24, 432.42, 460.59, 526.72, 554.89],
    21: [372.83, 401.0, 429.18, 457.35, 485.53],
    22: [164.83, 193.01, 221.19, 249.36, 277.54, 305.71, 333.89, 362.07,
         390.24, 418.42, 446.59, 474.77],
    23: [365.27, 393.44, 483.97, 512.15, 540.32, 568.5, 596.67, 624.85, 653.03],
    24: [506.99, 535.17, 563.34, 591.52],
    25: [170.45, 197.2, 223.95, 252.13, 375.87, 402.63, 429.38, 456.14,
         482.89, 509.64, 536.4, 563.15, 589.91, 616.66, 643.41, 670.17],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        near = [y for y in live if abs(y - ry) < 0.35]
        assert near, 'row %.2f missing on page %d (live %s)' % (ry, pno + 1, sorted(live)[:4])
        _n_checked += 1
HARD_TAILS = {6: [716.93], 21: [513.69], 22: [502.91]}
for pno, tails in HARD_TAILS.items():
    live = live_rows(pno)
    for ty in tails:
        assert any(abs(y - ty) < 0.35 for y in live), 'tail %.2f missing on page %d' % (ty, pno + 1)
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
# lands, Section B only, no MCQ ticks.  TICKS asserts total 70 and
# the per-question totals in MARKS.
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

MCQ = [
    # page, x0, tops, answer idx, note
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 2,
     'the newton is the unit of force, a vector, while joules, metres and '
     'watts are units of energy, distance and power, all scalars, so C.'),
    (1, 60.5, [578.4, 602.4, 626.4, 650.4], 1,
     'F and R have corresponding forces acting on the ramp, because the '
     'partner of D acts on the air and the partner of W acts on the planet, so B.'),
    (2, 64.9, [314.4, 338.4, 362.5, 386.5], 3,
     'the drop in height is 45 m, so v² = 2g × 45 and v = √90g, so D. '
     'A and B subtract two velocities and C is out by a factor of √2.'),
    (2, 64.9, [506.5, 530.5, 554.5, 578.5], 1,
     'change in velocity is final minus initial, so (+20) − (+50) = −30 m s⁻¹, '
     'so B. A would give a final velocity of 80 m s⁻¹ north and D 20 m s⁻¹ south.'),
    (3, 60.5, [650.4, 674.4, 698.4, 722.5], 3,
     ('block', 200, 665,
      'in D, Q is drawn from the tip of P and R runs from the tail of P to the '
      'tip of Q, so R is the resultant. A and B point R the wrong way and C '
      'uses the wrong diagonal, so D.')),
    (4, 64.9, [110.4, 134.4, 170.4, 206.4], 3,
     'efficiency is useful output divided by total input, so E is 120 divided '
     'by 0.68, so D. A and C have a spurious factor of 100 and B gives a '
     'lower input than output.'),
    (4, 64.9, [350.5, 374.5, 398.5, 422.5], 1,
     'released from rest, the displacement and the time are enough to '
     'determine g, so B. A velocity requires two measurements, so the other '
     'choices need more.'),
    (4, 64.9, [566.5, 602.5, 638.5, 674.5], 2,
     'the work done is half FΔx and F is σA, so W is half σAΔx, so C. '
     'σ divided by A does not give a force, and B and D square Δx.'),
    (5, 60.5, [230.4, 254.4, 278.4, 302.4], 1,
     ('block', 430, 240,
      'areas above and below the axis are not equal, so it rebounds lower, '
      'not to its start, so B.')),
    (5, 60.5, [638.4, 662.4, 686.4, 710.4], 2,
     ('block', 200, 655,
      'C curves smoothly as the velocity changes and stays above the axis, '
      'so C. B and D are straight lines, showing no change in velocity, and '
      'A would need the displacement to change apparently instantly.')),
]
CROSSES = []   # (question, page, letter, cx, cy) for the post-build lock
for _i, (pno, bx, tops, idx, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + MCQ_CENTRE_OFF, tops[idx] + MCQ_CENTRE_OFF
    mcq_mark(pno, cx, cy)
    letter = 'ABCD'[idx]
    CROSSES.append((_i, pno + 1, letter, round(cx, 1), round(cy, 1)))
    if isinstance(note, tuple):
        note_at(pno, note[1], note[2], note[3])
    else:
        note_at(pno, 414, clear_baseline(pno, 414, tops[0] - 10, NOTE), note)
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B  (no chained equations, stacked fractions throughout)
# =====================================================================

# ---- p7 / Q11 (7): car engine power and efficiency ----
p = 6
ink_line(p, 198.6, [t_('Power is energy divided by time, so')], tag='Q11a1')
ink_line(p, 226.77, [t_('P = '), fr([t_('energy')], [t_('time')])], tag='Q11a2')
row_tick(p, 226.77, 'Q11a power equation')
ink_line(p, 254.95, [t_('P = '),
                     fr([t_('32 × 10'), sup('6'), t_(' J × 65')],
                        [t_('8 × 3600 s')]),
                     t_(' = 72.2 kW')], tag='Q11a3')
row_tick(p, 254.95, 'Q11a power value')
ink_line(p, 283.12, [t_('about 70 kW, as the question states.')], tag='Q11a4')
ink_line(p, 397.22, [t_('ΔW = FΔs')], tag='Q11b1')
row_tick(p, 397.22, 'Q11b work equation')
ink_line(p, 425.4, [t_('ΔW = 2.1 × 10'), sup('3'), t_(' N × 730 × 10'), sup('3'),
                    t_(' m')], tag='Q11b2')
ink_line(p, 453.57, [t_('ΔW = 1.53 × 10'), sup('9'), t_(' J')], tag='Q11b3')
ink_line(p, 481.75, [t_('P = '), fr([t_('ΔW')], [t_('t')])], tag='Q11b4')
row_tick(p, 481.75, 'Q11b power equation')
ink_line(p, 509.93, [t_('P = '),
                     fr([t_('1.53 × 10'), sup('9'), t_(' J')],
                        [t_('8 × 3600 s')])], tag='Q11b5')
ink_line(p, 538.1, [t_('P = 53.2 kW, about 50 kW as stated.')], tag='Q11b6')
row_tick(p, 538.1, 'Q11b power value')
ink_line(p, 604.24, [t_('efficiency = '),
                     fr([t_('useful power output')],
                        [t_('total power input')])], tag='Q11c1')
row_tick(p, 604.24, 'Q11c efficiency equation')
ink_line(p, 632.42, [t_('efficiency = '),
                     fr([t_('53.2 kW')], [t_('72.2 kW')])], tag='Q11c2')
ink_line(p, 660.59, [t_('efficiency = 0.74')], tag='Q11c3')
row_tick(p, 660.59, 'Q11c efficiency value')
ink_line(p, 688.77, [t_('so the efficiency of the engine is 74 %.')], tag='Q11c4')
tail_write(p, 716.93, [t_('0.74 (74 %)')], x=386, tag='Q11c-tail')

# ---- p8 / Q12 (5): unicycle forces and motion ----
p = 7
ink_line(p, 451.27, [t_('W is the weight of the rider and unicycle, and R is')], tag='Q12a1')
ink_line(p, 479.44, [t_('the push of the ground on the unicycle.')], tag='Q12a2')
row_tick(p, 479.44, 'Q12a W and R identified')
ink_line(p, 507.62, [t_('R and W are different types of force, and they both')], tag='Q12a3')
ink_line(p, 535.8, [t_('act on the same object.')], tag='Q12a4')
row_tick(p, 535.8, 'Q12a different type same object')
ink_line(p, 563.97, [t_('So R and W are not a Newton’s third law pair.')], tag='Q12a5')
row_tick(p, 563.97, 'Q12a not third law pair')
ink_line(p, 672.29, [t_('The resultant force in the vertical direction is zero,')], tag='Q12b1')
ink_line(p, 700.46, [t_('so the unicycle stays at the same height.')], tag='Q12b2')
row_tick(p, 700.46, 'Q12b vertical resultant zero')
ink_line(p, 728.64, [t_('The resultant horizontal force is also zero, because the')], tag='Q12b3')
ink_line(p, 756.81, [t_('forward friction balances the drag, so speed is constant.')],
         tag='Q12b4')
row_tick(p, 756.81, 'Q12b horizontal balanced constant speed')

# ---- p10 / Q13(a) (3): identify X, Y and Z ----
p = 9
ink_line(p, 603.72, [t_('the force of the wire on the flagpole, its tension')], x=55,
         tag='Q13aX')
row_tick(p, 603.72, 'Q13a X wire tension')
ink_line(p, 631.89, [t_('the force of the hinge on the flagpole')], x=55, tag='Q13aY')
row_tick(p, 631.89, 'Q13a Y hinge force')
ink_line(p, 660.07, [t_('the weight of the flagpole')], x=55, tag='Q13aZ')
row_tick(p, 660.07, 'Q13a Z weight')

# ---- p11 / Q13(b) (3): will the wire break ----
p = 10
ink_line(p, 246.75, [t_('moment of a force = Fx')], tag='Q13b1')
row_tick(p, 246.75, 'Q13b moment equation')
ink_line(p, 274.92, [t_('The uniform pole has its weight acting 0.6 m from O,')], tag='Q13b2')
ink_line(p, 303.1, [t_('so the moment of the weight about O is')], tag='Q13b3')
ink_line(p, 331.27, [t_('moment = 15 × 9.81 × 0.6 = 88.3 N m')], tag='Q13b4')
ink_line(p, 359.45, [t_('By the principle of moments about O, the moment of')], tag='Q13b5')
ink_line(p, 387.63, [t_('the wire tension balances the moment of the weight.')],
         tag='Q13b6')
row_tick(p, 387.63, 'Q13b principle of moments')
ink_line(p, 415.8, [t_('T sin 20° × 0.8 = 88.3')], tag='Q13b7')
ink_line(p, 443.98, [t_('T = '),
                     fr([t_('88.3')], [t_('0.8 × sin 20°')]),
                     t_(' = 323 N < 350 N, so it will not break.')], tag='Q13b8')
row_tick(p, 443.98, 'Q13b tension below limit conclusion')

# ---- p12 / Q14 (6, starred): skydiver acceleration graph ----
# FINAL: the only change from v2.  Staged paragraphs, four chronological
# stages matching the graph sections, blank dotted row between stages.
# Short declarative sentences, one MS indicative point per sentence,
# zero commas, wrapped at the 481 pt cap (right margin remains).
# Examiner report structure: initial maximum acceleration = g first,
# second lower terminal velocity explicit last, no upthrust mention.
p = 11
stages14 = [
    # stage 1: initial fall (graph starts at maximum acceleration)
    [(0, 'At the start her acceleration is maximum and equal to g.')],
    # stage 2: approach to the first terminal velocity (curve falls to 0)
    [(2, 'As velocity increases air resistance increases. So the resultant'),
     (3, 'force decreases and her acceleration falls towards zero.'),
     (4, 'Eventually air resistance balances her weight. The resultant force'),
     (5, 'is zero and she reaches terminal velocity.')],
    # stage 3: parachute opens at t1 (negative acceleration dip)
    [(7, None),   # t1 line, written with a subscript below
     (8, 'greater than her weight. So the resultant force is upwards and'),
     (9, 'she decelerates. This is the negative section of the graph.')],
    # stage 4: second lower terminal velocity (curve returns to 0)
    [(11, 'As she slows air resistance falls. It balances her weight at a'),
     (12, 'lower velocity. So the second terminal velocity is lower.')],
]
assert all(',' not in txt for stage in stages14 for _, txt in stage if txt)
for _stage in stages14:
    assert len(_stage) <= 4, 'Q14 density guard: stage over 4 rows'
    for _i, txt in _stage:
        if txt is None:
            ink_line(p, HARD_ROWS[11][_i],
                     [t_('At t'), sub('1'),
                      t_(' she opens the parachute. Air resistance suddenly becomes')],
                     tag='Q14-%d' % _i)
        else:
            ink_line(p, HARD_ROWS[11][_i], [t_(txt)], tag='Q14-%d' % _i)

# Six indicative-content points ticked where each completes.  The
# MS caps the final mark at 4 indicative marks plus 2 linkage
# marks, so these six ticks show the points that secure full
# marks rather than six separate indicative marks.
row_tick(p, HARD_ROWS[11][0], 'Q14 acceleration maximum g')
row_tick(p, HARD_ROWS[11][2], 'Q14 air resistance increases')
row_tick(p, HARD_ROWS[11][5], 'Q14 terminal velocity reached')
row_tick(p, HARD_ROWS[11][8], 'Q14 air resistance greater than weight')
row_tick(p, HARD_ROWS[11][9], 'Q14 decelerates resultant upwards')
row_tick(p, HARD_ROWS[11][12], 'Q14 second terminal velocity lower')

# Q15(a)(ii) is either/or in the MS and the answer covers both
# routes, so its two ticks follow the first route (more than one
# distance timed, then an average speed).
# ---- p14 / Q15(a) (4): falling sphere timing ----
p = 13
ink_line(p, 435.67, [t_('The sphere is accelerating when it first enters the oil,')],
         tag='Q15ai1')
ink_line(p, 463.85, [t_('so it needs time and distance to reach constant velocity.')],
         tag='Q15ai2')
row_tick(p, 463.85, 'Q15ai accelerating at first')
ink_line(p, 492.02, [t_('The top band is below the surface so that the sphere has')],
         tag='Q15ai3')
ink_line(p, 520.2, [t_('reached terminal velocity before the timing begins.')],
         tag='Q15ai4')
row_tick(p, 520.2, 'Q15ai terminal before timing')
ink_line(p, 624.32, [t_('The extra band allows more than one distance to be timed')],
         tag='Q15aii1')
ink_line(p, 652.5, [t_('as the sphere falls through the oil.')], tag='Q15aii2')
row_tick(p, 652.5, 'Q15aii more than one distance')
ink_line(p, 680.67, [t_('The times for the two distances can then be compared,')],
         tag='Q15aii3')
ink_line(p, 708.85, [t_('to determine whether terminal velocity has been achieved.')],
         tag='Q15aii4')
ink_line(p, 737.02, [t_('An average speed can also be calculated from the timings.')],
         tag='Q15aii5')
row_tick(p, 737.02, 'Q15aii average speed')

# ---- p15 / Q15(b) (4): the three quantities and the low viscosity ----
p = 14
ink_line(p, 287.74, [t_('the weight of the solid sphere')], tag='Q15bi')
row_tick(p, 287.74, 'Q15bi weight of sphere')
ink_line(p, 353.89, [t_('the weight of the oil displaced by the sphere, the upthrust')],
         tag='Q15bii')
row_tick(p, 353.89, 'Q15bii upthrust')
ink_line(p, 420.05, [t_('the viscous drag force')], tag='Q15biii')
row_tick(p, 420.05, 'Q15biii viscous drag')
ink_line(p, 562.15, [t_('The temperature of the oil was greater than 24 °C,')],
         tag='Q15biv1')
row_tick(p, 562.15, 'Q15biv oil temperature greater')
ink_line(p, 590.33, [t_('so the viscosity was lower than the accepted value.')],
         tag='Q15biv2')

# ---- p16 / Q16(a)(i) (1): significance of K ----
p = 15
ink_line(p, 641.96, [t_('K is the limit of proportionality, beyond which force')],
         tag='Q16ai1')
ink_line(p, 670.14, [t_('is no longer proportional to the extension.')], tag='Q16ai2')
row_tick(p, 670.14, 'Q16ai limit of proportionality')

# ---- p17 / Q16(a)(ii), (iii) and (b) sketch ----
p = 16
ink_line(p, 112.86, [t_('Beyond L the spring behaves plastically, so it will')],
         tag='Q16aii1')
row_tick(p, 112.86, 'Q16aii plastic beyond L')
ink_line(p, 141.03, [t_('no longer return to its original length when the')],
         tag='Q16aii2')
ink_line(p, 169.21, [t_('deforming force is removed, and it stays permanently')],
         tag='Q16aii3')
ink_line(p, 197.38, [t_('deformed.')], tag='Q16aii4')
row_tick(p, 197.38, 'Q16aii permanently deformed')
ink_line(p, 287.5, [t_('The spring constant, its stiffness, is now smaller,')],
         tag='Q16aiii1')
row_tick(p, 287.5, 'Q16aiii stiffness smaller')
ink_line(p, 315.68, [t_('so the unloading graph has a different gradient.')],
         tag='Q16aiii2')
# sketch on the printed axes (origin about (232, 564), force axis up to
# y 423, extension axis to x 383): same shape as the loading graph but
# starting from an extension above zero, then curving over
_sk = doc[p].new_shape()
_curve = []
for _i in range(41):
    _t = _i / 40
    if _t < 0.62:
        _curve.append((274.0 + 106.0 * _t, 563.0 - 108.0 * _t))
    else:
        _u = (_t - 0.62) / 0.38
        _curve.append((339.7 + 40.3 * _u,
                       486.0 + 10.0 * (1 - _u) ** 2))
_sk.draw_polyline(_curve)
_sk.finish(color=INK, width=1.4, closePath=False)
_sk.commit()
INKRECTS.append((p, fitz.Rect(274, 486, 380, 563)))
note_at(p, 402, 500, '(same shape, starting at an extension above zero)')
tick(p, 535, 'Q16b sketch shape from extension above zero')

# ---- p18 / Q16(c) (4): two springs in series ----
p = 17
ink_line(p, 320.64, [t_('The same force acts through both springs in series.')],
         tag='Q16c1')
row_tick(p, 320.64, 'Q16c same force both springs')
ink_line(p, 348.82, [t_('The springs are identical, so both springs have the')],
         tag='Q16c2')
ink_line(p, 376.99, [t_('same extension for that force.')], tag='Q16c3')
row_tick(p, 376.99, 'Q16c same extension')
ink_line(p, 405.17, [t_('The total extension of the combination is therefore')],
         tag='Q16c4')
ink_line(p, 433.34, [t_('doubled for the same force.')], tag='Q16c5')
row_tick(p, 433.34, 'Q16c total extension doubled')
ink_line(p, 461.52, [t_('From F = kΔx, k is proportional to '),
                     fr([t_('1')], [t_('Δx')]),
                     t_(', so k is halved.')], tag='Q16c6')
row_tick(p, 461.52, 'Q16c k halved')

# ---- p20 / Q17(a)(i) sketch and (a)(ii) (3): launch speed ----
p = 19
# parabolic path from the launch cross (about (226, 253)) at an initial
# angle of about 30 degrees, landing on the sea (top edge y 270.2)
_x0, _y0 = 225.9, 252.6
_k = 0.0027778
_land = 234.3
_pts = []
for _i in range(37):
    _d = _land * _i / 36
    _pts.append((_x0 + _d, _y0 - 0.5774 * _d + _k * _d * _d))
assert abs(math.degrees(math.atan(0.5774)) - 30) < 0.1
assert abs(_pts[-1][1] - 270.2) < 1.0
_sk = doc[p].new_shape()
_sk.draw_polyline(_pts)
_sk.finish(color=INK, width=1.4, closePath=False)
_sk.commit()
INKRECTS.append((p, fitz.Rect(_x0, 222, _x0 + _land, 270.2)))
tick(p, 240, 'Q17ai parabolic path at 30 degrees')
ink_line(p, 395.34, [t_('v'), sup('2'), t_(' = u'), sup('2'),
                     t_(' + 2as for the vertical motion, with v = 0 at the top.')],
         tag='Q17aii1')
row_tick(p, 395.34, 'Q17aii motion equation')
ink_line(p, 423.52, [t_('The initial vertical component is u sin 30°.')],
         tag='Q17aii2')
row_tick(p, 423.52, 'Q17aii vertical component')
ink_line(p, 451.7, [t_('0 = (u sin 30°)'), sup('2'),
                    t_(' + 2 × (−9.81) × 42')], tag='Q17aii3')
ink_line(p, 479.87, [t_('(u sin 30°)'), sup('2'), t_(' = 824')], tag='Q17aii4')
ink_line(p, 508.05, [t_('u sin 30° = 28.7 m s'), sup('−1')], tag='Q17aii5')
ink_line(p, 536.22, [t_('u = '),
                     fr([t_('28.7')], [t_('sin 30°')]),
                     t_(' = 57 m s'), sup('−1'),
                     t_(', about 60 m s'), sup('−1'), t_(' as stated.')],
         tag='Q17aii6')
row_tick(p, 536.22, 'Q17aii launch speed')

# ---- p21 / Q17(a)(iii) (4) and (b) (1): can the flare be seen ----
p = 20
ink_line(p, 178.83, [t_('horizontal component = u cos 30°')], tag='Q17aiii1')
row_tick(p, 178.83, 'Q17aiii horizontal component trig')
ink_line(p, 207.01, [t_('horizontal component = 57.4 × cos 30° = 49.7 m s'), sup('−1')],
         tag='Q17aiii2')
ink_line(p, 235.19, [t_('For the vertical motion, s = ut + '),
                     fr([t_('1')], [t_('2')]), t_('at'), sup('2')],
         tag='Q17aiii3')
ink_line(p, 263.36, [t_('0 = (57.4 sin 30°)t − '),
                     fr([t_('1')], [t_('2')]),
                     t_(' × 9.81 × t'), sup('2')], tag='Q17aiii4')
ink_line(p, 291.54, [t_('t = 5.85 s for the flare to fall back to the sea.')],
         tag='Q17aiii5')
row_tick(p, 291.54, 'Q17aiii time of flight')
ink_line(p, 319.71, [t_('horizontal distance = velocity × time')], tag='Q17aiii6')
ink_line(p, 347.89, [t_('s = 49.7 × 5.85 = 291 m')], tag='Q17aiii7')
row_tick(p, 347.89, 'Q17aiii horizontal distance')
ink_line(p, 376.07, [t_('The flare lands 291 m closer to the rescue boat, so its')],
         tag='Q17aiii8')
ink_line(p, 404.24, [t_('distance from the rescue boat is 8.2 km − 0.291 km.')],
         tag='Q17aiii9')
ink_line(p, 432.42, [t_('This is 7.9 km, less than the 8.0 km maximum visible')],
         tag='Q17aiii10')
ink_line(p, 460.59, [t_('distance, so the flare can be seen from the rescue boat.')],
         tag='Q17aiii11')
row_tick(p, 460.59, 'Q17aiii visible conclusion')
ink_line(p, 526.72, [t_('Air resistance, or drag, on the flare is ignored and is')],
         tag='Q17b1')
ink_line(p, 554.89, [t_('taken to be negligible.')], tag='Q17b2')
row_tick(p, 554.89, 'Q17b drag negligible')

# ---- p22 / Q18(a) (3): velocity of the disc ----
p = 21
ink_line(p, 372.83, [t_('p = mv for the mallet and for the disc.')], tag='Q18a1')
row_tick(p, 372.83, 'Q18a momentum equation')
ink_line(p, 401.0, [t_('Momentum is conserved, because frictional forces are')],
         tag='Q18a2')
ink_line(p, 429.18, [t_('negligible, so 0.17 × 1.6 = 0.17 × 0.3 + 0.035 × v')],
         tag='Q18a3')
row_tick(p, 429.18, 'Q18a momentum conserved')
ink_line(p, 457.35, [t_('0.272 = 0.051 + 0.035v')], tag='Q18a4')
ink_line(p, 485.53, [t_('v = '),
                     fr([t_('0.272 − 0.051')], [t_('0.035')]),
                     t_(' = 6.3 m s'), sup('−1')], tag='Q18a5')
row_tick(p, 485.53, 'Q18a disc velocity')
tail_write(p, 513.69, [t_('6.3 m s'), sup('−1')], x=413, tag='Q18a-tail')

# ---- p23 / Q18(b) (6): frictional force on the ramp ----
p = 22
ink_line(p, 164.83, [t_('E'), sub('k'), t_(' = '),
                     fr([t_('1')], [t_('2')]), t_('mv'), sup('2')], tag='Q18b1')
row_tick(p, 164.83, 'Q18b kinetic energy equation')
ink_line(p, 193.01, [t_('E'), sub('k'), t_(' = '),
                     fr([t_('1')], [t_('2')]),
                     t_(' × 0.035 × 5.0'), sup('2'), t_(' = 0.44 J')], tag='Q18b2')
ink_line(p, 221.19, [t_('height gained = 0.065 × sin 30° = 0.0325 m')], tag='Q18b3')
row_tick(p, 221.19, 'Q18b height from sin 30')
ink_line(p, 249.36, [t_('E'), sub('grav'), t_(' = mgh')], tag='Q18b4')
row_tick(p, 249.36, 'Q18b gravitational energy equation')
ink_line(p, 277.54, [t_('E'), sub('grav'),
                     t_(' = 0.035 × 9.81 × 0.0325 = 0.011 J')], tag='Q18b5')
ink_line(p, 305.71, [t_('By conservation of energy, E'), sub('k'),
                     t_(' = E'), sub('grav'), t_(' + W')], tag='Q18b6')
row_tick(p, 305.71, 'Q18b energy conserved')
ink_line(p, 333.89, [t_('W = 0.44 − 0.011 = 0.43 J')], tag='Q18b7')
ink_line(p, 362.07, [t_('W = Fd for the work done against friction.')], tag='Q18b8')
row_tick(p, 362.07, 'Q18b work equation')
ink_line(p, 390.24, [t_('F = '), fr([t_('W')], [t_('d')])], tag='Q18b9')
ink_line(p, 418.42, [t_('F = '),
                     fr([t_('0.43')], [t_('0.065')]),
                     t_(' = 6.6 N')], tag='Q18b10')
row_tick(p, 418.42, 'Q18b frictional force')
note_line(p, 446.59, '(the same force follows from ΣF = ma along the ramp)')
tail_write(p, 502.91, [t_('6.6 N')], x=417, tag='Q18b-tail')

# ---- p24 / Q19(a) (4): sag and tension ----
p = 23
ink_line(p, 365.27, [t_('A greater distance between the pylons, so a longer')],
         tag='Q19ai1')
ink_line(p, 393.44, [t_('length of cable between them, may increase the sag.')],
         tag='Q19ai2')
row_tick(p, 393.44, 'Q19ai pylon distance cable length')
ink_line(p, 483.97, [t_('Mg = 2T sin θ for the cable in equilibrium.')], tag='Q19aii1')
row_tick(p, 483.97, 'Q19aii equilibrium equation')
ink_line(p, 512.15, [t_('The weight Mg is constant, so T sin θ is constant.')],
         tag='Q19aii2')
ink_line(p, 540.32, [t_('As the sag increases, the angle θ increases.')], tag='Q19aii3')
ink_line(p, 568.5, [t_('So sin θ increases as the sag increases.')], tag='Q19aii4')
row_tick(p, 568.5, 'Q19aii sin theta increases with sag')
ink_line(p, 596.67, [t_('T = '), fr([t_('Mg')], [t_('2 sin θ')])], tag='Q19aii5')
ink_line(p, 624.85, [t_('With Mg fixed and sin θ larger, the tension T')],
         tag='Q19aii6')
ink_line(p, 653.03, [t_('therefore decreases as the sag increases.')], tag='Q19aii7')
row_tick(p, 653.03, 'Q19aii tension decreases')

# ---- p25 / Q19(b)(i) (2): Young modulus of steel from the graph ----
p = 24
# tangent from the origin through the linear region to 300 MPa, with
# read-off guides.  Graph calibration surveyed from the printed axes:
# origin (165.9, 400.3), 0.005 strain = 56.6 pt, 100 MPa = 28.35 pt.
_GX0, _GY0 = 165.9, 400.3
_gx = _GX0 + 0.0020 / 0.005 * 56.6     # strain 0.0020
_gy = _GY0 - 3 * 28.35                 # 300 MPa
dash(doc[p], _GX0, _gy, _gx, _gy)
dash(doc[p], _gx, _gy, _gx, _GY0)
doc[p].draw_line((_GX0, _GY0), (_gx + 14, _gy - 42), color=INK, width=1.2)
INKRECTS.append((p, fitz.Rect(_GX0, _gy - 42, _gx + 14, _GY0)))
ink_at(p, _gx + 4, _GY0 - 6, [t_('0.0020')], size=NOTE, tag='Q19b-strain')
ink_line(p, 506.99, [t_('E is the gradient of the steel graph, using the tangent')],
         tag='Q19bi1')
ink_line(p, 535.17, [t_('from the origin in the region up to about 300 MPa.')],
         tag='Q19bi2')
row_tick(p, 535.17, 'Q19bi gradient tangent region')
ink_line(p, 563.34, [t_('At 300 MPa the strain is about 0.0020, so')], tag='Q19bi3')
ink_line(p, 591.52, [t_('E = '),
                     fr([t_('300 × 10'), sup('6'), t_(' Pa')], [t_('0.0020')]),
                     t_(' = 1.5 × 10'), sup('11'), t_(' Pa')], tag='Q19bi4')
row_tick(p, 591.52, 'Q19bi Young modulus steel')

# ---- p26 / Q19(b)(ii) (2) and (b)(iii) (3): stress and ACSR ----
p = 25
ink_line(p, 170.45, [t_('F = 0.62 × 270 = 167.4 N')], tag='Q19bii1')
ink_line(p, 197.2, [t_('σ = '), fr([t_('F')], [t_('A')])], tag='Q19bii2')
row_tick(p, 197.2, 'Q19bii stress equation')
ink_line(p, 223.95, [t_('σ = '),
                     fr([t_('167.4')], [t_('2.3')]),
                     t_(' × 10'), sup('6'), t_(' Pa')], tag='Q19bii3')
ink_line(p, 252.13, [t_('σ = 72.8 MPa, about 70 MPa as stated.')], tag='Q19bii4')
row_tick(p, 252.13, 'Q19bii stress value')
ink_line(p, 375.87, [t_('At a stress of about 70 MPa, the steel graph gives')],
         tag='Q19biii1')
ink_line(p, 402.63, [t_('a strain of about 0.0005.')], tag='Q19biii2')
row_tick(p, 402.63, 'Q19biii steel strain from graph')
ink_line(p, 429.38, [t_('ε = '), fr([t_('Δe')], [t_('l')])], tag='Q19biii3')
ink_line(p, 456.14, [t_('Δe = 0.0005 × 270 m = 0.14 m for the steel.')],
         tag='Q19biii4')
row_tick(p, 456.14, 'Q19biii steel extension')
ink_line(p, 482.89, [t_('The extension of each aluminium strand is 0.95 m,')],
         tag='Q19biii5')
ink_line(p, 509.64, [t_('which is much larger than the 0.14 m for steel.')],
         tag='Q19biii6')
ink_line(p, 536.4, [t_('The extension and strain of the aluminium are larger')],
         tag='Q19biii7')
ink_line(p, 563.15, [t_('than those of the steel.')], tag='Q19biii8')
ink_line(p, 589.91, [t_('So the steel core increases the stiffness of the cable')],
         tag='Q19biii9')
ink_line(p, 616.66, [t_('and reduces the total extension and the sag.')],
         tag='Q19biii10')
row_tick(p, 616.66, 'Q19biii steel reduces extension sag')

print('margin mark ticks', len(TICKS))
assert len(TICKS) == 70, 'Section B ticks must mark all 70 marks, no MCQ ticks'
assert all(_pg >= 7 for _pg, _y, _tag in TICKS), 'tick on an MCQ page'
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
                # baseline to 0.32 em below it), not on the raw span bbox.
                # Fraction numerator and denominator spans are included,
                # so a stacked fraction that reaches printed text fails.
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
                    for _ch in ('—', ':', '–', ';'):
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
# save
# =====================================================================
os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('size =', os.path.getsize(OUT))
print('pages =', len(doc))
if PROBLEMS:
    print('POSITIONING PROBLEMS - build is invalid')
    for pr in PROBLEMS:
        print('  ', pr)
    raise SystemExit('width/glyph gate failed - %d positioning problems' % len(PROBLEMS))
print('width checks passed - every ink line fits the right boundary')
