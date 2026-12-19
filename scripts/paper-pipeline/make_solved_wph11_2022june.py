"""WPH11/01 June 2022 (P70968A) - solved paper generator, LINKED.

Answers written FRESH from the official Pearson mark scheme
(WPH11_01_2206_MS) with the examiner report (WPH11_01_2206_ER) for
emphasis.  No existing solved paper was copied or consulted for
wording.  Machinery follows the January 2022 generator; geometry
surveyed fresh from this QP.  Official sources fetched by
fetch_sources_wph11_2022june.py (que 20220512, rms 20220818,
pef 20220818).

Rubric: playbook 5.3 incl 5.3.8 pupil-route lessons.  Symbolic
equation before values, substitution behind every derived value,
bridge big jumps, plain linked language, commas near-zero, staged
Q15, stacked fractions, one relation per line, signs and tails exactly
as the MS, MCQ notes all explained.

Tick retrofit (Jan 2014 standard, commit 39fa47f, as applied to
Jan 2020 in 04fb38b, Jan 2021 in e33067c, June 2021 in 9201fd9 and
Jan 2022 in c58fbfd).  Small blue ticks in the right margin at
x 541.5 to 548.5, clear of the printed border, Section B only and
no MCQ ticks.  One tick where each of the 70 Section B marks lands,
at the line or diagram feature that completes the mark.  Answer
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

SRC = '/home/z/my-project/work/sources/wph11-2022-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2022-june-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2022-june-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P70968A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'WPH11_01_2206_MS' in _all_ms and 'P70968A' in _all_ms
assert 'Mark Scheme (Results)' in _all_ms and 'June 2022' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 18, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon', 'dynamicpapers'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

MARKS = {11: 4, 12: 5, 13: 6, 14: 8, 15: 6, 16: 9, 17: 10, 18: 8, 19: 14}
PARTS = {11: (2, 2), 12: (1, 2, 2), 13: (2, 4), 14: (3, 1, 4),
         15: (6,), 16: (4, 5), 17: (3, 1, 3, 3), 18: (2, 3, 3),
         19: (1, 4, 3, 1, 5)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'B', 3: 'D', 4: 'C', 5: 'B', 6: 'B', 7: 'D',
          8: 'D', 9: 'D', 10: 'B'}
# Q12 (MS example numerator drops a factor of ten; QP force is used)
assert round(0.126 / 6.00, 3) == 0.021
assert round(13.4e6 / 9.60e-3 / 1e9, 1) == 1.4
# Q13
assert round(150 * 0.009, 2) == 1.35
assert round(1.35 / 0.025, 1) == 54.0
assert round(54.0 / 9.81, 2) == 5.50
assert round(5.50 / 2.6, 2) == 2.12 and 2.12 < 3
# Q14 (MS example writes 73.9 x 10^4 J; 73.9 kJ is 73900 J)
ek14 = 0.5 * 1560 * 13.0 ** 2
assert round(ek14 / 1e5, 2) == 1.32
assert round(73900 / 1.32e5, 2) == 0.56
assert round(73.9e3 / ek14, 2) == 0.56
# Q16 scaled triangle at 1 N = 1 mm, lengths in mm
_wind = (70 * math.sin(math.radians(43)), -70 * math.cos(math.radians(43)))
_tens = (-_wind[0], -_wind[1] - 24)
assert round(math.hypot(*_tens)) == 55
assert 53 <= math.hypot(*_tens) <= 57
# Q17 guard digits so printed products reproduce printed results
mq17 = (250 * 2.10 - 250 * 1.15) / 1.57
assert round(250 * 2.10, 1) == 525.0 and round(250 * 1.15, 1) == 287.5
assert round((525.0 - 287.5) / 1.57, 1) == 151.3
assert round(mq17) == 151
assert round(1.57 / 1.35, 2) == 1.16
assert round(151.3 * 1.16) == 176
# Q18 QP says about 30 and about 7; MS values are 34.1 and 6.62
uy18 = 52 * math.sin(math.radians(41))
ux18 = 52 * math.cos(math.radians(41))
assert round(uy18, 1) == 34.1 and round(ux18, 1) == 39.2
# guard digit 34.12 carried so printed route reproduces MS 6.62
_disc18 = 34.12 ** 2 - 4 * 4.905 * 11
t18 = (34.12 + math.sqrt(_disc18)) / (2 * 4.905)
assert round(t18, 2) == 6.62
assert round((34.12 - math.sqrt(_disc18)) / (2 * 4.905), 2) == 0.34
assert round(39.2 * 6.62) == 260 and 260 > 255
# Q19 guard digits in volume so printed route lands on MS values
vol19 = 4.0 / 3.0 * math.pi * (3.50e-3) ** 3
m19 = 2.70e3 * 1.796e-7
w19 = 4.85e-4 * 9.81
d19 = 6 * math.pi * 0.950 * 3.50e-3 * 4.05e-2
u19 = 1.26e3 * 1.796e-7 * 9.81
assert round(vol19 / 1e-7, 3) == 1.796
assert round(m19 / 1e-4, 2) == 4.85
assert round(w19 / 1e-3, 2) == 4.76
assert round(d19 / 1e-3, 2) == 2.54
assert round(u19 / 1e-3, 2) == 2.22
assert round((4.76 - 2.22), 2) == 2.54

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
    7: [499.63, 527.8, 555.98, 584.16],
    9: [150.83, 179.01,
        325.31, 353.49, 381.66,
        480.18, 508.35, 536.53],
    12: [399.04, 427.22, 455.39, 483.57,
         511.75, 539.92, 568.1, 596.27],
    13: [222.77, 250.94, 279.12, 307.3,
         335.47, 363.65, 391.82],
    14: [132.83, 161.01,
         506.53, 534.7, 562.88, 591.05, 619.23,
         647.41, 675.58, 703.76, 731.93, 760.11],
    16: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91,
         310.09, 338.26, 366.44, 394.62, 422.79, 450.97, 479.14],
    18: [477.75, 505.93, 534.11, 562.28, 590.46,
         618.63, 646.81, 674.99, 703.16, 731.34],
    19: [311.82, 340.0, 368.17, 396.35, 424.52, 452.7,
         520.03, 548.21,
         639.53, 667.71, 695.88, 724.06, 752.23],
    20: [126.86, 155.03, 183.21, 211.38, 239.56, 267.74],
    21: [272.96, 301.14, 329.32, 357.49,
         441.83, 470.01, 498.18, 526.36,
         554.53, 582.71, 610.89, 639.06],
    22: [273.67, 301.85, 330.03, 358.2,
         386.38, 414.55, 442.73, 470.91],
    23: [169.03, 197.2,
         343.5, 371.68, 399.86, 428.03,
         456.21, 484.38, 512.56, 540.74],
    24: [181.24, 209.42, 237.6, 265.77,
         293.95, 322.12, 350.3, 378.48,
         444.61, 472.78],
    25: [202.81, 230.99, 259.16, 287.34, 315.52,
         343.69, 371.87, 400.04, 428.22, 456.4],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {9: [409.83, 564.69], 13: [419.98], 17: [782.45],
              19: [780.4]}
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
    (1, 60.6, [218.5, 266.5, 314.5, 362.5], 2, 240, 232,
     'Power is energy divided by time so time is energy divided by '
     'power. 150 kJ is 150 times 1000 J so C is correct.'),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 1, 365, 665,
     'Displaced volume stays the same so upthrust is constant. '
     'Speed rises so drag rises and B is correct.'),
    (2, 65.1, [86.5, 110.5, 134.5, 158.5], 3, 200, 100,
     'The other three quantities have direction so they are vectors. '
     'Work has magnitude only so D is correct.'),
    (2, 65.1, [458.5, 482.5, 506.5, 530.5], 2, 385, 470,
     'Young modulus is stress divided by strain in the linear region. '
     'That is the gradient of the tangent at the origin so C is correct.'),
    (3, 60.6, [170.5, 194.5, 218.5, 242.5], 1, 455, 172,
     'From rest distance is half g t squared. Overstating it overstates '
     'g so B is correct.'),
    (3, 60.6, [650.5, 674.5, 698.5, 722.5], 1, 180, 660,
     'Resultant force is constant and mass falls. Acceleration is '
     'force divided by mass so acceleration rises and B is correct.'),
    (4, 65.1, [326.5, 350.5, 374.5, 398.5], 3, 300, 340,
     'In P each spring carries force F so each stores E and the total '
     'is 2E. In Q each spring takes half the force and extends half as '
     'much so each stores a quarter '
     'of E and the total is half E so D is correct.'),
    (4, 65.1, [674.5, 698.5, 722.5, 746.5], 3, 200, 685,
     'Area below the time axis is negative displacement. R counts '
     'positive and Q counts negative while P is not under the line '
     'so D is correct.'),
    (5, 60.6, [278.5, 314.5, 350.5, 386.5], 3, 220, 300,
     'Work is force times distance moved along the slope. That '
     'distance is the vertical rise divided by sin θ so D is correct.'),
    (5, 60.6, [518.5, 566.5, 614.5, 662.5], 1, 220, 540,
     'Stiffness is change in force divided by change in length. Force '
     'change is 70 minus 50 and length change is 12.0 minus 7.1 '
     'so B is correct.'),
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

# ---- p8-9 / Q11 (4): levitating disc ----
p = 7
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Both forces act on the same object which is the disc.')],
         tag='Q11a1')
ink_line(p, R[2], [t_('One force is magnetic and the other is gravitational.')],
         tag='Q11a2')
ink_line(p, R[3], [t_('The types differ so they are not a Newton third law pair.')],
         tag='Q11a3')
# Q11(b) arrows drawn on the printed point following the MS drawing.
# Printed dot centre is (297.5, 227.3) and printed W arrow is 49 pt long.
# F arrow is 22 pt so R arrow is 49 + 22 = 71 pt for R = F + W in length.
assert 49 + 22 == 71
p = 8
arrow(doc[p], 297.5, 227.3, 297.5, 227.3 - 71)
arrow(doc[p], 306.0, 227.3, 306.0, 227.3 + 22)
note_at(p, 312, 170, 'normal reaction R')
note_at(p, 312, 245, 'magnetic force F')

# ---- p10 / Q12 (5): steel cable ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Elastic limit is the force beyond which the cable will not')],
         tag='Q12a1')
ink_line(p, R[1], [t_('return to its original length when the force is removed.')],
         tag='Q12a2')
ink_line(p, R[2], [t_('ε = '), fr([t_('Δx')], [t_('x')])], tag='Q12bi1')
ink_line(p, R[3], [t_('ε = '),
                   fr([t_('0.126 m')], [t_('6.00 m')]),
                   t_(' = 0.021')], tag='Q12bi2')
ink_line(p, R[4], [t_('Strain is 0.021 and strain has no unit.')],
         tag='Q12bi3')
tail_write(p, 409.83, [t_('0.021')], x=445.0, tag='Q12bi-tail')
ink_line(p, R[5], [t_('σ = '), fr([t_('F')], [t_('A')])], tag='Q12bii1')
ink_line(p, R[6], [t_('σ = '),
                   fr([t_('13.4 × 10'), sup('6'), t_(' N')],
                      [t_('9.60 × 10'), sup('−3'), t_(' m'), sup('2')])],
         tag='Q12bii2')
ink_line(p, R[7], [t_('σ = 1.4 × 10'), sup('9'), t_(' Pa')], tag='Q12bii3')
tail_write(p, 564.69, [t_('1.4 × 10'), sup('9'), t_(' Pa')],
           x=445.0, tag='Q12bii-tail')

# ---- p12-13 / Q13 (6): coat hook ----
# Q13(a) arrow on the printed diagram following the MS drawing.
# Door face is x = 251.1 and screw arrow is at y = 363.0.  Reaction
# arrow sits below the screw and above the last contact point.
p = 11
arrow(doc[p], 251.1, 388.0, 205.0, 388.0)
note_at(p, 185, 380, 'reaction')
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Principle of moments about P gives equal opposite moments.')],
         tag='Q13b1')
ink_line(p, R[1], [t_('Distances from P are 0.009 m and 0.025 m in metres.')],
         tag='Q13b2')
ink_line(p, R[2], [t_('Moment from screw = 150 N × 0.009 m = 1.35 N m')],
         tag='Q13b3')
ink_line(p, R[3], [t_('Weight of coats is W so W × 0.025 m equals 1.35 N m.')],
         tag='Q13b4')
ink_line(p, R[4], [t_('W = '),
                   fr([t_('1.35 N m')], [t_('0.025 m')]),
                   t_(' = 54.0 N')], tag='Q13b5')
ink_line(p, R[5], [t_('W = mg')], tag='Q13b6')
ink_line(p, R[6], [t_('m = '),
                   fr([t_('54.0 N')], [t_('9.81 N kg'), sup('−1')]),
                   t_(' = 5.50 kg')], tag='Q13b7')
ink_line(p, R[7], [t_('Number of coats = '),
                   fr([t_('5.50 kg')], [t_('2.6 kg')]),
                   t_(' = 2.12 so no more than two coats can be hung.')],
         tag='Q13b8')

# ---- p14-15 / Q14 (8): regenerative braking ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2')],
         tag='Q14a1')
ink_line(p, R[1], [t_('E'), sub('k'), t_(' = '), HALF,
                   t_(' × 1560 kg × (13.0 m s'), sup('−1'), t_(')'),
                   sup('2'), t_(' = 1.32 × 10'), sup('5'), t_(' J')],
         tag='Q14a2')
ink_line(p, R[2], [t_('Useful energy output is 73.9 kJ which is 73900 J.')],
         tag='Q14a3')
ink_line(p, R[3], [t_('Efficiency = '),
                   fr([t_('useful energy output')],
                      [t_('total energy input')])], tag='Q14a4')
ink_line(p, R[4], [t_('Efficiency = '),
                   fr([t_('73900 J')],
                      [t_('1.32 × 10'), sup('5'), t_(' J')])],
         tag='Q14a5')
ink_line(p, R[5], [t_('Efficiency = 0.56')], tag='Q14a6')
tail_write(p, 419.98, [t_('0.56')], x=445.0, tag='Q14a-tail')
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Drag forces increase as velocity of the car increases.')],
         tag='Q14bi1')
ink_line(p, R[2], [t_('At higher initial velocity drag forces are larger.')],
         tag='Q14bii1')
ink_line(p, R[4], [t_('More work is done against air resistance as the car slows.')],
         tag='Q14bii2')
ink_line(p, R[6], [t_('More kinetic energy is dissipated by air resistance.')],
         tag='Q14bii3')
ink_line(p, R[8], [t_('A smaller proportion of kinetic energy can charge the battery.')],
         tag='Q14bii4')
ink_line(p, R[10], [t_('Efficiency of the system is therefore lower at higher speed.')],
         tag='Q14bii5')

# ---- p17 / Q15 (6): Galilean thermometer, staged ----
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Upthrust on a bulb equals weight of liquid displaced.')],
         tag='Q15a1')
ink_line(p, R[1], [t_('While upthrust equals or exceeds weight of bulb and disc')],
         tag='Q15a2')
ink_line(p, R[2], [t_('the bulb floats in the liquid.')], tag='Q15a3')
ink_line(p, R[4], [t_('Weight of the bulb and disc stays constant.')],
         tag='Q15b1')
ink_line(p, R[5], [t_('As temperature rises the density of the liquid decreases.')],
         tag='Q15b2')
ink_line(p, R[6], [t_('Weight of liquid displaced falls and upthrust decreases.')],
         tag='Q15b3')
ink_line(p, R[8], [t_('At a certain temperature weight exceeds the upthrust.')],
         tag='Q15c1')
ink_line(p, R[9], [t_('Resultant force on the bulb is then downwards.')],
         tag='Q15c2')
ink_line(p, R[10], [t_('The bulb sinks once temperature exceeds that value.')],
         tag='Q15c3')

# ---- p18-19 / Q16 (9): kite ----
# Q16(a) scaled triangle following the MS example at 1 N = 1 mm.
# 1 mm is 2.83465 pt.  A is the start and B is the tip of the wind
# arrow and C is the tip of the tension arrow.  Weight closes C to A.
p = 17
_mm = 72.0 / 25.4
_ax, _ay = 180.0, 720.0
_bx = _ax + 70 * math.sin(math.radians(43)) * _mm
_by = _ay - 70 * math.cos(math.radians(43)) * _mm
_cx = _ax
_cy = _ay - 24 * _mm
assert abs(math.hypot(_bx - _ax, _by - _ay) / _mm - 70) < 0.01
assert abs(math.hypot(_cx - _bx, _cy - _by) / _mm - 54.94) < 0.01
assert abs((_ay - _cy) / _mm - 24) < 0.01
ink_at(p, 60, 530, [t_('Scale is 1 N = 1 mm')], tag='Q16a-scale')
arrow(doc[p], _ax, _ay, _bx, _by)
arrow(doc[p], _bx, _by, _cx, _cy)
arrow(doc[p], _cx, _cy, _ax, _ay)
# angle arc at A between the upward vertical and the wind arrow
_arc = []
for _deg in range(0, 44, 4):
    _arc.append((_ax + 38 * math.sin(math.radians(_deg)),
                 _ay - 38 * math.cos(math.radians(_deg))))
_sh = doc[p].new_shape()
for _a, _b in zip(_arc, _arc[1:]):
    _sh.draw_line(_a, _b)
_sh.finish(color=INK, width=1.0, lineCap=1, lineJoin=1)
_sh.commit()
note_at(p, 212, 702, '43°')
note_at(p, 288, 618, 'wind 70 N (70 mm)')
note_at(p, 205, 598, 'tension (55 mm)')
note_at(p, 58, 692, 'weight 24 N (24 mm)')
ink_at(p, 320, 650, [t_('Measured tension length is 55 mm.')],
       tag='Q16a-measured')
ink_at(p, 320, 688, [t_('Tension is 55 N.')], tag='Q16a-result')
tail_write(p, 782.45, [t_('55 N')], x=445.0, tag='Q16a-tail')
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Measure angle θ between the string and the vertical.')],
         tag='Q16b1')
ink_line(p, R[1], [t_('Use a protractor on the photograph to measure θ.')],
         tag='Q16b2')
ink_line(p, R[3], [t_('Total mass of the holder and masses is known.')],
         tag='Q16b3')
ink_line(p, R[4], [t_('Calculate W from their total mass using W = mg.')],
         tag='Q16b4')
ink_line(p, R[5], [t_('Vertical component of T is equal to W in equilibrium.')],
         tag='Q16b5')
ink_line(p, R[6], [t_('Vertical component of T is T cos θ.')], tag='Q16b6')
ink_line(p, R[7], [t_('T cos θ = W')], tag='Q16b7')
ink_line(p, R[8], [t_('T = '), fr([t_('W')], [t_('cos θ')])], tag='Q16b8')
ink_line(p, R[9], [t_('Substitute measured θ and calculated W to find T.')],
         tag='Q16b9')

# ---- p20-21 / Q17 (10): bumper cars ----
p = 19
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Total momentum before collision equals total momentum after it.')],
         tag='Q17ai1')
ink_line(p, R[1], [t_('m'), sub('P'), t_('u'), sub('P'),
                   t_(' + m'), sub('Q'), t_('u'), sub('Q'),
                   t_(' = m'), sub('P'), t_('v'), sub('P'),
                   t_(' + m'), sub('Q'), t_('v'), sub('Q')],
         tag='Q17ai2')
ink_line(p, R[2], [t_('Q is stationary at first so its initial momentum is zero.')],
         tag='Q17ai3')
ink_line(p, R[3], [t_('250 × 2.10 = 250 × 1.15 + m'), sub('Q'),
                   t_(' × 1.57')], tag='Q17ai4')
ink_line(p, R[4], [t_('525.0 = 287.5 + 1.57m'), sub('Q')], tag='Q17ai5')
ink_line(p, R[5], [t_('m'), sub('Q'), t_(' = '),
                   fr([t_('525.0 − 287.5')], [t_('1.57')]),
                   t_(' = 151.3 kg so about 150 kg.')], tag='Q17ai6')
ink_line(p, R[6], [t_('No external horizontal forces act on P or Q in the collision.')],
         tag='Q17aii1')
ink_line(p, R[8], [t_('Q starts from rest so Δv is 1.57 m s'), sup('−1'),
                   t_('.')], tag='Q17aiii1')
ink_line(p, R[9], [t_('a = '), fr([t_('Δv')], [t_('Δt')])], tag='Q17aiii2')
ink_line(p, R[10], [t_('a = '),
                    fr([t_('1.57 m s'), sup('−1')], [t_('1.35 s')]),
                    t_(' = 1.16 m s'), sup('−2')], tag='Q17aiii3')
ink_line(p, R[11], [t_('ΣF = ma')], tag='Q17aiii4')
ink_line(p, R[12], [t_('ΣF = 151.3 kg × 1.16 m s'), sup('−2'),
                    t_(' = 176 N')], tag='Q17aiii5')
tail_write(p, 780.4, [t_('1.76 × 10'), sup('2'), t_(' N')],
           x=445.0, tag='Q17aiii-tail')
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('P exerts a force on Q during the collision.')],
         tag='Q17b1')
ink_line(p, R[1], [t_('By Newton third law Q exerts an equal opposite force on P.')],
         tag='Q17b2')
ink_line(p, R[3], [t_('There is a resultant force on P opposite to its motion.')],
         tag='Q17b3')
ink_line(p, R[4], [t_('By Newton second law P therefore decelerates.')],
         tag='Q17b4')

# ---- p22-23 / Q18 (8): golfer ----
p = 21
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('u'), sub('y'), t_(' = u sin 41°')], tag='Q18a1')
ink_line(p, R[1], [t_('u'), sub('y'),
                   t_(' = 52 m s'), sup('−1'),
                   t_(' × sin 41° = 34.12 m s'), sup('−1')], tag='Q18a2')
ink_line(p, R[3], [t_('34.12 m s'), sup('−1'),
                   t_(' is about 30 m s'), sup('−1'),
                   t_(' as required.')], tag='Q18a3')
ink_line(p, R[4], [t_('s = u'), sub('y'), t_('t + '), HALF,
                   t_('at'), sup('2')], tag='Q18b1')
ink_line(p, R[5], [t_('Landing ground is 11 m above the start so s is 11 m.')],
         tag='Q18b2')
ink_line(p, R[6], [t_('a is −9.81 m s'), sup('−2'),
                   t_(' with upwards taken as positive.')], tag='Q18b3')
ink_line(p, R[7], [t_('11 = 34.12t − '), HALF,
                   t_(' × 9.81t'), sup('2')], tag='Q18b4')
ink_line(p, R[8], [t_('Rearranging gives 4.905t'), sup('2'),
                   t_(' − 34.12t + 11 = 0.')], tag='Q18b5')
ink_line(p, R[9], [t_('t = '),
                   fr([t_('34.12 + '),
                       rt([t_('34.12'), sup('2'),
                           t_(' − 4 × 4.905 × 11')])],
                      [t_('2 × 4.905')])], tag='Q18b6')
ink_line(p, R[10], [t_('t = 6.62 s taking the larger root for landing.')],
         tag='Q18b7')
ink_line(p, R[11], [t_('Time taken is about 7 s as required.')],
         tag='Q18b8')
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('u'), sub('x'), t_(' = u cos 41°')], tag='Q18c1')
ink_line(p, R[1], [t_('u'), sub('x'),
                   t_(' = 52 m s'), sup('−1'),
                   t_(' × cos 41° = 39.2 m s'), sup('−1')], tag='Q18c2')
ink_line(p, R[2], [t_('Horizontal velocity stays constant with no air resistance.')],
         tag='Q18c3')
ink_line(p, R[3], [t_('s = u'), sub('x'), t_('t')], tag='Q18c4')
ink_line(p, R[4], [t_('s = 39.2 m s'), sup('−1'),
                   t_(' × 6.62 s = 260 m')], tag='Q18c5')
ink_line(p, R[5], [t_('Within 5.0 m of the hole means 245 m to 255 m.')],
         tag='Q18c6')
ink_line(p, R[6], [t_('260 m is greater than 255 m.')], tag='Q18c7')
ink_line(p, R[7], [t_('The ball did not land within 5.0 m of the hole.')],
         tag='Q18c8')

# ---- p24-26 / Q19 (14): falling sphere viscometer ----
p = 23
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Viscosity of the liquid decreases as temperature increases.')],
         tag='Q19a1')
ink_line(p, R[2], [t_('r = '),
                   fr([t_('7.00 × 10'), sup('−3'), t_(' m')], [t_('2')]),
                   t_(' = 3.50 × 10'), sup('−3'), t_(' m')], tag='Q19bi1')
ink_line(p, R[3], [t_('V = '), fr([t_('4')], [t_('3')]),
                   t_('πr'), sup('3')], tag='Q19bi2')
ink_line(p, R[4], [t_('V = '), fr([t_('4')], [t_('3')]),
                   t_('π × (3.50 × 10'), sup('−3'), t_(' m)'), sup('3'),
                   t_(' = 1.796 × 10'), sup('−7'), t_(' m'), sup('3')],
         tag='Q19bi3')
ink_line(p, R[5], [t_('ρ = '), fr([t_('m')], [t_('V')])], tag='Q19bi4')
ink_line(p, R[6], [t_('m = ρV')], tag='Q19bi5')
ink_line(p, R[7], [t_('m = 2.70 × 10'), sup('3'), t_(' kg m'), sup('−3'),
                   t_(' × 1.796 × 10'), sup('−7'), t_(' m'), sup('3'),
                   t_(' = 4.85 × 10'), sup('−4'), t_(' kg')], tag='Q19bi6')
ink_line(p, R[8], [t_('W = mg')], tag='Q19bi7')
ink_line(p, R[9], [t_('W = 4.85 × 10'), sup('−4'), t_(' kg × 9.81 N kg'),
                   sup('−1'), t_(' = 4.76 × 10'), sup('−3'),
                   t_(' N so about 4.8 × 10'), sup('−3'), t_(' N')],
         tag='Q19bi8')
p = 24
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Drag D is given by Stokes law D = 6πηrv with η as viscosity.')],
         tag='Q19bii1')
ink_line(p, R[1], [t_('D = 6π × 0.950 × 3.50 × 10'), sup('−3'),
                   t_(' × 4.05 × 10'), sup('−2'),
                   t_(' = 2.54 × 10'), sup('−3'), t_(' N')], tag='Q19bii2')
ink_line(p, R[2], [t_('Upthrust U equals weight of glycerol displaced.')],
         tag='Q19bii3')
ink_line(p, R[3], [t_('U = ρVg for the displaced glycerol.')],
         tag='Q19bii4')
ink_line(p, R[4], [t_('U = 1.26 × 10'), sup('3'),
                   t_(' × 1.796 × 10'), sup('−7'),
                   t_(' × 9.81 = 2.22 × 10'), sup('−3'), t_(' N')],
         tag='Q19bii5')
ink_line(p, R[5], [t_('W − U = 4.76 × 10'), sup('−3'),
                   t_(' N − 2.22 × 10'), sup('−3'),
                   t_(' N = 2.54 × 10'), sup('−3'), t_(' N')],
         tag='Q19bii6')
ink_line(p, R[6], [t_('This equals drag D calculated from Stokes law.')],
         tag='Q19bii7')
ink_line(p, R[7], [t_('Stokes law therefore applied to the falling sphere.')],
         tag='Q19bii8')
ink_line(p, R[8], [t_('Flow around the sphere must be laminar.')],
         tag='Q19biii1')
p = 25
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Viscosity of blood is much lower than viscosity of glycerol.')],
         tag='Q19c1')
ink_line(p, R[1], [t_('Drag on the original sphere would be much lower at same speed.')],
         tag='Q19c2')
ink_line(p, R[2], [t_('Terminal velocity of the original sphere would be too large.')],
         tag='Q19c3')
ink_line(p, R[4], [t_('Stokes law needs low speed and laminar flow.')],
         tag='Q19c4')
ink_line(p, R[5], [t_('Reducing radius reduces weight much more than drag.')],
         tag='Q19c5')
ink_line(p, R[6], [t_('Weight is proportional to r cubed but drag is proportional to r.')],
         tag='Q19c6')
ink_line(p, R[8], [t_('A smaller sphere reaches force balance at a lower speed.')],
         tag='Q19c7')
ink_line(p, R[9], [t_('Terminal velocity stays low enough for Stokes law to apply.')],
         tag='Q19c8')


# =====================================================================
# margin mark ticks: one per Section B mark, mapped from the MS.
# Row entries tick the dotted row whose line completes the mark;
# direct entries tick beside a diagram feature, or stagger a grouped
# mark where two marks complete on the same feature (Q13(a) arrow
# direction and label, then its position below the screw).  Either/or
# and alternative points follow the printed route only and are ticked
# once: Q18(b) quadratic route not the two-stage suvat route, and
# Q19(c) the printed viscosity, drag, terminal velocity, radius and
# force balance points, with the laminar low speed line as support
# and not ticked separately.  Q15 is the starred six-marker: six
# indicative-content points are ticked where each completes, as in
# prior papers.  The MS caps the final mark at 4 indicative marks
# plus 2 linkage marks, so these six ticks show the points that
# secure full marks rather than six separate indicative marks.
# =====================================================================
def _rt(pno, row_i, tag):
    row_tick(pno, HARD_ROWS[pno][row_i], tag)

# Q11 (4): same object, different types, diagram arrows
_rt(7, 0, 'Q11a forces on same object')
_rt(7, 2, 'Q11a different types of force')
tick(8, 240.0, 'Q11b downward magnetic force F arrow')
tick(8, 165.0, 'Q11b upward reaction R arrow length F plus W')
# Q12 (5): elastic limit, strain, stress
_rt(9, 1, 'Q12a elastic limit definition complete')
_rt(9, 2, 'Q12bi strain equation')
_rt(9, 3, 'Q12bi strain value')
_rt(9, 5, 'Q12bii stress equation')
_rt(9, 7, 'Q12bii stress value')
# Q13 (6): reaction arrow, moments, coats conclusion
tick(11, 382.0, 'Q13a reaction arrow left and labelled')
tick(11, 392.0, 'Q13a arrow below screw above last contact')
_rt(12, 0, 'Q13b principle of moments')
_rt(12, 2, 'Q13b moment force distance')
_rt(12, 5, 'Q13b W equals mg')
_rt(12, 7, 'Q13b two coats conclusion')
# Q14 (8): kinetic energy, efficiency, drag at higher speed
_rt(13, 0, 'Q14a kinetic energy equation')
_rt(13, 3, 'Q14a efficiency equation')
_rt(13, 5, 'Q14a efficiency value')
_rt(14, 0, 'Q14bi drag increases with velocity')
_rt(14, 4, 'Q14bii more work against air resistance')
_rt(14, 6, 'Q14bii more energy dissipated')
_rt(14, 8, 'Q14bii smaller proportion charges battery')
_rt(14, 10, 'Q14bii efficiency lower')
# Q15 (6): starred explain, indicative points by stage
_rt(16, 0, 'Q15 IC1 upthrust equals displaced weight')
_rt(16, 2, 'Q15 IC2 bulb floats')
_rt(16, 4, 'Q15 IC3 weight constant')
_rt(16, 6, 'Q15 IC4 upthrust decreases with temperature')
_rt(16, 8, 'Q15 IC5 weight exceeds upthrust')
_rt(16, 10, 'Q15 IC6 resultant force bulb sinks')
# Q16 (9): scaled triangle, then tension from angle
tick(17, 655.0, 'Q16a wind and weight arrows correct orientation')
tick(17, 612.0, 'Q16a lines labelled name force length')
tick(17, 598.0, 'Q16a tension drawn correctly')
tick(17, 682.0, 'Q16a tension 55 N')
_rt(18, 0, 'Q16b measure angle to vertical')
_rt(18, 1, 'Q16b protractor')
_rt(18, 4, 'Q16b calculate weight W mg')
_rt(18, 5, 'Q16b vertical component equals W')
_rt(18, 8, 'Q16b T W over cos theta')
# Q17 (10): momentum, no external force, force, deceleration
_rt(19, 0, 'Q17ai conservation of momentum')
_rt(19, 3, 'Q17ai p mv substitution')
_rt(19, 5, 'Q17ai mass of Q value')
_rt(19, 6, 'Q17aii no external horizontal forces')
_rt(19, 9, 'Q17aiii acceleration equation')
_rt(19, 11, 'Q17aiii resultant force ma')
_rt(19, 12, 'Q17aiii resultant force value')
_rt(20, 0, 'Q17b P exerts force on Q')
_rt(20, 1, 'Q17b equal opposite Newton third law')
_rt(20, 4, 'Q17b resultant opposite motion decelerates')
# Q18 (8): vertical component, flight time, horizontal distance
_rt(21, 0, 'Q18a trigonometry vertical component')
_rt(21, 2, 'Q18a about 30 value')
_rt(21, 7, 'Q18b suvat s 11 a minus g substitution')
_rt(21, 9, 'Q18b quadratic formula')
_rt(21, 10, 'Q18b time 6.62 value')
_rt(22, 0, 'Q18c resolves horizontal component')
_rt(22, 3, 'Q18c s equals v t')
_rt(22, 7, 'Q18c 260 m conclusion no')
# Q19 (14): viscosity, weight, Stokes comparison, smaller sphere
_rt(23, 0, 'Q19a viscosity decreases with temperature')
_rt(23, 3, 'Q19bi sphere volume equation')
_rt(23, 5, 'Q19bi density equation')
_rt(23, 8, 'Q19bi W equals mg')
_rt(23, 9, 'Q19bi weight value')
_rt(24, 0, 'Q19bii Stokes law equation')
_rt(24, 2, 'Q19bii upthrust weight displaced')
_rt(24, 7, 'Q19bii comparison Stokes conclusion')
_rt(24, 8, 'Q19biii laminar flow')
_rt(25, 0, 'Q19c blood viscosity much lower')
_rt(25, 1, 'Q19c drag much lower same speed')
_rt(25, 2, 'Q19c terminal velocity too large')
_rt(25, 6, 'Q19c weight r cubed drag r')
_rt(25, 9, 'Q19c balance low speed Stokes applies')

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
