"""THE HOUSE-STYLE GATE - no solved paper ships without passing this.

Two checks, one script:

  --pdf <solved.pdf>
      audits the SHIPPED bytes against the benchmark (WPH11 Jan 2020,
      docs/SOLVED-PAPERS-PLAYBOOK.md section 0).  Fails unless:
        1. every ink span is exactly the house blue #142985;
        2. every ink span is Patrick Hand or the WenKai fallback - no
           other face (Caveat included) may carry ink in a new paper;
        3. every ink span size is one of 17.5 / 13.0 / 11.0 pt (plus the
           12.5 pt fraction face) - nothing smaller, nothing between;
        4. the measured word gaps match the house spacing: the median gap
           between neighbouring ink words is (font space + extra advance)
           within +/- WORD_GAP_TOL_EM - this is the gate that catches a
           build that dropped the 0.12 em word spacing the user asked for;
        5. NO line of main-size ink chains a formula into numbers across
           an equals sign (one relation per line - house_style.
           chaining_violation); MCQ margin notes (13 pt) keep the older
           free treatment, exactly as the user asked;
        6. no banned character (em dash, en dash, colon, semicolon) in
           any ink span.

  --generator <make_solved_*.py>
      audits the GENERATOR source: the required guard markers must be
      present (identity asserts, mark totals, MCQ double lock, live row
      geometry, PRINTED snapshot + failing collision gate, collected
      PROBLEMS, banned-character lint, the in-build chaining lint,
      house-style constants imported) and the presentation constants it
      defines locally, if any, must EQUAL the house values.

Exit code 0 = compliant.  Anything else prints the findings and exits 1.
A paper that fails any gate does not get copied to public/papers/.

Usage:
  python3 scripts/audit/check_house_style.py --pdf download/wph11-2020-jan-solved.pdf
  python3 scripts/audit/check_house_style.py --generator scripts/paper-pipeline/make_solved_wph11_2020jan_v4.py
"""
import re
import statistics
import sys

sys.path.insert(0, '/home/z/my-project/scripts/paper-pipeline')
import house_style as HS  # noqa: E402

ALLOWED_SIZES = (HS.MAIN, HS.NOTE, HS.SSZ, HS.FRAC_SIZE)
SIZE_TOL = 0.05


def is_ink_span(sp):
    c = sp['color']
    r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
    return b - r > 40 and b - g > 25


