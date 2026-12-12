"""
WPH01/01 January 2018 - solved paper generator.
Layer: original vector QP pages (P51629A) + LXGW WenKai 'ink' aligned to the
printed answer grid (same pipeline as Jan 2016 - Oct 2017 papers).
  * answers copied from the January 2018 mark scheme (WPH01_01_1801_MS)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings (user choice of dark blue)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, with a
    short side note beside it (answers 1D 2C 3D 4C 5A 6C 7B 8B 9C 10B)
  * drawn ink where the paper asks for it:
      Q14(a)     acceleration-time graph on the printed grid
                 (scale: 0.2 m s-2 per major line; a = +0.68, 0, -0.45)
      Q14(b)(iii) shorter straight path on Figure 2 (view from above) and a
                 shallower curve under the printed parabola on Figure 3
      Q17(c)(iii) stress-strain graph on the printed axes
                 (yield 280 MPa, UTS 310 MPa, fracture at 17% strain)
Space policy: every part fits its printed space, notes go in spare rows.
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2018-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph01-2018-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P51629A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Thursday 11 January 2018' in _all_qp
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2018-jan-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'January 2018' in _all_ms and 'WPH01' in _all_ms

# ---------- ink helpers ----------
CHECKS = []

def ink(pno, baseline, text, x=47, size=11.5):
    """Handwritten main answer on a dotted row (baseline given)."""
    page = doc[pno]
    if x + F.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1)))
    page.insert_text((x, baseline), text, fontsize=size, fontname='wkM',
                     fontfile=MED, color=INK)

def note(pno, baseline, text, x=47, size=9.5):
    """Small side note (regular weight)."""
    page = doc[pno]
    if x + R.text_length(text, size) > RIGHT:
        CHECKS.append((pno + 1, round(x + R.text_length(text, size), 1)))
    page.insert_text((x, baseline), text, fontsize=size, fontname='wkR',
                     fontfile=REG, color=INK)

def tail(pno, baseline, text, x):
    """Write the final value on the printed dotted tail of a '... = ' line."""
    ink(pno, baseline, text, x=x, size=11.5)

def mcq_mark(pno, bx, by):
    """Bold cross inside the printed option box of the CORRECT option, at the
    box's exact centre (printed box = 8.8 pt square with top-left at (bx, by))."""
    page = doc[pno]
    cx, cy = bx + 4.4, by + 4.4
    a = 2.9
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

def arrow(page, tip, angle, ln=8.0, spread=0.42):
    """Small arrowhead at tip for a line drawn along `angle` (radians)."""
    for s in (+spread, -spread):
        page.draw_line(tip, (tip[0] + ln * math.cos(math.pi + angle + s),
                             tip[1] + ln * math.sin(math.pi + angle + s)),
                       color=INK, width=1.2)

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 4, 12: 5, 13: 9, 14: 12, 15: 12, 16: 12, 17: 16}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'D', 2: 'C', 3: 'D', 4: 'C', 5: 'A', 6: 'C', 7: 'B', 8: 'B', 9: 'C', 10: 'B'}
assert abs(80.0 * 9.81 * math.sin(math.radians(3.0)) - 41.1) < 0.05   # Q12 slope force
assert round(41.09 * 2.5, 1) == 102.7 and abs(41.1 * 2.5 - 102.8) < 0.1
assert abs(27 / 40 - 0.675) < 1e-9                                    # Q14
assert abs(-27 / 60 + 0.45) < 1e-9
assert abs((11e3) ** 2 / (2 * 220) - 275000) < 1                      # Q15(a)(i)
assert abs(0.5 * 1500 * (11e3) ** 2 - 9.075e10) < 1e6                 # Q15(a)(ii)
assert abs(2 * 9.075e10 / 3e6 - 60500) < 1
assert abs(0.88 / 18 - 0.0489) < 1e-4                                  # Q16(a)
assert abs(1000 * 3.4e-5 * 9.81 - 0.334) < 0.001                      # Q16(b)(ii)
assert abs((0.88 - 0.33354) / 18 - 0.0303) < 2e-4
assert abs(0.050 - 0.03033 - 0.0197) < 1e-4
assert abs(325 / (2 * math.cos(math.radians(10))) - 165.0) < 0.5      # Q17(a)(ii)
assert abs(280e6 / 65e9 - 4.31e-3) < 1e-5                             # Q17(c)(ii)
assert round(0.01 / 0.35 * 100, 1) == 2.9 and round(2.9) == 3         # MCQ 9

