"""
WPH12/01 January 2021 (cover P65799A, 28 pp) - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed
answer grid (same quality standard as June 2020 / Oct 2023 / Jan 2023).
  * every credited statement is taken from the official MS (WPH12_01_msc_20210304)
  * workings keep the MS example lines and add only the crucial intermediate
    steps the MS skips (e.g. V_LDR = 1.50 - 1.19 = 0.31 V in 13(a))
  * answers are written as natural candidate prose; mark-scheme shorthand
    ('Label: ...' colon constructions) is never used
  * light-blue lines = MS alternatives / examiner notes
  * Q19(a): the missing circuit components are drawn in ink (MS: supply,
    ammeter, variable resistor in series; voltmeter in parallel across the
    wire). No other mark depends on drawing.
Space policy: answers are never shortened; every part fits its printed space.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph12-2021-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph12-2021-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue - student working
LIGHT = (0.439, 0.510, 0.741)    # #7082bd lighter marker blue - alternatives / notes

doc = fitz.open(SRC)
assert len(doc) == 28, len(doc)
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
        CHECKS.append((pno + 1, round(x + W(segs, size), 1), ''.join(s for k, s in segs if k == 't')[:50]))
    draw_seg(page, x, row_y - 2.2, segs, size, INK)

def light_line(pno, row_y, text, x=47, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1), text[:50]))
    doc[pno].insert_text((x, row_y - 1.8), text, fontsize=size, fontname='wkR', fontfile=REG, color=LIGHT)

def mcq_reason(page, y0, lines, x=414, size=9.5):
    for i, ln in enumerate(lines):
        if x + F.text_length(ln, size) > 551:
            CHECKS.append((page.number + 1, round(x + F.text_length(ln, size), 1), ln[:50]))
        page.insert_text((x, y0 + 1 + i * 12.6), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def mcq_reason_below(page, y, text, x=47, size=9.5):
    if x + F.text_length(text, size) > 551:
        CHECKS.append((page.number + 1, round(x + F.text_length(text, size), 1), text[:50]))
    page.insert_text((x, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def cross(page, bx, by):
    c = (bx + 4.4, by + 4.4); a = 3.0
    page.draw_line((c[0] - a, c[1] - a), (c[0] + a, c[1] + a), color=INK, width=1.25)
    page.draw_line((c[0] - a, c[1] + a), (c[0] + a, c[1] - a), color=INK, width=1.25)

def tail_value(pno, tail_y0, segs, size=11.5):
    """Write the final answer just after the printed 'label = ' span."""
    page = doc[pno]
    x = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                tx = s['text']
                if '=' in tx and tail_y0 - 6 < s['origin'][1] < tail_y0 + 6 and s['bbox'][0] > 250:
                    if x is None or s['bbox'][2] > x:
                        x = s['bbox'][2]
    if x is None:
        x = 442
    draw_seg(page, x + 5, tail_y0 - 1.5, segs, size, INK)

def t_(s): return ('t', s)
def sup(s): return ('sup', s)
def sub(s): return ('sub', s)

# ---------- dynamic row extraction ----------
def rows_of(pno):
    rows = []
    for b in doc[pno].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if len(t) >= 8 and t.count('.') / len(t) > 0.8:
                    rows.append(s['origin'][1])
    return sorted(rows)

ROWS = {}
for p in range(len(doc)):
    r = rows_of(p)
    if r: ROWS[p] = r

def Rb(pno, y0, i=0):
    ys = [y for y in ROWS.get(pno, []) if y >= y0 - 1.5]
    return ys[i]

def seg_parse(txt):
    """Minimal markup: ^{...} superscript, _{...} subscript."""
    segs, buf, i = [], '', 0
    while i < len(txt):
        if txt[i] == '^' and i + 1 < len(txt) and txt[i + 1] == '{':
            if buf: segs.append(t_(buf)); buf = ''
            j = txt.index('}', i)
            segs.append(sup(txt[i + 2:j])); i = j + 1
        elif txt[i] == '_' and i + 1 < len(txt) and txt[i + 1] == '{':
            if buf: segs.append(t_(buf)); buf = ''
            j = txt.index('}', i)
            segs.append(sub(txt[i + 2:j])); i = j + 1
        else:
            buf += txt[i]; i += 1
    if buf: segs.append(t_(buf))
    return segs

def line(pno, y0, i, txt, **kw):
    """Plain-text ink line (no markup) - thin wrapper for readability."""
    segs = seg_parse(txt)
    ink_line(pno, Rb(pno, y0, i), segs, **kw)

# =====================================================================
# SECTION A - crosses + side reasons (MS wording, MS pages 6-7)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, MS reason lines)
    (1, 60.6, [230.5, 254.5, 278.5, 302.5], 1,
     ['B is the correct answer as', 'the base units for power', 'are kg m\u00b2 s\u207b\u00b3.']),
    (1, 60.6, [554.5, 590.5, 626.5, 662.5], 2,
     ['C is the correct answer as', 'inverting (1/Y + 1/Z) gives', 'YZ / (Y + Z).']),
    (2, 65.3, [110.5, 134.5, 158.5, 182.5], 3, None),   # Q3: reason below options
    (2, 65.3, [290.5, 314.5, 338.5, 362.5], 2,
     ['C is the correct answer as', 'the photoelectric effect needs', 'the photon model of light.']),
    (3, 60.6, [338.5, 362.5, 386.5, 410.5], 3, None),   # Q5: reason below options
    (3, 60.6, [530.5, 578.5, 626.5, 674.5], 2,
     ['C is the correct answer as', '\u03b5 = I(R + r).']),
    (4, 65.3, [266.5, 290.5, 314.5, 338.5], 1,
     ['B is the correct answer as', 'the period is 0.4 s and', 'f = 1 \u00f7 T = 2.5 Hz.']),
    (4, 65.1, [494.5, 518.5, 542.5, 566.5], 3,
     ['D is the correct answer as', '45\u00b0 is beyond the critical', 'angle of 42\u00b0, so total',
      'internal reflection occurs.']),
    (5, 60.6, [182.5, 206.5, 230.5, 254.5], 1, None),   # Q9: reason below options
    (5, 60.6, [374.5, 410.5, 446.5, 482.5], 0,
     ['A is the correct answer as', 'current = total charge \u00f7 time.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# Q3 (D) - options run to x=502: single reason line in the gap below option D
mcq_reason_below(doc[2], 207.5,
                 'D is the correct answer as the shorter the pulse, the shorter the time over '
                 'which reflections are received.')
# Q5 (D) - options run to x=447: single reason line in the gap below option D
mcq_reason_below(doc[3], 435.5,
                 'D is the correct answer as V = \u2212rI + \u03b5 in y = mx + c form, so the '
                 'intercept is the e.m.f. \u03b5.')
# Q9 (B) - options run to x=483: single reason line in the gap below option D
mcq_reason_below(doc[5], 277.5,
                 'B is the correct answer as the momentum of a photon is h \u00f7 \u03bb.')

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11 (2): drift velocity ----
p = 6
line(p, 216.8, 0, 'A = \u03c0r^{2} = \u03c0 \u00d7 (0.40 \u00d7 10^{\u22123})^{2} = 5.03 \u00d7 10^{\u22127} m^{2}')
line(p, 216.8, 1, 'I = nqvA, so v = I \u00f7 (nqA) = 5.1 \u00f7 (8.5 \u00d7 10^{28} \u00d7 1.6 \u00d7 10^{\u221219} \u00d7 5.03 \u00d7 10^{\u22127})')
line(p, 216.8, 2, 'v = 7.5 \u00d7 10^{\u22124} m s^{\u22121}')
tail_value(p, 385.8, [t_('7.5 \u00d7 10'), sup('\u22124'), t_(' m s'), sup('\u22121')])

# ---- p8 / Q12 (4): superposition at A and B ----
p = 7
line(p, 520.3, 0, 'At A the two waves arrive in phase (path difference \u03bb), so the superposition', x=100)
line(p, 520.3, 1, 'is constructive and the crests from S_{1} and S_{2} reinforce.')
line(p, 633.0, 0, 'At B the waves arrive in antiphase (path difference 3\u03bb \u00f7 2), so the superposition', x=100)
line(p, 633.0, 1, 'is destructive and the waves cancel.')
light_line(p, Rb(p, 689.4, 0),
           'A phase difference of 360\u00b0 or 180\u00b0 is also credited, as are path differences '
           'of n\u03bb and (n + \u00bd)\u03bb.')

# ---- p9 / Q13(a) (2): resistance of the LDR ----
p = 8
line(p, 390.9, 0, 'Same current through the 5.00 k\u03a9 and LDR, so I = V \u00f7 R = 1.19 \u00f7 5000 = 2.38 \u00d7 10^{\u22124} A')
line(p, 390.9, 1, 'p.d. across the LDR = 1.50 \u2212 1.19 = 0.31 V')
line(p, 390.9, 2, 'R of LDR = V \u00f7 I = 0.31 \u00f7 2.38 \u00d7 10^{\u22124} = 1300 \u03a9')
tail_value(p, 503.6, [t_('1300 \u03a9')])

# ---- p9 / Q13(b) (2): why the resistance cannot be found ----
line(p, 635.7, 0, 'With the lights on, R of the LDR (\u2248 9 \u03a9) is tiny next to the 5.00 k\u03a9, so the fixed')
line(p, 635.7, 1, 'resistor takes almost all of the 1.50 V, so V = 1.50 \u00d7 5000 \u00f7 (5000 + 9) = 1.497 V')
line(p, 635.7, 2, 'That is within the 0.01 V resolution of the full 1.50 V, so the p.d. left across')
line(p, 635.7, 3, 'the LDR (\u2248 0.003 V) cannot be resolved, and R of the LDR cannot be found.')

# ---- p10 / Q14 (4): electron vs photon ----
p = 9
line(p, 434.9, 0, 'For the electron to move from \u221213.6 eV to \u22121.5 eV it needs exactly 12.1 eV.')
line(p, 434.9, 1, 'The 12.3 eV electron can give 12.1 eV to the atom and keep the remaining')
line(p, 434.9, 2, '0.2 eV as kinetic energy, so the transition happens.')
line(p, 434.9, 3, 'A photon transfers all of its energy to a single electron, so a photon can only')
line(p, 434.9, 4, 'excite the atom if its energy exactly matches the gap between two levels.')
line(p, 434.9, 5, '12.3 eV is not exactly 12.1 eV (and \u221213.6 + 12.3 = \u22121.3 eV is not a level of the')
line(p, 434.9, 6, 'atom), so the photon cannot excite the electron and it stays at \u221213.6 eV.')

# ---- p12 / Q15(a) (2): what refraction is ----
p = 11
line(p, 542.0, 0, 'Refraction is the change of direction of a ray of light when it passes from one')
line(p, 542.0, 1, 'medium to another, caused by the change in the speed of the light (change of')
line(p, 542.0, 2, 'medium / optical density / refractive index).')

# ---- p13 / Q15(b) (3): refractive index of the water ----
p = 12
line(p, 528.8, 0, 'From the printed legs, tan \u03b8 = opposite \u00f7 adjacent, so')
line(p, 528.8, 1, 'i = tan^{\u22121}(1.8 \u00f7 3.0) = 31\u00b0 (water)   and   r = tan^{\u22121}(3.7 \u00f7 4.0) = 43\u00b0 (air)')
line(p, 528.8, 2, 'n_{1} sin \u03b8_{1} = n_{2} sin \u03b8_{2}, with n_{2} = 1.00 for air,')
line(p, 528.8, 3, 'n_{1} \u00d7 sin 31\u00b0 = 1.00 \u00d7 sin 43\u00b0')
line(p, 528.8, 4, 'n_{1} = sin 43\u00b0 \u00f7 sin 31\u00b0 = 0.731 \u00f7 0.515 = 1.32')
light_line(p, Rb(p, 669.7, 0),
           'The working must be shown because r measured with a protractor is close to '
           '43\u00b0 (MS note).')
tail_value(p, 697.9, [t_('1.3')])

# ---- p14 / Q16* (6): filament bulb vs thermistor ----
p = 13
line(p, 356.0, 0, 'For the filament bulb, as the p.d. increases the current increases less than in')
line(p, 356.0, 1, 'proportion, so the resistance increases.')
line(p, 356.0, 2, 'The larger current heats the filament and the increased temperature makes the')
line(p, 356.0, 3, 'metal ions/atoms of the lattice vibrate with greater amplitude.')
line(p, 356.0, 4, 'The conduction electrons then collide with the ions at a greater rate, which')
line(p, 356.0, 5, 'opposes their drift, so the resistance rises.')
line(p, 356.0, 6, 'For the thermistor, as the p.d. increases the current increases at a greater')
line(p, 356.0, 7, 'rate, so the resistance decreases.')
line(p, 356.0, 8, 'Heating the thermistor (a semiconductor) releases an increased number of')
line(p, 356.0, 9, 'conduction electrons (charge carriers).')
line(p, 356.0, 10, 'With more carriers, I = nAqv gives a larger current for the same p.d., so the')
line(p, 356.0, 11, 'resistance falls.')
light_line(p, Rb(p, 694.1, 0),
           'Both components are treated in turn, with the electron')
light_line(p, Rb(p, 710.0, 0),
           'movement (collisions vs carrier number) linked to R in each case.')

# ---- p15 / Q17(a) (5): maximum photoelectron speed ----
p = 14
line(p, 143.7, 0, 'v = f\u03bb, so f = c \u00f7 \u03bb = 3.00 \u00d7 10^{8} \u00f7 (20.0 \u00d7 10^{\u22129}) = 1.50 \u00d7 10^{16} Hz')
line(p, 143.7, 1, 'E = hf = 6.63 \u00d7 10^{\u221234} \u00d7 1.50 \u00d7 10^{16} = 9.95 \u00d7 10^{\u221218} J')
line(p, 143.7, 2, '\u03a6 = 3.68 eV \u00d7 1.60 \u00d7 10^{\u221219} = 5.89 \u00d7 10^{\u221219} J')
line(p, 143.7, 3, 'hf = \u03a6 + \u00bdmv^{2}_{max}, so \u00bdmv^{2}_{max} = 9.95 \u00d7 10^{\u221218} \u2212 5.89 \u00d7 10^{\u221219} = 9.36 \u00d7 10^{\u221218} J')
line(p, 143.7, 4, 'v^{2}_{max} = 2 \u00d7 9.36 \u00d7 10^{\u221218} \u00f7 9.11 \u00d7 10^{\u221231} = 2.05 \u00d7 10^{13}')
line(p, 143.7, 5, 'v_{max} = 4.53 \u00d7 10^{6} m s^{\u22121}')
tail_value(p, 425.4, [t_('4.5 \u00d7 10'), sup('6'), t_(' m s'), sup('\u22121')])

# ---- p15 / Q17(b) (4): wavelength + intensity increased ----
line(p, 522.4, 0, 'More intense light has more photons per second, so more electrons are released')
line(p, 522.4, 1, 'per second, but each electron still absorbs one photon of the same energy, so')
line(p, 522.4, 2, 'the maximum speed (kinetic energy) does not increase.')
line(p, 522.4, 3, 'A longer wavelength means lower photon energy (E = hf = hc \u00f7 \u03bb).')
line(p, 522.4, 4, 'From hf = \u03a6 + \u00bdmv^{2}_{max}, a smaller photon energy gives a smaller v^{2}_{max}, so the')
line(p, 522.4, 5, 'maximum speed of the electrons decreases.')
line(p, 522.4, 6, 'Overall the student is incorrect, since only the number of electrons increases.')

# ---- p16 / Q18(a) (2): demonstrating plane polarisation ----
p = 15
line(p, 150.8, 0, 'Shine the laser light through one polarising filter onto a screen.')
line(p, 150.8, 1, 'Rotate the filter about the beam axis and the transmitted light changes intensity')
line(p, 150.8, 2, '(going dark at one position). This shows the light is plane polarised.')

# ---- p16 / Q18(b)(i) (1): what d represents ----
line(p, 604.5, 0,
     'd is the distance between the centres of adjacent slits on the grating (the grating spacing).')

# ---- p17 / Q18(b)(ii) (3): lines per millimetre ----
p = 16
line(p, 198.8, 0, 'tan \u03b8 = 1.61 \u00f7 2.74 = 0.588   so   \u03b8 = 30.4\u00b0')
line(p, 198.8, 1, 'n\u03bb = d sin \u03b8, with n = 1 for the first order,')
line(p, 198.8, 2, 'd = 1 \u00d7 532 \u00d7 10^{\u22129} \u00f7 sin 30.4\u00b0 = 1.05 \u00d7 10^{\u22126} m')
line(p, 198.8, 3, 'lines per metre = 1 \u00f7 1.05 \u00d7 10^{\u22126} = 9.52 \u00d7 10^{5} m^{\u22121}')
line(p, 198.8, 4, 'lines per millimetre = 9.52 \u00d7 10^{5} \u00f7 1000 = 952 \u2248 950')
tail_value(p, 367.8, [t_('950')])

# ---- p17 / Q18(b)(iii) (3): improving the value ----
line(p, 486.0, 0, 'Measure the distance from the first-order maximum on one side of the central')
line(p, 486.0, 1, 'maximum to the first-order maximum on the other side, and halve it for x.')
line(p, 486.0, 2, 'Increase the distance from the grating to the screen, which makes the maxima')
line(p, 486.0, 3, 'wider apart (larger x, larger \u03b8).')
line(p, 486.0, 4, 'Either change reduces the percentage uncertainty in x and \u03b8, improving the')
line(p, 486.0, 5, 'value of the number of lines per millimetre.')

# ---- p19 / Q19(b)(i) (4): resistivity of nichrome ----
p = 18
line(p, 137.4, 0, 'The graph is a straight line through the origin, so V \u221d l.')
line(p, 137.4, 1, 'Gradient (using more than half of the graph) = 4.15 V \u00f7 1.00 m = 4.15 V m^{\u22121}')
line(p, 137.4, 2, 'R = V \u00f7 I and R = \u03c1l \u00f7 A, so V = \u03c1Il \u00f7 A and the gradient V \u00f7 l = \u03c1I \u00f7 A')
line(p, 137.4, 3, '\u03c1 = gradient \u00d7 A \u00f7 I = 4.15 V m^{\u22121} \u00d7 5.31 \u00d7 10^{\u22128} m^{2} \u00f7 0.200 A')
line(p, 137.4, 4, '\u03c1 = 1.10 \u00d7 10^{\u22126} \u03a9 m')
light_line(p, Rb(p, 306.4, 0),
           'The gradient must use more than half of the plotted graph (range 4.1 to 4.2 V m\u207b\u00b9).')
tail_value(p, 362.7, [t_('1.1 \u00d7 10'), sup('\u22126'), t_(' \u03a9 m')])

# ---- p19 / Q19(b)(ii) (3): power at 0.75 m ----
line(p, 442.9, 0, 'At l = 0.75 m the graph gives V = 3.1 V')
line(p, 442.9, 1, 'P = VI = 3.1 V \u00d7 0.200 A = 0.62 W')
light_line(p, Rb(p, 499.2, 0), 'Or R = V \u00f7 I = 15.5 \u03a9, then P = I^{2}R = 0.62 W.')
tail_value(p, 583.8, [t_('0.62 W')])

# ---- p20 / Q20(a) (3): is the radiation dangerous? ----
p = 19
line(p, 226.8, 0, 'Treating the meter as a point source radiating uniformly in all directions,')
line(p, 226.8, 1, 'A = 4\u03c0r^{2} = 4\u03c0 \u00d7 (0.25 m)^{2} = 0.79 m^{2}')
line(p, 226.8, 2, 'I = P \u00f7 A = 1.00 W \u00f7 0.79 m^{2} = 1.27 W m^{\u22122}')
line(p, 226.8, 3, '1.3 W m^{\u22122} is less than 4.5 W m^{\u22122}, so the radiation is not dangerous at 25 cm.')
light_line(p, Rb(p, 339.5, 0),
           'Alternatively, A = P \u00f7 I = 0.22 m\u00b2 at the danger limit, i.e. r = 0.13 m < '
           '0.25 m.')

# ---- p20 / Q20(b) (3): energy per photon ----
line(p, 495.8, 0, 'E = hf = 6.63 \u00d7 10^{\u221234} \u00d7 902 \u00d7 10^{6} = 5.98 \u00d7 10^{\u221225} J')
line(p, 495.8, 1, 'Converting to eV, E = 5.98 \u00d7 10^{\u221225} \u00f7 1.60 \u00d7 10^{\u221219} = 3.74 \u00d7 10^{\u22126} eV')
light_line(p, Rb(p, 552.1, 0), 'Use of E = hf (MP1) and the conversion from J to eV (MP2).')
tail_value(p, 693.0, [t_('3.7 \u00d7 10'), sup('\u22126')])

# ---- p21 / Q20(c) (3): kettle vs daily usage ----
p = 20
line(p, 328.2, 0, 'Energy used by the kettle is E = Pt = 1200 W \u00d7 125 s = 150 000 J')
line(p, 328.2, 1, 'Daily electricity used is 6.85 kW h = 6.85 \u00d7 1000 \u00d7 3600 J = 2.47 \u00d7 10^{7} J')
line(p, 328.2, 2, 'Percentage = 150 000 \u00f7 2.47 \u00d7 10^{7} \u00d7 100 = 0.61%')
line(p, 328.2, 3, '0.61% is less than 1%, so the student is correct.')
light_line(p, Rb(p, 440.9, 0), '(The kettle uses 0.042 kW h of the 6.85 kW h total.)')

# ---- p22 / Q21(a)(i) (3): frequency of the recorder note ----
p = 21
line(p, 434.7, 0, 'Antinodes at both ends mean the air column is half a wavelength,')
line(p, 434.7, 1, '\u03bb = 2 \u00d7 length = 2 \u00d7 0.236 m = 0.472 m')
line(p, 434.7, 2, 'v = f\u03bb, so f = v \u00f7 \u03bb = 330 \u00f7 0.472 = 699 Hz')
tail_value(p, 603.7, [t_('700 Hz')])

# ---- p23 / Q21(a)(ii) (3): adjusting the recorder ----
p = 22
line(p, 270.4, 0, 'The warmer air gives a greater speed of sound v. From f = v \u00f7 \u03bb, keeping the')
line(p, 270.4, 1, 'same frequency now needs a longer wavelength.')
line(p, 270.4, 2, 'The column is half a wavelength (\u03bb = 2L), so the recorder must be made longer,')
line(p, 270.4, 3, 'so the musician slides the sections further apart (loosens the joints).')
light_line(p, Rb(p, 411.3, 0),
           '(A shorter column would shorten \u03bb and give a higher frequency, which is not credited.)')

# ---- p24 / Q21(b) (3): percentage increase in tension ----
p = 23
line(p, 188.8, 0, 'v = f\u03bb and v = \u221a(T \u00f7 \u03bc), so f\u03bb = \u221a(T \u00f7 \u03bc) and T = \u03bc\u03bb^{2}f^{2} = k f^{2}')
line(p, 188.8, 1, 'T_{2} \u00f7 T_{1} = (f_{2} \u00f7 f_{1})^{2} = (440 \u00f7 432)^{2} = 1.037')
line(p, 188.8, 2, 'Percentage increase = (1.037 \u2212 1) \u00d7 100 = 3.7%')
light_line(p, Rb(p, 273.3, 0), 'Or directly from (440^{2} \u2212 432^{2}) \u00f7 432^{2} \u00d7 100 = 3.7%.')
tail_value(p, 357.9, [t_('3.7%')])

# =====================================================================
# Q19(a) - complete the circuit (MS: supply, ammeter, variable resistor
# in series with the nichrome wire; voltmeter in parallel across it)
# =====================================================================
p = 17
page = doc[p]
LX, RX, WY = 254.75, 344.75, 241.65      # printed terminal dots and wire
sh = page.new_shape()
LW = 1.1
# left vertical from the dot down to the main loop level
sh.draw_line((LX, WY + 3.2), (LX, 352))
# voltmeter branch (shallow, directly under the printed wire + label)
sh.draw_line((LX, 290), (290.75, 290))
sh.draw_line((308.75, 290), (RX, 290))
sh.draw_line((RX, WY + 3.2), (RX, 290))
# main loop bottom run with the three series components
sh.draw_line((LX, 352), (278, 352))                 # to the cell
sh.draw_line((295, 352), (330.5, 352))              # cell to ammeter
sh.draw_line((349.5, 352), (375, 352))              # ammeter to variable resistor
sh.draw_line((415, 352), (420, 352))                # variable resistor to corner
sh.draw_line((420, 352), (420, WY + 3.2))           # up to the printed wire level
sh.draw_line((420, WY), (347.6, WY))                # back to the right terminal dot
sh.finish(color=INK, width=LW)
sh.commit()
# cell (power supply): long thin plate + short thick plate
sh = page.new_shape()
sh.draw_line((284, 338), (284, 366))
sh.finish(color=INK, width=1.1)
sh.commit()
sh = page.new_shape()
sh.draw_line((291, 345), (291, 359))
sh.finish(color=INK, width=3.0)
sh.commit()
# ammeter: circle with A
sh = page.new_shape()
sh.draw_oval(fitz.Rect(330.5, 342.5, 349.5, 361.5))
sh.finish(color=INK, width=LW)
sh.commit()
page.insert_text((340 - F.text_length('A', 10) / 2, 355.4), 'A',
                 fontsize=10, fontname='wkM', fontfile=MED, color=INK)
# variable resistor: rectangle with a diagonal arrow through it
sh = page.new_shape()
sh.draw_rect(fitz.Rect(375, 345, 415, 359))
sh.finish(color=INK, width=LW)
sh.commit()
sh = page.new_shape()
sh.draw_line((379, 368), (411, 336))
sh.draw_line((411, 336), (404.5, 338.5))
sh.draw_line((411, 336), (408.5, 342.5))
sh.finish(color=INK, width=1.0)
sh.commit()
# voltmeter: circle with V
sh = page.new_shape()
sh.draw_oval(fitz.Rect(290.75, 281, 308.75, 299))
sh.finish(color=INK, width=LW)
sh.commit()
page.insert_text((299.75 - F.text_length('V', 10) / 2, 293.4), 'V',
                 fontsize=10, fontname='wkM', fontfile=MED, color=INK)

# ---------- save ----------
doc.subset_fonts()
doc.save(OUT, garbage=3, deflate=True)
print('saved', OUT)
print('overflow checks:')
for c in CHECKS:
    print('   page', c[0], 'x-end', c[1], c[2] if len(c) > 2 else '')
if not CHECKS:
    print('   none - all lines fit')
import os
print('size', os.path.getsize(OUT))
