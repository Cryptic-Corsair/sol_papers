"""
WPH12/01 June 2020 (cover Friday 15 May 2020, P62593A) - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed
answer grid (same quality standard as Oct 2023 / Jan 2023 / June 2015).
  * every credited statement is taken from the official MS (WPH12_01_2010_MS)
  * workings keep the MS example lines and add only the crucial intermediate
    steps the MS skips (rearrangements, where a 'given' value comes from)
  * light-blue lines = MS alternatives / examiner notes
  * no diagram ink: no mark in this paper depends on drawing
Space policy: answers are never shortened; every part fits its printed space.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph12-2020-june-qp.pdf'
OUT = '/home/z/my-project/download/wph12-2020-june-solved.pdf'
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

def mcq_reason_below(page, y0, lines, x=170, size=9.5):
    """Reason lines below the option block (for full-width option questions)."""
    for i, ln in enumerate(lines):
        if x + F.text_length(ln, size) > 545:
            CHECKS.append((page.number + 1, round(x + F.text_length(ln, size), 1), ln[:50]))
        page.insert_text((x, y0 + i * 11.0), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)


def cross(page, bx, by):
    c = (bx + 3.4, by + 3.4); a = 3.05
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
def rt(s): return ('root', s)
def fr(num, den): return ('frac', (num, den))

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

def line(pno, y0, i, txt, **kw):
    """Plain-text ink line (no markup) - thin wrapper for readability."""
    segs = seg_parse(txt)
    ink_line(pno, Rb(pno, y0, i), segs, **kw)

def seg_parse(txt):
    """Minimal markup: ^{...} superscript, _{...} subscript, √(...) root."""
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
        elif txt[i:i + 2] == '\u221a(':
            if buf: segs.append(t_(buf)); buf = ''
            j = txt.index(')', i)
            segs.append(rt(txt[i + 2:j])); i = j + 1
        else:
            buf += txt[i]; i += 1
    if buf: segs.append(t_(buf))
    return segs

# =====================================================================
# SECTION A - crosses + side reasons (MS wording, MS pages 4-5)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, MS reason lines)
    (1, 60.5, [254.4, 278.4, 302.4, 326.4], 2,
     ['C is the correct answer.',
      'speed = \u03bb \u00d7 f: \u03bb comes from',
      'distance graph, f from time.']),
    (1, 60.5, [446.4, 470.4, 494.4, 518.4], 2,
     ['C is the correct answer.',
      'phase difference =',
      '(3 \u00f7 8) \u00d7 360\u00b0 = 135\u00b0.']),
    (2, 64.9, [350.5, 398.5, 446.5, 494.5], 3,
     ['D is the correct answer.',
      'n\u03bb = d sin\u03b8, d = 1/300 mm,',
      '\u03b8 = tan\u207b\u00b9(0.40/2.00).']),
    (2, 64.9, [590.5, 614.5, 638.5, 662.5], 1,
     ['B is the correct answer.',
      'power is a derived',
      'quantity; current is base.']),
    (3, 60.5, [122.4, 146.4, 170.4, 194.4], 0, None),   # Q5: reason placed below options
    (3, 60.5, [446.4, 470.4, 494.4, 518.4], 3,
     ['D is the correct answer.',
      'this I-V graph is for a',
      'thermistor.']),
    (4, 64.9, [134.4, 170.4, 206.4, 242.4], 0,
     ['A is the correct answer.',
      '\u03c1 = (V/I) \u00d7 x\u00b2 \u00f7 x',
      '   = Vx \u00f7 I.']),
    (4, 64.9, [326.4, 350.5, 374.5, 398.5], 3,
     ['D is the correct answer.',
      'only transverse waves',
      'can be polarised.']),
    (5, 60.5, [122.4, 146.4, 170.4, 194.4], 1,
     ['B is the correct answer.',
      'v \u221d 1/A when I, n, q',
      'are the same.']),
    (5, 60.5, [554.4, 578.4, 602.4, 626.4], 3, None),   # Q10: reason placed below options
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# Q5 - full-width options: single-line reason in the gap below option D
mcq_reason_below(doc[3], 216.0,
                 ['A is the correct answer: the air in the lungs reflects most of the ultrasound.'])
# Q10 - full-width options: single-line reason in the gap below option D
mcq_reason_below(doc[5], 647.0,
                 ['D is the correct answer: the p.d.s across LDR and resistor sum to 12.0 V.'])

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p8 / Q11(a) (2): angle of refraction, water -> glass ----
p = 7
line(p, 437.8, 0, 'n_{1} sin \u03b8_{1} = n_{2} sin \u03b8_{2} with 1.33 and 1.52:   1.33 \u00d7 sin 43.0\u00b0 = 1.52 \u00d7 sin r')
line(p, 437.8, 1, 'sin r = 1.33 \u00d7 sin 43.0\u00b0 \u00f7 1.52 = 0.597')
line(p, 437.8, 2, 'r = sin\u207b\u00b9 0.597 = 36.6\u00b0')
light_line(p, Rb(p, 437.8, 3), 'Use of n\u2081sin\u03b8\u2081 = n\u2082sin\u03b8\u2082 earns MP1; the quoted answer is rounded to 37\u00b0.')
tail_value(p, 550.5, [t_('37\u00b0')])

# ---- p8 / Q11(b) (2): critical angle at the glass-water boundary ----
line(p, 616.6, 0, 'Refractive index of glass relative to water: n = 1.52 \u00f7 1.33 = 1.14')
line(p, 616.6, 1, 'sin C = 1 \u00f7 n = 1 \u00f7 1.14 = 0.875')
line(p, 616.6, 2, 'C = sin\u207b\u00b9 0.875 = 61.0\u00b0')
light_line(p, Rb(p, 616.6, 3), 'Or sin C = 1 \u00f7 1.14 used directly; an ecf of the n ratio from (a) is allowed.')
tail_value(p, 729.3, [t_('61\u00b0')])

# ---- p9 / Q12(a) (2): voltmeter reading ----
p = 8
line(p, 328.8, 0, 'The p.d. divides between the resistors in the ratio of their resistances')
line(p, 328.8, 1, '(potential divider): V = [55 k\u03a9 \u00f7 (12 k\u03a9 + 55 k\u03a9)] \u00d7 1.5 V')
line(p, 328.8, 2, 'V = 0.821 \u00d7 1.5 V = 1.23 V')
tail_value(p, 441.5, [t_('1.2 V')])

# ---- p9 / Q12(b) (4): two reasons, each with an explanation ----
line(p, 545.6, 0, 'The cell has (internal) resistance, so some volts are lost inside the cell and')
line(p, 545.6, 1, 'the terminal p.d. is less than the 1.5 V e.m.f.')
line(p, 545.6, 2, 'The wires and connections have (small) resistance, so there is a p.d. across')
line(p, 545.6, 3, 'them too, leaving less p.d. across the 55 k\u03a9 resistor.')
line(p, 545.6, 4, 'The voltmeter has a low resistance (it draws current). The parallel')
line(p, 545.6, 5, 'combination of the voltmeter and the 55 k\u03a9 resistor is less than 55 k\u03a9,')
line(p, 545.6, 6, 'so the p.d. across it is lower.')

# ---- p10 / Q13(a) (3): is the second wave suitable? ----
p = 9
line(p, 433.7, 0, '\u03bb of the engine noise = v \u00f7 f = 340 m s\u207b\u00b9 \u00f7 850 Hz = 0.40 m')
line(p, 433.7, 1, 'The second wave on the graph has \u03bb = 0.40 m as well (2.5 waves in 1.0 m),')
line(p, 433.7, 2, 'so it has the same frequency as the noise.')
line(p, 433.7, 3, 'The wave is suitable: it can cancel the engine noise (when in antiphase).')
light_line(p, Rb(p, 433.7, 4), 'Use of v = f\u03bb (MP1), \u03bb = 0.40 m (MP2), wave is suitable (MP3).')

# ---- p11 / Q13(b)* (6): cancelled for one ear, louder for the other ----
p = 10
line(p, 397.9, 0, 'The engine noise reaches both ears directly, but the ANR sound has to diffract')
line(p, 397.9, 1, 'around the head to reach the far ear.')
line(p, 397.9, 2, 'Where the two waves arrive in antiphase (path difference of \u03bb \u00f7 2, or 180\u00b0),')
line(p, 397.9, 3, 'destructive interference takes place, so the resultant amplitude is (close to)')
line(p, 397.9, 4, 'zero and the sound is cancelled for that ear.')
line(p, 397.9, 5, 'Where they arrive in phase (path difference of \u03bb, or 360\u00b0), constructive')
line(p, 397.9, 6, 'interference takes place, so the resultant amplitude is larger and that ear')
line(p, 397.9, 7, 'hears a louder sound.')
line(p, 397.9, 8, 'The ears are about 20 cm apart, roughly half a wavelength of this sound')
line(p, 397.9, 9, '(\u03bb = 0.40 m), so one ear can be at a minimum while the other is at a maximum.')

# ---- p12 / Q14(a) (1): work function ----
p = 11
line(p, 256.2, 0, 'The minimum energy required to release a (photo)electron from the surface')
line(p, 256.2, 1, 'of the metal.')

# ---- p12 / Q14(b) (3): which metal? ----
line(p, 388.6, 0, 'E = hf = 6.63 \u00d7 10^\u221234 J s \u00d7 6.32 \u00d7 10^15 Hz = 4.19 \u00d7 10^\u221218 J')
line(p, 388.6, 1, 'Photoelectric equation: hf = \u03a6 + E_{k(max)}, so \u03a6 = E \u2212 E_{k(max)}')
line(p, 388.6, 2, '\u03a6 = 4.19 \u00d7 10^\u221218 J \u2212 3.60 \u00d7 10^\u221218 J = 5.9 \u00d7 10^\u221219 J')
line(p, 388.6, 3, 'This matches magnesium (5.89 \u00d7 10^\u221219 J), so the metal is magnesium.')
light_line(p, Rb(p, 388.6, 4), 'Use of E = hf (MP1) and of hf = \u03a6 + \u00bdmv\u00b2_{max} (MP2).')

# ---- p13 / Q14(c)(i) (3): wave-model absorption time ----
p = 12
line(p, 212.8, 0, 'Power absorbed by one atom: P = I \u00d7 A = 38.0 \u00d7 10^\u22123 W m\u207b\u00b2 \u00d7 8.10 \u00d7 10^\u221220 m\u00b2')
line(p, 212.8, 1, 'P = 3.08 \u00d7 10^\u221221 W')
line(p, 212.8, 2, 'Energy needed per electron = work function of potassium = 3.62 \u00d7 10^\u221219 J')
line(p, 212.8, 3, 't = W \u00f7 P = 3.62 \u00d7 10^\u221219 J \u00f7 3.08 \u00d7 10^\u221221 W = 117.6 s')
light_line(p, Rb(p, 212.8, 4), 'Use of I = P/A (MP1) and P = W/t (MP2); W is potassium\u2019s \u03a6 from the table.')
tail_value(p, 381.8, [t_('118 s')])

# ---- p13 / Q14(c)(ii) (2): evidence for the particle nature ----
line(p, 500.0, 0, 'One photon transfers all of its energy to one electron, releasing one electron')
line(p, 500.0, 1, 'immediately - no time is needed to build up energy as a wave would require.')
light_line(p, Rb(p, 500.0, 2), 'Or: photons are packets (quanta) of energy.')

# ---- p14 / Q15(a) (3): Bohr ionisation energy in eV ----
p = 13
line(p, 349.1, 0, 'E = e^4m \u00f7 (8k\u00b2h\u00b2)')
line(p, 349.1, 1, 'E = (1.60 \u00d7 10^\u221219)^4 \u00d7 (9.11 \u00d7 10^\u221231) \u00f7 [8 \u00d7 (8.85 \u00d7 10^\u221212)\u00b2 \u00d7 (6.63 \u00d7 10^\u221234)\u00b2]')
line(p, 349.1, 2, 'E = 5.97 \u00d7 10^\u2212106 \u00f7 2.75 \u00d7 10^\u221288 = 2.17 \u00d7 10^\u221218 J')
line(p, 349.1, 3, 'E = 2.17 \u00d7 10^\u221218 J \u00f7 1.60 \u00d7 10^\u221219 J eV^\u22121 = 13.6 eV')
light_line(p, Rb(p, 349.1, 4), 'MP3 (13.5 or 13.6 eV) depends on correct working being shown.')
tail_value(p, 518.1, [t_('13.6')])

# ---- p15 / Q15(b) (5): Bohr radius vs neutron wavelength ----
p = 14
line(p, 312.2, 0, 'r = h\u00b2k \u00f7 (\u03c0 m e\u00b2)')
line(p, 312.2, 1, 'r = (6.63 \u00d7 10^\u221234)\u00b2 \u00d7 8.85 \u00d7 10^\u221212 \u00f7 (\u03c0 \u00d7 9.11 \u00d7 10^\u221231 \u00d7 (1.60 \u00d7 10^\u221219)\u00b2)')
line(p, 312.2, 2, 'r = 5.3 \u00d7 10^\u221211 m')
line(p, 312.2, 3, 'For the neutron: p = mv = 1.67 \u00d7 10^\u221227 kg \u00d7 1.4 \u00d7 10^7 m s\u207b\u00b9 = 2.34 \u00d7 10^\u221220 kg m s\u207b\u00b9')
line(p, 312.2, 4, '\u03bb = h \u00f7 p = 6.63 \u00d7 10^\u221234 \u00f7 2.34 \u00d7 10^\u221220 = 2.84 \u00d7 10^\u221214 m')
line(p, 312.2, 5, 'The neutron wavelength (2.84 \u00d7 10^\u221214 m) is much smaller than the radius of the')
line(p, 312.2, 6, 'hydrogen atom (5.3 \u00d7 10^\u221211 m), so the two are not similar in size:')
line(p, 312.2, 7, 'the student is incorrect.')
light_line(p, Rb(p, 312.2, 8), 'MP5 needs all of MP1-MP4 and a comparison of the two values.')

# ---- p17 / Q16(a) (5): why the sound follows path B ----
p = 16
line(p, 136.8, 0, 'As the sound rises from 900 m towards 700 m, it travels into water where the')
line(p, 136.8, 1, 'speed is greater (speed at 700 m > speed at 900 m), so the waves speed up.')
line(p, 136.8, 2, 'The change of speed with depth is gradual, so the direction changes gradually')
line(p, 136.8, 3, 'and the path curves - there is no sudden change of direction.')
line(p, 136.8, 4, 'At each small change of depth the waves are refracted away from the normal.')
line(p, 136.8, 5, 'At a depth of 700 m the angle of incidence reaches the critical angle (the')
line(p, 136.8, 6, 'angle of refraction would be 90\u00b0), so total internal reflection takes place')
line(p, 136.8, 7, 'and the sound travels along the surface path shown to point P.')

# ---- p17 / Q16(b) (2): why path B arrives sooner ----
line(p, 494.5, 0, 'Path B is a longer distance than the straight-line path, but on path B the')
line(p, 494.5, 1, 'sound travels faster for most of the journey (it passes near 700 m where the')
line(p, 494.5, 2, 'speed is greatest), so it arrives sooner.')

# ---- p17 / Q16(c) (2): factors affecting the speed of sound ----
line(p, 659.2, 0, 'Two factors: the (change in) temperature of the sea, and the (change in)')
line(p, 659.2, 1, 'pressure of the sea (density / salinity of the sea also credited).')

# ---- p19 / Q17(a) (3): nodes and antinodes ----
p = 18
line(p, 452.1, 0, 'Two waves of the same type travel in opposite directions along the string - the')
line(p, 452.1, 1, 'wave and its reflection from the fixed end.')
line(p, 452.1, 2, 'They superpose: at nodes the two waves always cancel, giving points of zero')
line(p, 452.1, 3, '(minimum) amplitude - destructive interference.')
line(p, 452.1, 4, 'At antinodes the two waves always reinforce, giving points of maximum')
line(p, 452.1, 5, 'amplitude - constructive interference.')

# ---- p20 / Q17(b) (5): why f^2 against W is a line through the origin ----
p = 19
line(p, 174.8, 0, 'The wave speed on the string is v = f\u03bb and also v = \u221a(T \u00f7 \u03bc), so f\u03bb = \u221a(T \u00f7 \u03bc).')
line(p, 174.8, 1, 'Squaring both sides: f\u00b2\u03bb\u00b2 = T \u00f7 \u03bc, so f\u00b2 = T \u00f7 (\u03bc\u03bb\u00b2).')
line(p, 174.8, 2, 'With nodes at both ends of the vibrating length, \u03bb = 2L, so f\u00b2 = T \u00f7 (\u03bc(2L)\u00b2).')
line(p, 174.8, 3, 'The tension in the string is provided by the hanging masses, so T = W:')
line(p, 174.8, 4, 'f\u00b2 = W \u00f7 (\u03bc(2L)\u00b2) = W \u00d7 [1 \u00f7 (4\u03bcL\u00b2)]')
line(p, 174.8, 5, '\u03bc and L (and so \u03bb) are constants for this arrangement.')
line(p, 174.8, 6, 'So f\u00b2 = W \u00d7 constant: y = mx with gradient 1 \u00f7 (4\u03bcL\u00b2) and intercept 0 - a')
line(p, 174.8, 7, 'straight line through the origin.')

# ---- p20 / Q17(c) (2): confirm the signal generator frequency ----
line(p, 508.5, 0, 'Connect the output of the signal generator to a cathode-ray oscilloscope and')
line(p, 508.5, 1, 'measure the time period T of one cycle; then f = 1 \u00f7 T (compare with the dial).')
light_line(p, Rb(p, 508.5, 2), 'Or record the string with a video camera and time the oscillations.')

# ---- p21 / Q17(d) (3): mass per unit length ----
p = 20
line(p, 160.8, 0, 'For this stationary wave \u03bb = 2L = 2 \u00d7 0.328 m = 0.656 m')
line(p, 160.8, 1, 'v = f\u03bb = 659 Hz \u00d7 0.656 m = 432.3 m s\u207b\u00b9')
line(p, 160.8, 2, 'v = \u221a(T \u00f7 \u03bc)  so  v\u00b2 = T \u00f7 \u03bc  and  \u03bc = T \u00f7 v\u00b2')
line(p, 160.8, 3, '\u03bc = 80.0 N \u00f7 (432.3 m s\u207b\u00b9)\u00b2 = 4.3 \u00d7 10^\u22124 kg m^\u22121')
light_line(p, Rb(p, 160.8, 4), 'Use of v = \u221a(T/\u03bc) (MP1) with \u03bb = 2L for this fundamental pattern (MP2).')
tail_value(p, 329.9, [t_('4.3 \u00d7 10'), sup('\u22124'), t_(' kg m'), sup('\u22121')])

# ---- p22 / Q18(a) (6): power in each resistor ----
p = 21
line(p, 401.7, 0, 'Resistors B and C are in series: R_{(BC)} = 2.0 \u03a9 + 2.0 \u03a9 = 4.0 \u03a9')
line(p, 401.7, 1, 'This 4.0 \u03a9 branch is in parallel with resistor D (2.0 \u03a9):')
line(p, 401.7, 2, '1 \u00f7 R_{p} = 1 \u00f7 2.0 + 1 \u00f7 4.0 = 0.75 \u03a9^\u22121, so R_{p} = 1.33 \u03a9')
line(p, 401.7, 3, 'Total resistance of the circuit = 2.0 \u03a9 + 1.33 \u03a9 = 3.33 \u03a9')
line(p, 401.7, 4, 'I = V \u00f7 R = 10.0 V \u00f7 3.33 \u03a9 = 3.0 A - this is the current in resistor A.')
line(p, 401.7, 5, 'For A: P = I\u00b2R = (3.0 A)\u00b2 \u00d7 2.0 \u03a9 = 18 W')
line(p, 401.7, 6, 'p.d. across the parallel section = 10.0 V - (3.0 A \u00d7 2.0 \u03a9) = 4.0 V')
line(p, 401.7, 7, 'Current in D = 4.0 V \u00f7 2.0 \u03a9 = 2.0 A; current in B and C = 3.0 - 2.0 = 1.0 A')
line(p, 401.7, 8, 'For D: P = (2.0 A)\u00b2 \u00d7 2.0 \u03a9 = 8 W; for B and C: P = (1.0 A)\u00b2 \u00d7 2.0 \u03a9 = 2 W each.')

# ---- p23 / Q18(b) (2): resistor D removed ----
p = 22
line(p, 126.9, 0, 'With D removed, the total resistance of the circuit increases, so the current')
line(p, 126.9, 1, 'in the circuit (and the p.d. across A) decreases.')
line(p, 126.9, 2, 'P = I\u00b2R for A with R unchanged, so the power dissipated by A decreases.')

# ---- p23 / Q18(c) (4): why lamp resistance rises with p.d. ----
line(p, 343.5, 0, 'As the p.d. across the filament increases, the current in it increases.')
line(p, 343.5, 1, 'The filament gets hotter - its temperature increases.')
line(p, 343.5, 2, 'The metal atoms/ions vibrate with greater amplitude (greater kinetic energy).')
line(p, 343.5, 3, 'The electrons collide with the atoms/ions more frequently, so the resistance')
line(p, 343.5, 4, 'of the filament increases.')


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