# printed velocity-time graph: peak (221.3, 133.35); t(40 s)=40, v=27 m s-1
_vx0, _vx1, _vy0 = 198.8, 425.6, 287.2
assert abs((221.3 - _vx0) / (_vx1 - _vx0) * 400 - 40) < 1.5
assert abs((368.7 - _vx0) / (_vx1 - _vx0) * 400 - 300) < 1.5
assert abs((_vy0 - 133.35) / 5.68 - 27.1) < 0.3

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme pages 4-7 (1D 2C 3D 4C 5A 6C 7B 8B 9C 10B)
# =====================================================================
MCQ = [
    # (page-idx, box_x, box_y, note_x, note_baseline, note lines)
    (1, 60.4, 290.4, 170, 299.2,
     ['W = J s\u207b\u00b9 = N m s\u207b\u00b9 = kg m\u00b2 s\u207b\u00b3']),
    (1, 60.4, 602.5, 170, 611.2,
     ['malleable: it deforms under a compressive force without fracturing']),
    (2, 64.7, 218.5, 340, 227.2,
     ['energy is a scalar, not a vector']),
    (2, 64.7, 434.5, 190, 442.7,
     ['vertically, 0 = u sin\u03b8 \u2212 gt, so u = gt/sin\u03b8']),
    (2, 64.7, 578.5, 350, 587.0,
     ['the velocity at a fixed position is constant']),
    (3, 60.4, 350.4, 170, 359.1,
     ['A = \u03c0(d/2)\u00b2, so \u03c3 = F/A = 4F/\u03c0d\u00b2']),
    (3, 60.4, 614.5, 200, 623.2,
     ['T \u2212 F = ma, so F = T \u2212 ma (the weight is vertical)']),
    (4, 64.7, 242.5, 380, 251.1,
     ['smallest diameter: greatest strain,',
      'longest wire: greatest extension']),
    (4, 64.7, 470.5, 130, 479.0,
     ['0.01 mm \u00f7 0.35 mm \u00d7 100% = 2.9% \u2248 3% (1 s.f.)']),
    (5, 60.4, 578.5, 100, 586.9,
     ['Egrav = mg\u0394h: it falls linearly from a maximum at release']),
]
for pno, bx, by, nx, ny, nlines in MCQ:
    mcq_mark(pno, bx, by)
    for i, ln in enumerate(nlines):
        note(pno, ny + i * 13.0, ln, x=nx)

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (1): hardness ----
p = 6
ink(p, 207.0, 'The resistance of a material to scratching,')
ink(p, 235.2, 'indentation or denting (of its surface).')

# ---- p7 / Q11(b)(i) (1): pencil scratches the paint ----
ink(p, 539.9, 'The hardness of the pencil is greater than (or equal to) the hardness of the paint.')

# ---- p7 / Q11(b)(ii) (2): two reasons why unreliable ----
ink(p, 634.3, 'The pencils of the same grade made by different manufacturers may not be equally hard,')
ink(p, 662.4, 'and the tip of the pencil may have a different sharpness (tip area).')
note(p, 690.6, '(Other valid reasons: the tester may be pushed with a different force or velocity;')
note(p, 718.8, 'only certain hardness pencils are available; the thickness of the paint may vary.)')

# ---- p9 / Q12(a) (4): additional power on the inclined treadmill ----
p = 8
ink(p, 358.0, 'force along the slope = mg sin3.0\u00b0 = 80.0 kg \u00d7 9.81 N kg\u207b\u00b9 \u00d7 sin3.0\u00b0 = 41.1 N')
ink(p, 386.2, 'in 1 s the athlete moves 2.5 m along the slope, rising 2.5 \u00d7 sin3.0\u00b0 = 0.131 m')
ink(p, 414.4, 'extra work done per second = 41.1 N \u00d7 2.5 m = 102.8 J')
ink(p, 442.5, 'additional power = work done \u00f7 time = 102.8 J \u00f7 1 s = 102.8 W \u2248 103 W')
note(p, 470.7, '(the 10 minutes is not needed: the same work is done every second, so the power is unchanged.)')
tail(p, 614.3, '103 W', x=442)

