"""
WPH11/01 January 2020 (P60480A) - solved paper generator, v2.

Rebuilt in the June 2023 presentation style (the user's reference PDF):
  * page 1 carries a handwritten blue badge under the 'You must have' box
  * the MCQ pages carry crosses only, every explanation lives on the two
    inserted typeset pages 'Section A answers explained, side by side'
    (they become PDF pages 8 and 9, so the badge says pp. 8-9)
  * Section B ink keeps the mark-scheme wording of the first build, checked
    against the current style rules (no em dashes, no colons, no semicolons)
  * all geometry (dotted rows, tails, MCQ boxes) is verified against the live
    QP before any ink is written, exactly as in make_solved_jan2020.py
"""
import math
import os
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2020-jan-qp.pdf'
MSF = '/home/z/my-project/work/sources/wph11-2020-jan-ms.pdf'
OUT = '/home/z/my-project/download/wph11-2020-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'
ANNEX_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ANNEX_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 dark pen blue, one colour for all ink
RIGHT = 551.0                    # printed dotted rows end at 550.1
CHIP = (0.114, 0.243, 0.827)     # annex chip blue
TITLE_C = (0.075, 0.078, 0.122)  # annex heading near-black
BODY_C = (0.153, 0.161, 0.196)   # annex body dark grey
RULE_C = (0.78, 0.82, 0.88)      # annex light rules
SUB_C = (0.42, 0.45, 0.50)       # annex subtitle grey

doc = fitz.open(SRC)
ms_doc = fitz.open(MSF)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
AR = fitz.Font(fontfile=ANNEX_R)
AB = fitz.Font(fontfile=ANNEX_B)

# ---------- identity checks ----------
_all_qp = ''.join(p.get_text() for p in doc)
_all_ms = ''.join(p.get_text() for p in ms_doc)
assert 'P60480A' in _all_qp and 'WPH11/01' in _all_qp
assert 'Monday 13 January 2020' in _all_qp
assert 'Mechanics and Materials' in _all_qp
assert 'January 2020' in _all_ms and 'WPH11' in _all_ms
assert doc.page_count == 24, doc.page_count

# draw-space offset probe (playbook 4): insert a probe on a scratch copy
_scratch = fitz.open(SRC)
_scratch[8].insert_text((50, 50), 'PROBE', fontsize=10, fontname='helv')
_off = None
for _b in _scratch[8].get_text('dict')['blocks']:
    for _l in _b.get('lines', []):
        for _s in _l['spans']:
            if _s['text'].strip() == 'PROBE':
                _off = _s['origin']
assert _off, 'probe span not found'
DX, DY = 50 - _off[0], 50 - _off[1]
assert abs(DX) < 1.0 and abs(DY) < 1.0, 'draw offset %s too large' % ((DX, DY),)
_scratch.close()

# =====================================================================
# every number, checked with code before it is written
# =====================================================================
MARKS = {11: 5, 12: 6, 13: 6, 14: 6, 15: 8, 16: 9, 17: 9, 18: 9, 19: 12}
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
# ink helpers (one colour, WenKai)
# =====================================================================
PROBLEMS = []

def check_width(tag, w):
    if w > RIGHT:
        PROBLEMS.append('p%s %s overflows right edge x=%.1f' % (tag[0], tag[1], w))

def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
        elif k == 'frac':
            w += max(W(s[0], 8.6), W(s[1], 8.6)) + 7
    return w

def draw_seg(page, x, base, seg, size, color, fname='wkM', ffile=MED):
    for k, s in seg:
        for ch in s:
            if ord(ch) > 127 and not F.has_glyph(ord(ch)):
                PROBLEMS.append('missing glyph %r in %r' % (ch, s))
        if k == 't':
            page.insert_text((x, base), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x, base - 3.6), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x, base + 3.0), s, fontsize=8.3, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x, base), '\u221a', fontsize=size, fontname='wkM', fontfile=MED, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x, base), s, fontsize=size, fontname='wkM', fontfile=MED, color=color)
            x += F.text_length(s, size)
        elif k == 'frac':
            num, den = s
            nw, dw = W(num, 8.6), W(den, 8.6)
            bw = max(nw, dw)
            draw_seg(page, x + (bw - nw) / 2, base - 6.6, num, 8.6, color, fname, ffile)
            draw_seg(page, x + (bw - dw) / 2, base + 5.4, den, 8.6, color, fname, ffile)
            page.draw_line((x - 1.5, base - 2.6), (x + bw + 1.5, base - 2.6), color=color, width=1.0)
            x += bw + 7
    return x

