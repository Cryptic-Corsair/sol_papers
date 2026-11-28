"""
WPH01/01 June 2014 - solved paper generator.
Layer: original vector QP pages (P42926A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as January 2014, the validated exemplar).
  * answers copied from the official Summer 2014 mark scheme (IA039735) and
    linked with because / so / and so; nothing self-invented
  * ALL ink in the one colour #142985
  * MCQ crosses in the printed boxes with short side notes
  * drawn ink where the paper asks for it:
      Q15(b)(i)   straight line through the origin on the printed Force-Acceleration axes
      Q17(a)(i)   Compression / Tension written inside the concrete and steel layers
      Q18(a)(i)   Upthrust and Drag arrows added at the printed dot (W already given)
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2014-june-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2014-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

BLACK = (0x14 / 255, 0x29 / 255, 0x85 / 255)   # the ONE ink colour, dark blue #142985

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

def tail_value(pno, tail_y0, segs, label=None):
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if '=' in s['text'] and tail_y0 - 8 < s['origin'][1] < tail_y0 + 6:
                    if label is None or s['text'].strip().startswith(label):
                        x = s['bbox'][2] + 6
    if x is None:
        x = 428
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

def polyline(page, pts, width=1.3):
    page.draw_polyline(pts, color=BLACK, width=width, closePath=False)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8 and s['bbox'][0] < 250:
                    rows.append(s['origin'][1])
    return sorted(rows)

ROWS = {p: rows_of(p) for p in range(len(doc)) if rows_of(p)}

def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]

def T_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def fr(num, den): return ('frac', (num, den))
HALF = fr([T_('1')], [T_('2')])

# =====================================================================
# SECTION A - crosses in the printed boxes + short side notes
# (answers: C B B D B C A C C D from the official mark scheme)
# =====================================================================
MCQ = [
    # Q1 - C: mass scalar; thrust and acceleration vectors
    (1, 60.5, [278.4, 314.4, 350.4, 386.4], 2, 305, 286,
     ['mass is a scalar (no direction); thrust is a',
      'force and acceleration is the rate of change',
      'of velocity, so both are vectors.']),
    # Q2 - B: straight v-t line through origin + constant positive a-t line
    (2, 64.8, [182.5, 302.5, 422.5, 542.5], 1, 64, 700,
     ['row B: the v\u2013t graph is a straight line through the origin, so',
      'the gradient (the acceleration) is a positive constant, and the',
      'a\u2013t graph is a horizontal line at that constant value.']),
    # Q3 - B: ball fallen furthest = smallest drag = lowest viscosity
    (3, 60.5, [302.4, 326.4, 350.4, 374.4], 1, 360, 322,
     ['the ball in tube B fell the',
      'furthest in the same time, so',
      'its oil has the lowest viscosity.']),
    # Q4 - D: heating lowers viscosity so ball is lower down
    (3, 60.5, [494.5, 518.5, 542.5, 566.5], 3, 370, 530,
     ['heating the oil lowers its',
      'viscosity, so the ball falls',
      'faster \u2014 lower down (D).']),
    # Q5 - B: E = F^2 / 2k, inverse in k
    (4, 64.8, [302.5, 326.5, 350.5, 374.5], 1, 350, 320,
     ['E = F\u00b2 \u00f7 2k, so for the same',
      'force E is inversely proportional',
      'to k; kX = 2kY, so EX = E/2.']),
    # Q6 - C: e = speed after / speed before = sqrt(0.9/3.3)
    (4, 64.8, [542.5, 590.5, 638.5, 686.5], 2, 210, 630,
     ['e = speed after \u00f7 speed before, and',
      'speed \u221d \u221aKE, so e = \u221a(0.9 J \u00f7 3.3 J)',
      'using the two kinetic energies.']),
    # Q7 - A: k = force per unit extension
    (5, 60.5, [110.4, 134.4, 158.4, 182.4], 0, 64, 250,
     ['Hooke\u2019s law: F = k\u0394x, so the spring constant k is the applied force',
      'per unit extension \u2014 the gradient of a force\u2013extension graph (A).']),
    # Q8 - C: velocity up, acceleration down
    (6, 64.8, [386.5, 422.5, 458.5, 494.5], 2, 290, 395,
     ['moving upwards: the velocity is',
      'upwards (the direction of motion),',
      'and the acceleration g is downwards.']),
    # Q9 - C: u = sqrt(2 g h)
    (6, 64.8, [626.5, 650.5, 674.5, 698.6], 2, 260, 655,
     ['v\u00b2 = u\u00b2 + 2as with v = 0 at the top:',
      'u = \u221a(2 \u00d7 9.81 N kg\u207b\u00b9 \u00d7 2.8 m)']),
    # Q10 - D: FR from the common point along the parallelogram diagonal
    (7, 463.7, [458.5, 458.5, 458.5, 458.5], 0, 64, 560,
     ['FR must start where F1 and F2 start (the dot), and run along the',
      'diagonal of the parallelogram they form \u2014 down to the right (D).',
      'In A the line joins the heads of F1 and F2, which is not the resultant.']),
]
for pno, bx, ys, idx, nx, ny, nlines in MCQ:
    mcq_cross(pno, bx, ys, idx, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p10 / Q11(a) (2): properties that allow it to fold ----
p = 9
ink_line(p, Rb(p, 406.6, 0), [T_('Sandstone is malleable, so it can be bent (folded) into a new shape.')])
ink_line(p, Rb(p, 434.8, 0), [T_('It undergoes large plastic deformation, so it does not return to its')])
ink_line(p, Rb(p, 463.0, 0), [T_('original shape when the compressive force is removed (permanent deformation).')])

# ---- p10 / Q11(b) (2): properties that allow it to carry seismic waves ----
p = 9
ink_line(p, Rb(p, 561.3, 0), [T_('Sandstone is elastic \u2014 for low stresses it does not deform plastically \u2014')])
ink_line(p, Rb(p, 589.5, 0), [T_('so it returns to its original shape and position when the stress is')])
ink_line(p, Rb(p, 617.7, 0), [T_('removed, with no permanent deformation.')])

# ---- p11 / Q12 (4) QWC: why the ball can be caught ----
p = 10
ink_line(p, Rb(p, 400.9, 0), [T_('The vertical motion of the ball is independent of its horizontal motion.')])
ink_line(p, Rb(p, 429.1, 0), [T_('The ball always has the same horizontal velocity as the skateboarder,')])
ink_line(p, Rb(p, 457.2, 0), [T_('because it keeps its horizontal velocity when it is thrown upwards.')])
ink_line(p, Rb(p, 485.4, 0), [T_('The only force acting on the ball is its weight, so the only acceleration')])
ink_line(p, Rb(p, 513.6, 0), [T_('is vertically downwards \u2014 there is no horizontal force or acceleration.')])
ink_line(p, Rb(p, 541.8, 0), [T_('So the ball and the skateboarder have the same horizontal displacement')])
ink_line(p, Rb(p, 569.9, 0), [T_('at the same time: the ball stays directly above the skateboarder,')])
ink_line(p, Rb(p, 598.1, 0), [T_('and so he catches it moments later while still moving horizontally.')])

# ---- p12 / Q13(a) (3): show T is about 0.2 N ----
p = 11
ink_line(p, Rb(p, 524.8, 0), [T_('The magnet is in equilibrium, so resolving vertically:')])
ink_line(p, Rb(p, 553.0, 0), [T_('mg = T cos 20\u00b0')])
ink_line(p, Rb(p, 581.2, 0), [T_('T = 0.015 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' \u00f7 cos 20\u00b0 = 0.147 \u00f7 0.940')])
ink_line(p, Rb(p, 609.4, 0), [T_('T = 0.16 N, which is about 0.2 N')])

# ---- p13 / Q13(b) (3): magnitude of R ----
p = 12
ink_line(p, Rb(p, 112.9, 0), [T_('Resolving horizontally: R = T sin 20\u00b0')])
ink_line(p, Rb(p, 141.1, 0), [T_('R = 0.16 N \u00d7 sin 20\u00b0 = 0.055 N')])
note_line(p, Rb(p, 169.3, 0), 'accept R = 0.05 N to 0.07 N; or R = mg tan 20\u00b0 = 0.054 N')
tail_value(p, 225.6, [T_('0.055 N')], label='R')

# ---- p13 / Q13(c) (2): repulsive force of X on Y ----
p = 12
ink_line(p, Rb(p, 309.8, 0), [T_('0.06 N \u2014 the same magnitude as R.')])
ink_line(p, Rb(p, 338.0, 0), [T_('By Newton\u2019s third law, the repulsive force of magnet X on magnet Y is')])
ink_line(p, Rb(p, 366.1, 0), [T_('equal (and opposite) to the repulsive force of magnet Y on magnet X.')])

# ---- p14 / Q14(a) (2): why the child will not reach the start ----
p = 13
ink_line(p, Rb(p, 412.9, 0), [T_('The child walks at 1.9 m s'), sup('\u207b\u00b9'), T_(' while the walkway carries her at 1.9 m s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 441.1, 0), [T_('in the opposite direction, so her resultant velocity is 1.9 \u2212 1.9 = 0.')])
ink_line(p, Rb(p, 469.2, 0), [T_('She has no displacement relative to the ground: to a stationary observer')])
ink_line(p, Rb(p, 497.4, 0), [T_('she stays in the same position on the walkway and never reaches the start.')])

# ---- p15 / Q14(b)(i) (4): show the work done is about 5 kJ ----
p = 14
ink_line(p, Rb(p, 212.8, 0), [T_('Distance along the ramp: d = v \u00d7 t = 1.9 m s'), sup('\u207b\u00b9'), T_(' \u00d7 25 s = 47.5 m')])
ink_line(p, Rb(p, 241.0, 0), [T_('The force along the slope is the component of the weight: F = mg sin 15\u00b0')])
ink_line(p, Rb(p, 269.2, 0), [T_('F = 45 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' \u00d7 sin 15\u00b0 = 114.3 N')])
ink_line(p, Rb(p, 297.4, 0), [T_('Work done = F \u00d7 d = 114.3 N \u00d7 47.5 m = 5429 J \u2248 5 kJ')])
note_line(p, Rb(p, 325.5, 0), 'or the height is 47.5 \u00d7 sin 15\u00b0 = 12.3 m and W = mgh = 45 \u00d7 9.81 \u00d7 12.3 = 5429 J')

# ---- p15 / Q14(b)(ii) (2): power developed on the staircase ----
p = 14
ink_line(p, Rb(p, 504.2, 0), [T_('The staircase reaches the same vertical height, so the work done is the same:')])
ink_line(p, Rb(p, 532.4, 0), [T_('P = W \u00f7 t = 5429 J \u00f7 12 s = 452 W \u2248 450 W')])
note_line(p, Rb(p, 560.6, 0), 'accept about 450 W (417 W if the 5 kJ show-that value is used)')
tail_value(p, 616.9, [T_('450 W')], label='Power')

# ---- p16 / Q15(a)(i) (1): how F was obtained ----
p = 15
ink_line(p, Rb(p, 530.8, 0), [T_('F = Mg \u2014 the weight of the total hanging mass M (M in kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(')')])

# ---- p16 / Q15(a)(ii) (2): how to calculate a using t ----
p = 15
ink_line(p, Rb(p, 615.0, 0), [T_('The trolley starts from rest (u = 0), so s = '), HALF, T_('at'), sup('2')])
ink_line(p, Rb(p, 643.2, 0), [T_('a = 2s \u00f7 t'), sup('2')])

# ---- p17 / Q15(a)(iii) (1): why the total mass stays constant ----
p = 16
ink_line(p, Rb(p, 150.9, 0), [T_('The trolley and the hanging masses are both being accelerated, so the')])
ink_line(p, Rb(p, 179.1, 0), [T_('total mass must stay constant to test the relationship between F and a.')])

# ---- p17 / Q15(b)(i) (1): sketch graph of F against a (drawn) ----
p = 16
polyline(doc[p], [(232.6, 388.7), (352.0, 291.0)], width=1.4)

# ---- p17 / Q15(b)(ii) (1): gradient of the graph ----
p = 16
ink_line(p, Rb(p, 481.2, 0), [T_('the total mass being accelerated \u2014 the trolley plus the hanging masses')])

# ---- p17 / Q15(c) (2): two disadvantages of a stopwatch ----
p = 16
ink_line(p, Rb(p, 585.3, 0), [T_('Reaction time \u2014 the watch is started and stopped by hand, adding a human')])
ink_line(p, Rb(p, 613.5, 0), [T_('reaction time error to the small measured time t.')])
ink_line(p, Rb(p, 641.7, 0), [T_('It is hard to judge the exact moment the trolley passes the markers')])
ink_line(p, Rb(p, 669.8, 0), [T_('(parallax), and the stopwatch may have a zero error.')])

# ---- p18 / Q16(a)(i) (2): show the mass per second is about 1e6 kg ----
p = 17
ink_line(p, Rb(p, 440.8, 0), [T_('m = \u03c1 \u00d7 flow rate = 997 kg m'), sup('\u207b\u00b3'), T_(' \u00d7 1060 m'), sup('3'), T_(' s'), sup('\u207b\u00b9')])
ink_line(p, Rb(p, 469.0, 0), [T_('m = 1.06 \u00d7 10'), sup('6'), T_(' kg each second \u2248 1 \u00d7 10'), sup('6'), T_(' kg')])

# ---- p18 / Q16(a)(ii) (2): show the power is about 2 GW ----
p = 17
ink_line(p, Rb(p, 633.5, 0), [T_('P = GPE lost each second = (m \u00f7 t) \u00d7 g \u00d7 h')])
ink_line(p, Rb(p, 661.7, 0), [T_('P = 1.06 \u00d7 10'), sup('6'), T_(' kg s'), sup('\u207b\u00b9'), T_(' \u00d7 9.81 N kg'), sup('\u207b\u00b9'), T_(' \u00d7 185 m = 1.92 \u00d7 10'), sup('9'), T_(' W')])
ink_line(p, Rb(p, 689.8, 0), [T_('P \u2248 2 GW')])

# ---- p19 / Q16(a)(iii) (3): electrical energy per year ----
p = 18
ink_line(p, Rb(p, 136.9, 0), [T_('Electrical power = 80% \u00d7 1.924 \u00d7 10'), sup('9'), T_(' W = 1.54 \u00d7 10'), sup('9'), T_(' W')])
ink_line(p, Rb(p, 165.1, 0), [T_('1 year = 60 \u00d7 60 \u00d7 24 \u00d7 365 s = 3.15 \u00d7 10'), sup('7'), T_(' s')])
ink_line(p, Rb(p, 193.2, 0), [T_('E = P t = 1.54 \u00d7 10'), sup('9'), T_(' W \u00d7 3.15 \u00d7 10'), sup('7'), T_(' s = 4.9 \u00d7 10'), sup('16'), T_(' J')])
note_line(p, Rb(p, 221.4, 0), 'accept (4.5 to 5.1) \u00d7 10\u00b9\u2076 J')
tail_value(p, 305.9, [T_('4.9 \u00d7 10'), sup('16'), T_(' J')], label='Electrical')

# ---- p19 / Q16(a)(iv) (1): why not all the power is converted ----
p = 18
ink_line(p, Rb(p, 390.1, 0), [T_('The water still has speed (kinetic energy) after passing through the')])
ink_line(p, Rb(p, 418.3, 0), [T_('turbines, and energy is transferred to the surroundings as heat by friction.')])

# ---- p19 / Q16(b) (2): salt water would give less power ----
p = 18
ink_line(p, Rb(p, 554.4, 0), [T_('The greater viscosity gives more friction between the salt water and the')])
ink_line(p, Rb(p, 582.6, 0), [T_('turbines, so energy is transferred away as thermal energy.')])
ink_line(p, Rb(p, 610.8, 0), [T_('The rate of flow is lower, so less mass of salt water reaches the turbine')])
ink_line(p, Rb(p, 638.9, 0), [T_('blades each second and less GPE is converted into electrical energy.')])

# ---- p20 / Q17(a)(i) (2): label tension and compression on the beam (drawn) ----
# concrete band at midspan y ~[373.2, 383.2]; steel band ~[386, 402.8]
p = 19
w_comp = F.text_length('Compression', 9.5)
w_tens = F.text_length('Tension', 9.5)
ink_at(p, 287 - w_comp / 2, 380.9, [T_('Compression')], size=9.5)
ink_at(p, 287 - w_tens / 2, 397.8, [T_('Tension')], size=9.5)

# ---- p20 / Q17(a)(ii) (2): why steel and concrete ----
p = 19
ink_line(p, Rb(p, 552.8, 0), [T_('Concrete is strong under compression, so it forms the top layer where the')])
ink_line(p, Rb(p, 581.0, 0), [T_('beam is squashed. Steel is strong under tension (it has a high UTS),')])
ink_line(p, Rb(p, 609.2, 0), [T_('so it carries the stretching force along the bottom of the beam.')])

# ---- p21 / Q17(b)(i) (2): property that breaks suddenly ----
p = 20
ink_line(p, Rb(p, 326.9, 0), [T_('Brittle.')])
ink_line(p, Rb(p, 355.1, 0), [T_('It breaks just after its limit of proportionality (the elastic limit),')])
ink_line(p, Rb(p, 383.2, 0), [T_('undergoing little or no plastic deformation before it breaks.')])

# ---- p21 / Q17(b)(ii) (4): visible signs that the steel is failing ----
p = 20
ink_line(p, Rb(p, 467.4, 0), [T_('Steel is ductile, so it stretches a long way before it breaks.')])
ink_line(p, Rb(p, 495.6, 0), [T_('When the applied stress passes the elastic limit (the yield point), the')])
ink_line(p, Rb(p, 523.8, 0), [T_('steel becomes plastic: there is a large increase in strain for little or')])
ink_line(p, Rb(p, 551.9, 0), [T_('no increase in stress.')])
ink_line(p, Rb(p, 580.1, 0), [T_('So the steel beam would visibly stretch, neck or distort (permanent')])
ink_line(p, Rb(p, 608.3, 0), [T_('deformation), and the concrete layer would crack.')])

# ---- p22 / Q17(c)(i) (2): Young modulus from the graph ----
p = 21
ink_line(p, Rb(p, 516.9, 0), [T_('Use the gradient of the straight section through the origin:')])
ink_line(p, Rb(p, 545.1, 0), [T_('E = stress \u00f7 strain = 150 \u00d7 10'), sup('6'), T_(' Pa \u00f7 (0.85 \u00d7 10'), sup('\u22123'), T_(')')])
ink_line(p, Rb(p, 573.2, 0), [T_('E = 176.5 \u00d7 10'), sup('9'), T_(' Pa \u2248 1.8 \u00d7 10'), sup('11'), T_(' Pa')])
note_line(p, Rb(p, 601.4, 0), 'accept 170 to 180 GPa \u2014 e.g. 155 MPa \u00f7 0.90 \u00d7 10\u207b\u00b3 = 172 GPa')
tail_value(p, 629.6, [T_('1.8 \u00d7 10'), sup('11'), T_(' Pa')], label='Young')

# ---- p23 / Q17(c)(ii) (2): elastic limit and yield point ----
p = 22
ink_line(p, Rb(p, 150.9, 0), [T_('Elastic limit \u2014 the point at which the steel stops behaving elastically:')])
ink_line(p, Rb(p, 179.1, 0), [T_('beyond it, plastic deformation begins, and it no longer returns to its')])
ink_line(p, Rb(p, 207.2, 0), [T_('original length when the deforming force is removed.')])
ink_line(p, Rb(p, 235.4, 0), [T_('Yield point \u2014 beyond it, a large extension (strain) occurs for little or')])
ink_line(p, Rb(p, 263.6, 0), [T_('no increase in the applied load (stress).')])

# ---- p25 / Q18(a)(i) (2): complete the free-body diagram (drawn) ----
p = 24
arrow(doc[p], 297.6, 161.0, 297.6, 136.0)          # upthrust, vertically upwards from the dot
note_at(p, 306, 147, 'Upthrust', size=11.5)
arrow(doc[p], 293.2, 168.5, 293.2, 195.5, width=1.3, head=5.5)   # drag, down beside W
note_at(p, 256, 190, 'Drag', size=11.5)

# ---- p25 / Q18(a)(ii) (1): expression for the forces ----
p = 24
ink_line(p, Rb(p, 296.5, 0), [T_('Upthrust \u2212 weight \u2212 drag = 0 \u2014 the resultant force is zero (constant velocity)')])

# ---- p25 / Q18(a)(iii) (4) QWC: changes in the upthrust ----
p = 24
ink_line(p, Rb(p, 404.2, 0), [T_('As the balloon rises the density of the surrounding air decreases, so the')])
ink_line(p, Rb(p, 431.9, 0), [T_('difference between the density of the air and the helium decreases, and')])
ink_line(p, Rb(p, 459.7, 0), [T_('so the upthrust decreases (U = weight of displaced air = '), sub('\u03c1air'), T_(' g V).')])
ink_line(p, Rb(p, 487.4, 0), [T_('As the height increases the envelope expands, so the volume of the balloon')])
ink_line(p, Rb(p, 515.2, 0), [T_('and of the displaced air increases \u2014 by itself this would increase the')])
ink_line(p, Rb(p, 542.9, 0), [T_('upthrust, because a greater weight of air would be displaced.')])
ink_line(p, Rb(p, 570.7, 0), [T_('But the effect of the falling air density is greater than the effect of')])
ink_line(p, Rb(p, 598.4, 0), [T_('the increasing volume, so overall the upthrust decreases until it equals')])
ink_line(p, Rb(p, 626.2, 0), [T_('the weight (changes in g at these heights are negligible).')])

# ---- p25 / Q18(a)(iv) (2): velocity of the balloon from the graph ----
p = 24
ink_line(p, Rb(p, 695.9, 0), [T_('The velocity is the gradient of the height\u2013time graph:')])
ink_line(p, Rb(p, 723.7, 0), [T_('v = 35,000 m \u00f7 7200 s = 4.9 m s'), sup('\u207b\u00b9')])
note_line(p, Rb(p, 751.4, 0), 'accept 4.75 to 4.94 m s\u207b\u00b9 (read-offs from the graph vary)')
tail_value(p, 779.2, [T_('4.9 m s'), sup('\u207b\u00b9')], label='Velocity')

# ---- p26 / Q18(b)(i) (2): show the theoretical speed is about 500 m/s ----
p = 25
ink_line(p, Rb(p, 164.9, 0), [T_('Ignoring air resistance (falling from rest):')])
ink_line(p, Rb(p, 193.1, 0), [T_('v = u + at = 0 + 9.81 m s'), sup('\u207b\u00b2'), T_(' \u00d7 50 s')])
ink_line(p, Rb(p, 221.2, 0), [T_('v = 490.5 m s'), sup('\u207b\u00b9'), T_(' \u2248 500 m s'), sup('\u207b\u00b9')])

# ---- p26 / Q18(b)(ii) (1): why the actual speed was less ----
p = 25
ink_line(p, Rb(p, 357.6, 0), [T_('Air resistance acted on Baumgartner during the fall, reducing his downward')])
ink_line(p, Rb(p, 385.7, 0), [T_('acceleration \u2014 380 m s'), sup('\u207b\u00b9'), T_(' is about his terminal velocity.')])

# ---- p26 / Q18(c) (2): speed of sound at 20 km ----
p = 25
ink_line(p, Rb(p, 507.9, 0), [T_('Mach number = speed of object \u00f7 speed of sound')])
ink_line(p, Rb(p, 536.1, 0), [T_('speed of sound = 380 m s'), sup('\u207b\u00b9'), T_(' \u00f7 1.2 = 317 m s'), sup('\u207b\u00b9')])
tail_value(p, 592.4, [T_('317 m s'), sup('\u207b\u00b9')], label='Speed')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