# ---- p9 / Q12(b) (1): treadmill easier than track ----
ink(p, 677.7, 'On a treadmill there is no air resistance (or wind) acting on the runner,')
ink(p, 705.9, 'unlike on a running track (or: the treadmill surface is softer/springier).')

# ---- p10 / Q13(a) (2): rate of flow from funnel ----
p = 9
ink(p, 378.1, 'rate of flow = volume of oil \u00f7 time, converting 150 cm\u00b3 to 1.5 \u00d7 10\u207b\u2074 m\u00b3,')
ink(p, 406.3, 'so rate of flow = 1.5 \u00d7 10\u207b\u2074 m\u00b3 \u00f7 t, in m\u00b3 s\u207b\u00b9.')

# ---- p10 / Q13(b)(i) (3): graphical method ----
ink(p, 580.6, 'use \u03c1 = m/V to convert the recorded masses to volumes (V = m/\u03c1),')
ink(p, 608.8, 'plot volume (m\u00b3) against time (s), with the points lying on a straight line,')
ink(p, 637.0, 'the gradient of the line = the rate of flow of the oil in m\u00b3 s\u207b\u00b9.')
note(p, 665.1, '(or plot mass against time and divide the gradient by the density of the oil.)')

# ---- p11 / Q13(b)(ii) (2): advantage / disadvantage ----
p = 10
ink(p, 126.9, 'more accurate/reliable, and anomalies can be', x=100)
ink(p, 152.4, 'identified (and removed).', x=100)
ink(p, 211.4, 'readings must be taken every 2 s, so the clock and the', x=113)
ink(p, 236.9, 'balance must be read simultaneously.', x=113)

# ---- p11 / Q13(c) (2): temperature and viscosity ----
ink(p, 369.2, 'The greater the temperature of the oil, the lower its viscosity,')
ink(p, 397.4, 'so the greater the temperature, the greater the rate of flow.')

# ---- p13 / Q14(a) (6): working for the acceleration-time graph ----
p = 12
ink(p, 404.8, 'from the graph, v = 27 m s\u207b\u00b9 at t = 40 s: a = (27 \u2212 0) \u00f7 40 = 0.675 m s\u207b\u00b2 (plot 0.68)')
ink(p, 433.0, 'a = 0 from 40 s to 300 s (constant velocity),')
ink(p, 461.1, 'a = (0 \u2212 27) \u00f7 60 = \u22120.45 m s\u207b\u00b2 from 300 s to 360 s, then a = 0 again.')
# printed grid: time axis (a = 0) at y = 634.8; x = 198.3 + 0.5705 t.
# Chosen acceleration scale: 0.2 m s-2 per major gridline (28.35 pt).
OX, OY, TS, AS = 198.3, 634.8, 0.5705, 28.35 / 0.2
x0, x40, x300, x360 = OX, OX + 40 * TS, OX + 300 * TS, OX + 360 * TS
y068, y045 = OY - 0.675 * AS, OY + 0.45 * AS
page = doc[p]
L = lambda a, b: page.draw_line(a, b, color=INK, width=1.5)
L((x0, y068), (x40, y068))            # a = +0.68 from 0 to 40 s
L((x40, y068), (x40, OY))             # vertical line at 40 s
L((x40, OY), (x300, OY))              # a = 0 from 40 to 300 s
L((x300, OY), (x300, y045))           # vertical line at 300 s
L((x300, y045), (x360, y045))         # a = -0.45 from 300 to 360 s
L((x360, y045), (x360, OY))           # back to a = 0 at 360 s
# scale marks on the acceleration axis (left of the grid, on the major lines)
for val, gy in ((0.8, 521.4), (0.6, 549.75), (0.4, 578.1), (0.2, 606.45),
                (0.0, 634.8), (-0.2, 663.15), (-0.4, 691.5)):
    lab = ('0' if val == 0 else ('%.1f' % val).replace('0.', '\u22120.') if val < 0 else '%.1f' % val)
    note(p, gy + 3.0, lab, x=(184 if val >= 0 else 178), size=8.5)
