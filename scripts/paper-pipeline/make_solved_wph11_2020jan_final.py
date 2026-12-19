"""
WPH11/01 January 2020 (P60480A) - solved paper generator, FINAL recreation.

The benchmark paper recreated to the standard settled on June 2020 final
(user instruction 2026-12-18).  Layout, wording and structure are the
benchmark v4 exactly (clause per dotted row, surplus rows spread, Patrick
Hand 17.5/13/11 pt, +0.12 em word spacing, one ink #142985, one relation
per line, MCQ crosses + margin notes), with three changes only:

  * STACKED FRACTIONS: every genuine fraction or division in the main ink
    is a drawn stacked fraction (numerator over a rule over denominator at
    FRAC_SIZE 12.5 pt) instead of inline a/b, the division sign or the
    one-half glyph.  Plain-text notes say "divided by" / "half".  Units
    keep superscript form (m s^-1) and axis labels keep quantity/unit.
    A superscript inside a denominator is raised less so it never crosses
    the fraction rule.  A root over a fraction uses a hand-drawn tall
    root sign with a raised vinculum.
  * COMMA RULE (user, 2026-12-18): in non-6-mark answers the comma before
    "so" is removed and nothing else changes.  No style or structure
    change.  Asserted in QA: zero ", so" outside Q14.
  * Q14, the only 6-mark explain question, is restaged: short declarative
    sentences, one mark-scheme indicative point per sentence, grouped in
    stages separated by blank dotted rows, wrapped leaving a right
    margin.  Commas and conjunctions (because, so, although, too) are
    used where they improve linkage, per the user refinement.  Structure
    follows the examiner report (WPH11_01_pef_20200305): describe the
    property changes read from the graph (stiffness, strength, toughness),
    do not explain how the glue works, and do not confuse Young modulus
    with strength.  All indicative points come from the mark scheme.

Methodology unchanged: mark scheme is the only answer source, every number
asserted in code, MCQ double lock, sketches as benchmark (Q11 axes,
Q13(b) graph, Q17 guides, Q19(a) free-body diagram), no em/en dashes,
colons or semicolons in ink.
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

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2020-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2020-jan-solved-final.pdf'

INK = HS.INK_RGB                 # #142985 dark pen blue, one colour for all ink
RIGHT = 551.0                    # printed dotted rows end at 550.1 (surveyed)

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=PAT)      # Patrick Hand, the handwriting ink
G = fitz.Font(fontfile=WKMED)    # WenKai Medium, fallback for Greek/math glyphs

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P60480A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Monday 13 January 2020' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'January 2020' in _all_ms and 'WPH11' in _all_ms
assert 'WPH11_01_MS_2020' in _all_ms, 'wrong MS, WPH11_01_MS_2020 expected'
assert 'The total mark for this paper is 80' in _all_qp
assert len(doc) == 24 and len(ms_doc) == 18, (len(doc), len(ms_doc))
for _tok in ('www', 'xtreme', 'pmt', 'downloaded', 'shawon'):
    assert _tok not in _all_qp.lower(), 'stamp token %r in QP' % _tok

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 5, 12: 6, 13: 6, 14: 6, 15: 8, 16: 9, 17: 9, 18: 9, 19: 12}
# part marks transcribed from the MS; Q14 is the only 6-mark explain part
PARTS = {11: (5,), 12: (1, 5), 13: (1, 3, 2), 14: (6,), 15: (2, 2, 4),
         16: (2, 3, 4), 17: (4, 3, 2), 18: (1, 3, 3, 2), 19: (3, 3, 4, 2)}
for _q, _ps in PARTS.items():
    assert sum(_ps) == MARKS[_q], (_q, _ps)
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'C', 2: 'B', 3: 'B', 4: 'D', 5: 'D', 6: 'A', 7: 'D', 8: 'D', 9: 'C', 10: 'A'}
# Q6  Delta v = final - initial = (-5) - (+7) = -12, option A divides by -300
assert (-5 - 7) / (-300) == 0.04 and abs((-5 - 7) / 300 + 0.04) < 1e-9
# Q7  combined speed = (mv - 3mv) / 4m = -v/2, so X ends slower than v
assert abs((1 * 1 - 3 * 1) / 4 + 0.5) < 1e-9
# Q12(b)
W12 = 9.1e-4 * 9.81
D12 = W12 - 1.1e-3
F12 = 6 * math.pi * 3.0e-3 * 8.9e-4 * 0.50
assert abs(W12 - 8.927e-3) < 1e-6 and round(W12, 4) == 0.0089
assert abs(D12 - 7.827e-3) < 1e-6 and round(D12, 4) == 0.0078
assert abs(F12 - 2.5165e-5) < 1e-8 and 2.4e-5 <= F12 <= 2.6e-5
assert round(D12 / F12) == 311 and 250 <= D12 / F12 <= 350
assert abs(D12 / (6 * math.pi * 3.0e-3 * 8.9e-4) - 155.6) < 1.0   # 155 m s-1 alternative
# Q15
v15 = math.sqrt(2 * 9.81 * 0.60)
assert abs(v15 - 3.4311) < 1e-3 and round(v15, 2) == 3.43
vh15 = 3.43 * math.sin(math.radians(70))
vv15 = 3.43 * math.cos(math.radians(70))
assert round(vh15, 1) == 3.2 and round(vv15, 2) == 1.17
t15 = 1.23 / 3.22
assert round(t15, 2) == 0.38
s15 = 1.17 * 0.38 - 0.5 * 9.81 * 0.38 ** 2
assert abs(s15 + 0.2637) < 1e-3 and round(s15, 2) == -0.26
assert round(0.86 - 0.26, 2) == 0.60 and 0.86 - 0.26 > 0
tg15 = (1.1731 + math.sqrt(1.1731 ** 2 + 2 * 9.81 * 0.86)) / 9.81
horiz15 = 3.2236 * tg15
assert abs(horiz15 - 1.79) < 0.01 and horiz15 > 1.23
# Q16
h16 = 0.5 * 9.81 * 0.083 ** 2
assert abs(h16 - 0.0337905) < 1e-6 and round(h16 * 100, 1) == 3.4
assert abs(6.2 / 1.8 - 3.44) < 0.01                                # measurement route
avg16 = 0.034 / 0.083
assert round(avg16, 2) == 0.41
assert round(2 * avg16, 2) == 0.82 and abs(9.81 * 0.083 - 0.81) < 0.005
m_w16 = 0.14 * 0.11
m_k16 = 0.11 - m_w16
v_st16 = m_k16 * 1.5 / m_w16
assert abs(m_w16 - 0.0154) < 1e-9 and abs(m_k16 - 0.0946) < 1e-9
assert abs(v_st16 - 9.2143) < 1e-3 and round(v_st16, 1) == 9.2
# Q17
grad17 = (4.4 - 1.8) / (0.50 - 0.20)
assert abs(grad17 - 8.6667) < 1e-3 and round(grad17, 1) == 8.7
k17 = 0.300 * 8.7 ** 2
assert abs(k17 - 22.707) < 1e-3 and 22 <= k17 <= 26
# Q18
d18 = (0.230 + 0.235 + 0.230 + 0.240) / 4
assert abs(d18 - 0.23375) < 1e-9 and round(d18, 3) == 0.234
A18 = math.pi * (0.234e-3) ** 2 / 4
assert abs(A18 - 4.3002e-8) < 1e-11 and round(A18 * 1e8, 1) == 4.3
E18 = 195 * 9.81 * 3.50 / A18
assert abs(E18 - 1.557e11) / 1.557e11 < 0.01 and round(E18 / 1e11, 2) == 1.56
# Q19(b)(ii)
V19 = 0.150 / 1000
m19 = 2000 * V19
assert abs(V19 - 1.5e-4) < 1e-9 and abs(m19 - 0.30) < 1e-9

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

def ink_line(pno, row_y, segs, size=MAIN, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline (BASELINE_UP above)."""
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

