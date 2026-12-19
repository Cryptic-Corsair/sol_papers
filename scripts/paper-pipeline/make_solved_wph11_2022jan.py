"""WPH11/01 January 2022 (P67154A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson mark scheme
(WPH11_01_MS_2201) with the examiner report (WPH11_01_2201_ER) for
emphasis.  The legacy solved version in the registry was not copied or
consulted for wording.  Machinery follows the June 2021 generator;
geometry surveyed fresh from this QP.  Official sources fetched by
fetch_sources_wph11_2022jan.py (que_20220111, rms_20220303,
pef_20220303).  Repo QP copy is byte-identical to official; repo MS
text is identical.

Rubric: playbook 5.3 incl 5.3.8 pupil-route lessons.  Symbolic
equation before values, substitution behind every derived value,
bridge big jumps, plain linked language, commas near-zero, staged
Q14, stacked fractions, one relation per line, signs and tails exactly
as the MS, MCQ notes all explained.

Tick retrofit (Jan 2014 standard, commit 39fa47f, as applied to
Jan 2020 in 04fb38b, Jan 2021 in e33067c and June 2021 in 9201fd9).
Small blue ticks in the right margin at x 541.5 to 548.5, clear of the
printed border, Section B only and no MCQ ticks.  One tick where each
of the 70 Section B marks lands, at the line or diagram feature that
completes the mark.  Answer wording and layout are unchanged.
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

SRC = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2022-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2022-jan-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P67154A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'WPH11_01_MS_2201' in _all_ms and 'P67154A' in _all_ms
assert 'Mark Scheme (Results)' in _all_ms and 'January 2022' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 14, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

MARKS = {11: 7, 12: 8, 13: 9, 14: 6, 15: 10, 16: 10, 17: 11, 18: 9}
PARTS = {11: (2, 2, 3), 12: (2, 4, 2), 13: (3, 3, 3), 14: (6,),
         15: (2, 4, 4), 16: (2, 2, 2, 4), 17: (2, 3, 2, 4),
         18: (2, 4, 3)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'A', 2: 'D', 3: 'A', 4: 'C', 5: 'C', 6: 'B', 7: 'B',
          8: 'A', 9: 'C', 10: 'B'}
# Q11
m11 = 1.80e17 / 2.19e3
p11b = 5.90e12 * 15.0e3
v11 = (1.80e17 + p11b) / (m11 + 5.90e12)
assert round(m11 / 1e13, 2) == 8.22 and round(m11 / 1e13, 1) == 8.2
assert round(p11b / 1e16, 2) == 8.85
assert round((1.80e17 + p11b) / 1e17, 3) == 2.685
assert round((m11 + 5.90e12) / 1e13, 2) == 8.81
assert round(v11 / 1e3, 2) == 3.05
# printed route reproduces: guard digits in totals
assert round(2.685e17 / 8.81e13 / 1e3, 2) == 3.05
# Q12
e12lift = 2250 * 9.81 * 40.0
e12cw = 1300 * 9.81 * 40.0
p12 = (e12lift - e12cw) / 30.0
assert round(e12lift / 1e5, 3) == 8.829 and round(e12cw / 1e5, 3) == 5.101
assert round((e12lift - e12cw) / 1e5, 3) == 3.728
assert round(p12 / 1e3, 1) == 12.4 and round(p12 / 1e3) == 12
assert round(12.4 / (12.4 + 3.6), 3) == 0.775
assert round(12.4 / (12.4 + 3.6), 2) == 0.78
# Q13
t13 = 650 / (2 * math.cos(math.radians(76)))
half13 = 60 / math.sin(math.radians(76))
eps13 = (2 * half13 - 120) / 120
sig13 = t13 / 3.14e-4
assert round(t13 / 1e3, 2) == 1.34 and round(t13 / 1e3, 1) == 1.3
assert round(half13, 2) == 61.84
assert round(2 * 61.84 - 120, 2) == 3.68
assert round(3.68 / 120, 3) == 0.031
assert round(eps13, 3) == 0.031 and round(eps13, 2) == 0.03
assert round(sig13 / 1e6, 2) == 4.28
assert round(4.28e6 / 0.031 / 1e8, 2) == 1.38
assert round(sig13 / eps13 / 1e8, 1) == 1.4
# Q15 guard-digit route: V = 1.385e-5, submerged 8.73e-6, mass 8.73e-3
vol15 = math.pi * 0.0105 ** 2 * 0.040
m15 = 0.63 * vol15 * 1.0e3
vbrass15 = m15 / 8.7e3
mgold15 = vbrass15 * 19.3e3
vwater15 = mgold15 / 1.0e3
assert round(vol15 / 1e-5, 3) == 1.385
assert round(0.63 * 1.385e-5 / 1e-6, 2) == 8.73
assert round(m15 / 1e-3, 2) == 8.73 and round(m15 / 1e-3, 1) == 8.7
assert round(m15 / 1e-3) == 9
assert round(vbrass15 / 1e-6, 2) == 1.00
assert round(mgold15, 3) == 0.019
assert round(vwater15 / 1e-5, 2) == 1.94
assert round(0.0193 / 1.0e3 / 1e-5, 2) == 1.93  # printed MS guard route
assert vwater15 > vol15
# Q16
ek16 = 0.5 * 0.012 * 0.080 ** 2
f16 = ek16 / (0.5 * 0.050)
k16 = f16 / 0.050
assert round(ek16 / 1e-5, 2) == 3.84 and round(ek16 / 1e-5, 1) == 3.8
assert round(ek16 / 1e-5) == 4
assert round(f16 / 1e-3, 2) == 1.54 and round(f16 / 1e-3, 1) == 1.5
assert round(k16, 3) == 0.031 and round(k16, 2) == 0.03
# Q17
drag17 = 6 * math.pi * 7.1e-2 * 2.25e-3 * 5.2e-3
vmax17 = 2.3e-5 / (6 * math.pi * 7.1e-2 * 2.25e-3)
assert round(drag17 / 1e-5, 1) == 1.6
assert round((2.3e-5 - drag17) / 1e-6) == 7
assert round(vmax17 / 1e-3, 2) == 7.64 and round(vmax17 / 1e-3, 1) == 7.6
# Q18 printed route with 31.7 and 14.8 reproduces MS -2.12
vx18 = 35 * math.cos(math.radians(25))
vy18 = 35 * math.sin(math.radians(25))
t18 = 100 / 31.7
s18 = 14.8 * t18 - 0.5 * 9.81 * t18 ** 2
assert round(vx18, 1) == 31.7 and round(vx18) == 32
assert round(vy18, 1) == 14.8 and round(vy18) == 15
assert round(t18, 2) == 3.15
assert round(s18, 2) == -2.12 and abs(s18) < 3.0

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
# =====================================================================
# geometry surveyed fresh from this QP (rows, tails, MCQ boxes)
# =====================================================================
HARD_ROWS = {
    7: [343.01, 371.19, 399.36, 427.54,
        531.68, 559.86, 588.03, 616.21],
    8: [150.86, 179.03, 207.21, 235.38, 263.56, 291.74, 319.91, 348.09],
    9: [452.73, 480.91, 509.09, 537.26],
    10: [174.81, 202.99, 231.16, 259.34, 287.52, 315.69, 343.87, 372.04,
         462.15, 490.33, 518.51, 546.68],
    11: [614.78, 642.96, 671.14, 699.31, 727.49, 755.66],
    12: [300.03, 328.2, 356.38, 384.56, 412.73, 440.91,
         559.24, 587.42, 615.59, 643.77, 671.94, 700.12],
    13: [379.8, 407.98, 436.15, 464.33, 492.51, 520.68, 548.86, 577.03,
         605.21, 633.39, 661.56, 689.74],
    15: [361.36, 389.54, 417.71, 445.89,
         536.03, 564.21, 592.38, 620.56, 648.74, 676.91, 705.09, 733.26],
    16: [164.86, 193.03, 221.21, 249.38, 277.56, 305.74],
    17: [473.45, 501.63, 529.8, 557.98,
         624.12, 652.3, 680.47, 708.65],
    18: [112.86, 141.03, 169.21, 197.38],
    19: [160.81, 188.99, 217.16,
         369.29, 397.46, 425.64, 453.82, 481.99, 510.17,
         604.5, 632.68, 660.85, 689.03, 717.2],
    20: [150.83, 179.01, 207.19, 235.36, 263.54, 291.71, 319.89, 348.07],
    21: [344.94, 373.11],
    22: [136.83, 165.01, 193.19, 221.36, 249.54, 277.71, 305.89, 334.07,
         362.24, 390.42,
         456.54, 484.72, 512.9, 541.07, 569.25, 597.42],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {8: [376.24], 10: [574.85], 12: [469.07, 728.28],
              17: [736.81], 18: [225.55], 19: [538.33, 745.37],
              21: [401.28, 429.46]}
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
    (1, 60.6, [446.5, 470.5, 494.5, 518.5], 0, 330, 452,
     'Final displacement is 2.0 m from zero. Gradient is 3 m divided by '
     '6 s so velocity is 0.5 and A is correct.'),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 3, 405, 668,
     'Force and acceleration have direction so are vectors. '
     'Mass is a scalar so D is correct.'),
    (2, 65.1, [566.5, 590.5, 614.5, 638.5], 0, 180, 572,
     'Velocity falls through zero so displacement rises then falls. '
     'Gradient starts positive and ends negative so A is correct.'),
    (3, 60.6, [410.5, 458.5, 506.5, 554.5], 2, 330, 416,
     'Perpendicular components add as squares under the root. '
     'Angle to vertical uses tan of 8 divided by 5 so C is correct.'),
    (4, 65.1, [134.5, 170.5, 206.5, 242.5], 2, 240, 140,
     'From rest s is half g t squared. So g is 2 times 0.32 divided '
     'by 0.63 squared and C is correct.'),
    (4, 65.1, [542.5, 566.5, 590.5, 614.5], 1, 240, 548,
     'Greater viscosity gives more drag at the same speed. '
     'Terminal velocity is lower so gradient is smaller and B is correct.'),
    (5, 60.6, [350.5, 374.5, 398.5, 422.5], 1, 200, 356,
     'Q is person on trolley and R is trolley on person. '
     'Same type of force on different objects so B is correct.'),
    (5, 60.6, [554.5, 578.5, 614.5, 650.5], 0, 200, 560,
     'Twice the diameter gives four times the cross-sectional area. '
     'Same breaking stress needs four times the force so A is correct.'),
    (6, 65.1, [266.5, 290.5, 314.5, 338.5], 2, 200, 272,
     'P is further from the centre of mass than Q. '
     'Moments about the centre balance so Q is larger and C is correct.'),
    (6, 65.1, [458.5, 482.5, 506.5, 530.5], 1, 340, 464,
     'A newton is kg m per second squared so B pairs force with momentum. '
     'The other rows are equivalent units.'),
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

# ---- p8-9 / Q11 (7): asteroids ----
p = 7
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Total momentum before a collision equals total momentum after it.')],
         tag='Q11a1')
ink_line(p, R[1], [t_('This holds provided no external resultant force acts on the system.')],
         tag='Q11a2')
ink_line(p, R[3], [t_('p = mv')], tag='Q11bi1')
ink_line(p, R[4], [t_('m'), sub('A'), t_(' = '),
                   fr([t_('1.80 × 10'), sup('17'), t_(' kg m s'), sup('−1')],
                      [t_('2.19 × 10'), sup('3'), t_(' m s'), sup('−1')])],
         tag='Q11bi2')
ink_line(p, R[5], [t_('m'), sub('A'), t_(' = 8.22 × 10'), sup('13'),
                   t_(' kg so about 8.2 × 10'), sup('13'), t_(' kg.')],
         tag='Q11bi3')
p = 8
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Total momentum before equals total momentum after.')],
         tag='Q11bii1')
ink_line(p, R[1], [t_('p'), sub('A'), t_(' + p'), sub('B'),
                   t_(' = (m'), sub('A'), t_(' + m'), sub('B'), t_(')v')],
         tag='Q11bii2')
ink_line(p, R[2], [t_('p = mv for asteroid B before the collision.')],
         tag='Q11bii3')
ink_line(p, R[3], [t_('p'), sub('B'), t_(' = 5.90 × 10'), sup('12'),
                   t_(' × 15.0 × 10'), sup('3'),
                   t_(' = 8.85 × 10'), sup('16'), t_(' kg m s'), sup('−1')],
         tag='Q11bii4')
ink_line(p, R[4], [t_('Total momentum = 1.80 × 10'), sup('17'),
                   t_(' + 0.885 × 10'), sup('17'),
                   t_(' = 2.685 × 10'), sup('17'), t_(' kg m s'), sup('−1')],
         tag='Q11bii5')
ink_line(p, R[5], [t_('Combined mass = 8.22 × 10'), sup('13'),
                   t_(' + 0.59 × 10'), sup('13'),
                   t_(' = 8.81 × 10'), sup('13'), t_(' kg')],
         tag='Q11bii6')
ink_line(p, R[6], [t_('v = '),
                   fr([t_('2.685 × 10'), sup('17'), t_(' kg m s'), sup('−1')],
                      [t_('8.81 × 10'), sup('13'), t_(' kg')])],
         tag='Q11bii7')
ink_line(p, R[7], [t_('v = 3.05 × 10'), sup('3'), t_(' m s'), sup('−1')],
         tag='Q11bii8')
tail_write(p, 376.24, [t_('3.05 × 10'), sup('3'), t_(' m s'), sup('−1')],
           x=445.0, tag='Q11-tail')

# ---- p10-11 / Q12 (8): lift and counterweight ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('As the lift rises the counterweight falls.')], tag='Q12a1')
ink_line(p, R[1], [t_('Its gravitational potential energy decreases.')],
         tag='Q12a2')
ink_line(p, R[2], [t_('That energy is transferred to the lift.')],
         tag='Q12a3')
ink_line(p, R[3], [t_('Motor supplies only remaining energy so work required is reduced.')], tag='Q12a4')
p = 10
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ΔE'), sub('grav'), t_(' = mgΔh')], tag='Q12b1')
ink_line(p, R[1], [t_('Gain for lift = 2250 × 9.81 × 40.0 = 8.829 × 10'), sup('5'),
                   t_(' J')], tag='Q12b2')
ink_line(p, R[2], [t_('Loss for counterweight = 1300 × 9.81 × 40.0 = 5.101 × 10'),
                   sup('5'), t_(' J')], tag='Q12b3')
ink_line(p, R[3], [t_('Energy from motor = 8.829 × 10'), sup('5'),
                   t_(' − 5.101 × 10'), sup('5'),
                   t_(' = 3.728 × 10'), sup('5'), t_(' J')], tag='Q12b4')
ink_line(p, R[5], [t_('P = '), fr([t_('W')], [t_('t')])], tag='Q12b5')
ink_line(p, R[6], [t_('P = '),
                   fr([t_('3.728 × 10'), sup('5'), t_(' J')], [t_('30.0 s')])],
         tag='Q12b6')
ink_line(p, R[7], [t_('P = 12.4 kW so about 12 kW.')], tag='Q12b7')
ink_line(p, R[8], [t_('Efficiency = '),
                   fr([t_('useful power output')], [t_('total power input')])],
         tag='Q12c1')
ink_line(p, R[9], [t_('Total input is useful output plus dissipated power.')],
         tag='Q12c2')
ink_line(p, R[10], [t_('Efficiency = '),
                    fr([t_('12.4 kW')], [t_('12.4 kW + 3.6 kW')]),
                    t_(' = 0.775')], tag='Q12c3')
ink_line(p, R[11], [t_('Efficiency = 0.78')], tag='Q12c4')
tail_write(p, 574.85, [t_('0.78')], x=445.0, tag='Q12c-tail')

# ---- p12-13 / Q13 (9): Tyrolean traverse ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The climber is in equilibrium so vertical forces balance.')],
         tag='Q13a1')
ink_line(p, R[1], [t_('Each rope side makes 76° with the vertical.')], tag='Q13a2')
ink_line(p, R[2], [t_('Vertical component of each tension = T cos 76°.')],
         tag='Q13a3')
ink_line(p, R[3], [t_('650 = 2 × T cos 76°')], tag='Q13a4')
ink_line(p, R[4], [t_('T = '),
                   fr([t_('650 N')], [t_('2 cos 76°')])], tag='Q13a5')
ink_line(p, R[5], [t_('T = 1.34 × 10'), sup('3'),
                   t_(' N so about 1.3 × 10'), sup('3'), t_(' N.')],
         tag='Q13a6')
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Half the unstretched rope is 60 m along the horizontal.')],
         tag='Q13bi1')
ink_line(p, R[1], [t_('Stretched half length = '),
                   fr([t_('60 m')], [t_('sin 76°')]),
                   t_(' = 61.84 m')], tag='Q13bi2')
ink_line(p, R[2], [t_('Stretched length = 2 × 61.84 = 123.68 m')], tag='Q13bi3')
ink_line(p, R[3], [t_('Extension Δx = 123.68 − 120 = 3.68 m')], tag='Q13bi4')
ink_line(p, R[4], [t_('ε = '), fr([t_('Δx')], [t_('x')])], tag='Q13bi5')
ink_line(p, R[5], [t_('ε = '), fr([t_('3.68 m')], [t_('120 m')]),
                   t_(' = 0.031')], tag='Q13bi6')
tail_write(p, 469.07, [t_('0.03')], x=445.0, tag='Q13bi-tail')
ink_line(p, R[6], [t_('σ = '), fr([t_('F')], [t_('A')]),
                   t_(' with F equal to the tension from part (a).')],
         tag='Q13bii1')
ink_line(p, R[7], [t_('σ = '),
                   fr([t_('1.34 × 10'), sup('3'), t_(' N')],
                      [t_('3.14 × 10'), sup('−4'), t_(' m'), sup('2')]),
                   t_(' = 4.28 × 10'), sup('6'), t_(' Pa')], tag='Q13bii2')
ink_line(p, R[8], [t_('E = '), fr([t_('σ')], [t_('ε')])], tag='Q13bii3')
ink_line(p, R[9], [t_('E = '),
                   fr([t_('4.28 × 10'), sup('6'), t_(' Pa')], [t_('0.031')])],
         tag='Q13bii4')
ink_line(p, R[10], [t_('E = 1.38 × 10'), sup('8'), t_(' Pa')], tag='Q13bii5')
tail_write(p, 728.28, [t_('1.4 × 10'), sup('8'), t_(' Pa')], x=445.0,
           tag='Q13bii-tail')

# ---- p14 / Q14 (6, starred): lift scales, staged ----
p = 13
STAGES14 = [
    'The scales read the force of the scales on the student. '
    'This upward reaction force is what the student feels from the scales.',
    'At constant velocity the resultant force on the student is zero. '
    'Reaction therefore equals weight and the reading is 600 N.',
    'As the lift decelerates to rest the student has a resultant force downwards. '
    'Reaction is then less than weight so the reading falls below 600 N. '
    'At rest the reading returns to 600 N.',
]
_rows14 = HARD_ROWS[p]
_i14 = 0
for _si, _stage in enumerate(STAGES14):
    if _si:
        _i14 += 2                      # blank rows between stages
    _line = ''
    for _wd in _stage.split(' '):
        _trial = (_line + ' ' + _wd).strip()
        if hand_len(_trial, MAIN) + 45 > 481 and _line:
            ink_line(p, _rows14[_i14], [t_(_line)], tag='Q14-s%d' % _si)
            _i14 += 1
            _line = _wd
        else:
            _line = _trial
    if _line:
        ink_line(p, _rows14[_i14], [t_(_line)], tag='Q14-s%d' % _si)
        _i14 += 1
print('Q14 rows used', _i14, 'of', len(_rows14))

# ---- p16-17 / Q15 (10): floating cylinder ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Upthrust equals the weight of water displaced.')],
         tag='Q15a1')
ink_line(p, R[2], [t_('When floating partly submerged the upthrust equals the cylinder weight.')],
         tag='Q15a2')
ink_line(p, R[3], [t_('So the brass cylinder floats.')], tag='Q15a3')
ink_line(p, R[4], [t_('Radius is half of 2.1 cm so r = 1.05 cm = 0.0105 m.')],
         tag='Q15bi1')
ink_line(p, R[5], [t_('V = πr'), sup('2'), t_('l')], tag='Q15bi2')
ink_line(p, R[6], [t_('V = π × 0.0105'), sup('2'),
                   t_(' × 0.040 = 1.385 × 10'), sup('−5'), t_(' m'), sup('3')],
         tag='Q15bi3')
ink_line(p, R[7], [t_('Submerged volume = 0.63 × 1.385 × 10'), sup('−5'),
                   t_(' = 8.73 × 10'), sup('−6'), t_(' m'), sup('3')],
         tag='Q15bi4')
ink_line(p, R[8], [t_('Floating mass equals mass of water displaced.')],
         tag='Q15bi5')
ink_line(p, R[9], [t_('ρ = '), fr([t_('m')], [t_('V')]),
                   t_(' so m = ρV.')], tag='Q15bi6')
ink_line(p, R[10], [t_('m = 1.0 × 10'), sup('3'), t_(' × 8.73 × 10'), sup('−6'),
                    t_(' = 8.73 × 10'), sup('−3'), t_(' kg')], tag='Q15bi7')
ink_line(p, R[11], [t_('Mass is about 9 × 10'), sup('−3'), t_(' kg.')],
         tag='Q15bi8')
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Gold volume equals brass volume and not whole cylinder volume.')],
         tag='Q15bii1')
ink_line(p, R[1], [t_('ρ = '), fr([t_('m')], [t_('V')]),
                   t_(' so brass volume = '),
                   fr([t_('8.73 × 10'), sup('−3'), t_(' kg')],
                      [t_('8.7 × 10'), sup('3'), t_(' kg m'), sup('−3')])],
         tag='Q15bii2')
ink_line(p, R[2], [t_('Brass volume = 1.00 × 10'), sup('−6'), t_(' m'), sup('3')],
         tag='Q15bii3')
ink_line(p, R[3], [t_('Mass of gold = 1.00 × 10'), sup('−6'),
                   t_(' × 19.3 × 10'), sup('3'), t_(' = 0.0193 kg')],
         tag='Q15bii4')
ink_line(p, R[4], [t_('Water volume needed = '),
                   fr([t_('0.0193 kg')],
                      [t_('1.0 × 10'), sup('3'), t_(' kg m'), sup('−3')]),
                   t_(' = 1.93 × 10'), sup('−5'), t_(' m'), sup('3')],
         tag='Q15bii5')
ink_line(p, R[5], [t_('1.93 × 10'), sup('−5'), t_(' m'), sup('3'),
                   t_(' is greater than cylinder volume 1.39 × 10'), sup('−5'),
                   t_(' m'), sup('3'), t_(' so it sinks.')], tag='Q15bii6')

# ---- p18-19 / Q16 (10): pinball ----
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2')],
         tag='Q16a1')
ink_line(p, R[1], [t_('Mass is 0.012 kg and speed is 0.080 m s'), sup('−1'), t_('.')],
         tag='Q16a2')
ink_line(p, R[2], [t_('E'), sub('k'), t_(' = '), HALF,
                   t_(' × 0.012 × 0.080'), sup('2'),
                   t_(' = 3.84 × 10'), sup('−5'), t_(' J')], tag='Q16a3')
ink_line(p, R[3], [t_('Kinetic energy is about 4 × 10'), sup('−5'), t_(' J.')],
         tag='Q16a4')
ink_line(p, R[4], [t_('Elastic energy stored becomes kinetic energy of the ball.')],
         tag='Q16b1')
ink_line(p, R[5], [t_('ΔE'), sub('el'), t_(' = '), HALF, t_('FΔx')],
         tag='Q16b2')
ink_line(p, R[6], [t_('3.84 × 10'), sup('−5'), t_(' = '), HALF,
                   t_(' × F × 0.050')], tag='Q16b3')
ink_line(p, R[7], [t_('F = '),
                   fr([t_('3.84 × 10'), sup('−5'), t_(' J')], [t_('0.025 m')]),
                   t_(' = 1.54 × 10'), sup('−3'), t_(' N')], tag='Q16b4')
tail_write(p, 736.81, [t_('1.5 × 10'), sup('−3'), t_(' N')], x=445.0,
           tag='Q16b-tail')
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Hooke’s law is ΔF = kΔx.')], tag='Q16c1')
ink_line(p, R[1], [t_('1.54 × 10'), sup('−3'), t_(' = k × 0.050')],
         tag='Q16c2')
ink_line(p, R[2], [t_('k = '),
                   fr([t_('1.54 × 10'), sup('−3'), t_(' N')], [t_('0.050 m')]),
                   t_(' = 0.031 N m'), sup('−1')], tag='Q16c3')
tail_write(p, 225.55, [t_('0.03 N m'), sup('−1')], x=445.0, tag='Q16c-tail')
# Q16(d) graph: axes origin (205, 441), L tick x=346. Curve starts at
# v=0 at compressed length, gradient decreasing, levels at 8.0 cm s-1
# from length L onwards. MS has no drawing to crop.
_pts = [(262, 441), (282, 408), (304, 382), (326, 364), (346, 356),
        (392, 356)]
for _a, _b in zip(_pts, _pts[1:]):
    doc[p].draw_line(_a, _b, color=INK, width=1.6)
dash(doc[p], 205, 356, 346, 356, width=0.8)
dash(doc[p], 262, 441, 262, 452, width=0.8)
note_at(p, 108.37, 360, '8.0 cm s−1')
note_at(p, 222.37, 470, 'L − 5 cm')

# ---- p20-21 / Q17 (11): Stokes sphere ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('The object must be a sphere.')], tag='Q17a1')
ink_line(p, R[1], [t_('Speed must be low and flow must be laminar.')],
         tag='Q17a2')
ink_line(p, R[3], [t_('Drag force F = 6πηrv')], tag='Q17bi1')
ink_line(p, R[4], [t_('Radius is half of 4.5 × 10'), sup('−3'),
                   t_(' m so r = 2.25 × 10'), sup('−3'), t_(' m.')],
         tag='Q17bi2')
ink_line(p, R[5], [t_('Drag = 6π × 7.1 × 10'), sup('−2'),
                   t_(' × 2.25 × 10'), sup('−3'),
                   t_(' × 5.2 × 10'), sup('−3')], tag='Q17bi3')
ink_line(p, R[6], [t_('Drag = 1.6 × 10'), sup('−5'), t_(' N')], tag='Q17bi4')
ink_line(p, R[7], [t_('Resultant = 2.3 × 10'), sup('−5'),
                   t_(' − 1.6 × 10'), sup('−5'),
                   t_(' = 7 × 10'), sup('−6'), t_(' N')], tag='Q17bi5')
tail_write(p, 538.33, [t_('7 × 10'), sup('−6'), t_(' N')], x=445.0,
           tag='Q17bi-tail')
ink_line(p, R[9], [t_('Maximum speed is reached when drag equals constant force.')],
         tag='Q17bii1')
ink_line(p, R[10], [t_('2.3 × 10'), sup('−5'),
                    t_(' = 6π × 7.1 × 10'), sup('−2'),
                    t_(' × 2.25 × 10'), sup('−3'), t_(' × v')], tag='Q17bii2')
ink_line(p, R[11], [t_('v = '),
                    fr([t_('2.3 × 10'), sup('−5'), t_(' N')],
                       [t_('6π × 7.1 × 10'), sup('−2'),
                        t_(' × 2.25 × 10'), sup('−3')])], tag='Q17bii3')
ink_line(p, R[12], [t_('v = 7.64 × 10'), sup('−3'), t_(' m s'), sup('−1')],
         tag='Q17bii4')
tail_write(p, 745.37, [t_('7.6 × 10'), sup('−3'), t_(' m s'), sup('−1')],
           x=445.0, tag='Q17bii-tail')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Larger diameter means larger radius.')], tag='Q17c1')
ink_line(p, R[1], [t_('Drag force is larger at a given speed.')], tag='Q17c2')
ink_line(p, R[3], [t_('Lower temperature means viscosity is greater.')],
         tag='Q17c3')
ink_line(p, R[4], [t_('Greater viscosity also gives larger drag at a given speed.')],
         tag='Q17c4')
ink_line(p, R[6], [t_('Drag reaches the constant force at a lower speed.')],
         tag='Q17c5')
ink_line(p, R[7], [t_('Maximum speed therefore decreases.')], tag='Q17c6')

# ---- p22-23 / Q18 (9): stunt motorcyclist ----
p = 21
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal component = 35 cos 25° = 31.7 m s'), sup('−1')],
         tag='Q18a1')
ink_line(p, R[1], [t_('Vertical component = 35 sin 25° = 14.8 m s'), sup('−1')],
         tag='Q18a2')
tail_write(p, 401.28, [t_('32 m s'), sup('−1')], x=445.0, tag='Q18a-h-tail')
tail_write(p, 429.46, [t_('15 m s'), sup('−1')], x=445.0, tag='Q18a-v-tail')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal velocity stays constant when air resistance is ignored.')],
         tag='Q18b1')
ink_line(p, R[1], [t_('s = u'), sub('x'), t_('t')], tag='Q18b2')
ink_line(p, R[2], [t_('t = '),
                   fr([t_('100 m')], [t_('31.7 m s'), sup('−1')]),
                   t_(' = 3.15 s')], tag='Q18b3')
ink_line(p, R[4], [t_('Take upwards as positive so a = −g.')], tag='Q18b4')
ink_line(p, R[5], [t_('s = u'), sub('y'), t_('t + '), HALF, t_('at'), sup('2')],
         tag='Q18b5')
ink_line(p, R[6], [t_('s = 14.8 × 3.15 − '), HALF,
                   t_(' × 9.81 × 3.15'), sup('2'), t_(' = −2.12 m')],
         tag='Q18b6')
ink_line(p, R[7], [t_('Net fall from ramp level is 2.12 m.')], tag='Q18b7')
ink_line(p, R[8], [t_('2.12 m is less than 3.0 m so rider lands on other side.')],
         tag='Q18b8')
ink_line(p, R[10], [t_('Air resistance acts opposite to the motion.')],
         tag='Q18c1')
ink_line(p, R[11], [t_('Horizontal speed is reduced during the jump.')],
         tag='Q18c2')
ink_line(p, R[12], [t_('Maximum height reached is also reduced.')], tag='Q18c3')
ink_line(p, R[14], [t_('Horizontal distance travelled is therefore reduced.')],
         tag='Q18c4')

# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature, or stagger a grouped
# mark where two marks complete on the same line (Q14 resultant
# downwards and reaction less than weight, Q17(b)(i) subtraction and
# resultant value).  Either/or and capped points follow the printed
# route only and are ticked once: Q12(b) energy route not resultant
# force, Q15(a) upthrust route not density, Q16(d) compressed length
# marked as the alternative to final velocity marked (both printed),
# Q17(a) max 2 so the sphere row and the low speed and laminar row
# carry the two ticks between them, Q18(b) distance fallen route not
# the distance or time alternatives, and Q18(c) horizontal speed and
# maximum height both printed for one mark so the tick lands where
# the second completes it.  Q14 is the starred six-marker: six
# indicative-content points are ticked where each completes, as in
# prior papers.  The MS caps the final mark at 4 indicative marks
# plus 2 linkage marks, so these six ticks show the points that
# secure full marks rather than six separate indicative marks.  The
# at rest reading line is the MS alternative for IC3 and is not
# ticked separately.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (7): conservation statement, mass, combined velocity
_rt(7, 0, 'Q11a total momentum before equals after')
_rt(7, 1, 'Q11a no external resultant force')
_rt(7, 3, 'Q11bi p mv')
_rt(7, 5, 'Q11bi mass value')
_rt(8, 0, 'Q11bii momentum conservation')
_rt(8, 1, 'Q11bii combined final mass')
_rt(8, 7, 'Q11bii velocity value')
# Q12 (8): counterweight transfer, motor power, efficiency
_rt(9, 2, 'Q12a energy transferred to lift')
_rt(9, 3, 'Q12a motor work reduced')
_rt(10, 0, 'Q12b grav energy equation')
_rt(10, 3, 'Q12b conservation of energy')
_rt(10, 5, 'Q12b power work time')
_rt(10, 7, 'Q12b power value')
_rt(10, 8, 'Q12c efficiency equation')
_rt(10, 11, 'Q12c efficiency value')
# Q13 (9): tension, strain, Young modulus
_rt(11, 2, 'Q13a vertical component T cos')
_rt(11, 3, 'Q13a 650 two vertical components')
_rt(11, 5, 'Q13a tension value')
_rt(12, 1, 'Q13bi sin finds stretched half length')
_rt(12, 4, 'Q13bi strain equation')
_rt(12, 5, 'Q13bi strain value')
_rt(12, 6, 'Q13bii stress equation tension')
_rt(12, 8, 'Q13bii Young modulus equation')
_rt(12, 10, 'Q13bii Young modulus value')
# Q14 (6): starred explain, indicative points by stage
_rt(13, 0, 'Q14 IC1 scales force is reading')
_rt(13, 4, 'Q14 IC2 resultant force zero')
_rt(13, 5, 'Q14 IC3 reading 600')
_rt(13, 9, 'Q14 IC5 resultant force downwards')
tick(13, HARD_ROWS[13][9] + 4.0, 'Q14 IC4 reaction less than weight')
_rt(13, 10, 'Q14 IC6 reading below 600')
# Q15 (10): floating, mass, gold conclusion
_rt(15, 0, 'Q15a upthrust weight displaced')
_rt(15, 2, 'Q15a upthrust equals cylinder weight')
_rt(15, 5, 'Q15bi volume equation')
_rt(15, 7, 'Q15bi submerged 63 percent')
_rt(15, 9, 'Q15bi density equation')
_rt(15, 11, 'Q15bi mass value')
_rt(16, 1, 'Q15bii brass volume from density')
_rt(16, 3, 'Q15bii gold mass same volume')
_rt(16, 4, 'Q15bii water volume needed')
_rt(16, 5, 'Q15bii comparison sinks')
# Q16 (10): kinetic energy, force, stiffness, graph
_rt(17, 0, 'Q16a kinetic energy equation')
_rt(17, 3, 'Q16a kinetic energy value')
_rt(17, 5, 'Q16b elastic energy equation')
_rt(17, 7, 'Q16b force value')
_rt(18, 0, 'Q16c Hooke law')
_rt(18, 2, 'Q16c stiffness value')
tick(18, 395.0, 'Q16d decreasing positive gradient')
tick(18, 441.0, 'Q16d starts zero nonzero length')
tick(18, 356.0, 'Q16d levels horizontal at L')
tick(18, 464.0, 'Q16d compressed length marked')
# Q17 (11): Stokes conditions, resultant, maximum speed, changes
_rt(19, 0, 'Q17a sphere')
_rt(19, 1, 'Q17a low speed laminar max two')
_rt(19, 3, 'Q17bi Stokes equation')
_rt(19, 7, 'Q17bi subtraction of forces')
tick(19, HARD_ROWS[19][7] + 4.0, 'Q17bi resultant force value')
_rt(19, 10, 'Q17bii Stokes constant force')
_rt(19, 12, 'Q17bii maximum speed value')
_rt(20, 1, 'Q17c larger diameter larger drag')
_rt(20, 3, 'Q17c lower temperature viscosity greater')
_rt(20, 4, 'Q17c greater viscosity larger drag')
_rt(20, 7, 'Q17c maximum speed decreases')
# Q18 (9): components, landing, air resistance
_rt(21, 0, 'Q18a trigonometry components')
_rt(21, 1, 'Q18a both component values')
_rt(22, 1, 'Q18b horizontal s u t')
_rt(22, 5, 'Q18b vertical suvat minus g')
_rt(22, 7, 'Q18b distance fallen value')
_rt(22, 8, 'Q18b comparison conclusion')
_rt(22, 10, 'Q18c air resistance opposes motion')
_rt(22, 12, 'Q18c height reduced')
_rt(22, 14, 'Q18c horizontal distance reduced')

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
