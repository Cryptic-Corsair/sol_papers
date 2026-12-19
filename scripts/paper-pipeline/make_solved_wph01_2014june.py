"""WPH01/01 June 2014 IAL (P42926XA) - solved paper generator, LINKED.

Answers written FRESH from the official mark scheme (Summer 2014,
publications code IA039735) with the official Pearson examiner report
(Examiner-reports-Unit-1-(WPH01)-June-2014, IA039733) for emphasis.
No existing solved paper was copied or consulted for wording.  QP and
MS came from PMT first and were cleaned by
fetch_sources_wph01_2014june.py (single shared 86-byte (PMT)Tj form
zeroed on each file, word diff drops only the 28 QP and 16 MS PMT
tokens, stamp-token scan zero, pixel diff confined to the top right
stamp corner on every page, corner montage and contact sheets
inspected visually).  Geometry surveyed fresh from this QP by
survey_wph01_2014june.py.  The PMT booklet is the full 28 pages.

Rubric: playbook 5.3 incl 5.3.8 pupil route and 5.3.9 examiner
evidence.  Annotation audit: 11 tough neutral and not used; 12 QWC
four linked points; 13(b) range 0.05 to 0.07 N and ecf, 13(c) ecf
and identical-magnets justification negates the second mark so it is
not used; 14(b)(ii) ecf; 15(a)(ii) bold and in the alternative
route, s = half a t squared scores both points, 15(b)(ii) trolley
mass alone not accepted, 15(c) max 2; 16(a)(ii) range 1.8 to
2.0 GW and ecf, 16(a)(iii) range 4.5 to 5.1 x 10^16 J and ecf,
16(a)(iv) sound neutral and energy lost wording not credited,
16(b) max 2 and per second qualifier; 17(a)(i) neither label in
both materials, 17(c)(i) range 170 to 180 GPa; 18(a)(i) minus 1
for extra forces, lines vertical and touching the dot, 18(a)(iii)
QWC max 4 with dependent points, 18(a)(iv) range 4.75 to 4.94 and
at least 2 significant figures.  Exact-question anchors, command
words, discriminating qualifiers, graph method, final lines,
symbolic equation before values, substitution behind every derived
value, bridging, plain linked language, commas near-zero, stacked
fractions, signs and tails exactly as the MS, MCQ notes explained.

Margin mark ticks in the right margin (x 541.5 to 548.5, clear of
the printed border) where each of the 70 Section B marks lands, no
ticks for MCQs, plus three trap flags in white space below Q11,
Q15 and Q18(a)(i), never on answer lines.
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

SRC = '/home/z/my-project/work/sources/wph01-2014-june-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph01-2014-june-ms.pdf'
OUT = '/home/z/my-project/download/wph01-2014-june-solved-linked.pdf'

INK = HS.INK_RGB
RIGHT = 553.0

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)
G = fitz.Font(fontfile=WKMED)

_all_qp = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in doc))
_all_ms = re.sub(r'\s+', ' ', ''.join(p.get_text() for p in ms_doc))
assert 'P42926XA' in _all_qp and 'WPH01/01' in _all_qp
assert 'Physics on the Go' in _all_qp
assert 'Tuesday 20 May 2014' in _all_qp
assert 'Mark Scheme (Results)' in _all_ms and 'Summer 2014' in _all_ms
assert 'IA039735' in _all_ms and 'WPH01' in _all_ms
assert 'total mark for this paper is 80' in _all_qp
assert 'TOTAL FOR SECTION A = 10 MARKS' in _all_qp
assert 'TOTAL FOR SECTION B = 70 MARKS' in _all_qp
assert len(doc) == 28 and len(ms_doc) == 16, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon',
             'dynamicpapers', 'physicsandmath'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok
for _tok in ('xtreme', 'pmt', 'downloaded', 'shawon',
             'dynamicpapers', 'physicsandmath'):
    assert _tok not in _all_ms.lower(), 'stamp token %r in MS' % _tok

MARKS = {11: 4, 12: 4, 13: 8, 14: 8, 15: 8, 16: 10, 17: 14, 18: 14}
PARTS = {11: (2, 2), 12: (4,), 13: (3, 3, 2), 14: (2, 4, 2),
         15: (1, 2, 1, 1, 1, 2), 16: (2, 2, 3, 1, 2),
         17: (2, 2, 2, 4, 2, 2), 18: (2, 1, 4, 2, 2, 1, 2)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'B', 3: 'B', 4: 'D', 5: 'B', 6: 'C', 7: 'A',
          8: 'C', 9: 'C', 10: 'D'}

# every printed number asserted with its printed rounding
# MCQ checks: Q5 half extension, Q6 root ratio, Q9 initial speed
assert round(math.sqrt(0.9 / 3.3), 2) == 0.52
assert round(math.sqrt(2 * 9.81 * 2.8), 1) == 7.4
# Q13 tension and repulsive force (MS 0.16 N, 0.06 N, example 0.055 N)
_T13 = 0.015 * 9.81 / math.cos(math.radians(20))
assert round(_T13, 2) == 0.16 and abs(_T13 - 0.1566) < 0.0001
assert round(0.16 * math.sin(math.radians(20)), 3) == 0.055
assert 0.05 <= 0.055 <= 0.07
# Q14 distance, component, work, power (MS 47.5 m, 114.3 N, 5429 J,
# tail power 450 W)
assert 1.9 * 25 == 47.5
_F14 = 45 * 9.81 * math.sin(math.radians(15))
assert round(_F14, 1) == 114.3
assert round(114.3 * 47.5) == 5429
assert round(5429 / 12) == 452
# Q16 mass per second, power, yearly energy (MS 1.06e6 kg, 1.9e9 W,
# 4.9e16 J)
assert round(1060 * 997 / 1e6, 2) == 1.06
_P16 = 1.06e6 * 9.81 * 185
assert round(_P16 / 1e9, 2) == 1.92 and 1.8 <= 1.92 <= 2.0
assert round(0.80 * 1.924e9 / 1e9, 3) == 1.539
assert 60 * 60 * 24 * 365 == 31536000
assert round(1.539e9 * 3.154e7 / 1e16, 2) == 4.85
assert 4.5 <= 4.85 <= 5.1
# Q17 Young modulus from MS readings (MS 177e9 Pa, range 170 to 180)
assert round(150e6 / 0.85e-3 / 1e9) == 176  # tail 177 is MS value
assert 170 <= 176 <= 180
# Q18 gradient, theoretical speed, speed of sound (MS 4.86 then tail
# 4.9, 491, 317)
assert round(35000 / 7200, 2) == 4.86 and 4.75 <= 4.86 <= 4.94
assert abs(9.81 * 50 - 490.5) < 1e-9  # printed as 491, MS value
assert round(380 / 1.2) == 317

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
# PDF page index equals printed page minus 1 throughout this booklet
# =====================================================================
HARD_ROWS = {
    9: [406.64, 434.82, 462.99, 491.17,
        561.33, 589.51, 617.69, 645.86],
    10: [400.88, 429.06, 457.23, 485.41, 513.58, 541.76, 569.94,
         598.11, 626.29, 654.46, 682.64, 710.82, 738.99],
    11: [524.84, 553.01, 581.19, 609.36, 637.54],
    12: [112.91, 141.09, 169.26, 197.44,
         309.78, 337.96, 366.13],
    13: [412.88, 441.06, 469.23, 497.41, 525.58, 553.76],
    14: [212.84, 241.01, 269.19, 297.36, 325.54, 353.72, 381.89,
         410.07, 504.2, 532.38, 560.55, 588.73],
    15: [530.81, 614.99, 643.16, 671.34, 699.51],
    16: [150.89, 179.07, 481.17, 585.3, 613.48, 641.65, 669.83],
    17: [440.81, 468.99, 497.17, 525.34,
         633.48, 661.66, 689.84, 718.01],
    18: [136.88, 165.06, 193.23, 221.41, 249.58, 277.76,
         390.09, 418.27, 554.42, 582.59, 610.77, 638.94],
    19: [552.84, 581.01, 609.19, 637.36],
    20: [326.88, 355.06, 383.23, 467.4, 495.58, 523.75, 551.93,
         580.1, 608.28, 636.46, 664.63],
    21: [516.88, 545.06, 573.23, 601.41],
    22: [150.88, 179.06, 207.23, 235.41, 263.58, 291.76],
    24: [296.46, 404.18, 431.93, 459.68, 487.43, 515.18, 542.93,
         570.68, 598.43, 626.18, 695.94, 723.69, 751.44],
    25: [164.88, 193.06, 221.23, 249.41, 357.55, 385.73,
         507.87, 536.05, 564.23],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        assert any(abs(y - ry) < 0.35 for y in live), \
            'row %.2f missing on page %d' % (ry, pno + 1)
        _n_checked += 1
HARD_TAILS = {12: [225.61], 14: [616.89], 18: [305.92],
              21: [629.57], 24: [779.19], 25: [592.39]}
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
# margin mark ticks, Section B only, no MCQ ticks
# small tick in the right margin inside the border where each mark
# lands.  TICKS asserts total 70.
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
    (1, 60.5, [278.4, 314.4, 350.4, 386.4], 2, 365, 292,
     'Mass has size only so mass is scalar. Thrust is a force '
     'and acceleration both have direction so both are vectors '
     'and C is correct.'),
    (2, 64.8, [182.5, 302.5, 422.5, 542.5], 1, 60, 700,
     'Velocity rises in a straight line so gradient is constant. '
     'Acceleration is therefore constant and its graph is a '
     'horizontal line so B is correct. Constant velocity in C '
     'would need zero acceleration.'),
    (3, 60.5, [302.4, 326.4, 350.4, 374.4], 1, 280, 318,
     'Ball in B has fallen furthest in the same short time. '
     'It met least viscous drag so oil in B has lowest '
     'viscosity and B is correct. Ball in C has fallen least.'),
    (3, 60.5, [494.5, 518.5, 542.5, 566.5], 3, 60, 640,
     'Heating oil lowers its viscosity and lowers viscous drag '
     'on the ball. Ball falls further in the same time so it '
     'is lower down and D is correct.'),
    (4, 64.8, [302.5, 326.5, 350.5, 374.5], 1, 280, 318,
     'Same force stretches stiffer spring X by half the '
     'extension of Y. Stored energy is half force multiplied '
     'by extension so energy in X is half E and B is correct.'),
    (4, 64.8, [542.5, 590.5, 638.5, 686.5], 2, 280, 565,
     'Speed is linked to square root of kinetic energy. Ratio '
     'of speeds after and before is square root of 0.9 divided '
     'by 3.3 so C is correct. D misses the square root.'),
    (5, 60.5, [110.4, 134.4, 158.4, 182.4], 0, 60, 240,
     'Spring constant is applied force per unit extension so '
     'A is correct. Gradient in C is extension divided by '
     'force and that gradient is not k.'),
    (6, 64.8, [386.5, 422.5, 458.5, 494.5], 2, 350, 405,
     'Ball is moving upwards so velocity is upwards. Weight '
     'acts downwards so acceleration is downwards and C is '
     'correct.'),
    (6, 64.8, [626.5, 650.5, 674.5, 698.6], 2, 325, 645,
     'At maximum height final velocity is zero. Equation '
     'v squared equals u squared plus 2 a s gives u as square '
     'root of 2 multiplied by g multiplied by 2.8 so C is '
     'correct.'),
    (7, None, None, 3, 60, 545,
     'Resultant is diagonal of parallelogram built from the '
     'two forces. Horizontal part points right and downward '
     'force wins over upward part so resultant points down '
     'and right as in D.'),
]
# Q10 boxes sit in a row across the page, surveyed separately
Q10_BOXES = [(89.3, 458.5), (204.5, 458.5), (348.5, 458.5),
             (463.7, 458.5)]
CROSSES = []
for _i, (pno, bx, tops, idx, nx, ny, note) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    if _i == 10:
        for (qx, qy) in Q10_BOXES:
            assert any(abs(qx - b[0]) < 0.8 and abs(qy - b[1]) < 0.8
                       for b in boxes), 'Q10 box missing'
        cx, cy = Q10_BOXES[idx][0] + MCQ_CENTRE_OFF, \
            Q10_BOXES[idx][1] + MCQ_CENTRE_OFF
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

# ---- Q11 (4) printed p10: sandstone fold and seismic waves ----
p = 9
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Sandstone is malleable under compression.')],
         tag='Q11a1')
row_tick(p, R[0], 'Q11a malleable')
ink_line(p, R[1], [t_('It undergoes large plastic deformation and')],
         tag='Q11a2')
ink_line(p, R[2], [t_('does not return to its original shape when')],
         tag='Q11a3')
ink_line(p, R[3], [t_('compressive force is removed so it folds.')],
         tag='Q11a4')
row_tick(p, R[3], 'Q11a plastic')
ink_line(p, R[4], [t_('Sandstone shows elastic behaviour at low stresses.')],
         tag='Q11b1')
row_tick(p, R[4], 'Q11b elastic')
ink_line(p, R[5], [t_('It returns to its original shape when the')],
         tag='Q11b2')
ink_line(p, R[6], [t_('force is removed and is not permanently deformed.')],
         tag='Q11b3')
row_tick(p, R[6], 'Q11b return')
ink_line(p, R[7], [t_('So seismic vibrations can pass through it.')],
         tag='Q11b4')
trap_flag(p, 715, 'Folding needs malleable plastic behaviour. '
                  'Seismic waves need elastic behaviour.')

# ---- Q12 (4) printed p11: skateboarder and ball, QWC ----
p = 10
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Vertical motion of the ball is independent of')],
         tag='Q12a')
ink_line(p, R[1], [t_('horizontal motion of ball and skateboarder.')],
         tag='Q12b')
row_tick(p, R[1], 'Q12 independent')
ink_line(p, R[3], [t_('Ball starts with the same horizontal velocity')],
         tag='Q12c')
ink_line(p, R[4], [t_('as the skateboarder.')], tag='Q12d')
row_tick(p, R[4], 'Q12 same velocity')
ink_line(p, R[6], [t_('Only force on the ball is weight acting vertically downwards.')],
         tag='Q12e')
row_tick(p, R[6], 'Q12 weight only')
ink_line(p, R[7], [t_('There is no horizontal force on the ball so')],
         tag='Q12f')
ink_line(p, R[8], [t_('its horizontal velocity does not change.')],
         tag='Q12g')
ink_line(p, R[10], [t_('Ball and skateboarder have the same horizontal')],
         tag='Q12h')
ink_line(p, R[11], [t_('displacement in the same time so the ball stays')],
         tag='Q12i')
ink_line(p, R[12], [t_('directly above the skateboarder and can be caught.')],
         tag='Q12j')
row_tick(p, R[12], 'Q12 same position')

# ---- Q13(a) (3) printed p12: show tension about 0.2 N ----
p = 11
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Magnet X is in equilibrium.')], tag='Q13a1')
ink_line(p, R[1], [t_('Vertical component of tension balances weight.')],
         tag='Q13a2')
ink_line(p, R[2], [t_('m g = T cos 20°')], tag='Q13a3')
row_tick(p, R[2], 'Q13a equation')
ink_line(p, R[3], [t_('0.015 kg × 9.81 N kg'), sup('−1'),
                   t_(' = T cos 20°')], tag='Q13a4')
row_tick(p, R[3], 'Q13a substitution')
ink_line(p, R[4], [t_('T = '),
                   fr([t_('0.015 kg × 9.81 N kg'), sup('−1')],
                      [t_('cos 20°')]),
                   t_(' = 0.16 N')], tag='Q13a5')
row_tick(p, R[4], 'Q13a tension')
ink_at(p, 45, 688, [t_('Tension T is about 0.2 N.')], tag='Q13a6')

# ---- Q13(b) (3) and (c) (2) printed p13 ----
p = 12
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Horizontal component of tension balances R.')],
         tag='Q13b1')
ink_line(p, R[1], [t_('R = T sin 20°')], tag='Q13b2')
row_tick(p, R[1], 'Q13b equation')
ink_line(p, R[2], [t_('R = 0.16 N × sin 20°')], tag='Q13b3')
row_tick(p, R[2], 'Q13b substitution')
ink_line(p, R[3], [t_('R = 0.055 N')], tag='Q13b4')
row_tick(p, R[3], 'Q13b magnitude')
tail_write(p, 225.61, [t_('0.06 N')], x=445.0, tag='Q13b')
ink_line(p, R[4], [t_('Force that X exerts on Y is 0.06 N.')],
         tag='Q13c1')
row_tick(p, R[4], 'Q13c magnitude')
ink_line(p, R[5], [t_('Newton third law says force of X on Y is')],
         tag='Q13c2')
ink_line(p, R[6], [t_('equal and opposite to force of Y on X.')],
         tag='Q13c3')
row_tick(p, R[6], 'Q13c third law')

# ---- Q14(a) (2) printed p14: moving walkway ----
p = 13
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Walkway moves the child forwards at 1.9 m s'),
                   sup('−1'), t_('.')], tag='Q14a1')
ink_line(p, R[1], [t_('Child walks backwards at 1.9 m s'), sup('−1'),
                   t_(' relative to the walkway.')], tag='Q14a2')
ink_line(p, R[2], [t_('Taking forwards as positive gives resultant')],
         tag='Q14a3')
ink_line(p, R[3], [t_('velocity = +1.9 m s'), sup('−1'),
                   t_(' − 1.9 m s'), sup('−1'), t_(' = 0')], tag='Q14a4')
row_tick(p, R[3], 'Q14a resultant zero')
ink_line(p, R[4], [t_('Child stays in the same position relative to')],
         tag='Q14a5')
ink_line(p, R[5], [t_('the ground and start so the start is not reached.')],
         tag='Q14a6')
row_tick(p, R[5], 'Q14a stays')

# ---- Q14(b)(i) (4) printed p15: show work done about 5 kJ ----
p = 14
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Distance along ramp s = v t')], tag='Q14bi1')
row_tick(p, R[0], 'Q14bi speed equation')
ink_line(p, R[1], [t_('s = 1.9 m s'), sup('−1'),
                   t_(' × 25 s = 47.5 m')], tag='Q14bi2')
ink_line(p, R[2], [t_('Component of weight along ramp = m g sin 15°')],
         tag='Q14bi3')
row_tick(p, R[2], 'Q14bi component')
ink_line(p, R[3], [t_('F = 45 kg × 9.81 N kg'), sup('−1'),
                   t_(' × sin 15° = 114.3 N')], tag='Q14bi4')
ink_line(p, R[5], [t_('Work done = F × s')], tag='Q14bi5')
row_tick(p, R[5], 'Q14bi work equation')
ink_line(p, R[6], [t_('Work done = 114.3 N × 47.5 m = 5429 J')],
         tag='Q14bi6')
row_tick(p, R[6], 'Q14bi work value')
ink_line(p, R[7], [t_('Work done by the child is about 5 kJ.')],
         tag='Q14bi7')

# ---- Q14(b)(ii) (2): staircase power, tail MS 450 W ----
ink_line(p, R[8], [t_('Height gained on the staircase is the same.')],
         tag='Q14bii1')
ink_line(p, R[9], [t_('Work done climbing stairs equals work on ramp.')],
         tag='Q14bii2')
row_tick(p, R[9], 'Q14bii same work')
ink_line(p, R[10], [t_('Power = '),
                    fr([t_('work done')], [t_('time')])],
         tag='Q14bii3')
ink_line(p, R[11], [t_('Power = '),
                    fr([t_('5429 J')], [t_('12 s')]),
                    t_(' = 452 W')], tag='Q14bii4')
row_tick(p, R[11], 'Q14bii power')
tail_write(p, 616.89, [t_('450 W')], x=445.0, tag='Q14bii')

# ---- Q15(a)(i) (1) and (a)(ii) (2) printed p16 ----
p = 15
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Accelerating force F is weight of hanging masses M g.')],
         tag='Q15ai')
row_tick(p, R[0], 'Q15ai weight')
ink_line(p, R[1], [t_('s = u t + '), HALF, t_(' a t'), sup('2')],
         tag='Q15aii1')
row_tick(p, R[1], 'Q15aii equation')
ink_line(p, R[2], [t_('Trolley starts from rest so u = 0.')],
         tag='Q15aii2')
ink_line(p, R[3], [t_('s = '), HALF, t_(' a t'), sup('2')],
         tag='Q15aii3')
row_tick(p, R[3], 'Q15aii u zero')
ink_line(p, R[4], [t_('a = '),
                   fr([t_('2 s')], [t_('t'), sup('2')])],
         tag='Q15aii4')

# ---- Q15(a)(iii) (1), (b) (2) and (c) (2) printed p17 ----
p = 16
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Both trolley and hanging masses are accelerated.')],
         tag='Q15aiii1')
ink_line(p, R[1], [t_('Then only accelerating force changes in investigation.')],
         tag='Q15aiii2')
row_tick(p, R[1], 'Q15aiii constant mass')
# axes origin (232.6, 388.7), force up to y 263.6, acceleration to
# x 365.2.  Straight line through the origin.
doc[p].draw_line((232.6, 388.7), (348, 282), color=INK, width=1.6)
tick(p, 320, 'Q15bi straight origin')
ink_line(p, R[2], [t_('Gradient represents total mass being accelerated.')],
         tag='Q15bii')
row_tick(p, R[2], 'Q15bii total mass')
ink_line(p, R[3], [t_('Human reaction time delays starting and stopping.')],
         tag='Q15c1')
row_tick(p, R[3], 'Q15c reaction')
ink_line(p, R[5], [t_('Parallax error occurs when judging passing markers.')],
         tag='Q15c2')
row_tick(p, R[5], 'Q15c parallax')
trap_flag(p, 735, 'Gradient is total accelerated mass. '
                  'It is not trolley mass alone.')

# ---- Q16(a)(i) (2) and (a)(ii) (2) printed p18 ----
p = 17
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('ρ = '),
                   fr([t_('m')], [t_('V')]),
                   t_(' so m = ρ V for one second.')], tag='Q16ai1')
ink_line(p, R[1], [t_('Volume entering in one second is 1060 m'),
                   sup('3'), t_('.')], tag='Q16ai2')
ink_line(p, R[2], [t_('m = 1060 m'), sup('3'),
                   t_(' × 997 kg m'), sup('−3')], tag='Q16ai3')
row_tick(p, R[2], 'Q16ai density use')
ink_line(p, R[3], [t_('m = 1.06 × 10'), sup('6'),
                   t_(' kg so about 1 × 10'), sup('6'),
                   t_(' kg each second.')], tag='Q16ai4')
row_tick(p, R[3], 'Q16ai mass')
ink_line(p, R[4], [t_('Power is gravitational potential energy transferred')],
         tag='Q16aii1')
ink_line(p, R[5], [t_('each second by the falling water.')],
         tag='Q16aii2')
ink_line(p, R[6], [t_('Power = '),
                   fr([t_('m')], [t_('t')]),
                   t_(' × g × h')], tag='Q16aii3')
row_tick(p, R[6], 'Q16aii gpe per second')
ink_line(p, R[7], [t_('Power = 1.06 × 10'), sup('6'),
                   t_(' kg s'), sup('−1'),
                   t_(' × 9.81 N kg'), sup('−1'),
                   t_(' × 185 m')], tag='Q16aii4')
ink_at(p, 45, 752, [t_('Power = 1.92 × 10'), sup('9'),
                    t_(' W = 1.92 GW so about 2 GW.')], tag='Q16aii5')
tick(p, 746, 'Q16aii power')

# ---- Q16(a)(iii) (3), (a)(iv) (1) and (b) (2) printed p19 ----
p = 18
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Electrical power = 0.80 × falling water power')],
         tag='Q16aiii1')
row_tick(p, R[0], 'Q16aiii efficiency')
ink_line(p, R[1], [t_('Electrical power = 0.80 × 1.924 × 10'), sup('9'),
                   t_(' W = 1.539 × 10'), sup('9'), t_(' W')],
         tag='Q16aiii2')
ink_line(p, R[2], [t_('Seconds in one year = 60 × 60 × 24 × 365')],
         tag='Q16aiii3')
ink_line(p, R[3], [t_('Time in one year = 3.154 × 10'), sup('7'),
                   t_(' s')], tag='Q16aiii4')
ink_line(p, R[4], [t_('Electrical energy = power × time')],
         tag='Q16aiii5')
row_tick(p, R[4], 'Q16aiii energy equation')
ink_line(p, R[5], [t_('Electrical energy = 1.539 × 10'), sup('9'),
                   t_(' W × 3.154 × 10'), sup('7'),
                   t_(' s = 4.85 × 10'), sup('16'), t_(' J')],
         tag='Q16aiii6')
row_tick(p, R[5], 'Q16aiii energy')
tail_write(p, 305.92, [t_('4.9 × 10'), sup('16'), t_(' J')],
           x=435.0, tag='Q16aiii')
ink_line(p, R[6], [t_('Work is done against friction between water')],
         tag='Q16aiv1')
ink_line(p, R[7], [t_('and turbines so energy transfers as thermal energy.')],
         tag='Q16aiv2')
row_tick(p, R[7], 'Q16aiv friction')
ink_line(p, R[8], [t_('Greater viscosity gives lower flow rate of salt water.')],
         tag='Q16b1')
row_tick(p, R[8], 'Q16b flow rate')
ink_line(p, R[9], [t_('Less mass of salt water reaches turbines each second.')],
         tag='Q16b2')
row_tick(p, R[9], 'Q16b mass per second')
ink_line(p, R[11], [t_('So electrical power output is lower with salt water.')],
         tag='Q16b3')

# ---- Q17(a)(i) (2) labels and (a)(ii) (2) printed p20 ----
p = 19
R = HARD_ROWS[p]
# concrete layer y about 369 to 385, steel base y about 379 to 404,
# beam centre x about 287.  Labels sit clear of both materials with
# leader arrows into the correct layer only.
note_at(p, 225, 355, 'compression')
arrow(doc[p], 287, 358, 287, 374)
tick(p, 366, 'Q17ai compression')
note_at(p, 255, 430, 'tension')
arrow(doc[p], 287, 418, 287, 400)
tick(p, 410, 'Q17ai tension')
ink_line(p, R[0], [t_('Concrete layer is in compression and concrete')],
         tag='Q17aii1')
ink_line(p, R[1], [t_('is strong under compression.')], tag='Q17aii2')
row_tick(p, R[1], 'Q17aii concrete')
ink_line(p, R[2], [t_('Steel base is in tension and steel is')],
         tag='Q17aii3')
ink_line(p, R[3], [t_('strong under tension.')], tag='Q17aii4')
row_tick(p, R[3], 'Q17aii steel')

# ---- Q17(b)(i) (2) and (b)(ii) (4) printed p21 ----
p = 20
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Concrete is brittle.')], tag='Q17bi1')
row_tick(p, R[0], 'Q17bi brittle')
ink_line(p, R[1], [t_('It breaks after little or no plastic deformation.')],
         tag='Q17bi2')
row_tick(p, R[1], 'Q17bi definition')
ink_line(p, R[3], [t_('Steel is ductile.')], tag='Q17bii1')
row_tick(p, R[3], 'Q17bii ductile')
ink_line(p, R[4], [t_('Graph shows large strain before the fracture point.')],
         tag='Q17bii2')
ink_line(p, R[5], [t_('At the elastic limit or yield point steel')],
         tag='Q17bii3')
row_tick(p, R[5], 'Q17bii limit point')
ink_line(p, R[6], [t_('becomes plastic and large increase in strain')],
         tag='Q17bii4')
ink_line(p, R[7], [t_('occurs for little increase in stress.')],
         tag='Q17bii5')
row_tick(p, R[7], 'Q17bii plastic strain')
ink_line(p, R[8], [t_('Steel stretches and shows permanent deformation')],
         tag='Q17bii6')
ink_line(p, R[9], [t_('so bridge shape changes visibly before failure.')],
         tag='Q17bii7')
row_tick(p, R[9], 'Q17bii visible sign')

# ---- Q17(c)(i) (2) printed p22: Young modulus gradient ----
p = 21
R = HARD_ROWS[p]
# graph origin (88.4, 402.8), strain scale 113.4 pt per 1.0 x 10^-3,
# stress scale 1.138 pt per MPa.  Reading point 0.85 x 10^-3 and
# 150 MPa sits on the linear section at (184.8, 232.2).
dash(doc[p], 88.4, 232.2, 184.8, 232.2)
dash(doc[p], 184.8, 232.2, 184.8, 402.8)
ink_line(p, R[0], [t_('Young modulus E = '),
                   fr([t_('stress')], [t_('strain')]),
                   t_(' from gradient of linear section.')],
         tag='Q17ci1')
ink_line(p, R[1], [t_('Gradient readings are 150 MPa at strain 0.85 × 10'),
                   sup('−3'), t_('.')], tag='Q17ci2')
ink_line(p, R[2], [t_('E = '),
                   fr([t_('150 × 10'), sup('6'), t_(' Pa')],
                      [t_('0.85 × 10'), sup('−3')])],
         tag='Q17ci3')
row_tick(p, R[2], 'Q17ci gradient use')
ink_line(p, R[3], [t_('E = 176 × 10'), sup('9'), t_(' Pa')],
         tag='Q17ci4')
row_tick(p, R[3], 'Q17ci modulus')
tail_write(p, 629.57, [t_('177 × 10'), sup('9'), t_(' Pa')],
           x=435.0, tag='Q17ci')

# ---- Q17(c)(ii) (2) printed p23: definitions ----
p = 22
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Elastic limit is the point beyond which steel')],
         tag='Q17cii1')
ink_line(p, R[1], [t_('does not return to its original length when')],
         tag='Q17cii2')
ink_line(p, R[2], [t_('deforming force is removed.')], tag='Q17cii3')
row_tick(p, R[2], 'Q17cii elastic limit')
ink_line(p, R[4], [t_('Yield point is the point where large strain occurs')],
         tag='Q17cii4')
ink_line(p, R[5], [t_('for little or no increase in stress.')],
         tag='Q17cii5')
row_tick(p, R[5], 'Q17cii yield point')

# ---- Q18 graph guides printed p24 for (a)(iv) gradient ----
p = 23
# graph origin (156.5, 746.6), time scale 28.35 pt per 1000 s,
# height scale 5.669 pt per 1000 m.  Reading point 7200 s and
# 35000 m sits on the straight section at (360.6, 548.2).
dash(doc[p], 156.5, 548.2, 360.6, 548.2)
dash(doc[p], 360.6, 548.2, 360.6, 746.6)

# ---- Q18(a)(i) (2) free body diagram printed p25 ----
p = 24
R = HARD_ROWS[p]
# printed dot centre (297.6, 165.9), radius 4.9.  Upthrust up from
# the dot, drag down touching the dot beside the printed weight.
arrow(doc[p], 297.6, 161, 297.6, 118)
note_at(p, 235, 112, 'upthrust')
tick(p, 135, 'Q18ai upthrust')
arrow(doc[p], 293, 168, 293, 204)
note_at(p, 248, 198, 'drag')
tick(p, 190, 'Q18ai drag')
trap_flag(p, 232, 'Balloon is rising so drag acts downwards.')

# ---- Q18(a)(ii) (1) expression ----
ink_line(p, R[0], [t_('Upthrust − weight − drag = 0')], tag='Q18aii')
row_tick(p, R[0], 'Q18aii balance')

# ---- Q18(a)(iii) (4) upthrust changes, QWC ----
ink_line(p, R[1], [t_('Density of air decreases as the balloon rises.')],
         tag='Q18aiii1')
row_tick(p, R[1], 'Q18aiii density')
ink_line(p, R[2], [t_('Lower air density tends to decrease upthrust.')],
         tag='Q18aiii2')
row_tick(p, R[2], 'Q18aiii density effect')
ink_line(p, R[3], [t_('Envelope volume increases as the balloon rises.')],
         tag='Q18aiii3')
row_tick(p, R[3], 'Q18aiii volume')
ink_line(p, R[4], [t_('Greater displaced air volume tends to increase upthrust.')],
         tag='Q18aiii4')
ink_line(p, R[6], [t_('Effect of decreasing air density is greater')],
         tag='Q18aiii5')
ink_line(p, R[7], [t_('than effect of increasing volume.')],
         tag='Q18aiii6')
row_tick(p, R[7], 'Q18aiii comparison')
ink_line(p, R[8], [t_('Upthrust decreases overall until it equals weight')],
         tag='Q18aiii7')
ink_line(p, R[9], [t_('at maximum height.')], tag='Q18aiii8')

# ---- Q18(a)(iv) (2) velocity from graph, tail MS 4.9 ----
ink_line(p, R[10], [t_('Velocity is gradient of height time graph.')],
         tag='Q18aiv1')
ink_line(p, R[11], [t_('v = '),
                    fr([t_('change in height')], [t_('change in time')]),
                    t_(' = '),
                    fr([t_('35000 m')], [t_('7200 s')])],
         tag='Q18aiv2')
row_tick(p, R[11], 'Q18aiv gradient')
ink_line(p, R[12], [t_('v = 4.86 m s'), sup('−1')], tag='Q18aiv3')
row_tick(p, R[12], 'Q18aiv velocity')
tail_write(p, 779.19, [t_('4.9 m s'), sup('−1')], x=445.0, tag='Q18aiv')

# ---- Q18(b)(i) (2), (b)(ii) (1) and (c) (2) printed p26 ----
p = 25
R = HARD_ROWS[p]
ink_line(p, R[0], [t_('Baumgartner starts from rest so u = 0.')],
         tag='Q18bi1')
ink_line(p, R[1], [t_('v = u + a t with a = g')], tag='Q18bi2')
row_tick(p, R[1], 'Q18bi equation')
ink_line(p, R[2], [t_('v = 0 + 9.81 m s'), sup('−2'),
                   t_(' × 50 s')], tag='Q18bi3')
ink_line(p, R[3], [t_('v = 491 m s'), sup('−1'),
                   t_(' so about 500 m s'), sup('−1'), t_('.')],
         tag='Q18bi4')
row_tick(p, R[3], 'Q18bi speed')
ink_line(p, R[4], [t_('Air resistance acted on Baumgartner and reduced')],
         tag='Q18bii1')
ink_line(p, R[5], [t_('his downward acceleration.')], tag='Q18bii2')
row_tick(p, R[5], 'Q18bii air resistance')
ink_line(p, R[6], [t_('Mach number = '),
                   fr([t_('speed of object')],
                      [t_('speed of sound')])],
         tag='Q18c1')
ink_line(p, R[7], [t_('1.2 = '),
                   fr([t_('380 m s'), sup('−1')],
                      [t_('speed of sound')])],
         tag='Q18c2')
row_tick(p, R[7], 'Q18c ratio')
ink_line(p, R[8], [t_('Speed of sound = '),
                   fr([t_('380 m s'), sup('−1')], [t_('1.2')]),
                   t_(' = 317 m s'), sup('−1')], tag='Q18c3')
row_tick(p, R[8], 'Q18c sound speed')
tail_write(p, 592.39, [t_('317 m s'), sup('−1')], x=445.0, tag='Q18c')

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
