"""
WPH01/01 June 2016 - solved paper generator.
Layer: original vector QP pages (P46650A, Tuesday 24 May 2016, watermark
stripped) + LXGW WenKai 'ink' aligned to the printed answer rows.
  * answers copied from the Summer 2016 mark scheme (WPH01_01_rms_20160817)
    and linked with because / so / and so; nothing self-invented
  * ALL ink in DARK BLUE #142985, one colour for main answers, alternatives,
    notes, box crosses and drawings (user's standing choice)
  * MCQ: ONE bold cross INSIDE the printed box of the correct option, with a
    short side note beside it
  * drawn ink where the paper asks for it:
      Q14(a)(ii)  steeper straight line from (0,0) on the force-extension
                  graph for the new spring with the higher k, above the
                  printed original line
      Q15(a)(i)   free-body diagram for the spider on the printed dot,
                  T1 up and T2 down and msg down, all touching the dot
      Q17(c)(i)   four drawn balls in one vertical column, each horizontally
                  next to a printed ball (zero horizontal velocity)
Positioning safeguards (user asked for better positioning):
  * every line is width-asserted against the right boundary (no silent drift)
  * answers start exactly at the printed dotted row start (x = 45)
  * notes auto-wrap at word boundaries instead of overflowing
  * every answer line baseline is a surveyed printed dotted-row baseline
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph01-2016-june-qp-clean.pdf'
OUT = '/home/z/my-project/download/wph01-2016-june-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # dark blue #142985, one colour for everything

doc = fitz.open(SRC)
F = fitz.Font(fontfile=MED)
R = fitz.Font(fontfile=REG)
RIGHT = 552.0                     # widest printed dotted row ends at 550.1

# ---------- page-box normalisation ------------------------------------------
# The dynamicpapers source has CropBox/BleedBox [0 0 651.969 898.583] around a
# MediaBox [28.3467 28.3466 623.622 870.236], which makes insert_text land
# (28.35, 28.35) off the coordinates get_text reports. Aligning all boxes to
# the MediaBox removes the shift (A4 page, same as the other wph01 papers).
for _pg in doc:
    _x = _pg.xref
    doc.xref_set_key(_x, 'CropBox', '[28.3467 28.3466 623.622 870.236]')
    doc.xref_set_key(_x, 'BleedBox', '[28.3467 28.3466 623.622 870.236]')

# ---------- identity checks (paper code, session, publication code) ----------
_all_qp = ''.join(p.get_text() for p in doc)
assert 'P46650A' in _all_qp and 'WPH01/01' in _all_qp
assert 'Tuesday 24 May 2016' in _all_qp
assert 'dynamic' not in _all_qp.lower()          # watermark must be gone
_ms = fitz.open('/home/z/my-project/work/sources/wph01-2016-june-ms.pdf')
_all_ms = ''.join(p.get_text() for p in _ms)
assert 'Summer 2016' in _all_ms and 'WPH01' in _all_ms

# =====================================================================
# positioning safeguards
# =====================================================================
PROBLEMS = []

def check_width(x, w, tag):
    if x + w > RIGHT:
        PROBLEMS.append(f'{tag} overflows right edge x={round(x+w,1)}')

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

def ink_line(pno, row_y, segs, size=11.5, x=45, tag=''):
    """Answer line anchored to a printed dotted row baseline."""
    check_width(x, W(segs, size), f'p{pno+1} y{round(row_y,1)} {tag}')
    draw_seg(doc[pno], x, row_y - 2.2, segs, size, INK)

def ink_at(pno, x, y, segs, size=11.5, tag=''):
    check_width(x, W(segs, size), f'p{pno+1} y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y, segs, size, INK)

def note_line(pno, row_y, text, x=45, size=9.5):
    """Small note anchored to a printed dotted row baseline, auto-wrapped."""
    wrap_note(pno, x, row_y - 1.8, text, size, 13.0)

def note_at(pno, x, y, text, size=9.5):
    wrap_note(pno, x, y, text, size, 13.0)

def wrap_note(pno, x, y, text, size, gap):
    """Write plain text, wrapping at word boundaries so nothing overflows."""
    words = text.split(' ')
    line = ''
    for wd in words:
        trial = (line + ' ' + wd).strip()
        if R.text_length(trial, size) + x > RIGHT and line:
            doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)
            y += gap
            line = wd
        else:
            line = trial
    if line:
        doc[pno].insert_text((x, y), line, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def tail_write(pno, y, segs, x=302, tag=''):
    """Write the final value on the printed dotted tail of a 'Label =' line."""
    check_width(x, W(segs, 11.5), f'p{pno+1} tail y{round(y,1)} {tag}')
    draw_seg(doc[pno], x, y - 1.8, segs, 11.5, INK)

def mcq_mark(pno, bx, by):
    """Bold cross centred in the printed option box of the CORRECT option."""
    page = doc[pno]
    cx, cy = bx + 4.41, by + 4.41
    a = 2.6
    page.draw_line((cx - a, cy - a), (cx + a, cy + a), color=INK, width=1.45)
    page.draw_line((cx - a, cy + a), (cx + a, cy - a), color=INK, width=1.45)

def arrow(page, x0, y0, x1, y1, head=7.0, width=1.5):
    """Solid shaft plus open V arrowhead at the (x1,y1) end."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    page.draw_line((x0, y0), (bx, by), color=INK, width=width)
    left = (bx - uy * head * 0.55, by + ux * head * 0.55)
    right = (bx + uy * head * 0.55, by - ux * head * 0.55)
    page.draw_line(left, (x1, y1), color=INK, width=width)
    page.draw_line(right, (x1, y1), color=INK, width=width)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)
