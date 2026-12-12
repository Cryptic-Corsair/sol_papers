"""
WPH02/01 January 2015 (cover P45036A, 24 pp) - solved paper generator.
Unit 2 Physics at Work, Monday 12 January 2015. House standard of the
WPH12 June 2021 pipeline (row-aligned LXGW WenKai ink, MS_LEDGER gate).
  * sources: QP WPH02_01_que_2015xxxx.pdf (qualifications.pearson.com, clean)
    and the official "Mark Scheme (Results) January 2015" (publications code
    IA040643, fetched via papers.xtremepape.rs, grey vector URL stamp removed
    surgically with scripts/fix_xtreme_vector_stamp.py and proven by pixel diff)
  * every credited statement is taken from the official MS; MS_LEDGER below
    records the exact MS wording behind every ink line.  The January 2015 MS
    gives a bare answer key for Section A (no per-question explanations), so
    the ledger covers Section B; the ten MCQ answers are double-locked instead
    (box rects verified against the PDF drawings, letters re-checked against
    the key) and their side notes are derived physics in the June 2015 style.
  * answers are written as natural candidate prose; mark-scheme shorthand
    ('Label: ...' colon constructions) is never used, and no colon,
    semicolon or dash appears anywhere in the ink (enforced by qa_common)
  * one ink colour, dark pen blue #142985, matching the WPH02 house standard
  * Q17(a): the diffraction diagram is drawn in ink (MS: plane waves before a
    gap, curved waves spread out after, direction indicated and wavelength
    constant throughout, equal spacing on both sides)
Space policy: answers are never shortened; every part fits its printed space.
"""
import fitz

SRC = '/home/z/my-project/work/sources/wph02-2015-jan-qp.pdf'
OUT = '/home/z/my-project/download/wph02-2015-jan-solved.pdf'
MED = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
REG = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'

INK = (0.078, 0.161, 0.522)      # #142985 deep pen blue

doc = fitz.open(SRC)
assert len(doc) == 24, len(doc)
_qp_all = ''.join(p.get_text() for p in doc)
assert 'P45036A' in _qp_all and 'WPH02/01' in _qp_all
assert 'Monday 12 January 2015' in _qp_all
assert 'Physics at Work' in _qp_all
assert 'The total mark for this paper is 80' in _qp_all
assert 'TOTAL FOR SECTION A = 10 MARKS' in _qp_all
assert 'TOTAL FOR SECTION B = 70 MARKS' in _qp_all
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

