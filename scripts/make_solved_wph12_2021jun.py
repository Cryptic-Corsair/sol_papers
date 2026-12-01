"""
WPH12/01 June 2021 (cover P66614A, 28 pp) - solved paper generator.
Layer: original vector QP pages + LXGW WenKai 'ink' aligned to the printed
answer grid (same quality standard as January 2021 / June 2020 / Jan 2023).
  * sources: QP WPH12_01_que_20210429.pdf and official
    "Mark Scheme (Results) Summer 2021" WPH12_01_rms_20210604.pdf, both
    fetched from qualifications.pearson.com (clean, no third-party stamps)
  * every credited statement is taken from the official MS; MS_LEDGER below
    records the exact MS wording behind every ink line (qa_common.check_ledger
    verifies each quote against the MS text - nothing can be invented)
  * answers are written as natural candidate prose; mark-scheme shorthand
    ('Label: ...' colon constructions) is never used, and no colon,
    semicolon or dash appears anywhere in the ink (enforced by qa_common)
  * workings keep the MS example lines and add only the crucial intermediate
    steps the MS skips (e.g. the 5.58 V p.d. split in 14(a))
  * light-blue lines = MS alternatives / examiner notes
  * Q16(b): the sketch graph is drawn in ink (MS: numbers on both axes,
    single maximum at 0 deg, single minimum at 90 deg, intensity at 0 deg
    of 0.5 W m-2). No other mark depends on drawing.
Space policy: answers are never shortened; every part fits its printed space.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph12-2021-jun-qp.pdf'
OUT = '/home/z/my-project/download/wph12-2021-jun-solved.pdf'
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

def tbl_ink(pno, x, y, text, size=10.5):
    """Ink inside a printed table cell (absolute position)."""
    if x + F.text_length(text, size) > 545:
        CHECKS.append((pno + 1, round(x + F.text_length(text, size), 1), text[:50]))
    doc[pno].insert_text((x, y), text, fontsize=size, fontname='wkM', fontfile=MED, color=INK)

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
                if '=' in tx and tail_y0 - 6 < s['origin'][1] < tail_y0 + 6 and s['bbox'][0] > 240:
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
# MS_LEDGER - one entry per credited ink line, quoting the exact
# official MS wording (qa_common.check_ledger greps these against the
# extracted MS text, so nothing in the ink can be invented).
# =====================================================================
MS_LEDGER = [
    # ---- Section A (MS pages 6-7) ----
    ('Q1 side', 'MS p6', 'D is the correct answer as the base units of the watt are kgm2s\u22123.'),
    ('Q2 side', 'MS p6', 'D is the correct answer as speed = f\u03bb and f = 1/T'),
    ('Q3 side', 'MS p6', 'B is the correct answer as 0.12 P = I \u00d7 A'),
    ('Q4 side', 'MS p6', 'D is the correct answer as v = \u221a (T/\u03bc) and increasing T increases v'),
    ('Q5 side', 'MS p6', 'A is the correct answer as the correct rearrangement of the de Broglie equation is v = h / \u03bbm'),
    ('Q6 side', 'MS p6', 'D is the correct answer as this is the graph for a thermistor'),
    ('Q7 below', 'MS p6', 'C is the correct answer there is minimum displacement of particles at both compressions and rarefactions'),
    ('Q8 side', 'MS p6', 'B is the correct answer as there is no downwards jump of energy levels equivalent to 0.54eV when falling from the \u22120.54eV level'),
    ('Q9 side', 'MS p7', 'C is the correct answer as speed = distance/time and t is the time taken for the ultrasound to travel a distance of 2d'),
    ('Q10 side', 'MS p7', 'A is the correct answer as 16cm = 2\u03bb (whole number of wavelengths path difference)'),
    # ---- Q11 (MS p8) ----
    ('Q11a L1', 'MS p8', 'To limit the current (in the circuit)'),
    ('Q11b I-value', 'MS p8', '\U0001d43cW \U0001d43cZ = 1'),
    ('Q11b I-reason', 'MS p8', 'as current is the same around a series circuit.'),
    ('Q11b v-value', 'MS p8', '\U0001d463W \U0001d463Z = 0.25 (or 1:4)'),
    ('Q11b v-reason', 'MS p8', 'as the (cross-sectional) area / A is 4 times less for Z'),
    # ---- Q12 (MS p9) ----
    ('Q12a L1-L2', 'MS p9', 'Potential difference is the energy transfer per unit charge'),
    ('Q12a L3-L4', 'MS p9', 'Energy is dissipated in the battery'),
    ('Q12a L5-L6', 'MS p9', 'Energy transferred to circuit is less than energy transferred in battery'),
    ('Q12b L1', 'MS p9', 'for the whole circuit'),
    ('Q12b L2', 'MS p9', '0.0316 A \u00d7 270 \u03a9 = 8.53 V'),
    ('Q12b tail', 'MS p9', 'V = 8.5 V (voltmeter reading)'),
    ('Q12c L1-L2', 'MS p9', '9.0 V \u00d7 12 C = 108 J'),
    ('Q12c tail', 'MS p9', 'Use of'),
    # ---- Q13 (MS p10) ----
    ('Q13a L1', 'MS p10', 'Use of n1sin\u03b81 = n2sin\u03b82'),
    ('Q13a L2', 'MS p10', 'so, for violet light, sinr = sin (54.00\u00b0) / 1.532, so r = 31.88\u00b0'),
    ('Q13a L3', 'MS p10', 'For red light, sinr = sin (54.0\u00b0) / 1.513, so r = 32.32\u00b0'),
    ('Q13a L4', 'MS p10', 'Use of trigonometry to calculate horizontal distances whilst in block'),
    ('Q13a L5', 'MS p10', 'For violet light, tan (31.88\u00b0) = x / 6.400 cm, so x = 3.981 cm'),
    ('Q13a L6', 'MS p10', 'For red light, tan (32.32\u00b0) = x / 6.40 cm, so x = 4.049 cm'),
    ('Q13a L7', 'MS p10', 'Distance between points = 4.049 cm \u2212 3.981 cm = 0.068 cm'),
    ('Q13a tail', 'MS p10', 'Distance between points = 0.070 cm / 0.70 mm'),
    ('Q13a light', 'MS p10', 'If working is only shown to 2 significant figures, the distances will come out to be the same.'),
    # ---- Q13(b) (MS p10) ----
    ('Q13b L1', 'MS p10', 'nsin\u03b8 for violet light = 1.532 sin (41.00\u00b0) = 1.005.'),
    ('Q13b L2', 'MS p10', 'nsin\u03b8 for red light = 1.513 sin (41.00\u00b0) = 0.993.'),
    ('Q13b L3-L4', 'MS p10', 'Red light refracts out of the glass as nsin\u03b8 < 1'),
    ('Q13b L5-L6', 'MS p10', 'Violet light undergoes total internal reflection as nsin\u03b8 > 1'),
    # ---- Q14 (MS p11) ----
    ('Q14a L1-L2', 'MS p11', 'I = (3.42 V) / (11.5 \u03a9) = 0.297 A'),
    ('Q14a L3', 'MS p11', 'R = V/I (for thermistor) = (9.00 \u2013 3.42 V) / (0.297 A) = 18.8 \u03a9'),
    ('Q14a L4', 'MS p11', 'R for thermistor = 19 \u03a9'),
    ('Q14a tail', 'MS p11', 'Temperature = 32 - 36\u00b0C'),
    ('Q14b L1', 'MS p11', 'Increased e.m.f. leads to greater current'),
    ('Q14b L2', 'MS p11', 'Increased current leads to) greater temperature'),
    ('Q14b L3', 'MS p11', 'Resistance of thermistor would decrease'),
    ('Q14b L4-L5', 'MS p11', 'voltmeter reading would more than double so student incorrect'),
    # ---- Q15 (MS p12-13) ----
    ('Q15a L1', 'MS p12', 'v = f\u03bb so f = (3.00 \u00d7 108 ms\u22121) / (280 \u00d710\u22129 m) = 1.07 \u00d7 1015 Hz'),
    ('Q15a L2', 'MS p12', 'E = hf , so E = (6.63 \u00d710\u221234 Js) \u00d7 (1.07 \u00d7 1015 Hz) = 7.09 \u00d7 10-19 J'),
    ('Q15a L3', 'MS p12', 'in eV, this is (7.09 \u00d7 10\u221219 J) / (1.60 \u00d7 10\u221219 J eV\u22121) = 4.43 eV'),
    ('Q15a L4', 'MS p12', 'Photon energy of source B = 4.43 (eV)'),
    ('Q15a light', 'MS p12', 'the answer needs to be given to at least one more significant figure than that given in the question'),
    ('Q15b L1-L2', 'MS p13', '(Photon) energy of source A is less than the work function for either metal'),
    ('Q15b L3-L4', 'MS p13', 'Intensity is (linked to) the number of photons per second'),
    ('Q15b L5-L6', 'MS p13', '(Photon) energy of source B is less than the work function for copper but is greater than the work function for zinc.'),
    ('Q15b L7-L8', 'MS p13', 'Work function of zinc must be between 2.0 eV and 4.4 eV'),
    ('Q15b L9-L10', 'MS p13', 'Or work function of copper must be greater than 4.4 eV'),
    ('Q15b L11-L12', 'MS p13', 'Each photon releases one electron (so greater intensity leads to greater number of electrons per second)'),
    # ---- Q16 (MS p14) ----
    ('Q16a L1-L2', 'MS p14', 'Unpolarised light vibrates/oscillates in all planes'),
    ('Q16a L3-L4', 'MS p14', 'Plane polarised light vibrates/oscillates in one plane'),
    ('Q16a L4b', 'MS p14', 'Including the direction of wave travel'),
    ('Q16b curve+numbers', 'MS p14', 'Single maximum at 0\u00b0 and single minimum at 90\u00b0'),
    ('Q16b y-number', 'MS p14', 'Number(s) added to both axes'),
    ('Q16b 0.5 level', 'MS p14', 'Intensity at 0\u00b0  \u2264 0.5 W m\u22122 (but not 0)'),
    ('Q16c L1-L2', 'MS p14', '(Polarising) filters at 90\u00b0 to each other do not allow light to pass through'),
    ('Q16c L3-L4', 'MS p14', 'Rotation of plane of polarisation (due to stress) allows light to pass'),
    ('Q16c L5-L6', 'MS p14', 'Darker areas represent less stress Or brighter areas represent greater stress'),
    # ---- Q17 (MS p15) ----
    ('Q17a L1-L2', 'MS p15', 'Or measure the distance of the microphone from the speaker'),
    ('Q17a L3-L5', 'MS p15', 'Move microphone gradually until crest on the lower trace lines up with the trough of the top trace and measure the position'),
    ('Q17a L5b', 'MS p15', 'Or move microphone until traces are next in antiphase'),
    ('Q17a L6-L7', 'MS p15', '(Calculate the) distance moved by the microphone (which) is the wavelength'),
    ('Q17a L8-L9', 'MS p15', 'A method to determine the time period T from the oscilloscope'),
    ('Q17a L9b', 'MS p15', '[e.g. time period is approx. 5 x the timebase of the oscilloscope]'),
    ('Q17a L10', 'MS p15', 'Multiply wavelength by 1/T'),
    ('Q17b L1-L3', 'MS p15', 'Or trough of one trace is (again) aligned to top of the other trace.'),
    ('Q17b L3b', 'MS p15', 'Or Microphone has been moved a whole number of wavelengths.'),
    ('Q17b L4-L6', 'MS p15', 'Photograph 3 had the microphone closer to the loudspeaker'),
    ('Q17b L6b', 'MS p15', '(Sound) intensity varies with distance from loudspeaker'),
    # ---- Q18 (MS p16-17) ----
    ('Q18a L1', 'MS p16', 'A = \u03c0r2 = \u03c0 \u00d7 (0.0905 \u00d7 10\u22123 m)2 = 2.57 \u00d7 10\u22128 m2'),
    ('Q18a L2', 'MS p16', 'R = \u03c1l / A = (1.10 \u00d7 10\u22126 \u2126m) \u00d7 (0.550 m) / (2.57 \u00d7 10\u22128 m2)'),
    ('Q18a L3', 'MS p16', '= 23.5 \u2126'),
    ('Q18b L1-L2', 'MS p16', 'Maximum power when total resistance of circuit is the lowest'),
    ('Q18b L3', 'MS p16', 'When X is closed, Rtot = 23.5 \u2126 + 23.5 \u2126 = 47 \u2126'),
    ('Q18b L4-L5', 'MS p16', 'When X and Y are closed, Rtot = ( 1 47 \u2126+ 1 23.5 \u2126) \u22121 = 15.7 \u2126'),
    ('Q18b L6', 'MS p16', '= (12.0 V)2 / (15.7 \u2126) = 9.2 W'),
    ('Q18b L7', 'MS p16', 'Maximum power = 9W, which is less than 12 W, so student incorrect'),
    ('Q18b light', 'MS p16', '6W, 1.5W and 1.5W added to give 9W'),
    ('Q18ci L1-L2', 'MS p17', 'I = V / R = 12.0 V / 23.5 \u2126 = 0.511 A.'),
    ('Q18ci L3', 'MS p17', 'Q = It (for 1 second) = 0.511A \u00d7 1.0 s = 0.511 C'),
    ('Q18ci L4', 'MS p17', 'Number of electrons = 0.511 C / (1.60 \u00d7 10-19 C) = 3.2 \u00d7 1018 electrons'),
    ('Q18ci tail', 'MS p17', 'Number of electrons = 3.2 \u00d7 1018  (no units)'),
    ('Q18cii L1', 'MS p17', 'Temperature of resistor increases'),
    ('Q18cii L2-L3', 'MS p17', 'Resistance of resistor increases'),
    ('Q18cii L4-L5', 'MS p17', 'Use of P = V2 / R to explain that power output falls'),
]

# =====================================================================
# SECTION A - crosses + side reasons (MS wording, MS pages 6-7)
# =====================================================================
MCQ = [
    # (page-idx, box_x, [4 box tops], answer_idx, MS reason lines)
    (1, 60.6, [194.5, 218.5, 242.5, 266.5], 3,
     ['D is the correct answer as', 'the base units of the watt', 'are kg m\u00b2 s\u207b\u00b3.']),
    (1, 60.6, [386.5, 422.5, 458.5, 494.5], 3,
     ['D is the correct answer as', 'speed = f\u03bb and f = 1 \u00f7 T.']),
    (1, 60.6, [626.5, 662.5, 698.5, 734.5], 1,
     ['B is the correct answer as', '0.12 P = I \u00d7 A with', 'A = 4\u03c0 \u00d7 (2.0)\u00b2.']),
    (2, 65.1, [110.5, 134.5, 158.5, 182.5], 3,
     ['D is the correct answer as', 'v = \u221a(T \u00f7 \u03bc) and increasing', 'T increases v.']),
    (2, 65.1, [302.5, 350.5, 398.5, 446.5], 0,
     ['A is the correct answer as', 'the de Broglie equation', 'rearranges to v = h \u00f7 \u03bbm.']),
    (3, 60.6, [314.5, 338.5, 362.5, 386.5], 3,
     ['D is the correct answer as', 'this is the graph for a', 'thermistor.']),
    (3, 60.6, [494.5, 518.5, 542.5, 566.5], 2, None),   # Q7: reason below options
    (4, 65.1, [458.5, 482.5, 506.5, 530.5], 1,
     ['B is the correct answer as', 'there is no downwards jump', 'of 0.54 eV from \u22120.54 eV.']),
    (5, 60.6, [350.5, 386.5, 422.5, 458.5], 2,
     ['C is the correct answer as', 't is the time for the sound to', 'travel 2d, so d = vt \u00f7 2.']),
    (5, 60.6, [590.5, 626.5, 662.5, 686.5], 0,
     ['A is the correct answer as', 'the path difference 16 cm', 'is 2\u03bb, a whole number of', 'wavelengths.']),
]
for pno, bx, ys, idx, reason in MCQ:
    cross(doc[pno], bx, ys[idx])
    if reason:
        mcq_reason(doc[pno], ys[0], reason)

# Q7 (C) - options run to x=453, so the reason goes on the single free line
# between option D and the (Total for Question 7) line
mcq_reason_below(doc[3], 590.5,
                 'C is the correct answer as there is minimum displacement of '
                 'particles at both compressions and rarefactions.')

# =====================================================================
# SECTION B - ink sentences quoted and linked from the mark scheme
# =====================================================================

# ---- p7 / Q11(a) (1): purpose of the resistor ----
p = 6
line(p, 367.4, 0, 'The resistor limits the current in the circuit.')

# ---- p7 / Q11(b) (4): ratios table (cells at surveyed positions) ----
tbl_ink(p, 210.5, 596.0, '1')
tbl_ink(p, 273.3, 596.0, 'the current is the same around a series circuit')
tbl_ink(p, 205.0, 638.0, '0.25')
tbl_ink(p, 273.3, 638.0, 'the cross-sectional area of Z is 4 times less than W')

# ---- p8 / Q12(a) (3): why the voltmeter reads less than 9.0 V ----
p = 7
line(p, 334.1, 0, 'The voltmeter reads the potential difference, which is the energy transferred per')
line(p, 334.1, 1, 'unit charge by the battery.')
line(p, 334.1, 2, 'With the switch closed, some energy is dissipated in the internal resistance of')
line(p, 334.1, 3, 'the battery.')
line(p, 334.1, 4, 'So the energy transferred per unit charge to the rest of the circuit is less than')
line(p, 334.1, 5, 'the energy transferred per unit charge in the battery, and the reading is below 9.0 V.')

# ---- p8 / Q12(b) (3): voltmeter reading ----
line(p, 541.2, 0, 'I = V \u00f7 R for the whole circuit, so I = 9.0 \u00f7 (270 + 15) = 0.0316 A')
line(p, 541.2, 1, 'V = IR across the 270 \u03a9 resistor, so V = 0.0316 \u00d7 270 = 8.53 V')
tail_value(p, 682.0, [t_('8.5 V')])

# ---- p9 / Q12(c) (2): decrease in the chemical energy store ----
p = 8
line(p, 136.8, 0, 'W = VQ, so the decrease in the chemical energy store is')
line(p, 136.8, 1, 'W = 9.0 \u00d7 12 = 108 J')
tail_value(p, 221.4, [t_('108 J')])

# ---- p10 / Q13(a) (5): separation of the red and violet points ----
p = 9
line(p, 436.0, 0, 'n_{1} sin \u03b8_{1} = n_{2} sin \u03b8_{2}, with n_{1} = 1.000 for air and \u03b8_{1} = 54.00\u00b0')
line(p, 436.0, 1, 'violet, sin r = sin 54.00\u00b0 \u00f7 1.532, so r = 31.88\u00b0')
line(p, 436.0, 2, 'red, sin r = sin 54.00\u00b0 \u00f7 1.513, so r = 32.32\u00b0')
line(p, 436.0, 3, 'while in the block, tan r = x \u00f7 6.400 cm for each colour')
line(p, 436.0, 4, 'violet, tan 31.88\u00b0 = x \u00f7 6.400 cm, so x = 3.981 cm')
line(p, 436.0, 5, 'red, tan 32.32\u00b0 = x \u00f7 6.400 cm, so x = 4.049 cm')
line(p, 436.0, 6, 'distance between the points = 4.049 \u2212 3.981 = 0.068 cm, about 0.07 cm')
light_line(p, Rb(p, 633.3, 0),
           '(Two-s.f. working would make the two distances look the same, so all the '
           'working is shown.)')
tail_value(p, 717.8, [t_('0.070 cm')])

# ---- p11 / Q13(b) (4): red vs violet at the 41.00 degree boundary ----
p = 10
line(p, 335.2, 0, 'n sin \u03b8 for violet = 1.532 \u00d7 sin 41.00\u00b0 = 1.005')
line(p, 335.2, 1, 'n sin \u03b8 for red = 1.513 \u00d7 sin 41.00\u00b0 = 0.993')
line(p, 335.2, 2, 'For the red light, n sin \u03b8 < 1, so the red light refracts out of the glass')
line(p, 335.2, 3, 'into the air.')
line(p, 335.2, 4, 'For the violet light, n sin \u03b8 > 1, so the violet light cannot leave the glass')
line(p, 335.2, 5, 'and undergoes total internal reflection at the boundary.')

# ---- p12 / Q14(a) (4): temperature of the thermistor ----
p = 11
line(p, 577.1, 0, 'The same current flows through the 11.5 \u03a9 resistor and the thermistor, so')
line(p, 577.1, 1, 'I = V \u00f7 R = 3.42 \u00f7 11.5 = 0.297 A')
line(p, 577.1, 2, 'R of the thermistor = V \u00f7 I = (9.00 \u2212 3.42) \u00f7 0.297 = 18.8 \u03a9')
line(p, 577.1, 3, 'Reading 18.8 \u03a9 off the graph gives a temperature of about 34 \u00b0C')
light_line(p, Rb(p, 678.4, 0), '(Any temperature from 32 \u00b0C to 36 \u00b0C is credited.)')
tail_value(p, 779.8, [t_('34 \u00b0C')])

# ---- p13 / Q14(b) (4): if the e.m.f. is doubled ----
p = 12
line(p, 150.8, 0, 'Doubling the e.m.f. gives a greater current in the circuit.')
line(p, 150.8, 1, 'The greater current heats the thermistor, so its temperature rises.')
line(p, 150.8, 2, 'At a higher temperature the resistance of the thermistor decreases.')
line(p, 150.8, 3, 'The thermistor then takes a smaller proportion of the total p.d., so the')
line(p, 150.8, 4, 'voltmeter reading would more than double, and the student is incorrect.')

# ---- p14 / Q15(a) (4): show that source B is about 4.4 eV ----
p = 13
line(p, 174.8, 0, 'v = f\u03bb, so f = 3.00 \u00d7 10^{8} \u00f7 (280 \u00d7 10^{\u22129}) = 1.07 \u00d7 10^{15} Hz')
line(p, 174.8, 1, 'E = hf = 6.63 \u00d7 10^{\u221234} \u00d7 1.07 \u00d7 10^{15} = 7.09 \u00d7 10^{\u221219} J')
line(p, 174.8, 2, 'E = 7.09 \u00d7 10^{\u221219} \u00f7 1.60 \u00d7 10^{\u221219} = 4.43 eV')
line(p, 174.8, 3, 'which is about 4.4 eV as stated')
light_line(p, Rb(p, 287.5, 0),
           '(A show-that answer needs at least one more s.f. than the 4.4 eV given.)')

# ---- p15 / Q15(b) (6): conclusions for copper and zinc ----
p = 14
line(p, 354.0, 0, 'Source A delivers photons of 2.0 eV, which is less than the work function of')
line(p, 354.0, 1, 'either metal, so no photoelectrons are released from copper or from zinc.')
line(p, 354.0, 2, 'Increasing the intensity sends more photons per second, but each photon still')
line(p, 354.0, 3, 'carries only 2.0 eV, so the outcome does not change.')
line(p, 354.0, 4, 'For copper, 4.4 eV is still less than the work function, so source B releases')
line(p, 354.0, 5, 'no electrons from copper either.')
line(p, 354.0, 6, 'For zinc, 4.4 eV is greater than the work function, so source B does release')
line(p, 354.0, 7, 'electrons from zinc.')
line(p, 354.0, 8, 'The work function of zinc is therefore between 2.0 eV and 4.4 eV, and the work')
line(p, 354.0, 9, 'function of copper is greater than 4.4 eV.')
line(p, 354.0, 10, 'With source B and zinc, greater intensity releases electrons at a greater rate,')
line(p, 354.0, 11, 'since more photons arrive each second and each photon releases one electron.')

# ---- p16 / Q16(a) (3): unpolarised vs plane polarised ----
p = 15
line(p, 136.8, 0, 'In unpolarised light the oscillations occur in all planes perpendicular to the')
line(p, 136.8, 1, 'direction of travel of the wave.')
line(p, 136.8, 2, 'In plane polarised light the oscillations occur in one plane only, and that')
line(p, 136.8, 3, 'plane still includes the direction of travel of the wave.')

# ---- p17 / Q16(b) (3): sketch graph (drawn below) ----
# ---- p17 / Q16(c) (3): stress and polarisation ----
p = 16
line(p, 601.3, 0, 'With the filters crossed at 90\u00b0, no light would get through the second filter')
line(p, 601.3, 1, 'on its own.')
line(p, 601.3, 2, 'Stress rotates the plane of polarisation of the light passing through the')
line(p, 601.3, 3, 'material, so some light can now pass the second filter.')
line(p, 601.3, 4, 'Brighter areas have greater stress, because greater stress rotates the plane')
line(p, 601.3, 5, 'more, and darker areas have less stress.')

# ---- p19 / Q17(a) (5): determining the speed of sound ----
p = 18
line(p, 126.9, 0, 'Use the metre rule to measure the position of the microphone, which gives its')
line(p, 126.9, 1, 'distance from the loudspeaker.')
line(p, 126.9, 2, 'Move the microphone until the crest of the microphone trace lines up with the')
line(p, 126.9, 3, 'trough of the signal-generator trace (the traces are next in antiphase), and')
line(p, 126.9, 4, 'measure the new position.')
line(p, 126.9, 5, 'The distance moved by the microphone between the two positions is one')
line(p, 126.9, 6, 'wavelength \u03bb.')
line(p, 126.9, 7, 'The time period comes from the oscilloscope timebase, for example T is about')
line(p, 126.9, 8, '5 divisions \u00d7 the number of ms per division.')
line(p, 126.9, 9, 'The speed is the wavelength multiplied by 1 \u00f7 T, v = \u03bb \u00f7 T.')

# ---- p20 / Q17(b) (3): change between Photograph 2 and 3 ----
p = 19
line(p, 375.8, 0, 'In Photograph 3 the trough of one trace is again aligned with the peak of the')
line(p, 375.8, 1, 'other, so the microphone has been moved by a whole number of wavelengths.')
line(p, 375.8, 2, 'The upper (microphone) trace also has a larger amplitude.')
line(p, 375.8, 3, 'The intensity of the sound varies with distance from the loudspeaker, so the')
line(p, 375.8, 4, 'larger amplitude means the microphone was moved closer to the loudspeaker.')

# ---- p22 / Q18(a) (3): show that R is about 24 ohm ----
p = 21
line(p, 341.3, 0, 'A = \u03c0r^{2} = \u03c0 \u00d7 (0.0905 \u00d7 10^{\u22123})^{2} = 2.57 \u00d7 10^{\u22128} m^{2}')
line(p, 341.3, 1, 'R = \u03c1l \u00f7 A = (1.10 \u00d7 10^{\u22126} \u00d7 0.550) \u00f7 2.57 \u00d7 10^{\u22128}')
line(p, 341.3, 2, 'R = 23.5 \u03a9, which is about 24 \u03a9')

# ---- p22 / Q18(b) (4): maximum power output ----
line(p, 569.3, 0, 'P = V^{2} \u00f7 R is greatest when the total resistance of the circuit is lowest,')
line(p, 569.3, 1, 'so both switches should be closed.')
line(p, 569.3, 2, 'X closed alone gives two resistors in series, R = 23.5 + 23.5 = 47 \u03a9.')
line(p, 569.3, 3, 'With X and Y closed, the 47 \u03a9 branch is in parallel with the 23.5 \u03a9 branch, so')
line(p, 569.3, 4, 'R = (1 \u00f7 47 + 1 \u00f7 23.5)^{\u22121} = 15.7 \u03a9')
line(p, 569.3, 5, 'P = V^{2} \u00f7 R = 12.0^{2} \u00f7 15.7 = 9.2 W (9 W using the show-that value)')
line(p, 569.3, 6, '9 W is less than 12 W, so the student is incorrect.')
light_line(p, Rb(p, 746.7, 0), '(Or per resistor, 6 W + 1.5 W + 1.5 W = 9 W.)')

# ---- p23 / Q18(c)(i) (3): conduction electrons per second ----
p = 22
line(p, 150.8, 0, 'With X open, only the single-resistor branch carries current, so')
line(p, 150.8, 1, 'I = V \u00f7 R = 12.0 \u00f7 23.5 = 0.511 A')
line(p, 150.8, 2, 'Charge through the resistor in one second, Q = I \u00d7 t = 0.511 \u00d7 1.0 = 0.511 C')
line(p, 150.8, 3, 'Number of electrons = Q \u00f7 e = 0.511 \u00f7 1.60 \u00d7 10^{\u221219} = 3.2 \u00d7 10^{18}')
tail_value(p, 291.7, [t_('3.2 \u00d7 10'), sup('18')])

# ---- p23 / Q18(c)(ii) (3): why the power falls ----
line(p, 395.8, 0, 'The current heats the resistor wire, so its temperature rises.')
line(p, 395.8, 1, 'For a metal, a higher temperature means the resistance of the wire increases.')
line(p, 395.8, 2, 'The p.d. across the resistor is fixed at 12.0 V, and P = V^{2} \u00f7 R, so a larger')
line(p, 395.8, 3, 'resistance gives a smaller power output.')

# =====================================================================
# Q16(b) - sketch graph (MS: numbers on both axes, single maximum at
# 0 deg, single minimum at 90 deg, intensity at 0 deg of 0.5 W m-2)
# Axes on printed page 17: origin (143.5, 214.3), y-axis to y=63.9,
# x-axis to x=479.4 (arrowheads at both ends)
# =====================================================================
p = 16
page = doc[p]
X0, Y0 = 143.5, 214.3          # origin
X90 = 455.0                    # x position chosen for 90 deg
Y05 = 149.3                    # y position chosen for 0.5 W m-2
# curve I = 0.5 cos^2(theta) from (X0, Y05) to (X90, Y0)
pts = []
import math
for i in range(16):
    th = math.radians(i * 6.0)
    pts.append((X0 + (X90 - X0) * (i * 6.0) / 90.0, Y05 + (Y0 - Y05) * math.sin(th) ** 2))
pts.append((X90, Y0))
sh = page.new_shape()
for a, b in zip(pts[:-1], pts[1:]):
    sh.draw_line(a, b)
sh.finish(color=INK, width=1.4, closePath=False)
sh.commit()
# tick + number on the y axis at 0.5
sh = page.new_shape()
sh.draw_line((136.5, Y05), (143.5, Y05))
sh.finish(color=INK, width=1.0, closePath=False)
sh.commit()
page.insert_text((97.0, Y05 + 3.7), '0.5', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)
# tick + number on the x axis at 90 deg
sh = page.new_shape()
sh.draw_line((X90, Y0), (X90, Y0 + 5.2))
sh.finish(color=INK, width=1.0, closePath=False)
sh.commit()
page.insert_text((X90 - 5.8, Y0 + 12.7), '90', fontsize=10.5, fontname='wkM', fontfile=MED, color=INK)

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
print('ledger entries', len(MS_LEDGER))
