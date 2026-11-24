"""
WPH01/01 January 2016 - solved paper generator.
Layer: original vector QP pages (P46951A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as June 2015 / January 2015).
  * answers copied from the January 2016 mark scheme (IA043307) and linked
    with because / so / and so; nothing self-invented
  * ALL ink in DARK KHAKI (0.741, 0.718, 0.420), one colour for main answers,
    alternatives, notes, box marks and drawings (user choice of khaki vs
    dark khaki, dark khaki being the readable one on white paper)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option,
    exactly like the user's screenshot, with a short side note beside it
  * drawn ink where the paper asks for it:
      Q16(b)    velocity-time graph on the printed axes (with the ink scale
                numbers 1-4 on the velocity axis, 1 tick = 1 m s-1)
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2016-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2016-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.741, 0.718, 0.420)      # dark khaki #BDB76B, one colour for everything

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

def arrow(page, x0, y0, x1, y1, width=1.4, head=6.5):
    page.draw_line((x0, y0), (x1, y1), color=INK, width=width)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    bx, by = x1 - ux * head, y1 - uy * head
    h = head * 0.42
    page.draw_polyline([(bx + px * h, by + py * h), (x1, y1), (bx - px * h, by - py * h)],
                       color=INK, fill=INK, width=0.5, closePath=True)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 4, 12: 4, 13: 6, 14: 4, 15: 7, 16: 12, 17: 8, 18: 14, 19: 11}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
assert round(5.0 * 9.81 * 1.5, 1) == 73.6                    # 11(b)
assert round(math.sqrt(2 * 0.080 / 9.81), 3) == 0.128        # 18(c)(i)
assert round(1.70 / 0.16, 1) == 10.6                         # 18(c)(ii)
assert round(10.6 * 0.13, 2) == 1.38
assert round(15 ** 2 / (2 * 39), 2) == 2.88                  # 19(a)(i)
assert abs(630 / 200 - 3.15) < 1e-9                          # -> maximum a = 3.2 to 2 sf
assert round(200 * 15 ** 2 / (2 * 39)) == 577                # F in (a)(i) -> 580 N
assert round(math.degrees(math.atan(0.32)), 1) == 17.7       # 19(b)(ii)
assert round(50 / (0.070 ** 2)) == 10204                     # 15(b)(i)
assert round(0.020 / 0.070, 3) == 0.286
assert round(10204 / 0.286) == 35678
assert round(0.5 * 0.12 * 3.2 ** 2, 2) == 0.61               # 16(d)(i)
assert round(0.5 * 0.12 * 3.2 ** 2 / 1.6, 2) == 0.38         # 16(d)(ii)
assert abs(3.2 * (1.4 + 7) / 2 - 13.44) < 1e-9               # 16(c)
assert round(0.5 * 9.81 * 16) == 78                          # MCQ 3
assert round(10 * 2.6 * 9.81) == 255                         # MCQ 5

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme page 7 (1C 2C 3C 4B 5D 6D 7D 8C 9A 10B)
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_y, note_x, note_y, note lines)
    (1, 61.5, 315.8, 310, 316,
     ['time is a scalar quantity and force',
      'is a vector, so row C is correct.']),
    (1, 61.5, 639.9, 240, 600,
     ['at constant speed the resultant horizontal force is zero,',
      'so the truck pulls the car with the tension T.']),
    (2, 65.9, 171.9, 240, 130,
     ['s = \u00bdgt\u00b2 = \u00bd \u00d7 9.81 m s\u207b\u00b2 \u00d7 (4.0 s)\u00b2 = 78 m, so about 80 m.']),
    (2, 65.9, 351.9, 82, 431,
     ['a brittle material undergoes elastic deformation, with little',
      'or no plastic deformation (the table row B).']),
    (2, 65.9, 615.9, 240, 550,
     ['W = mg = 10 kg \u00d7 2.6 \u00d7 9.81 N kg\u207b\u00b9 = 255 N, so about 260 N.']),
    (3, 61.5, 375.8, 240, 270,
     ['the extension is 0.050 m (the length doubles from 5.0 cm), so',
      'E = \u00bdF\u0394x = \u00bd \u00d7 0.030 \u00d7 9.81 \u00d7 0.050.']),
    (3, 61.5, 699.9, 240, 634,
     ['the diameter is given to only 2 significant figures, so the',
      'density is stated to 2 significant figures, 9.0 \u00d7 10\u00b3 kg m\u207b\u00b3.']),
    (4, 65.9, 471.9, 240, 430,
     ['the extension graph starts at the origin (R), and the length',
      'graph starts at the natural length (Q), so R and Q.']),
    (4, 65.9, 579.9, 330, 586,
     ['the straight-line graphs show F proportional',
      'to extension, which is Hooke\u2019s law.']),
    (5, 392.7, 267.8, 47, 540,
     ['in B the dashed line is drawn from the start of the journey to the',
      'finish, so it is the resultant displacement of 90 m east and 50 m north.']),
]
for pno, bx, by, nx, ny, nlines in MCQ:
    mcq_mark(pno, bx, by, nx, ny, nlines)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (2): how the two formulae are equivalent ----
p = 6
ink_line(p, 380.6, [t_('Work done (against gravity) is equal to the (gain in) gravitational')])
ink_line(p, 408.8, [t_('potential energy, because the distance moved is the height the box')])
ink_line(p, 437.0, [t_('is raised by (h = s) and the force to be used is equal to the weight (F = mg).')])

# ---- p7 / Q11(b) (2): increase in gravitational potential energy ----
p = 6
ink_line(p, 591.8, [t_('\u0394E'), sub('grav'), t_(' = mg\u0394h = 5.0 kg \u00d7 9.81 N kg'), sup('\u207b\u00b9'), t_(' \u00d7 1.5 m')])
ink_line(p, 620.0, [t_('\u0394E'), sub('grav'), t_(' = 73.6 J = 74 J (to 2 significant figures)')])
tail_write(p, 704.5, [t_('74 J')])

# ---- p8 / Q12(a) (1): acceleration independent of mass ----
p = 7
ink_line(p, 240.8, [t_('F = ma and W = mg, so mg = ma and the masses cancel,')])
ink_line(p, 269.0, [t_('giving a = g (the acceleration is independent of the mass).')])

# ---- p8 / Q12(b)(i) (1): the equation for g ----
p = 7
ink_line(p, 367.5, [t_('s = ut + \u00bdat\u00b2 with u = 0, so s = \u00bdat\u00b2')])
note_line(p, 395.7, 'allow g for a and h for s.')

# ---- p8 / Q12(b)(ii) (2): error giving a greater than expected g ----
p = 7
ink_line(p, 504.0, [t_('Parallax in measuring s, giving a larger value for s (than the')])
ink_line(p, 532.2, [t_('actual value), so g comes out greater than expected.')])
note_line(p, 560.4, 'Or the ruler was not vertical/perpendicular, which also gives a larger s.')
note_line(p, 588.6, 'Or an incorrect frame rate (or a non-zero initial velocity), giving a')
note_line(p, 616.7, 'lower value for the measured time.')

# ---- p9 / Q13(a)(i) (1): strength ----
p = 8
ink_line(p, 144.7, [t_('The stress needed to fracture or break the material.')])

# ---- p9 / Q13(a)(ii) (1): hardness ----
p = 8
ink_line(p, 256.7, [t_('Resistance to indentation or scratching (resistance to plastic')])
ink_line(p, 282.7, [t_('deformation of the surface).')])

# ---- p9 / Q13(b) (4): why brass suits keys ----
p = 8
ink_line(p, 580.8, [t_('Brass is strong (its breaking stress is much greater than the 10 MPa')])
ink_line(p, 606.8, [t_('stress in the lock), so the key will not break.')])
ink_line(p, 632.8, [t_('The 10 MPa stress is below the elastic limit (about 300 MPa), so any')])
ink_line(p, 658.8, [t_('deformation of the key would be elastic and the key would keep its')])
ink_line(p, 684.8, [t_('shape when the force is removed.')])
note_line(p, 710.8, 'Or stiff (a high Young\u2019s modulus), so the key would not change shape as it is being used.')

# ---- p10 / Q14* (4) QWC: why the new trailer uses less fuel ----
p = 9
ink_line(p, 443.8, [t_('The new trailer is more streamlined, so the air flow over it is more')])
ink_line(p, 472.0, [t_('laminar (the turbulent air flow is reduced, with fewer eddies behind')])
ink_line(p, 500.2, [t_('the trailer).')])
ink_line(p, 528.3, [t_('The drag (air resistance) on it is therefore less, so less energy is')])
ink_line(p, 556.5, [t_('transferred to the air, and less power is needed from the engine to')])
ink_line(p, 584.7, [t_('keep the same speed, so less fuel is used.')])
note_line(p, 612.9, 'Allow the converse argument for the traditional trailer.')

# ---- p11 / Q15(a) (2): unit of the Young modulus ----
p = 10
ink_line(p, 112.9, [t_('stress = force \u00f7 area, so the unit of stress is N \u00f7 m\u00b2 = N m'), sup('\u207b\u00b2')])
ink_line(p, 138.9, [t_('strain = extension \u00f7 original length, so the unit of strain is m \u00f7 m')])
ink_line(p, 164.9, [t_('E = stress \u00f7 strain = N m'), sup('\u207b\u00b2'), t_(' \u00f7 (m/m), so the unit of E is N m'), sup('\u207b\u00b2'), t_(', as required.')])

# ---- p11 / Q15(b)(i) (3): Young modulus of the foam ----
p = 10
ink_line(p, 477.3, [t_('\u03c3 = F \u00f7 A = 50 N \u00f7 (0.070 m \u00d7 0.070 m) = 10 204 Pa')])
ink_line(p, 503.3, [t_('\u03b5 = \u0394x \u00f7 x = 0.020 m \u00f7 0.070 m = 0.286')])
ink_line(p, 529.3, [t_('E = \u03c3 \u00f7 \u03b5 = 10 204 Pa \u00f7 0.286 = 35 678 Pa')])
tail_write(p, 607.3, [t_('3.6 \u00d7 10'), sup('4'), t_(' Pa')])

# ---- p11 / Q15(b)(ii) (2): effect of the wrong assumption ----
p = 10
ink_line(p, 701.6, [t_('The cross-sectional area would get bigger, and this would give a smaller')])
ink_line(p, 727.6, [t_('value for the Young modulus (the value already calculated is too large).')])

# ---- p12 / Q16(a) (2): show the maximum velocity is about 3 m/s ----
p = 11
ink_line(p, 684.9, [t_('v = u + at = 0 + (2.0 m s'), sup('\u207b\u00b2'), t_(' \u00d7 1.6 s)')])
ink_line(p, 713.0, [t_('v = 3.2 m s'), sup('\u207b\u00b9')])

# ---- p13 / Q16(b) (3): the velocity-time graph on the printed axes ----
p = 12
# printed axes: origin (85.1, 327.4), time 56.7 pt per s, velocity ticks
# every 56.75 pt with no numbers, so ink the scale 1-4 (1 tick = 1 m s-1)
X0, Y0, TX, VY = 85.1, 327.4, 56.7, 56.75
for k in (1, 2, 3, 4):
    note_at(p, 70, Y0 - k * VY + 3.2, str(k), size=9.5)
x1, x2, x3 = X0 + 1.6 * TX, X0 + 3.0 * TX, X0 + 7.0 * TX
yv = Y0 - 3.2 * VY
doc[p].draw_line((X0, Y0), (x1, yv), color=INK, width=1.5)
doc[p].draw_line((x1, yv), (x2, yv), color=INK, width=1.5)
doc[p].draw_line((x2, yv), (x3, Y0), color=INK, width=1.5)
note_at(p, 196, yv - 7, '3.2', size=9.5)

# ---- p13 / Q16(c) (3): total distance travelled ----
p = 12
ink_line(p, 621.7, [t_('s = area under the graph (trapezium method),')])
ink_line(p, 648.7, [t_('s = 3.2 m s'), sup('\u207b\u00b9'), t_(' \u00d7 (1.4 s + 7 s) \u00f7 2 = 13.44 m')])
ink_line(p, 675.7, [t_('so the total distance travelled is 13 m (to 2 significant figures).')])
note_line(p, 702.7, 'using the show that value of 3 m s\u207b\u00b9 gives s = 12.6 m (full ecf).')
tail_write(p, 784.9, [t_('13 m')])

# ---- p14 / Q16(d)(i) (2): maximum kinetic energy ----
p = 13
ink_line(p, 136.9, [t_('E'), sub('k'), t_(' = \u00bdmv\u00b2 = \u00bd \u00d7 0.12 kg \u00d7 (3.2 m s'), sup('\u207b\u00b9'), t_(')'), sup('2')])
ink_line(p, 165.1, [t_('E'), sub('k'), t_(' = 0.61 J')])
note_line(p, 193.2, 'using the show that value of 3 m s\u207b\u00b9 gives 0.54 J (ecf).')
tail_write(p, 277.7, [t_('0.61 J')])

# ---- p14 / Q16(d)(ii) (2): mean power ----
p = 13
ink_line(p, 362.1, [t_('P = energy \u00f7 time = 0.61 J \u00f7 1.6 s')])
ink_line(p, 390.3, [t_('P = 0.38 W')])
note_line(p, 418.4, 'using the show that value gives P = 0.34 W (ecf).')
tail_write(p, 474.8, [t_('0.38 W')])

# ---- p15 / Q17(a)(i) (3): why the wax drop rises ----
p = 14
ink_line(p, 366.6, [t_('As the wax drop is heated it expands, so it displaces a greater volume')])
ink_line(p, 394.8, [t_('of the clear liquid, and the upthrust on it increases.')])
ink_line(p, 422.9, [t_('The upthrust becomes greater than the weight (+ drag), so there is a')])
ink_line(p, 451.1, [t_('resultant upward force and the drop accelerates upwards.')])
ink_line(p, 479.3, [t_('The weight of the drop stays constant while the upthrust keeps')])
ink_line(p, 507.5, [t_('increasing, so it keeps rising through the liquid.')])

# ---- p15 / Q17(a)(ii) (2): word equation at terminal velocity ----
p = 14
ink_line(p, 700.3, [t_('The three forces are the upthrust, the weight and the (viscous) drag,')])
ink_line(p, 728.5, [t_('and at terminal velocity they balance, so')])
ink_line(p, 756.7, [t_('upthrust = weight + drag')])

# ---- p16 / Q17(b) (3): why the drop slows at the top ----
p = 15
ink_line(p, 136.9, [t_('At the top of the lamp the wax drop is cooler, so its temperature has')])
ink_line(p, 165.1, [t_('decreased and its density increases.')])
ink_line(p, 193.2, [t_('A smaller volume of liquid is then displaced, so the upthrust reduces')])
ink_line(p, 221.4, [t_('and the drop slows down.')])
note_line(p, 249.6, 'Or the viscosity of the clear liquid is greater when cooler, so the drag on the drop is greater.')

# ---- p17 / Q18(a)(i) (1): why a rubber band ----
p = 16
ink_line(p, 452.9, [t_('So that it can store/transfer elastic (strain) energy and produce a')])
ink_line(p, 481.0, [t_('(restoring) force on the arm (it pulls the arm up).')])

# ---- p17 / Q18(a)(ii) (1): energy transfers ----
p = 16
ink_line(p, 551.4, [t_('Elastic (strain) energy \u2192 gravitational potential energy and kinetic')])
ink_line(p, 579.6, [t_('energy (and thermal energy).')])

# ---- p18 / Q18(b)(i) (4) QWC: why the range increases with angle ----
p = 17
ink_line(p, 217.7, [t_('The greater the release angle, the greater the energy stored in the')])
ink_line(p, 245.8, [t_('rubber band.')])
ink_line(p, 274.0, [t_('More kinetic energy is transferred to the projectile, so it leaves with')])
ink_line(p, 302.2, [t_('a greater initial (horizontal) velocity.')])
ink_line(p, 330.4, [t_('With s = ut for the horizontal motion, a greater u gives a greater')])
ink_line(p, 358.5, [t_('range (for the same time of flight).')])
note_line(p, 386.7, 'Or the greater the angle, the greater the tension in the band, so the acceleration')
note_line(p, 414.9, 'of the arm and projectile is greater.')

# ---- p18 / Q18(b)(ii) (1): smaller projectile ----
p = 17
ink_line(p, 509.2, [t_('The same force on a smaller mass gives a greater acceleration, so the')])
ink_line(p, 537.4, [t_('initial velocity of the projectile increases.')])

# ---- p18 / Q18(b)(iii) (2): modification and reason ----
p = 17
ink_at(p, 115, 649.9 - 2.2, [t_('double up the rubber bands (increase the number of bands)')])
ink_at(p, 88, 706.2 - 2.2, [t_('this would increase the force/tension (and the energy stored), so the')])
ink_line(p, 734.4, [t_('arm swings faster and the projectile leaves with a greater velocity.')])

# ---- p19 / Q18(c)(i) (2): show the time is about 0.1 s ----
p = 18
ink_line(p, 164.9, [t_('s = \u00bdgt\u00b2 (u = 0), with s = 13.0 cm \u2212 5.0 cm = 8.0 cm = 0.080 m')])
ink_line(p, 193.1, [t_('0.080 m = \u00bd \u00d7 9.81 m s'), sup('\u207b\u00b2'), t_(' \u00d7 t\u00b2')])
ink_line(p, 221.2, [t_('t = 0.128 s')])

# ---- p19 / Q18(c)(ii) (3): minimum horizontal distance ----
p = 18
ink_line(p, 399.9, [t_('u'), sub('horizontal'), t_(' = 1.70 m \u00f7 0.16 s = 10.6 m s'), sup('\u207b\u00b9')])
ink_line(p, 428.1, [t_('s = 10.6 m s'), sup('\u207b\u00b9'), t_(' \u00d7 0.13 s (t from (i))')])
ink_line(p, 456.2, [t_('s = 1.38 m')])
note_line(p, 484.4, 'using the show that value of 0.1 s gives s = 1.06 m (ecf).')
tail_write(p, 568.9, [t_('1.4 m')])

# ---- p20 / Q19(a)(i) (2): show the acceleration is about 3 m/s2 ----
p = 19
ink_line(p, 256.9, [t_('v\u00b2 = u\u00b2 + 2as gives a = ((15 m s'), sup('\u207b\u00b9'), t_(')'), sup('2'), t_(' \u2212 (0 m s'), sup('\u207b\u00b9'), t_(')'), sup('2'), t_(') \u00f7 (2 \u00d7 39 m)')])
ink_line(p, 285.0, [t_('a = 2.88 m s'), sup('\u207b\u00b2')])

# ---- p20 / Q19(a)(ii) (3): why 630 N limits the acceleration ----
p = 19
ink_line(p, 449.7, [t_('Use of F = ma for the box gives a = 630 N \u00f7 200 kg = 3.15 m s'), sup('\u207b\u00b2')])
ink_line(p, 477.9, [t_('so the maximum acceleration of the box is 3.2 m s'), sup('\u207b\u00b2'), t_('.')])
ink_line(p, 506.1, [t_('The box must have the same acceleration as the lorry, so the lorry')])
ink_line(p, 534.2, [t_('cannot accelerate any faster without the box falling off.')])
note_line(p, 562.4, 'Or use of F = ma with a = 2.88 m s\u207b\u00b2 from (a)(i) gives F = 580 N.')

# ---- p21 / Q19(b)(i) (2): components of the weight ----
p = 20
ink_at(p, 147, 427.9 - 2.2, [t_('W sin \u03b8')])
ink_at(p, 165, 456.1 - 2.2, [t_('W cos \u03b8')])

# ---- p21 / Q19(b)(ii) (4): angle at which the box is about to slide ----
p = 20
ink_line(p, 567.2, [t_('F = W sin \u03b8 and R = W cos \u03b8 (from (i)), and F = 0.32R, so')])
ink_line(p, 595.4, [t_('W sin \u03b8 = 0.32 \u00d7 W cos \u03b8')])
ink_line(p, 623.6, [t_('sin \u03b8 \u00f7 cos \u03b8 = tan \u03b8 = 0.32')])
ink_line(p, 651.8, [t_('\u03b8 = tan'), sup('\u207b\u00b9'), t_('(0.32) = 17.7\u00b0')])
tail_write(p, 708.1, [t_('18\u00b0')], x=362)

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