HARD_ROWS = {
    7: [504.17, 532.35, 560.52, 588.7, 616.87, 645.05, 673.23],
    8: [164.83, 348.94, 377.12, 405.29, 433.47, 461.64, 489.82, 518.0, 546.17, 574.35],
    9: [289.44, 317.62],
    10: [122.88, 151.06, 179.23, 207.41],
    12: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91, 310.09, 338.26, 366.44,
         394.62, 422.79, 450.97, 479.14, 507.32, 535.5],
    13: [409.5, 437.68, 465.85, 494.03],
    14: [423.46, 451.63, 479.81, 507.99, 536.16, 564.34, 592.51, 620.69],
    15: [483.26, 511.44],
    16: [112.86, 141.03, 169.21, 197.38, 225.56, 409.83, 438.0, 466.18, 494.36, 522.53,
         550.71],
    17: [587.8, 615.98, 644.15, 672.33, 700.51, 728.68],
    18: [136.85, 165.02, 193.2, 221.37, 249.55, 456.38, 484.56, 512.73],
    19: [174.81, 202.99, 381.27, 409.45, 437.62, 465.8],
    20: [174.82, 203.0, 231.18, 259.35, 287.53, 315.7, 343.88, 494.19, 522.36, 550.54,
         578.71],
    22: [122.68, 150.68, 178.69, 206.69, 361.68, 389.68, 417.69, 445.69, 473.69, 501.69,
         628.68, 656.68, 684.69],
}
_n_checked = 0
for pno, rows in HARD_ROWS.items():
    live = live_rows(pno)
    for ry in rows:
        near = [y for y in live if abs(y - ry) < 0.35]
        assert near, 'row %.2f missing on page %d (live %s)' % (ry, pno + 1, sorted(live)[:4])
        _n_checked += 1
