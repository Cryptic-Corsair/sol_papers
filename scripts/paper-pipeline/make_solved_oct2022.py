"""
WPH11/01 October 2022 - solved paper generator.
Layer: original vector QP pages (P71878A) + LXGW WenKai 'ink' aligned to the
printed answer grid.
Answer methodology (house standard, user instruction):
  * 90 percent of every answer is mark-scheme wording (WPH11_01_MS Oct 2022),
    with the scheme's points linked using because / so / and
  * no invented explanations; light-blue lines quote the MS "Or ...",
    allow / accept / ecf notes
  * selective diagram ink where the MS awards it:
      Q12(b)(i) gradient triangle dashed on the F-x graph (60 N at 4.6 mm),
      Q13(b)    W = 400 N arrow added at G on the wheelbarrow diagram,
      Q14(a)    U / W force arrows beside the balloon photo,
      Q17(a)(i) W / U / D force sketch beside the foram photo,
      Q18(a)    completed free-body diagram, three horizontal forces to scale
Space policy: answers fit the printed rows; unused rows stay empty.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-oct-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2022-oct-solved.pdf'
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
# SECTION A - crosses + side reasons (MS: "X is incorrect because ...")
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 1,
     ['the area under a velocity',
      'graph is displacement, so B,',
      'because acceleration is the',
      'gradient, not the area']),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 2,
     ['momentum = mass \u00d7 velocity,',
      'a vector, so C, because',
      'energy, mass and power have',
      'no direction']),
    (1, 60.6, [518.5, 542.5, 566.5, 590.5], 2,
     ['Stokes\u2019 law needs small',
      'spheres at low speed, so C,',
      'because it applies to all',
      'viscosities, not only low ones']),
    (2, 65.1, [542.5, 566.5, 590.5, 614.5], 0,
     ['the velocity gradient equals',
      'the acceleration, so v rises',
      'at a steady rate then falls at',
      'a steady rate, giving A']),
    (3, 60.6, [134.5, 158.5, 182.5, 206.5], 2, None),   # reason placed below the block
    (3, 60.6, [626.5, 650.5, 674.5, 698.5], 1,
     ['stretching follows the upper',
      'loading curve, so the work is',
      'the area under it, Q + R, and',
      'P is not part of that area']),
    (4, 65.1, [374.5, 398.5, 422.5, 446.5], 2,
     ['the resultant is found by',
      'adding X and Y nose to tail,',
      'drawn from the tail of X to',
      'the tip of Y, which is C']),
    (5, 60.6, [338.5, 386.5, 434.5, 470.5], 2,
     ['each spring takes 2F/3 and',
      'extends 2x/3, so the total is',
      '3 \u00d7 \u00bd(2F/3)(2x/3) = 4/3 E,',
      'which gives C']),
    (6, 65.2, [134.5, 170.5, 206.5, 242.5], 0,
     ['equal kinetic energies give',
      'v = \u221a(2KE/m), so the lighter',
      'electron moves faster, at',
      'v\u221a2000, which is A']),
    (6, 65.2, [362.5, 386.5, 422.5, 470.5], 2,
     ['the input power is 25 \u00f7 0.52',
      'and the dissipated rate is',
      'input \u2212 output, so (0.48/0.52)',
      '\u00d7 25, which gives C']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# Q5 reason: option text is long, so place it below the option block
p5 = doc[3]
mcq_reason(p5, 220.0, ['the Young modulus is the ratio of tensile stress to',
                       'tensile strain, so C, because it is not the breaking',
                       'stress or the density of the material.'], x=75)

# =====================================================================
# SECTION B (MS pages 7-16)
# =====================================================================

# ---- p8 / Q11(a) (1): resultant force ----
# MS: the single force that would have the same effect as all the other
# forces acting together
p = 7
ink_line(p, Rb(p, 238, 0), [t_('A resultant force is the single force that would have the same effect')])
ink_line(p, Rb(p, 238, 1), [t_('as all the other forces acting together.')])

# ---- p8 / Q11(b) (2): acceleration of the boat ----
# MS: use of F = ma, a = 2.4e3 / 7.5e3 = 0.32 m s-2
p = 7
ink_line(p, Rb(p, 380, 0), [t_('resultant horizontal force = 5.5 kN \u2212 3.1 kN = 2.4 kN')])
ink_line(p, Rb(p, 380, 1), [t_('F = m a gives 2.4 \u00d7 10'), sup('3'), t_(' = 7.5 \u00d7 10'), sup('3'), t_(' \u00d7 a, so a = 2.4 \u00d7 10'), sup('3'), t_(' \u00f7 7.5 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 380, 2), [t_('a = 0.32 m s'), sup('\u22122')])
tail_value(p, T_(p, 0), [t_('0.32 m s'), sup('\u22122')])

# ---- p8 / Q11(c) (2): output power at terminal velocity ----
# MS: use of P = W/t and dW = Fdx (allow P = Fv), P = 2.6 x 10^4 W
p = 7
ink_line(p, Rb(p, 583, 0), [t_('at terminal velocity the drag balances the engine force, which stays 5.5 kN')])
ink_line(p, Rb(p, 583, 1), [t_('P = F \u0394x \u00f7 t = F v = 5.5 \u00d7 10'), sup('3'), t_(' N \u00d7 4.8 m s'), sup('\u22121')])
ink_line(p, Rb(p, 583, 2), [t_('P = 2.64 \u00d7 10'), sup('4'), t_(' W = 2.6 \u00d7 10'), sup('4'), t_(' W')])
light_line(p, Rb(p, 583, 3), 'allow 2.4 kN or 3.1 kN, which give 1.2 \u00d7 10\u2074 or 1.5 \u00d7 10\u2074 W')
tail_value(p, T_(p, 1), [t_('2.6 \u00d7 10'), sup('4'), t_(' W')])

# ---- p10 / Q12(a) (3): can the wire support 150 N? ----
# MS: sigma = F/A = 3.78 x 10^8 Pa, comparison with 4.20 x 10^8, will not break
p = 9
ink_line(p, Rb(p, 232, 0), [t_('stress when the full 150 N is hung,  \u03c3 = F \u00f7 A = 150 \u00f7 3.97 \u00d7 10'), sup('\u22127')])
ink_line(p, Rb(p, 232, 1), [t_('\u03c3 = 3.78 \u00d7 10'), sup('8'), t_(' Pa')])
ink_line(p, Rb(p, 232, 2), [t_('the breaking stress of constantan is 4.20 \u00d7 10'), sup('8'), t_(' Pa')])
ink_line(p, Rb(p, 232, 3), [t_('3.78 \u00d7 10'), sup('8'), t_(' Pa < 4.20 \u00d7 10'), sup('8'), t_(' Pa, so the wire will not break and can')])
ink_line(p, Rb(p, 232, 4), [t_('support the 150 N weight')])
light_line(p, Rb(p, 232, 5), 'or the maximum force is \u03c3A = 4.20 \u00d7 10\u2078 \u00d7 3.97 \u00d7 10\u207b\u2077 = 167 N > 150 N')

# ---- p11 / Q12(b)(i) (2): stiffness from the graph ----
# MS: gradient of the straight section (ends at 5 mm), k = 1.30 x 10^4 N m-1
p = 10
pg = doc[9]                          # the F-x graph itself is printed on paper p10 (idx 9)
gx0, gy0 = 160.7, 717.1          # graph origin (0 mm, 0 N)
gx1 = 160.7 + 4.60 * 28.34       # 4.6 mm
gy1 = 717.1 - 3 * 56.75          # 60 N
dash(pg, gx0 + 2, gy0 - 6, gx1, gy0 - 6, INK, 0.8)
dash(pg, gx1, gy1, gx1, gy0 - 6, INK, 0.8)
note(pg, 215, 707, '\u0394x = 4.6 mm', color=INK)
note(pg, 216, 556, '\u0394F = 60 N', color=INK)
pg = doc[p]
ink_line(p, Rb(p, 115, 0), [t_('the straight line section ends at about 5 mm, so take the gradient of that')])
ink_line(p, Rb(p, 115, 1), [t_('section,  gradient = \u0394F \u00f7 \u0394x = 60 N \u00f7 4.6 mm = 13.0 N mm'), sup('\u22121')])
ink_line(p, Rb(p, 115, 2), [t_('k = 13.0 N mm'), sup('\u22121'), t_(' = 1.30 \u00d7 10'), sup('4'), t_(' N m'), sup('\u22121')])
light_line(p, Rb(p, 115, 3), 'accept 1.27 to 1.33 \u00d7 10\u2074 N m\u207b\u00b9, with the third s.f. shown')

# ---- p11 / Q12(b)(ii) (2): Young modulus ----
# MS: use of k = EA/x, E = 1.3 x 10^11 Pa (ecf, their value x 1.01 x 10^7)
p = 10
ink_line(p, Rb(p, 383, 0), [t_('rearranging  k = E A \u00f7 x   gives   E = k x \u00f7 A')])
ink_line(p, Rb(p, 383, 1), [t_('E = 1.30 \u00d7 10'), sup('4'), t_(' \u00d7 4.00 \u00f7 3.97 \u00d7 10'), sup('\u22127'), t_(', with k from (b)(i)')])
ink_line(p, Rb(p, 383, 2), [t_('E = 1.3 \u00d7 10'), sup('11'), t_(' Pa')])
light_line(p, Rb(p, 383, 3), 'ecf from (b)(i), their value \u00d7 1.01 \u00d7 10\u2077, with the unit')
tail_value(p, T_(p, 0), [t_('1.3 \u00d7 10'), sup('11'), t_(' Pa')])

# ---- p12 / Q13(a) (3): why P < R ----
# MS: moments equal in size about any point; moment = force x perpendicular
# distance; handle further from CoG than wheel, so smaller force
p = 11
ink_line(p, Rb(p, 366, 0), [t_('the moments due to the force on the wheel and the force on the handle must')])
ink_line(p, Rb(p, 366, 1), [t_('be equal in size about any point, where moment = force \u00d7 perpendicular')])
ink_line(p, Rb(p, 366, 2), [t_('distance')])
ink_line(p, Rb(p, 366, 3), [t_('the handle is further from the centre of gravity than the wheel, so for')])
ink_line(p, Rb(p, 366, 4), [t_('the two moments to be equal the larger distance must have the smaller force')])

# ---- p13 / Q13(b) (4): distance of G from the wheel ----
# MS: weight = 400 N; moment = Fx about a stated point; principle of moments;
# 400 x = 80 x 1.5, x = 0.30 m
p = 12
pg = doc[p]
arrow(pg, 255.2, 252, 255.2, 282, INK, 1.4)          # W added at G, ending at ground level
note(pg, 263, 277, 'W = 400 N', color=INK)
ink_line(p, Rb(p, 350, 0), [t_('the downward weight is the sum of the two upward forces,')])
ink_line(p, Rb(p, 350, 1), [t_('W = 320 N + 80 N = 400 N, acting at G (added to the diagram)')])
ink_line(p, Rb(p, 350, 2), [t_('taking moments about the line of action of the 320 N force, moment = F x')])
ink_line(p, Rb(p, 350, 3), [t_('clockwise moment = W \u00d7 x        anticlockwise moment = 80 \u00d7 1.5')])
ink_line(p, Rb(p, 350, 4), [t_('the principle of moments gives 400 \u00d7 x = 80 \u00d7 1.5, so x = 120 \u00f7 400')])
tail_value(p, T_(p, 0), [t_('0.30 m')])
light_line(p, Rb(p, 350, 5), 'or moments about G, 320 \u00d7 x = 80 \u00d7 (1.5 \u2212 x), which gives x = 0.30 m')

# ---- p14 / Q14(a) (4): resultant force on the released balloon ----
# MS: upthrust = weight of fluid displaced, W = mg, resultant = U - W = 0.5 N
p = 13
pg = doc[p]
arrow(pg, 395, 255, 395, 145, INK, 1.4)              # U up (long)
arrow(pg, 430, 150, 430, 172, INK, 1.4)              # W down (short)
note(pg, 400, 200, 'U', color=INK)
note(pg, 436, 170, 'W', color=INK)
note(pg, 378, 300, 'U > W just after release', color=LIGHT)
ink_line(p, Rb(p, 456, 0), [t_('the upthrust is the weight of air displaced by the balloon,')])
ink_line(p, Rb(p, 456, 1), [t_('U = \u03c1'), sub('air'), t_(' V g = 1.20 \u00d7 5.00 \u00d7 10'), sup('\u22122'), t_(' \u00d7 9.81 = 0.589 N')])
ink_line(p, Rb(p, 456, 2), [t_('the weight is  W = m g = 9.20 \u00d7 10'), sup('\u22123'), t_(' \u00d7 9.81 = 0.090 N')])
ink_line(p, Rb(p, 456, 3), [t_('with the string released there is no tension, so the resultant force is')])
ink_line(p, Rb(p, 456, 4), [t_('U \u2212 W = 0.589 \u2212 0.090 = 0.498 N = 0.5 N, directed vertically upwards')])
tail_value(p, T_(p, 0), [t_('0.5 N')])
light_line(p, Rb(p, 456, 5), 'or the density of the balloon may be found from \u03c1 = m \u00f7 V (0.184 kg m\u207b\u00b3)')

# ---- p15 / Q14(b)* (6): motion of the balloon after release ----
# MS indicative content: initial resultant upward force (U > W, no drag),
# accelerates upwards, drag grows with speed (U, W constant), resultant and
# acceleration decrease, eventually U = W + drag (balanced), constant
# (terminal) velocity upwards
p = 14
lines14b = [
    [t_('immediately after release the upthrust (0.5 N) is greater than the weight')],
    [t_('(0.09 N) and, as the balloon is not yet moving, there is no air resistance')],
    [t_('so there is a resultant upward force and the balloon accelerates upwards,')],
    [t_('so its velocity increases')],
    [t_('the air resistance is initially zero and it increases as the velocity')],
    [t_('increases, always downwards, while U and W stay constant')],
    [t_('the resultant upward force decreases, so the acceleration decreases')],
    [t_('(the balloon still speeds up, but less and less rapidly)')],
    [t_('eventually the air resistance has grown until U = W + air resistance, so')],
    [t_('the resultant force is zero and the forces are balanced')],
    [t_('with no resultant force the balloon continues to move upwards at a')],
    [t_('constant (terminal) velocity')],
]
for i, segs in enumerate(lines14b):
    ink_line(p, Rb(p, 174, i), segs)

# ---- p16 / Q15(a) (3): time to reach the wall ----
# MS: horizontal component by trig, s = ut with a = 0, t = 0.79 s
p = 15
ink_line(p, Rb(p, 403, 0), [t_('horizontal component of the launch velocity,  v'), sub('H'), t_(' = 9.70 \u00d7 cos 49.0\u00b0 = 6.36 m s'), sup('\u22121')])
ink_line(p, Rb(p, 403, 1), [t_('horizontally a = 0, so s = u t + \u00bd a t'), sup('2'), t_(' becomes s = v'), sub('H'), t_(' t')])
ink_line(p, Rb(p, 403, 2), [t_('5.00 = 6.36 \u00d7 t,  so t = 5.00 \u00f7 6.36 = 0.786 s = 0.79 s')])
light_line(p, Rb(p, 403, 3), 'a reverse argument (0.8 \u00d7 6.36 = 5.1 m) scores only 2 of the 3 marks')

# ---- p17 / Q15(b) (4): over the wall? ----
# MS: vertical component by trig, s = ut + 1/2 at^2, s = 2.7 m, 2.72 < 3.00
# so the ball does not go over the wall; or v^2 = u^2 + 2as max height 2.7 m
p = 16
ink_line(p, Rb(p, 112, 0), [t_('vertical component,  v'), sub('V'), t_(' = 9.70 \u00d7 sin 49.0\u00b0 = 7.32 m s'), sup('\u22121'), t_(' upwards')])
ink_line(p, Rb(p, 112, 1), [t_('at the wall (t = 0.786 s from (a)), with up positive and a = \u22129.81 m s'), sup('\u22122'), t_(',')])
ink_line(p, Rb(p, 112, 2), [t_('s = u t + '), HALF, t_(' a t'), sup('2'), t_(' = 7.32 \u00d7 0.786 \u2212 '), HALF, t_(' \u00d7 9.81 \u00d7 (0.786)'), sup('2')])
ink_line(p, Rb(p, 112, 3), [t_('s = 5.75 \u2212 3.03 = 2.72 m = 2.7 m')])
ink_line(p, Rb(p, 112, 4), [t_('2.72 m < 3.00 m, so the ball does not go over the wall, it hits the')])
ink_line(p, Rb(p, 112, 5), [t_('wall below the top')])
light_line(p, Rb(p, 112, 6), 'or v\u00b2 = u\u00b2 + 2as gives a maximum height of 7.32\u00b2 \u00f7 (2 \u00d7 9.81) = 2.7 m < 3.00 m')

# ---- p18 / Q16(a) (2): conservation of momentum ----
# MS: total momentum before = total momentum after, provided no external
# (unbalanced) force acts
p = 17
ink_line(p, Rb(p, 136, 0), [t_('the total momentum before a collision is equal to the total momentum after')])
ink_line(p, Rb(p, 136, 1), [t_('it, so the momentum of the system remains constant')])
ink_line(p, Rb(p, 136, 2), [t_('provided no external (unbalanced) force acts on the system')])

# ---- p18 / Q16(b) (3): is momentum conserved? ----
# MS: p = mv, before 807.5 N s, after 775 N s, 775 != 808 so not conserved
p = 17
ink_line(p, Rb(p, 615, 0), [t_('p = m v gives momentum before = 65 \u00d7 5.5 + 60 \u00d7 7.5 = 807.5 N s')])
ink_line(p, Rb(p, 615, 1), [t_('and momentum after = (65 + 60) \u00d7 6.2 = 775 N s')])
ink_line(p, Rb(p, 615, 2), [t_('807.5 N s \u2260 775 N s, so the momentum after the collision is smaller and')])
ink_line(p, Rb(p, 615, 3), [t_('momentum is not conserved in this collision (as measured)')])
light_line(p, Rb(p, 615, 4), 'if momentum were conserved the speed would be 807.5 \u00f7 125 = 6.5 m s\u207b\u00b9')

# ---- p19 / Q16(c) (2): where does the kinetic energy go? ----
# MS: forces acted between the skaters (or external forces act); work done
# during the collision was dissipated / transferred to thermal energy
p = 18
ink_line(p, Rb(p, 150, 0), [t_('forces acted between the skaters during the collision (B locks his arms')])
ink_line(p, Rb(p, 150, 1), [t_('around A), and external forces such as friction act on the skaters')])
ink_line(p, Rb(p, 150, 2), [t_('the work done by these forces during the collision was not recovered,')])
ink_line(p, Rb(p, 150, 3), [t_('it was dissipated, transferring kinetic energy to thermal energy')])
ink_line(p, Rb(p, 150, 4), [t_('so the total kinetic energy after the collision is much less than before')])

# ---- p20 / Q17(a)(i) (3): viscous drag at terminal velocity ----
# MS: W = mg, Newton's first law (forces balance), D = W - U = 6.91 x 10^-8 N
p = 19
pg = doc[p]
arrow(pg, 490, 245, 490, 305, INK, 1.4)              # W down
arrow(pg, 465, 225, 465, 170, INK, 1.4)              # U up
arrow(pg, 515, 225, 515, 190, INK, 1.4)              # D up
note(pg, 496, 292, 'W', color=INK)
note(pg, 452, 190, 'U', color=INK)
note(pg, 521, 202, 'D', color=INK)
note(pg, 455, 320, 'W = U + D', color=LIGHT)
ink_line(p, Rb(p, 455, 0), [t_('at terminal velocity the forces balance, so by Newton\u2019s first law')])
ink_line(p, Rb(p, 455, 1), [t_('weight = upthrust + viscous drag, which gives D = W \u2212 U')])
ink_line(p, Rb(p, 455, 2), [t_('W = m g = 1.15 \u00d7 10'), sup('\u22128'), t_(' \u00d7 9.81 = 1.13 \u00d7 10'), sup('\u22127'), t_(' N')])
ink_line(p, Rb(p, 455, 3), [t_('D = 1.13 \u00d7 10'), sup('\u22127'), t_(' \u2212 4.37 \u00d7 10'), sup('\u22128'), t_(' = 6.91 \u00d7 10'), sup('\u22128'), t_(' N \u2248 6.9 \u00d7 10'), sup('\u22128'), t_(' N')])

# ---- p21 / Q17(a)(ii) (2): terminal velocity ----
# MS: F = 6 pi eta r v, v = 5.65 x 10-3 = 5.7 x 10-3 m s-1 (ecf)
p = 20
ink_line(p, Rb(p, 150, 0), [t_('Stokes\u2019 law gives D = 6 \u03c0 \u03b7 r v, with r = d \u00f7 2 = 4.6 \u00d7 10'), sup('\u22124'), t_(' m')])
ink_line(p, Rb(p, 150, 1), [t_('v = D \u00f7 (6 \u03c0 \u03b7 r) = 6.91 \u00d7 10'), sup('\u22128'), t_(' \u00f7 (6\u03c0 \u00d7 1.41 \u00d7 10'), sup('\u22123'), t_(' \u00d7 4.6 \u00d7 10'), sup('\u22124'), t_(')')])
ink_line(p, Rb(p, 150, 2), [t_('v = 6.91 \u00d7 10'), sup('\u22128'), t_(' \u00f7 1.223 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 150, 3), [t_('v = 5.65 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121'), t_(' = 5.7 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121'), t_(', with D from (a)(i)')])
tail_value(p, T_(p, 0), [t_('5.7 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])

# ---- p21 / Q17(b) (4): terminal velocity deeper in the sea ----
# MS: viscosity increases so drag increases for a given velocity; density
# increases so upthrust increases; weight constant; terminal velocity reduces
p = 20
lines17b = [
    [t_('as the forams sink the water gets colder, so its viscosity increases and')],
    [t_('the drag force at a given velocity increases, since D = 6 \u03c0 \u03b7 r v')],
    [t_('the water also becomes denser with increasing depth, so the upthrust')],
    [t_('U = \u03c1 V g increases for the same volume of seawater displaced')],
    [t_('the weight W of a foram remains constant')],
    [t_('at terminal velocity W = U + D, so with U and D both larger than before,')],
    [t_('the forces balance at a lower speed, where D reaches the value W \u2212 U sooner')],
    [t_('so the terminal velocity reduces as they sink deeper into the sea')],
]
for i, segs in enumerate(lines17b):
    ink_line(p, Rb(p, 371, i), segs)

# ---- p22 / Q18(a) (4): complete the free-body diagram ----
# MS: truck force left 1.2e5, air resistance left 3.0e4, rails force right
# 1.5e5, left total arrow length equals right (to scale)
p = 21
pg = doc[p]
DOT = (246.9, 404.3)                 # engine as a point (printed dot)
arrow(pg, DOT[0] + 7, DOT[1], DOT[0] + 157, DOT[1], INK, 1.4)     # rails: 1.5e5 -> 150 pt
arrow(pg, DOT[0] - 7, DOT[1], DOT[0] - 127, DOT[1], INK, 1.4)     # truck: 1.2e5 -> 120 pt
arrow(pg, DOT[0] - 7, 434, DOT[0] - 37, 434, INK, 1.4)            # air: 3.0e4 -> 30 pt
note(pg, 128, 396, 'force from truck', color=INK)
note(pg, 130, 418, '1.2 \u00d7 10\u2075 N', color=INK)
note(pg, 296, 396, 'force from rails', color=INK)
note(pg, 300, 418, '1.5 \u00d7 10\u2075 N', color=INK)
note(pg, 100, 447, 'air resistance  3.0 \u00d7 10\u2074 N', color=INK)
note(pg, 75, 520, 'arrow lengths to one scale, 30 pt for 3.0 \u00d7 10\u2074 N, and 1.2 \u00d7 10\u2075 + 3.0 \u00d7 10\u2074 =')
note(pg, 75, 532, '1.5 \u00d7 10\u2075 N, so the two left arrows together balance the right arrow')

# ---- p23 / Q18(b) (5): weight and normal force are not a 3rd-law pair ----
# MS: N3 pair = equal magnitude, opposite directions, same type, different
# bodies; these two act on the same body (engine); one gravitational, one contact
p = 22
lines18b = [
    [t_('a Newton\u2019s third law pair is two forces of equal magnitude acting in')],
    [t_('opposite directions, of the same type, acting on two different bodies')],
    [t_('the weight and the normal contact force both act on the same body (the')],
    [t_('engine), so they cannot be a third-law pair')],
    [t_('they are also different types of force, one is gravitational and the other')],
    [t_('is a contact force')],
    [t_('the third-law partner of the weight is the gravitational pull of the')],
    [t_('engine on the Earth')],
]
for i, segs in enumerate(lines18b):
    ink_line(p, Rb(p, 164, i), segs)

# ---- p24 / Q19(a) (2): work done by the cyclist ----
# MS: dW = F dx = 150 x 215 = 3.2 x 10^4 J (no cos 4 deg)
p = 23
ink_line(p, Rb(p, 332, 0), [t_('the 150 N force and the 215 m displacement are both along the slope, so')])
ink_line(p, Rb(p, 332, 1), [t_('\u0394W = F \u0394x = 150 \u00d7 215 = 3.23 \u00d7 10'), sup('4'), t_(' J = 3.2 \u00d7 10'), sup('4'), t_(' J')])
light_line(p, Rb(p, 332, 2), 'do not use cos 4\u00b0, since F and \u0394x are already along the slope')

# ---- p24 / Q19(b)(i) (4): work done against air resistance ----
# MS: dh by trig = 15.0 m, dEgrav = mg dh = 1.32e4, total = gravity + air,
# 3.20e4 - 1.32e4 = 1.88e4 J (ecf)
p = 23
pg = doc[p]
dash(pg, 452.7, 156, 452.7, 223.8, LIGHT, 0.8)       # height gained on the slope
note(pg, 458, 192, '\u0394h = 15.0 m', color=LIGHT)
ink_line(p, Rb(p, 531, 0), [t_('height gained,  \u0394h = 215 \u00d7 sin 4.0\u00b0 = 15.0 m')])
ink_line(p, Rb(p, 531, 1), [t_('work done against gravity,  \u0394E'), sub('grav'), t_(' = m g \u0394h = 90 \u00d7 9.81 \u00d7 15.0 = 1.32 \u00d7 10'), sup('4'), t_(' J')])
ink_line(p, Rb(p, 531, 2), [t_('the total work done from (a) is the work against gravity plus the work')])
ink_line(p, Rb(p, 531, 3), [t_('against air resistance,  so W'), sub('air'), t_(' = 3.20 \u00d7 10'), sup('4'), t_(' \u2212 1.32 \u00d7 10'), sup('4'), t_(' = 1.88 \u00d7 10'), sup('4'), t_(' J')])
tail_value(p, T_(p, 0), [t_('1.9 \u00d7 10'), sup('4'), t_(' J')])
light_line(p, Rb(p, 531, 4), 'allow ecf from (a), the show that value 3 \u00d7 10\u2074 J gives 1.68 \u00d7 10\u2074 J')

# ---- p25 / Q19(b)(ii) (1): assumption ----
# MS: frictional forces in the bearings are negligible (so gravity and air
# resistance are the only significant forces opposing the motion)
p = 24
ink_line(p, Rb(p, 126, 0), [t_('the frictional forces in the bearings of the bicycle are negligible, so')])
ink_line(p, Rb(p, 126, 1), [t_('gravity and air resistance are the only significant forces opposing the motion')])

# ---- p25 / Q19(c) (2): speed on the horizontal road ----
# MS: no work done against gravity (all against air resistance), so speed
# increases
p = 24
ink_line(p, Rb(p, 263, 0), [t_('on the horizontal road there is no work done against the force of gravity,')])
ink_line(p, Rb(p, 263, 1), [t_('so all the work is done against air resistance')])
ink_line(p, Rb(p, 263, 2), [t_('there is then a resultant forward force, so the speed of the cyclist')])
ink_line(p, Rb(p, 263, 3), [t_('increases')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks =', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size =', os.path.getsize(OUT))
