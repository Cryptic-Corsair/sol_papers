"""
WPH01/01 January 2015 - solved paper generator.
Layer: original vector QP pages (P45035A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as October 2023, the validated exemplar).
  * answers copied from the January 2015 mark scheme (IA040640) and linked
    with because / so / and so; nothing self-invented
  * ALL ink in black, one colour for main answers, alternatives and notes
  * MCQ crosses in the printed boxes with short side notes
  * drawn ink where the paper asks for it:
      Q14      scaled labelled vector triangle (1.8 down, 1.2 across, result 2.16)
      Q15(a)   trajectory drawn into the printed net diagram
      Q18(a)(i) weight and drag arrows completed on the free-body diagram
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2015-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2015-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

BLACK = (0.0, 0.0, 0.0)          # one colour for everything, per user instruction

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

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
        if k == 't':
            page.insert_text((x, base), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, size)
        elif k == 'sup':
            page.insert_text((x, base - 3.6), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'sub':
            page.insert_text((x, base + 3.0), s, fontsize=8.3, fontname=fname, fontfile=ffile, color=color)
            x += F.text_length(s, 8.3)
        elif k == 'root':
            r = F.text_length('\u221a', size)
            page.insert_text((x, base), '\u221a', fontsize=size, fontname=fname, fontfile=ffile, color=color)
            page.draw_line((x + r - 2.5, base - 9.8), (x + r + F.text_length(s, size) + 2.5, base - 9.8),
                           color=color, width=0.8)
            x += r
            page.insert_text((x, base), s, fontsize=size, fontname=fname, fontfile=ffile, color=color)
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

# ---------- ink helpers ----------
CHECKS = []

def ink_line(pno, row_y, segs, size=11.5, x=47):
    page = doc[pno]
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, BLACK)

def ink_at(pno, x, y, segs, size=11.5):
    page = doc[pno]
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, y, segs, size, BLACK)

def note_line(pno, row_y, text, x=47, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=BLACK)

def note_at(pno, x, y, text, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=BLACK)

def mcq_cross(pno, bx, ys, idx, note_x, note_y, note_lines):
    page = doc[pno]
    cx, cy = bx + 4.7, ys[idx] + 4.7
    a = 3.4
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=BLACK, width=1.25)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=BLACK, width=1.25)
    for i, ln in enumerate(note_lines):
        note_at(pno, note_x, note_y + i * 12.6, ln)

def tail_value(pno, tail_y0, segs):
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip() == '=' and tail_y0 - 16 < s['origin'][1] < tail_y0 + 3:
                    x = s['bbox'][2] + 5
                    break
    if x is None:
        x = 442
    draw_seg(page, x, tail_y0 - 1.5, segs, 11.5, BLACK)

def arrow(page, x0, y0, x1, y1, width=1.4, head=6.5):
    page.draw_line((x0, y0), (x1, y1), color=BLACK, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=BLACK, fill=BLACK, width=0.5, closePath=True)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 250 else rows).append(s['origin'][1])
    return sorted(rows), sorted(tails)

ROWS, TAILS = {}, {}
for p in range(len(doc)):
    r, t = rows_of(p)
    if r: ROWS[p] = r
    if t: TAILS[p] = t

def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]

def T_(pno, i):
    return TAILS[pno][i]

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([t_('1')], [t_('2')])

# =====================================================================
# SECTION A - crosses in the printed boxes + short side notes
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, note_x, note_y, note lines)
    (1, 61.5, [375.8, 399.9, 423.9, 447.9], 2, 200, 385,
     ['the package keeps the horizontal velocity',
      'of the plane, so the path curves.']),
    (1, 61.5, [555.6, 579.6, 603.6, 627.6], 2, 200, 578,
     ['from rest, s = \u00bdgt\u00b2 = \u00bd \u00d7 9.81 \u00d7 (3.2 s)\u00b2 = 50 m.']),
    (2, 65.9, [267.9, 303.9, 339.9, 376.9], 3, 240, 290,
     ['W\u00b4 is the component of the weight along the plane,',
      'so W\u00b4 = 150 N \u00d7 sin 15\u00b0.']),
    (2, 65.9, [459.9, 484.8, 508.8, 532.7], 1, 390, 480,
     ['a vector needs both a size',
      'and a direction, and 20 m east',
      'gives both.']),
    (2, 65.9, [640.6, 664.6, 688.6, 712.6], 3, 180, 655,
     ['at the top the velocity is zero but g still acts downwards,',
      'so a = \u22129.8 m s\u207b\u00b2.']),
    (3, 61.5, [399.9, 423.9, 447.9, 471.9], 1, 200, 430,
     ['the kinetic energy falls to zero at the greatest height (at t \u00f7 2)',
      'and rises back to its starting value at time t.']),
    (3, 61.5, [555.3, 579.3, 603.3, 627.2], 3, 170, 590,
     ['a material able to undergo plastic deformation under compression is malleable.']),
    (4, 65.9, [135.9, 159.9, 183.9, 207.9], 1, 82, 228,
     ['the same force acts on both, and the boy has the greater mass, so his acceleration is less than 3 m s\u207b\u00b2.']),
    (4, 65.9, [567.3, 591.3, 615.3, 639.3], 1, 445, 570,
     ['w is the limit of',
      'proportionality, y is',
      'the elastic limit and',
      'z is the yield point.']),
    (5, 61.5, [387.8, 411.5, 435.5, 459.9], 0, 445, 385,
     ['at P the spring is',
      'compressed, at Q it is',
      'at its natural length',
      'and at R it is stretched',
      'the most.']),
]
for pno, bx, ys, idx, nx, ny, nlines in MCQ:
    mcq_cross(pno, bx, ys, idx, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (3): show k is about 120 N m-1 ----
p = 6
ink_line(p, Rb(p, 216.7, 0), [t_('W = 0.1 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' = 0.981 N')])
ink_line(p, Rb(p, 216.7, 1), [t_('F = kx gives 0.981 N = k \u00d7 0.0080 m, so')])
ink_line(p, Rb(p, 216.7, 2), [t_('k = 123 N m'), sup('\u207b\u00b9')])
note_line(p, Rb(p, 216.7, 3), 'with g = 10 N kg\u207b\u00b9, k = 125 N m\u207b\u00b9, which scores 2 marks.')

# ---- p7 / Q11(b) (3): why the maximum mass is stated ----
p = 6
ink_line(p, Rb(p, 461.7, 0), [t_('If the load is too high, the elastic limit of the spring will be exceeded.')])
ink_line(p, Rb(p, 461.7, 1), [t_('The spring will not return to its original length (it will be permanently')])
ink_line(p, Rb(p, 461.7, 2), [t_('deformed), so the calibrations of the scale will not be correct.')])
note_line(p, Rb(p, 461.7, 3), 'Or the spring constant will have changed.')

# ---- p8 / Q12(a) (2): complete the energy transfer table ----
p = 7
ink_at(p, 250, 466, [t_('Gravitational potential energy and/or kinetic energy \u2192')])
ink_at(p, 250, 482, [t_('elastic potential/strain energy')])
ink_at(p, 250, 550, [t_('Elastic potential/strain energy \u2192 gravitational potential')])
ink_at(p, 250, 566, [t_('energy and kinetic energy')])

# ---- p9 / Q12(b)(i) (2): show the energy transfer is about 30 kJ ----
p = 8
ink_line(p, Rb(p, 178.9, 0), [t_('E = mgh = 54 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 55 m  (h = 65 m \u2212 10 m)')])
ink_line(p, Rb(p, 178.9, 1), [t_('E = 2.91 \u00d7 10'), sup('4'), t_(' J = 29 kJ')])

# ---- p9 / Q12(b)(ii) (3): tension in the rope at 10 m ----
p = 8
ink_line(p, Rb(p, 367.5, 0), [t_('\u0394x = 55 m \u2212 23 m = 32 m')])
ink_line(p, Rb(p, 367.5, 1), [t_('E = '), HALF, t_('F\u0394x gives F = 2E \u00f7 \u0394x = 2 \u00d7 29 \u00d7 10'), sup('3'), t_(' J \u00f7 32 m')])
ink_line(p, Rb(p, 367.5, 2), [t_('F = 1813 N \u2248 1800 N')])
note_line(p, Rb(p, 367.5, 3), 'using the show that value of 30 kJ gives F = 1875 N (ecf from (b)(i)).')
tail_value(p, T_(p, 0), [t_('1800 N')])

# ---- p10 / Q13 (3): why the magnetic toy car cannot work ----
p = 9
ink_line(p, Rb(p, 432.7, 0), [t_('Magnet A exerts a force on magnet B and magnet B exerts an equal and opposite')])
ink_line(p, Rb(p, 432.7, 1), [t_('force on magnet A, so the magnets exert equal and opposite forces on each other.')])
ink_line(p, Rb(p, 432.7, 2), [t_('The magnets are connected to the same body (through the car and the rigid rod),')])
ink_line(p, Rb(p, 432.7, 3), [t_('so the two forces cancel out and there is no resultant force on the car,')])
ink_line(p, Rb(p, 432.7, 4), [t_('which therefore cannot start to move forward.')])

# ---- p11 / Q14 (5): scaled vector diagram for the rain ----
p = 10
note_at(p, 70, 170, 'scale 1 cm = 0.6 m s\u207b\u00b9')
A = (170, 210)                 # top vertex
B = (170, 295)                 # bottom of the 1.8 side (3.0 cm)
C = (226.7, 295)               # tip of the 1.2 side (2.0 cm)
arrow(doc[p], A[0], A[1], B[0], B[1])            # 1.8, vertically down
arrow(doc[p], B[0], B[1], C[0], C[1])            # 1.2, horizontal
arrow(doc[p], A[0], A[1], C[0], C[1])            # resultant velocity of rain
doc[p].draw_bezier((170, 230), (176.4, 231), (176.4, 231), (181.1, 226.6), color=BLACK, width=0.9)
note_at(p, 96, 257, '1.8 m s\u207b\u00b9')
note_at(p, 172, 314, '1.2 m s\u207b\u00b9')
note_at(p, 234, 258, 'velocity of rain')
note_at(p, 183, 245, '34\u00b0')
ink_at(p, 47, 655, [t_('v = '), rt('(1.2\u00b2 + 1.8\u00b2)'), t_(' m s'), sup('\u207b\u00b9'), t_(' = 2.16 m s'), sup('\u207b\u00b9')])
ink_at(p, 47, 673, [t_('tan \u03b8 = 1.2 \u00f7 1.8, so \u03b8 = 34\u00b0 to the vertical')])
tail_value(p, T_(p, 0), [t_('2.2 m s'), sup('\u207b\u00b9')])
tail_value(p, T_(p, 1), [t_('34\u00b0')])

# ---- p12 / Q15(a) (1): trajectory into the ring ----
p = 11
doc[p].draw_bezier((230, 466), (285, 345), (285, 345), (318, 426), color=BLACK, width=1.2)
arrow(doc[p], 310.5, 414.5, 318, 426, width=1.2, head=5.5)

# ---- p13 / Q15(b)(i) (3): show the time is about 0.7 s ----
p = 12
ink_line(p, Rb(p, 186.7, 0), [t_('u'), sub('h'), t_(' = 4.5 m s'), sup('\u207b\u00b9'), t_(' \u00d7 cos 60\u00b0 = 2.25 m s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 186.7, 1), [t_('t = 1.5 m \u00f7 2.25 m s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 186.7, 2), [t_('t = 0.67 s')])

# ---- p13 / Q15(b)(ii) (4): vertical displacement and the comment ----
p = 12
ink_line(p, Rb(p, 392.6, 0), [t_('u'), sub('v'), t_(' = 4.5 m s'), sup('\u207b\u00b9'), t_(' \u00d7 sin 60\u00b0 = 3.9 m s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 392.6, 1), [t_('s = (3.9 m s'), sup('\u207b\u00b9'), t_(' \u00d7 0.67 s) \u2212 '), HALF, t_(' \u00d7 9.81 m s'), sup('\u207b\u00b2'), t_(' \u00d7 (0.67 s)'), sup('2')])
ink_line(p, Rb(p, 392.6, 2), [t_('s = 0.41 m')])
tail_value(p, T_(p, 0), [t_('0.41 m')])
com_x = 150
for b in doc[p].get_text('dict')['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            if s['text'].strip().startswith('Comment') and 570 < s['origin'][1] < 580:
                com_x = s['bbox'][2] + 6
ink_at(p, com_x, 572.4, [t_('0.41 m is less than the 0.70 m height of the ring, so the ball')])
ink_line(p, Rb(p, 600.6, 0), [t_('passes below the ring and a goal will not be scored.')])

# ---- p13 / Q15(b)(iii) (2): effect of air resistance on the time ----
p = 12
ink_line(p, Rb(p, 664.6, 0), [t_('With air resistance the ball would be travelling with a decreasing horizontal')])
ink_line(p, Rb(p, 664.6, 1), [t_('speed (there would be a horizontal deceleration), so the time to travel the')])
ink_line(p, Rb(p, 664.6, 2), [t_('1.5 m would be longer than the calculated 0.67 s.')])

# ---- p14 / Q16(a)(i) (1): high tensile strength ----
p = 13
ink_line(p, Rb(p, 412.7, 0), [t_('It can withstand a large stress (force) before it fractures.')])

# ---- p14 / Q16(a)(ii) (4) QWC: how spider silk is better ----
p = 13
ink_line(p, Rb(p, 536.7, 0), [t_('Spider silk has a higher breaking stress, so it is stronger, and for the same')])
ink_line(p, Rb(p, 536.7, 1), [t_('cross-sectional area it can withstand a larger force (the thread could be')])
ink_line(p, Rb(p, 536.7, 2), [t_('thinner, so less visible to the fly).')])
ink_line(p, Rb(p, 536.7, 3), [t_('Spider silk has a larger area under the graph, so it is tougher and can')])
ink_line(p, Rb(p, 536.7, 4), [t_('absorb more energy, and so the web will not break when a fly stretches it.')])

# ---- p15 / Q16(b)(i) (2): Young modulus of spider silk ----
p = 14
ink_line(p, Rb(p, 112.9, 0), [t_('using the linear section of the graph, gradient = 44.7 \u00d7 10'), sup('6'), t_(' Pa \u00f7 0.03')])
ink_line(p, Rb(p, 112.9, 1), [t_('Young modulus = 1.49 \u00d7 10'), sup('9'), t_(' Pa')])
note_line(p, Rb(p, 112.9, 2), 'accept 1.45 \u00d7 10\u2079 Pa to 1.65 \u00d7 10\u2079 Pa.')
tail_value(p, T_(p, 0), [t_('1.5 \u00d7 10'), sup('9'), t_(' Pa')])

# ---- p15 / Q16(b)(ii) (4): radius of the thread ----
p = 14
ink_line(p, Rb(p, 369.7, 0), [t_('\u03c3 = E \u00d7 \u03b5 = 1.49 \u00d7 10'), sup('9'), t_(' Pa \u00d7 0.03 = 4.47 \u00d7 10'), sup('7'), t_(' Pa')])
ink_line(p, Rb(p, 369.7, 1), [t_('A = F \u00f7 \u03c3 = 580 \u00d7 10'), sup('\u207b\u2076'), t_(' N \u00f7 4.47 \u00d7 10'), sup('7'), t_(' Pa = 1.30 \u00d7 10'), sup('\u207b\u00b9\u00b9'), t_(' m'), sup('2')])
ink_line(p, Rb(p, 369.7, 2), [t_('A = \u03c0r'), sup('2'), t_(', so r = '), rt('1.30 \u00d7 10\u207b\u00b9\u00b9 m\u00b2 \u00f7 \u03c0')])
ink_line(p, Rb(p, 369.7, 3), [t_('r = 2.03 \u00d7 10'), sup('\u207b\u2076'), t_(' m')])
tail_value(p, T_(p, 1), [t_('2.0 \u00d7 10'), sup('\u207b\u2076'), t_(' m')])

# ---- p17 / Q17(a)(i) (2): show the work done is about 90 J ----
p = 16
ink_line(p, Rb(p, 301.2, 0), [t_('work done = force \u00d7 distance = 65 N \u00d7 1.4 m')])
ink_line(p, Rb(p, 301.2, 1), [t_('work done = 91 J')])

# ---- p17 / Q17(a)(ii) (2): power of the arms ----
p = 16
ink_line(p, Rb(p, 465.9, 0), [t_('P = 91 J \u00d7 55 \u00f7 60 s = 83.4 W')])
ink_line(p, Rb(p, 465.9, 1), [t_('P = 83 W')])
tail_value(p, T_(p, 0), [t_('83 W')])

# ---- p18 / Q17(b)(i) (4) QWC: describe and explain the glides ----
p = 17
ink_line(p, Rb(p, 525.6, 0), [t_('The velocity of the swimmer is decreasing, so the swimmer is decelerating.')])
ink_line(p, Rb(p, 525.6, 1), [t_('The rate of change of velocity decreases, because the drag force decreases')])
ink_line(p, Rb(p, 525.6, 2), [t_('as the speed decreases.')])
ink_line(p, Rb(p, 525.6, 3), [t_('Glide 2 has a greater drag force than Glide 1, because the cross-sectional')])
ink_line(p, Rb(p, 525.6, 4), [t_('area of the swimmer is greater when the arms are at his sides (the flow is')])
ink_line(p, Rb(p, 525.6, 5), [t_('less streamlined).')])

# ---- p19 / Q17(b)(ii) (2): drag coefficient has no units ----
p = 18
ink_line(p, Rb(p, 288.8, 0), [t_('Drag force = '), HALF, t_('C\u03c1Av'), sup('2'), t_(' gives kg m s'), sup('\u207b\u00b2'), t_(' = C \u00d7 kg m'), sup('\u207b\u00b3'), t_(' \u00d7 m'), sup('2'), t_(' \u00d7 (m s'), sup('\u207b\u00b9'), t_(')'), sup('2')])
ink_line(p, Rb(p, 288.8, 1), [t_('C = kg m s'), sup('\u207b\u00b2'), t_(' \u00f7 (kg m'), sup('\u207b\u00b3'), t_(' \u00d7 m'), sup('2'), t_(' \u00d7 m'), sup('2'), t_(' s'), sup('\u207b\u00b2'), t_(') = kg m s'), sup('\u207b\u00b2'), t_(' \u00f7 kg m s'), sup('\u207b\u00b2')])
ink_line(p, Rb(p, 288.8, 2), [t_('so C has no units.')])

# ---- p19 / Q17(b)(iii) (2): one more way to reduce drag ----
p = 18
ink_line(p, Rb(p, 566.2, 0), [t_('The swimmer could wear tight fitting clothes (or a swimming hat, or shave')])
ink_line(p, Rb(p, 566.2, 1), [t_('the body). This would reduce turbulent flow, so there would be more laminar')])
ink_line(p, Rb(p, 566.2, 2), [t_('flow and the drag force would be less.')])

# ---- p21 / Q18(a)(i) (2): complete the free-body diagram ----
p = 20
arrow(doc[p], 301, 494, 301, 549)               # weight, the longest arrow
note_at(p, 310, 524, 'Weight', size=11.5)
arrow(doc[p], 313, 484, 313, 456)               # drag
note_at(p, 320, 466, 'Drag', size=11.5)

# ---- p21 / Q18(a)(ii) (2): why the drop reaches terminal velocity ----
p = 20
ink_line(p, Rb(p, 644.1, 0), [t_('The drag increases as the velocity of the drop increases, until the resultant')])
ink_line(p, Rb(p, 644.1, 1), [t_('force becomes zero (weight \u2212 drag \u2212 upthrust = 0), so the forces balance')])
ink_line(p, Rb(p, 644.1, 2), [t_('and the velocity is then constant (terminal velocity).')])

# ---- p22 / Q18(b)(i) (2): show v is about 0.001 m s-1 ----
p = 21
ink_line(p, Rb(p, 150.9, 0), [t_('v = s \u00f7 t = 0.0102 m \u00f7 11.9 s')])
ink_line(p, Rb(p, 150.9, 1), [t_('v = 8.6 \u00d7 10'), sup('\u207b\u2074'), t_(' m s'), sup('\u207b\u00b9'), t_(' (about 0.001 m s'), sup('\u207b\u00b9'), t_(')')])

# ---- p22 / Q18(b)(ii) (4): show r is about 3 um ----
p = 21
ink_line(p, Rb(p, 353.5, 0), [t_('At terminal velocity the weight of the drop = the drag force on it.')])
ink_line(p, Rb(p, 353.5, 1), [t_('W = \u03c1Vg with V = (4 \u00f7 3)\u03c0r'), sup('3'), t_(', and drag force = 6\u03c0r\u03b7v, so')])
ink_line(p, Rb(p, 353.5, 2), [t_('(4 \u00f7 3)\u03c0r'), sup('3'), t_(' \u00d7 920 kg m'), sup('\u207b\u00b3'), t_(' \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' = 6\u03c0r \u00d7 1.82 \u00d7 10'), sup('\u207b\u2075'), t_(' Pa s \u00d7 8.57 \u00d7 10'), sup('\u207b\u2074'), t_(' m s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 353.5, 3), [t_('r = 2.8 \u00d7 10'), sup('\u207b\u2076'), t_(' m (2.79 \u00d7 10'), sup('\u207b\u2076'), t_(' m)')])

# ---- p22 / Q18(b)(iii) (2): why the radius is hard to measure ----
p = 21
ink_line(p, Rb(p, 630.9, 0), [t_('The drop is very small.')])
ink_line(p, Rb(p, 630.9, 1), [t_('Its shape is easily changed, for example it is only a drop when falling, and')])
ink_line(p, Rb(p, 630.9, 2), [t_('if placed on a surface to measure it, it would flatten.')])

# ---- p23 / Q18(c) (2): constant temperature ----
p = 22
ink_line(p, Rb(p, 126.9, 0), [t_('The viscosity of the air changes if the temperature changes.')])
ink_line(p, Rb(p, 126.9, 1), [t_('If the viscosity changes, the drag on the drop changes, and so the measured')])
ink_line(p, Rb(p, 126.9, 2), [t_('terminal velocity would change.')])

# ---- p23 / Q18(d) (2): why the ball bearing is not a good model ----
p = 22
ink_line(p, Rb(p, 357.7, 0), [t_('Stokes law does not apply to a ball bearing falling through air, because')])
ink_line(p, Rb(p, 357.7, 1), [t_('laminar flow is needed.')])
ink_line(p, Rb(p, 357.7, 2), [t_('The ball bearing would not reach its terminal velocity between the light')])
ink_line(p, Rb(p, 357.7, 3), [t_('gates, so it would still be accelerating.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