HARD_TAILS = {13: [616.17, 644.35], 15: [539.61], 16: [253.72, 691.56], 18: [362.23],
              19: [522.14], 20: [372.04], 22: [529.68]}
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

MCQ = [
    # page, x0, tops, answer idx, note
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 2,
     'units of force, momentum and work done are kg m s\u207b\u00b2, kg m s\u207b\u00b9 and kg m\u00b2 s\u207b\u00b2 '
     'so kg m\u00b2 s\u207b\u00b3 is power, C.'),
    (1, 60.5, [362.4, 386.4, 410.4, 434.4], 1,
     'field strength is force per unit mass (B), energy per unit length is a force, '
     'and energy per unit mass is the potential.'),
    (2, 64.9, [350.5, 374.5, 398.5, 422.5], 1,
     'the change in velocity joins the head of the before arrow to the head of the '
     'after arrow, and only B does that.'),
    (3, 60.5, [122.4, 146.4, 170.4, 194.4], 3,
     'moving upwards, the weight mg and the air resistance F both act downwards '
     'so the resultant is mg + F = ma, D.'),
    (3, 60.5, [458.4, 482.4, 506.4, 530.4], 3,
     'the areas under the two graphs are not equal, and P returns to its start '
     'so Q ends further from it, D.'),
    (4, 64.9, [146.4, 194.4, 242.4, 290.4], 0,
     '\u0394v = (\u22125) \u2212 (+7) = \u221212 m s\u207b\u00b9 so t = (\u221212) divided by (\u2212300) = 0.04 s, which is A. '
     'B and D use a change of only 2 m s\u207b\u00b9 and C leaves the time negative.'),
    (4, 64.9, [458.5, 482.5, 506.5, 530.5], 3,
     ('block', 90, 585,
      'the forces between X and Y are equal and opposite (Newton\u2019s third law) so A and B '
      'are wrong.  After the collision they move together at v divided by 2 so the speed of X is '
      'less than v, D.')),
    (5, 60.5, [122.4, 170.4, 218.4, 266.4], 3,
     'efficiency = useful divided by input = 0.68 so input = (350 \u00d7 25) divided by 0.68, which is D. '
     'A and B multiply instead of divide, and C divides by 68 not 68%.'),
    (5, 60.5, [566.4, 590.4, 614.4, 638.4], 2,
     ('block', 90, 700,
      'R is the limit of proportionality, Q the elastic limit and P the yield point so C. '
      'In A every column is wrong, B swaps P and Q, and D swaps Q and R.')),
    (6, 64.9, [254.4, 278.4, 302.4, 326.4], 0,
     'the drag grows with speed so the resultant force and the acceleration fall, '
     'giving the decreasing gradient, A, while the weight and upthrust stay constant.'),
]
CROSSES = []   # (question, page, letter) for the post-build lock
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
# SECTION B  (no chained equations - see the header)
# =====================================================================

# ---- p8 / Q11 (5): free-fall, graph sketch + method ----
p = 7
ink_line(p, 504.17, [t_('The ball bearing falls from rest so u = 0.')], tag='Q11a')
ink_line(p, 532.35, [t_('s = ut + '), HALF, t_('at'), sup('2'), t_(', and with u = 0 and s = l,')], tag='Q11b')
ink_line(p, 560.52, [t_('l = '), HALF, t_(' g t'), sup('2')], tag='Q11c')
ink_line(p, 588.7, [t_('Rearranging gives t'), sup('2'), t_(' = '),
                    fr([t_('2l')], [t_('g')]), t_(' so a graph of t'),
                    sup('2'), t_(' against l is a')], tag='Q11d')
ink_line(p, 616.87, [t_('straight line through the origin, with the axes labelled as shown.')],
         tag='Q11e')
ink_line(p, 645.05, [t_('The gradient of the graph is '), fr([t_('2')], [t_('g')]), t_(' so g = '), fr([t_('2')], [t_('gradient')]), t_(',')], tag='Q11f')
ink_line(p, 673.23, [t_('which gives g in m s'), sup('\u22122'), t_('.')], tag='Q11g')
# sketch: label the blank axes and draw the expected straight line through the origin
ink_at(p, 168, 378, [t_('t'), sup('2'), t_(' / s'), sup('2')], size=NOTE, tag='Q11ylab')
ink_at(p, 312, 487, [t_('l / m')], size=NOTE, tag='Q11xlab')
doc[p].draw_line((240.5, 469.2), (330, 386), color=INK, width=1.4)
note_at(p, 380, 398, '(the straight line through the origin that the student expects)')

