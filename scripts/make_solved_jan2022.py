"""
WPH11/01 January 2022 - solved paper generator.
Layer: original vector QP pages (*P67154A*, clean Pearson print - no reseller
watermark; question paper and mark scheme both taken from the official /
Save My Exams copies, WPH11_01_MS_2201) + LXGW WenKai 'ink' aligned to the
printed answer grid.
Quality standard:
  * coherent, linked worked solutions (principle -> equation -> substitution -> result with unit)
  * explicit cross-part links ("From (b)(i) ...", "with T from (a)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q13(a) vertical component of T marked on the free-body diagram,
      Q14    R and W force arrows on the student + what the reading is,
      Q16(d) the velocity-length sketch itself (the answer) with 8.0 cm/s and L-5 marked,
      Q18(a) velocity components v_x, v_y constructed on the ramp diagram.
Space policy: answers are never shortened; every part fits its printed space here,
with light notes in the spare rows (empty space below the question is used if needed).
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2022-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2022-jan-solved.pdf'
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
# SECTION A - crosses + side reasons (MS page 4)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 60.6, [446.5, 470.5, 494.5, 518.5], 0,
     ['graph runs from \u22121 m to',
      '+2 m: v = 3 \u00f7 6 = 0.5 m/s;',
      'final displacement is from',
      '0, so 2.0 m \u2192 A.']),
    (1, 60.6, [662.5, 686.5, 710.5, 734.5], 3,
     ['mass is the only scalar of',
      'the three; force and',
      'acceleration are vectors \u2014',
      'row D only.']),
    (2, 65.1, [566.5, 590.5, 614.5, 638.5], 0,
     ['v falls steadily from + to',
      '\u2212, so s rises, flattens at',
      'the top and falls: the',
      'inverted parabola \u2192 A.']),
    (3, 60.6, [410.5, 458.5, 506.5, 554.5], 2,
     ['Pythagoras adds squares:',
      'v = \u221a(8\u00b2 + 5\u00b2); \u03b8 is to',
      'the vertical, from tan \u03b8',
      '= 8/5 \u2192 C.']),
    (4, 65.1, [134.5, 170.5, 206.5, 242.5], 2,
     ['from rest, s = \u00bdat\u00b2 gives',
      'a = 2s/t\u00b2: the 2 on top,',
      't squared: (2 \u00d7 0.32)/',
      '0.63\u00b2 \u2192 C.']),
    (4, 65.1, [542.5, 566.5, 590.5, 614.5], 1,
     ['greater viscosity \u2192 lower',
      'terminal v for each mass,',
      'so the curve sits lower:',
      'a smaller gradient \u2192 B.']),
    (5, 60.6, [350.5, 374.5, 398.5, 422.5], 1,
     ['Q acts on the trolley, R',
      'on the person: equal,',
      'opposite, two bodies \u2014',
      'an N3 pair \u2192 B.']),
    (5, 60.6, [554.5, 578.5, 614.5, 650.5], 0,
     ['same stress to break:',
      '\u03c3 = F/A; twice the',
      'diameter is 4\u00d7 the area,',
      'so 4\u00d7 the force \u2192 A.']),
    (6, 65.1, [266.5, 290.5, 314.5, 338.5], 2,
     ['W hangs closer to Q:',
      'moments about W give',
      'P \u00d7 88 = Q \u00d7 49, so',
      'Q > P \u2192 C (P + Q = W).']),
    (6, 65.1, [458.5, 482.5, 506.5, 530.5], 1,
     ['kg m s\u207b\u00b2 is the newton,',
      'not the N s (momentum):',
      'not equivalent \u2192 B;',
      'A, C, D do match.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 5-13)
# =====================================================================

# ---- p8 / Q11 (7): asteroids, momentum ----
p = 7
ink_line(p, Rb(p, 340.5, 0), [t_('The total momentum of a system stays constant \u2014 the sum of the momenta')])
ink_line(p, Rb(p, 340.5, 1), [t_('before equals the sum after \u2014 provided no external resultant force acts.')])
ink_line(p, Rb(p, 529.2, 0), [t_('p = mv   \u2192   m = p \u00f7 v = 1.80 \u00d7 10'), sup('17'), t_(' \u00f7 2.19 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 529.2, 1), [t_('m = 8.22 \u00d7 10'), sup('13'), t_(' kg \u2248 8.2 \u00d7 10'), sup('13'), t_(' kg, as stated.')])
p = 8
ink_line(p, Rb(p, 148.4, 0), [t_('Momentum before = 1.80 \u00d7 10'), sup('17'), t_(' + (5.90 \u00d7 10'), sup('12'), t_(' \u00d7 15.0 \u00d7 10'), sup('3'), t_(') \u2014 B adds momentum')])
ink_line(p, Rb(p, 148.4, 1), [t_('= 1.80 \u00d7 10'), sup('17'), t_(' + 0.885 \u00d7 10'), sup('17'), t_(' = 2.685 \u00d7 10'), sup('17'), t_(' N s')])
ink_line(p, Rb(p, 148.4, 2), [t_('After the collision both move together: total mass = 8.22 \u00d7 10'), sup('13'), t_(' + 5.90 \u00d7 10'), sup('12')])
ink_line(p, Rb(p, 148.4, 3), [t_('= 8.81 \u00d7 10'), sup('13'), t_(' kg   (m from (b)(i))')])
ink_line(p, Rb(p, 148.4, 4), [t_('Momentum conservation:   2.685 \u00d7 10'), sup('17'), t_(' = 8.81 \u00d7 10'), sup('13'), t_(' \u00d7 v')])
ink_line(p, Rb(p, 148.4, 5), [t_('v = 2.685 \u00d7 10'), sup('17'), t_(' \u00f7 8.81 \u00d7 10'), sup('13')])
ink_line(p, Rb(p, 148.4, 6), [t_('v = 3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])
light_line(p, Rb(p, 148.4, 7), 'e.c.f. from (b)(i).')
tail_value(p, T_(p, 0), [t_('3.05 \u00d7 10'), sup('3'), t_(' m s'), sup('\u22121')])

# ---- p10-11 / Q12 (8): lift + counterweight ----
p = 9
ink_line(p, Rb(p, 450.2, 0), [t_('As the lift rises, the counterweight falls and transfers energy to it,')])
ink_line(p, Rb(p, 450.2, 1), [t_('so the motor has to supply less energy: less work is needed from it.')])
light_line(p, Rb(p, 450.2, 2), '(Or: the counterweight reduces the resultant force the motor must lift.)')
p = 10
ink_line(p, Rb(p, 172.3, 0), [t_('Energy to raise the lift and people:  \u0394E'), sub('1'), t_(' = mg\u0394h = 2250 \u00d7 9.81 \u00d7 40.0')])
ink_line(p, Rb(p, 172.3, 1), [t_('\u0394E'), sub('1'), t_(' = 8.83 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 2), [t_('The falling counterweight gives back:  \u0394E'), sub('2'), t_(' = 1300 \u00d7 9.81 \u00d7 40.0 = 5.10 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 3), [t_('Energy the motor must supply = 8.83 \u00d7 10'), sup('5'), t_(' \u2212 5.10 \u00d7 10'), sup('5'), t_(' = 3.73 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 172.3, 4), [t_('Output power:  P = \u0394W \u00f7 \u0394t = 3.73 \u00d7 10'), sup('5'), t_(' \u00f7 30.0')])
ink_line(p, Rb(p, 172.3, 5), [t_('P = 1.24 \u00d7 10'), sup('4'), t_(' W \u2248 12 kW, as stated.')])
light_line(p, Rb(p, 172.3, 6), 'Or: resultant force = (2250 \u2212 1300) \u00d7 9.81 = 9.32 kN; P = Fv, v = 40.0/30.0.')
ink_line(p, Rb(p, 459.7, 0), [t_('Input power = useful output + dissipated:  P'), sub('in'), t_(' = 12.4 kW + 3.6 kW = 16.0 kW')])
ink_line(p, Rb(p, 459.7, 1), [t_('efficiency = useful power output \u00f7 total power input = 12.4 \u00f7 16.0')])
ink_line(p, Rb(p, 459.7, 2), [t_('efficiency = 0.78')])
light_line(p, Rb(p, 459.7, 3), '0.775\u20130.78 accepted (e.c.f. from (b)).')
tail_value(p, T_(p, 0), [t_('0.78')])

# ---- p12 / Q13(a) (3): Tyrolean traverse tension ----
p = 11
ink_line(p, Rb(p, 612.3, 0), [t_('The climber is in equilibrium: the vertical components of the two tensions')])
ink_line(p, Rb(p, 612.3, 1), [t_('together balance the weight (the horizontal components cancel).')])
ink_line(p, Rb(p, 612.3, 2), [t_('Each rope makes 76\u00b0 with the vertical, so:   2 \u00d7 T cos 76\u00b0 = 650 N')])
ink_line(p, Rb(p, 612.3, 3), [t_('T = 650 \u00f7 (2 \u00d7 cos 76\u00b0) = 650 \u00f7 (2 \u00d7 0.2419)')])
ink_line(p, Rb(p, 612.3, 4), [t_('T = 1343 N \u2248 1.3 \u00d7 10'), sup('3'), t_(' N, as stated.')])
# diagram ink: vertical component of T marked on the free-body diagram
pg = doc[p]
arrow(pg, 309, 450, 309, 402, INK, 1.0, 5)
draw_seg(pg, 315, 412, [t_('T cos 76\u00b0 from each rope')], 9.5, INK, 'wkR', REG)

# ---- p13 / Q13(b) (6): strain + Young modulus ----
p = 12
ink_line(p, Rb(p, 297.5, 0), [t_('The climber hangs at the mid-point, so each half is 60 m unstretched.')])
ink_line(p, Rb(p, 297.5, 1), [t_('At 76\u00b0 to the vertical, the stretched half-length is:')])
ink_line(p, Rb(p, 297.5, 2), [t_('(x + \u0394x) \u00f7 2 = 60 \u00f7 sin 76\u00b0 = 61.8 m')])
ink_line(p, Rb(p, 297.5, 3), [t_('\u0394x = 2 \u00d7 61.8 \u2212 120 = 3.7 m')])
ink_line(p, Rb(p, 297.5, 4), [t_('strain \u03b5 = \u0394x \u00f7 x = 3.7 \u00f7 120')])
ink_line(p, Rb(p, 297.5, 5), [t_('\u03b5 = 0.031  (about 3%)')])
tail_value(p, T_(p, 0), [t_('0.031')])
ink_line(p, Rb(p, 556.7, 0), [t_('Stress in the rope, with T from (a) and A = 3.14 \u00d7 10'), sup('\u22124'), t_(' m'), sup('2'), t_(':')])
ink_line(p, Rb(p, 556.7, 1), [t_('\u03c3 = F \u00f7 A = 1343 \u00f7 3.14 \u00d7 10'), sup('\u22124'), t_(' = 4.28 \u00d7 10'), sup('6'), t_(' Pa')])
ink_line(p, Rb(p, 556.7, 2), [t_('E = \u03c3 \u00f7 \u03b5   (\u03b5 from (b)(i))')])
ink_line(p, Rb(p, 556.7, 3), [t_('E = 4.28 \u00d7 10'), sup('6'), t_(' \u00f7 0.031')])
ink_line(p, Rb(p, 556.7, 4), [t_('E = 1.38 \u00d7 10'), sup('8'), t_(' Pa')])
light_line(p, Rb(p, 556.7, 5), '1.3\u20131.4 \u00d7 10\u2078 Pa accepted (e.c.f. from (a) and (b)(i)).')
tail_value(p, T_(p, 1), [t_('1.4 \u00d7 10'), sup('8'), t_(' Pa')])

# ---- p14 / Q14* (6): scales in a lift, structured ----
p = 13
ink_line(p, Rb(p, 377.3, 0), [t_('The reading is the force R of the scales pushing up on the student, so')])
ink_line(p, Rb(p, 377.3, 1), [t_('each stage is decided by comparing R with his 600 N weight W.')])
ink_line(p, Rb(p, 377.3, 2), [t_('At constant velocity the resultant force on the student is zero, so')])
ink_line(p, Rb(p, 377.3, 3), [t_('R = W exactly: the scales read 600 N, just as at rest.')])
ink_line(p, Rb(p, 377.3, 4), [t_('When the lift decelerates while still moving up, the student decelerates')])
ink_line(p, Rb(p, 377.3, 5), [t_('too: his acceleration is downwards, so by Newton\u2019s second law')])
ink_line(p, Rb(p, 377.3, 6), [t_('W \u2212 R = ma > 0: there is a resultant downward force, so R < W.')])
ink_line(p, Rb(p, 377.3, 7), [t_('The scales read less than 600 N during the deceleration \u2014 the faster')])
ink_line(p, Rb(p, 377.3, 8), [t_('the deceleration, the lower the reading \u2014 and the reading returns to')])
ink_line(p, Rb(p, 377.3, 9), [t_('600 N once the lift is at rest.')])
light_line(p, Rb(p, 377.3, 10), 'Linkage: N2 at every stage \u2014 a = 0 \u2192 R = W; a downwards \u2192 R < W.')
# diagram ink: R and W on the student + what the reading is
pg = doc[p]
arrow(pg, 316, 274, 316, 228, INK, 1.2)
note(pg, 320, 236, 'R', color=INK)
arrow(pg, 331, 232, 331, 276, INK, 1.2)
note(pg, 335, 262, 'W', color=INK)
note(pg, 250, 302, 'reading = R (force of the scales on the student)')

# ---- p16-17 / Q15 (10): floating hollow cylinder ----
p = 15
ink_line(p, Rb(p, 358.9, 0), [t_('The cylinder is hollow, so its average density is less than that of water')])
ink_line(p, Rb(p, 358.9, 1), [t_('(most of its volume is air). It therefore floats with part submerged.')])
ink_line(p, Rb(p, 358.9, 2), [t_('The upthrust \u2014 the weight of displaced water \u2014 equals its total weight.')])
ink_line(p, Rb(p, 533.5, 0), [t_('Volume of the cylinder:  V = \u03c0r'), sup('2'), t_('l = \u03c0 \u00d7 (1.05 \u00d7 10'), sup('\u22122'), t_(')'), sup('2'), t_(' \u00d7 4.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 533.5, 1), [t_('V = 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 2), [t_('63% is submerged, so the volume of water displaced is')])
ink_line(p, Rb(p, 533.5, 3), [t_('V'), sub('disp'), t_(' = 0.63 \u00d7 1.39 \u00d7 10'), sup('\u22125'), t_(' = 8.76 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 533.5, 4), [t_('Floating: upthrust = weight, so the cylinder\u2019s mass equals the mass of')])
ink_line(p, Rb(p, 533.5, 5), [t_('displaced water:  m = \u03c1V = 1.0 \u00d7 10'), sup('3'), t_(' \u00d7 8.76 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 533.5, 6), [t_('m = 8.76 \u00d7 10'), sup('\u22123'), t_(' kg \u2248 9 \u00d7 10'), sup('\u22123'), t_(' kg, as stated.')])
p = 16
ink_line(p, Rb(p, 162.4, 0), [t_('Volume of metal (the same for gold and brass, as stated):')])
ink_line(p, Rb(p, 162.4, 1), [t_('V'), sub('m'), t_(' = m \u00f7 \u03c1'), sub('brass'), t_(' = 8.76 \u00d7 10'), sup('\u22123'), t_(' \u00f7 8.7 \u00d7 10'), sup('3'), t_(' \u2248 1.0 \u00d7 10'), sup('\u22126'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 162.4, 2), [t_('Mass of the gold cylinder:  m'), sub('gold'), t_(' = \u03c1'), sub('gold'), t_('V'), sub('m'), t_(' = 19.3 \u00d7 10'), sup('3'), t_(' \u00d7 1.0 \u00d7 10'), sup('\u22126')])
ink_line(p, Rb(p, 162.4, 3), [t_('m'), sub('gold'), t_(' = 1.93 \u00d7 10'), sup('\u22122'), t_(' kg')])
ink_line(p, Rb(p, 162.4, 4), [t_('To float, it would need to displace 1.93 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_(' of water \u2014 but even')])
ink_line(p, Rb(p, 162.4, 5), [t_('fully submerged it displaces only 1.39 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3'), t_('. So the gold sinks.')])

# ---- p18-19 / Q16 (10): pinball launcher ----
p = 17
ink_line(p, Rb(p, 471.0, 0), [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'), t_(' = '), HALF, t_(' \u00d7 12 \u00d7 10'), sup('\u22123'), t_(' \u00d7 (8.0 \u00d7 10'), sup('\u22122'), t_(')'), sup('2')])
ink_line(p, Rb(p, 471.0, 1), [t_('E'), sub('k'), t_(' = 3.84 \u00d7 10'), sup('\u22125'), t_(' J \u2248 4 \u00d7 10'), sup('\u22125'), t_(' J, as stated.')])
ink_line(p, Rb(p, 621.6, 0), [t_('All the stored elastic energy becomes kinetic energy:')])
ink_line(p, Rb(p, 621.6, 1), [t_('\u0394E'), sub('el'), t_(' = '), HALF, t_('F\u0394x = 3.84 \u00d7 10'), sup('\u22125'), t_(' J,  with \u0394x = 5.0 \u00d7 10'), sup('\u22122'), t_(' m')])
ink_line(p, Rb(p, 621.6, 2), [t_('F = 2 \u00d7 3.84 \u00d7 10'), sup('\u22125'), t_(' \u00f7 5.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 621.6, 3), [t_('F = 1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
tail_value(p, T_(p, 0), [t_('1.54 \u00d7 10'), sup('\u22123'), t_(' N')])
p = 18
ink_line(p, Rb(p, 110.4, 0), [t_('Hooke\u2019s law (stiffness k):  F = k\u0394x, with F and \u0394x from (b)')])
ink_line(p, Rb(p, 110.4, 1), [t_('k = F \u00f7 \u0394x = 1.54 \u00d7 10'), sup('\u22123'), t_(' \u00f7 5.0 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 110.4, 2), [t_('k = 0.031 N m'), sup('\u22121')])
light_line(p, Rb(p, 110.4, 3), '\u2248 0.03 N m\u207b\u00b9 (e.c.f. from (b)).')
tail_value(p, T_(p, 0), [t_('0.031 N m'), sup('\u22121')])
# (d) sketch: velocity against length of spring (the answer itself)
pg = doc[p]
pg.draw_line((315, 443.5), (315, 449.5), color=INK, width=1.0)          # L-5 tick
note(pg, 300, 459.6, 'L \u2212 5', color=INK)
N = 16
P0, P1, P2, P3 = (315, 446.5), (326, 410), (331, 372), (347.4, 372)
pts = []
for i in range(N + 1):
    u = i / N
    xq = (1 - u) ** 3 * P0[0] + 3 * u * (1 - u) ** 2 * P1[0] + 3 * u ** 2 * (1 - u) * P2[0] + u ** 3 * P3[0]
    yq = (1 - u) ** 3 * P0[1] + 3 * u * (1 - u) ** 2 * P1[1] + 3 * u ** 2 * (1 - u) * P2[1] + u ** 3 * P3[1]
    pts.append((xq, yq))
for i in range(N):
    pg.draw_line(pts[i], pts[i + 1], color=INK, width=1.3)
pg.draw_line((347.4, 372), (390, 372), color=INK, width=1.3)            # levels off at L
dash(pg, 204, 372, 345, 372)
draw_seg(pg, 206, 368, [t_('8.0 cm s'), sup('\u22121')], 9.5, INK, 'wkR', REG)

# ---- p20-21 / Q17 (11): Stokes' law ----
p = 19
ink_line(p, Rb(p, 158.3, 0), [t_('Stokes\u2019 law is valid for a small sphere, moving at low speed,')])
ink_line(p, Rb(p, 158.3, 1), [t_('through laminar (steady, non-turbulent) flow.')])
ink_line(p, Rb(p, 366.8, 0), [t_('r = 4.5 \u00d7 10'), sup('\u22123'), t_(' \u00f7 2 = 2.25 \u00d7 10'), sup('\u22123'), t_(' m;  drag F = 6\u03c0\u03b7rv')])
ink_line(p, Rb(p, 366.8, 1), [t_('F = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 5.2 \u00d7 10'), sup('\u22123'), t_(' = 1.57 \u00d7 10'), sup('\u22125'), t_(' N')])
ink_line(p, Rb(p, 366.8, 2), [t_('The driving force and drag are opposite, so the resultant is their')])
ink_line(p, Rb(p, 366.8, 3), [t_('difference:  2.3 \u00d7 10'), sup('\u22125'), t_(' \u2212 1.6 \u00d7 10'), sup('\u22125')])
ink_line(p, Rb(p, 366.8, 4), [t_('resultant = 0.7 \u00d7 10'), sup('\u22125'), t_(' N = 7 \u00d7 10'), sup('\u22126'), t_(' N')])
tail_value(p, T_(p, 0), [t_('7 \u00d7 10'), sup('\u22126'), t_(' N')])
ink_line(p, Rb(p, 602.0, 0), [t_('At the maximum speed the resultant force is zero, so drag = 2.3 \u00d7 10'), sup('\u22125'), t_(' N:')])
ink_line(p, Rb(p, 602.0, 1), [t_('2.3 \u00d7 10'), sup('\u22125'), t_(' = 6\u03c0 \u00d7 7.1 \u00d7 10'), sup('\u22122'), t_(' \u00d7 2.25 \u00d7 10'), sup('\u22123'), t_(' \u00d7 v'), sub('max')])
ink_line(p, Rb(p, 602.0, 2), [t_('v'), sub('max'), t_(' = 2.3 \u00d7 10'), sup('\u22125'), t_(' \u00f7 3.01 \u00d7 10'), sup('\u22123')])
ink_line(p, Rb(p, 602.0, 3), [t_('v'), sub('max'), t_(' = 7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('7.6 \u00d7 10'), sup('\u22123'), t_(' m s'), sup('\u22121')])
p = 20
ink_line(p, Rb(p, 148.3, 0), [t_('Larger diameter: a bigger radius pushes through more liquid, so at any')])
ink_line(p, Rb(p, 148.3, 1), [t_('given speed the drag 6\u03c0\u03b7rv is larger. The same driving force then')])
ink_line(p, Rb(p, 148.3, 2), [t_('balances the drag at a lower speed.')])
ink_line(p, Rb(p, 148.3, 3), [t_('Lower temperature: a liquid is more viscous when colder, which again')])
ink_line(p, Rb(p, 148.3, 4), [t_('means a larger drag force at a given speed.')])
ink_line(p, Rb(p, 148.3, 5), [t_('Both changes act the same way, so the maximum speed the sphere can')])
ink_line(p, Rb(p, 148.3, 6), [t_('reach will decrease.')])

# ---- p22-23 / Q18 (9): motorcyclist projectile ----
p = 21
ink_line(p, Rb(p, 342.4, 0), [t_('Resolve the 35 m s'), sup('\u22121'), t_(' velocity at 25\u00b0 to the horizontal (marked on the')])
ink_line(p, Rb(p, 342.4, 1), [t_('diagram):  v'), sub('x'), t_(' = 35 cos 25\u00b0,  v'), sub('y'), t_(' = 35 sin 25\u00b0')])
tail_value(p, T_(p, 0), [t_('31.7 m s'), sup('\u22121')])
tail_value(p, T_(p, 1), [t_('14.8 m s'), sup('\u22121')])
# diagram ink: components constructed on the ramp diagram
pg = doc[p]
arrow(pg, 209.3, 127.7, 269.7, 127.7, INK, 1.0, 5)
arrow(pg, 269.7, 127.7, 269.7, 111.7, INK, 1.0, 5)
draw_seg(pg, 214, 142, [t_('v'), sub('x'), t_(' = 31.7 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
draw_seg(pg, 275, 122, [t_('v'), sub('y'), t_(' = 14.8 m s'), sup('\u22121')], 9.5, INK, 'wkR', REG)
p = 22
ink_line(p, Rb(p, 134.3, 0), [t_('Horizontal: v'), sub('x'), t_(' is constant (no air resistance), so the time to cross')])
ink_line(p, Rb(p, 134.3, 1), [t_('the 100 m river is  t = 100 \u00f7 31.7 = 3.15 s   (v'), sub('x'), t_(' from (a))')])
ink_line(p, Rb(p, 134.3, 2), [t_('Vertical in this time (down positive):')])
ink_line(p, Rb(p, 134.3, 3), [t_('s = \u2212v'), sub('y'), t_('t + '), HALF, t_('gt'), sup('2'), t_(' = \u221214.8 \u00d7 3.15 + '), HALF, t_(' \u00d7 9.81 \u00d7 3.15'), sup('2')])
ink_line(p, Rb(p, 134.3, 4), [t_('s = \u221246.6 + 48.7 = +2.1 m')])
ink_line(p, Rb(p, 134.3, 5), [t_('So the rider is 2.1 m BELOW the launch level when he reaches the far bank.')])
ink_line(p, Rb(p, 134.3, 6), [t_('The landing side is 3.0 m lower, and 2.1 m < 3.0 m, so he is still about')])
ink_line(p, Rb(p, 134.3, 7), [t_('0.9 m above the ground: he lands on the other side of the river.')])
light_line(p, Rb(p, 134.3, 8), 'Or: time to drop 3.0 m below launch level is 3.21 s, giving a range of')
light_line(p, Rb(p, 134.3, 9), '31.7 \u00d7 3.21 \u2248 102 m > 100 m \u2014 the same conclusion.')
ink_line(p, Rb(p, 454.0, 0), [t_('Air resistance acts opposite to the motion, so it has a component')])
ink_line(p, Rb(p, 454.0, 1), [t_('against the horizontal motion: the horizontal speed decreases.')])
ink_line(p, Rb(p, 454.0, 2), [t_('The rider also does not rise as high, so the time in the air is shorter.')])
ink_line(p, Rb(p, 454.0, 3), [t_('Less time at a lower horizontal speed means the horizontal distance')])
ink_line(p, Rb(p, 454.0, 4), [t_('travelled is reduced, so he falls short of the far bank \u2014 the jump no')])
ink_line(p, Rb(p, 454.0, 5), [t_('longer reaches the other side of the river.')])

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
