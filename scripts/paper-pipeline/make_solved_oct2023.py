"""
WPH11/01 October 2023 - solved paper generator.
Layer: original vector QP pages (P75621A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same quality standard as Oct 2022 / Jan 2023).
  * coherent, linked worked solutions (principle -> equation -> substitution -> result)
  * explicit cross-part links ("W from (b)(i)", "t from (a)(i)", "moments from (b)(i)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q14(a)    scaled vector triangle for the cable forces (F longest side, T = 70 N),
      Q16(b)(ii) force-extension graph completed: W_em dashed line, unload drop,
                x1/x2 dashed guides, ΔEel triangle + ΔEgrav rectangle marked.
Space policy: answers are never shortened; every part fits its printed space,
with light notes in the spare rows where needed.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2023-oct-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2023-oct-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue - student working
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue - alternatives / notes

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)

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
    if x + W(segs, size) > 551:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, INK)

def light_line(pno, row_y, text, x=47, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=LIGHT)

def mcq_reason(page, y0, lines, x=414, size=9.5):
    for i, ln in enumerate(lines):
        if x + F.text_length(ln, size) > 551:
            CHECKS.append((page.number + 1, round(x + F.text_length(ln, size), 1)))
        page.insert_text((x, y0 + 1 + i * 12.6), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def cross(page, bx, by):
    c = (bx + 3.4, by + 3.4); a = 3.05
    page.draw_line((c[0] - a, c[1] - a), (c[0] + a, c[1] + a), color=INK, width=1.25)
    page.draw_line((c[0] - a, c[1] + a), (c[0] + a, c[1] - a), color=INK, width=1.25)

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
    draw_seg(page, x, tail_y0 - 1.5, segs, 11.5, INK)

def arrow(page, x0, y0, x1, y1, color=INK, width=1.4, head=6.5):
    page.draw_line((x0, y0), (x1, y1), color=color, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=color, fill=color, width=0.5, closePath=True)

def dash(page, x0, y0, x1, y1, color=LIGHT, width=0.8):
    page.draw_line((x0, y0), (x1, y1), color=color, width=width, dashes='[3 3] 0')

def note(page, x, y, text, color=LIGHT, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((page.number + 1, round(x + F.text_length(text, size), 1)))
    page.insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=color)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows, tails = [], []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    (tails if s['bbox'][0] >= 60 else rows).append(s['origin'][1])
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
# SECTION A - crosses + side reasons (mark scheme wording, MS pages 4-5)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, MS reason lines)
    (1, 60.6, [230.5, 254.5, 278.5, 302.5], 0,
     ['A is the correct answer.',
      'B is incorrect because',
      'displacement is a vector.']),
    (1, 60.6, [398.5, 422.5, 446.5, 470.5], 0,
     ['A is the correct answer.',
      'units of momentum are',
      'usually kg m s⁻¹ or N s.']),
    (1, 60.6, [554.5, 578.5, 614.5, 638.5], 1,
     ['B is the correct answer.',
      'A is incorrect since Hooke’s',
      'law is force ∝ extension.']),
    (2, 65.1, [362.5, 386.5, 410.5, 434.5], 2,
     ['C is the correct answer.',
      'A is incorrect because this',
      'would be stationary.']),
    (2, 65.1, [554.5, 578.5, 602.5, 626.5], 2,
     ['C is the correct answer.',
      'D is incorrect because this is',
      'the increase in kinetic energy.']),
    (3, 60.6, [134.5, 158.5, 182.5, 206.5], 0,
     ['A is the correct answer.',
      'E ∝ v², so if E is doubled,',
      'new v = √2 v.']),
    (3, 60.6, [338.5, 374.5, 410.5, 446.5], 0,
     ['A is the correct answer.',
      'useful output = 2.1 GW and',
      'total input = 2.4 + 2.1 GW.']),
    (3, 60.6, [650.5, 674.5, 698.5, 722.5], 0,
     ['A is the correct answer.',
      'Δx ∝ x ÷ d², if 2Δx then',
      '0.5x ÷ (0.5 d)² = 2(x ÷ d²).']),
    (4, 65.1, [314.5, 338.5, 362.5, 386.5], 3,
     ['D is the correct answer.',
      'the addition of vector forces',
      'in equilibrium = 0']),
    (4, 65.1, [638.5, 662.5, 686.5, 710.5], 1,
     ['B is the correct answer.',
      'W = F cos40° × 5 = 115 J,',
      'so B.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p6 / Q11(a) (3): initial acceleration of the rocket ----
p = 5
ink_line(p, Rb(p, 403.7, 0), [t_('W = 5.0 × 10'), sup('6'), t_(' kg × 9.81 N kg'), sup('−1'), t_(' = 4.91 × 10'), sup('7'), t_(' N')])
ink_line(p, Rb(p, 403.7, 1), [t_('ΣF = 7.3 × 10'), sup('7'), t_(' N − 4.91 × 10'), sup('7'), t_(' N = 5.0 × 10'), sup('6'), t_(' kg × a')])
ink_line(p, Rb(p, 403.7, 2), [t_('a = 2.39 × 10'), sup('7'), t_(' N ÷ 5.0 × 10'), sup('6'), t_(' kg = 4.78 m s'), sup('−2')])
light_line(p, Rb(p, 403.7, 3), 'Use of W = mg and use of F = ma earn the first two marks.')
tail_value(p, T_(p, 0), [t_('4.8 m s'), sup('−2')])

# ---- p6 / Q11(b) (1): why the acceleration increases ----
p = 5
ink_line(p, Rb(p, 639.3, 0), [t_('The mass of the rocket decreases because fuel is used up, so the')])
ink_line(p, Rb(p, 639.3, 1), [t_('resultant force increases.')])

# ---- p7 / Q12(a) (2): principle of conservation of momentum ----
p = 6
ink_line(p, Rb(p, 292.5, 0), [t_('Total momentum before (a collision) = total momentum after')])
ink_line(p, Rb(p, 292.5, 1), [t_('(a collision), when no external force acts on the system.')])
light_line(p, Rb(p, 292.5, 2), 'Or total momentum remains constant in a closed / isolated system.')

# ---- p7 / Q12(b)(i) (2): are the results consistent with the law? ----
p = 6
ink_line(p, Rb(p, 490.9, 0), [t_('Momentum is mass × velocity and after the collision the mass (that is')])
ink_line(p, Rb(p, 490.9, 1), [t_('moving) is double the original value, and because velocity is half its')])
ink_line(p, Rb(p, 490.9, 2), [t_('original value, momentum remains the same, so the law is obeyed.')])
light_line(p, Rb(p, 490.9, 3), 'Or initial momentum of A = final momentum of A + final momentum of B.')

# ---- p7 / Q12(b)(ii) (2): why the magnetic forces do not matter ----
p = 6
ink_line(p, Rb(p, 655.6, 0), [t_('The magnetic forces on the gliders are equal in size and opposite in')])
ink_line(p, Rb(p, 655.6, 1), [t_('direction, so they form a Newton’s-third-law pair and are not external')])
ink_line(p, Rb(p, 655.6, 2), [t_('forces. The velocity of one glider increases and the other decreases')])
ink_line(p, Rb(p, 655.6, 3), [t_('by the same amount, so the resultant force on the system is zero.')])

# ---- p8 / Q13(a)(i) (2): show t is about 0.7 s ----
p = 7
ink_line(p, Rb(p, 304.9, 0), [t_('2.54 m = (0 × t) + '), HALF, t_(' × 9.81 m s'), sup('−2'), t_(' × t'), sup('2')])
ink_line(p, Rb(p, 304.9, 1), [t_('t = 0.72 s')])
light_line(p, Rb(p, 304.9, 2), 'Use of s = ut + (a t² ÷ 2) with u = 0.')

# ---- p8 / Q13(a)(ii) (2): launch velocity ----
p = 7
ink_line(p, Rb(p, 493.6, 0), [t_('u'), sub('H'), t_(' = 17.89 m ÷ 0.72 s = 24.8 m s'), sup('−1')])
ink_line(p, Rb(p, 493.6, 1), [t_('u = 25 m s'), sup('−1')])
light_line(p, Rb(p, 493.6, 2), 'Use of s = ut + (a t² ÷ 2) with a = 0. The show that value gives 25.6 m s⁻¹.')
tail_value(p, T_(p, 0), [t_('25 m s'), sup('−1')])

# ---- p9 / Q13(b) (3): effect of a larger initial velocity on the landing angle ----
p = 8
ink_line(p, Rb(p, 150.8, 0), [t_('If the initial velocity is increased, the horizontal component of')])
ink_line(p, Rb(p, 150.8, 1), [t_('velocity is larger.')])
ink_line(p, Rb(p, 150.8, 2), [t_('The vertical component of velocity as the ball hits the ground is')])
ink_line(p, Rb(p, 150.8, 3), [t_('not affected.')])
ink_line(p, Rb(p, 150.8, 4), [t_('When θ is the angle to the horizontal, tan θ = v'), sub('V'), t_(' ÷ v'), sub('H'), t_(', so θ decreases.')])

# ---- p10 / Q14(a) (4): scaled vector diagram for the cable tension ----
p = 9
pg = doc[p]
note(pg, 70, 515, 'scale 1 cm = 20 N', color=INK)
A = (190, 558.4)          # top vertex
B = (190, 730.0)          # bottom vertex: F drawn 171.6 pt = 6.05 cm
C = (239.6, 644.2)        # right vertex: T sides 99.1 pt = 3.5 cm
arrow(pg, A[0], A[1], B[0], B[1], INK, 1.4)             # F, down (longest side)
arrow(pg, B[0], B[1], C[0], C[1], INK, 1.4)             # T up-right
arrow(pg, C[0], C[1], A[0], A[1], INK, 1.4)             # T up-left
note(pg, 98, 656, 'F = 121 N', color=INK)
note(pg, 246, 692, 'T', color=INK)
note(pg, 246, 606, 'T', color=INK)
note(pg, 300, 620, 'vector triangle drawn with two sides', color=LIGHT)
note(pg, 300, 633, 'labelled, and F on the longest side', color=LIGHT)
note(pg, 70, 762, 'each T side measures 3.5 cm  →  T = 3.5 × 20 = 70 N (allow 65 to 75 N)', color=LIGHT)
tail_value(p, T_(p, 0), [t_('70 N')])

# ---- p11 / Q14(b) (3): is the displayed power consistent? ----
p = 10
ink_line(p, Rb(p, 202.8, 0), [t_('ΔW = 150 N × 0.25 m = 37.5 J')])
ink_line(p, Rb(p, 202.8, 1), [t_('P = 37.5 J × 90 ÷ 120 s = 28.1 W ≈ 28 W')])
ink_line(p, Rb(p, 202.8, 2), [t_('P = 28 W, which is not equal to 35 W, so is not consistent.')])
light_line(p, Rb(p, 202.8, 3), 'Allow approaches that work backwards from 35 W.')

# ---- p13 / Q15(a) (1): centre of gravity ----
p = 12
ink_line(p, Rb(p, 692.3, 0), [t_('A point through which the weight may be taken to act.')])

# ---- p14 / Q15(b)(i) (5): why board and ladder stay in position ----
p = 13
ink_line(p, Rb(p, 330.2, 0), [t_('Distance from hinge to centre of gravity of ladder = 2.7 m ÷ 2 − 0.85 m = 0.50 m')])
ink_line(p, Rb(p, 330.2, 1), [t_('Clockwise moment = 54 N × 0.50 m = 27 N m (use of moment = Fx)')])
ink_line(p, Rb(p, 330.2, 2), [t_('Anticlockwise moment = 50 N × 0.45 m = 22.5 N m')])
ink_line(p, Rb(p, 330.2, 3), [t_('The clockwise moment is greater than the anticlockwise moment, so the')])
ink_line(p, Rb(p, 330.2, 4), [t_('combined moment (of the weights of the board and ladder about the')])
ink_line(p, Rb(p, 330.2, 5), [t_('hinge) is clockwise.')])
ink_line(p, Rb(p, 330.2, 6), [t_('The block causes a force / moment, so the resultant moment on the')])
ink_line(p, Rb(p, 330.2, 7), [t_('ladder and board is zero.')])

# ---- p15 / Q15(b)(ii) (2): force to rotate the board away ----
p = 14
ink_line(p, Rb(p, 150.8, 0), [t_('Resultant moment = 27 N m − 22.5 N m = 4.5 N m')])
ink_line(p, Rb(p, 150.8, 1), [t_('F = 4.5 N m ÷ 0.80 m = 5.6 N')])
light_line(p, Rb(p, 150.8, 2), 'Use of moment = Fx and the difference in moments from (b)(i) (ecf).')
tail_value(p, T_(p, 0), [t_('5.6 N')])

# ---- p16 / Q16(a) (2): not a Newton's-third-law pair ----
p = 15
ink_line(p, Rb(p, 164.8, 0), [t_('They act on the same object.')])
ink_line(p, Rb(p, 164.8, 1), [t_('They are not the same type of force.')])

# ---- p16 / Q16(b)(i) (4): Young modulus of the cable steel ----
p = 15
ink_line(p, Rb(p, 581.1, 0), [t_('Δx = 3 × 10'), sup('−4'), t_(' × 3.8 m = 1.14 × 10'), sup('−3'), t_(' m')])
ink_line(p, Rb(p, 581.1, 1), [t_('F = 2.8 × 10'), sup('7'), t_(' N m'), sup('−1'), t_(' × 1.14 × 10'), sup('−3'), t_(' m = 3.19 × 10'), sup('4'), t_(' N')])
ink_line(p, Rb(p, 581.1, 2), [t_('σ = 3.19 × 10'), sup('4'), t_(' N ÷ 5.1 × 10'), sup('−4'), t_(' m² = 6.26 × 10'), sup('7'), t_(' Pa')])
ink_line(p, Rb(p, 581.1, 3), [t_('E = 6.26 × 10'), sup('7'), t_(' Pa ÷ 3.0 × 10'), sup('−4'), t_(' = 2.09 × 10'), sup('11'), t_(' Pa = 2.1 × 10'), sup('11'), t_(' Pa')])
light_line(p, Rb(p, 581.1, 4), 'Use of ε = Δx ÷ x, use of F = kΔx and σ = F ÷ A, use of E = σ ÷ ε.')
tail_value(p, T_(p, 0), [t_('2.1 × 10'), sup('11'), t_(' Pa')])

# ---- p17 / Q16(b)(ii) (5): discuss the student's statement, add to the graph ----
p = 16
pg = doc[p]
# printed graph: frame [212.5,88.1,388.6,256.4]; loading line (215.3,256.4)->(354.8,118.5);
# dashed total-weight line y=118.5 from x=215.3 to 354.8.  Origin (215.3, 256.4).
dash(pg, 215.3, 178, 354.8, 178, INK, 0.8)                # weight-of-electromagnet level
dash(pg, 294.6, 178, 294.6, 256.4, INK, 0.8)              # new (smaller) extension x1
dash(pg, 354.8, 118.5, 354.8, 256.4, INK, 0.8)            # force drop / max extension x2
note(pg, 64, 181, 'weight of electromagnet', color=INK)
note(pg, 320, 163, 'ΔEel', color=INK)
note(pg, 310, 222, 'ΔEgrav', color=INK)
ink_line(p, Rb(p, 418.6, 0), [t_('Area under graph = elastic strain energy (marked ΔE'), sub('el'), t_(' on the graph).')])
ink_line(p, Rb(p, 418.6, 1), [t_('The weight of the electromagnet is still exerted on the cable after')])
ink_line(p, Rb(p, 418.6, 2), [t_('the object falls.')])
ink_line(p, Rb(p, 418.6, 3), [t_('So the change in elastic strain energy = the area under the graph')])
ink_line(p, Rb(p, 418.6, 4), [t_('between the total weight (of electromagnet and steel object) and')])
ink_line(p, Rb(p, 418.6, 5), [t_('the weight of the electromagnet.')])
ink_line(p, Rb(p, 418.6, 6), [t_('The change in gravitational potential energy of the electromagnet')])
ink_line(p, Rb(p, 418.6, 7), [t_('is weight of electromagnet × change in extension.')])
ink_line(p, Rb(p, 418.6, 8), [t_('So the change in elastic strain energy stored > the change in')])
ink_line(p, Rb(p, 418.6, 9), [t_('gravitational potential energy of the electromagnet.')])

# ---- p18 / Q17(a) (1): upthrust ----
p = 17
ink_line(p, Rb(p, 380.4, 0), [t_('An upwards force caused by the displacement of fluid by an object,')])
ink_line(p, Rb(p, 380.4, 1), [t_('equal and opposite to the weight of the fluid displaced.')])

# ---- p18 / Q17(b)(i) (3): show W is about 13 N ----
p = 17
ink_line(p, Rb(p, 536.7, 0), [t_('U = 1.63 m³ × 1.23 kg m'), sup('−3'), t_(' × 9.81 N kg'), sup('−1'), t_(' = 19.67 N')])
ink_line(p, Rb(p, 536.7, 1), [t_('ΣF = 19.67 N − m × 9.81 = m × 4.80 m s'), sup('−2')])
ink_line(p, Rb(p, 536.7, 2), [t_('m = 19.7 N ÷ (4.80 + 9.81) = 1.346 kg')])
ink_line(p, Rb(p, 536.7, 3), [t_('W = 1.346 kg × 9.81 N kg'), sup('−1'), t_(' = 13.2 N')])
light_line(p, Rb(p, 536.7, 4), 'Use of ρ = m ÷ V and W = mg to calculate upthrust, and use of ΣF = ma.')

# ---- p19 / Q17(b)(ii) (4): could it support the equipment at 25 km? ----
p = 18
ink_line(p, Rb(p, 508.5, 0), [t_('Density at 25 km = 0.05 kg m'), sup('−3')])
ink_line(p, Rb(p, 508.5, 1), [t_('Upthrust required = 13.2 N = 0.05 kg m'), sup('−3'), t_(' × 9.81 N kg'), sup('−1'), t_(' × V')])
ink_line(p, Rb(p, 508.5, 2), [t_('V = 13.2 N ÷ 0.491 N m'), sup('−3'), t_(' = 26.9 m'), sup('3')])
ink_line(p, Rb(p, 508.5, 3), [t_('26.9 m'), sup('3'), t_(' < 50 m'), sup('3'), t_(', so yes, the balloon can support the equipment at 25 km.')])
light_line(p, Rb(p, 508.5, 4), 'Density range 0.040 to 0.050 kg m⁻³, volume range 26 m³ to 34 m³, ecf from (b)(i).')

# ---- p20 / Q17(c)* (6): how and why the velocity changes ----
p = 19
lines17c = [
    [t_('When the balloon is released, the upthrust is greater than the')],
    [t_('weight, so the resultant force is upward.')],
    [t_('The velocity of the balloon increases, i.e. the balloon accelerates')],
    [t_('upwards.')],
    [t_('After the balloon reaches its maximum volume, the upthrust decreases')],
    [t_('as height increases, because the density of the surrounding air')],
    [t_('decreases.')],
    [t_('This continues until the upthrust is less than the weight, so there')],
    [t_('is a resultant force downwards, and the velocity of the balloon')],
    [t_('then decreases to zero (the balloon decelerates to rest).')],
]
for i, segs in enumerate(lines17c):
    ink_line(p, Rb(p, 188.8, i), segs)
light_line(p, Rb(p, 188.8, 11), 'Ignore references to viscous drag.')

# ---- p22 / Q18(a) (2): conditions for Stokes' law ----
p = 21
ink_line(p, Rb(p, 164.8, 0), [t_('Small spherical object moving at low speed.')])
ink_line(p, Rb(p, 164.8, 1), [t_('Laminar flow (non-turbulent flow).')])

# ---- p22 / Q18(b)(i) (3): shape of the displacement-time graph ----
p = 21
ink_line(p, Rb(p, 622.0, 0), [t_('Initially the velocity is zero, so the gradient is zero.')])
ink_line(p, Rb(p, 622.0, 1), [t_('As the velocity increases the gradient changes.')])
ink_line(p, Rb(p, 622.0, 2), [t_('As the velocity increases, drag increases.')])
ink_line(p, Rb(p, 622.0, 3), [t_('This continues until terminal (constant) velocity, when the gradient becomes constant.')])

# ---- p23 / Q18(b)(ii) (4): viscosity of the liquid ----
p = 22
ink_line(p, Rb(p, 174.8, 0), [t_('Radius = 1.6 × 10'), sup('−3'), t_(' m ÷ 2 = 8 × 10'), sup('−4'), t_(' m')])
ink_line(p, Rb(p, 174.8, 1), [t_('Gradient = 11.5 ÷ (1.15 − 0.60) = 20.9, so v = 0.209 m s'), sup('−1')])
ink_line(p, Rb(p, 174.8, 2), [t_('F = 1.45 × 10'), sup('−4'), t_(' N')])
ink_line(p, Rb(p, 174.8, 3), [t_('η = 1.45 × 10'), sup('−4'), t_(' N ÷ (6π × 8 × 10'), sup('−4'), t_(' m × 0.209 m s'), sup('−1'), t_(')')])
ink_line(p, Rb(p, 174.8, 4), [t_('η = 0.046 Pa s')])
light_line(p, Rb(p, 174.8, 5), 'Determines radius and gradient, then use of F = 6πηrv (allow 0.044 to 0.048 Pa s).')
tail_value(p, T_(p, 0), [t_('0.046')])

# ---- p23 / Q18(b)(iii) (4): why the heated liquid lets it fall faster ----
p = 22
lines18b3 = [
    [t_('At higher temperature the viscosity will be less.')],
    [t_('F = 6πηrv and r is constant.')],
    [t_('So the drag force is less at a given speed, while the drag needed')],
    [t_('at terminal velocity is unchanged.')],
    [t_('Terminal velocity is greater, and the ball-bearing takes less time')],
    [t_('to fall.')],
]
for i, segs in enumerate(lines18b3):
    ink_line(p, Rb(p, 500.5, i), segs)


# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