# ---- p9 / Q12 (6): Stokes' law ----
p = 8
ink_line(p, 164.83, [t_('The flow of the fluid past the sphere must be laminar (non-turbulent).')],
         tag='Q12a')
ink_line(p, 348.94, [t_('W = mg')], tag='Q12b1')
ink_line(p, 377.12, [t_('W = 9.1 \u00d7 10'), sup('\u22124'), t_(' kg \u00d7 9.81 N kg'), sup('\u22121'),
                     t_(' = 8.9 \u00d7 10'), sup('\u22123'), t_(' N')], tag='Q12b2')
ink_line(p, 405.29, [t_('The sphere falls at constant speed so the resultant force is zero,')],
         tag='Q12b3')
ink_line(p, 433.47, [t_('W = U + D')], tag='Q12b4')
ink_line(p, 461.64, [t_('D = 8.9 \u00d7 10'), sup('\u22123'), t_(' \u2212 1.1 \u00d7 10'), sup('\u22123'),
                     t_(' = 7.8 \u00d7 10'), sup('\u22123'), t_(' N')], tag='Q12b5')
ink_line(p, 489.82, [t_('Stokes\u2019 law gives F = 6\u03c0r\u03b7v')], tag='Q12b6')
ink_line(p, 518.0, [t_('F = 6 \u00d7 \u03c0 \u00d7 3.0 \u00d7 10'), sup('\u22123'), t_(' \u00d7 8.9 \u00d7 10'), sup('\u22124'),
                    t_(' \u00d7 0.50 = 2.5 \u00d7 10'), sup('\u22125'), t_(' N')], tag='Q12b7')
ink_line(p, 546.17, [t_('F = 2.5 \u00d7 10'), sup('\u22125'), t_(' N is about 300 times smaller than the 7.8 \u00d7 10'),
                    sup('\u22123'), t_(' N drag')], tag='Q12b8')
ink_line(p, 574.35, [t_('needed so Stokes\u2019 law cannot be applied to this falling sphere.')], tag='Q12b9')
note_line(p, 602.53, '(or, from Stokes with F = 7.8 \u00d7 10\u207b\u00b3 N, v would be 155 m s\u207b\u00b9, not 0.50 m s\u207b\u00b9)')

# ---- p10 / Q13 (6): book on a shelf ----
p = 9
ink_line(p, 289.44, [t_('The centre of gravity is the single point at which the whole weight')],
         tag='Q13a1')
ink_line(p, 317.62, [t_('of the book may be taken to act.')], tag='Q13a2')
# (b) sketch on the printed axes: R from half W at x = 0 up to W at l/2
dash(doc[p], 227.0, 620.0, 344.3, 620.0)
doc[p].draw_line((227.2, 683.5), (344.3, 620.0), color=INK, width=1.4)
ink_at(p, 194, 687.5, [t_('half W')], size=NOTE, tag='Q13b-halfW')
ink_at(p, 208, 630.5, [t_('W')], size=NOTE, tag='Q13b-W')
note_at(p, 402, 655, '(R rises steadily from half W at x = 0 up to W at half l, where the book is on the '
                     'point of tipping)')

# ---- p11 / Q13(c): why it topples ----
p = 10
ink_line(p, 122.88, [t_('When x > '), fr([t_('l')], [t_('2')]), t_(' the centre of gravity is no longer above the shelf')],
         tag='Q13c1')
ink_line(p, 151.06, [t_('so the line of action of the weight passes beyond the edge of the')],
         tag='Q13c2')
ink_line(p, 179.23, [t_('shelf.')], tag='Q13c3')
ink_line(p, 207.41, [t_('The weight then has a clockwise moment about the edge of the shelf,')],
         tag='Q13c4')
ink_line(p, 235.59, [t_('and there is no anticlockwise moment to balance it so the book')], tag='Q13c5')
ink_line(p, 263.76, [t_('rotates off the shelf.')], tag='Q13c6')

