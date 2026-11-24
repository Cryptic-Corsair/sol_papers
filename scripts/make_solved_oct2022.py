"""
WPH11/01 October 2022 - solved paper generator.
Layer: original vector QP pages (P71878A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same quality standard as June 2022 / Jan 2023).
  * coherent, linked worked solutions (principle -> equation -> substitution -> result)
  * explicit cross-part links ("k from (b)(i)", "D from (a)(i)", "t from (a)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q12(b)(i) gradient triangle dashed on the F-x graph (60 N at 4.6 mm),
      Q13(b)    W = 400 N arrow added at G on the wheelbarrow diagram + x bracket,
      Q14(a)    U / W force arrows beside the balloon photo,
      Q17(a)(i) W / U / D force sketch beside the foram photo (terminal-velocity balance),
      Q18(a)    completed free-body diagram: three horizontal forces, lengths to scale.
Space policy: answers are never shortened; every part fits its printed space,
with light notes in the spare rows where needed.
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
# SECTION A - crosses + side reasons (MS pages 6)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [182.5, 206.5, 230.5, 254.5], 1,
     ['area under a velocity\u2013time',
      'graph gives displacement.']),
    (1, 60.6, [338.5, 362.5, 386.5, 410.5], 2,
     ['momentum = mass \u00d7 velocity:',
      'a vector; energy, mass and',
      'power are scalars.']),
    (1, 60.6, [518.5, 542.5, 566.5, 590.5], 2,
     ['Stokes\u2019 law: small spheres',
      'at low speed (laminar flow);',
      'any viscosity value.']),
    (2, 65.1, [542.5, 566.5, 590.5, 614.5], 0,
     ['v rises while a > 0, peaks',
      'where a = 0, then falls:',
      'curve A.']),
    (3, 60.6, [134.5, 158.5, 182.5, 206.5], 2, None),   # reason placed below the block
    (3, 60.6, [626.5, 650.5, 674.5, 698.5], 1,
     ['stretching follows the upper',
      '(loading) curve: area under',
      'it = Q + R.']),
    (4, 65.1, [374.5, 398.5, 422.5, 446.5], 2,
     ['Y joined to the tip of X;',
      'resultant runs from the tail',
      'of X to the tip of Y \u2014 C.']),
    (5, 60.6, [338.5, 386.5, 434.5, 470.5], 2,
     ['each spring takes 2F/3 and',
      'extends 2x/3, so the total is',
      '3 \u00d7 \u00bd(2F/3)(2x/3) = 4/3 E.']),
    (6, 65.2, [134.5, 170.5, 206.5, 242.5], 0,
     ['equal K.E.:  v = \u221a(2KE/m);',
      'smaller mass \u2192 larger speed:',
      'v\u2091 = v \u00d7 \u221a2000.']),
    (6, 65.2, [362.5, 386.5, 422.5, 470.5], 2,
     ['dissipated rate = P\u1d62\u2099 \u2212 P\u2092\u1d64\u209c',
      '= 25/0.52 \u2212 25',
      '= (0.48/0.52) \u00d7 25 \u2192 C.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# Q5 reason: option text is long, so place it below the option block
p5 = doc[3]
mcq_reason(p5, 220.0, ['Young modulus = tensile stress \u00f7 tensile strain;',
                       'a large value means a very stiff wire.'], x=75)

# =====================================================================
# SECTION B (MS pages 7-16)
# =====================================================================

# ---- p8 / Q11(a) (1): resultant force ----
p = 7
ink_line(p, Rb(p, 238, 0), [t_('A resultant force is the single force that would have the same effect')])
ink_line(p, Rb(p, 238, 1), [t_('as all the individual forces acting on an object added together.')])

# ---- p8 / Q11(b) (2): acceleration of the boat ----
p = 7
ink_line(p, Rb(p, 380, 0), [t_('Resultant horizontal force = 5.5 kN \u2212 3.1 kN = 2.4 kN = 2.4 \u00d7 10'), sup('3'), t_(' N')])
ink_line(p, Rb(p, 380, 1), [t_('\u03a3F = m a   \u2192   a = \u03a3F \u00f7 m = 2.4 \u00d7 10'), sup('3'), t_(' \u00f7 7.5 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 380, 2), [t_('a = 0.32 m s'), sup('\u22122')])
tail_value(p, T_(p, 0), [t_('0.32 m s'), sup('\u22122')])

# ---- p8 / Q11(c) (2): output power at terminal velocity ----
p = 7
ink_line(p, Rb(p, 583, 0), [t_('At terminal velocity the drag balances the engine force, which stays 5.5 kN.')])
ink_line(p, Rb(p, 583, 1), [t_('P = F v = 5.5 \u00d7 10'), sup('3'), t_(' N \u00d7 4.8 m s'), sup('\u22121')])
ink_line(p, Rb(p, 583, 2), [t_('P = 2.64 \u00d7 10'), sup('4'), t_(' W')])
light_line(p, Rb(p, 583, 3), 'Or P = W/t with \u0394W = F\u0394x; 2.4 kN or 3.1 kN slip gives e.c.f. 1.2 or 1.5 \u00d7 10\u2074 W.')
tail_value(p, T_(p, 1), [t_('2.6 \u00d7 10'), sup('4'), t_(' W')])

# ---- p10 / Q12(a) (3): can the wire support 150 N? ----
p = 9
ink_line(p, Rb(p, 232, 0), [t_('Stress when the full 150 N is hung:  \u03c3 = F \u00f7 A')])
ink_line(p, Rb(p, 232, 1), [t_('\u03c3 = 150 \u00f7 3.97 \u00d7 10'), sup('\u22127'), t_(' = 3.78 \u00d7 10'), sup('8'), t_(' Pa')])
ink_line(p, Rb(p, 232, 2), [t_('The breaking stress of constantan is 420 MPa = 4.20 \u00d7 10'), sup('8'), t_(' Pa.')])
ink_line(p, Rb(p, 232, 3), [t_('3.78 \u00d7 10'), sup('8'), t_(' Pa < 4.20 \u00d7 10'), sup('8'), t_(' Pa, so the wire would not break:')])
ink_line(p, Rb(p, 232, 4), [t_('it can support the 150 N weight.')])
light_line(p, Rb(p, 232, 5), 'Or: maximum force = \u03c3A = 4.20 \u00d7 10\u2078 \u00d7 3.97 \u00d7 10\u207b\u2077 = 167 N > 150 N.')

# ---- p11 / Q12(b)(i) (2): stiffness from the graph ----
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
ink_line(p, Rb(p, 115, 0), [t_('The wire is linear up to about 5 mm. Using the triangle shown on the graph:')])
ink_line(p, Rb(p, 115, 1), [t_('gradient = \u0394F \u00f7 \u0394x = 60 N \u00f7 4.6 mm = 13.0 N mm'), sup('\u22121')])
ink_line(p, Rb(p, 115, 2), [t_('k = 13.0 N mm'), sup('\u22121'), t_(' = 13.0 \u00d7 10'), sup('3'), t_(' N m'), sup('\u22121')])
light_line(p, Rb(p, 115, 3), 'Accept (1.27 \u2013 1.33) \u00d7 10\u2074 N m\u207b\u00b9; 3 s.f. needed for the "show that".')

# ---- p11 / Q12(b)(ii) (2): Young modulus ----
p = 10
ink_line(p, Rb(p, 383, 0), [t_('Rearranging  k = E A \u00f7 x :    E = k x \u00f7 A')])
ink_line(p, Rb(p, 383, 1), [t_('E = 1.30 \u00d7 10'), sup('4'), t_(' \u00d7 4.00 \u00f7 3.97 \u00d7 10'), sup('\u22127'), t_('   (k from (b)(i))')])
ink_line(p, Rb(p, 383, 2), [t_('E = 1.31 \u00d7 10'), sup('11'), t_(' Pa')])
light_line(p, Rb(p, 383, 3), 'e.c.f.: any (b)(i) value \u00d7 1.01 \u00d7 10\u2077.')
tail_value(p, T_(p, 0), [t_('1.3 \u00d7 10'), sup('11'), t_(' Pa')])

# ---- p12 / Q13(a) (3): why P < R ----
p = 11
ink_line(p, Rb(p, 366, 0), [t_('The wheelbarrow is in equilibrium, so the moments about G must balance:')])
ink_line(p, Rb(p, 366, 1), [t_('moment of P about G = moment of R about G, where')])
ink_line(p, Rb(p, 366, 2), [t_('moment = force \u00d7 perpendicular distance from the line of action to G.')])
ink_line(p, Rb(p, 366, 3), [t_('The handle is further from G than the wheel is, so P acts at a larger')])
ink_line(p, Rb(p, 366, 4), [t_('perpendicular distance than R. For the two moments to be equal in size,')])
ink_line(p, Rb(p, 366, 5), [t_('the larger distance must have the smaller force \u2014 so P is less than R.')])

# ---- p13 / Q13(b) (4): distance of G from the wheel ----
p = 12
pg = doc[p]
arrow(pg, 255.2, 252, 255.2, 282, INK, 1.4)          # W added at G, ending at ground level
note(pg, 263, 277, 'W = 400 N', color=INK)
ink_line(p, Rb(p, 350, 0), [t_('The downward weight is the sum of the two upward forces')])
ink_line(p, Rb(p, 350, 1), [t_('W = 320 N + 80 N = 400 N, acting at G (added to the diagram).')])
ink_line(p, Rb(p, 350, 2), [t_('Taking moments about the centre of the wheel (line of action of R):')])
ink_line(p, Rb(p, 350, 3), [t_('clockwise moment = W \u00d7 x        anticlockwise moment = P \u00d7 1.5')])
ink_line(p, Rb(p, 350, 4), [t_('Principle of moments:  400 \u00d7 x = 80 \u00d7 1.5   \u2192   x = 120 \u00f7 400')])
tail_value(p, T_(p, 0), [t_('0.30 m')])
light_line(p, Rb(p, 350, 5), 'Or moments about G: 320 \u00d7 x = 80 \u00d7 (1.5 \u2212 x), which gives x = 0.30 m.')

# ---- p14 / Q14(a) (4): resultant force on the released balloon ----
p = 13
pg = doc[p]
arrow(pg, 395, 255, 395, 145, INK, 1.4)              # U up (long)
arrow(pg, 430, 150, 430, 172, INK, 1.4)              # W down (short)
note(pg, 400, 200, 'U', color=INK)
note(pg, 436, 170, 'W', color=INK)
note(pg, 378, 300, 'U > W just after release', color=LIGHT)
ink_line(p, Rb(p, 456, 0), [t_('Upthrust = weight of air displaced by the balloon:')])
ink_line(p, Rb(p, 456, 1), [t_('U = \u03c1'), sub('air'), t_(' V g = 1.20 \u00d7 5.00 \u00d7 10'), sup('\u22122'), t_(' \u00d7 9.81 = 0.589 N')])
ink_line(p, Rb(p, 456, 2), [t_('Weight:  W = m g = 9.20 \u00d7 10'), sup('\u22123'), t_(' \u00d7 9.81 = 0.090 N')])
ink_line(p, Rb(p, 456, 3), [t_('With the string released there is no tension, so the resultant force is')])
ink_line(p, Rb(p, 456, 4), [t_('U \u2212 W = 0.589 \u2212 0.090 = 0.498 N, directed vertically upwards.')])
tail_value(p, T_(p, 0), [t_('0.5 N')])
light_line(p, Rb(p, 456, 5), 'The helium is included in the 9.20 \u00d7 10\u207b\u00b3 kg (balloon and string).')

# ---- p15 / Q14(b)* (6): motion of the balloon after release ----
p = 14
lines14b = [
    [t_('Immediately after release the upthrust (0.5 N) is greater than the weight')],
    [t_('(0.09 N) and, as the balloon is not yet moving, there is no air resistance.')],
    [t_('There is therefore a resultant upward force, so the balloon accelerates')],
    [t_('upwards and its velocity increases.')],
    [t_('As the balloon moves faster, the air resistance on it grows \u2014 always')],
    [t_('downwards, while U and W stay constant.')],
    [t_('The resultant upward force gets smaller, so the acceleration decreases')],
    [t_('(the balloon still speeds up, but less and less rapidly).')],
    [t_('Eventually the air resistance has grown until U = W + air resistance:')],
    [t_('the resultant force is zero.')],
    [t_('With no resultant force, the balloon continues to move upwards at a')],
    [t_('constant (terminal) velocity.')],
]
for i, segs in enumerate(lines14b):
    ink_line(p, Rb(p, 174, i), segs)

# ---- p16 / Q15(a) (3): time to reach the wall ----
p = 15
ink_line(p, Rb(p, 403, 0), [t_('Horizontal component of the launch velocity:  v'), sub('H'), t_(' = 9.70 \u00d7 cos 49.0\u00b0')])
ink_line(p, Rb(p, 403, 1), [t_('v'), sub('H'), t_(' = 6.36 m s'), sup('\u22121')])
ink_line(p, Rb(p, 403, 2), [t_('Horizontally a = 0, so s = v'), sub('H'), t_(' t :   5.00 = 6.36 \u00d7 t')])
ink_line(p, Rb(p, 403, 3), [t_('t = 5.00 \u00f7 6.36 = 0.786 s')])
light_line(p, Rb(p, 403, 4), 'Reverse working (0.8 \u00d7 6.36 = 5.1 m) scores only 2 of the 3 marks.')

# ---- p17 / Q15(b) (4): over the wall? ----
p = 16
ink_line(p, Rb(p, 112, 0), [t_('Vertical component:  v'), sub('V'), t_(' = 9.70 \u00d7 sin 49.0\u00b0 = 7.32 m s'), sup('\u22121'), t_(' upwards')])
ink_line(p, Rb(p, 112, 1), [t_('At the wall (t = 0.786 s from (a)), with up positive and a = \u22129.81 m s'), sup('\u22122'), t_(':')])
ink_line(p, Rb(p, 112, 2), [t_('s = u t + '), HALF, t_(' a t'), sup('2'), t_(' = 7.32 \u00d7 0.786 \u2212 '), HALF, t_(' \u00d7 9.81 \u00d7 (0.786)'), sup('2')])
ink_line(p, Rb(p, 112, 3), [t_('s = 5.75 \u2212 3.03 = 2.72 m')])
ink_line(p, Rb(p, 112, 4), [t_('2.72 m < 3.00 m, so the ball does not go over the wall \u2014 it hits the')])
ink_line(p, Rb(p, 112, 5), [t_('wall below the top.')])
light_line(p, Rb(p, 112, 6), 'Or v\u00b2 = u\u00b2 + 2as: maximum height = 7.32\u00b2 \u00f7 (2 \u00d7 9.81) = 2.73 m < 3.00 m.')

# ---- p18 / Q16(a) (2): conservation of momentum ----
p = 17
ink_line(p, Rb(p, 136, 0), [t_('The total momentum before an interaction (e.g. a collision) is equal to')])
ink_line(p, Rb(p, 136, 1), [t_('the total momentum after it \u2014 the momentum of the system is conserved \u2014')])
ink_line(p, Rb(p, 136, 2), [t_('provided no external (unbalanced) force acts on the system.')])

# ---- p18 / Q16(b) (3): is momentum conserved? ----
p = 17
ink_line(p, Rb(p, 615, 0), [t_('Momentum before = 65 \u00d7 5.5 + 60 \u00d7 7.5 = 357.5 + 450 = 807.5 N s')])
ink_line(p, Rb(p, 615, 1), [t_('Momentum after = (65 + 60) \u00d7 6.2 = 125 \u00d6 6.2 = 775 N s')])
ink_line(p, Rb(p, 615, 2), [t_('807.5 N s \u2260 775 N s: the momentum after the collision is smaller, so')])
ink_line(p, Rb(p, 615, 3), [t_('momentum is not conserved in this collision (as measured).')])
light_line(p, Rb(p, 615, 4), 'If momentum were conserved the speed would be 807.5 \u00f7 125 = 6.5 m s\u207b\u00b9.')
light_line(p, Rb(p, 615, 5), 'The gap (\u2248 4%) is small \u2014 friction/air resistance during the collision explains it.')

# ---- p19 / Q16(c) (2): where does the kinetic energy go? ----
p = 18
ink_line(p, Rb(p, 150, 0), [t_('During the collision the skaters exert forces on each other (B locks his')])
ink_line(p, Rb(p, 150, 1), [t_('arms around A), and those forces do work as the skaters move together.')])
ink_line(p, Rb(p, 150, 2), [t_('This work is not returned as kinetic energy: it is dissipated,')])
ink_line(p, Rb(p, 150, 3), [t_('transferring energy to thermal energy (and sound) \u2014 so the total')])
ink_line(p, Rb(p, 150, 4), [t_('kinetic energy after the collision is much less than before.')])

# ---- p20 / Q17(a)(i) (3): viscous drag at terminal velocity ----
p = 19
pg = doc[p]
arrow(pg, 490, 245, 490, 305, INK, 1.4)              # W down
arrow(pg, 465, 225, 465, 170, INK, 1.4)              # U up
arrow(pg, 515, 225, 515, 190, INK, 1.4)              # D up
note(pg, 496, 292, 'W', color=INK)
note(pg, 452, 190, 'U', color=INK)
note(pg, 521, 202, 'D', color=INK)
note(pg, 455, 320, 'W = U + D', color=LIGHT)
ink_line(p, Rb(p, 455, 0), [t_('At terminal velocity the forces balance (Newton\u2019s first law), so')])
ink_line(p, Rb(p, 455, 1), [t_('weight = upthrust + viscous drag   \u2192   D = W \u2212 U')])
ink_line(p, Rb(p, 455, 2), [t_('W = m g = 1.15 \u00d7 10'), sup('\u22128'), t_(' \u00d7 9.81 = 1.128 \u00d7 10'), sup('\u22127'), t_(' N')])
ink_line(p, Rb(p, 455, 3), [t_('D = 1.128 \u00d7 10'), sup('\u22127'), t_(' \u2212 4.37 \u00d7 10'), sup('\u22128'), t_(' = 6.91 \u00d7 10'), sup('\u22128'), t_(' N')])
light_line(p, Rb(p, 455, 4), 'Keep 3 s.f. in a "show that": 6.91 \u00d7 10\u207b\u2078 \u2248 7 \u00d7 10\u207b\u2078 N, as stated.')

# ---- p21 / Q17(a)(ii) (2): terminal velocity ----
p = 20
ink_line(p, Rb(p, 150, 0), [t_('Stokes\u2019 law:  D = 6 \u03c0 \u03b7 r v ,  with r = d \u00f7 2 = 4.6 \u00d7 10'), sup('\u22124'), t_(' m')])
ink_line(p, Rb(p, 150, 1), [t_('v = D \u00f7 (6 \u03c0 \u03b7 r) = 6.91 \u00d7 10'), sup('\u22128'), t_(' \u00f7 (6\u03c0 \u00d7 1.41 \u00d7 10'), sup('\u22123'), t_(' \u00d7 4.6 \u00d7 10'), sup('\u22124'), t_(')')])
ink_line(p, Rb(p, 150, 2), [t_('v = 6.91 \u00d7 10'), sup('\u22128'), t_(' \u00f7 1.223 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 150, 3), [t_('v = 5.65 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121'), t_('   (D from (a)(i))')])
tail_value(p, T_(p, 0), [t_('5.7 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])

# ---- p21 / Q17(b) (4): terminal velocity deeper in the sea ----
p = 20
lines17b = [
    [t_('As the forams sink the water gets colder, so its viscosity increases:')],
    [t_('at any given speed the viscous drag D = 6 \u03c0 \u03b7 r v is larger, because')],
    [t_('\u03b7 is larger. The water also becomes denser, so the upthrust')],
    [t_('U = \u03c1 V g is larger for the same volume of seawater displaced.')],
    [t_('The weight W of a foram stays constant.')],
    [t_('At terminal velocity W = U + D. With U and D both larger than before,')],
    [t_('the forces balance at a lower speed: D reaches the value W \u2212 U sooner.')],
    [t_('So the terminal velocity of the forams decreases as they sink deeper')],
    [t_('into the sea.')],
]
for i, segs in enumerate(lines17b):
    ink_line(p, Rb(p, 371, i), segs)
light_line(p, Rb(p, 371, 9), '(Slower sinking also keeps the flow laminar, so Stokes\u2019 law still applies.)')

# ---- p22 / Q18(a) (4): complete the free-body diagram ----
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
note(pg, 75, 520, 'arrow lengths to one scale (30 pt : 3.0 \u00d7 10\u2074 N): 1.2 \u00d7 10\u2075 + 3.0 \u00d7 10\u2074 =')
note(pg, 75, 532, '1.5 \u00d7 10\u2075 N \u2014 the two left arrows together balance the right arrow.')

# ---- p23 / Q18(b) (5): weight and normal force are not a 3rd-law pair ----
p = 22
lines18b = [
    [t_('A Newton\u2019s third-law pair is two forces of equal magnitude acting in')],
    [t_('opposite directions, of the same type, acting on two different bodies.')],
    [t_('The weight and the normal contact force both act on the SAME body (the')],
    [t_('engine), so they cannot be a third-law pair.')],
    [t_('They are also different types of force: the weight is a gravitational')],
    [t_('force, while the normal contact force is a contact (electromagnetic)')],
    [t_('force.')],
    [t_('The third-law partner of the weight is the gravitational pull of the')],
    [t_('engine on the Earth; the partner of the normal contact force is the')],
    [t_('equal downward push of the engine on the rails.')],
]
for i, segs in enumerate(lines18b):
    ink_line(p, Rb(p, 164, i), segs)

# ---- p24 / Q19(a) (2): work done by the cyclist ----
p = 23
ink_line(p, Rb(p, 332, 0), [t_('The 150 N force and the 215 m displacement are both along the slope, so')])
ink_line(p, Rb(p, 332, 1), [t_('\u0394W = F \u0394x = 150 \u00d7 215 = 3.225 \u00d7 10'), sup('4'), t_(' J')])
light_line(p, Rb(p, 332, 2), '3.225 \u00d7 10\u2074 \u2248 3 \u00d7 10\u2074 J, as stated. (No cos 4\u00b0: F and s are already along the slope.)')

# ---- p24 / Q19(b)(i) (4): work done against air resistance ----
p = 23
pg = doc[p]
dash(pg, 452.7, 156, 452.7, 223.8, LIGHT, 0.8)       # height gained on the slope
note(pg, 458, 192, '\u0394h = 15.0 m', color=LIGHT)
ink_line(p, Rb(p, 531, 0), [t_('Height gained:  \u0394h = 215 \u00d7 sin 4.0\u00b0 = 15.0 m')])
ink_line(p, Rb(p, 531, 1), [t_('Work done against gravity:  \u0394E'), sub('grav'), t_(' = m g \u0394h = 90 \u00d7 9.81 \u00d7 15.0')])
ink_line(p, Rb(p, 531, 2), [t_('\u0394E'), sub('grav'), t_(' = 1.32 \u00d7 10'), sup('4'), t_(' J')])
ink_line(p, Rb(p, 531, 3), [t_('Total work from (a) = work against gravity + work against air resistance')])
ink_line(p, Rb(p, 531, 4), [t_('W'), sub('air'), t_(' = 3.20 \u00d7 10'), sup('4'), t_(' \u2212 1.32 \u00d7 10'), sup('4'), t_(' = 1.88 \u00d7 10'), sup('4'), t_(' J')])
tail_value(p, T_(p, 0), [t_('1.9 \u00d7 10'), sup('4'), t_(' J')])
light_line(p, Rb(p, 531, 5), 'e.c.f. from (a); the "show that" value 3 \u00d7 10\u2074 J gives 1.68 \u00d7 10\u2074 J.')

# ---- p25 / Q19(b)(ii) (1): assumption ----
p = 24
ink_line(p, Rb(p, 126, 0), [t_('The frictional forces in the bearings of the bicycle are negligible, so')])
ink_line(p, Rb(p, 126, 1), [t_('the only work done is against gravity and air resistance.')])

# ---- p25 / Q19(c) (2): speed on the horizontal road ----
p = 24
ink_line(p, Rb(p, 263, 0), [t_('On the horizontal road there is no component of gravity opposing the')])
ink_line(p, Rb(p, 263, 1), [t_('motion, so no work is done against gravity (all work goes against air')])
ink_line(p, Rb(p, 263, 2), [t_('resistance). The same forward force now gives a resultant forward force,')])
ink_line(p, Rb(p, 263, 3), [t_('so the speed of the cyclist increases.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size:', os.path.getsize(OUT))
