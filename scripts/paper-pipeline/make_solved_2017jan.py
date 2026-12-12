"""
WPH01/01 January 2017 - solved paper generator.
Layer: original vector QP pages (P48360A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as January 2016 / June 2015).
  * answers copied from the January 2017 mark scheme (WPH01_01_rms_20170301)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings (user choice of dark blue)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, with a
    short side note beside it
  * drawn ink where the paper asks for it:
      Q13        velocity-time graph on the printed graph paper, with the ink
                 scale numbers (1 square = 0.1 m s-1, 1 square = 0.01 s)
      Q15(b)     parachute sketch on the printed velocity-time graph
      Q17(c)(ii) unloading line on the printed W vs dy graph
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2017-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2017-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P48360A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Thursday 12 January 2017' in _all_qp
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2017-jan-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'January 2017' in _all_ms and 'WPH01' in _all_ms

def W(seg, size):
    w = 0.0
    for k, s in seg:
        if k == 't':
            w += F.text_length(s, size)
        elif k in ('sup', 'sub'):
            w += F.text_length(s, 8.3)
        elif k == 'root':
            w += F.text_length('\u221a', size) + F.text_length(s, size)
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
    return x

# ---------- ink helpers ----------
CHECKS = []

def ink_line(pno, row_y, segs, size=11.5, x=47):
    page = doc[pno]
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5):
    page = doc[pno]
    if x + W(segs, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, size), 1)))
    draw_seg(page, x, y, segs, size, INK)

def note_line(pno, row_y, text, x=47, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def note_at(pno, x, y, text, size=9.5):
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    doc[pno].insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def tail_write(pno, y, segs, x=360):
    """Write the final value on the printed dotted tail of a 'Label =' line."""
    if x + W(segs, 11.5) > RIGHT:
        CHECKS.append((pno + 1, round(x + W(segs, 11.5), 1)))
    draw_seg(doc[pno], x, y - 1.8, segs, 11.5, INK)

def mcq_mark(pno, bx, by, note_x, note_y, note_lines):
    """Bold cross inside the printed option box of the CORRECT option."""
    page = doc[pno]
    cx, cy = bx + 3.15, by + 3.15
    a = 2.9
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)
    for i, ln in enumerate(note_lines):
        note_at(pno, note_x, note_y + i * 13.0, ln)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 3, 12: 4, 13: 5, 14: 5, 15: 12, 16: 14, 17: 11, 18: 16}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'D', 3: 'A', 4: 'C', 5: 'C', 6: 'C', 7: 'B', 8: 'B', 9: 'D', 10: 'C'}
assert round(0.5 * 1.8 * 9.81 * 0.080, 2) == 0.71            # MCQ 10
assert abs(math.sqrt(20 ** 2 + 20 ** 2) - 28.3) < 0.1        # MCQ 4
assert abs(2.4e-5 * 1000 * 9.81 - 0.235) < 0.001             # MCQ 7 upthrust
assert abs(3.2e3 / (0.5 * 10 ** 2) - 64) < 1e-9              # Q11
assert abs(9.81 * 0.42 - 4.12) < 0.001                       # Q13
assert round(85.0 * 9.81, 1) == 833.9                        # Q16(b)(i)
assert round((85.0 * 9.81 - 620) / math.sin(math.radians(35)), 0) == 373
assert round(400 * math.cos(math.radians(35))) == 328        # show that route
assert round(373 * math.cos(math.radians(35)), 1) == 305.5   # Q16(b)(ii)
assert round((85 * 9.8 - 620) * math.cos(math.radians(35)) / math.sin(math.radians(35))) == 304
assert round((85.0 + 90.0) * 0.200, 1) == 35.0               # Q16(b)(iii)
assert round(35 + 306) == 341 and round(341, -1) == 340
assert round(35 + 328) == 363                                # show that route
assert abs(0.055 * 0.22 / (2 * 7.0) - 8.64e-4) < 1e-6        # Q17(c)(i)
assert abs(30 / 2.0e-7 - 1.50e8) < 1e6
assert abs(8.64e-4 / 0.65 - 1.33e-3) < 1e-5
assert abs(1.50e8 / 1.33e-3 - 1.13e11) < 1e9
assert round(9.81 * 4.0, 1) == 39.2                          # Q18(b)(i)
assert round(math.degrees(math.atan(39.2 / 28)), 2) == 54.46
assert abs(0.5 * 9.81 * 4.0 ** 2 - 78.5) < 0.05              # Q18(b)(ii)
assert abs(78.5 / math.sin(math.radians(35)) - 136.9) < 0.05
assert abs(60 + 1.8 * 16.9 - 90.4) < 0.05

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme page 7 (1D 2D 3A 4C 5C 6C 7B 8B 9D 10C)
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_y, note_x, note_y, note lines)
    (1, 60.5, 266.4, 160, 267.9,
     ['J = N m = (kg m s\u207b\u00b2) \u00d7 m = kg m\u00b2 s\u207b\u00b2']),
    (1, 60.5, 542.4, 170, 543.9,
     ['Ek = \u00bd mv\u00b2 so the graph of Ek against v',
      'would have the same shape as a y = x\u00b2 graph.']),
    (2, 64.9, 134.4, 130, 135.9,
     ['work done = Fd, and mgd would use the gravitational',
      'force rather than the applied force F.']),
    (2, 64.9, 590.5, 360, 592.0,
     ['distance = 20 + 20 = 40 km and the',
      'displacement is \u221a(20\u00b2 + 20\u00b2) km.']),
    (3, 60.5, 290.4, 160, 291.9,
     ['a metre rule measures to 3 sf so 0.850 m.']),
    (3, 74.9, 518.4, 42.5, 570.5,
     ['the stopwatch results vary (not reliable), the data logger results are reliable, both methods valid.']),
    (4, 64.9, 326.4, 310, 327.9,
     ['the reading decreases by the upthrust, the weight of',
      'the displaced water, (2.4 \u00d7 10\u207b\u2075 \u00d7 1000 \u00d7 9.81) N.']),
    (4, 64.9, 686.5, 185, 688.0,
     ['the right-hand half has double the density but half the diameter, so it weighs',
      'half as much as the left half, and the balance point is to the left of O.']),
    (5, 60.5, 362.4, 352, 363.9,
     ['so the spans need steel reinforcement.']),
    (5, 60.5, 530.4, 150, 531.9,
     ['W = \u00bdF\u0394x = \u00bd \u00d7 (1.8 \u00d7 9.81 N) \u00d7 (0.120 \u2212 0.040) m',
      '= 0.71 J.']),
]
for pno, bx, by, nx, ny, nlines in MCQ:
    mcq_mark(pno, bx, by, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11 (3): mass of air per second ----
p = 6
ink_line(p, 208.1, [t_('3.2 \u00d7 10\u00b3 W = \u00bd \u00d7 (mass per second) \u00d7 (10 m s'), sup('\u207b\u00b9'), t_(')\u00b2')])
ink_line(p, 236.2, [t_('mass per second = 64 kg s'), sup('\u207b\u00b9')])
note_line(p, 264.4, 'Or use of input power = Ek per unit time (accept energy / time).')
tail_write(p, 377.1, [t_('64 kg s'), sup('\u207b\u00b9')], x=410)

# ---- p7 / Q12(a) (2): Hooke's law ----
ink_line(p, 501.8, [t_('The extension is (directly) proportional to the force')])
ink_line(p, 529.9, [t_('if the limit of proportionality is not exceeded.')])

# ---- p7 / Q12(b) (2): beyond Hooke's law region ----
ink_line(p, 665.0, [t_('There is a greater extension for the same increase in force')])
ink_line(p, 693.2, [t_('so the extension is not proportional to the (applied) force.')])
ink_line(p, 721.4, [t_('Beyond the elastic limit it will plastically deform (it will not return to its original length),')])
ink_line(p, 749.5, [t_('until the elastic limit it will return to its original length when the (applied) force is removed.')])

# ---- p8 / Q13 (5): velocity-time graph on the printed graph paper ----
p = 7
ink_line(p, 176.0, [t_('v = u + at = 0 + (9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 0.42 s)')])
ink_line(p, 201.3, [t_('v = 4.12 m s'), sup('\u207b\u00b9'), t_(' (4.1 m s'), sup('\u207b\u00b9'), t_(' on the graph)')])
note_line(p, 226.7, 'The negative version of this graph (taking positive as upwards) is also accepted.')
# printed grid: origin (103.5, 513.4), 10 squares = 1 m s-1 and = 0.1 s
OX, OY, SX, SY = 103.5, 513.4, 46.45, 46.45
for k, lab, x in ((5, '5', 94.8), (4, '4', 94.8), (3, '3', 94.8), (2, '2', 94.8), (1, '1', 94.8),
                  (0, '0', 94.8), (-1, '\u22121', 89.1), (-2, '\u22122', 89.1),
                  (-3, '\u22123', 89.1), (-4, '\u22124', 89.1), (-5, '\u22125', 89.1)):
    note_at(p, x, OY - k * SX + 3.2, lab)
for k in range(1, 9):
    note_at(p, OX + k * SY - 7.2, OY + 14.0, '0.' + str(k))
x042 = OX + 0.42 / 0.1 * SX
x084 = OX + 0.84 / 0.1 * SX
y41 = OY - 4.1 * SY
doc[p].draw_line((OX, OY), (x042, y41), color=INK, width=1.5)
doc[p].draw_line((x042, y41), (x042, OY + 4.1 * SY), color=INK, width=1.5)
doc[p].draw_line((x042, OY + 4.1 * SY), (x084, OY), color=INK, width=1.5)
note_at(p, 268, 326, '4.1')
note_at(p, 236, 708, '\u22124.1')

# ---- p9 / Q14(a) (3): drawing glass into strands ----
p = 8
ink_line(p, 159.4, [t_('At low temperatures the glass is brittle')])
ink_line(p, 186.1, [t_('at high temperatures it is ductile (the viscosity decreases).')])
ink_line(p, 212.9, [t_('Brittle means little or no plastic extension and ductile means large plastic extension.')])

# ---- p9 / Q14(b) (2): glass blowing ----
ink_line(p, 647.7, [t_('At higher temperatures the viscosity is lower')])
ink_line(p, 674.4, [t_('so the glass can then flow (and be manipulated into shapes).')])

# ---- p10 / Q15(a) (4): shape of the skydiver graph ----
p = 9
ink_line(p, 394.5, [t_('Initially the weight is the only force acting, so the drag is zero')])
ink_line(p, 422.7, [t_('and the acceleration is g (the maximum),')])
ink_line(p, 450.9, [t_('the drag increases as the velocity increases (drag is proportional to the speed),')])
ink_line(p, 479.0, [t_('so the resultant force decreases')])
ink_line(p, 507.2, [t_('until the drag equals the weight, when the acceleration is zero and the')])
ink_line(p, 535.4, [t_('gradient is zero (terminal velocity is reached).')])
# p10 graph (Q15 b): curve ends at (363.5, 144.0); axis y = 291.8, 5.67 pt per s,
# 2.835 pt per m s-1. Sketch the parachute motion from t = 50 s.
doc[p].draw_line((363.5, 144.0), (391.9, 277.9), color=INK, width=1.5)
doc[p].draw_line((391.9, 277.9), (520.0, 277.9), color=INK, width=1.5)

# ---- p11 / Q15(c)(i) (2) ----
p = 10
ink_line(p, 126.9, [t_('The terminal velocity increases as the weight (mass) of the skydiver increases')])
ink_line(p, 155.0, [t_('because a greater drag force is needed to equal the increased weight')])
ink_line(p, 183.2, [t_('(to make the resultant force zero).')])

# ---- p11 / Q15(c)(ii) (2) ----
ink_line(p, 277.5, [t_('He should increase the drag force')])
ink_line(p, 305.7, [t_('by making a less streamlined shape as he falls (increasing his surface area).')])

# ---- p11 / Q15(d) (2): apparent upward movement ----
ink_line(p, 518.2, [t_('The skydiver with the open parachute slows down')])
ink_line(p, 546.3, [t_('while the skydiver filming remains at (constant) terminal velocity,')])
ink_line(p, 574.5, [t_('so the film shows a relative velocity between the two skydivers.')])

# ---- p12 / Q16(a)(i) (1) + (a)(ii) (2) ----
p = 11
ink_line(p, 539.0, [t_('The pull of the box on the man and the pull of the man on the box.')])
ink_at(p, 100, 645.1, [t_('(they) act on different objects (in opposite directions).')])
ink_at(p, 97, 673.3, [t_('(they are the same) type of force (along the same line of action).')])

# ---- p13 / Q16(b)(i) (4): show that the pull is about 400 N ----
p = 12
ink_line(p, 174.8, [t_('W = mg = 85.0 \u00d7 9.81 = 833.9 N')])
ink_line(p, 203.0, [t_('resolving vertically, mg \u2212 620 N = T sin35\u00b0')])
ink_line(p, 231.2, [t_('T = (833.9 \u2212 620) \u00f7 sin35\u00b0 = 373 N')])
ink_line(p, 259.3, [t_('which is about 400 N (to 1 significant figure).')])

# ---- p13 / Q16(b)(ii) (3): friction between box and ground ----
ink_line(p, 434.0, [t_('at constant speed the resultant horizontal force is zero')])
ink_line(p, 462.2, [t_('so the frictional force F = T cos35\u00b0 = 373 \u00d7 cos35\u00b0')])
ink_line(p, 490.3, [t_('F = 305.5 N = 310 N (to 2 significant figures).')])
note_line(p, 518.5, '(F = 328 N using the show that value of 400 N, and F = 304 N using g = 9.8.)')
tail_write(p, 603.0, [t_('310 N')], x=340)

# ---- p14 / Q16(b)(iii) (4): friction between ground and man ----
p = 13
ink_line(p, 174.8, [t_('the resultant force on the man and box, F = (85.0 + 90.0) \u00d7 0.200 = 35 N')])
ink_line(p, 203.0, [t_('F = friction on man \u2212 friction on box')])
ink_line(p, 231.2, [t_('35 N = friction on man \u2212 306 N')])
ink_line(p, 259.3, [t_('friction on man = 341 N = 340 N (to 2 significant figures).')])
note_line(p, 287.5, '(363 N using the show that value of 400 N.)')
tail_write(p, 400.1, [t_('340 N')], x=402)

# ---- p16 / Q17(a) (2): measuring the diameter ----
p = 15
ink_line(p, 502.5, [t_('take several readings of the diameter along the wire (at different orientations)')])
ink_line(p, 530.7, [t_('and calculate the mean, using a micrometer screw gauge (or digital callipers).')])

# ---- p16 / Q17(b) (2): why the optical lever ----
ink_line(p, 681.3, [t_('the extension of the wire is very small')])
ink_line(p, 709.5, [t_('the optical lever magnifies this small movement (reducing the percentage uncertainty).')])

# ---- p17 / Q17(c)(i) (5): Young modulus from the graph ----
p = 16
ink_line(p, 492.5, [t_('using a corresponding pair of points within the linear region, (\u0394y, W) = (0.22 m, 30 N),')])
ink_line(p, 516.4, [t_('\u0394l = (0.055 m \u00d7 0.22 m) \u00f7 (2 \u00d7 7.0 m) = 8.64 \u00d7 10'), sup('\u207b\u2074'), t_(' m')])
ink_line(p, 540.4, [t_('\u03c3 = F \u00f7 A = 30 \u00f7 (2.0 \u00d7 10'), sup('\u22127'), t_(') = 1.50 \u00d7 10\u2078 Pa')])
ink_line(p, 564.3, [t_('\u03b5 = \u0394l \u00f7 l = (8.64 \u00d7 10'), sup('\u207b\u2074'), t_(') \u00f7 0.65 = 1.33 \u00d7 10'), sup('\u207b\u00b3')])
ink_line(p, 588.2, [t_('E = \u03c3 \u00f7 \u03b5 = (1.50 \u00d7 10\u2078) \u00f7 (1.33 \u00d7 10'), sup('\u207b\u00b3'), t_(') = 1.13 \u00d7 10\u00b9\u00b9 Pa')])
note_line(p, 612.1, '(accept (1.0 \u2212 1.2) \u00d7 10\u00b9\u00b9 Pa, or use of the gradient of the linear region.)')
tail_write(p, 683.9, [t_('1.13 \u00d7 10\u00b9\u00b9 Pa')], x=393)
# p17 graph (Q17 c ii): curve ends at (461.7, 126.2); W = 0 line at y = 313.8,
# 113.4 pt per 1.0 m of dy. Unloading line joins the curve end and reaches
# W = 0 at dy = 2.4 m (permanent deformation).
doc[p].draw_line((461.7, 126.2), (408.2, 313.8), color=INK, width=1.5)

# ---- p18 / Q18(a) (4): safer landing from a lower start ----
p = 17
ink_line(p, 421.2, [t_('starting at a lower position decreases the initial gravitational potential energy')])
ink_line(p, 449.4, [t_('so the kinetic energy at take-off is lower.')])
ink_line(p, 477.6, [t_('The ski jumper travels a smaller distance (the velocity during the flight is lower)')])
ink_line(p, 505.7, [t_('and the landing velocity (and so the impact force) is lower, which makes the jump safer.')])

# ---- p19 / Q18(b)(i) (4): angle just before landing ----
p = 18
ink_line(p, 146.6, [t_('vertical component of the velocity, v = u + at = 0 + (9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 4.0 s)')])
ink_line(p, 170.5, [t_('v = 39.2 m s'), sup('\u207b\u00b9')])
ink_line(p, 194.4, [t_('angle to the horizontal = tan'), sup('\u207b\u00b9'), t_('(39.2 \u00f7 28) = 54.46\u00b0')])
tail_write(p, 314.0, [t_('54\u00b0')], x=430)

# ---- p19 / Q18(b)(ii) (4): points scored ----
ink_line(p, 612.1, [t_('vertical distance fallen, s = \u00bdgt\u00b2 = \u00bd \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 (4.0 s)\u00b2 = 78.5 m')])
ink_line(p, 636.0, [t_('distance along the slope = 78.5 \u00f7 sin35\u00b0 = 136.9 m')])
ink_line(p, 659.9, [t_('distance beyond the k-point = 136.9 \u2212 120 = 16.9 m')])
ink_line(p, 683.8, [t_('points scored = 60 + (1.8 \u00d7 16.9) = 90.4 points')])
tail_write(p, 779.5, [t_('90.4')], x=441)

# ---- p20 / Q18(c) (4): one other force ----
p = 19
ink_line(p, 164.8, [t_('air resistance (drag due to the air)')])
ink_line(p, 193.0, [t_('it reduces the vertical acceleration (and causes a horizontal deceleration),')])
ink_line(p, 221.2, [t_('so the velocity is reduced')])
ink_line(p, 249.4, [t_('and the ski jumper travels a shorter distance, landing higher up the slope.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