note(p, 535.1, '0.68', x=206, size=9)        # value of the plotted level
note(p, 710.0, '\u22120.45', x=374, size=9)
note(p, 652.4, '40', x=215, size=8.5)         # extra time marks
note(p, 652.4, '360', x=393, size=8.5)

# ---- p14 / Q14(b)(i) (2): straight path from above ----
p = 13
ink(p, 418.7, 'It is a straight line because there are no horizontal forces acting,')
ink(p, 446.8, 'so the horizontal velocity of the ball is constant.')
ink(p, 475.0, 'The path is the resultant (vector sum) of the velocity in the')
ink(p, 503.2, 'direction of the train and the velocity in the direction of the throw.')

# ---- p15 / Q14(b)(ii) (2): curved path from the side ----
p = 14
ink(p, 253.8, 'The vertical velocity is increasing, because there is a vertical')
ink(p, 282.0, 'acceleration (the weight of the ball acts, a = g downwards).')
ink(p, 310.1, 'The horizontal velocity is constant, because there is no')
ink(p, 338.3, 'horizontal acceleration (no horizontal force) acting on the ball.')

# ---- p15 / Q14(b)(iii) (2): add the air-resistance paths ----
# Figure 2 (view from above): printed line (137.2, 475.4) -> (223.1, 463.2).
# Ink: same direction, shorter (air resistance reduces the velocity).
page = doc[p]
_dir = (223.1 - 137.2, 463.2 - 475.4)
_len = math.hypot(*_dir)
_u = (_dir[0] / _len, _dir[1] / _len)
_end2 = (137.2 + 0.62 * _len * _u[0], 475.4 + 0.62 * _len * _u[1])
page.draw_line((137.2, 475.4), _end2, color=INK, width=1.5)
arrow(page, _end2, math.atan2(_u[1], _u[0]))
note(p, 505.0, 'same direction, but shorter (a lower velocity)', x=137)
# Figure 3 (view from the side): printed curve (362.6,447.2) -> (427.4,492.5).
# Ink: shallower curve under the printed one, landing short at the same height.
page.draw_bezier((362.6, 447.2), (381.0, 449.5), (383.0, 471.0), (392.5, 492.5),
                 color=INK, width=1.5)
note(p, 514.0, 'shallower curve below the original (falls short)', x=307)

# ---- p16 / Q15(a)(i) (3): acceleration through the cannon ----
p = 15
ink(p, 424.2, 'using v\u00b2 = u\u00b2 + 2as with u = 0 m s\u207b\u00b9:')
ink(p, 452.3, '(11 \u00d7 10\u00b3 m s\u207b\u00b9)\u00b2 = 2 \u00d7 a \u00d7 220 m')
ink(p, 480.5, 'a = (1.21 \u00d7 10\u2078 m\u00b2 s\u207b\u00b2) \u00f7 440 m = 2.75 \u00d7 10\u2075 m s\u207b\u00b2')
note(p, 508.7, '(= 280 km s\u207b\u00b2, i.e. about 2.8 \u00d7 10\u2075 m s\u207b\u00b2.)')
tail(p, 567.7, '2.8 \u00d7 10\u2075 m s\u207b\u00b2', x=442)

# ---- p17 / Q15(a)(ii) (4): mass of gunpowder ----
p = 16
ink(p, 200.2, 'Ek = \u00bdmv\u00b2 = \u00bd \u00d7 1500 kg \u00d7 (11 \u00d7 10\u00b3 m s\u207b\u00b9)\u00b2 = 9.075 \u00d7 10\u00b9\u2070 J')
ink(p, 228.3, 'only 50% of the energy is transferred to the capsule, so the gunpowder')
ink(p, 256.5, 'must supply twice this energy: E = 2 \u00d7 9.075 \u00d7 10\u00b9\u2070 J = 1.815 \u00d7 10\u00b9\u00b9 J')
ink(p, 284.7, 'mass of gunpowder = 1.815 \u00d7 10\u00b9\u00b9 J \u00f7 3 \u00d7 10\u2076 J kg\u207b\u00b9 = 6.05 \u00d7 10\u2074 kg')
note(p, 312.9, '(\u2248 6.1 \u00d7 10\u2074 kg.)')
tail(p, 343.7, '6.1 \u00d7 10\u2074 kg', x=385)

