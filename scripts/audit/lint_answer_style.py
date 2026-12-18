#!/usr/bin/env python3
"""Style lint for solved-paper generators and output PDFs.

Bans the 'AI slop' patterns in newly written answer text:
  * em dash / en dash used as punctuation (minus signs are fine)
  * colons in answer prose
  * semicolons in answer prose

Usage:
  python3 lint_answer_style.py scripts/make_solved_oct2023.py
  python3 lint_answer_style.py --pdf download/wph11-2023-oct-solved.pdf

Exit code 1 = problems found. Minus signs (\u2212, \u2013 in numbers/units) are
allowed, so en dashes adjacent to a digit or between digits are ignored.
"""
import re
import sys

MINUS_OK = re.compile(r'\u2013\s*\d|\d\s*\u2013')  # en dash touching a digit = minus

# the ONE ink colour for everything (dark blue #142985, user's choice)
EXPECTED_INK = 0x142985

def is_punct_dash(text, ch):
    for m in re.finditer(re.escape(ch), text):
        s, e = m.start(), m.end()
        before = text[s-1:s]
        after = text[e:e+1]
        if ch == '\u2013' and (before.isdigit() or after.isdigit()):
            continue  # minus sign in a number/unit
        return True
    return False

def check_text(text, where, problems):
    if is_punct_dash(text, '\u2014'):
        problems.append(f'{where}: em dash in text -> {text.strip()[:90]!r}')
    if is_punct_dash(text, '\u2013'):
        problems.append(f'{where}: en dash as punctuation -> {text.strip()[:90]!r}')
    if ':' in text:
        problems.append(f'{where}: colon in text -> {text.strip()[:90]!r}')
    if ';' in text:
        problems.append(f'{where}: semicolon in text -> {text.strip()[:90]!r}')

def lint_pdf(path):
    import fitz
    doc = fitz.open(path)
    problems = []
    for i, page in enumerate(doc, 1):
        # printed QP text uses 6.2pt Arial; our ink is >= 8pt, so check each span
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    # only ink layer spans (LXGW WenKai, Caveat, Patrick Hand); printed QP text is allowed
                    _fn = sp['font'].lower()
                    if 'wk' not in _fn and 'wenkai' not in _fn and 'cav' not in _fn and 'pat' not in _fn:
                        continue
                    # ALL ink must be the ONE dark blue colour
                    if sp['color'] != EXPECTED_INK:
                        problems.append(
                            f'page {i}: ink not dark blue (color=#{sp["color"]:06x}) -> {sp["text"].strip()[:60]!r}')
                    check_text(sp['text'], f'page {i}', problems)
    return problems

def lint_source(path):
    src = open(path, encoding='utf8').read()
    problems = []
    for i, line in enumerate(src.splitlines(), 1):
        code = line.split('#', 1)[0]
        for m in re.finditer(r"'([^']*)'|\"([^\"]*)\"", code):
            text = m.group(1) or m.group(2) or ''
            if len(text) < 3:
                continue
            # skip python identifiers/paths/format strings
            if re.fullmatch(r'[A-Za-z0-9_./\\-]+', text):
                continue
            check_text(text, f'{path}:{i}', problems)
    return problems

if __name__ == '__main__':
    args = sys.argv[1:]
    problems = []
    if '--pdf' in args:
        problems = lint_pdf(args[args.index('--pdf') + 1])
    else:
        for a in args:
            problems += lint_source(a)
    if problems:
        print(f'FAIL  {len(problems)} style problems')
        for p in problems:
            print(' ', p)
        sys.exit(1)
    print('PASS  no banned punctuation in answer text')
