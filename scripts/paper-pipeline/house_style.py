"""THE HOUSE STYLE - the single source of truth for solved-paper ink.

The layout benchmark of record is WPH11/01 January 2020 (P60480A), approved
by the user on 2026-12-18 ("Now that's perfect.  Set January 2020 solved
paper as the standard, the benchmark.").  Its wording is not a source to
copy: answers are written fresh from the mark scheme under the rubric in
docs/SOLVED-PAPERS-PLAYBOOK.md section 5.3 (linked plain language, minimal
commas, stacked fractions, staged six-mark explain answers; worked example
on local branch feat/wph11-2020jan-linked).  This module governs
presentation constants only.  Every NEW solved-paper generator imports
its presentation constants from this module - never redefines them, never
invents a variant - and every new solved PDF must pass

    python3 scripts/audit/check_house_style.py --pdf  <solved.pdf>
    python3 scripts/audit/check_house_style.py --generator <make_solved_*.py>

before it may be locked into ``public/papers/``.  The 22 legacy papers
shipped before this standard keep their bytes (frozen archive, playbook
non-negotiable 7); they are grandfathered, not exempt from the archive
gates (stamps, PDFium word gate, lock).

WHAT THE BENCHMARK LOOKS LIKE
  * the original Pearson question paper, word for word, page for page,
    with a handwriting ink layer aligned to the printed dotted rows;
  * the ink font is Patrick Hand (upright print handwriting, neat and
    legible), with LXGW WenKai Medium as the per-character fallback for
    the glyphs Patrick Hand lacks (Greek letters, superscript minus,
    prop-to, ...);
  * one ink colour, dark pen blue #142985, for everything - text, crosses,
    sketches, graph lines;
  * main answer ink 17.5 pt, notes and sketch labels 13.0 pt with 17.0 pt
    leading, super/subscripts 11.0 pt;
  * every word carries the font's own space PLUS an extra 0.12 em advance
    (notes 0.10 em) - the roomy word spacing the user asked for and
    measured at exactly 0.35 em / 0.33 em of total gap on the benchmark;
  * answer baselines sit 2.2 pt above the printed dotted row origin,
    note baselines 1.8 pt, tail baselines 1.8 pt;
  * MCQ treatment unchanged: a bold cross centred in the printed option
    box plus a short handwritten margin note explaining why the key is
    right and why the nearest wrong option fails;
  * ONE RELATION PER LINE in Section B: a formula and its numbers never
    share an equals sign.  ``F = ma = 2 x 5 = 10`` is banned; the relation
    gets its own line and the substitution line repeats the subject -
    ``F = ma``, then ``F = 2 x 5 = 10 N`` - and only the line that lands a
    result may chain the arithmetic.  The MCQ notes keep the old free
    treatment (user: the MCQs are done exactly as before);
  * no em dashes, no en dashes, no colons, no semicolons in the ink;
  * surplus dotted rows are used: answers are wrapped one idea per printed
    row, and a page with spare rows gives them to its question instead of
    cramming two statements onto one row (where a page has no spare row
    the wording gives up a word or two, never the physics).  Right-edge
    breathing room is kept; full width only when space is tight, white
    space below the question only when rows run out.  Six-mark explain
    answers are staged paragraphs with a blank row between stages;
  * fractions are proper stacked fractions (FRAC_SIZE numerator/denominator
    over a rule), never inline a/b or a division sign in main ink;
  * commas minimal, only sometimes, never before "so" (audited in QA, not
    by this module);
  * nothing self-invented and nothing copied from an existing solved paper:
    the official Pearson mark scheme is the only source of answers, every
    number is computed and asserted in code before it is written, and the
    build fails on any positioning problem.
"""
import os

# ---------------------------------------------------------------------
# where the benchmark lives (verified paths, relative to the repo root)
# ---------------------------------------------------------------------
REPO = '/home/z/my-project'
PATRICK_HAND_TTF = os.path.join(REPO, 'scripts/paper-pipeline/fonts/PatrickHand-Regular.ttf')
WENKAI_MEDIUM_TTF = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf'
WENKAI_REGULAR_TTF = '/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf'
BENCHMARK_GENERATOR = os.path.join(REPO, 'scripts/paper-pipeline/make_solved_wph11_2020jan_v4.py')
BENCHMARK_PDF = os.path.join(REPO, 'public/papers/wph11-2020-jan-solved.pdf')

# ---------------------------------------------------------------------
# ink
# ---------------------------------------------------------------------
INK_RGB = (0.078, 0.161, 0.522)      # draw colour, dark pen blue
INK_HEX = '#142985'
INK_INT = 0x142985                   # span colour integer as PyMuPDF reports it
# a span counts as INK when its colour is this blue; the comparison the
# benchmark and every QA script uses (blue channel dominates)
INK_TEST = 'b - r > 40 and b - g > 25'

# ---------------------------------------------------------------------
# fonts (per-character fallback: Patrick Hand first, WenKai for the rest)
# ---------------------------------------------------------------------
FONT_MAIN = 'PatrickHand-Regular'    # ink font name as embedded in the PDF
FONT_FALLBACK = 'LXGWWenKai-Medium'
# the only font families an ink span may use in a benchmark-grade paper
# (Caveat, the pre-benchmark ink, is retired: new papers never ship it)
FONT_FAMILIES_OK = ('patrickhand', 'wenkai', 'lxgw')