def root(s): return ('root', s)

# =====================================================================
# source-of-truth checks (mark sums and every number, with code)
# =====================================================================
MARKS = {11: 3, 12: 2, 13: 4, 14: 6, 15: 8, 16: 8, 17: 13, 18: 13, 19: 13}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
MS_MCQ = {1: 'B', 2: 'B', 3: 'C', 4: 'A', 5: 'D', 6: 'D', 7: 'B', 8: 'A', 9: 'D', 10: 'D'}
assert abs(550 * 7 * 3600 - 13.86e6) < 1e3                                # MCQ 2
assert abs(950 / 5.0e8 - 1.9e-6) < 1e-12                                   # Q11 A
assert abs(2 * math.sqrt(1.9e-6 / math.pi) - 1.5553e-3) < 2e-5             # Q11 d
assert abs((0.316 - 0.205) - 0.111) < 1e-9                                 # Q14(b)
assert abs(4.07e3 / 0.111 - 3.667e4) < 5e0                                 # Q14(b) k
F_res = 7.3e-4 * 9.81 - 1.9e-3                                             # Q15(b)
assert abs(F_res - 5.2613e-3) < 2e-6 and abs(round(F_res / 7.3e-4, 1) - 7.2) < 1e-9
T_h = (84 * 9.81) / (2 * math.sin(math.radians(40)))                        # Q16(a)
assert abs(T_h - 641.2) < 0.5
assert abs(0.5 * 9.81 * 0.30 ** 2 - 0.4415) < 2e-4                          # Q17(a)(i)
s_h = 0.44 * 3.8 / 5.7                                                     # Q17(a)(ii)
assert abs(s_h - 0.2933) < 2e-4 and abs(s_h / (11 / 20) - 0.5333) < 2e-3
assert abs(0.20 * 100 - 20) < 1e-9 and abs(26.2 * 20 - 524) < 1e-9         # Q18(b)(i)
assert abs(60 / 24 - 2.5) < 1e-9                                            # Q18(b)(ii)
assert abs(524 / 2.5 - 209.6) < 0.1 and abs(500 / 2.5 - 200) < 1e-9

# =====================================================================
# SECTION A - bold cross in the correct box + short side note
# answers from the mark scheme page 5 (1B 2B 3C 4A 5D 6D 7B 8A 9D 10D)
# note baselines sit just below the printed option text baseline
# =====================================================================
mcq_mark(1, 60.5, 218.4)                       # Q1  B  kg m2 s-2
note_at(1, 155, 230.0,
        'the joule is a newton metre, and a newton is kg m s\u207b\u00b2, so J = kg m\u00b2 s\u207b\u00b2.')

mcq_mark(1, 60.5, 398.4)                       # Q2  B  14 MJ
note_at(1, 155, 410.0,
        'E = Pt = 550 W \u00d7 7 h \u00d7 3600 s per hour = 13.86 MJ, so 14 MJ.')

mcq_mark(2, 64.9, 470.5)                       # Q3  C  400 N
note_at(2, 155, 482.0,
        'the wire goes back to its original length up to the elastic limit, which is 400 N.')

