"""WPH11/01 October 2022 (P71878A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson mark scheme
(WPH11_01_2210_MS) with the examiner report (WPH11_01_2210_ER) for
emphasis.  No existing solved paper was copied or consulted for
wording.  Machinery follows the June 2022 generator; geometry
surveyed fresh from this QP.  Official sources fetched by
fetch_sources_wph11_2022oct.py (que 20221013, rms 20230112,
pef 20230112).

Rubric: playbook 5.3 incl 5.3.8 pupil-route lessons.  Symbolic
equation before values, substitution behind every derived value,
bridge big jumps, plain linked language, commas near-zero, staged
Q14(b), stacked fractions, one relation per line, signs and tails
exactly as the MS, MCQ notes all explained.

Tick retrofit (Jan 2014 standard, commit 39fa47f, as applied to
Jan 2020 in 04fb38b, June 2020 in 8b7c365, Jan 2021 in e33067c,
June 2021 in 9201fd9, Jan 2022 in c58fbfd and June 2022 in
d88b70b).  Small blue ticks in the right margin at x 541.5 to
548.5, clear of the printed border, Section B only and no MCQ
ticks.  One tick where each of the 70 Section B marks lands, at
the line or diagram feature that completes the mark.  Answer
wording and layout are unchanged.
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

SRC = '/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2022-oct-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2022-oct-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P71878A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'WPH11_01_2210_MS' in _all_ms and 'P71878A' in _all_ms
assert 'Mark Scheme (Results)' in _all_ms and 'October 2022' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 17, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

MARKS = {11: 5, 12: 7, 13: 7, 14: 10, 15: 7, 16: 7, 17: 9, 18: 9, 19: 9}
PARTS = {11: (1, 2, 2), 12: (3, 2, 2), 13: (3, 4), 14: (4, 6),
         15: (3, 4), 16: (2, 3, 2), 17: (3, 2, 4), 18: (4, 5),
         19: (2, 4, 1, 2)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'B', 2: 'C', 3: 'C', 4: 'A', 5: 'C', 6: 'B', 7: 'C',
          8: 'C', 9: 'A', 10: 'C'}
# Q8 each spring carries 2F/3 and extends 2/3 as much
assert abs(3 * (2 / 3) * (2 / 3) - 4 / 3) < 1e-12
# Q11
assert round(5.5 - 3.1, 1) == 2.4
assert round(2.4e3 / 7.5e3, 2) == 0.32
assert round(5.5e3 * 4.8 / 1e4, 2) == 2.64
# Q12 guard digits so printed substitution reproduces printed result
assert round(150 / 3.97e-7 / 1e8, 2) == 3.78 and 3.78 < 4.20
assert round(60 / 4.6, 1) == 13.0
assert round(13.0 * 1000 / 1e4, 2) == 1.30
assert round(1.3e4 * 4.00 / 3.97e-7 / 1e11, 1) == 1.3
# Q12 graph calibration: cross centre is exactly 60 N at 4.6 mm
assert abs((291.048 - 160.651) / 28.347 - 4.60) < 0.01
assert abs((717.095 - 547.012) / 2.8347 - 60.0) < 0.05
# Q13
assert 320 + 80 == 400 and round(80 * 1.5 / 400, 2) == 0.30
# Q14 guard digits: 0.5886 - 0.0903 = 0.4983, MS tail 0.5 N
_u14 = 1.20 * 5.00e-2 * 9.81
_w14 = 9.20e-3 * 9.81
assert round(_u14, 4) == 0.5886 and round(_w14, 4) == 0.0903
assert round(0.5886 - 0.0903, 4) == 0.4983 and round(_u14 - _w14, 3) == 0.498
# Q15 guard digits carried in printed route
_vh = 9.70 * math.cos(math.radians(49.0))
_vv = 9.70 * math.sin(math.radians(49.0))
assert round(_vh, 2) == 6.36 and round(5.00 / 6.36, 3) == 0.786
assert round(_vv, 2) == 7.32
assert round(7.32 * 0.786 - 0.5 * 9.81 * 0.786 ** 2, 2) == 2.72
# Q16 exact momenta; MS header rounds these to 810 and 780
assert 65 * 5.5 == 357.5 and 60 * 7.5 == 450.0
assert 357.5 + 450.0 == 807.5 and (65 + 60) * 6.2 == 775.0
# Q17 guard digits: 1.128e-7 - 0.437e-7 = 0.691e-7
assert round(1.15e-8 * 9.81 / 1e-7, 3) == 1.128
assert round((1.128 - 0.437) * 1e-7 / 1e-8, 2) == 6.91
assert round(9.2e-4 / 2 / 1e-4, 1) == 4.6
_v17 = 6.91e-8 / (6 * math.pi * 1.41e-3 * 4.6e-4)
assert round(_v17 / 1e-3, 2) == 5.65 and round(_v17 / 1e-3, 1) == 5.7
# Q18 arrow lengths proportional: 96 + 24 = 120 pt for 1.2 + 0.3 = 1.5
assert 1.5e5 - 1.2e5 == 0.3e5 and 96 + 24 == 120
# Q19 exact route gives 1.90e4 J; MS tail is 2.0e4 J and is followed
assert 150 * 215 == 32250 and round(32250 / 1e4, 2) == 3.23
_dh = 215 * math.sin(math.radians(4.0))
assert round(_dh, 3) == 14.998
_eg = 90 * 9.81 * _dh
assert round(_eg) == 13241 and round(_eg / 1e4, 2) == 1.32
assert 32250 - 13241 == 19009 and round(19009 / 1e4, 2) == 1.90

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
    7: [238.13, 266.3,
        380.41, 408.58, 436.76, 464.94,
        583.23, 611.41, 639.58, 667.76],
    9: [232.75, 260.92, 289.1, 317.27, 345.45, 373.63],
    10: [115.29, 143.46, 171.64, 199.82,
         383.82, 411.99, 440.17, 468.35],
    11: [366.29, 394.46, 422.64, 450.82, 478.99, 507.17],
    12: [350.59, 378.77, 406.95, 435.12, 463.3, 491.47],
    13: [456.15, 484.33, 512.5, 540.68, 568.86, 597.03, 625.21],
    14: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69,
         343.87, 372.04, 400.22, 428.4, 456.57, 484.75],
    15: [403.6, 431.78, 459.95, 488.13, 516.31, 544.48],
    16: [112.86, 141.03, 169.21, 197.38,
         225.56, 253.74, 281.91, 310.09],
    17: [136.83, 165.01, 193.19, 221.36,
         615.27, 643.45, 671.63, 699.8, 727.98, 756.15, 784.33],
    18: [150.83, 179.01, 207.19, 235.36, 263.54],
    19: [455.35, 483.53, 511.7, 539.88, 568.06, 596.23],
    20: [150.83, 179.01, 207.19, 235.36,
         371.85, 400.03, 428.2, 456.38, 484.55,
         512.73, 540.91, 569.08, 597.26, 625.43],
    22: [164.83, 193.01, 221.19, 249.36, 277.54,
         305.71, 333.89, 362.07, 390.24, 418.42],
    23: [332.52, 360.69, 388.87, 417.04,
         531.14, 559.32, 587.49, 615.67, 643.85, 672.02],
    24: [126.86, 155.03,
         263.35, 291.53, 319.71, 347.88],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {7: [493.1, 695.92], 10: [496.51], 12: [519.63],
              13: [653.37], 20: [263.53], 23: [728.36]}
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
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 1, 220, 198,
     'Area is velocity multiplied by time so area gives displacement. '
     'Gradient would give acceleration so B is correct.'),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 2, 220, 358,
     'Momentum is mass multiplied by velocity and velocity has '
     'direction. Energy and mass and power have no direction '
     'so C is correct.'),
    (1, 60.6, [518.5, 542.5, 566.5, 590.5], 2, 380, 532,
     'Stokes law needs small spherical objects moving at low '
     'speeds. Low viscosity is not required so C is correct.'),
    (2, 65.1, [542.5, 566.5, 590.5, 614.5], 0, 180, 558,
     'Gradient of the velocity graph is acceleration. Acceleration '
     'starts positive and falls through zero to negative so '
     'velocity rises then falls and A is correct.'),
    (3, 60.6, [134.5, 158.5, 182.5, 206.5], 2, 458, 148,
     'Stress divided by strain is Young modulus so C is correct. '
     'A is breaking stress.'),
    (3, 60.6, [626.5, 650.5, 674.5, 698.5], 1, 180, 642,
     'Work done in stretching is area under the loading curve. '
     'That area is Q plus R so B is correct and R alone misses Q.'),
    (4, 65.1, [374.5, 398.5, 422.5, 446.5], 2, 180, 392,
     'Place Y at the tip of X and the resultant runs from the '
     'start of X to the tip of Y. Only C has that direction '
     'so C is correct.'),
    (5, 60.6, [338.5, 386.5, 434.5, 470.5], 2, 190, 360,
     'Each spring carries two thirds of F and extends two thirds '
     'as much. Each stores four ninths of E and three springs '
     'store four thirds of E so C is correct.'),
    (6, 65.2, [134.5, 170.5, 206.5, 242.5], 0, 220, 152,
     'Equal kinetic energy means mass multiplied by speed squared '
     'is equal. Electron mass is 2000 times smaller so its speed '
     'is square root of 2000 times v and A is correct.'),
    (6, 65.2, [362.5, 386.5, 422.5, 470.5], 2, 220, 380,
     'Efficiency is output divided by input so input is 25 '
     'divided by 0.52. Wasted fraction is 0.48 of input '
     'so C is correct.'),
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

# ---- p8 / Q11 (5): motor boat ----
p = 7
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Resultant force is the vector sum of all forces')], tag='Q11a1')
ink_line(p, R[1], [t_('acting on an object.')], tag='Q11a2')
ink_line(p, R[2], [t_('Resultant force = 5.5 kN − 3.1 kN = 2.4 kN forwards')], tag='Q11b1')
ink_line(p, R[3], [t_('ΣF = m a')], tag='Q11b2')
ink_line(p, R[5], [t_('a = '),
                   fr([t_('2.4 × 10'), sup('3'), t_(' N')],
                      [t_('7.5 × 10'), sup('3'), t_(' kg')]),
                   t_(' = 0.32 m s'), sup('−2')], tag='Q11b3')
tail_write(p, 493.1, [t_('0.32 m s'), sup('−2')], tag='Q11b')
ink_line(p, R[6], [t_('Engine force F is still 5.5 kN at terminal velocity.')],
         tag='Q11c1')
ink_line(p, R[7], [t_('P = F v')], tag='Q11c2')
ink_line(p, R[9], [t_('P = 5.5 × 10'), sup('3'), t_(' N × 4.8 m s'), sup('−1'),
                   t_(' = 2.64 × 10'), sup('4'), t_(' W')], tag='Q11c3')
tail_write(p, 695.92, [t_('2.6 × 10'), sup('4'), t_(' W')], tag='Q11c')

# ---- p10-11 / Q12 (7): constantan wire ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('σ = '), fr([t_('F')], [t_('A')])], tag='Q12a1')
ink_line(p, R[1], [t_('σ = '),
                   fr([t_('150 N')],
                      [t_('3.97 × 10'), sup('−7'), t_(' m'), sup('2')]),
                   t_(' = 3.78 × 10'), sup('8'), t_(' Pa')], tag='Q12a2')
ink_line(p, R[3], [t_('Breaking stress is 420 MPa = 4.20 × 10'), sup('8'),
                   t_(' Pa')], tag='Q12a3')
ink_line(p, R[4], [t_('3.78 × 10'), sup('8'), t_(' Pa is less than 4.20 × 10'),
                   sup('8'), t_(' Pa')], tag='Q12a4')
ink_line(p, R[5], [t_('so the wire can support a weight of 150 N.')], tag='Q12a5')
# gradient guides on the graph exactly to the 60 N and 4.6 mm data cross
_gp = doc[p]
dash(_gp, 160.65, 547.01, 291.05, 547.01)
dash(_gp, 291.05, 547.01, 291.05, 717.09)
note_at(p, 166, 540, 'ΔF = 60 N')
note_at(p, 297, 710, 'Δx = 4.6 mm')
p = 10
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Stiffness k is gradient of the straight line section.')],
         tag='Q12bi1')
ink_line(p, R[1], [t_('k = '), fr([t_('ΔF')], [t_('Δx')])], tag='Q12bi2')
ink_line(p, R[2], [t_('k = '), fr([t_('60 N')], [t_('4.6 mm')]),
                   t_(' = 13.0 N mm'), sup('−1')], tag='Q12bi3')
ink_line(p, R[3], [t_('k = 13.0 × 1000 N m'), sup('−1'),
                   t_(' = 1.30 × 10'), sup('4'), t_(' N m'), sup('−1')],
         tag='Q12bi4')
ink_line(p, R[4], [t_('k = '), fr([t_('E A')], [t_('x')]),
                   t_(' so E = '), fr([t_('k x')], [t_('A')])], tag='Q12bii1')
ink_line(p, R[6], [t_('E = '),
                   fr([t_('1.3 × 10'), sup('4'), t_(' N m'), sup('−1'),
                       t_(' × 4.00 m')],
                      [t_('3.97 × 10'), sup('−7'), t_(' m'), sup('2')]),
                   t_(' = 1.3 × 10'), sup('11'), t_(' Pa')], tag='Q12bii2')
tail_write(p, 496.51, [t_('1.3 × 10'), sup('11'), t_(' Pa')], tag='Q12bii')

# ---- p12-13 / Q13 (7): wheelbarrow ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Wheelbarrow is stationary so moments about G balance.')],
         tag='Q13a1')
ink_line(p, R[1], [t_('Moment due to P about G equals moment due to R about G.')],
         tag='Q13a2')
ink_line(p, R[2], [t_('Moment = force × perpendicular distance from G')], tag='Q13a3')
ink_line(p, R[3], [t_('Handle is further from G than the wheel is.')], tag='Q13a4')
ink_line(p, R[4], [t_('Equal moments with a larger distance need a smaller force')],
         tag='Q13a5')
ink_line(p, R[5], [t_('so P is less than R.')], tag='Q13a6')
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Weight W = 320 N + 80 N = 400 N')], tag='Q13b1')
ink_line(p, R[1], [t_('Take moments about the centre of the wheel.')], tag='Q13b2')
ink_line(p, R[2], [t_('Let x be distance from the wheel to G.')], tag='Q13b3')
ink_line(p, R[3], [t_('W x = P × 1.5 m')], tag='Q13b4')
ink_line(p, R[4], [t_('400 N × x = 80 N × 1.5 m')], tag='Q13b5')
ink_line(p, R[5], [t_('x = '), fr([t_('80 N × 1.5 m')], [t_('400 N')]),
                   t_(' = 0.30 m')], tag='Q13b6')
tail_write(p, 519.63, [t_('0.30 m')], tag='Q13b')

# ---- p14-15 / Q14 (10): balloon, staged six-marker in (b) ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Upthrust U equals weight of air displaced.')], tag='Q14a1')
ink_line(p, R[1], [t_('U = ρ'), sub('air'), t_(' V g')], tag='Q14a2')
ink_line(p, R[2], [t_('U = 1.20 kg m'), sup('−3'),
                   t_(' × 5.00 × 10'), sup('−2'), t_(' m'), sup('3'),
                   t_(' × 9.81 N kg'), sup('−1'), t_(' = 0.5886 N')],
         tag='Q14a3')
ink_line(p, R[3], [t_('W = m g')], tag='Q14a4')
ink_line(p, R[4], [t_('W = 9.20 × 10'), sup('−3'),
                   t_(' kg × 9.81 N kg'), sup('−1'), t_(' = 0.0903 N')],
         tag='Q14a5')
ink_line(p, R[5], [t_('Resultant force = U − W')], tag='Q14a6')
ink_line(p, R[6], [t_('Resultant force = 0.5886 N − 0.0903 N = 0.498 N upwards')],
         tag='Q14a7')
tail_write(p, 653.37, [t_('0.5 N')], tag='Q14a')
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Initially air resistance is zero and upthrust is greater')],
         tag='Q14b1')
ink_line(p, R[1], [t_('than weight so resultant force acts upwards.')], tag='Q14b2')
ink_line(p, R[2], [t_('Balloon accelerates upwards and its speed increases.')],
         tag='Q14b3')
ink_line(p, R[4], [t_('Speed increases so downward air resistance increases.')],
         tag='Q14b4')
ink_line(p, R[5], [t_('Upthrust and weight stay constant as balloon rises.')],
         tag='Q14b5')
ink_line(p, R[6], [t_('Resultant upward force decreases so acceleration decreases.')],
         tag='Q14b6')
ink_line(p, R[8], [t_('Eventually upthrust equals weight plus air resistance.')],
         tag='Q14b7')
ink_line(p, R[9], [t_('Forces balance and resultant force is zero.')], tag='Q14b8')
ink_line(p, R[11], [t_('Balloon then moves upwards at constant terminal velocity.')],
         tag='Q14b9')

# ---- p16-17 / Q15 (7): ball and wall ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('v'), sub('H'), t_(' = u cos 49.0°')], tag='Q15a1')
ink_line(p, R[1], [t_('v'), sub('H'), t_(' = 9.70 m s'), sup('−1'),
                   t_(' × cos 49.0° = 6.36 m s'), sup('−1')], tag='Q15a2')
ink_line(p, R[2], [t_('Horizontal acceleration is zero so s = v'), sub('H'),
                   t_(' t')], tag='Q15a3')
ink_line(p, R[3], [t_('t = '), fr([t_('s')], [t_('v'), sub('H')])], tag='Q15a4')
ink_line(p, R[4], [t_('t = '),
                   fr([t_('5.00 m')], [t_('6.36 m s'), sup('−1')]),
                   t_(' = 0.786 s')], tag='Q15a5')
ink_line(p, R[5], [t_('Time to reach wall is about 0.8 s.')], tag='Q15a6')
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('v'), sub('V'), t_(' = u sin 49.0°')], tag='Q15b1')
ink_line(p, R[1], [t_('v'), sub('V'), t_(' = 9.70 m s'), sup('−1'),
                   t_(' × sin 49.0° = 7.32 m s'), sup('−1')], tag='Q15b2')
ink_line(p, R[2], [t_('Take upwards as positive so acceleration is −g.')],
         tag='Q15b3')
ink_line(p, R[3], [t_('s = v'), sub('V'), t_(' t − '), HALF, t_(' g t'), sup('2')],
         tag='Q15b4')
ink_line(p, R[4], [t_('s = 7.32 m s'), sup('−1'), t_(' × 0.786 s − '), HALF,
                   t_(' × 9.81 m s'), sup('−2'), t_(' × (0.786 s)'),
                   sup('2')], tag='Q15b5')
ink_line(p, R[5], [t_('s = 2.72 m above release point at the wall')], tag='Q15b6')
ink_line(p, R[7], [t_('2.72 m is less than 3.00 m so ball does not go over wall.')],
         tag='Q15b7')

# ---- p18-19 / Q16 (7): skaters ----
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Total momentum before a collision equals total momentum')],
         tag='Q16a1')
ink_line(p, R[1], [t_('after the collision')], tag='Q16a2')
ink_line(p, R[2], [t_('provided no resultant external force acts on the system.')],
         tag='Q16a3')
ink_line(p, R[4], [t_('p = m v')], tag='Q16b1')
ink_line(p, R[5], [t_('Momentum before = 65 kg × 5.5 m s'), sup('−1'),
                   t_(' + 60 kg × 7.5 m s'), sup('−1')], tag='Q16b2')
ink_line(p, R[6], [t_('Momentum before = 357.5 N s + 450.0 N s = 807.5 N s')],
         tag='Q16b3')
ink_line(p, R[7], [t_('Mass after collision = 65 kg + 60 kg = 125 kg')], tag='Q16b4')
ink_line(p, R[8], [t_('Momentum after = 125 kg × 6.2 m s'), sup('−1'),
                   t_(' = 775.0 N s')], tag='Q16b5')
ink_line(p, R[10], [t_('775.0 N s is less than 807.5 N s so momentum is not conserved.')],
         tag='Q16b6')
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Forces act between the skaters during the collision.')],
         tag='Q16c1')
ink_line(p, R[1], [t_('Work is done by these forces as the skaters lock together.')],
         tag='Q16c2')
ink_line(p, R[2], [t_('That work is not recovered as kinetic energy.')], tag='Q16c3')
ink_line(p, R[3], [t_('Kinetic energy is transferred to thermal energy')],
         tag='Q16c4')
ink_line(p, R[4], [t_('so combined kinetic energy decreases.')], tag='Q16c5')

# ---- p20-21 / Q17 (9): foraminifera ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('At terminal velocity resultant force is zero.')], tag='Q17ai1')
ink_line(p, R[1], [t_('Drag D plus upthrust U balances weight W.')], tag='Q17ai2')
ink_line(p, R[2], [t_('W = m g')], tag='Q17ai3')
ink_line(p, R[3], [t_('W = 1.15 × 10'), sup('−8'),
                   t_(' kg × 9.81 N kg'), sup('−1'),
                   t_(' = 1.128 × 10'), sup('−7'), t_(' N')], tag='Q17ai4')
ink_line(p, R[4], [t_('D = W − U')], tag='Q17ai5')
ink_line(p, R[5], [t_('D = 1.128 × 10'), sup('−7'), t_(' N − 4.37 × 10'),
                   sup('−8'), t_(' N = 6.91 × 10'), sup('−8'), t_(' N')],
         tag='Q17ai6')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Radius r = '), fr([t_('9.2 × 10'), sup('−4'), t_(' m')],
                                         [t_('2')]),
                   t_(' = 4.6 × 10'), sup('−4'), t_(' m')], tag='Q17aii1')
ink_line(p, R[1], [t_('D = 6 π η r v')], tag='Q17aii2')
ink_line(p, R[2], [t_('v = '),
                   fr([t_('6.91 × 10'), sup('−8'), t_(' N')],
                      [t_('6 π × 1.41 × 10'), sup('−3'),
                       t_(' Pa s × 4.6 × 10'), sup('−4'), t_(' m')])],
         tag='Q17aii3')
ink_line(p, R[3], [t_('v = 5.65 × 10'), sup('−3'), t_(' m s'), sup('−1')],
         tag='Q17aii4')
tail_write(p, 263.53, [t_('5.7 × 10'), sup('−3'), t_(' m s'), sup('−1')],
           tag='Q17aii')
ink_line(p, R[4], [t_('Deeper water is colder so viscosity increases.')], tag='Q17b1')
ink_line(p, R[5], [t_('Stokes drag D = 6 π η r v is larger at the same speed.')],
         tag='Q17b2')
ink_line(p, R[6], [t_('Weight of the foram stays constant.')], tag='Q17b3')
ink_line(p, R[7], [t_('Density of seawater increases with depth')],
         tag='Q17b4')
ink_line(p, R[8], [t_('so upthrust on the foram increases.')], tag='Q17b5')
ink_line(p, R[9], [t_('At terminal velocity drag balances weight minus upthrust.')],
         tag='Q17b6')
ink_line(p, R[10], [t_('Larger upthrust means smaller drag is needed for balance.')],
         tag='Q17b7')
ink_line(p, R[11], [t_('Larger viscosity gives that drag at a lower speed.')],
         tag='Q17b8')
ink_line(p, R[13], [t_('Therefore, terminal velocity decreases as foram sinks deeper.')],
         tag='Q17b9')

# ---- p22-23 / Q18 (9): shunting engine ----
p = 21
# horizontal arrows from the printed centre (246.88, 403.80), lengths
# proportional to force at 0.8 pt per 1000 N and 96 + 24 = 120 pt
arrow(doc[p], 256.5, 403.8, 376.5, 403.8, width=1.6)
arrow(doc[p], 237.3, 391.8, 141.3, 391.8, width=1.6)
arrow(doc[p], 237.3, 415.8, 213.3, 415.8, width=1.6)
ink_at(p, 45, 380, [t_('force from truck 1.2 × 10'), sup('5'), t_(' N')],
       size=NOTE, tag='Q18a truck label')
ink_at(p, 270, 380, [t_('force from rails 1.5 × 10'), sup('5'), t_(' N')],
       size=NOTE, tag='Q18a rails label')
ink_at(p, 45, 438, [t_('air resistance 3.0 × 10'), sup('4'), t_(' N')],
       size=NOTE, tag='Q18a air label')
ink_at(p, 45, 545, [t_('Constant velocity so resultant force is zero.')],
       tag='Q18a route1')
ink_at(p, 45, 575, [t_('Air resistance = 1.5 × 10'), sup('5'),
                    t_(' N − 1.2 × 10'), sup('5'),
                    t_(' N = 3.0 × 10'), sup('4'), t_(' N')],
       tag='Q18a route2')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Newton third law pair forces have equal magnitude')],
         tag='Q18b1')
ink_line(p, R[1], [t_('and act in opposite directions.')], tag='Q18b2')
ink_line(p, R[2], [t_('Pair forces are the same type of force')], tag='Q18b3')
ink_line(p, R[3], [t_('and act on different bodies.')], tag='Q18b4')
ink_line(p, R[4], [t_('Weight and normal contact force both act on the engine.')],
         tag='Q18b5')
ink_line(p, R[5], [t_('They act on the same body and not on different bodies.')],
         tag='Q18b6')
ink_line(p, R[6], [t_('Weight is a gravitational force on the engine.')], tag='Q18b7')
ink_line(p, R[7], [t_('Normal force is a contact force on the engine.')], tag='Q18b8')
ink_line(p, R[8], [t_('Different types on the same body cannot be a pair')],
         tag='Q18b9')
ink_line(p, R[9], [t_('so the student suggestion is not correct.')], tag='Q18b10')

# ---- p24-25 / Q19 (9): cyclist ----
p = 23
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Forward force acts along the slope and distance is along slope.')],
         tag='Q19a1')
ink_line(p, R[1], [t_('ΔW = F Δx')], tag='Q19a2')
ink_line(p, R[2], [t_('ΔW = 150 N × 215 m = 32250 J')], tag='Q19a3')
ink_line(p, R[3], [t_('ΔW = 3.23 × 10'), sup('4'),
                   t_(' J which is about 3 × 10'), sup('4'), t_(' J')],
         tag='Q19a4')
ink_line(p, R[4], [t_('Δh = 215 m × sin 4.0° = 14.998 m')], tag='Q19bi1')
ink_line(p, R[5], [t_('ΔE'), sub('grav'), t_(' = m g Δh')], tag='Q19bi2')
ink_line(p, R[6], [t_('ΔE'), sub('grav'),
                   t_(' = 90 kg × 9.81 N kg'), sup('−1'),
                   t_(' × 14.998 m = 13241 J')], tag='Q19bi3')
ink_line(p, R[7], [t_('Total work = work against gravity plus work against air resistance')],
         tag='Q19bi4')
ink_line(p, R[8], [t_('Work against air resistance = 32250 J − 13241 J')],
         tag='Q19bi5')
ink_line(p, R[9], [t_('Work against air resistance = 19009 J = 1.90 × 10'),
                   sup('4'), t_(' J')], tag='Q19bi6')
tail_write(p, 728.36, [t_('2.0 × 10'), sup('4'), t_(' J')], tag='Q19bi')
p = 24
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Gravity and air resistance are the only significant forces')],
         tag='Q19bii1')
ink_line(p, R[1], [t_('opposing the motion of the bicycle.')], tag='Q19bii2')
ink_line(p, R[2], [t_('On the horizontal road cyclist does no work against gravity.')],
         tag='Q19c1')
ink_line(p, R[3], [t_('No backward force from gravity acts along the road.')],
         tag='Q19c2')
ink_line(p, R[4], [t_('Air resistance is unchanged at first at the same speed.')],
         tag='Q19c3')
ink_line(p, R[5], [t_('Resultant force acts forwards so speed increases.')], tag='Q19c4')


# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature (Q18(a) arrows, with
# the equal total arrow length mark ticked beside the balance line
# below the diagram).  Either/or and alternative points follow the
# printed route only and are ticked once: Q12(a) stress route not
# breaking force or minimum area, Q15(b) timed suvat route not
# maximum height, Q16(c) work not recovered, Q19(b)(ii) only
# significant forces, and Q19(c) no work against gravity.  Q14(b)
# is the starred six-marker: six indicative-content points are
# ticked where each completes, as in prior papers.  The MS caps
# the final mark at 4 indicative marks plus 2 linkage marks, so
# these six ticks show the points that secure full marks rather
# than six separate indicative marks.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (5): resultant definition, acceleration, power
_rt(7, 1, 'Q11a vector sum of all forces')
_rt(7, 3, 'Q11b use F equals m a')
_rt(7, 5, 'Q11b acceleration value')
_rt(7, 7, 'Q11c use P equals F v')
_rt(7, 9, 'Q11c power value')
# Q12 (7): stress comparison, gradient stiffness, Young modulus
_rt(9, 0, 'Q12a use stress equals F over A')
_rt(9, 1, 'Q12a stress value')
_rt(9, 5, 'Q12a comparison and conclusion wire supports weight')
_rt(10, 2, 'Q12bi gradient of straight line section')
_rt(10, 3, 'Q12bi stiffness value')
_rt(10, 4, 'Q12bii use k equals E A over x')
_rt(10, 6, 'Q12bii Young modulus value')
# Q13 (7): equal moments, handle further, moments about wheel
_rt(11, 1, 'Q13a moments due to P and R equal')
_rt(11, 2, 'Q13a moment force perpendicular distance')
_rt(11, 5, 'Q13a handle further so P less than R')
_rt(12, 0, 'Q13b weight 400 N')
_rt(12, 3, 'Q13b moment equals F x about wheel')
_rt(12, 4, 'Q13b principle of moments substitution')
_rt(12, 5, 'Q13b distance x value')
# Q14 (10): upthrust resultant, then starred explain indicative points
_rt(13, 0, 'Q14a upthrust equals weight of air displaced')
_rt(13, 2, 'Q14a use density volume upthrust value')
_rt(13, 4, 'Q14a use W equals m g weight value')
_rt(13, 6, 'Q14a resultant force value')
_rt(14, 1, 'Q14b IC1 upthrust greater than weight no air resistance')
_rt(14, 2, 'Q14b IC2 balloon accelerates upwards')
_rt(14, 5, 'Q14b IC3 air resistance increases upthrust weight constant')
_rt(14, 6, 'Q14b IC4 resultant force and acceleration decrease')
_rt(14, 8, 'Q14b IC5 forces balance resultant zero')
_rt(14, 11, 'Q14b IC6 constant terminal velocity')
# Q15 (7): horizontal time, vertical height and conclusion
_rt(15, 1, 'Q15a horizontal component trigonometry')
_rt(15, 3, 'Q15a use s equals v t')
_rt(15, 4, 'Q15a time value')
_rt(16, 1, 'Q15b vertical component trigonometry')
_rt(16, 4, 'Q15b use suvat substitution')
_rt(16, 5, 'Q15b height value')
_rt(16, 7, 'Q15b conclusion ball does not go over wall')
# Q16 (7): momentum principle, comparison, work not recovered
_rt(17, 1, 'Q16a total momentum before equals after')
_rt(17, 2, 'Q16a provided no resultant external force')
_rt(17, 4, 'Q16b use p equals m v')
_rt(17, 8, 'Q16b momentum before and after values')
_rt(17, 10, 'Q16b conclusion momentum not conserved')
_rt(18, 0, 'Q16c forces act between skaters')
_rt(18, 2, 'Q16c work not recovered as kinetic energy')
# Q17 (9): drag balance, Stokes velocity, sinking deeper
_rt(19, 1, 'Q17ai Newton first law drag upthrust balance weight')
_rt(19, 3, 'Q17ai use W equals m g')
_rt(19, 5, 'Q17ai drag value')
_rt(20, 2, 'Q17aii use Stokes law substitution')
_rt(20, 3, 'Q17aii terminal velocity value')
_rt(20, 5, 'Q17b viscosity increases drag larger same speed')
_rt(20, 6, 'Q17b weight stays constant')
_rt(20, 8, 'Q17b density increases upthrust increases')
_rt(20, 13, 'Q17b terminal velocity decreases')
# Q18 (9): three horizontal arrows and equal lengths, third law pair
tick(21, 391.8, 'Q18a force from truck to left arrow')
tick(21, 415.8, 'Q18a air resistance to left arrow')
tick(21, 403.8, 'Q18a force from rails to right arrow')
tick(21, 569.0, 'Q18a total left arrow length equals right')
_rt(22, 1, 'Q18b equal magnitude opposite directions')
_rt(22, 2, 'Q18b same type of force')
_rt(22, 3, 'Q18b act on different bodies')
_rt(22, 4, 'Q18b both forces act on engine')
_rt(22, 7, 'Q18b gravitational force and contact force')
# Q19 (9): work up slope, air resistance work, horizontal road
_rt(23, 2, 'Q19a use work equals F x substitution')
_rt(23, 3, 'Q19a work value')
_rt(23, 4, 'Q19bi trigonometry height gain')
_rt(23, 6, 'Q19bi use gravitational energy m g h')
_rt(23, 7, 'Q19bi total work gravity plus air resistance')
_rt(23, 9, 'Q19bi work against air resistance value')
_rt(24, 1, 'Q19bii gravity and air resistance only significant forces')
_rt(24, 2, 'Q19c no work against gravity')
_rt(24, 4, 'Q19c speed increases')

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