# ---- p13 / Q14 (6, starred): self-healing concrete, staged ----
# Examiner report: describe the property changes read from the graph
# (stiffness, strength, toughness), not how the glue works, and never
# confuse Young modulus with strength.  Indicative points, in order:
# no change at low stress; steeper graph at high stress; greater Young
# modulus / stiffer; greater maximum stress / stronger; greater area
# under graph; more energy absorbed / tougher.  Commas and conjunctions
# are kept where they carry the linkage (user refinement 2026-12-18).
p = 12
STAGES14 = [
    'At low stress, both graphs follow the same line, so the '
    'properties are unchanged.',
    'At greater stress, the capsule graph is steeper. Because the '
    'gradient is the Young modulus, the capsule concrete is stiffer.',
    'It also reaches a greater maximum stress before fracture, '
    'so it is stronger.',
    'The area under its graph is greater too. Because this area is '
    'the energy absorbed, more energy is absorbed before fracture, '
    'so it is tougher.',
    'Overall, stiffness, strength and toughness all increase once '
    'the stress is high enough.',
]
_rows14 = HARD_ROWS[12]
_i14 = 0
for _si, _stage in enumerate(STAGES14):
    if _si:
        _i14 += 1                      # blank dotted row between stages
    _words = _stage.split(' ')
    _line = ''
    _stage_rows = 0
    for _wd in _words:
        _trial = (_line + ' ' + _wd).strip()
        if hand_len(_trial, MAIN) + 45 > 481 and _line:
            ink_line(p, _rows14[_i14], [t_(_line)], tag='Q14-s%d' % _si)
            _i14 += 1
            _stage_rows += 1
            _line = _wd
        else:
            _line = _trial
    if _line:
        ink_line(p, _rows14[_i14], [t_(_line)], tag='Q14-s%d' % _si)
        _i14 += 1
        _stage_rows += 1
    assert _stage_rows <= 4, 'Q14 stage %d too dense' % _si
assert _i14 <= len(_rows14), 'Q14 overflows its rows'
print('Q14 staged in %d of %d rows' % (_i14, len(_rows14)))

# ---- p14 / Q15 (8): ball bouncing on a ramp ----
p = 13
ink_line(p, 409.5, [t_('v'), sup('2'), t_(' = u'), sup('2'), t_(' + 2as with u = 0')], tag='Q15a1')
ink_line(p, 437.68, [t_('v'), sup('2'), t_(' = 2 \u00d7 9.81 \u00d7 0.60 = 11.77 m'), sup('2'),
                     t_(' s'), sup('\u22121')], tag='Q15a2')
ink_line(p, 465.85, [t_('v = '), rt('11.77'), t_(' = 3.43 m s'), sup('\u22121'), t_(' \u2248 3.4 m s'),
                     sup('\u22121'), t_(', about 3 m s'), sup('\u22121'), t_(' as stated.')], tag='Q15a3')
note_line(p, 494.03, '(or mgh = half m v\u00b2, which gives the same 3.43 m s\u207b\u00b9)')
tail_write(p, 616.17, [t_('3.4 sin 70\u00b0 = 3.2 m s'), sup('\u22121')], x=384, tag='Q15b-h')
tail_write(p, 644.35, [t_('3.4 cos 70\u00b0 = 1.2 m s'), sup('\u22121')], x=384, tag='Q15b-v')

# ---- p15 / Q15(c): second bounce? ----
p = 14
ink_line(p, 423.46, [t_('From (b) the horizontal component is 3.2 m s'), sup('\u22121'),
                     t_(' so the time to')], tag='Q15c1')
ink_line(p, 451.63, [t_('travel the 1.23 m to the end of the ramp is t = '), fr([t_('1.23')], [t_('3.22')]), t_(' = 0.38 s.')],
         tag='Q15c2')
ink_line(p, 479.81, [t_('In that time the vertical displacement, with u = 1.17 m s'), sup('\u22121'),
                     t_(', is')], tag='Q15c3')
ink_line(p, 507.99, [t_('s = ut + '), HALF, t_('at'), sup('2')], tag='Q15c4')
ink_line(p, 536.16, [t_('s = (1.17 \u00d7 0.38) \u2212 ('), HALF, t_(' \u00d7 9.81 \u00d7 0.38'), sup('2'),
                     t_(') = \u22120.26 m, a drop of 0.26 m.')], tag='Q15c5')
ink_line(p, 564.34, [t_('A is 0.86 m above the ground so the ball clears the end of the ramp')],
         tag='Q15c6')
ink_line(p, 592.51, [t_('at 0.86 \u2212 0.26 = 0.60 m so it does not bounce again.')],
         tag='Q15c7')
note_line(p, 620.69, '(or the ball reaches ground level after 1.79 m horizontally, and 1.79 > 1.23, '
                     'ecf from (a) and (b))')

# ---- p16 / Q16(a)(i): maximum height ----
p = 15
ink_line(p, 483.26, [t_('The 83 ms is the time to reach the top so h = '), HALF, t_(' g t'), sup('2')],
         tag='Q16ai1')
ink_line(p, 511.44, [t_('h = '), HALF, t_(' \u00d7 9.81 \u00d7 (0.083)'), sup('2'),
                     t_(' = 0.0338 m = 3.4 cm')], tag='Q16ai2')