mcq_mark(2, 64.9, 578.5)                       # Q4  A  0.8 J
note_at(2, 155, 590.0,
        'the energy is the area under the graph, \u00bd \u00d7 400 N \u00d7 4 \u00d7 10\u207b\u00b3 m = 0.8 J.')

mcq_mark(3, 60.5, 458.4)                       # Q5  D  v decreasing line
note_at(3, 155, 470.5,
        'the gradient of the displacement-time graph is the velocity, and it decreases')
note_at(3, 155, 483.5,
        'from positive through zero to negative.')

mcq_mark(4, 64.9, 590.5)                       # Q6  D  resultant downwards
note_at(4, 155, 602.5,
        'the forces are acting on the hook, so the resultant must be downwards,')
note_at(4, 155, 615.5,
        'and only this answer has a downward resultant.')

mcq_mark(5, 60.5, 146.4)                       # Q7  B  mgh/2
note_at(5, 155, 158.0,
        'halfway down the ball has lost half the potential energy, so the KE is \u00bdmgh.')

mcq_mark(5, 60.5, 374.4)                       # Q8  A  -60 and 20
note_at(5, 70, 470.0,
        'the change in velocity is \u221240 \u2212 20 = \u221260 m s\u207b\u00b9, and the change in speed is 40 \u2212 20 = 20 m s\u207b\u00b9.')

mcq_mark(6, 64.9, 230.4)                       # Q9  D  2u/g
note_at(6, 155, 242.0,
        'the ball rises and then falls, so the time of flight t = 2u/g.')

mcq_mark(6, 64.9, 470.5)                       # Q10 D  greater, weight less
note_at(6, 300, 470.0,
        'the spring force is the same and the weight is less,')
note_at(6, 300, 483.0,
        'so the resultant upward force is greater.')

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p8 / Q11 (3): smallest diameter of the steel cable ----
p = 7
ink_line(p, 174.6, [t_('\u03c3 = F/A, so A = F/\u03c3 = 950 N \u00f7 5.00 \u00d7 10'), sup('8'),
                    t_(' Pa = 1.9 \u00d7 10'), sup('\u22126'), t_(' m'), sup('2')])
ink_line(p, 202.8, [t_('A = \u03c0r'), sup('2'), t_(' and d = 2r, so the diameter = 2 \u00d7 '), root('A \u00f7 \u03c0')])
ink_line(p, 231.0, [t_('d = 2 \u00d7 '), root('1.9 \u00d7 10\u207b\u2076 m\u00b2 \u00f7 \u03c0'),
                    t_(' = 0.00156 m')])
note_line(p, 259.1, '(the diameter is 1.6 \u00d7 10\u207b\u00b3 m to 2 significant figures.)')
tail_write(p, 343.7, [t_('1.6 \u00d7 10'), sup('\u22123'), t_(' m')], x=302)

# ---- p8 / Q12 (2): why the student's definition of yield point is wrong ----
ink_line(p, 483.7, [t_('The definition should be for a change in stress, or the statement could be')])
ink_line(p, 511.9, [t_('referring to any part of the plastic region, and the yield point is the onset')])
ink_line(p, 540.1, [t_('of plastic deformation, as at/beyond the yield point there is little or no')])
ink_line(p, 568.3, [t_('increase in force/stress required to produce this large extension.')])
note_line(p, 596.4, '(accept beyond yield point or elastic limit but not limit of proportionality.)')

# ---- p9 / Q13(a) (2): why copper was suitable for the petals ----
p = 8
ink_line(p, 442.8, [t_('Copper is malleable, so it can be hammered/beaten/bent into shape.')])

# ---- p9 / Q13(b) (2): why steel was suitable for the stems ----
ink_line(p, 593.5, [t_('Steel is stiff, or steel has a high Young modulus, so it does not bend/deform.')])
note_line(p, 621.7, '(if neither mark is scored then strong or high UTS scores MP1 only.)')

# ---- p10 / Q14(a)(i) (2): effect of springs with a greater k ----
p = 9
ink_line(p, 444.8, [t_('There is less compression/extension/\u0394x, so the driver/passenger is less comfortable,')])
ink_line(p, 473.0, [t_('or the driver/passenger feels the shock, or the car body is not kept at the same level,')])
ink_line(p, 501.1, [t_('or the drive is more bumpy.')])