# ---- p17 / Q15(b) (5, QWC): ejecting gases, Newton's laws ----
ink(p, 459.1, 'The gases are ejected forwards, in the direction of motion of the capsule.')
ink(p, 487.3, 'By Newton\u2019s third law there is an equal and opposite force on the capsule')
ink(p, 515.5, 'from the gas, pushing it backwards, so there is a resultant force on it.')
ink(p, 543.7, 'By Newton\u2019s second law (resultant force = ma) the capsule accelerates')
ink(p, 571.9, 'in the direction of this force, opposite to its direction of motion,')
ink(p, 600.0, 'so the capsule decelerates and its speed reduces.')
note(p, 628.2, '(Newton\u2019s first law: without a resultant force the capsule would keep moving at a constant velocity.)')

# ---- p18 / Q16(a) (2): show the extension is about 0.05 m ----
p = 17
ink(p, 176.2, 'using Hooke\u2019s law, F = k\u0394x: 0.88 N = 18 N m\u207b\u00b9 \u00d7 \u0394x')
ink(p, 204.4, '\u0394x = 0.88 \u00f7 18 = 0.0489 m')
ink(p, 232.5, 'which is about 0.05 m.')

# ---- p18 / Q16(b)(i) (3): higher stationary position in water ----
ink(p, 635.9, 'In water there is an upthrust acting on the mass (in air it is negligible).')
ink(p, 664.1, 'For the stationary mass: weight = tension + upthrust,')
ink(p, 692.2, 'so the tension in the spring is smaller than in air,')
ink(p, 720.4, 'and a smaller tension means a smaller extension (F = k\u0394x),')
ink(p, 748.6, 'so the mass rests higher in the water than it did in air.')

# ---- p19 / Q16(b)(ii) (4): determine y ----
p = 18
ink(p, 190.2, 'upthrust U = \u03c1Vg = 1.0 \u00d7 10\u00b3 kg m\u207b\u00b3 \u00d7 3.4 \u00d7 10\u207b\u2075 m\u00b3 \u00d7 9.81 N kg\u207b\u00b9 = 0.334 N')
ink(p, 218.4, 'tension in water = weight \u2212 upthrust = 0.88 N \u2212 0.334 N = 0.546 N')
ink(p, 246.5, 'extension in water: \u0394x = F \u00f7 k = 0.546 \u00f7 18 = 0.0303 m')
ink(p, 274.7, 'the mass rose by y = 0.050 m \u2212 0.0303 m = 0.0197 m')
note(p, 302.9, '(= 0.020 m to 2 significant figures; accept 0.018 m to 0.020 m.)')
tail(p, 446.5, '0.020 m', x=385)

# ---- p19 / Q16(c) (3, QWC): y decreased in oil ----
ink(p, 533.9, 'The density of the oil is less than the density of water,')
ink(p, 562.1, 'so the upthrust on the mass is smaller in oil than in water.')
ink(p, 590.2, 'The tension in the spring is therefore greater (weight = tension + upthrust),')
ink(p, 618.4, 'giving a greater extension, so the mass rests lower in the oil,')
ink(p, 646.6, 'and the value of y is smaller than in water.')

# ---- p20 / Q17(a)(i) (2): show F1 = F2 ----
p = 19
ink(p, 613.4, 'The girl is stationary, so the resultant force on her is zero.')
ink(p, 641.6, 'Resolving horizontally, the horizontal components of F\u2081 and F\u2082 balance:')
ink(p, 669.8, 'F\u2081 sin\u03b8 = F\u2082 sin\u03b8,')
ink(p, 698.0, 'so the magnitudes of F\u2081 and F\u2082 are equal.')