tail_write(p, 539.61, [t_('3.4 cm')], tag='Q16ai-tail')
note_at(p, 45, 570, '(or measured 6.2 cm on the photograph and divided by the 1.8 scale factor = 3.4 cm, '
                    'accepted 3.4 \u00b1 0.1 cm)')

# ---- p17 / Q16(a)(ii) + (b): initial speed, steam speed ----
p = 16
ink_line(p, 112.86, [t_('The kernel rises with a uniform deceleration g so the average speed')],
         tag='Q16aii1')
ink_line(p, 141.03, [t_('is '), fr([t_('0.034 m')], [t_('0.083 s')]), t_(' = 0.41 m s'), sup('\u22121'), t_('.')], tag='Q16aii2')
ink_line(p, 169.21, [t_('For a uniform deceleration from u down to 0, the average speed is')],
         tag='Q16aii3')
ink_line(p, 197.38, [fr([t_('u + 0')], [t_('2')]), t_(' so u = 2 \u00d7 0.41 = 0.82 m s'), sup('\u22121'), t_('.')],
         tag='Q16aii4')
note_line(p, 225.56, '(or v = u + at with v = 0 and a = \u2212g gives u = 9.81 \u00d7 0.083 = 0.81 m s\u207b\u00b9)')
tail_write(p, 253.72, [t_('0.82 m s'), sup('\u22121')], tag='Q16aii-tail')
ink_line(p, 409.83, [t_('mass of water turned to steam = 14% \u00d7 0.11 g = 0.0154 g')],
         tag='Q16b1')
ink_line(p, 438.0, [t_('mass of the popped kernel = 0.11 \u2212 0.0154 = 0.0946 g')], tag='Q16b2')
ink_line(p, 466.18, [t_('The total momentum before the pop is zero so by conservation')],
         tag='Q16b3')
ink_line(p, 494.36, [t_('of momentum the total momentum after the pop must be zero too.')],
         tag='Q16b4')
ink_line(p, 522.53, [t_('0 = (0.0946 g \u00d7 1.5 m s'), sup('\u22121'), t_(') + (0.0154 g \u00d7 v)')], tag='Q16b5')
ink_line(p, 550.71, [t_('with v the downwards speed of the steam so')], tag='Q16b6')
ink_line(p, 578.89, [t_('v = '), fr([t_('0.0946 \u00d7 1.5')], [t_('0.0154')]), t_(' = 9.2 m s'), sup('\u22121'),
                     t_(' downwards.')], tag='Q16b7')
tail_write(p, 691.56, [t_('9.2 m s'), sup('\u22121')], tag='Q16b-tail')

# ---- p18 / Q17(a)(i): straight-line prediction + graph guides ----
p = 17
ink_line(p, 587.8, [t_('The stretched cord stores elastic energy E'), sub('el'), t_(' = '),
                    HALF, t_(' k \u0394x'), sup('2')], tag='Q17ai1')
ink_line(p, 615.98, [t_('(from \u0394E'), sub('el'), t_(' = '), HALF, t_(' F \u0394x with F = k \u0394x).  When the glider is released,')],
         tag='Q17ai2')
ink_line(p, 644.15, [t_('all of it is transferred to kinetic energy, E'), sub('el'), t_(' = E'),
                     sub('k'), t_(' so')], tag='Q17ai3')
ink_line(p, 672.33, [HALF, t_(' m v'), sup('2'), t_(' = '), HALF, t_(' k \u0394x'), sup('2')], tag='Q17ai4')
ink_line(p, 700.51, [t_('v = '), rt([fr([t_('k')], [t_('m')])]), t_(' \u00d7 \u0394x so v is proportional to \u0394x (k and m constant),')],
         tag='Q17ai5')
ink_line(p, 728.68, [t_('which is the straight line through the origin that conservation')],
         tag='Q17ai6')
ink_line(p, 756.86, [t_('of energy predicts.')], tag='Q17ai7')
# read-off guides on the printed graph: line runs (0.20, 1.8) to (0.50, 4.4)
X0, XPT, Y0, YPT = 225.0, 28.32, 450.8, 28.335   # x=0 pt, pt per 0.1 m; y=0 pt, pt per m s-1
def gx(xm): return X0 + xm / 0.1 * XPT
def gy(v): return Y0 - v * YPT
p1 = (gx(0.20), gy(1.8))
p2 = (gx(0.50), gy(4.4))
dash(doc[p], X0, p1[1], p1[0], p1[1])
dash(doc[p], p1[0], p1[1], p1[0], Y0)
dash(doc[p], X0, p2[1], p2[0], p2[1])
dash(doc[p], p2[0], p2[1], p2[0], Y0)
ink_at(p, 232, p1[1] - 3, [t_('1.8')], size=NOTE, tag='g18')
ink_at(p, 232, p2[1] - 3, [t_('4.4')], size=NOTE, tag='g44')