# ---- p11 / Q14(a)(ii) (1): line for the new spring on the printed graph ----
# printed axes meet at the origin (235.67, 243.04); the printed original line
# runs from the origin to (330.82, 152.53). The new spring has a higher k, so
# the ink line is a straight line from (0,0) ABOVE the original line.
p = 10
doc[p].draw_line((235.7, 243.0), (300.0, 126.0), color=INK, width=1.4)
note_at(p, 410, 145.0,
        'a straight line starting from (0,0) above the original line.')

# ---- p11 / Q14(b) (3): spring constant of the car spring ----
ink_line(p, 356.8, [t_('x = 0.316 m \u2212 0.205 m = 0.111 m, and F = kx')])
ink_line(p, 385.0, [t_('k = F \u00f7 x = 4.07 \u00d7 10'), sup('3'), t_(' N \u00f7 0.111 m = 3.67 \u00d7 10'), sup('4'),
                    t_(' N m'), sup('\u22121')])
note_line(p, 413.2, '(allow a negative value for x here only.)')
tail_write(p, 525.9, [t_('3.67 \u00d7 10'), sup('4'), t_(' N m'), sup('\u22121')], x=302)

# ---- p12 / Q15(a)(i) (3): free-body force diagram for the spider ----
# printed dot centre (297.65, 485.9), radius 7.45; arrows must touch the dot
p = 11
arrow(doc[p], 297.65, 478.4, 297.65, 436.0)              # T1 up
ink_at(p, 303, 447.0, [t_('T'), sub('1')])
arrow(doc[p], 293.5, 493.4, 293.5, 536.0)                # T2 down
ink_at(p, 278, 528.0, [t_('T'), sub('2')])
arrow(doc[p], 301.8, 493.4, 301.8, 556.0)                # msg down
ink_at(p, 307, 548.0, [t_('m'), sub('s'), t_('g')])
note_at(p, 330, 490.0,
        '(arrows must touch the dot and be nearly vertical. Accept a single line down with '
        'two labelled arrow heads, or a single arrow with T2 +/and Ws.)')

# ---- p12 / Q15(a)(ii) (2): equations for the forces ----
ink_line(p, 651.2, [t_('For the spider, T'), sub('1'), t_(' = m'), sub('s'), t_('g + m'), sub('f'),
                    t_('g, or T'), sub('1'), t_(' = m'), sub('s'), t_('g + T'), sub('2'), t_('.')])
ink_line(p, 679.4, [t_('For the fly, m'), sub('f'), t_('g = T'), sub('2'), t_('.')])
note_line(p, 707.5, '(no ecf from (i). The equations must be in terms of m and T as in the question.)')

# ---- p13 / Q15(b) (3): acceleration of spider and fly ----
p = 12
ink_line(p, 222.8, [t_('Resultant force = (m'), sub('s'), t_(' + m'), sub('f'), t_(')g \u2212 T'), sub('1'),
                    t_(', and m'), sub('s'), t_(' + m'), sub('f'), t_(' = 7.3 \u00d7 10'), sup('\u22124'), t_(' kg')])
ink_line(p, 250.9, [t_('so (7.3 \u00d7 10'), sup('\u22124'), t_(' kg \u00d7 9.81 N kg'), sup('\u22121'),
                    t_(') \u2212 1.9 \u00d7 10'), sup('\u22123'), t_(' N = 5.3 \u00d7 10'), sup('\u22123'), t_(' N')])
ink_line(p, 279.1, [t_('F = ma, so 5.3 \u00d7 10'), sup('\u22123'), t_(' N = 7.3 \u00d7 10'), sup('\u22124'),
                    t_(' kg \u00d7 a')])
ink_line(p, 307.3, [t_('a = 7.2 m s'), sup('\u22122')])
note_line(p, 335.5, '(do not penalise negative values.)')
tail_write(p, 448.2, [t_('7.2 m s'), sup('\u22122')], x=302)

# ---- p14 / Q16(a) (3): show that T is about 650 N ----
p = 13
ink_line(p, 289.7, [t_('mg = 2T sin\u03b8, and mg = (80 kg + 4 kg) \u00d7 9.81 N kg'), sup('\u22121'),
                    t_(' = 824 N')])
ink_line(p, 315.7, [t_('so 824 N = 2 \u00d7 T \u00d7 sin 40\u00b0')])
ink_line(p, 341.7, [t_('T = 641 N, which is about 650 N.')])