# ---- p21 / Q17(a)(ii) (3): magnitude of F1 ----
p = 20
ink(p, 141.0, 'Vertically: R + F\u2081 cos10\u00b0 + F\u2082 cos10\u00b0 = W, with R = W/2 = 325 N')
ink(p, 169.2, '325 N + 2F cos10\u00b0 = 650 N')
ink(p, 197.4, '2F cos10\u00b0 = 325 N')
ink(p, 225.6, 'F = 325 \u00f7 (2 \u00d7 cos10\u00b0) = 165 N \u2248 170 N')
tail(p, 284.6, '170 N', x=385)

# ---- p21 / Q17(b) (3): crutch too far from the foot ----
ink(p, 592.0, 'Moving the base of the crutch too far from her foot increases the angle \u03b8.')
ink(p, 620.2, 'The horizontal component of the force of the body on the crutch, F sin\u03b8,')
ink(p, 648.4, 'increases as \u03b8 increases, so a larger frictional force is needed.')
ink(p, 676.5, 'When the frictional force needed exceeds the maximum frictional force')
ink(p, 704.7, 'that the ground can exert, the crutch will slip (slide) along the ground.')

# ---- p22 / Q17(c)(i) (2): strain at fracture of 17% ----
p = 21
ink(p, 262.2, 'Strain at fracture = extension \u00f7 original length:')
ink(p, 290.4, 'the alloy breaks when the extension is 17% of the original length,')
ink(p, 318.6, 'i.e. the length has increased by 17% when it fractures.')

# ---- p22 / Q17(c)(ii) (2): show strain at yield ~ 0.4% ----
ink(p, 433.9, 'with stress proportional to strain up to the yield point, E = \u03c3/\u03b5:')
ink(p, 462.1, '\u03b5 = 280 \u00d7 10\u2076 Pa \u00f7 65 \u00d7 10\u2079 Pa')
ink(p, 490.3, '\u03b5 = 4.3 \u00d7 10\u207b\u00b3 = 0.43% \u2248 0.4%')

# ---- p23 / Q17(c)(iii) (4): sketch the stress-strain graph ----
p = 22
page = doc[p]
# printed axes: vertical x = 123.7 (y 116.8-334.7), horizontal y = 334.7 (x 123.7-496.4)
X0, Y0, XEND, YTOP = 123.7, 334.7, 496.4, 116.8
# chosen scales: 1 MPa = 0.6 pt (310 MPa at y = 148.7); 17% strain at x = 459
def y_stress(mpa):
    return Y0 - 0.6 * mpa
x_fr = 459.0                    # strain 17% at fracture
x_yield = X0 + 0.43 / 17 * (x_fr - X0)     # yield strain 0.43% (~132.2)
y280, y310 = y_stress(280), y_stress(310)
page.draw_line((X0, Y0), (x_yield, y280), color=INK, width=1.5)          # linear region
page.draw_line((x_yield, y280), (178.0, y_stress(295)), color=INK, width=1.5)  # strain jump
page.draw_bezier((178.0, y_stress(295)), (210.0, y_stress(303)), (232.0, y310), (255.0, y310),
                 color=INK, width=1.5)                                   # to UTS
page.draw_bezier((255.0, y310), (315.0, y_stress(300)), (400.0, y_stress(75)), (x_fr, y_stress(21)),
                 color=INK, width=1.5)                                    # down to fracture
note(p, y310 + 3.0, '310', x=106, size=8.5)      # UTS on the stress axis
note(p, y280 + 3.0, '280', x=106, size=8.5)      # yield stress on the stress axis
note(p, 346.0, '17%', x=453, size=8.5)           # strain at fracture on the strain axis
note(p, 178.0, 'yield', x=140, size=8.0)
note(p, y_stress(21) - 10.0, 'fracture', x=396, size=8.0)
note(p, 126.0, 'linear region to 280 MPa (yield), sudden strain', x=305)
note(p, 139.0, 'increase, UTS 310 MPa, fracture at 17% strain', x=305)

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
import os
print('size', os.path.getsize(OUT))
print('pages', fitz.open(OUT).page_count)
