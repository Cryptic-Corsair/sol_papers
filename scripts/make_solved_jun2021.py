"""
WPH11/01 June 2021 - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed answer grid.
Source of every answer point: WPH11_01_2106_MS (Pearson, Summer 2021).
Quality standard:
  * coherent, linked worked solutions (principle -> equation -> substitution -> result with unit)
  * explicit cross-part links ("From (a) ...", "using k from (c)(ii)")
  * light-blue lines = MS alternatives / accepted ranges / examiner notes
  * selective diagram ink only where it earns marks or unlocks understanding:
      Q12  ramp length + velocity arrow at B (used by both parts),
      Q14  velocity components + landing level / 0.91 m clearance (the answer itself),
      Q16  R1 / R2 reaction values on the printed arrows,
      Q17  two rope tensions F, F on the moving pulley + "2F = 5000 N" note,
      Q18  large gradient triangle on the printed best-fit line.
Space policy: answers are never shortened; every part fits its printed space here,
with light notes in the spare rows (empty space below the question is used if needed).
"""
import math
import fitz

SRC = '/home/z/my-project/work/sources/wph11-2021-june-qp.pdf'
OUT = '/home/z/my-project/download/wph11-2021-june-solved.pdf'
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
def ms_unit(): return [t_(' m s'), sup('\u22121')]