def check_pdf(path):
    import fitz
    problems = []
    doc = fitz.open(path)

    # collect ink spans, and main-size ink lines (grouped by page + baseline)
    ink_spans = []
    lines = {}
    for pg in doc:
        for blk in pg.get_text('dict')['blocks']:
            for ln in blk.get('lines', []):
                for sp in ln['spans']:
                    if not sp['text'].strip() or not is_ink_span(sp):
                        continue
                    ink_spans.append((pg.number + 1, sp))
                    if abs(sp['size'] - HS.MAIN) < SIZE_TOL:
                        key = (pg.number, round(sp['origin'][1], 1))
                        lines.setdefault(key, []).append(sp)

    if not ink_spans:
        return ['no ink found - is this a solved paper?']

    # 1 + 2 + 3 + 6 - colour, fonts, sizes, banned chars
    for pno, sp in ink_spans:
        if sp['color'] != HS.INK_INT:
            problems.append('p%d ink span not %s (%#x) %r'
                            % (pno, HS.INK_HEX, sp['color'], sp['text'][:40]))
        fam = sp['font'].lower()
        if not any(ok in fam for ok in HS.FONT_FAMILIES_OK):
            problems.append('p%d ink span carried by non-house font %r: %r'
                            % (pno, sp['font'], sp['text'][:40]))
        if not any(abs(sp['size'] - s) < SIZE_TOL for s in ALLOWED_SIZES):
            problems.append('p%d ink span size %.1f pt is not a house size %s: %r'
                            % (pno, sp['size'], ALLOWED_SIZES, sp['text'][:40]))
        for ch in HS.BANNED_CHARS:
            if ch in sp['text']:
                problems.append('p%d banned character %r in ink %r'
                                % (pno, ch, sp['text'][:50]))

    # 4 - word spacing: median ink word gap per size class, in em
    gaps = {}
    for pg in doc:
        for blk in pg.get_text('rawdict')['blocks']:
            for ln in blk.get('lines', []):
                for sp in ln['spans']:
                    if not is_ink_span(sp):
                        continue
                    chars = sorted((ch for ch in sp['chars'] if ch['c'] != ' '),
                                   key=lambda ch: ch['bbox'][0])
                    for a, b in zip(chars, chars[1:]):
                        gap = b['bbox'][0] - a['bbox'][2]
                        if 0.5 < gap < 20:
                            gaps.setdefault(round(sp['size'], 1), []).append(
                                gap / sp['size'])
    try:
        import fitz as _f
        F = _f.Font(fontfile=HS.PATRICK_HAND_TTF)
        G = _f.Font(fontfile=HS.WENKAI_MEDIUM_TTF)
    except Exception as exc:  # the fonts must exist to compute the floor
        return problems + ['cannot load the house fonts: %s' % exc]
    for size, vals in sorted(gaps.items()):
        if len(vals) < 20:
            continue  # too few word boundaries on this size class to judge
        space_em = (F.text_length(' ', size) + G.text_length(' ', size)) / (2 * size)
        extra = HS.NWS_EM if abs(size - HS.NOTE) < SIZE_TOL else HS.WS_EM
        expected = space_em + extra
        median = statistics.median(vals)
        if abs(median - expected) > HS.WORD_GAP_TOL_EM:
            problems.append('word spacing drifted on %.1f pt ink: median gap '
                            '%.3f em, house spec %.3f em (+/- %.2f) - %s'
                            % (size, median, expected, HS.WORD_GAP_TOL_EM,
                               'too cramped' if median < expected else 'too loose'))

    # 5 - the one-relation-per-line lint on main-size ink lines
    for (pno, _y), sps in sorted(lines.items()):
        txt = ' '.join(sp['text'] for sp in sorted(sps, key=lambda s: s['bbox'][0]))
        bad = HS.chaining_violation(txt)
        if bad:
            problems.append('p%d chained equation in main ink %r - write the '
                            'relation on its own line, then repeat the subject '
                            'for the substitution' % (pno + 1, bad))

    return problems


def check_generator(path):
    problems = []
    with open(path) as fh:
        src = fh.read()

    for marker, why in HS.REQUIRED_GENERATOR_MARKERS:
        if marker not in src:
            problems.append('generator lacks %r (%s)' % (marker, why))

    # local presentation constants, if the generator defines any, must
    # equal the house values (importing house_style also satisfies this)
    for name, want in (('MAIN', HS.MAIN), ('NOTE', HS.NOTE), ('SSZ', HS.SSZ),
                       ('WS_EM', HS.WS_EM), ('NWS_EM', HS.NWS_EM),
                       ('NOTE_GAP', HS.NOTE_GAP), ('SUP_UP', HS.SUP_UP),
                       ('SUB_DN', HS.SUB_DN)):
        m = re.search(r'^%s\s*=\s*([0-9.]+)\s*(#.*)?$' % name, src, re.M)
        if m and abs(float(m.group(1)) - want) > 1e-9:
            problems.append('generator redefines %s = %s, house value is %s'
                            % (name, m.group(1), want))
    m = re.search(r'^INK\s*=\s*\(([^)]*)\)', src, re.M)
    if m:
        got = tuple(float(v) for v in m.group(1).split(','))
        if any(abs(a - b) > 1e-9 for a, b in zip(got, HS.INK_RGB)):
            problems.append('generator redefines INK = %s, house value is %s'
                            % (got, HS.INK_RGB))
    return problems


def main(argv):
    if len(argv) != 3 or argv[1] not in ('--pdf', '--generator'):
        print(__doc__)
        return 2
    mode, path = argv[1], argv[2]
    try:
        problems = check_pdf(path) if mode == '--pdf' else check_generator(path)
    except Exception as exc:
        print('HOUSE-STYLE GATE ERROR on %s: %s' % (path, exc))
        return 2
    if problems:
        print('HOUSE-STYLE GATE FAIL (%s): %d problems' % (path, len(problems)))
        for p in problems:
            print('  -', p)
        return 1
    print('HOUSE-STYLE GATE PASS (%s) - benchmark grade' % path)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
