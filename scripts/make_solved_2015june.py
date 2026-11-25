"""
WPH01/01 June 2015 - solved paper generator.
Layer: original vector QP pages (P44923A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as January 2015 / October 2023).
  * answers copied from the June 2015 mark scheme (IA042386) and linked
    with because / so / and so; nothing self-invented
  * ALL ink in black, one colour for main answers, alternatives and notes
  * MCQ crosses in the printed option boxes with short side notes
  * drawn ink where the paper asks for it:
      Q12(a)    constant negative acceleration line on the printed axes
      Q12(b)    vertical displacement parabola on the printed axes
      Q14(b)(i) copper stress-strain sketch on the printed axes
      Q15(b)    laminar lines continued around the rock, eddies and labels
      Q15(c)    scaled labelled vector triangle (3, 1.5 at 40 deg, result 4.3)
      Q19(b)(i) distance-time curve on the printed axes
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2015-june-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2015-june-solved.pdf'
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

def tail_label(pno, y0, segs):
    """Write the final value after a printed 'Label =' tail line."""
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].rstrip().endswith('=') and y0 - 16 < s['origin'][1] < y0 + 3:
                    x = s['bbox'][2] + 6
    if x is None:
        CHECKS.append((pno + 1, 'tail label not found at y=%s' % y0))
        x = 442
    draw_seg(page, x, y0 - 1.5, segs, 11.5, BLACK)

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
    (1, 61.5, [495.9, 519.9, 543.9, 567.9], 0, 220, 500,
     ['a uniform, non-zero acceleration is a constant gradient,',
      'so the velocity-time graph is a straight line.']),
    (2, 65.9, [147.9, 171.9, 195.9, 219.9], 3, 47, 280,
     ['mass is a scalar, while velocity and displacement are both vectors.']),
    (2, 65.9, [507.9, 531.9, 555.9, 579.9], 2, 220, 515,
     ['in C the springs are all in series, so the combined stiffness is',
      'the least of the four arrangements and the extension is greatest.']),
    (3, 61.5, [531.9, 555.9, 579.9, 603.9], 2, 220, 540,
     ['with no air resistance the total energy is constant during each',
      'flight and falls only at each bounce, so every step falls.']),
    (4, 65.9, [111.9, 135.9, 159.9, 183.9], 2, 47, 203,
     ['F = k\u0394x for small deformations, so the force depends on the extension, not on the original length.']),
    (4, 65.9, [267.9, 291.9, 315.9, 339.9], 3, 220, 280,
     ['a material able to undergo plastic deformation',
      'under compression is malleable.']),
    (4, 65.9, [459.9, 507.9, 555.9, 603.9], 1, 230, 486,
     ['P = W \u00f7 t with W = mg\u0394h and',
      't = 10 min = 10 \u00d7 60 s.']),
    (5, 61.5, [111.8, 135.8, 159.8, 183.8], 1, 220, 120,
     ['s = \u00bdgt\u00b2 = \u00bd \u00d7 9.81 m s\u207b\u00b2 \u00d7 (1.5 s)\u00b2 = 11 m.']),
    (5, 61.5, [303.8, 327.8, 351.8, 375.8], 2, 346, 318,
     ['the work done by the water equals the',
      'kinetic energy on entering the water,',
      'which does not depend on the depth.']),
    (6, 65.9, [327.9, 351.9, 375.9, 399.9], 2, 47, 495,
     ['the viscosity of the glue is lower at a higher temperature,',
      'so it flows at a greater speed.']),
]
for pno, bx, ys, idx, nx, ny, nlines in MCQ:
    mcq_cross(pno, bx, ys, idx, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p8 / Q11(a) (1): why the vertical lines are evenly spaced ----
p = 7
ink_line(p, Rb(p, 493.6, 0), [t_('The horizontal velocity of the ball is constant, so the ball moves')])
ink_line(p, Rb(p, 493.6, 1), [t_('the same distance horizontally between every image.')])

# ---- p8 / Q11(b) (1): why the horizontal lines get closer ----
p = 7
ink_line(p, Rb(p, 592.0, 0), [t_('There is a vertical deceleration of the ball (the vertical speed of')])
ink_line(p, Rb(p, 592.0, 1), [t_('the ball is decreasing), so the lines get closer together.')])

# ---- p9 / Q12(a) (2): vertical acceleration graph ----
p = 8
doc[p].draw_line((246, 393), (373, 393), color=BLACK, width=1.4)
ink_at(p, 213, 397, [t_('\u2212g')])

# ---- p9 / Q12(b) (2): vertical displacement graph ----
p = 8
doc[p].draw_bezier((246, 573), (270, 556), (290, 528), (306, 528), color=BLACK, width=1.3)
doc[p].draw_bezier((306, 528), (322, 528), (350, 544), (373, 558), color=BLACK, width=1.3)

# ---- p10 / Q13(a) (3): identify forces X, Y and Z ----
p = 9
ink_at(p, 71.5, 356.9, [t_('the upthrust (the weight of the oil displaced)')])
ink_at(p, 71.5, 385.1, [t_('the drag (viscous) force')])
ink_at(p, 71.5, 413.2, [t_('the weight')])

# ---- p10 / Q13(b) (2): measurements for Stokes law force ----
p = 9
ink_line(p, Rb(p, 521.4, 0), [t_('The diameter of the ball, to find the radius r in Stokes law.')])
ink_line(p, Rb(p, 521.4, 1), [t_('The distance the ball travels and the time taken, so the')])
ink_line(p, Rb(p, 521.4, 2), [t_('terminal velocity can be calculated.')])
note_line(p, Rb(p, 521.4, 3), 'allow radius for the diameter, or terminal velocity for distance')
note_line(p, Rb(p, 521.4, 4), 'and time, for 1 mark max.')

# ---- p11 / Q14(a) (3): elastic and plastic deformation ----
p = 10
ink_line(p, Rb(p, 150.9, 0), [t_('when the applied force/load is removed, the material/wire will')], x=144)
ink_line(p, Rb(p, 179.1, 0), [t_('return to its original shape/length/size.')])
ink_line(p, Rb(p, 235.4, 0), [t_('when the applied force/load is removed, the material/wire will')], x=144)
ink_line(p, Rb(p, 263.6, 0), [t_('be permanently deformed (it will not return to its original')])
ink_line(p, Rb(p, 291.8, 0), [t_('shape/length/size).')])

# ---- p11 / Q14(b)(i) (2): stress-strain sketch for copper ----
p = 10
doc[p].draw_line((231, 533.6), (295, 458), color=BLACK, width=1.3)
doc[p].draw_bezier((295, 458), (322, 470), (360, 500), (400, 512), color=BLACK, width=1.3)

# ---- p11 / Q14(b)(ii) (1): why copper suits wires ----
p = 10
ink_line(p, Rb(p, 644.0, 0), [t_('The graph has a large region of plastic behaviour, so the copper')])
ink_line(p, Rb(p, 644.0, 1), [t_('can be drawn out into wires without breaking.')])

# ---- p12 / Q15(a) (1): why the inside of the bend is slower ----
p = 11
ink_line(p, Rb(p, 316.9, 0), [t_('There is more drag (friction/resistive force) on the water at the')])
ink_line(p, Rb(p, 316.9, 1), [t_('inside of the bend, because the water there is shallower, so its')])
ink_line(p, Rb(p, 316.9, 2), [t_('speed is lower.')])

# ---- p12 / Q15(b) (2): flow around the rock, laminar and turbulent ----
p = 11
# continue laminar lines 1 and 2 under the rock, then wavy (turbulent) after it
doc[p].draw_bezier((208.5, 491.8), (245, 494), (265, 525), (300, 535), color=BLACK, width=1.1)
doc[p].draw_bezier((300, 535), (322, 536), (336, 533), (350, 534), color=BLACK, width=1.1)
doc[p].draw_bezier((350, 534), (365, 544), (382, 528), (400, 538), color=BLACK, width=1.1)
doc[p].draw_bezier((400, 538), (416, 546), (432, 532), (450, 540), color=BLACK, width=1.1)
doc[p].draw_bezier((208.5, 518.8), (245, 522), (268, 548), (300, 558), color=BLACK, width=1.1)
doc[p].draw_bezier((300, 558), (322, 560), (336, 556), (350, 557), color=BLACK, width=1.1)
doc[p].draw_bezier((350, 557), (365, 566), (382, 550), (400, 559), color=BLACK, width=1.1)
doc[p].draw_bezier((400, 559), (416, 566), (432, 552), (450, 558), color=BLACK, width=1.1)
# laminar lines 3, 4 and 5 continue (3 wavy in the wake, 4 and 5 steady)
doc[p].draw_bezier((208.5, 545.8), (260, 545.8), (320, 548), (450, 546), color=BLACK, width=1.1)
doc[p].draw_line((208.5, 572.8), (450, 572.8), color=BLACK, width=1.1)
doc[p].draw_line((208.5, 599.8), (450, 599.8), color=BLACK, width=1.1)
# eddies (whorls) behind the rock
doc[p].draw_circle((372, 512), 11, color=BLACK, width=1.0)
doc[p].draw_circle((408, 580), 12, color=BLACK, width=1.0)
doc[p].draw_circle((365, 573), 7, color=BLACK, width=1.0)
note_at(p, 215, 590, 'laminar')
note_at(p, 380, 496, 'turbulent')

# ---- p13 / Q15(c) (3): scaled vector diagram for the boat ----
p = 12
note_at(p, 60, 305, 'scale 2 cm = 1 m s\u207b\u00b9')
A = (110, 430)
B = (280, 430)                 # 3 m/s along the riverbank direction (6 cm)
C = (345.1, 484.7)             # 1.5 m/s at 40 deg to the bank (3 cm)
arrow(doc[p], A[0], A[1], B[0], B[1])
arrow(doc[p], B[0], B[1], C[0], C[1])
arrow(doc[p], A[0], A[1], C[0], C[1])
doc[p].draw_line((B[0], B[1]), (325, 430), color=BLACK, width=0.7, dashes='[3 3]')
doc[p].draw_bezier((298, 430), (298, 436), (295, 440), (290, 443), color=BLACK, width=0.8)
note_at(p, 160, 420, '3 m s\u207b\u00b9')
note_at(p, 322, 458, '1.5 m s\u207b\u00b9')
note_at(p, 148, 470, '4.3 m s\u207b\u00b9')
note_at(p, 303, 445, '40\u00b0')
tail_label(p, 622.7, [t_('4.3 m s'), sup('\u207b\u00b9')])

# ---- p14 / Q16(a)(i) (2): show Fh is about 30 N ----
p = 13
ink_line(p, Rb(p, 316.9, 0), [t_('F'), sub('h'), t_(' = 80 N \u00d7 cos 65\u00b0 = 33.8 N')])
ink_line(p, Rb(p, 316.9, 1), [t_('which is about 30 N, as required.')])

# ---- p14 / Q16(a)(ii) (2): work done over 320 m ----
p = 13
ink_line(p, Rb(p, 471.7, 0), [t_('\u0394W = F \u00d7 \u0394s = 34 N \u00d7 320 m (using F from (a)(i))')])
ink_line(p, Rb(p, 471.7, 1), [t_('\u0394W = 10 880 J \u2248 11 000 J')])
tail_label(p, 584.4, [t_('11 000 J')])

# ---- p14 / Q16(a)(iii) (2): show Fv is about 70 N ----
p = 13
ink_line(p, Rb(p, 654.8, 0), [t_('F'), sub('v'), t_(' = 80 N \u00d7 sin 65\u00b0 = 72.5 N')])
ink_line(p, Rb(p, 654.8, 1), [t_('which is about 70 N, as required.')])
note_line(p, Rb(p, 654.8, 2), 'Or by Pythagoras, the vertical component = \u221a(80\u00b2 \u2212 33.8\u00b2) N = 72.5 N,')
note_line(p, Rb(p, 654.8, 3), 'which also gives about 70 N (ecf from (a)(i)).')

# ---- p15 / Q16(a)(iv) (1): why no work is done vertically ----
p = 14
ink_line(p, Rb(p, 126.9, 0), [t_('There is no displacement in the vertical direction, and the')])
ink_line(p, Rb(p, 126.9, 1), [t_('vertical component of the force is perpendicular to the motion.')])

# ---- p15 / Q16(b) (4) QWC: magnitude and angle must change ----
p = 14
ink_line(p, Rb(p, 267.6, 0), [t_('The horizontal component of the applied force must increase, so')])
ink_line(p, Rb(p, 267.6, 1), [t_('that there is a resultant horizontal force on the suitcase.')])
ink_line(p, Rb(p, 267.6, 2), [t_('The vertical component of the applied force must stay the same.')])
ink_line(p, Rb(p, 267.6, 3), [t_('The magnitude of the applied force must increase, and the angle')])
ink_line(p, Rb(p, 267.6, 4), [t_('it makes with the horizontal must decrease.')])

# ---- p17 / Q17(a) (3): work done from the force-extension graph ----
p = 16
ink_line(p, Rb(p, 380.9, 0), [t_('The work done is the area under the graph, found by counting the')])
ink_line(p, Rb(p, 380.9, 1), [t_('small squares (one small square is 0.05 m \u00d7 500 N = 25 J).')])
ink_line(p, Rb(p, 380.9, 2), [t_('Area up to 1.5 m = 283 squares \u00d7 25 J = 7075 J')])
tail_label(p, 549.9, [t_('7075 J')])

# ---- p18 / Q17(b)(i) (2): why the trapped car begins to move ----
p = 17
ink_line(p, Rb(p, 360.9, 0), [t_('The strap is under tension, so it applies a force on the trapped')])
ink_line(p, Rb(p, 360.9, 1), [t_('car.')])
ink_line(p, Rb(p, 360.9, 2), [t_('The strap does work on the car, so there is now an unbalanced')])
ink_line(p, Rb(p, 360.9, 3), [t_('force on it and it accelerates.')])

# ---- p18 / Q17(b)(ii) (3): show nylon stores over 1000x the energy ----
p = 17
ink_line(p, Rb(p, 637.7, 0), [t_('strain = extension \u00f7 initial length, so with the same initial length l,')])
ink_line(p, Rb(p, 637.7, 1), [t_('the strains are 0.25 (nylon) and 0.0002 (steel cable).')])
ink_line(p, Rb(p, 637.7, 2), [t_('E = \u00bdF\u0394x with the same force F gives E'), sub('nylon'), t_(' = \u00bdF \u00d7 0.25l and')])
ink_line(p, Rb(p, 637.7, 3), [t_('E'), sub('cable'), t_(' = \u00bdF \u00d7 0.0002l')])
ink_line(p, Rb(p, 637.7, 4), [t_('so E'), sub('nylon'), t_(' / E'), sub('cable'), t_(' = 0.25 / 0.0002 = 1250, which is over 1000 times, as required.')])
note_line(p, Rb(p, 637.7, 5), 'the published mark scheme gives the ratio as 1300.')

# ---- p19 / Q17(b)(iii) (1): why steel cables are not suitable ----
p = 18
ink_line(p, Rb(p, 112.9, 0), [t_('The energy stored by the steel cable is much less than the')])
ink_line(p, Rb(p, 112.9, 1), [t_('energy stored by the nylon strap, so it is insufficient to pull')])
ink_line(p, Rb(p, 112.9, 2), [t_('the car free (or the cable would snap due to the sudden large force).')])

# ---- p20 / Q18(a) (2): show the mass is about 80 kg ----
p = 19
ink_line(p, Rb(p, 506.9, 0), [t_('At the start the athlete is stationary, so the reaction force')])
ink_line(p, Rb(p, 506.9, 1), [t_('(750 N from the graph) equals his weight. W = mg gives')])
ink_line(p, Rb(p, 506.9, 2), [t_('750 N = m \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(', so m = 76.5 kg,')])
ink_line(p, Rb(p, 506.9, 3), [t_('which is about 80 kg, as required.')])

# ---- p20 / Q18(b)(i) (1): centre of gravity ----
p = 19
ink_line(p, Rb(p, 685.7, 0), [t_('The point through which the whole weight of the athlete can be')])
ink_line(p, Rb(p, 685.7, 1), [t_('assumed to act.')])

# ---- p21 / Q18(b)(ii) (2): how the graph shows an acceleration ----
p = 20
ink_line(p, Rb(p, 164.9, 0), [t_('Between 0.25 s and 0.75 s the reaction force from the ground is less')])
ink_line(p, Rb(p, 164.9, 1), [t_('than the weight, so the forces on the athlete are no longer balanced.')])
ink_line(p, Rb(p, 164.9, 2), [t_('There is now a resultant downward force, which produces the')])
ink_line(p, Rb(p, 164.9, 3), [t_('acceleration as the athlete bends his knees.')])

# ---- p21 / Q18(c) (3) QWC: why the athlete pushes down ----
p = 20
ink_line(p, Rb(p, 357.7, 0), [t_("By Newton's third law, when the athlete pushes down on the floor,")])
ink_line(p, Rb(p, 357.7, 1), [t_('the floor exerts an upward force on the athlete.')])
ink_line(p, Rb(p, 357.7, 2), [t_('The upward force is greater than the weight, so there is a')])
ink_line(p, Rb(p, 357.7, 3), [t_('resultant upward force on the athlete.')])
ink_line(p, Rb(p, 357.7, 4), [t_("By Newton's second law, the acceleration is proportional to the")])
ink_line(p, Rb(p, 357.7, 5), [t_('resultant force, so the athlete accelerates upwards.')])

# ---- p21 / Q18(d) (3): acceleration at t = 0.9 s ----
p = 20
ink_line(p, Rb(p, 611.1, 0), [t_('Resultant force = R \u2212 mg = 2450 N \u2212 750 N = 1700 N')])
ink_line(p, Rb(p, 611.1, 1), [t_('F = ma gives 1700 N = 76.5 kg \u00d7 a')])
ink_line(p, Rb(p, 611.1, 2), [t_('a = 1700 N \u00f7 76.5 kg = 22.2 m s'), sup('\u207b\u00b2')])
note_line(p, Rb(p, 611.1, 3), 'using the show that mass of 80 kg gives a = 21.25 m s\u207b\u00b2 (ecf).')
tail_label(p, 780.1, [t_('22.2 m s'), sup('\u207b\u00b2')])

# ---- p22 / Q18(e)(i) (2): height jumped ----
p = 21
ink_line(p, Rb(p, 136.9, 0), [t_('t = 0.50 s \u00f7 2 = 0.25 s')])
ink_line(p, Rb(p, 136.9, 1), [t_('s = '), HALF, t_(' \u00d7 9.81 m s'), sup('\u207b\u00b2'), t_(' \u00d7 (0.25 s)'), sup('2'), t_(' = 0.307 m')])
tail_label(p, 249.6, [t_('0.31 m')])

# ---- p22 / Q18(e)(ii) (2): speed on leaving the ground ----
p = 21
ink_line(p, Rb(p, 319.9, 0), [t_('At the top of the jump v = 0. Using v = u + at with a = \u22129.81 m s'), sup('\u207b\u00b2')])
ink_line(p, Rb(p, 319.9, 1), [t_('and t = 0.25 s,')])
ink_line(p, Rb(p, 319.9, 2), [t_('0 = u + (\u22129.81 m s'), sup('\u207b\u00b2'), t_(' \u00d7 0.25 s), so u = 2.45 m s'), sup('\u207b\u00b9')])
note_line(p, Rb(p, 319.9, 3), 'Or by energy conservation (Ek at take-off = Ep at the top), which')
note_line(p, Rb(p, 319.9, 4), 'gives the same u = 2.5 m s\u207b\u00b9 (ecf from (e)(i) for s).')
tail_label(p, 489.0, [t_('2.5 m s'), sup('\u207b\u00b9')])

# ---- p23 / Q19(a)(i) (3): why the inclined plane takes longer ----
p = 22
ink_line(p, Rb(p, 430.9, 0), [t_('In diagram 2 the object is in free fall, so the resultant force on')])
ink_line(p, Rb(p, 430.9, 1), [t_('it is its weight W (= mg) and its acceleration is g.')])
ink_line(p, Rb(p, 430.9, 2), [t_('In diagram 1 the resultant force along the plane is only the')])
ink_line(p, Rb(p, 430.9, 3), [t_('component of the weight, F = mg sin \u03b8, so a = g sin \u03b8.')])
ink_line(p, Rb(p, 430.9, 4), [t_('Since sin \u03b8 is less than 1, g sin \u03b8 is less than g, so the')])
ink_line(p, Rb(p, 430.9, 5), [t_('acceleration in diagram 1 is smaller and the object takes longer.')])

# ---- p23 / Q19(a)(ii) (2): acceleration at 35 degrees ----
p = 22
ink_line(p, Rb(p, 642.1, 0), [t_('mg sin 35\u00b0 = ma gives a = 9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 sin 35\u00b0')])
ink_line(p, Rb(p, 642.1, 1), [t_('a = 5.63 m s'), sup('\u207b\u00b2')])
tail_label(p, 782.9, [t_('5.6 m s'), sup('\u207b\u00b2')])

# ---- p24 / Q19(b)(i) (2): distance-time sketch ----
p = 23
doc[p].draw_bezier((246.4, 359.2), (340, 357), (398, 292), (430, 208), color=BLACK, width=1.3)

# ---- p24 / Q19(b)(ii) (1): time to roll half the distance ----
p = 23
ink_line(p, Rb(p, 470.9, 0), [t_('s = \u00bdat\u00b2 so the distance goes with t\u00b2, and the time to roll s / 2 is')])
tail_label(p, 527.2, [t_('t / \u221a2 = 0.71 t')])

# ---- p25 / Q19(c) (2): comment on Galileo's method ----
p = 24
ink_line(p, Rb(p, 164.9, 0), [t_('Similar results each time indicate that the method is reliable')])
ink_line(p, Rb(p, 164.9, 1), [t_('(repeatable), but his pulse could vary, so the results on another')])
ink_line(p, Rb(p, 164.9, 2), [t_('day might be different.')])
ink_line(p, Rb(p, 164.9, 3), [t_('The time was measured to the nearest second, so the')])
ink_line(p, Rb(p, 164.9, 4), [t_('measurements were not precise.')])

# ---- p25 / Q19(d) (2): apparatus to measure g ----
p = 24
ink_line(p, Rb(p, 428.1, 0), [t_('A rule, to measure the distance the ball falls.')])
ink_line(p, Rb(p, 428.1, 1), [t_('A video camera, or light gates connected to a data logger or')])
ink_line(p, Rb(p, 428.1, 2), [t_('timer, to measure the time of fall.')])
note_line(p, Rb(p, 428.1, 3), 'Or an electromagnet and trap door with a timer.')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
