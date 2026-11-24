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
# SECTION A - crosses + side reasons (MS pages 4-5)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [230.5, 254.5, 278.5, 302.5], 0,
     ['energy and time are scalars;',
      'momentum is a vector: row A.']),
    (1, 60.6, [398.5, 422.5, 446.5, 470.5], 0,
     ['p = m v = kg m s\u207b\u00b9 (= N s);',
      'B is a force, C acceleration,',
      'D is N s\u207b\u00b9 \u2014 only A fits.']),
    (1, 60.6, [554.5, 578.5, 614.5, 638.5], 1,
     ['past the elastic limit the wire',
      'stays stretched out: B.',
      '']),
    (2, 65.1, [362.5, 386.5, 410.5, 434.5], 2,
     ['s \u221d t\u00b2 for free fall: gradient',
      '(velocity) grows from zero \u2014',
      'the steepening curve, C.']),
    (2, 65.1, [554.5, 578.5, 602.5, 626.5], 2,
     ['GPE rises as work is done',
      'against gravity; the extra',
      'speed is kinetic energy.']),
    (3, 60.6, [134.5, 158.5, 182.5, 206.5], 0,
     ['E \u221d v\u00b2  \u2192  v \u221d \u221aE: doubling',
      'E multiplies v by \u221a2.']),
    (3, 60.6, [338.5, 374.5, 410.5, 446.5], 0,
     ['efficiency = useful \u00f7 total =',
      '2.1 \u00f7 (2.1 + 3.4): option A.']),
    (3, 60.6, [650.5, 674.5, 698.5, 722.5], 0,
     ['\u0394x \u221d x \u00f7 d\u00b2: halving x AND d',
      'doubles \u0394x \u2014 row A.']),
    (4, 65.1, [314.5, 338.5, 362.5, 386.5], 3,
     ['in equilibrium the three force',
      'vectors sum to zero \u2014 D.']),
    (4, 65.1, [638.5, 662.5, 686.5, 710.5], 1,
     ['W = F cos40\u00b0 \u00d7 d',
      '= 30 \u00d7 cos40\u00b0 \u00d7 5 = 115 J: B.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 6-14)
# =====================================================================

# ---- p6 / Q11(a) (3): initial acceleration of the rocket ----
p = 5
ink_line(p, Rb(p, 403.7, 0), [t_('Weight of the rocket:  W = m g = 5.0 \u00d7 10'), sup('6'), t_(' \u00d7 9.81 = 4.91 \u00d7 10'), sup('7'), t_(' N')])
ink_line(p, Rb(p, 403.7, 1), [t_('Resultant upward force:  \u03a3F = 7.3 \u00d7 10'), sup('7'), t_(' \u2212 4.91 \u00d7 10'), sup('7'), t_(' = 2.39 \u00d7 10'), sup('7'), t_(' N')])
ink_line(p, Rb(p, 403.7, 2), [t_('\u03a3F = m a   \u2192   a = \u03a3F \u00f7 m = 2.39 \u00d7 10'), sup('7'), t_(' \u00f7 5.0 \u00d7 10'), sup('6')])
ink_line(p, Rb(p, 403.7, 3), [t_('a = 4.78 m s'), sup('\u22122')])
light_line(p, Rb(p, 403.7, 4), 'Both W = mg and F = ma must be quoted for the first two marks.')
tail_value(p, T_(p, 0), [t_('4.8 m s'), sup('\u22122')])

# ---- p6 / Q11(b) (1): why the acceleration increases ----
p = 5
ink_line(p, Rb(p, 639.3, 0), [t_('The rocket burns fuel, so its mass decreases while the thrust stays')])
ink_line(p, Rb(p, 639.3, 1), [t_('roughly the same: the resultant force per unit mass increases.')])

# ---- p7 / Q12(a) (2): principle of conservation of momentum ----
p = 6
ink_line(p, Rb(p, 292.5, 0), [t_('The total momentum of the system before the collision is equal to')])
ink_line(p, Rb(p, 292.5, 1), [t_('the total momentum after it (momentum stays constant), provided')])
ink_line(p, Rb(p, 292.5, 2), [t_('no external resultant force acts on the system.')])

# ---- p7 / Q12(b)(i) (2): are the results consistent with the law? ----
p = 6
ink_line(p, Rb(p, 490.9, 0), [t_('Momentum before = m v (only glider A moves). After the collision the')])
ink_line(p, Rb(p, 490.9, 1), [t_('gliders move together: mass = 2m and velocity = v \u00f7 2, so momentum')])
ink_line(p, Rb(p, 490.9, 2), [t_('after = 2m \u00d7 v \u00f7 2 = m v \u2014 the same as before the collision.')])
light_line(p, Rb(p, 490.9, 3), 'Doubling the moving mass exactly cancels halving the velocity: law obeyed.')

# ---- p7 / Q12(b)(ii) (2): why the magnetic forces do not matter ----
p = 6
ink_line(p, Rb(p, 655.6, 0), [t_('The magnetic forces on the two gliders are equal in size and opposite')])
ink_line(p, Rb(p, 655.6, 1), [t_('in direction \u2014 a Newton\u2019s-third-law pair \u2014 so they are internal to')])
ink_line(p, Rb(p, 655.6, 2), [t_('the system of both gliders: one glider gains exactly the momentum')])
ink_line(p, Rb(p, 655.6, 3), [t_('the other loses, and the total momentum of the system is unchanged.')])

# ---- p8 / Q13(a)(i) (2): show t is about 0.7 s ----
p = 7
ink_line(p, Rb(p, 304.9, 0), [t_('The ball is projected horizontally, so vertically u = 0 and a = g:')])
ink_line(p, Rb(p, 304.9, 1), [t_('s = u t + '), HALF, t_(' a t'), sup('2'), t_('   with   s = 2.54 m :')])
ink_line(p, Rb(p, 304.9, 2), [t_('2.54 = '), HALF, t_(' \u00d7 9.81 \u00d7 t'), sup('2'), t_('   \u2192   t = '), rt('5.178'), t_(' = 0.72 s')])
light_line(p, Rb(p, 304.9, 3), '\u2248 0.7 s as stated; the horizontal launch speed does not affect the time.')

# ---- p8 / Q13(a)(ii) (2): launch velocity ----
p = 7
ink_line(p, Rb(p, 493.6, 0), [t_('Horizontally a = 0, so the horizontal velocity is constant (t from (a)(i)):')])
ink_line(p, Rb(p, 493.6, 1), [t_('u = s \u00f7 t = 17.89 \u00f7 0.72 = 24.8 m s'), sup('\u22121')])
light_line(p, Rb(p, 493.6, 2), 'Using the \u201cabout 0.7 s\u201d figure gives 25.6 m s\u207b\u00b9; quote u = 25 m s\u207b\u00b9.')
tail_value(p, T_(p, 0), [t_('25 m s'), sup('\u22121')])

# ---- p9 / Q13(b) (3): effect of a larger initial velocity on the landing angle ----
p = 8
ink_line(p, Rb(p, 150.8, 0), [t_('A larger initial velocity means a larger horizontal component of the')])
ink_line(p, Rb(p, 150.8, 1), [t_('landing velocity: v'), sub('H'), t_(' increases.')])
ink_line(p, Rb(p, 150.8, 2), [t_('The vertical component is unchanged: v'), sub('V'), t_(' = g t depends only on the')])
ink_line(p, Rb(p, 150.8, 3), [t_('height of the machine, not on how fast the ball was launched.')])
ink_line(p, Rb(p, 150.8, 4), [t_('tan \u03b8 = v'), sub('V'), t_(' \u00f7 v'), sub('H'), t_(', so a larger v'), sub('H'), t_(' makes \u03b8 smaller: the ball')])
ink_line(p, Rb(p, 150.8, 5), [t_('hits the ground at a shallower angle to the horizontal.')])

# ---- p10 / Q14(a) (4): scaled vector diagram for the cable tension ----
p = 9
pg = doc[p]
note(pg, 70, 515, 'scale: 1 cm = 20 N', color=INK)
A = (190, 558.4)          # top vertex
B = (190, 730.0)          # bottom vertex: F drawn 171.6 pt = 6.05 cm
C = (239.6, 644.2)        # right vertex: T sides 99.1 pt = 3.5 cm
arrow(pg, A[0], A[1], B[0], B[1], INK, 1.4)             # F, down (longest side)
arrow(pg, B[0], B[1], C[0], C[1], INK, 1.4)             # T up-right
arrow(pg, C[0], C[1], A[0], A[1], INK, 1.4)             # T up-left
note(pg, 98, 656, 'F = 121 N', color=INK)
note(pg, 246, 692, 'T', color=INK)
note(pg, 246, 606, 'T', color=INK)
note(pg, 300, 620, 'three forces in equilibrium form a', color=LIGHT)
note(pg, 300, 633, 'closed triangle: 2 T cos30\u00b0 = F', color=LIGHT)
note(pg, 70, 762, 'each T side measures 3.5 cm  \u2192  T = 3.5 \u00d7 20 = 70 N', color=LIGHT)
tail_value(p, T_(p, 0), [t_('70 N')])

# ---- p11 / Q14(b) (3): is the displayed power consistent? ----
p = 10
ink_line(p, Rb(p, 202.8, 0), [t_('Work done in one pull:  \u0394W = F \u0394s = 150 \u00d7 0.25 = 37.5 J')])
ink_line(p, Rb(p, 202.8, 1), [t_('Ninety pulls in 120 s:  total work = 37.5 \u00d7 90 = 3375 J')])
ink_line(p, Rb(p, 202.8, 2), [t_('P = W \u00f7 t = 3375 \u00f7 120 = 28.1 W \u2248 28 W')])
ink_line(p, Rb(p, 202.8, 3), [t_('28 W \u2260 35 W, so the display is not consistent with the data \u2014')])
ink_line(p, Rb(p, 202.8, 4), [t_('it overstates the person\u2019s power by about 25%.')])
light_line(p, Rb(p, 202.8, 5), 'Or work backwards: 35 W for 120 s needs 4200 J = 112 pulls (or 0.30 m each).')

# ---- p13 / Q15(a) (1): centre of gravity ----
p = 12
ink_line(p, Rb(p, 692.3, 0), [t_('The centre of gravity is the single point through which the entire')])
ink_line(p, Rb(p, 692.3, 1), [t_('weight of the object may be taken to act.')])

# ---- p14 / Q15(b)(i) (5): why board and ladder stay in position ----
p = 13
ink_line(p, Rb(p, 330.2, 0), [t_('The ladder is uniform, so its centre of gravity is at its midpoint:')])
ink_line(p, Rb(p, 330.2, 1), [t_('distance from the hinge = 2.70 \u00f7 2 \u2212 0.85 = 0.50 m')])
ink_line(p, Rb(p, 330.2, 2), [t_('Moment of the ladder\u2019s weight about the hinge:  54 \u00d7 0.50 = 27 N m')])
ink_line(p, Rb(p, 330.2, 3), [t_('Moment of the board and rail about the hinge:  50 \u00d7 0.45 = 22.5 N m')])
ink_line(p, Rb(p, 330.2, 4), [t_('The two moments do not balance: there is a resultant moment of')])
ink_line(p, Rb(p, 330.2, 5), [t_('27 \u2212 22.5 = 4.5 N m, clockwise \u2014 on their own the weights would')])
ink_line(p, Rb(p, 330.2, 6), [t_('rotate the board and ladder (the board would not stay level).')])
ink_line(p, Rb(p, 330.2, 7), [t_('They stay in place only because the small block exerts a contact')])
ink_line(p, Rb(p, 330.2, 8), [t_('force on the board, and its moment makes up the missing 4.5 N m,')])
ink_line(p, Rb(p, 330.2, 9), [t_('so the resultant moment about the hinge is zero.')])

# ---- p15 / Q15(b)(ii) (2): force to rotate the board away ----
p = 14
ink_line(p, Rb(p, 150.8, 0), [t_('The clockwise moment to overcome (from (b)(i)) is 4.5 N m. Applied')])
ink_line(p, Rb(p, 150.8, 1), [t_('0.80 m from the hinge:  F \u00d7 0.80 = 4.5')])
ink_line(p, Rb(p, 150.8, 2), [t_('F = 4.5 \u00f7 0.80 = 5.6 N')])
light_line(p, Rb(p, 150.8, 3), 'e.c.f. from (b)(i): any valid moment \u00f7 0.80.')
tail_value(p, T_(p, 0), [t_('5.6 N')])

# ---- p16 / Q16(a) (2): not a Newton's-third-law pair ----
p = 15
ink_line(p, Rb(p, 164.8, 0), [t_('They both act on the same object (the steel object); a third-law pair')])
ink_line(p, Rb(p, 164.8, 1), [t_('must act on two different objects.')])
ink_line(p, Rb(p, 164.8, 2), [t_('They are also different types of force: one is gravitational, the')])
ink_line(p, Rb(p, 164.8, 3), [t_('other is magnetic.')])

# ---- p16 / Q16(b)(i) (4): Young modulus of the cable steel ----
p = 15
ink_line(p, Rb(p, 581.1, 0), [t_('Extension:  \u0394x = strain \u00d7 length = 3.0 \u00d7 10'), sup('\u22124'), t_(' \u00d7 3.8 = 1.14 \u00d7 10'), sup('\u22123'), t_(' m')])
ink_line(p, Rb(p, 581.1, 1), [t_('Force:  F = k \u0394x = 2.8 \u00d7 10'), sup('7'), t_(' \u00d7 1.14 \u00d7 10'), sup('\u22123'), t_(' = 3.19 \u00d7 10'), sup('4'), t_(' N')])
ink_line(p, Rb(p, 581.1, 2), [t_('Stress:  \u03c3 = F \u00f7 A = 3.19 \u00d7 10'), sup('4'), t_(' \u00f7 5.1 \u00d7 10'), sup('\u22124'), t_(' = 6.26 \u00d7 10'), sup('7'), t_(' Pa')])
ink_line(p, Rb(p, 581.1, 3), [t_('Young modulus:  E = \u03c3 \u00f7 \u03b5 = 6.26 \u00d7 10'), sup('7'), t_(' \u00f7 3.0 \u00d7 10'), sup('\u22124')])
ink_line(p, Rb(p, 581.1, 4), [t_('E = 2.1 \u00d7 10'), sup('11'), t_(' Pa')])
light_line(p, Rb(p, 581.1, 5), 'Or E = k x \u00f7 A directly \u2014 same value but scores 3: show \u03c3 and \u03b5 too.')
tail_value(p, T_(p, 0), [t_('2.1 \u00d7 10'), sup('11'), t_(' Pa')])

# ---- p17 / Q16(b)(ii) (5): discuss the student's statement, add to the graph ----
p = 16
pg = doc[p]
# printed graph: frame [212.5,88.1,388.6,256.4]; loading line (215.3,256.4)->(354.8,118.5);
# dashed total-weight line y=118.5 from x=215.3 to 354.8.  Origin (215.3, 256.4).
dash(pg, 215.3, 178, 354.8, 178, INK, 0.8)                # weight-of-electromagnet level
dash(pg, 294.6, 178, 294.6, 256.4, INK, 0.8)              # new (smaller) extension x1
dash(pg, 354.8, 118.5, 354.8, 256.4, INK, 0.8)            # force drop / max extension x2
note(pg, 64, 181, 'weight of electromagnet', color=INK)
note(pg, 320, 163, '\u0394Eel', color=INK)
note(pg, 310, 222, '\u0394Egrav', color=INK)
ink_line(p, Rb(p, 418.6, 0), [t_('The elastic strain energy stored in the cable = the area under the')])
ink_line(p, Rb(p, 418.6, 1), [t_('force\u2013extension graph (the \u0394E'), sub('el'), t_(' region marked on the graph).')])
ink_line(p, Rb(p, 418.6, 2), [t_('When the object falls, the tension does not fall to zero: the cable')])
ink_line(p, Rb(p, 418.6, 3), [t_('still supports the electromagnet, so it contracts only until the force')])
ink_line(p, Rb(p, 418.6, 4), [t_('equals the weight of the electromagnet (lower dashed line).')])
ink_line(p, Rb(p, 418.6, 5), [t_('Strain energy released = area under the graph between the two')])
ink_line(p, Rb(p, 418.6, 6), [t_('extensions = the rectangle + the triangle.')])
ink_line(p, Rb(p, 418.6, 7), [t_('The work lifting the electromagnet = its weight \u00d7 the rise =')])
ink_line(p, Rb(p, 418.6, 8), [t_('W'), sub('em'), t_(' \u00d7 \u0394x = the rectangle only (\u0394E'), sub('grav'), t_(').')])
ink_line(p, Rb(p, 418.6, 9), [t_('The triangle adds area, so \u0394E'), sub('el'), t_(' > \u0394E'), sub('grav'), t_(' \u2014 the statement is wrong.')])

# ---- p18 / Q17(a) (1): upthrust ----
p = 17
ink_line(p, Rb(p, 380.4, 0), [t_('Upthrust is the upward force on an object caused by it displacing')])
ink_line(p, Rb(p, 380.4, 1), [t_('fluid; it equals the weight of the fluid displaced.')])

# ---- p18 / Q17(b)(i) (3): show W is about 13 N ----
p = 17
ink_line(p, Rb(p, 536.7, 0), [t_('Upthrust = weight of air displaced:  U = \u03c1 V g = 1.23 \u00d7 1.63 \u00d7 9.81')])
ink_line(p, Rb(p, 536.7, 1), [t_('U = 19.7 N')])
ink_line(p, Rb(p, 536.7, 2), [t_('Resultant force:  U \u2212 W = m a,  with  m = W \u00f7 g :')])
ink_line(p, Rb(p, 536.7, 3), [t_('19.7 \u2212 W = (W \u00f7 9.81) \u00d7 4.80   \u2192   19.7 = W \u00d7 (1 + 4.80 \u00f7 9.81)')])
ink_line(p, Rb(p, 536.7, 4), [t_('W = 19.7 \u00f7 1.489 = 13.2 N')])
light_line(p, Rb(p, 536.7, 5), '\u2248 13 N as stated.')

# ---- p19 / Q17(b)(ii) (4): could it support the equipment at 25 km? ----
p = 18
ink_line(p, Rb(p, 508.5, 0), [t_('Reading the graph: density of air at 25 km \u2248 0.05 kg m'), sup('\u22123')])
ink_line(p, Rb(p, 508.5, 1), [t_('Upthrust needed to support the balloon and equipment = their weight,')])
ink_line(p, Rb(p, 508.5, 2), [t_('W = 13.2 N  (from (b)(i)).')])
ink_line(p, Rb(p, 508.5, 3), [t_('U = \u03c1 V g   \u2192   V = W \u00f7 (\u03c1 g) = 13.2 \u00f7 (0.05 \u00d7 9.81)')])
ink_line(p, Rb(p, 508.5, 4), [t_('V = 26.9 m'), sup('3')])
ink_line(p, Rb(p, 508.5, 5), [t_('26.9 m'), sup('3'), t_(' < 50 m'), sup('3'), t_(', so the balloon can hold the equipment at 25 km')])
ink_line(p, Rb(p, 508.5, 6), [t_('without bursting.')])
light_line(p, Rb(p, 508.5, 7), 'e.c.f. from (b)(i); with 0.040 kg m\u207b\u00b3 the volume is 33.6 m\u00b3 \u2014 still below 50 m\u00b3.')

# ---- p20 / Q17(c)* (6): how and why the velocity changes ----
p = 19
lines17c = [
    [t_('Just after release the upthrust is greater than the weight, so there')],
    [t_('is a resultant upward force on the balloon.')],
    [t_('By \u03a3F = m a the balloon accelerates upwards: its velocity increases.')],
    [t_('As it climbs, the air becomes less dense, so the upthrust \u03c1 V g falls.')],
    [t_('The balloon expands as the outside pressure drops; once it reaches its')],
    [t_('maximum volume, V stops growing, so the falling \u03c1 makes the')],
    [t_('upthrust keep decreasing.')],
    [t_('Eventually the upthrust is less than the weight, so the resultant')],
    [t_('force acts downwards.')],
    [t_('The balloon then decelerates: its velocity decreases towards zero,')],
    [t_('reaching zero at its maximum height.')],
]
for i, segs in enumerate(lines17c):
    ink_line(p, Rb(p, 188.8, i), segs)
light_line(p, Rb(p, 188.8, 11), '(Drag ignored as instructed: v rises while a > 0, peaks where U = W, then falls to 0.)')

# ---- p22 / Q18(a) (2): conditions for Stokes' law ----
p = 21
ink_line(p, Rb(p, 164.8, 0), [t_('The object must be small and spherical, moving slowly enough that')])
ink_line(p, Rb(p, 164.8, 1), [t_('the flow around it is laminar (non-turbulent).')])
light_line(p, Rb(p, 164.8, 2), 'Any viscosity value is allowed \u2014 \u03b7 does not need to be small.')

# ---- p22 / Q18(b)(i) (3): shape of the displacement-time graph ----
p = 21
ink_line(p, Rb(p, 622.0, 0), [t_('The gradient of this displacement\u2013time graph gives the speed of the')])
ink_line(p, Rb(p, 622.0, 1), [t_('ball-bearing. At release it is stationary, so the gradient starts at zero.')])
ink_line(p, Rb(p, 622.0, 2), [t_('As it falls the speed rises, so the gradient steepens; the increasing')])
ink_line(p, Rb(p, 622.0, 3), [t_('speed increases the viscous drag, which reduces the acceleration.')])
ink_line(p, Rb(p, 622.0, 4), [t_('The curve therefore smooths out, and the gradient becomes constant')])
ink_line(p, Rb(p, 622.0, 5), [t_('when the forces balance: terminal velocity (straight final section).')])

# ---- p23 / Q18(b)(ii) (4): viscosity of the liquid ----
p = 22
ink_line(p, Rb(p, 174.8, 0), [t_('The final straight section has constant gradient = terminal velocity:')])
ink_line(p, Rb(p, 174.8, 1), [t_('v = 11.5 cm \u00f7 (1.15 \u2212 0.60) s = 20.9 cm s'), sup('\u22121'), t_(' = 0.209 m s'), sup('\u22121')])
ink_line(p, Rb(p, 174.8, 2), [t_('Radius:  r = 1.6 \u00f7 2 = 0.8 mm = 8.0 \u00d7 10'), sup('\u22124'), t_(' m')])
ink_line(p, Rb(p, 174.8, 3), [t_('At terminal velocity the drag balances (upthrust \u2212 weight):')])
ink_line(p, Rb(p, 174.8, 4), [t_('F = 1.45 \u00d7 10'), sup('\u22124'), t_(' N')])
ink_line(p, Rb(p, 174.8, 5), [t_('F = 6 \u03c0 \u03b7 r v   \u2192   \u03b7 = 1.45 \u00d7 10'), sup('\u22124'), t_(' \u00f7 (6\u03c0 \u00d7 8.0 \u00d7 10'), sup('\u22124'), t_(' \u00d7 0.209)')])
ink_line(p, Rb(p, 174.8, 6), [t_('\u03b7 = 0.046 Pa s')])
tail_value(p, T_(p, 0), [t_('0.046')])

# ---- p23 / Q18(b)(iii) (4): why the heated liquid lets it fall faster ----
p = 22
lines18b3 = [
    [t_('The viscosity of a liquid falls as its temperature rises.')],
    [t_('In Stokes\u2019 law F = 6 \u03c0 \u03b7 r v the radius is unchanged, so at any given')],
    [t_('speed the viscous drag on the ball-bearing is smaller.')],
    [t_('The drag needed to balance (upthrust \u2212 weight) at terminal velocity')],
    [t_('is the same as before, so that balance now happens at a higher')],
    [t_('speed: the terminal velocity is greater.')],
    [t_('A greater terminal velocity means the ball-bearing covers a given')],
    [t_('distance in less time.')],
]
for i, segs in enumerate(lines18b3):
    ink_line(p, Rb(p, 500.5, i), segs)

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size:', os.path.getsize(OUT))