# ---- p19 / Q17(a)(ii) + (b): stiffness, curve ----
p = 18
ink_line(p, 136.85, [t_('From the guides on the graph, v = 1.8 m s'), sup('\u22121'), t_(' at \u0394x = 0.20 m and')],
         tag='Q17aii1')
ink_line(p, 165.02, [t_('v = 4.4 m s'), sup('\u22121'), t_(' at \u0394x = 0.50 m so the gradient is')],
         tag='Q17aii2')
ink_line(p, 193.2, [t_('gradient = '), fr([t_('4.4 \u2212 1.8')], [t_('0.50 \u2212 0.20')]), t_(' = 8.7 s'), sup('\u22121'), t_('.')],
         tag='Q17aii3')
ink_line(p, 221.37, [t_('From (a)(i), gradient = '), rt([fr([t_('k')], [t_('m')])])], tag='Q17aii4')
ink_line(p, 249.55, [t_('k = m \u00d7 gradient'), sup('2')], tag='Q17aii5')
ink_line(p, 277.73, [t_('k = 0.300 \u00d7 (8.7)'), sup('2'), t_(' = 22.7 N m'), sup('\u22121'),
                     t_(', in the expected range.')], tag='Q17aii6')
tail_write(p, 362.23, [t_('22.7 N m'), sup('\u22121')], tag='Q17aii-tail')
ink_line(p, 456.38, [t_('Beyond \u0394x \u2248 0.5 m the cord is stretched past its limit of')],
         tag='Q17b1')
ink_line(p, 484.56, [t_('proportionality so Hooke\u2019s law (F = k \u0394x) no longer applies.')], tag='Q17b2')
ink_line(p, 512.73, [t_('The extension is then no longer proportional to the force, which')],
         tag='Q17b3')
ink_line(p, 540.91, [t_('is why the graph curves.')], tag='Q17b4')

# ---- p20 / Q18(a) + (b)(i): Young modulus meaning, area ----
p = 19
ink_line(p, 174.81, [t_('The Young modulus of a material is the ratio of stress to strain')],
         tag='Q18a1')
ink_line(p, 202.99, [t_('(E = '), fr([t_('\u03c3')], [t_('\u03b5')]), t_(').')], tag='Q18a2')
note_line(p, 231.16, '(or stress per unit strain, with stress = F divided by A and strain = \u0394x divided by x)')
ink_line(p, 381.27, [t_('mean diameter = '), fr([t_('0.230 + 0.235 + 0.230 + 0.240')], [t_('4')]), t_(' = 0.234 mm')],
         tag='Q18bi1')
ink_line(p, 409.45, [t_('A = '), fr([t_('\u03c0 d'), sup('2')], [t_('4')])], tag='Q18bi2')
ink_line(p, 437.62, [t_('A = '),
                     fr([t_('\u03c0 \u00d7 (0.234 \u00d7 10'), sup('\u22123'), t_(' m)'), sup('2')],
                        [t_('4')]),
                     t_(' = 4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2')], tag='Q18bi3')
note_line(p, 465.8, '(the same area is 0.043 mm\u00b2)')
tail_write(p, 522.14, [t_('4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2')], tag='Q18bi-tail')

# ---- p21 / Q18(b)(ii) + (iii): E from gradient, shorter wire ----
p = 20
ink_line(p, 174.82, [t_('E = '), fr([t_('stress')], [t_('strain')])], tag='Q18bii1')
ink_line(p, 203.0, [t_('stress = '), fr([t_('F')], [t_('A')]), t_(' and strain = '), fr([t_('\u0394x')], [t_('x')]), t_(', and F = mg so')], tag='Q18bii2')
ink_line(p, 231.18, [t_('E = '), fr([t_('F x')], [t_('A \u0394x')])], tag='Q18bii3')
ink_line(p, 259.35, [t_('E = '), fr([t_('m')], [t_('\u0394x')]), t_(' \u00d7 g \u00d7 '), fr([t_('x')], [t_('A')]), t_(', where '), fr([t_('m')], [t_('\u0394x')]), t_(' is the graph gradient')],
         tag='Q18bii4')
ink_line(p, 287.53, [t_('E = 195 kg m'), sup('\u22121'), t_(' \u00d7 9.81 N kg'), sup('\u22121'),
                     t_(' \u00d7 '),
                     fr([t_('3.50 m')], [t_('4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2')])],
         tag='Q18bii5')
ink_line(p, 315.7, [t_('E = 1.56 \u00d7 10'), sup('11'), t_(' Pa \u2248 1.6 \u00d7 10'), sup('11'), t_(' Pa')],
         tag='Q18bii6')