# ---- p14 / Q16(b) (5): why larger theta gives a smaller force on the poles ----
ink_line(p, 528.7, [t_('The horizontal force is the significant force on the poles, and T'), sub('H'),
                    t_(' = T cos \u03b8.')])
ink_line(p, 554.7, [t_('T = T'), sub('V'), t_(' \u00f7 sin \u03b8, and T'), sub('V'), t_(' does not change, as T'), sub('V'),
                    t_(' = \u00bd weight.')])
ink_line(p, 580.7, [t_('So as \u03b8 increases the horizontal component of tension/force decreases,')])
ink_line(p, 606.7, [t_('or the tension decreases, so the force on the poles supporting the hammock is smaller.')])

# ---- p16 / Q17(a)(i) (3): show that the distance fallen is about 0.4 m ----
p = 15
ink_line(p, 382.7, [t_('Time = 6 \u00d7 1/20 s = 0.30 s')])
ink_line(p, 408.7, [t_('s = ut + \u00bdat\u00b2 with u = 0, so s = \u00bd \u00d7 9.81 m s'), sup('\u22122'),
                    t_(' \u00d7 (0.30 s)'), sup('2')])
ink_line(p, 434.7, [t_('s = 0.44 m, which is about 0.4 m.')])

# ---- p16 / Q17(a)(ii) (4): horizontal velocity of the ball ----
ink_line(p, 576.6, [t_('Measured vertical distance X to Y = 5.7 cm, and measured horizontal distance')])
ink_line(p, 602.6, [t_('1st to 2nd bounce = 3.8 cm.')])
ink_line(p, 628.6, [t_('s = 0.44 m \u00d7 3.8 cm \u00f7 5.7 cm = 0.293 m')])
ink_line(p, 654.6, [t_('v = s/t = 0.293 m \u00f7 (11/20 s) = 0.53 m s'), sup('\u22121')])
note_line(p, 680.6, '(accept a correct horizontal distance between two points \u00b1 0.1 cm. Accept v = 0.49 to')
note_line(p, 706.6, '0.61 m s\u207b\u00b9, the ecf value from (a)(i). Using the show that value of 0.4 m gives 0.44 to')
note_line(p, 732.6, '0.56 m s\u207b\u00b9.)')
tail_write(p, 758.6, [t_('0.53 m s'), sup('\u22121')], x=302)

# ---- p17 / Q17(b) (2): why the bounce heights differ ----
p = 16
ink_line(p, 150.8, [t_('Energy is transferred to thermal/internal energy during the bounce, so energy is')])
ink_line(p, 179.0, [t_('dissipated as heat and the bounce is inelastic, so the velocity/speed/KE after')])
ink_line(p, 207.2, [t_('the bounce is less than the velocity before the bounce.')])
note_line(p, 235.4, '(do not credit references to frictional forces.)')

# ---- p17 / Q17(c)(i) (2): draw the first 4 positions with zero horizontal velocity ----
# printed balls centres (270.6, 366.5) (289.1, 416.7) (308.4, 479.0) (324.9, 550.0);
# the four drawn balls form one vertical column at x = 205, each drawn ball
# horizontally next to the printed ball at the same height
for y_c in (366.5, 416.7, 479.0, 550.0):
    doc[p].draw_circle((205.0, y_c), 8.5, color=INK, width=1.4)
note_at(p, 90, 578.0,
        'all four balls are vertically above one another and horizontally next to the original balls.')

# ---- p17 / Q17(c)(ii) (2): why the balls are drawn in these positions ----
ink_line(p, 629.4, [t_('There is no horizontal velocity, so the fall is vertical, with no horizontal')])
ink_line(p, 657.6, [t_('displacement/distance, and there is the same vertical acceleration, so the same')])
ink_line(p, 685.8, [t_('vertical position.')])

# ---- p19 / Q18(a) (4): Newton's laws and the rowing boat ----
p = 18
ink_line(p, 450.8, [t_('The oar exerts a force on the water, so by N3 the water exerts an opposite force')])
ink_line(p, 479.0, [t_('on the oar, so there is a resultant/net/unbalanced force,')])
ink_line(p, 507.2, [t_('and by N1/N2 the boat accelerates.')])

# ---- p20 / Q18(b)(i) (3): show that the work done is about 500 J ----
p = 19
ink_line(p, 408.7, [t_('Work done = area under the graph, and one square = 0.20 m \u00d7 100 N = 20 J.')])
ink_line(p, 434.7, [t_('26.2 squares \u00d7 20 J = 524 J, which is about 500 J.')])
note_line(p, 460.7, '(accept a value in the range 400 to 600 J, with an accurate value in the range 501 to 540 J.)')