def mcq_reason(page, y0, lines, x, size=9.5, lh=12.6):
    for i, ln in enumerate(lines):
        if x + F.text_length(ln, size) > 551:
            CHECKS.append((page.number + 1, round(x + F.text_length(ln, size), 1), ln[:50]))
        page.insert_text((x, y0 + i * lh), ln, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

def mcq_note_below(pno, y, text, size=9.5):
    if 60 + F.text_length(text, size) > 551:
        CHECKS.append((pno + 1, round(60 + F.text_length(text, size), 1), text[:50]))
    doc[pno].insert_text((60.4, y), text, fontsize=size, fontname='wkR', fontfile=REG, color=INK)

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
                if '=' in tx and tail_y0 - 6 < s['origin'][1] < tail_y0 + 6 and s['bbox'][0] > 200:
                    if x is None or s['bbox'][2] > x:
                        x = s['bbox'][2]
    if x is None:
        raise AssertionError(f'no tail span found on page {pno + 1} at y {tail_y0}')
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
# official MS wording (the paper QA greps these against the extracted
# MS text with whitespace-insensitive matching, so nothing can be
# invented).  Section A carries a bare key only, so it is covered by
# the MCQ double lock instead of ledger quotes.
# =====================================================================
MS_LEDGER = [
    # ---- Q11 (MS grid) ----
    ('Q11 L1', 'MS grid', 'Current zero for negative V'),
    ('Q11 L1b', 'MS grid', 'Or current zero when reverse bias'),
    ('Q11 L2', 'MS grid', 'Current only in one direction because resistance infinite in other direction'),
    ('Q11 L3', 'MS grid', 'small (positive) p.d. before there is a current (accept reference to threshold voltage, 0.6 V or 0.7 V)'),
    ('Q11 L4', 'MS grid', 'as V increases, resistance of diode decreases'),
    # ---- Q12 (MS grid) ----
    ('Q12a L1', 'MS grid', '(Motion of person causes) a change in frequency/wavelength'),
    ('Q12a L2', 'MS grid', 'Compared to the signal from X directly'),
    ('Q12a L3', 'MS grid', 'Correctly states change in frequency/wavelength for motion described'),
    ('Q12b L1', 'MS grid', 'Pulse-echo gives the distance of an object'),
    ('Q12b L2', 'MS grid', 'Pulse-echo can detect a person who is not moving'),
    # ---- Q13 (MS grid) ----
    ('Q13ai L1', 'MS grid', 'angle of incidence (for light travelling from denser medium)'),
    ('Q13ai L2', 'MS grid', 'which has angle of refraction of 90'),
    ('Q13aii L1', 'MS grid', 'use of speed of light in vacuum / speed of light in medium = refractive index'),
    ('Q13aii L2', 'MS grid', 'Example of calculation'),
    ('Q13aii L3', 'MS grid', '= 1.52'),
    ('Q13aiii L1', 'MS grid', 'Use of μ = sin i / sin r (accept stating sin c = 1 / μ)'),
    ('Q13aiii L2', 'MS grid', 'c = 41'),
    ('Q13b L1', 'MS grid', 'Light strikes side at greater than critical angle'),
    ('Q13b L2', 'MS grid', 'Total internal reflection repeats along the fibre'),
    # ---- Q14 (MS grid) ----
    ('Q14ai x', 'MS grid', 'x: position Or distance (accept undisturbed position) Or displacement'),
    ('Q14ai y', 'MS grid', 'y: amplitude Or maximum displacement'),
    ('Q14aii L1', 'MS grid', 'Waves now in antiphase Or waves π out of phase Or waves 180° out of phase'),
    ('Q14aii L2', 'MS grid', 'Idea of superposition / interference'),
    ('Q14aii L3', 'MS grid', 'Producing zero amplitude (accept displacement always zero)'),
    ('Q14bi L1', 'MS grid', '70 cm Or 0.7 m'),
    ('Q14bii L1', 'MS grid', 'Use of v = fλ'),
    ('Q14bii L2', 'MS grid', 'Wave speed = 137 m s-1 [allow ecf]'),
    # ---- Q15 (MS grid) ----
    ('Q15a L1', 'MS grid', 'Lowest energy state of atom'),
    ('Q15a L2', 'MS grid', 'Or electron in lowest energy level'),
    ('Q15b L1', 'MS grid', 'Electrons/atoms move to higher energy levels'),
    ('Q15b L2', 'MS grid', 'Or Electrons/atoms are excited'),
    ('Q15b L3', 'MS grid', 'They then move to lower energy levels (accept ground state)'),
    ('Q15b L4', 'MS grid', 'The energy (from the change) is given out in the form of a photon'),
    ('Q15b L5', 'MS grid', 'The energy levels are discrete Or only certain energy levels are possible'),
    ('Q15b L6', 'MS grid', 'The energy of the photon must be equal to the difference in energy levels'),
    ('Q15b L7', 'MS grid', 'Or hf = E2 − E1 Or hc/λ = E2 − E1'),
    ('Q15b L8', 'MS grid', 'There are only a limited number of energy differences and only a corresponding set of frequencies/wavelengths'),
    # ---- Q16 (MS grid) ----
    ('Q16a L1', 'MS grid', 'With waves energy could build up'),
    ('Q16a L2', 'MS grid', 'Any ke could be possible Or ke would not be limited'),
    ('Q16a L3', 'MS grid', 'One photon to one electron'),
    ('Q16a L4', 'MS grid', 'E = hf, so energy transfer limited'),
    ('Q16a L5', 'MS grid', '½ mv2 = hf – φ so there is a maximum ke'),
    ('Q16b L1', 'MS grid', 'Use of E= hf'),
    ('Q16b L2', 'MS grid', 'Correct use of 1.6 ×10−19 C'),
    ('Q16b L3', 'MS grid', 'Use max ke = hf − φ'),
    ('Q16b L4', 'MS grid', '½ mv2 = 1.3×10−18 J'),
    # ---- Q17 (MS grid) ----
    ('Q17a draw1', 'MS grid', '(Plane) waves before a gap or edge and curved waves spread out after gap or barrier'),
    ('Q17a draw2', 'MS grid', 'Direction indicated and wavelength constant throughout'),
    ('Q17bi L1', 'MS grid', 'Wavelength approx. 4 cm (Accept specific value from 3.5 cm to 4 cm or a range)'),
    ('Q17bi L2', 'MS grid', 'No detector output when no gap because microwaves reflected by metal'),
    ('Q17bi L3', 'MS grid', 'Little/no detector output when gap very small because there is a large angle of diffraction but most of the wave (energy) is reflected'),
    ('Q17bi L4', 'MS grid', 'Max output when gap approx. equal to wavelength because there is maximum diffraction'),
    ('Q17bi L5', 'MS grid', 'Output less/decreases for larger gaps because less/little diffraction when gap (much) larger than wavelength'),
    ('Q17bii L1', 'MS grid', 'Most rapid change in shape between 3 and 5 cm Or the peak value is about 4 cm'),
    ('Q17bii L2', 'MS grid', 'But most frequent readings for smaller gap sizes (while the change is steady)'),
    ('Q17bii L3', 'MS grid', 'Or the readings are not taken at regular intervals'),
    ('Q17bii L4', 'MS grid', 'Or the student hasn’t taken sufficient readings to tell where the peak is'),
    # ---- Q18 (MS grid) ----
    ('Q18ai L1', 'MS grid', 'Use of power = flux × area'),
    ('Q18ai L2', 'MS grid', 'Power = 0.31 (W) [no ue]'),
    ('Q18aii L1', 'MS grid', 'Use of P = IV'),
    ('Q18aii L2', 'MS grid', 'Use of efficiency = (output power/input power) × 100%'),
    ('Q18aii L3', 'MS grid', 'Efficiency = 12 % or 0.12 Allow ecf from (i)'),
    ('Q18b L1', 'MS grid', 'Use of Q = It'),
    ('Q18b L2', 'MS grid', 'Use of W = QV'),
    ('Q18b L3', 'MS grid', 'Maximum energy = 19 000 J'),
    ('Q18c L1', 'MS grid', 'W = IVt, and W is the same for each (rechargeable) cell (and V varies in the same way)'),
    ('Q18c L2', 'MS grid', 'Because the (6.8 mA) current undivided for cells in series, the current is greater'),
    ('Q18c L3', 'MS grid', 'so the time is shorter (accept charges more quickly)'),
    # ---- Q19 (MS grid) ----
    ('Q19ai L1', 'MS grid', 'cross-sectional area = 9.2 × 10−7 m2'),
    ('Q19aii L1', 'MS grid', 'Use of ρl/A = R'),
    ('Q19aii L2', 'MS grid', 'Length = 16.4 m'),
    ('Q19aiii L1', 'MS grid', 'Comparison based on answer to (a) (ii), e.g. 2 m / 13% out so not very good'),
    ('Q19aiv L1', 'MS grid', 'Resistance only to nearest 0.1 Ω (accept 1 sig fig)'),
    ('Q19aiv L2', 'MS grid', 'Or diameter to nearest 0.01mm (accept 3 sig fig)'),
    ('Q19aiv L3', 'MS grid', 'For resistance that is plus or minus 17% (accept 33%)'),
    ('Q19aiv L4', 'MS grid', 'Or for diameter that is plus or minus 0.5 % (accept 1%)'),
    ('Q19aiv L5', 'MS grid', 'Comparison of the percentage uncertainty of the diameter with percentage uncertainty of the resistance'),
    ('Q19av L1', 'MS grid', '(Apply pd and) measure pd and current with voltmeter and ammeter'),
    ('Q19av L2', 'MS grid', 'Calculate resistance using V = IR'),
    ('Q19av L3', 'MS grid', 'Or Plot V against I and use gradient (of the straight line) for R'),
    ('Q19av L4', 'MS grid', 'The meters will give more sig figs (than the ohmmeter reading)'),
    ('Q19av L5', 'MS grid', 'Or you can select a pd and current much larger than the uncertainty generated by the limit of precision'),
    ('Q19bi L1', 'MS grid', 'Use of P = IV'),
    ('Q19bi L2', 'MS grid', 'I = 5.2 A'),
    ('Q19bii L1', 'MS grid', 'Use of P = I2R'),
    ('Q19bii L2', 'MS grid', 'P = 8.1 W  Allow ecf from (b)(i)'),
]

# =====================================================================
# SECTION A - crosses + side notes (MS answer key, bare letters)
# Key (MS): 1B 2C 3B 4A 5C 6B 7D 8C 9D 10A
# =====================================================================
MCQ = [
    # (page idx, box x, [4 box tops], answer idx, note kind)
    (1, 60.4, [338.4, 362.4, 386.4, 410.4], 1, None),
    (1, 60.4, [650.5, 674.5, 698.5, 722.5], 2, None),
    (2, 64.7, [338.5, 362.5, 386.5, 410.5], 1, None),
    (2, 64.7, [494.5, 518.5, 542.5, 566.5], 0, None),
    (3, 60.4, [278.4, 326.4, 374.4, 422.4], 2, None),
    (3, 60.4, [506.5, 530.5, 554.5, 578.5], 1, None),
    (4, 64.7, [122.5, 158.5, 194.5, 230.5], 3, None),
    (5, 60.4, [362.4, 386.4, 410.4, 434.5], 2, None),
    (5, 60.4, [554.5, 578.5, 602.5, 626.5], 3, None),
    (6, 64.7, [86.5, 110.5, 134.5, 158.5], 0, None),
]
MS_KEY = {1: 1, 2: 2, 3: 1, 4: 0, 5: 2, 6: 1, 7: 3, 8: 2, 9: 3, 10: 0}

# double lock, part 1, every expected tick box must exist in the drawings
def live_boxes(pno):
    out = []
    for d in doc[pno].get_drawings():
        r = d['rect']
        if 7 <= r.width <= 14 and 7 <= r.height <= 14 and abs(r.width - r.height) < 2.5:
            out.append((r.x0, r.y0))
    return out

CROSSES = []
for _i, (pno, bx, tops, idx, _nk) in enumerate(MCQ):
    _live = live_boxes(pno)
    for _ty in tops:
        assert any(abs(bx - x) < 1.0 and abs(_ty - y) < 1.0 for x, y in _live), \
            f'box at ({bx}, {_ty}) missing on page {pno + 1}'
    cross(doc[pno], bx, tops[idx])
    CROSSES.append((pno + 1, round(bx, 1), round(tops[idx], 1), 'ABCD'[idx]))
# double lock, part 2, the crossed letters must reproduce the MS key
assert ''.join(c[3] for c in CROSSES) == ''.join('ABCD'[MS_KEY[q]] for q in range(1, 11)), CROSSES
print('mcq boxes verified against the PDF, key', {q: 'ABCD'[MS_KEY[q]] for q in range(1, 11)})

# side notes (derived physics, June 2015 house style; the January 2015 MS
# key carries no explanations).  Q7 options are fractions, so note x=180.
mcq_note_below(1, 440.5,
               'B is correct as region 3 is infrared, used for optical fibre communication.')
mcq_note_below(1, 747.5,
               'C is the statement that is not true, X marks a compression where the displacement is zero.')
mcq_note_below(2, 438.5,
               'B is correct, the y intercept gives the e.m.f. and the gradient is negative.')
mcq_reason(doc[2], 500.5, [
    'A is correct as a coulomb per second is an ampere,',
    'and the ampere is an SI base unit.',
], x=280)
mcq_reason(doc[3], 284.4, [
    'C is correct as n = speed of light in the vacuum ÷',
    'speed of light in the medium, which is ratio C.',
    'The frequency is unchanged, so A is wrong.',
], x=280)
mcq_reason(doc[3], 512.5, [
    'B is correct, a higher frequency means a shorter',
    'wavelength, which resolves finer detail.',
], x=320)
mcq_reason(doc[4], 128.5, [
    'D is correct, halving the diameter quarters the',
    'cross-sectional area, and I = nqvA with the same',
    'current needs four times the drift velocity.',
], x=180)
mcq_note_below(5, 460.0,
               'C is correct, the lower resistance carries more current and takes a smaller share of the p.d.')
mcq_reason(doc[5], 560.5, [
    'D is correct, the thermistor has the larger share,',
    'V = 15 × 60 ÷ (40 + 60) = 9.0 V.',
], x=180)
mcq_note_below(6, 183.0,
               'A is correct, the oscillations are in one plane which includes the direction of energy transfer.')

# =====================================================================
# SECTION B - ink sentences built from the mark scheme points
# =====================================================================

# ---- p8 / Q11 (3): shape of the diode characteristic ----
p = 7
line(p, 328.7, 0, 'In reverse bias (negative V) no current flows, so the current is zero.')
line(p, 328.7, 1, 'Current flows in one direction only, because the resistance of the diode')
line(p, 328.7, 2, 'is effectively infinite in the other direction.')
line(p, 328.7, 3, 'A small positive p.d. is needed before any current flows, the threshold')
line(p, 328.7, 4, 'voltage is about 0.7 V.')
line(p, 328.7, 5, 'As V increases the resistance of the diode decreases, so the current rises steeply.')

# ---- p9 / Q12(a) (3): Doppler detection ----
p = 8
line(p, 504.6, 0, 'The motion of the person changes the frequency of the reflected Wi-Fi')
line(p, 504.6, 1, 'signal (the Doppler effect).')
line(p, 504.6, 2, 'The detector compares the reflected signal with the direct signal that')
line(p, 504.6, 3, 'travels along XZ.')
line(p, 504.6, 4, 'A person moving towards the transmitter reflects a higher frequency, and')
line(p, 504.6, 5, 'a person moving away reflects a lower frequency.')

# ---- p9 / Q12(b) (1): advantage of pulse-echo ----
line(p, 711.6, 0, 'A pulse-echo system measures the distance to the person as well, and it')
line(p, 711.6, 1, 'can still detect someone who is not moving at all.')

# ---- p10 / Q13(a)(i) (2): critical angle ----
p = 9
line(p, 356.9, 0, 'The critical angle is the angle of incidence for light travelling from')
line(p, 356.9, 1, 'the denser medium for which the angle of refraction is 90 degrees, so the')
line(p, 356.9, 2, 'light travels along the boundary.')

# ---- p10 / Q13(a)(ii) (2): show that n is about 1.5 ----
line(p, 503.3, 0, 'n = speed of light in vacuum ÷ speed of light in plastic')
line(p, 503.3, 1, 'n = 3.00 × 10^{8} ÷ 1.97 × 10^{8} = 1.52')
line(p, 503.3, 2, 'which is about 1.5 as stated')

# ---- p10 / Q13(a)(iii) (2): critical angle value ----
line(p, 654.0, 0, 'sin c = 1 ÷ μ = 1 ÷ 1.52 = 0.658')
line(p, 654.0, 1, 'c = 41 degrees (41.1 degrees)')
tail_value(p, 766.7, [t_('41°')])

# ---- p11 / Q13(b) (2): how light reaches the lace ends ----
p = 10
line(p, 112.9, 0, 'The light strikes the side of the lace at an angle greater than the')
line(p, 112.9, 1, 'critical angle.')
line(p, 112.9, 2, 'It is totally internally reflected, and this repeats all along the lace,')
line(p, 112.9, 3, 'so the light is guided to the far end and illuminates it.')

# ---- p12 / Q14(a)(i) (2): axis labels (written after the printed words) ----
p = 11
ink_line(p, 534.8, seg_parse('position along the string'), size=10.5, x=80)
ink_line(p, 563.0, seg_parse('amplitude (maximum displacement)'), size=10.5, x=80)

# ---- p12 / Q14(a)(ii) (3): nodes at A and C ----
line(p, 653.1, 0, 'The two waves travelling in opposite directions are now in antiphase')
line(p, 653.1, 1, '(180 degrees out of phase).')
line(p, 653.1, 2, 'They superpose, and where the crest of one wave lines up with the trough')
line(p, 653.1, 3, 'of the other the two displacements cancel.')
line(p, 653.1, 4, 'The resultant amplitude is zero at those points, giving the nodes at A and C.')

# ---- p13 / Q14(b)(i) (1): wavelength in Figure 1 ----
p = 12
line(p, 150.9, 0, 'The string holds half a wavelength, so the wavelength is 0.7 m (70 cm).')

# ---- p13 / Q14(b)(ii) (2): wave speed ----
line(p, 241.0, 0, 'v = fλ = 196 × 0.7 = 137.2 m/s, which rounds to 137 m/s')
tail_value(p, 353.7, [t_('137 m s'), sup('\u22121')])

# ---- p14 / Q15(a) (1): ground state ----
p = 13
line(p, 110.9, 0, 'The ground state is the lowest energy state of the atom, with the')
line(p, 110.9, 1, 'electron in the lowest energy level.')

# ---- p14 / Q15(b) (6, QWC): why only certain wavelengths ----
line(p, 492.9, 0, 'Atoms in the sodium vapour absorb energy, and electrons move up to higher')
line(p, 492.9, 1, 'energy levels (the atoms are excited).')
line(p, 492.9, 2, 'The electrons then fall back down to lower energy levels.')
line(p, 492.9, 3, 'Each time an electron drops down, energy is given out in the form of a photon.')
line(p, 492.9, 4, 'The energy levels of an atom are discrete, only certain energy levels are')
line(p, 492.9, 5, 'possible.')
line(p, 492.9, 6, 'The energy of the emitted photon must be equal to the difference between')
line(p, 492.9, 7, 'the two energy levels, hf = E_{2} \u2212 E_{1}.')
line(p, 492.9, 8, 'There are only a limited number of energy differences, so only a limited')
line(p, 492.9, 9, 'set of frequencies and wavelengths is emitted, which gives the bright')
line(p, 492.9, 10, 'yellow light of the lamp.')

# ---- p15 / Q16(a) (4, QWC): evidence for the photon model ----
p = 14
line(p, 202.9, 0, 'If light were a wave, the electron could absorb the energy continuously,')
line(p, 202.9, 1, 'so the energy could build up and any kinetic energy would be possible.')
line(p, 202.9, 2, 'In the photon model one photon is absorbed by one electron, and the photon')
line(p, 202.9, 3, 'carries a fixed energy E = hf, so the energy transfer is limited.')
line(p, 202.9, 4, 'An electron either takes the whole photon energy or nothing at all.')
line(p, 202.9, 5, 'The photoelectric equation hf = φ + ½mv_{max}^{2} gives a maximum kinetic')
line(p, 202.9, 6, 'energy of hf − φ, so the electrons have a range of kinetic energies up to')
line(p, 202.9, 7, 'a specific maximum, which is what is observed.')

# ---- p15 / Q16(b) (4): maximum kinetic energy ----
line(p, 560.5, 0, 'E = hf = 6.63 × 10^{\u221234} × 2.5 × 10^{15} = 1.7 × 10^{\u221218} J')
line(p, 560.5, 1, 'φ = 2.3 eV = 2.3 × 1.60 × 10^{\u221219} = 3.7 × 10^{\u221219} J')
line(p, 560.5, 2, 'maximum ke = hf − φ = 1.7 × 10^{\u221218} − 3.7 × 10^{\u221219} = 1.3 × 10^{\u221218} J')
tail_value(p, 729.6, [t_('1.3 × 10'), sup('\u221218')])

# ---- p17 / Q17(b)(i) (4): shape of the graph + wavelength ----
p = 16
line(p, 127.6, 0, 'The output is greatest when the gap is about 4 cm, which is when the gap')
line(p, 127.6, 1, 'matches the wavelength, so the wavelength of the microwaves is about 4 cm.')
line(p, 127.6, 2, 'With no gap the microwaves are reflected by the metal plates, so the')
line(p, 127.6, 3, 'detector reads zero.')
line(p, 127.6, 4, 'When the gap is very small there is a large angle of diffraction, but most')
line(p, 127.6, 5, 'of the wave energy is still reflected, so the output stays low.')
line(p, 127.6, 6, 'The output peaks when the gap is roughly equal to the wavelength because')
line(p, 127.6, 7, 'diffraction is then at its maximum.')
line(p, 127.6, 8, 'For gaps much larger than the wavelength there is less diffraction, so the')
line(p, 127.6, 9, 'output falls.')

# ---- p17 / Q17(b)(ii) (2): distribution of the readings ----
line(p, 461.3, 0, 'The readings are not taken at regular intervals, most of them are bunched')
line(p, 461.3, 1, 'below 3 cm and there are only a few above 4 cm.')
line(p, 461.3, 2, 'The change in output is most rapid between 3 cm and 5 cm, and the peak is')
line(p, 461.3, 3, 'about 4 cm, but there are not enough readings there to locate it precisely.')

# ---- p18 / Q18(a)(i) (2): show that the rate is about 0.3 W ----
p = 17
line(p, 342.9, 0, 'power = radiation flux × area')
line(p, 342.9, 1, 'P = 49 × 6.4 × 10^{\u22123} = 0.3136 W')
line(p, 342.9, 2, 'which is about 0.3 W as stated')

# ---- p18 / Q18(a)(ii) (3): efficiency ----
line(p, 545.7, 0, 'output power = P = IV = 6.8 × 10^{\u22123} × 5.6 = 0.038 W')
line(p, 545.7, 1, 'efficiency = useful power output ÷ total power input')
line(p, 545.7, 2, 'efficiency = 0.038 ÷ 0.31 = 0.12, which is 12 %')
tail_value(p, 771.1, [t_('12 %')])

# ---- p19 / Q18(b) (3): maximum energy from the three cells ----
p = 18
line(p, 136.9, 0, 'charge delivered by one cell, Q = It = 1.5 × 3600 = 5400 C')
line(p, 136.9, 1, 'energy from one cell, W = QV = 5400 × 1.2 = 6480 J')
line(p, 136.9, 2, 'for three cells, W = 6480 × 3 = 19 440 J')
line(p, 136.9, 3, 'maximum energy is about 19 000 J')
tail_value(p, 362.3, [t_('19 440 J')])

# ---- p19 / Q18(c) (2): series or parallel charging ----
line(p, 442.4, 0, 'The energy that each cell must receive, W = IVt, is the same whichever')
line(p, 442.4, 1, 'connection is used.')
line(p, 442.4, 2, 'In series the full 6.8 mA flows through every cell, while in parallel the')
line(p, 442.4, 3, 'current divides between the three cells, so each cell receives its energy')
line(p, 442.4, 4, 'more slowly in parallel, and the cells charge more quickly in series.')

# ---- p21 / Q19(a)(i) (1): show that A is about 9 × 10^-7 m^2 ----
p = 20
line(p, 112.9, 0, 'A = π(d ÷ 2)^{2} = π × (1.08 × 10^{\u22123} ÷ 2)^{2}')
line(p, 112.9, 1, 'A = 9.2 × 10^{\u22127} m^{2}, which is about 9 × 10^{\u22127} m^{2} as stated')

# ---- p21 / Q19(a)(ii) (2): length of the live conductor ----
line(p, 259.4, 0, 'R = ρl ÷ A, so l = RA ÷ ρ')
line(p, 259.4, 1, 'l = 0.3 × 9.2 × 10^{\u22127} ÷ 1.68 × 10^{\u22128} = 16.4 m')
tail_value(p, 372.1, [t_('16.4 m')])

# ---- p21 / Q19(a)(iii) (1): accuracy of the method ----
line(p, 452.2, 0, 'The calculated length is 16.4 m but the measured length is 14.5 m, about')
line(p, 452.2, 1, '2 m (13 %) out, so the method is not very accurate.')

# ---- p21 / Q19(a)(iv) (3): improve resistance or diameter ----
line(p, 612.7, 0, 'The ohmmeter reads only to the nearest 0.1 Ω, one significant figure, so')
line(p, 612.7, 1, 'the uncertainty in R is about plus or minus 17 %.')
line(p, 612.7, 2, 'The micrometer reads the diameter to the nearest 0.01 mm, only about 0.5 %.')
line(p, 612.7, 3, 'The percentage uncertainty in the resistance is far larger than that in the')
line(p, 612.7, 4, 'diameter, and the length depends directly on R, so the resistance')
line(p, 612.7, 5, 'measurement should be improved.')

# ---- p22 / Q19(a)(v) (3): alternative way of measuring R ----
p = 21
line(p, 125.7, 0, 'Connect the conductor to a power supply with a voltmeter across it and an')
line(p, 125.7, 1, 'ammeter in series, and take readings of the p.d. and the current.')
line(p, 125.7, 2, 'Calculate R = V ÷ I, or plot V against I and use the gradient of the line.')
line(p, 125.7, 3, 'The meters give several significant figures, so a p.d. and a current much')
line(p, 125.7, 4, 'larger than the precision limit can be chosen, giving a much lower')
line(p, 125.7, 5, 'percentage uncertainty than the single 0.1 Ω ohmmeter reading.')

# ---- p22 / Q19(b)(i) (2): operating current ----
line(p, 427.7, 0, 'P = IV, so I = 1200 ÷ 230 = 5.22 A')
tail_value(p, 508.7, [t_('5.2 A')])

# ---- p22 / Q19(b)(ii) (2): rate of energy dissipation ----
line(p, 587.6, 0, 'P = I^{2}R = 5.2^{2} × 0.3 = 8.1 W')
tail_value(p, 695.6, [t_('8.1 W')])

# =====================================================================
# Q17(a) - diffraction diagram drawn in ink (2 marks).
# MS, plane waves before a gap, curved waves spread out after, direction
# indicated and wavelength constant throughout (equal spacing both sides).
# Drawing area on printed page 16, y about 105 to 255.
# =====================================================================
p = 15
page = doc[p]
BARX, GAPC, GAPW = 310.0, 170.0, 28.0
sh = page.new_shape()
# barrier with the gap
sh.draw_line((BARX, 108), (BARX, GAPC - GAPW / 2))
sh.draw_line((BARX, GAPC + GAPW / 2), (BARX, 240))
sh.finish(color=INK, width=2.2, closePath=False)
sh.commit()
# incident plane wavefronts, spacing 30
sh = page.new_shape()
for xw in (200, 230, 260, 290):
    sh.draw_line((xw, 108), (xw, 240))
sh.finish(color=INK, width=1.1, closePath=False)
sh.commit()
# diffracted circular wavefronts, same 30 spacing, centred on the gap
import math
sh = page.new_shape()
for r in (35, 65, 95):
    pts = []
    for i in range(25):
        a = math.radians(-50 + i * (100 / 24))
        pts.append((BARX + r * math.cos(a), GAPC + r * math.sin(a)))
    for a, b in zip(pts[:-1], pts[1:]):
        sh.draw_line(a, b)
sh.finish(color=INK, width=1.1, closePath=False)
sh.commit()
# direction arrows
def arrow(pg, x0, y0, x1, y1):
    sh = pg.new_shape()
    sh.draw_line((x0, y0), (x1, y1))
    sh.finish(color=INK, width=1.1, closePath=False)
    sh.commit()
    import math as _m
    _dx, _dy = x1 - x0, y1 - y0
    _L = _m.hypot(_dx, _dy)
    _ux, _uy = _dx / _L, _dy / _L
    sh = pg.new_shape()
    for sgn in (-1, 1):
        _px, _py = -_uy * sgn, _ux * sgn
        sh.draw_line((x1, y1), (x1 - 7 * _ux + 3 * _px, y1 - 7 * _uy + 3 * _py))
    sh.finish(color=INK, width=1.1, closePath=False)
    sh.commit()
arrow(page, 238, 132, 278, 132)          # incident direction
arrow(page, 336, 140, 372, 134)          # diffracted, upper
arrow(page, 336, 200, 372, 206)          # diffracted, lower
# wavelength markers, equal 30 spacing on both sides, on the central axis
sh = page.new_shape()
sh.draw_line((200, 170), (230, 170))
sh.draw_line((200, 167), (200, 173))
sh.draw_line((230, 167), (230, 173))
sh.finish(color=INK, width=0.9, closePath=False)
sh.commit()
page.insert_text((209.0, 166.5), 'λ', fontsize=9.5, fontname='wkM', fontfile=MED, color=INK)
sh = page.new_shape()
sh.draw_line((345, 170), (375, 170))
sh.draw_line((345, 167), (345, 173))
sh.draw_line((375, 167), (375, 173))
sh.finish(color=INK, width=0.9, closePath=False)
sh.commit()
page.insert_text((354.0, 166.5), 'λ', fontsize=9.5, fontname='wkM', fontfile=MED, color=INK)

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