note_line(p, 343.88, '(ecf from (b)(i) for the area)')
tail_write(p, 372.04, [t_('1.6 \u00d7 10'), sup('11'), t_(' Pa')], tag='Q18bii-tail')
ink_line(p, 494.19, [t_('With the 2.00 m wire the same mass gives a smaller extension')],
         tag='Q18biii1')
ink_line(p, 522.36, [t_('(\u0394x \u221d x) so the gradient '), fr([t_('m')], [t_('\u0394x')]), t_(' is greater for the shorter wire.')],
         tag='Q18biii2')
ink_line(p, 550.54, [t_('But E = gradient \u00d7 g \u00d7 '), fr([t_('x')], [t_('A')]), t_(' so the smaller x cancels the larger')],
         tag='Q18biii3')
ink_line(p, 578.71, [t_('gradient, and both students obtain the same Young modulus.')], tag='Q18biii4')

# ---- p22 / Q19(a): free-body force diagram on the printed dot ----
p = 21
DOT = (297.65, 382.35)          # printed dot centre (found from the PDF drawings)
arrow(doc[p], DOT[0], DOT[1], 290.8, 336.0)      # T up, slight left tilt
arrow(doc[p], DOT[0], DOT[1], 304.5, 336.0)      # U up, slight right tilt
arrow(doc[p], DOT[0], DOT[1], DOT[0], 431.0)     # W straight down
ink_at(p, 279, 333, [t_('T')], size=NOTE, tag='T')
ink_at(p, 311, 333, [t_('U')], size=NOTE, tag='U')
ink_at(p, 307, 443, [t_('W')], size=NOTE, tag='W')
note_at(p, 90, 456, '(the tension of the thread and the upthrust of the water act upwards, the weight '
                    'acts downwards, and all three arrows are drawn from the dot)')

# ---- p23 / Q19(b): balance readings ----
p = 22
ink_line(p, 122.68, [t_('As the sphere is lowered into the water, the water exerts an')],
         tag='Q19bi1')
ink_line(p, 150.68, [t_('upwards force on it, the upthrust.')], tag='Q19bi2')
ink_line(p, 178.69, [t_('By Newton\u2019s third law the sphere exerts an equal downwards force')],
         tag='Q19bi3')
ink_line(p, 206.69, [t_('on the water, and this extra downward force increases the reading')],
         tag='Q19bi4')
ink_line(p, 234.69, [t_('on the balance from 315 g to 465 g.')], tag='Q19bi5')
ink_line(p, 361.68, [t_('The balance reading rises by 465 \u2212 315 = 150 g, the mass of')],
         tag='Q19bii1')
ink_line(p, 389.68, [t_('water displaced (the upthrust pushes down on the water).')],
         tag='Q19bii2')
ink_line(p, 417.69, [t_('V = '), fr([t_('m')], [t_('\u03c1')])], tag='Q19bii3')
ink_line(p, 445.69, [t_('V = '),
                     fr([t_('0.150 kg')], [t_('1000 kg m'), sup('\u22123')]),
                     t_(' = 1.5 \u00d7 10'), sup('\u22124'), t_(' m'), sup('3')], tag='Q19bii4')
ink_line(p, 473.69, [t_('m = \u03c1V')], tag='Q19bii5')
ink_line(p, 501.69, [t_('m = 2000 \u00d7 1.5 \u00d7 10'), sup('\u22124'), t_(' = 0.30 kg.')], tag='Q19bii6')
tail_write(p, 529.68, [t_('0.30 kg')], tag='Q19bii-tail')
ink_line(p, 628.68, [t_('The oil is less dense than water so the upthrust is smaller.')],
         tag='Q19biii1')
ink_line(p, 656.68, [t_('By Newton\u2019s third law the downward force of the sphere on the oil')],
         tag='Q19biii2')
ink_line(p, 684.69, [t_('is smaller too so the final reading on the balance increases by')],
         tag='Q19biii3')
ink_line(p, 712.69, [t_('less than it did with water.')], tag='Q19biii4')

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
_non6 = ' '.join(sp['text'] for pno, sps in _ink_text.items() if pno != 12
                 for sp in sps)
_q14 = ' '.join(sp['text'] for sp in _ink_text.get(12, []))
assert ', so' not in _non6, 'comma before so outside Q14'
for _ch in ('\u00f7', '\u00bd'):
    assert _ch not in _non6 and _ch not in _q14, 'inline division glyph %r in ink' % _ch
_frac_spans = sum(1 for sps in _ink_text.values() for sp in sps
                  if abs(sp['size'] - FRAC_SIZE) < 0.05)
print('comma audit: non-Q14 commas %d, comma-so 0; Q14 commas %d'
      % (_non6.count(','), _q14.count(',')))
print('fraction audit: %d fraction-size ink spans' % _frac_spans)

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