# ---- p20 / Q18(b)(ii) (3): average power developed ----
ink_line(p, 646.7, [t_('Time per stroke = 60/24 = 2.5 s, and power = work done \u00f7 time.')])
ink_line(p, 672.7, [t_('Power = 524 J \u00f7 2.5 s = 210 W.')])
note_line(p, 698.7, '(ecf from (b)(i). The show that value gives 500 J \u00f7 2.5 s = 200 W.)')
tail_write(p, 776.7, [t_('210 W')], x=360)

# ---- p21 / Q18(c) (2): why the work done is greater than the KE gained ----
p = 20
ink_line(p, 150.8, [t_('There is friction/drag/resistance with the water, which causes K.E./turbulence/')])
ink_line(p, 179.0, [t_('movement of the water.')])

# ---- p21 / Q18(d) (1): why the rower and boat gain different KE ----
ink_line(p, 343.7, [t_('The boat and the rower have the same velocity, but the rower and the boat')])
ink_line(p, 371.9, [t_('have different masses.')])

# ---- p23 / Q19(a)(i) (1): laminar flow ----
p = 22
ink_line(p, 212.8, [t_('There is no abrupt change in direction/speed of flow, so the fluid flows in')])
ink_line(p, 241.0, [t_('layers/flow lines/streamlines, with no mixing of layers, the layers remain')])
ink_line(p, 269.2, [t_('parallel, and the velocity at a particular point remains constant.')])

# ---- p23 / Q19(a)(ii) (2): conditions for laminar flow ----
ink_line(p, 335.3, [t_('Any 2 from, a small object, a smooth surface, and a low/small velocity.')])

# ---- p24 / Q19(b)(i) (2): two other quantities to measure directly ----
p = 23
ink_line(p, 492.7, [t_('The distance between the markers, and the diameter of the ball bearing.')])

# ---- p24 / Q19(b)(ii) (1): quantity for the first term ----
ink_line(p, 638.7, [t_('The weight of the ball bearing.')])

# ---- p24 / Q19(b)(iii) (1): quantity for the second term ----
ink_line(p, 732.7, [t_('The upthrust, or the weight of glycerol/fluid displaced by the ball bearing.')])

# ---- p25 / Q19(b)(iv) (4): graphical method for the viscosity ----
p = 24
ink_line(p, 126.9, [t_('Calculate the velocity of the ball bearing for each drop, or use v = h/t.')])
ink_line(p, 155.0, [t_('Plot v against r'), sup('2'), t_(', or t against 1/d'), sup('2'),
                    t_(', and a straight line would be produced.')])
ink_line(p, 183.2, [t_('Determine the gradient of the straight line, and')])
ink_line(p, 211.4, [t_('\u03b7 = 2g(\u03c1'), sub('b'), t_(' \u2212 \u03c1'), sub('g'),
                    t_(') \u00f7 (9 \u00d7 gradient), or gradient = 2g(\u03c1'), sub('b'),
                    t_(' \u2212 \u03c1'), sub('g'), t_(') \u00f7 (9 \u00d7 \u03b7).')])
note_line(p, 239.6, '(only allow the plotting, gradient and \u03b7 marks if a straight line would be produced,')
note_line(p, 267.7, 'and do not allow the plotting mark if the graph axes are complex, e.g. Wb \u2212 Wg against 6\u03c0rv.')
note_line(p, 295.9, 'Allow a converse answer for a graph of r\u00b2 against v.)')

# ---- p25 / Q19(c) (2): effect of low temperatures on the glycerol supply ----
ink_line(p, 583.1, [t_('At a low temperature the flow rate of the glycerol is reduced/slower, or the speed')])
ink_line(p, 611.2, [t_('of the glycerol decreases, so the glycerol moves slowly,')])
ink_line(p, 639.4, [t_('because the viscosity is high/large/increased.')])
note_line(p, 667.6, '(do not accept thicker. Do not credit references to nitrogen removal or the flow of waste water.)')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
import os
print('size', os.path.getsize(OUT))
if PROBLEMS:
    print('POSITIONING PROBLEMS')
    for pr in PROBLEMS:
        print('  ', pr)
else:
    print('positioning checks passed - every line fits the right boundary')