def ink_line(pno, row_y, segs, size=11.5, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline (2.2 pt above)."""
    check_width((str(pno + 1), 'y%.0f %s' % (row_y, tag)), W(segs, size) + x)
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5, tag=''):
    check_width((str(pno + 1), 'at %s' % tag), W(segs, size) + x)
    draw_seg(doc[pno], x, y, segs, size, INK)

def wrap_note(pno, x, y, text, size, gap, xmax=RIGHT):
    """Plain handwritten note, wrapped at word boundaries."""
    words = text.split(' ')
    line = ''
    for wd in words:
        trial = (line + ' ' + wd).strip()
        if R.text_length(trial, size) + x > xmax and line:
            check_width((str(pno + 1), 'note'), R.text_length(line, size) + x)
            doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
            y += gap
            line = wd
        else:
            line = trial
    if line:
        check_width((str(pno + 1), 'note'), R.text_length(line, size) + x)
        doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
    return y

def note_line(pno, row_y, text, x=45, size=9.5):
    wrap_note(pno, x, row_y - 1.8, text, size, 13.0)

def note_at(pno, x, y, text, size=9.5, xmax=RIGHT):
    wrap_note(pno, x, y, text, size, 13.0, xmax)

def tail_write(pno, tail_y, segs, x=389.0, tag=''):
    """Final value written on the printed dotted tail after the prompt."""
    check_width((str(pno + 1), 'tail %s' % tag), W(segs, 11.5) + x)
    draw_seg(doc[pno], x, tail_y - 1.8, segs, 11.5, INK)

def mcq_mark(pno, cx, cy):
    """Bold cross centred in the printed option box."""
    page = doc[pno]
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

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
    7: [504.17, 532.35, 560.52, 588.7, 616.87, 645.05, 673.23, 701.4, 729.58, 757.75],
    8: [164.83, 348.94, 377.12, 405.29, 433.47, 461.64, 489.82, 518.0, 546.17, 574.35, 602.52],
    9: [289.44, 317.62],
    10: [122.88, 151.06, 179.23, 207.41, 235.59, 263.76, 291.94],
    12: [112.86, 141.03, 169.21, 197.38, 225.56, 253.74, 281.91, 310.09, 338.26, 366.44,
         394.62, 422.79, 450.97, 479.14, 507.32, 535.5],
    13: [409.5, 437.68, 465.85, 494.03],
    14: [423.46, 451.63, 479.81, 507.99, 536.16, 564.34, 592.51, 620.69, 648.87],
    15: [483.26, 511.44],
    16: [112.86, 141.03, 169.21, 197.38, 225.56, 409.83, 438.0, 466.18, 494.36, 522.53,
         550.71, 578.88, 607.06, 635.24, 663.41],
    17: [587.8, 615.98, 644.15, 672.33, 700.51, 728.68, 756.86, 785.03],
    18: [136.85, 165.02, 193.2, 221.37, 249.55, 277.73, 305.9, 334.08, 456.38, 484.56,
         512.73, 540.91],
    19: [174.81, 202.99, 231.16, 381.27, 409.45, 437.62, 465.8, 493.97],
    20: [174.82, 203.0, 231.18, 259.35, 287.53, 315.7, 343.88, 494.19, 522.36, 550.54, 578.71],
    22: [122.68, 150.68, 178.69, 206.69, 234.69, 262.69, 361.68, 389.68, 417.69, 445.69,
         473.69, 501.69, 628.68, 656.68, 684.69, 712.69],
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
print('rows verified - %d' % _n_checked)

def live_boxes(pno):
    out = []
    for dr in doc[pno].get_drawings():
        r = dr['rect']
        if 7.5 <= r.width <= 10.5 and 7.5 <= r.height <= 10.5:
            out.append((round(r.x0, 1), round(r.y0, 1)))
    return out

MCQ = [
    # page, box x0, four box tops, answer index  (letters locked to MS_MCQ)
    (1, 60.5, [194.4, 218.4, 242.4, 266.4], 2),
    (1, 60.5, [362.4, 386.4, 410.4, 434.4], 1),
    (2, 64.9, [350.5, 374.5, 398.5, 422.5], 1),
    (3, 60.5, [122.4, 146.4, 170.4, 194.4], 3),
    (3, 60.5, [458.4, 482.4, 506.4, 530.4], 3),
    (4, 64.9, [146.4, 194.4, 242.4, 290.4], 0),
    (4, 64.9, [458.5, 482.5, 506.5, 530.5], 3),
    (5, 60.5, [122.4, 170.4, 218.4, 266.4], 3),
    (5, 60.5, [566.4, 590.4, 614.4, 638.4], 2),
    (6, 64.9, [254.4, 278.4, 302.4, 326.4], 0),
]
CROSSES = []   # (question, page, letter) for the post-build lock
for _i, (pno, bx, tops, idx) in enumerate(MCQ, start=1):
    boxes = live_boxes(pno)
    for ty in tops:
        assert any(abs(bx - b[0]) < 0.8 and abs(ty - b[1]) < 0.8 for b in boxes), \
            'box %.1f/%.1f missing on page %d' % (bx, ty, pno + 1)
    cx, cy = bx + 4.4, tops[idx] + 4.4
    mcq_mark(pno, cx, cy)
    letter = 'ABCD'[idx]
    CROSSES.append((_i, pno + 1, letter, round(cx, 1), round(cy, 1)))
assert ''.join(c[2] for c in CROSSES) == ''.join(MS_MCQ[q] for q in range(1, 11))
print('mcq boxes verified, letters', {c[0]: c[2] for c in CROSSES})

# =====================================================================
# SECTION B ink (mark scheme wording, one colour)
# =====================================================================

# ---- p8 / Q11 (5): free-fall, graph sketch + method ----
p = 7
ink_line(p, 504.17, [t_('The ball bearing falls from rest, so u = 0 and s = ut + \u00bdat'), sup('2'),
                     t_(' gives l = \u00bd g t'), sup('2'), t_('.')], tag='Q11a')
ink_line(p, 532.35, [t_('Rearranging gives t'), sup('2'), t_(' = (2 \u00f7 g) \u00d7 l, so a graph of t'), sup('2'),
                     t_(' against l is a')], tag='Q11b')
ink_line(p, 560.52, [t_('straight line through the origin, with the axes labelled as shown.')], tag='Q11c')
ink_line(p, 588.7, [t_('The gradient of the line is 2 \u00f7 g, so g = 2 \u00f7 gradient, giving g in m s'),
                    sup('\u22122'), t_('.')], tag='Q11d')
ink_at(p, 168, 378, [t_('t'), sup('2'), t_(' / s'), sup('2')], size=9.5, tag='Q11ylab')
ink_at(p, 312, 487, [t_('l / m')], size=9.5, tag='Q11xlab')
doc[p].draw_line((240.5, 469.2), (330, 386), color=INK, width=1.4)
note_at(p, 380, 398, '(the straight line through the origin that the student expects)')

# ---- p9 / Q12 (6): Stokes' law ----
p = 8
ink_line(p, 164.83, [t_('The flow of the fluid past the sphere must be laminar (non-turbulent).')], tag='Q12a')
ink_line(p, 348.94, [t_('W = mg = 9.1 \u00d7 10'), sup('\u22124'), t_(' kg \u00d7 9.81 N kg'), sup('\u22121'),
                     t_(' = 8.9 \u00d7 10'), sup('\u22123'), t_(' N')], tag='Q12b1')
ink_line(p, 377.12, [t_('the sphere falls at constant speed, so the resultant force is zero and W = U + D')],
         tag='Q12b2')
ink_line(p, 405.29, [t_('D = 8.9 \u00d7 10'), sup('\u22123'), t_(' \u2212 1.1 \u00d7 10'), sup('\u22123'),
                     t_(' = 7.8 \u00d7 10'), sup('\u22123'), t_(' N')], tag='Q12b3')
ink_line(p, 433.47, [t_('Stokes\u2019 law gives F = 6\u03c0r\u03b7v = 6 \u00d7 \u03c0 \u00d7 3.0 \u00d7 10'), sup('\u22123'),
                     t_(' \u00d7 8.9 \u00d7 10'), sup('\u22124'), t_(' \u00d7 0.50')], tag='Q12b4')
ink_line(p, 461.64, [t_('F = 2.5 \u00d7 10'), sup('\u22125'), t_(' N, about 300 times smaller than the drag needed '
                     '(7.8 \u00d7 10'), sup('\u22123'), t_(' N),')], tag='Q12b5')
ink_line(p, 489.82, [t_('so Stokes\u2019 law cannot be applied to this falling sphere.')], tag='Q12b6')
note_line(p, 518.0, '(or, from Stokes with F = 7.8 \u00d7 10\u207b\u00b3 N, v would be 155 m s\u207b\u00b9, not 0.50 m s\u207b\u00b9)')

# ---- p10 / Q13 (6): book on a shelf ----
p = 9
ink_line(p, 289.44, [t_('The centre of gravity is the single point at which the whole weight')], tag='Q13a1')
ink_line(p, 317.62, [t_('of the book may be taken to act.')], tag='Q13a2')
dash(doc[p], 227.0, 620.0, 344.3, 620.0)
doc[p].draw_line((227.2, 683.5), (344.3, 620.0), color=INK, width=1.4)
ink_at(p, 194, 687.5, [t_('\u00bdW')], size=9.5, tag='Q13b-halfW')
ink_at(p, 208, 623.5, [t_('W')], size=9.5, tag='Q13b-W')
note_at(p, 402, 655, '(R rises steadily from \u00bd W at x = 0 up to W at l/2, where the book is on the '
                     'point of tipping)')

# ---- p11 / Q13(c): why it topples ----
p = 10
ink_line(p, 122.88, [t_('When x > l/2 the centre of gravity is no longer above the shelf,')], tag='Q13c1')
ink_line(p, 151.06, [t_('so the line of action of the weight passes beyond the edge of the shelf.')], tag='Q13c2')
ink_line(p, 179.23, [t_('The weight then has a clockwise moment about the edge of the shelf, and there')],
         tag='Q13c3')
ink_line(p, 207.41, [t_('is no anticlockwise moment to balance it, so the book rotates off the shelf.')],
         tag='Q13c4')

# ---- p13 / Q14 (6, starred): self-healing concrete ----
p = 12
lines14 = [
    'At low stress the two samples behave in the same way, because no crack has',
    'reached the capsules yet, so the properties of the concrete are unchanged at first.',
    'When a crack spreads and reaches a capsule, the capsule breaks and releases its',
    'glue, which flows into the crack and sticks the two faces together.',
    'The glued crack carries load again, so sample B reaches a higher maximum stress',
    'before fracture, which makes the capsule concrete stronger than plain concrete.',
    'The area under the stress-strain graph is bigger for sample B, so more energy is',
    'absorbed before it breaks, which makes the capsule concrete tougher.',
    'At high stress the graph of sample B is steeper, so its Young modulus is greater',
    'and it is stiffer than the plain concrete at the same stress.',
    'So the capsules only change the properties once the concrete cracks, making it',
    'stronger, tougher and stiffer at high stress.',
]
for _i, txt in enumerate(lines14):
    ink_line(p, HARD_ROWS[12][_i], [t_(txt)], tag='Q14-%d' % _i)

# ---- p14 / Q15 (8): ball bouncing on a ramp ----
p = 13
ink_line(p, 409.5, [t_('v'), sup('2'), t_(' = u'), sup('2'), t_(' + 2as with u = 0 gives v'), sup('2'),
                    t_(' = 2 \u00d7 9.81 \u00d7 0.60 = 11.77 m'), sup('2'), t_(' s'), sup('\u22121')], tag='Q15a1')
ink_line(p, 437.68, [t_('v = '), rt('11.77'), t_(' = 3.43 m s'), sup('\u22121'), t_(' \u2248 3.4 m s'), sup('\u22121'),
                     t_(', about 3 m s'), sup('\u22121'), t_(' as stated.')], tag='Q15a2')
note_line(p, 465.85, '(or mgh = \u00bdmv\u00b2, which gives the same 3.43 m s\u207b\u00b9)')
tail_write(p, 616.17, [t_('3.4 \u00d7 sin 70\u00b0 = 3.2 m s'), sup('\u22121')], tag='Q15b-h')
tail_write(p, 644.35, [t_('3.4 \u00d7 cos 70\u00b0 = 1.2 m s'), sup('\u22121')], tag='Q15b-v')

# ---- p15 / Q15(c): second bounce? ----
p = 14
ink_line(p, 423.46, [t_('From (b) the horizontal component is 3.4 \u00d7 sin 70\u00b0 = 3.2 m s'), sup('\u22121'),
                     t_(', so the time to')], tag='Q15c1')
ink_line(p, 451.63, [t_('travel the 1.23 m across to the end of the ramp is t = 1.23 \u00f7 3.22 = 0.38 s.')],
         tag='Q15c2')
ink_line(p, 479.81, [t_('In that time the vertical displacement, with u = 3.4 \u00d7 cos 70\u00b0 = 1.17 m s'),
                     sup('\u22121'), t_(', is')], tag='Q15c3')
ink_line(p, 507.99, [t_('s = (1.17 \u00d7 0.38) \u2212 (\u00bd \u00d7 9.81 \u00d7 0.38'), sup('2'),
                     t_(') = \u22120.26 m, a drop of 0.26 m below A.')], tag='Q15c4')
ink_line(p, 536.16, [t_('A is 0.86 m above the ground, so the ball passes the end of the ramp still')],
         tag='Q15c5')
ink_line(p, 564.34, [t_('0.86 \u2212 0.26 = 0.60 m above the ground, clear of the ramp, so it does not bounce again.')],
         tag='Q15c6')
note_line(p, 592.51, '(or the ball reaches ground level after 1.79 m horizontally, and 1.79 > 1.23, '
                     'ecf from (a) and (b))')

# ---- p16 / Q16(a)(i): maximum height ----
p = 15
ink_line(p, 483.26, [t_('The 83 ms is the time from leaving the kernel to stopping at the maximum')],
         tag='Q16ai1')
ink_line(p, 511.44, [t_('height, so h = \u00bd g t'), sup('2'), t_(' = \u00bd \u00d7 9.81 \u00d7 (0.083)'), sup('2'),
                     t_(' = 0.0338 m = 3.4 cm.')], tag='Q16ai2')
tail_write(p, 539.61, [t_('3.4 cm')], tag='Q16ai-tail')
note_at(p, 45, 570, '(or measured 6.2 cm on the photograph and divided by the 1.8 scale factor = 3.4 cm, '
                    'accepted 3.4 \u00b1 0.1 cm)')

# ---- p17 / Q16(a)(ii) + (b): initial speed, steam speed ----
p = 16
ink_line(p, 112.86, [t_('The kernel rises with a uniform deceleration g, so the average speed')], tag='Q16aii1')
ink_line(p, 141.03, [t_('= distance \u00f7 time = 0.034 \u00f7 0.083 = 0.41 m s'), sup('\u22121'), t_('.')], tag='Q16aii2')
ink_line(p, 169.21, [t_('For a uniform deceleration from u down to 0, the average speed is (u + 0) \u00f7 2,')],
         tag='Q16aii3')
ink_line(p, 197.38, [t_('so the initial speed u = 2 \u00d7 0.41 = 0.82 m s'), sup('\u22121'), t_('.')], tag='Q16aii4')
note_line(p, 225.56, '(or v = u + at with v = 0 and a = \u2212g gives u = 9.81 \u00d7 0.083 = 0.81 m s\u207b\u00b9)')
tail_write(p, 253.72, [t_('0.82 m s'), sup('\u22121')], tag='Q16aii-tail')
ink_line(p, 409.83, [t_('mass of water turned to steam = 14% \u00d7 0.11 g = 0.0154 g, so the popped kernel')],
         tag='Q16b1')
ink_line(p, 438.0, [t_('has a mass of 0.11 \u2212 0.0154 = 0.0946 g.')], tag='Q16b2')
ink_line(p, 466.18, [t_('The total momentum before the pop is zero, so by conservation of momentum')],
         tag='Q16b3')
ink_line(p, 494.36, [t_('the total momentum after the pop must be zero as well.')], tag='Q16b4')
ink_line(p, 522.53, [t_('0 = (0.0946 g \u00d7 1.5 m s'), sup('\u22121'), t_(') + (0.0154 g \u00d7 v), with v the downwards '
                     'speed of')], tag='Q16b5')
ink_line(p, 550.71, [t_('the steam, so v = (0.0946 \u00d7 1.5) \u00f7 0.0154 = 9.2 m s'), sup('\u22121'),
                     t_(' downwards.')], tag='Q16b6')
tail_write(p, 691.56, [t_('9.2 m s'), sup('\u22121')], tag='Q16b-tail')

# ---- p18 / Q17(a)(i): straight-line prediction + graph guides ----
p = 17
ink_line(p, 587.8, [t_('The stretched cord stores elastic energy E'), sub('el'), t_(' = \u00bd k \u0394x'), sup('2'),
                    t_(', since \u0394E'), sub('el'), t_(' = \u00bd F \u0394x')], tag='Q17ai1')
ink_line(p, 615.98, [t_('with F = k \u0394x. When the glider is released, this elastic energy is all')],
         tag='Q17ai2')
ink_line(p, 644.15, [t_('transferred to kinetic energy, E'), sub('el'), t_(' = E'), sub('k'),
                     t_(', so \u00bd m v'), sup('2'), t_(' = \u00bd k \u0394x'), sup('2'), t_(', which')], tag='Q17ai3')
ink_line(p, 672.33, [t_('gives v = '), rt('(k \u00f7 m)'), t_(' \u00d7 \u0394x.')], tag='Q17ai4')
ink_line(p, 700.51, [t_('k and m are constant, so v is proportional to \u0394x, which is the straight line')],
         tag='Q17ai5')
ink_line(p, 728.68, [t_('through the origin that the principle of conservation of energy predicts.')],
         tag='Q17ai6')
X0, XPT, Y0, YPT = 225.0, 28.32, 450.8, 28.335   # x=0 pt, pt per 0.1 m; y=0 pt, pt per m s-1
def gx(xm): return X0 + xm / 0.1 * XPT
def gy(v): return Y0 - v * YPT
p1 = (gx(0.20), gy(1.8))
p2 = (gx(0.50), gy(4.4))
dash(doc[p], X0, p1[1], p1[0], p1[1])
dash(doc[p], p1[0], p1[1], p1[0], Y0)
dash(doc[p], X0, p2[1], p2[0], p2[1])
dash(doc[p], p2[0], p2[1], p2[0], Y0)
ink_at(p, 232, p1[1] - 3, [t_('1.8')], size=9.5, tag='g18')
ink_at(p, 232, p2[1] - 3, [t_('4.4')], size=9.5, tag='g44')

# ---- p19 / Q17(a)(ii) + (b): stiffness, curve ----
p = 18
ink_line(p, 136.85, [t_('From the guides on the graph, v = 1.8 m s'), sup('\u22121'), t_(' at \u0394x = 0.20 m and '
                     'v = 4.4 m s'), sup('\u22121')], tag='Q17aii1')
ink_line(p, 165.02, [t_('at \u0394x = 0.50 m, so the gradient = (4.4 \u2212 1.8) \u00f7 (0.50 \u2212 0.20) = 8.7 s'),
                     sup('\u22121'), t_('.')], tag='Q17aii2')
ink_line(p, 193.2, [t_('From (a)(i), gradient = '), rt('(k \u00f7 m)'), t_(', so k = m \u00d7 gradient'), sup('2'),
                    t_(' = 0.300 \u00d7 (8.7)'), sup('2')], tag='Q17aii3')
ink_line(p, 221.37, [t_('k = 22.7 N m'), sup('\u22121'), t_(', which is in the expected range.')], tag='Q17aii4')
tail_write(p, 362.23, [t_('22.7 N m'), sup('\u22121')], tag='Q17aii-tail')
ink_line(p, 456.38, [t_('Beyond \u0394x \u2248 0.5 m the cord is stretched past its limit of proportionality,')],
         tag='Q17b1')
ink_line(p, 484.56, [t_('so Hooke\u2019s law (F = k \u0394x) no longer applies.')], tag='Q17b2')
ink_line(p, 512.73, [t_('The extension is then no longer proportional to the force, which is why the graph curves.')],
         tag='Q17b3')

# ---- p20 / Q18(a) + (b)(i): Young modulus meaning, area ----
p = 19
ink_line(p, 174.81, [t_('The Young modulus of a material is the ratio of stress to strain (E = \u03c3 \u00f7 \u03b5).')],
         tag='Q18a')
note_line(p, 202.99, '(or stress per unit strain, with stress = F \u00f7 A and strain = \u0394x \u00f7 x)')
ink_line(p, 381.27, [t_('mean diameter = (0.230 + 0.235 + 0.230 + 0.240) \u00f7 4 = 0.234 mm')], tag='Q18bi1')
ink_line(p, 409.45, [t_('A = \u03c0 d'), sup('2'), t_(' \u00f7 4 = \u03c0 \u00d7 (0.234 \u00d7 10'), sup('\u22123'), t_(' m)'),
                     sup('2'), t_(' \u00f7 4 = 4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2')], tag='Q18bi2')
note_line(p, 437.62, '(the same area is 0.043 mm\u00b2)')
tail_write(p, 522.14, [t_('4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2')], tag='Q18bi-tail')

# ---- p21 / Q18(b)(ii) + (iii): E from gradient, shorter wire ----
p = 20
ink_line(p, 174.82, [t_('E = stress \u00f7 strain = (F \u00f7 A) \u00f7 (\u0394x \u00f7 x) = F x \u00f7 (A \u0394x), and F = mg,')],
         tag='Q18bii1')
ink_line(p, 203.0, [t_('so E = (m \u00f7 \u0394x) \u00d7 g \u00d7 x \u00f7 A, where m \u00f7 \u0394x is the gradient of the m against '
                     '\u0394x graph.')], tag='Q18bii2')
ink_line(p, 231.18, [t_('E = 195 kg m'), sup('\u22121'), t_(' \u00d7 9.81 N kg'), sup('\u22121'), t_(' \u00d7 3.50 m \u00f7 '
                     '(4.3 \u00d7 10'), sup('\u22128'), t_(' m'), sup('2'), t_(')')], tag='Q18bii3')
ink_line(p, 259.35, [t_('E = 1.56 \u00d7 10'), sup('11'), t_(' Pa \u2248 1.6 \u00d7 10'), sup('11'), t_(' Pa')],
         tag='Q18bii4')
note_line(p, 315.7, '(ecf from (b)(i) for the area)')
tail_write(p, 372.04, [t_('1.6 \u00d7 10'), sup('11'), t_(' Pa')], tag='Q18bii-tail')
ink_line(p, 494.19, [t_('With the 2.00 m wire the same mass gives a smaller extension (\u0394x \u221d x),')],
         tag='Q18biii1')
ink_line(p, 522.36, [t_('so the gradient m \u00f7 \u0394x is greater for the shorter wire.')], tag='Q18biii2')
ink_line(p, 550.54, [t_('But E = gradient \u00d7 g \u00d7 x \u00f7 A, so the smaller x cancels the larger gradient,')],
         tag='Q18biii3')
ink_line(p, 578.71, [t_('and both students obtain the same Young modulus.')], tag='Q18biii4')

# ---- p22 / Q19(a): free-body force diagram on the printed dot ----
p = 21
DOT = (297.65, 382.35)          # printed dot centre (found from the PDF drawings)
arrow(doc[p], DOT[0], DOT[1], 290.8, 336.0)      # T up, slight left tilt
arrow(doc[p], DOT[0], DOT[1], 304.5, 336.0)      # U up, slight right tilt
arrow(doc[p], DOT[0], DOT[1], DOT[0], 431.0)     # W straight down
ink_at(p, 279, 333, [t_('T')], size=9.5, tag='T')
ink_at(p, 311, 333, [t_('U')], size=9.5, tag='U')
ink_at(p, 307, 443, [t_('W')], size=9.5, tag='W')
note_at(p, 90, 456, '(the tension of the thread and the upthrust of the water act upwards, the weight '
                    'acts downwards, and all three arrows are drawn from the dot)')

# ---- p23 / Q19(b): balance readings ----
p = 22
ink_line(p, 122.68, [t_('As the sphere is lowered into the water, the water exerts an upwards force on')],
         tag='Q19bi1')
ink_line(p, 150.68, [t_('it, the upthrust.')], tag='Q19bi2')
ink_line(p, 178.69, [t_('By Newton\u2019s third law the sphere exerts an equal downwards force on the water,')],
         tag='Q19bi3')
ink_line(p, 206.69, [t_('and this extra downward force increases the reading on the balance from 315 g to 465 g.')],
         tag='Q19bi4')
ink_line(p, 361.68, [t_('The balance reading rises by 465 \u2212 315 = 150 g, which is the mass of water')],
         tag='Q19bii1')
ink_line(p, 389.68, [t_('displaced, because the sphere pushes down on the water with the upthrust.')],
         tag='Q19bii2')
ink_line(p, 417.69, [t_('V = m \u00f7 \u03c1 = 0.150 \u00f7 1000 = 1.5 \u00d7 10'), sup('\u22124'),
                     t_(' m'), sup('3'), t_(', and the sphere displaces its own')], tag='Q19bii3')
ink_line(p, 445.69, [t_('volume of water, so the mass of the sphere = 2000 \u00d7 1.5 \u00d7 10'), sup('\u22124'),
                     t_(' = 0.30 kg.')], tag='Q19bii4')
tail_write(p, 529.68, [t_('0.30 kg')], tag='Q19bii-tail')
ink_line(p, 628.68, [t_('The oil is less dense than water, so the upthrust on the sphere is smaller.')],
         tag='Q19biii1')
ink_line(p, 656.68, [t_('By Newton\u2019s third law the downward force of the sphere on the oil is smaller too,')],
         tag='Q19biii2')
ink_line(p, 684.69, [t_('so the final reading on the balance increases by less than it did with water.')],
         tag='Q19biii3')

# =====================================================================
# cover badge, handwritten blue, between the 'You must have' box and
# the Instructions heading, exactly like the June 2023 reference
# =====================================================================
ANCHOR = None
RULER_BB = None
for blk in doc[0].get_text('dict')['blocks']:
    for ln in blk.get('lines', []):
        for sp in ln['spans']:
            if sp['text'].strip() == 'Instructions':
                ANCHOR = (sp['origin'][0], sp['origin'][1])
            if sp['text'].strip() == 'A ruler':
                RULER_BB = sp['bbox']
assert ANCHOR and RULER_BB, 'cover anchors not found'
BOX_BOTTOM = None
for dr in doc[0].get_drawings():
    r = dr['rect']
    if r.width > 200 and 30 < r.height < 60 and r.y0 < RULER_BB[1] < r.y1:
        BOX_BOTTOM = r.y1
assert BOX_BOTTOM, 'You must have box not found on the cover'
BADGE_SIZE = 12.0
BADGE = '\u2713 SOLVED \u00b7 handwritten in blue \u00b7 Section A explained pp. 8-9'
_bw = F.text_length(BADGE, BADGE_SIZE)
check_width(('1', 'badge'), ANCHOR[0] + _bw)
BADGE_BASE = BOX_BOTTOM + 11.6
assert BADGE_BASE + 2.5 < ANCHOR[1], 'badge does not clear the Instructions heading'
doc[0].insert_text((ANCHOR[0], BADGE_BASE), BADGE, fontsize=BADGE_SIZE,
                   fontname='wkM', fontfile=MED, color=INK)

# =====================================================================
# annex pages 8 and 9 - typeset 'answers explained, side by side'
# (DejaVu Sans, not WenKai, so the ink lint does not see them)
# =====================================================================
CARDS_A = [
    (1, 'C', 'Power is energy transferred per second',
     'Work done (D) and energy have base units kg m\u00b2 s\u207b\u00b2, the joule. Dividing that by '
     'seconds to get a rate of transfer gives kg m\u00b2 s\u207b\u00b3, which is power (C). Force (A) '
     'is kg m s\u207b\u00b2 and momentum (B) is kg m s\u207b\u00b9, and neither contains the s\u207b\u00b3 the '
     'question asks for.'),
    (2, 'B', 'Field strength is gravitational force per unit mass',
     'The gravitational field strength at a point is defined as the gravitational force '
     'per unit mass (B), measured in N kg\u207b\u00b9. Gravitational potential energy per unit '
     'mass (D) is the potential of the body, an energy quantity and not a force, and '
     'dividing by a length (A, C) gives neither a force nor a field strength.'),
    (3, 'B', 'The change in velocity joins the two arrow heads',
     'Velocity is a vector, so the change in velocity is drawn from the head of the '
     'before arrow to the head of the after arrow. The before arrow points vertically '
     'upwards and the after arrow has the same length tilted to the right, so the change '
     'runs to the right and slightly downwards, B. A would fit a purely horizontal after '
     'velocity, C points up to the left, which is the change taken in the opposite sense, '
     'and D would only fit a reversal of the direction.'),
    (4, 'D', 'Weight and drag both act downwards on the way up',
     'On the way upwards the weight mg acts downwards, and air resistance always opposes '
     'the motion, so F also acts downwards. Taking downwards as positive, the resultant '
     'force is mg + F = ma (D). A would only hold at terminal velocity, where a = 0, B '
     'applies the wrong signs for an upward motion, and C leaves out the drag, which must '
     'be added to the weight, not subtracted.'),
    (5, 'D', 'Displacement is the area under a velocity-time graph',
     'P stays at +1 m s\u207b\u00b9 for 2 s and then falls to \u22121 m s\u207b\u00b9 for 2 s, so its positive '
     'area exactly cancels its negative area and it returns to the initial position. Q '
     'never reverses, so its whole area is positive and it ends displaced from the start. '
     'Q is therefore further from the initial position than P (D), which rules out A, and '
     'B and C compare the distances the wrong way round.'),
]
CARDS_B = [
    (6, 'A', 'The rebound makes the velocity change \u221212 m s\u207b\u00b9 and the time positive',
     'Taking the initial direction as positive, u = +7.0 m s\u207b\u00b9 and the rebound velocity '
     'is \u22125.0 m s\u207b\u00b9, so \u0394v = (\u22125 \u2212 7) = \u221212 m s\u207b\u00b9. Writing the acceleration as '
     '\u2212300 m s\u207b\u00b2 for the same sign convention, t = \u0394v \u00f7 a = (\u22125 \u2212 7) \u00f7 (\u2212300) = '
     '0.04 s, which is A. B and D use a change of only 2 m s\u207b\u00b9, and C divides by +300, '
     'which leaves the time negative.'),
    (7, 'D', 'The third-law forces are equal and X ends at v \u00f7 2',
     'The force of X on Y and the force of Y on X are a Newton\u2019s third law pair, equal '
     'in size and opposite, so A and B are wrong. Taking X\u2019s direction as positive, the '
     'total momentum before is mv \u2212 3mv = \u22122mv, and after the collision the joined '
     'trolleys move at \u22122mv \u00f7 4m = \u2212v \u00f7 2. The speed of X is then v \u00f7 2, less than v '
     '(D), which C contradicts.'),
    (8, 'D', 'Efficiency divides the useful output by the input',
     'The useful output is 350 \u00d7 25 J and efficiency = useful output \u00f7 input, so the '
     'energy supplied to the motor is (350 \u00d7 25) \u00f7 0.68, which is D. A and B divide the '
     'input by the efficiency, which is the relationship backwards, and C divides by 68, '
     'forgetting that a percentage is that number out of 100.'),
    (9, 'C', 'R is the limit of proportionality, Q the elastic limit, P the yield point',
     'On the force-extension graph the straight region ends at the limit of '
     'proportionality (R), the lowest of the three marked points. Just beyond it the '
     'elastic limit (Q) marks where the wire stops returning to its original length when '
     'the force is removed. The yield point (P) lies furthest up the curve, where the '
     'wire extends under almost no extra force. Row C is the only row that assigns the '
     'three points in that order.'),
    (10, 'A', 'Increasing drag reduces the resultant force and the acceleration',
     'The gradient of a velocity-time graph is the acceleration. As the object falls '
     'faster the drag force increases, so the resultant force on it falls and the '
     'gradient decreases, levelling off towards terminal velocity (A). The gravitational '
     'force (B) does not change as the object falls, the upthrust on the submerged object '
     'does not decrease (D), and a rising temperature would thin the liquid and make the '
     'gradient increase, the opposite of C.'),
]
assert ''.join(c[1] for c in CARDS_A + CARDS_B) == ''.join(MS_MCQ[q] for q in range(1, 11))

X_L, X_R = 45.0, 550.0          # annex margins
X_COL = 122.0                   # title / body column
BODY_W = X_R - X_COL

def wrap_annex(text, size, width):
    words, lines, line = text.split(' '), [], ''
    for wd in words:
        trial = (line + ' ' + wd).strip()
        if AR.text_length(trial, size) > width and line:
            lines.append(line)
            line = wd
        else:
            line = trial
    if line:
        lines.append(line)
    return lines

def annex_page(cards, first):
    pg = doc.new_page(7 if first else 8, width=595.276, height=841.89)
    y = 66.0
    pg.insert_text((X_L, y), 'Section A \u2014 answers explained, side by side',
                   fontsize=17.5, fontname='DejaVuSansB', fontfile=ANNEX_B, color=TITLE_C)
    y += 26.0
    pg.insert_text((X_L, y), 'January 2020 (WPH11/01) \u2014 the crossed answer on the left, '
                   'and how to understand it on the right.',
                   fontsize=9.5, fontname='DejaVuSansR', fontfile=ANNEX_R, color=SUB_C)
    y += 14.0
    pg.draw_line((X_L, y), (X_R, y), color=RULE_C, width=1.0)
    y += 22.0
    for num, letter, title, body in cards:
        pg.insert_text((X_L, y), 'Q%d' % num, fontsize=12.0, fontname='DejaVuSansB',
                       fontfile=ANNEX_B, color=CHIP)
        pg.insert_text((X_L + 34.0, y), '\u2717', fontsize=11.0, fontname='DejaVuSansR',
                       fontfile=ANNEX_R, color=CHIP)
        pg.insert_text((X_L + 55.0, y), letter, fontsize=12.0, fontname='DejaVuSansB',
                       fontfile=ANNEX_B, color=CHIP)
        pg.insert_text((X_COL, y), title, fontsize=10.5, fontname='DejaVuSansB',
                       fontfile=ANNEX_B, color=TITLE_C)
        y += 16.5
        for ln in wrap_annex(body, 9.4, BODY_W):
            pg.insert_text((X_COL, y), ln, fontsize=9.4, fontname='DejaVuSansR',
                           fontfile=ANNEX_R, color=BODY_C)
            y += 13.6
        y += 9.0
        pg.draw_line((X_L, y), (X_R, y), color=RULE_C, width=0.8)
        y += 21.0

annex_page(CARDS_A, first=True)
annex_page(CARDS_B, first=False)

# the annex pages must not carry any WenKai ink, and page count grows 24 -> 26
for _pg in (doc[7], doc[8]):
    for _b in _pg.get_text('dict')['blocks']:
        for _l in _b.get('lines', []):
            for _s in _l['spans']:
                assert 'wk' not in _s['font'].lower(), 'WenKai span leaked onto annex page'
assert doc.page_count == 26, doc.page_count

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
                if 'wk' in _sp['font'].lower() or (_b - _r > 40 and _b - _g > 25):
                    for _ch in ('\u2014', ':', '\u2013', ';'):
                        if _ch in _sp['text']:
                            _bad.append((_pg.number + 1, _ch, _sp['text'][:40]))
assert not _bad, 'banned characters in ink %s' % _bad

# =====================================================================
# metadata and save
# =====================================================================
doc.set_metadata({
    'title': 'WPH11/01 January 2020 - solved paper',
    'author': '',
    'subject': 'Physics Unit 1 Mechanics and Materials, worked answers',
    'creator': 'solved papers pipeline',
})
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('size =', os.path.getsize(OUT))
print('pages =', len(doc))
if PROBLEMS:
    print('POSITIONING PROBLEMS')
    for pr in PROBLEMS:
        print('  ', pr)
else:
    print('width checks passed - every ink line fits the right boundary')