# ---------------------------------------------------------------------
# sizes and spacing (pt, and em fractions of the drawing size)
# ---------------------------------------------------------------------
MAIN = 17.5        # main answer ink
NOTE = 13.0        # notes and sketch labels
NOTE_GAP = 17.0    # note leading
SSZ = 11.0         # super/subscripts
FRAC_SIZE = 12.5   # fraction numerator/denominator inside a drawn fraction
SUP_UP = 6.6       # superscript raise
SUB_DN = 5.2       # subscript drop
WS_EM = 0.12       # extra word spacing, main ink, fraction of font size
NWS_EM = 0.10      # extra word spacing, notes

# baselines, relative to the printed dotted row origin
BASELINE_UP = 2.2       # answer ink baseline sits this far ABOVE the row origin
NOTE_BASELINE_UP = 1.8  # note baseline
TAIL_BASELINE_UP = 1.8  # tail (final answer box) baseline

# MCQ treatment (unchanged from the archive-wide practice)
MCQ_CROSS_HALF = 2.6        # cross arm, pt
MCQ_CROSS_WIDTH = 1.45      # stroke width
MCQ_CENTRE_OFF = 4.4        # box (x0, y0) -> cross centre offset

# page geometry defaults - RIGHT is surveyed per paper; this is the
# benchmark's value (printed dotted rows end at 550.1)
RIGHT_DEFAULT = 551.0

# ---------------------------------------------------------------------
# allowed / banned characters in ink
# ---------------------------------------------------------------------
BANNED_CHARS = ('\u2014', '\u2013', ':', ';')   # em dash, en dash, colon, semicolon
# minus U+2212, multiplication x U+00d7, degree, Greek and the punctuation
# the ink DOES use (apostrophe ' U+2019, period, parentheses) are fine.
# Commas are allowed by the charset but minimal by rubric (playbook 5.3.4).
# Division sign U+00f7 and slash fractions are not banned here mechanically,
# but the rubric bans inline division in main ink; QA asserts it per paper.

# the word-spacing gate: measured median gap between neighbouring ink
# words, in em of the span size, must sit within this window of the
# expected value (font space width + extra advance).  Measured on the
# benchmark: 0.350 em at 17.5 pt and 0.330 em at 13.0 pt.
WORD_GAP_TOL_EM = 0.06

# ---------------------------------------------------------------------
# the one-relation-per-line rule, in code
# ---------------------------------------------------------------------
def chaining_violation(text):
    """Return the offending line if ``text`` (one ink line, main size)
    chains a formula into numbers across an equals sign.

    The rule (user, 2026-12-17, enforced everywhere since): a line of
    working carries ONE step.  'F = ma = 2 x 5 = 10' is banned; write
    'F = ma' then 'F = 2 x 5 = 10 N'.  A line may chain arithmetic to a
    result ONLY when every segment after the first '=' carries the
    numbers being worked - no letters-only relation segment may be
    followed across another '=' by a numeric segment.

    Lines are split into clauses first (on commas, semicolons and the
    connective words ' and ', ' so ', ' with ', ' because ', ' which ',
    ' where ', ' while ', ' or ') so prose that quotes several single
    relations ('with u = 0 and s = l') is not misflagged.
    """
    clauses = []
    for chunk in text.replace('\u2019', "'").split(','):
        for part in chunk.split(';'):
            low = ' %s ' % part.lower()
            for word in (' and ', ' so ', ' with ', ' because ', ' which ',
                         ' where ', ' while ', ' or '):
                low = low.replace(word, ',')
            clauses.extend(low.split(','))
    for clause in clauses:
        clause = clause.strip(' .()')
        segs = [s.strip() for s in clause.split('=')]
        if len(segs) < 3:
            continue
        for i in range(1, len(segs) - 1):
            core = segs[i].replace(' ', '')
            if core and not any(ch.isdigit() for ch in core):
                # a letters-only middle segment: forbidden if anything
                # after it contains a digit (the numbers never share the
                # line with the formula)
                if any(ch.isdigit() for s2 in segs[i + 1:] for ch in s2):
                    return clause
                break
    return None


# ---------------------------------------------------------------------
# what a compliant generator must contain (checked by --generator mode)
# ---------------------------------------------------------------------
REQUIRED_GENERATOR_MARKERS = (
    # (marker substring, what it proves)
    ('MARKS', 'mark table transcribed from the mark scheme'),
    ('assert sum(MARKS.values())', 'question marks add up to the paper total'),
    ('MS_MCQ', 'MCQ key transcribed from the mark scheme'),
    ("''.join(c[2] for c in CROSSES)", 'MCQ double lock - crossed letters checked against the MS'),
    ('live_boxes', 'MCQ boxes verified against the live PDF geometry'),
    ('live_rows', 'printed dotted rows verified against the live PDF geometry'),
    ('PRINTED', 'printed text snapshotted BEFORE any ink is drawn'),
    ('collision gate failed', 'the collision gate FAILS the build on ink/print overlap'),
    ('PROBLEMS', 'positioning problems are collected, not ignored'),
    ('banned characters in ink', 'post-build banned-character lint'),
    ('chaining_violation', 'the one-relation-per-line lint runs inside the build'),
    ('house_style', 'presentation constants come from the house style module'),
    ('assert', 'numbers computed and asserted in code before they are written'),
)

# the width gate must FAIL the build, not print
WIDTH_GATE_MUST_FAIL = True