# =====================================================================
# SECTION A - crosses + side reasons (MS page 6)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, reason lines)
    (1, 61.8, [195.8, 219.8, 243.8, 267.8], 3,
     ['k.e. = \u00bdmv\u00b2 \u2014 no direction,',
      'so it is the scalar \u2192 D.',
      'weight & momentum are',
      'vectors; so is velocity.']),
    (1, 61.8, [387.8, 435.8, 483.8, 531.8], 2,
     ['\u03c1 = m/V: divide 35.0 by',
      '9.81 \u00d7 1.32 \u00d7 10\u207b\u00b3 \u2014 only',
      'C puts (g \u00d7 V) in the',
      'denominator \u2192 C.']),
    (2, 66.4, [111.8, 135.8, 171.8, 207.8], 2,
     ['constant v \u2192 resultant = 0;',
      'the push of the road on the',
      'tyres is the driving force:',
      'it acts forwards \u2192 C.']),
    (2, 66.4, [351.8, 387.8, 435.8, 483.8], 1,
     ['efficiency = out \u00f7 in, so',
      'input energy per hour =',
      '1.2 \u00d7 10\u00b9\u00b3 \u00f7 0.32 (J); power',
      '= that \u00f7 3600 s \u2192 B.']),
    (3, 61.8, [147.8, 195.8, 243.8, 291.8], 3,
     ['compression shortens the',
      'object: \u0394x = Fx/AE, so new',
      'length = x \u2212 Fx/AE \u2192 D',
      '(B would lengthen it).']),
    (3, 61.8, [411.8, 459.8, 507.8, 555.8], 1,
     ['P = W/t = Fs/t, so',
      'F = Pt/s \u2192 B.',
      'unit check: W\u00b7s/m = N.']),
    (4, 66.4, [495.8, 519.8, 543.8, 567.8], 1,
     ['same g, same height: same',
      'a, same speed gain, same',
      'final speed \u2014 but velocity',
      'has direction too \u2192 B.']),
    (5, 61.8, [471.8, 495.8, 519.8, 543.8], 2,
     ['as v grows, drag grows,',
      'a = (F \u2212 D)/m falls to zero',
      'when the speed is constant;',
      'only C ends at a = 0.']),
    (6, 66.4, [375.8, 399.8, 423.8, 447.8], 3,
     ['X is where the graph',
      'flattens: large strain for',
      'little extra stress =',
      'the yield point \u2192 D.']),
    (7, 61.8, [231.8, 303.8, 375.8, 447.8], 2,
     ['tip-to-tail: F\u2082 starts at the',
      'head of F\u2081; R joins the tail',
      'of F\u2081 to the head of F\u2082',
      '\u2192 C (B, D wrong diagonal).']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    mcq_reason(doc[pno], ys[0], reason)

# =====================================================================
# SECTION B (MS pages 7-14)
# =====================================================================

# ---- p9 / Q11 (6): railway carriages, momentum ----
p = 8
ink_line(p, Rb(p, 250.6, 0), [t_('They couple, so after the collision one body of mass')])
ink_line(p, Rb(p, 250.6, 1), [t_('(7.15 + 5.35) \u00d7 10'), sup('4'), t_(' kg moves at 3.62 m s'), sup('\u22121'), t_(':')])
ink_line(p, Rb(p, 250.6, 2), [t_('p = mv = 12.50 \u00d7 10'), sup('4'), t_(' \u00d7 3.62 = 4.53 \u00d7 10'), sup('5'), t_(' kg m s'), sup('\u22121')])
ink_line(p, Rb(p, 250.6, 3), [t_('\u2248 4.5 \u00d7 10'), sup('5'), t_(' kg m s'), sup('\u22121'), t_(', as stated.')])
light_line(p, Rb(p, 250.6, 3), 'Reverse calculation also gains both marks.', x=360, size=9.0)
ink_line(p, Rb(p, 401.2, 0), [t_('Momentum is conserved (no external horizontal resultant force):')])
ink_line(p, Rb(p, 401.2, 1), [t_('7.15 \u00d7 10'), sup('4'), t_(' \u00d7 4.50 + 5.35 \u00d7 10'), sup('4'), t_(' \u00d7 v = 4.525 \u00d7 10'), sup('5'), t_('  (p from (a))')])
ink_line(p, Rb(p, 401.2, 2), [t_('v = (4.525 \u2212 3.22) \u00d7 10'), sup('5'), t_(' \u00f7 5.35 \u00d7 10'), sup('4'), t_(' = 2.44 m s'), sup('\u22121')])
light_line(p, Rb(p, 401.2, 3), '2.44\u20132.45 m s\u207b\u00b9 accepted (e.c.f. from (a)).')
tail_value(p, T_(p, 0), [t_('2.44 m s'), sup('\u22121')])
ink_line(p, Rb(p, 608.3, 0), [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'), t_(':  before = '), HALF, t_('\u00d77.15\u00d710'), sup('4'), t_('\u00d74.50'), sup('2'), t_(' + '), HALF, t_('\u00d75.35\u00d710'), sup('4'), t_('\u00d72.44'), sup('2')])
ink_line(p, Rb(p, 608.3, 1), [t_('= 8.84 \u00d7 10'), sup('5'), t_(' J;  after = '), HALF, t_('\u00d7 12.50 \u00d7 10'), sup('4'), t_(' \u00d7 3.62'), sup('2'), t_(' = 8.19 \u00d7 10'), sup('5'), t_(' J')])
ink_line(p, Rb(p, 608.3, 2), [t_('\u0394E'), sub('k'), t_(' = 8.84 \u2212 8.19 = 0.65 \u2192 6.5 \u00d7 10'), sup('4'), t_(' J (to heat and sound)')])
tail_value(p, T_(p, 1), [t_('6.5 \u00d7 10'), sup('4'), t_(' J')])

# ---- p10 / Q12 (7): trolley on track, energy -> suvat ----
p = 9
ink_line(p, Rb(p, 330.1, 0), [t_('Friction and air resistance are negligible, so the loss of g.p.e.')])
ink_line(p, Rb(p, 330.1, 1), [t_('over the vertical drop \u0394h = 0.50 m becomes k.e.:')])
ink_line(p, Rb(p, 330.1, 2), [HALF, t_('mv'), sup('2'), t_(' = mg\u0394h   \u2192   v = '), rt('2 \u00d7 9.81 \u00d7 0.50')])
ink_line(p, Rb(p, 330.1, 3), [t_('v = 3.13 m s'), sup('\u22121'), t_(' \u2248 3 m s'), sup('\u22121'), t_(', as stated.')])
light_line(p, Rb(p, 330.1, 4), 'Or: a = g sin\u03b8 with tan\u03b8 = 0.50/2.0, then v\u00b2 = 2as. Reverse working scores max 2.')
ink_line(p, Rb(p, 508.9, 0), [t_('Ramp length AB = '), rt('2.0\u00b2 + 0.50\u00b2'), t_(' = 2.06 m (marked on the diagram).')])
ink_line(p, Rb(p, 508.9, 1), [t_('A\u2192B (from rest):  s = '), HALF, t_('(u + v)t   \u2192   2.06 = '), HALF, t_(' \u00d7 3.13 \u00d7 t'), sub('AB')])
ink_line(p, Rb(p, 508.9, 2), [t_('t'), sub('AB'), t_(' = 2 \u00d7 2.06 \u00f7 3.13 = 1.32 s')])
ink_line(p, Rb(p, 508.9, 3), [t_('B\u2192C: the speed stays 3.13 m s'), sup('\u22121'), t_(' (horizontal, no friction), so')])
ink_line(p, Rb(p, 508.9, 4), [t_('t'), sub('BC'), t_(' = s/u = 1.00 \u00f7 3.13 = 0.32 s')])
ink_line(p, Rb(p, 508.9, 5), [t_('Time A\u2192C = t'), sub('AB'), t_(' + t'), sub('BC'), t_(' = 1.32 + 0.32 = 1.64 s')])
light_line(p, Rb(p, 508.9, 6), '1.65 s if the "show that" value 3.1 m s\u207b\u00b9 is carried through (both accepted).')
tail_value(p, T_(p, 0), [t_('1.64 s')])
# diagram ink: ramp length + velocity arrow at B
pg = doc[p]
note(pg, 200, 196, 'AB = 2.06 m', color=INK)
arrow(pg, 320, 184, 358.3, 195.5, INK, 1.3)
note(pg, 298, 178, '3.1 m s\u207b\u00b9', color=INK)

# ---- p12 / Q13(a) (4): submarine upthrust ----
p = 11
ink_line(p, Rb(p, 442.7, 0), [t_('The submarine displaces a volume V = 5.83 \u00d7 10'), sup('3'), t_(' m'), sup('3'), t_(' of seawater, so')])
ink_line(p, Rb(p, 442.7, 1), [t_('U = \u03c1Vg = 1.03 \u00d7 10'), sup('3'), t_(' \u00d7 9.81 \u00d7 5.83 \u00d7 10'), sup('3')])
ink_line(p, Rb(p, 442.7, 2), [t_('U = 5.89 \u00d7 10'), sup('7'), t_(' N')])
tail_value(p, T_(p, 0), [t_('5.9 \u00d7 10'), sup('7'), t_(' N')])
ink_line(p, Rb(p, 621.5, 0), [t_('It is stationary, so the resultant force is zero: weight = upthrust.')])
ink_line(p, Rb(p, 621.5, 1), [t_('W = mg   \u2192   m = 5.89 \u00d7 10'), sup('7'), t_(' \u00f7 9.81 = 6.00 \u00d7 10'), sup('6'), t_(' kg')])
ink_line(p, Rb(p, 621.5, 2), [t_('\u2014 exactly the mass of the displaced seawater, as the value states.')])

# ---- p13 / Q13(b) (5): lower-density water ----
p = 12
ink_line(p, Rb(p, 164.8, 0), [t_('The displaced volume is unchanged but \u03c1 is smaller, so the upthrust')])
ink_line(p, Rb(p, 164.8, 1), [t_('is now less than the weight: a resultant force acts downwards.')])
ink_line(p, Rb(p, 164.8, 2), [t_('The submarine therefore accelerates downwards and begins to sink.')])
ink_line(p, Rb(p, 353.5, 0), [t_('New upthrust: U = 1.01 \u00d7 10'), sup('3'), t_(' \u00d7 9.81 \u00d7 5.83 \u00d7 10'), sup('3'), t_(' = 5.78 \u00d7 10'), sup('7'), t_(' N')])
ink_line(p, Rb(p, 353.5, 1), [t_('Excess of weight over upthrust = 5.89 \u00d7 10'), sup('7'), t_(' \u2212 5.78 \u00d7 10'), sup('7'), t_(' = 1.14 \u00d7 10'), sup('6'), t_(' N')])
ink_line(p, Rb(p, 353.5, 2), [t_('m = 1.14 \u00d7 10'), sup('6'), t_(' \u00f7 9.81 = 1.17 \u00d7 10'), sup('5'), t_(' kg')])
ink_line(p, Rb(p, 353.5, 3), [t_('So about 1.2 \u00d7 10'), sup('5'), t_(' kg of water must be pumped OUT of the tanks.')])
light_line(p, Rb(p, 353.5, 3), 'e.c.f. from (a)(i).', x=468, size=8.5)
tail_value(p, T_(p, 0), [t_('1.2 \u00d7 10'), sup('5'), t_(' kg')])

# ---- p14-15 / Q14 (8): skier projectile ----
p = 13
ink_line(p, Rb(p, 375.2, 0), [t_('Resolve the launch velocity (components marked on the diagram):')])
ink_line(p, Rb(p, 375.2, 1), [t_('v'), sub('H'), t_(' = 25 cos 10\u00b0 = 24.6 m s'), sup('\u22121'), t_(',   v'), sub('V'), t_(' = 25 sin 10\u00b0 = 4.3 m s'), sup('\u22121'), t_(' up.')])
ink_line(p, Rb(p, 375.2, 2), [t_('Time to cross the 30 m gap:  t = 30 \u00f7 24.6 = 1.22 s.')])
ink_line(p, Rb(p, 375.2, 3), [t_('Vertical displacement in this time (down positive):')])
ink_line(p, Rb(p, 375.2, 4), [t_('s = \u22124.34 \u00d7 1.22 + '), HALF, t_(' \u00d7 9.81 \u00d7 1.22'), sup('2'), t_(' = \u22125.3 + 7.3 = +1.99 m')])
ink_line(p, Rb(p, 375.2, 5), [t_('So the skier falls 1.99 m below ramp level while crossing the gap.')])
ink_line(p, Rb(p, 375.2, 6), [t_('The ramp is 2.9 m above the flat, so she is still 2.9 \u2212 1.99 = 0.91 m')])
ink_line(p, Rb(p, 375.2, 7), [t_('above it when she arrives: she does reach the flat before landing.')])
light_line(p, Rb(p, 375.2, 8), 'Or: fall 2.9 m takes 1.33 s, so range = 32.7 m > 30 m \u2014 same conclusion.', size=8.5)
p = 14
ink_line(p, Rb(p, 174.8, 0), [t_('Work-energy: the stopping force does work \u0394W = F\u0394s on the skier.')])
ink_line(p, Rb(p, 174.8, 1), [t_('E'), sub('k'), t_(' = '), HALF, t_('mv'), sup('2'), t_(' = '), HALF, t_(' \u00d7 63 \u00d7 23'), sup('2'), t_(' = 1.67 \u00d7 10'), sup('4'), t_(' J')])
ink_line(p, Rb(p, 174.8, 2), [t_('F \u00d7 43 = 1.67 \u00d7 10'), sup('4'), t_('   \u2192   F = 1.67 \u00d7 10'), sup('4'), t_(' \u00f7 43 = 388 N')])
ink_line(p, Rb(p, 174.8, 3), [t_('\u2248 3.9 \u00d7 10'), sup('2'), t_(' N, acting backwards (opposite to the motion).')])
light_line(p, Rb(p, 174.8, 4), 'Or: v\u00b2 = u\u00b2 + 2as \u2192 a = 23\u00b2/(2\u00d743) = 6.15 m s\u207b\u00b2, F = 63 \u00d7 6.15 = 3.9 \u00d7 10\u00b2 N.')
tail_value(p, T_(p, 0), [t_('3.9 \u00d7 10'), sup('2'), t_(' N')])
# diagram ink: components + landing level
pg = doc[13]
arrow(pg, 261.5, 169.8, 345, 169.8, INK, 1.3)
note(pg, 286, 163, '24.6 m s\u207b\u00b9', color=INK)
note(pg, 300, 152, 'vertical: 4.3 m s\u207b\u00b9 up (25 sin 10\u00b0)')
dash(pg, 310, 243, 445, 243)
note(pg, 312, 238, 'lands 1.99 m below ramp')
arrow(pg, 430, 243, 430, 276.6, LIGHT, 0.9, 5)
arrow(pg, 430, 276.6, 430, 243, LIGHT, 0.9, 5)
note(pg, 436, 263, '0.91 m')

# ---- p17 / Q15* (6): astronaut, structured explanation ----
p = 16
ink_line(p, Rb(p, 112.9, 0), [t_('While the motor is firing, the seat pushes the astronaut forwards, so he')])
ink_line(p, Rb(p, 112.9, 1), [t_('accelerates with the spacecraft \u2014 same acceleration, same velocity.')])
ink_line(p, Rb(p, 112.9, 2), [t_('By Newton\u2019s third law the astronaut pushes backwards on the seat,')])
ink_line(p, Rb(p, 112.9, 3), [t_('and this contact force compresses the back of his seat.')])
ink_line(p, Rb(p, 112.9, 4), [t_('As fuel is burnt the mass of the rocket decreases; with the driving')])
ink_line(p, Rb(p, 112.9, 5), [t_('force constant, a = F/m increases, so the acceleration gets larger.')])
ink_line(p, Rb(p, 112.9, 6), [t_('A larger acceleration needs a larger forward force from the seat, so')])
ink_line(p, Rb(p, 112.9, 7), [t_('the astronaut presses back harder and the seat compresses further.')])
ink_line(p, Rb(p, 112.9, 8), [t_('At shut-down the forward force disappears, so the seat no longer')])
ink_line(p, Rb(p, 112.9, 9), [t_('needs to push him: the compressed cushion springs back and projects')])
ink_line(p, Rb(p, 112.9, 10), [t_('him forwards; the safety strap then decelerates him and holds him.')])

# ---- p18-19 / Q16 (7): dragster moments ----
p = 17
ink_line(p, Rb(p, 420.2, 0), [t_('In equilibrium both the resultant force and the resultant moment are zero.')])
ink_line(p, Rb(p, 420.2, 1), [t_('Moments about the rear axle (R'), sub('2'), t_(' passes through it):')])
ink_line(p, Rb(p, 420.2, 2), [t_('R'), sub('1'), t_(' \u00d7 6.00 = 1.23 \u00d7 10'), sup('4'), t_(' \u00d7 1.80   \u2192   R'), sub('1'), t_(' = 2.214 \u00d7 10'), sup('4'), t_(' \u00f7 6.00')])
ink_line(p, Rb(p, 420.2, 3), [t_('R'), sub('1'), t_(' = 3690 N')])
ink_line(p, Rb(p, 420.2, 4), [t_('Moments about the front axle:  R'), sub('2'), t_(' \u00d7 6.00 = 1.23 \u00d7 10'), sup('4'), t_(' \u00d7 4.20')])
ink_line(p, Rb(p, 420.2, 5), [t_('R'), sub('2'), t_(' = 5.166 \u00d7 10'), sup('4'), t_(' \u00f7 6.00 = 8610 N')])
ink_line(p, Rb(p, 420.2, 6), [t_('Check: R'), sub('1'), t_(' + R'), sub('2'), t_(' = 12.3 kN = W, as required.')])
tail_value(p, T_(p, 0), [t_('3.7 kN')])
tail_value(p, T_(p, 1), [t_('8.6 kN')])
# diagram ink: reaction values on the printed arrows
pg = doc[p]
note(pg, 95, 196, '3.7 kN', color=INK)
note(pg, 398, 150, '8.6 kN', color=INK)
p = 18
ink_line(p, Rb(p, 150.8, 0), [t_('m = W \u00f7 g = 1.23 \u00d7 10'), sup('4'), t_(' \u00f7 9.81 = 1.25 \u00d7 10'), sup('3'), t_(' kg')])
ink_line(p, Rb(p, 150.8, 1), [t_('a = 5.50g = 5.50 \u00d7 9.81 = 53.96 m s'), sup('\u22122'), t_(',  so \u03a3F = ma:')])
ink_line(p, Rb(p, 150.8, 2), [t_('\u03a3F = 1.25 \u00d7 10'), sup('3'), t_(' \u00d7 53.96 = 6.77 \u00d7 10'), sup('4'), t_(' N')])
tail_value(p, T_(p, 0), [t_('6.77 \u00d7 10'), sup('4'), t_(' N')])
ink_line(p, Rb(p, 353.7, 0), [t_('P = \u0394W/\u0394t = F\u0394s/\u0394t = Fv,  so  F = P \u00f7 v.')])
ink_line(p, Rb(p, 353.7, 1), [t_('P is constant, so as v increases the driving force must decrease.')])

# ---- p20-21 / Q17 (12): pulley + nylon rope ----
p = 19
ink_line(p, Rb(p, 495.6, 0), [t_('For the same load the stress F/A is the same, and strain = stress \u00f7 E')])
ink_line(p, Rb(p, 495.6, 1), [t_('is the same too \u2014 but extension \u0394x = strain \u00d7 L grows with length.')])
ink_line(p, Rb(p, 495.6, 2), [t_('Since k = F \u00f7 \u0394x, the greater \u0394x of a longer rope gives a smaller k.')])
ink_line(p, Rb(p, 644.6, 0), [t_('E = stress/strain = (F/A) \u00f7 (\u0394x/L) = FL/(A\u0394x);  with F = k\u0394x:')])
ink_line(p, Rb(p, 644.6, 1), [t_('k = EA \u00f7 L = 2.70 \u00d7 10'), sup('9'), t_(' \u00d7 3.00 \u00d7 10'), sup('\u22124'), t_(' \u00f7 6.00')])
ink_line(p, Rb(p, 644.6, 2), [t_('k = 1.35 \u00d7 10'), sup('5'), t_(' N m'), sup('\u22121'), t_(' \u2248 1.4 \u00d7 10'), sup('5'), t_(' N m'), sup('\u22121'), t_(', as stated.')])
# diagram ink: the two rope tensions on the moving pulley
pg = doc[p]
arrow(pg, 213.5, 205, 213.5, 175, INK, 1.3)
arrow(pg, 258, 205, 258, 175, INK, 1.3)
note(pg, 203, 192, 'F', color=INK)
note(pg, 261, 192, 'F', color=INK)
note(pg, 285, 255, 'two sections share the load: 2F = 5000 N \u2192 F = 2500 N')
p = 20
ink_line(p, Rb(p, 136.8, 0), [t_('Two sections of rope run to the moving pulley (marked F, F on p20),')])
ink_line(p, Rb(p, 136.8, 1), [t_('so each carries half the load:  F = 5000 \u00f7 2 = 2500 N.')])
ink_line(p, Rb(p, 136.8, 2), [t_('\u0394x = F \u00f7 k = 2500 \u00f7 1.35 \u00d7 10'), sup('5'), t_('   (k from (b)(i))')])
ink_line(p, Rb(p, 136.8, 3), [t_('\u0394x = 1.85 \u00d7 10'), sup('\u22122'), t_(' m')])
tail_value(p, T_(p, 0), [t_('1.85 \u00d7 10'), sup('\u22122'), t_(' m')])
ink_line(p, Rb(p, 376.0, 0), [t_('\u0394E'), sub('el'), t_(' = '), HALF, t_('F\u0394x = '), HALF, t_(' \u00d7 2500 \u00d7 1.85 \u00d7 10'), sup('\u22122')])
ink_line(p, Rb(p, 376.0, 1), [t_('\u0394E'), sub('el'), t_(' = 23.1 J')])
tail_value(p, T_(p, 1), [t_('23 J')])
ink_line(p, Rb(p, 572.9, 0), [t_('Useful work lifting the load: W = F\u0394s = 5000 \u00d7 1.50 = 7500 J.')])
ink_line(p, Rb(p, 572.9, 1), [t_('Stretching wastes 23.1 J \u2014 only 23.1 \u00f7 7500 \u2248 0.3% of the useful')])
ink_line(p, Rb(p, 572.9, 2), [t_('work, so the stretching has no significant effect on the efficiency.')])

# ---- p22-24 / Q18 (15): viscosity / Stokes ----
p = 21
ink_line(p, Rb(p, 507.3, 0), [t_('The constant, maximum velocity the sphere reaches as it falls, when')])
ink_line(p, Rb(p, 507.3, 1), [t_('the resultant force is zero: drag + upthrust balance the weight.')])
p = 22
ink_line(p, Rb(p, 174.8, 0), [t_('At terminal velocity the drag balances weight minus upthrust: D = W \u2212 U.')])
ink_line(p, Rb(p, 174.8, 1), [t_('r = 0.035 \u00f7 2 = 0.0175 m;   V = '), fr([t_('4\u03c0r'), sup('3')], [t_('3')]), t_(' = 2.24 \u00d7 10'), sup('\u22125'), t_(' m'), sup('3')])
ink_line(p, Rb(p, 174.8, 2), [t_('W = \u03c1'), sub('g'), t_('Vg = 2.52 \u00d7 10'), sup('3'), t_(' \u00d7 2.24 \u00d7 10'), sup('\u22125'), t_(' \u00d7 9.81 = 0.554 N')])
ink_line(p, Rb(p, 174.8, 3), [t_('U = \u03c1'), sub('s'), t_('Vg = 1.43 \u00d7 10'), sup('3'), t_(' \u00d7 2.24 \u00d7 10'), sup('\u22125'), t_(' \u00d7 9.81 = 0.314 N')])
ink_line(p, Rb(p, 174.8, 4), [t_('D = 0.554 \u2212 0.314 = 0.240 N \u2248 0.2 N, as stated.')])
ink_line(p, Rb(p, 575.3, 0), [t_('The points lie close to one straight line through the origin (see graph),')])
ink_line(p, Rb(p, 575.3, 1), [t_('so v \u221d d'), sup('2'), t_(' \u2014 the prediction of Stokes\u2019 law.')])
ink_line(p, Rb(p, 575.3, 2), [t_('Stokes\u2019 law applies only to laminar flow, so the flow was laminar.')])
p = 23
ink_line(p, Rb(p, 112.9, 0), [t_('Gradient from a large triangle on the drawn line (marked on the graph):')])
ink_line(p, Rb(p, 112.9, 1), [t_('k = \u0394v \u00f7 \u0394d'), sup('2'), t_(' = (6.0 \u2212 1.2) \u00d7 10'), sup('\u22123'), t_(' \u00f7 (10.0 \u2212 2.0) \u00d7 10'), sup('\u22124')])
ink_line(p, Rb(p, 112.9, 2), [t_('k = 4.8 \u00d7 10'), sup('\u22123'), t_(' \u00f7 8.0 \u00d7 10'), sup('\u22124'), t_(' = 6.0 m'), sup('\u22121'), t_(' s'), sup('\u22121')])
light_line(p, Rb(p, 112.9, 3), '5.8\u20136.2 m\u207b\u00b9 s\u207b\u00b9 accepted.')
tail_value(p, T_(p, 0), [t_('6.0 m'), sup('\u22121'), t_(' s'), sup('\u22121')])
ink_line(p, Rb(p, 511.6, 0), [t_('k = (\u03c1'), sub('g'), t_(' \u2212 \u03c1'), sub('s'), t_(')g \u00f7 18\u03b7   \u2192   \u03b7 = (\u03c1'), sub('g'), t_(' \u2212 \u03c1'), sub('s'), t_(')g \u00f7 18k   (k from (c)(ii))')])
ink_line(p, Rb(p, 511.6, 1), [t_('\u03b7 = (2.52 \u2212 1.43) \u00d7 10'), sup('3'), t_(' \u00d7 9.81 \u00f7 (18 \u00d7 6.0)')])
ink_line(p, Rb(p, 511.6, 2), [t_('\u03b7 = 99 Pa s')])
light_line(p, Rb(p, 511.6, 3), '\u2248 96\u2013103 Pa s for k in the accepted range (e.c.f. from (c)(ii)).')
tail_value(p, T_(p, 1), [t_('99 Pa s')])
# graph ink: large gradient triangle on the printed best-fit line
pg = doc[21]
dash(pg, 180.4, 361.4, 407.2, 361.4)
dash(pg, 407.2, 361.4, 407.2, 225.3)
note(pg, 300, 389, '(large triangle)')

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:', CHECKS if CHECKS else 'none - all lines fit')
