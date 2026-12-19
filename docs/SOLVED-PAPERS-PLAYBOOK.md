# Solved Papers Playbook

How a solved paper is sourced, written, audited, published and protected in this
repository. Written so that a person with no memory of the original chats, or a
fresh AI session, can reproduce the same quality for any Edexcel IAL Physics unit
(or any other subject that follows the same paper format).

Operational content was verified against the repository on 2026-12-18. The
answer-writing rubric and status ledger were updated on 2026-12-19 from the
user's decisions of 2026-12-18/19. File names, constants and commands are
real, not remembered.

**THE STANDARD: WPH11/01 January 2020 (P60480A) layout, plus the rubric in
section 5.** On 2026-12-18 the user set the January 2020 solved paper as the
layout benchmark for every future paper - its presentation constants live in
`scripts/paper-pipeline/house_style.py` (the single source of truth) and the
gate `scripts/audit/check_house_style.py` enforces the presentation style
mechanically. The benchmark's own wording is NOT a source to copy (see
non-negotiable 9): it predates the rubric, used inline fractions, and even
contained sentences the mark scheme does not credit. The worked example of the
full current standard is the January 2020 linked revision on local branch
`feat/wph11-2020jan-linked` (not yet promoted or pushed; see section 11).
Every NEW or recreated paper must meet the layout benchmark AND the section 5
rubric. The older shipped papers keep their bytes (frozen archive,
non-negotiable 7); they are grandfathered until recreated, never exempt from
the archive gates.

If you are an AI or a new colleague reading this in a new session: read
`docs/COWORKER-HANDOVER.md` first for who did what, branch state and what is
not pushed, then read this whole file before touching anything, then open
`scripts/paper-pipeline/house_style.py` and a current generator/QA pair as
the worked example. `docs/agent/*.md` are the site assistant's tutor prompts,
not developer documentation; do not repurpose them.

---

## 0. The ten non-negotiables

1. **The official Pearson mark scheme is the only source of answers.** Never
   answer from memory, never "improve" an answer, never add a fact the mark
   scheme does not support. Every line of ink must trace back to a mark scheme
   point. The examiner report guides emphasis and structure only. See the
   full rubric in section 5.3.
2. **Zero third-party marks.** No watermark, stamp, URL, "downloaded from"
   banner, orphan fragment ("www", "com") or site name may survive in any PDF
   we ship. Text, image and vector stamps are all scanned for.
3. **The printed question paper layer is never altered.** The solved PDF must
   contain the original QP text word for word, page for page. Only an ink layer
   is added. This is proven by a word diff, not by eye.
4. **One ink colour, one house style - the January 2020 benchmark.** Dark pen
   blue `#142985`, Patrick Hand ink with WenKai Medium fallback, 17.5 pt main
   ink, 13 pt notes, 11 pt super/subscripts, word spacing +0.12 em (notes
   +0.10 em) - every constant comes from `scripts/paper-pipeline/house_style.py`
   and none may be redefined locally. No em dashes, no en dashes, no colons,
   no semicolons in the ink. Minus signs (`U+2212`) and number ranges are fine.
5. **The answer space is the printed dotted rows.** No extra pages, no loose
   sheets, no appended answer booklet, and the page count never grows. Fill
   the full row width only when space is genuinely tight. If an answer still
   runs out of rows, writing in the white space below the question is allowed
   (user, 2026-12-18), collision-checked against the printed text. Condense
   wording before dropping physics.
6. **Numbers are computed in code before they are written.** Every numeric
   value in the ink is asserted with Python at build time, including the
   rounded form that is actually printed.
7. **`public/papers/` is a frozen archive.** A shipped PDF is never edited in
   place by hand. A fix means: regenerate from the script, re-run the full QA
   chain, update `papers.lock.json`, commit with an explanation.
8. **One relation per line - never chain equalities.** `F = ma = 2 x 5 = 10`
   is banned everywhere (paper ink and tutor chat alike). The relation gets
   its own line and the substitution line repeats the subject: `F = ma`, then
   `F = 2 x 5 = 10 N` - only the line that lands a result may chain the
   arithmetic. Enforced in the build (lint on the main ink), on the shipped
   bytes (`check_house_style.py --pdf`) and in the tutor prompts
   (`docs/agent/METHOD.md`, section "One relation per line").
9. **Write every answer fresh from the mark scheme. Never copy or patch an
   existing solved paper.** Existing solved papers are mostly correct but not
   entirely mark-scheme-faithful, so copying inherits their slips (the
   January 2020 benchmark Q14 contained glue-mechanism sentences the mark
   scheme does not credit). Reuse an existing generator for geometry and
   machinery only: rows, boxes, tails, sketch coordinates, guards. Rewrite
   all answer text, including MCQ notes, from the mark scheme and examiner
   report.
10. **Plain linked candidate language, commas minimal.** Structure and link
    mark scheme points into an answer; never quote points in sequence. State
    implied steps that sit inside a point and end with the explicit
    conclusion. No fancy or unusual terminology unless the word is in the
    question paper, mark scheme or specification (write "the two graphs are
    the same line", never "coincide"). Commas only sometimes, never before
    "so"; audit the count in QA and justify every survivor. Fractions are
    always proper stacked fractions, never inline `a/b` or a division sign in
    main ink. Full rubric: section 5.3.

---

## 1. Map of the repository

| Path | What lives there |
| --- | --- |
| `public/papers/*.pdf` | The shipped solved papers (33 as of 2026-12-18). Served at `/papers/<file>` by Next.js. |
| `papers.lock.json` | sha256 + byte size of every shipped PDF. `"protected": true`. |
| `scripts/verify-papers.mjs` | Proves `public/papers` matches the lock byte for byte. CI runs this. |
| `scripts/update-papers-lock.mjs` | Rewrites the lock from disk. Use only when a new paper joins the archive or a rebuilt paper replaces a shipped file after a full QA pass. |
| `scripts/paper-pipeline/house_style.py` | THE HOUSE STYLE - the single source of truth for every presentation constant (ink, fonts, sizes, spacing, MCQ treatment) and the one-relation-per-line lint. Generators import from it; nothing redefines the constants. |
| `scripts/audit/check_house_style.py` | THE HOUSE-STYLE GATE - audits a solved PDF (colour, fonts, sizes, word spacing, one-relation-per-line, banned chars) and a generator source (required guard markers, no drifted constants) against the benchmark. A new paper that fails does not ship. |
| `src/lib/papers.ts` | The site registry: unit, variant, paper list, page count, marks. |
| `src/app/page.tsx`, `src/components/workspace/*` | UI. Reads `UNITS` from `src/lib/papers.ts`. No other data source. |
| `work/sources/` | Raw question papers and mark schemes used by generators (`*-qp.pdf`, `*-ms.pdf`, `*-er.pdf`). |
| `work/qp-archive/<unit>/` | Clean, watermark-free QP archive for a unit, plus `manifest.json`, `raw/`, contact sheet. |
| `work/<session>/` | Scratch crops and zoom renders for one paper (for example `work/june2017/`). |
| `download/` | Deliverables shown to the user (a copy of each solved PDF, the QP archive bundle). |
| `docs/SOLVED-PAPERS-PLAYBOOK.md` | This playbook: method and answer-writing rubric. |
| `docs/COWORKER-HANDOVER.md` | Who did what, branch map, decisions log, how to pick up work. Read first in a new session. |
| `docs/agent/*.md` | Site assistant tutor prompts loaded by `src/lib/assistant/agent-docs.ts`. NOT developer docs. |
| `public/qp/`, `public/ms/` | Frozen blank question papers and official mark schemes (33 each), locked in `qp.lock.json` / `ms.lock.json`. |
| `.github/workflows/verify-papers.yml` | Runs `node scripts/verify-papers.mjs` on push to `main` and on every PR. |

### Script families (naming convention)

| Prefix | Purpose | Example |
| --- | --- | --- |
| `download_<unit>_qps.py` | Bulk download of QPs for a unit with identity verification | `download_wph02_qps.py` |
| `fetch_ms_<unit>_<session>.py` | Fetch one official mark scheme with identity checks | `fetch_ms_wph02_2017june.py` |
| `audit_<unit>_raw.py` | Audit raw downloads (identity, stamps, page count) | `audit_wph02_raw.py` |
| `clean_<unit>_archive.py` | Remove stamps from raw QPs, word-diff proof, write manifest | `clean_wph02_archive.py` |
| `final_verify_<unit>.py` | Final archive audit + contact sheet | `final_verify_wph02.py` |
| `survey_<unit>_<session>.py` | Extract geometry: dotted rows, MCQ boxes, labels, draw offset | `survey_wph02_2017june.py` |
| `make_solved_<unit>_<session>.py` | The generator. Contains the answers. Writes the solved PDF. | `make_solved_wph11_2020jan_v4.py` (THE reference) |
| `qa_<unit>_<session>.py` | Content QA on the output: ink present, forbidden chars, expected phrases, row plan | `qa_wph11_2020jan_v4.py` |
| `verify_<unit>_<session>_qp_layer.py` | Word-for-word diff of the printed layer against the QP | `verify_wph11_2020jan_v4_qp_layer.py` |
| `pixel_audit_<unit>_<session>.py` | Raster checks: ink sits on the dots, crosses present, drawn graphics present, montage | `pixel_audit_wph11_2020jan_v4.py` |
| `lint_answer_style.py` | Banned punctuation + single ink colour, on source or `--pdf` | `lint_answer_style.py` |
| `check_house_style.py` | The benchmark gate, on a solved PDF (`--pdf`) or a generator source (`--generator`) | `scripts/audit/check_house_style.py` |
| `scan_watermark_remnants.py` | Exhaustive stamp scan (text, images, line art) on one PDF | takes a path argument |
| `audit_library_stamps.py` | The same scan across every PDF in `public/papers/` | no arguments |
| `remove_pmt_stamp.py`, `fix_wph02_2016june_stamp.py` | Surgical stamp removal on already-built files (repair tools) | |

Older generators exist for WPH01, WPH11, WPH12, 6PH01 and 2020 to 2023
sessions. They follow the same method but predate the house-style gate and
some of the later guards; their shipped PDFs stay frozen in the archive.
The WPH11 January 2020 generator (`make_solved_wph11_2020jan_v4.py`) is the
reference implementation of the standard.

---

## 2. Environment

- Python 3 with PyMuPDF 1.26.x (`import fitz`), numpy, Pillow, requests.
- House ink fonts: Patrick Hand at
  `scripts/paper-pipeline/fonts/PatrickHand-Regular.ttf` (committed to the
  repo, the benchmark ink) and LXGW WenKai Medium at
  `/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Medium.ttf` (system,
  per-character fallback for the glyphs Patrick Hand lacks). Ink text uses
  Patrick Hand; Greek letters, superscript minus and prop-to fall back to
  WenKai Medium. Check `house_style.py` for the paths - generators import
  them, never hardcode them.
- Node 20+ and bun for the site. `soffice` and `pdftoppm` only if you need to
  render outside PyMuPDF.
- All scripts use absolute paths under `/home/z/my-project/` and are run from
  the project root (`cd /home/z/my-project && python3 scripts/<area>/<name>.py`).
  That path is the GLM sandbox root. In Muse's clone
  (`~/workspace/sol-papers-work/repo`) a symlink `/home/z/my-project` points
  at the clone, a venv outside the repo provides PyMuPDF, and WenKai fonts are
  symlinked into the system font path, so GLM-era hardcoded paths run
  unchanged. See `docs/COWORKER-HANDOVER.md` for environment differences.
  Local dev preview runs on `127.0.0.1:3000`; a production build inside
  Muse's sandbox fails only on fetching Google Fonts.
  Layout: `scripts/` root holds app/deploy infra and the shared `qa_common.py`;
  `scripts/paper-pipeline/` holds per-paper production scripts and
  `house_style.py`; `scripts/audit/` holds library-wide gates;
  `scripts/archive/` holds one-off exploration scripts kept for provenance.
  See `scripts/README.md`.

Check quickly:

```bash
cd /home/z/my-project
python3 -c "import fitz, numpy, PIL, requests; print(fitz.VersionBind)"
ls scripts/paper-pipeline/fonts/          # PatrickHand-Regular.ttf must be here
ls /usr/share/fonts/truetype/lxgw-wenkai/
node scripts/verify-papers.mjs             # must print OK for every paper
python3 scripts/audit/check_house_style.py --pdf public/papers/wph11-2020-jan-solved.pdf
```

---

## 3. Phase A: acquire the sources

### 3.1 Source ranking

1. **Pearson official** (`qualifications.pearson.com`). Authoritative. Mark
   schemes live under a predictable path:
   `https://qualifications.pearson.com/content/dam/pdf/International%20Advanced%20Level/Physics/2013/Exam%20materials/<CODE>_01_rms_<YYYYMMDD>.pdf`
   where the date is the publication date, not the exam date (June 2017 WPH02 MS
   is `WPH02_01_rms_20170816.pdf`).
2. **XtremePapers** (`papers.xtremepape.rs`). Open, no stamp on the IAL
   physics files we used. Directory naming varies between `2017 Jun` and
   `2017 June`, so try both. Patterns:
   - QP: `https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/<YYYY> <Mon>/Question-paper/Questionpaper-Unit<N>%28<CODE>%29-<Month><Year>.pdf`
   - MS: `https://papers.xtremepape.rs/Edexcel/Advanced%20Level/Physics/<YYYY> <Mon>/Mark-scheme/Markscheme-Unit<N>%28<CODE>%29-<Month><Year>.pdf`
   - Try both `June2017` and `Jun2017` suffixes.
3. **pastpaperhub mirror** (workers.dev). Used for two WPH02 QPs when
   XtremePapers lacked them.
4. **PMT** (`physicsandmathstutor.com`). Last resort only. PMT files carry a
   "pmt" corner stamp that must be removed and re-scanned. One WPH02 QP
   (Oct 2018) came from PMT and happened to carry no stamp.

Always send a desktop User-Agent and pace requests (2 to 3 s between tries).

### 3.2 Identity verification before a file is accepted

A download is rejected unless the text of the PDF proves what it is. For a QP:

- the unit code (`WPH02`) and paper code (`WPH02/01`) appear
- "Physics at Work" (unit title) appears
- the exam date string appears (for example `Thursday 8 June 2017`)
- `The total mark for this paper is 80`
- `TOTAL FOR SECTION A = 10 MARKS` and `TOTAL FOR SECTION B = 70 MARKS`
- it is not a mark scheme (`Write your name here` present on a QP, absent on an MS)
- page count equals the expected booklet length

For a mark scheme:

- `Mark Scheme (Results)`
- `Summer 2017` (or the session string)
- `WPH02`, `Physics at Work`
- the internal code `WPH02_01_MS_1706` (format `<CODE>_01_MS_<YYMM>`)

Both the fetch scripts and the generators `assert` these, so a wrong file
cannot flow into a build.

### 3.3 Stamp classes and how they are removed

| Class | Where | Detection | Removal |
| --- | --- | --- | --- |
| Text stamp, whole URL | top band, `y0 < 50` | span text matches a domain or `www.` | redact the span with `images=PDF_REDACT_IMAGE_NONE`, `graphics=PDF_REDACT_LINE_ART_NONE`, `text=PDF_REDACT_TEXT_REMOVE` |
| Orphan fragments (`www`, `com`) | top band | stripped span text in the token set | same, pad 1.5 pt |
| Image banner ("Downloaded from: shawonnotes.com", 320x56 px) | top corners | image bbox with `y0 < 50`, `y1 < 60`, `20 < h < 45`, `w > 100` | redact the image rect with `images=PDF_REDACT_IMAGE_REMOVE` |
| PMT corner stamp | top margin, `y0 <= 110` | span text contains `pmt` | redact text only; abort if any non-stamp span intersects the rect |
| Vector outline URL stamp (XtremePapers) | bottom band, every page | `scripts/audit/scan_vector_stamps.py`: light grey stroke (all channels 0.72 to 0.88, spread 0.03) or 60+ path items in a rect under 300 x 25 pt in the band. No text layer, no image, so the text and image scans above are blind to it. | Since the 2026-11-29 PDFium incident, never remove this stamp with `apply_redactions`: the call rebuilds every touched page content stream and the rebuilt streams render in MuPDF and poppler but PDFium drops parts of the text (a cover can look erased in Chrome while every PyMuPDF check passes). The removal tool is now `scripts/audit/fix_pdfium_p1_surgery.py`: rebuild from the pre-repair backup and delete the stamp operator span (`/Rxx gs ... 0.800781 G <252 subpaths> S`) from the raw stream bytes, leaving every other byte identical. The span count per page must equal the stamp cluster count from `get_drawings`, and q/Q balance, word streams, pixel confinement and the PDFium word gate are all asserted. |

Rules for every redaction:

- Never redact with `images=REMOVE` unless the target is an image. Pearson
  figures, margin strips and MCQ box borders are vector or image content and
  will be destroyed.
- Pad by 1.5 to 2 pt, no more.
- Save atomically (`file.tmp` then `os.replace`).
- After saving, re-open and re-scan for tokens. A partial removal that leaves
  `www` and `com` behind is exactly the bug that hit WPH02 June 2016.
- Word-diff the cleaned file against the raw original. Every dropped word must
  be a stamp token; any added word or unexpected drop fails the file.

### 3.4 Where files go

```
work/sources/<code>-<year>-<season>-qp.pdf     raw or cleaned QP used by a generator
work/sources/<code>-<year>-<season>-ms.pdf     official mark scheme
work/sources/<code>-<year>-<season>-er.pdf     examiner report (fetch it; emphasis/structure guidance)
work/qp-archive/<unit>/<code>-<year>-<season>.pdf   cleaned archive copy
work/qp-archive/<unit>/raw/...                     untouched originals
work/qp-archive/<unit>/manifest.json               sha256 raw and clean, stamps removed, verdict
```

Season tokens are `jan`, `june`, `oct` in file names. A June series from 2018
onward may carry a May cover date. That is how Pearson printed it, not an error.
Fetch the examiner report for the exact sitting as part of Phase A. It is not
an answer source, but it decides emphasis: which points candidates miss, which
confusions cost marks, which method is simplest. If no report exists, proceed
from the mark scheme alone and flag the gap in the delivery report.

---

## 4. Phase B: survey the question paper geometry

Never trust coordinates from a previous paper. Run a survey script for the
exact QP you are about to solve. `scripts/paper-pipeline/survey_wph02_2017june.py` is the
template. It prints, per page:

- **dotted answer rows**: spans whose text is at least 60 to 80 percent dots and
  at least 8 characters long; record `origin.y` to 2 decimals, plus x0 and x1
- **MCQ boxes**: vector drawings with width and height between 7.5 and 10.5 pt;
  record `(x0, y0)`
- **question and part labels**: `11`, `12`, `(a)`, `(b)`, `(i)`, `(ii)` with
  their x0 and y0, so you can map rows to parts
- **draw-space offset**: insert a probe string at (50, 50) on a scratch copy,
  read back its origin, and compute `DX = 50 - origin.x`, `DY = 50 - origin.y`.
  PyMuPDF writes text slightly off the requested point on some PDFs; every
  `insert_text` call in the generator adds `DX`/`DY`. Abort if the offset is
  implausible (more than 60 pt).

Also render crops of every diagram you will have to draw on (circuit, graph,
ray diagram). Read the images yourself before drawing anything. For each such
diagram, check the mark scheme first (see 5.3): if the MS contains the drawing,
the crop from the MS wins over hand drawing. Record axis
calibration for graphs as `X0, XS, Y0, YS` in page points.

The PRESENTATION constants (ink colour, fonts, sizes, spacing, baselines, MCQ
cross geometry) are NOT per-paper findings - they come from
`scripts/paper-pipeline/house_style.py` and a generator imports them:

```python
import house_style as HS
from house_style import (BASELINE_UP, MAIN, MCQ_CENTRE_OFF, MCQ_CROSS_HALF,
                         MCQ_CROSS_WIDTH, NOTE, NOTE_BASELINE_UP, NOTE_GAP,
                         NWS_EM, PATRICK_HAND_TTF as PAT, SSZ, SUB_DN,
                         SUP_UP, TAIL_BASELINE_UP,
                         WENKAI_MEDIUM_TTF as WKMED, WS_EM,
                         chaining_violation)
```

What IS per-paper and must always be surveyed fresh: the dotted-row origins,
the tail rows, the MCQ box rects, the right margin (`RIGHT`, 551.0 on the
benchmark), the draw-space offset. Never copy a `ROWS` table from another
paper (see the lessons in section 10).

Typical benchmark values (reference only, always import them):
row pitch about 28.2 pt, main ink 17.5 pt, notes 13.0 pt with 17.0 pt leading,
super/subscripts 11.0 pt, baseline 2.2 pt above the row origin, word spacing
+0.12 em (+0.10 em notes), MCQ cross half-length 2.6 pt at line width 1.45,
ink colour `(0.078, 0.161, 0.522)` = `#142985`.

---

## 5. Phase C: write the answers

### 5.1 Build the mark map first

Open the MS, extract its text, and transcribe into the generator:

```python
MARKS = {11: 5, 12: 6, 13: 10, 14: 11, 15: 10, 16: 12, 17: 6, 18: 10}
assert sum(MARKS.values()) == 70 and sum(MARKS.values()) + 10 == 80
assert MARKS[11] == 1 + 1 + 3          # part marks from the MS
MS_MCQ = {1: 'A', 2: 'C', 3: 'A', 4: 'D', 5: 'B', 6: 'A', 7: 'C', 8: 'A', 9: 'A', 10: 'A'}
```

If the parts do not add up to the question total, or the totals do not add up
to 80, stop. You have misread the MS.

### 5.2 Compute every number in code

```python
_t12 = (2 * 0.10) / 340.0
assert abs(_t12 - 5.88235e-4) < 1e-8 and round(_t12 * 1e4, 1) == 5.9
```

The second assertion checks the rounded value that will actually be printed.
For graph questions, extract the plotted crosses from the PDF, fit the line in
code, and assert the intercept and gradient fall inside the mark scheme's
accepted window before drawing the line (see the Q14(c) block in the June 2017
generator).

### 5.3 The answer-writing rubric (settled 2026-12-18/19)

This rubric is the standard every new or recreated paper is judged against.
It was settled by the user across the June 2020 and January 2020 recreations.
Layout experiments that conflict with it were explored and rejected (see
section 10); do not reopen them without the user asking.

#### 5.3.1 Fresh from the mark scheme, never copied

- Write every answer fresh from the official mark scheme indicative points,
  with the examiner report for emphasis and structure. Build a mark-by-mark
  ledger first: part, marks, indicative points, acceptable alternatives,
  reject notes.
- Never copy or patch wording from an existing solved paper, including the
  January 2020 benchmark. Existing solved papers are mostly correct but not
  entirely mark-scheme-faithful. Reuse an existing generator only for
  geometry and machinery (rows, boxes, tails, sketch coordinates, guards,
  fraction rendering). Rewrite all answer text, including MCQ notes, from
  the mark scheme key and the reasons wrong options fail.
- Invent nothing. Leave out mechanisms, values and conclusions the mark
  scheme does not credit. Where the mark scheme gives alternatives, choose
  one clean route, or show both only when surplus rows allow and the
  structure makes the alternative obvious.

#### 5.3.2 Structure and link; state what the mark scheme implies

Faithful does not mean quoting. A mark scheme makes the physics hard to
understand and does not always state everything directly. A solved paper
makes the same credited physics clear, linked and complete.

- Structure the points in the order the physics builds and link them with
  conjunctions: so, but, because, then, therefore.
- State implied steps that sit inside a mark scheme point. That is linkage,
  not invention. Worked example, January 2020 Q13(c). Mark scheme: centre of
  gravity not above the shelf, or line of action of weight does not pass
  through the shelf; net clockwise moment, or no anticlockwise moment to
  balance moment of weight. Solved answer:

  > The centre of gravity is not above the shelf so the line of action of
  > weight does not pass through the shelf. Weight creates a clockwise
  > moment but there is no anticlockwise moment to balance clockwise moment
  > of weight. Therefore, there is a net clockwise moment. So the book falls
  > and does not remain on the shelf.

  "Weight creates a clockwise moment" and "the book falls" are not printed
  in the mark scheme. They sit inside its points and the question, so the
  answer states them.
- **Bridge big jumps (user teaching, 2026-12-19).** Mark schemes skip
  steps and move on. Most of the time Edexcel skips one or two crucial
  steps, and sometimes the jump is big. We cannot break down every
  question, but where the jump is big, add a line or two of bridging
  working so students can grasp how the mark scheme got there. Bridging
  shows the route between credited points; it does not add new physics,
  new values or conclusions the mark scheme does not credit, and it must
  still fit the rows without squeezing out marking points. Worked
  example, January 2020 Q16(a)(i): the mark scheme jumps straight to
  `h = ½ a t²` (in ink, a stacked fraction) without showing where it came
  from. The bridge is short: at maximum height `v = 0`, so from
  `v = u + a t` we get `u = -a t`; putting that into
  `s = u t + ½ a t²` gives `s = -½ a t²`, and with `a = -g` this is
  `s = ½ g t²`. One or two of those lines in the answer turn a leap into
  a route a student can follow. Flagged: the current January 2020 linked
  revision states `h = half g t²` in its Q16(a)(i) check note with no
  derivation, so it is a candidate for a bridging fix when that paper is
  next touched. Do not silently rewrite it under this rule alone.
- End with the explicit conclusion wherever the question asks to assess,
  explain, show or compare. Compare the result with the condition in words.
- Keep distinct properties or stages separate so each mark can be seen to
  land. Never let one sentence blur two marking points into ambiguity.

#### 5.3.3 Plain candidate language only

- No weird terminology or fancy words in most cases. A level marking is
  murky water: a word an examiner might not credit can cost the mark, and
  that assumption is not affordable. Example: never write that two graphs
  "coincide"; write "the two graphs are the same line".
- A technical word is safe only when it appears in the question paper, the
  mark scheme or the specification (laminar, gradient, limit of
  proportionality, displaced, upthrust). Everything else is plain everyday
  English a top candidate would write.
- Use the mark scheme's own vocabulary for the physics. If the mark scheme
  says "ions in the lattice vibrate with greater amplitude", write that, not
  a paraphrase that drifts.
- Audit the ink for fancy words before delivery and list words checked with
  their verdict (removed, or kept because in QP/MS/spec or plain English).

#### 5.3.4 Commas minimal, only sometimes

- Commas are used only sometimes, where clarity genuinely needs one. The
  pattern "Therefore, ..." or "Overall, ..." is fine. Never put a comma
  before "so". Excessive commas are a fault, not a style.
- Prefer short declarative sentences and conjunctions for linkage. Restructure
  a sentence to not need a comma rather than deleting the comma and leaving
  broken grammar.
- **Sentence rhythm (user tip, 2026-12-19).** Short sentences are the base,
  but do not write repeatedly in identical short sentences; a run of them
  looks awkward and stilted. Vary the length. Join up or link two points or
  sentences with a conjunction (and, so, but, because, then, therefore)
  where the physics genuinely links them, carefully and sensibly. Joining
  must never blur which marking point is which, and must not smuggle in
  fancy words or a comma before "so". When in doubt, keep the points
  separate; when the link is the reasoning, write it as one flowing
  sentence.
- Audit the comma count across all ink in QA (generator assert plus content
  QA). Report the total and justify every surviving comma. Reference point:
  the January 2020 linked revision carries 2 commas in the whole paper.
  Papers written before this rule are flagged, not silently grandfathered.

#### 5.3.5 Six-mark explain answers: staged paragraphs

- Stage the answer into short paragraphs in mark scheme order, one marking
  point per short sentence, with one blank dotted row between stages.
  Distinct properties stay in separate stages (stiffness, strength and
  toughness are three stages, not one sentence).
- Anchor each stage to its event or graph section. Open and close with the
  points the examiner report says candidates miss (for example initial
  acceleration and lower final terminal velocity in June 2020 Q14).
- Use conjunctions for linkage marks. Commas follow 5.3.4: minimal, only
  sometimes.
- Spend surplus rows on paragraph gaps first. If rows are tight, drop gaps
  before dropping content; use white space below the question only when the
  answer still does not fit, and flag it.
- A six-mark calculation keeps calculation layout with plain lead-in
  sentences. Staging is for explain answers.

#### 5.3.6 Fractions always stacked

- Every genuine fraction is drawn as a proper stacked fraction: numerator
  over a rule over denominator, 12.5 pt segments (`FRAC_SIZE`). Never write
  inline `a/b` and never use a division sign in main ink. QA asserts no
  inline division survives.
- Margin notes are plain text, so they say "divided by" or "half" in words.
- Units keep superscript form (`m s-1` with a raised -1), not fractions.
  Quantity-over-unit axis labels keep the printed convention.
- Check fraction height inside the row pitch and denominator superscripts
  clearing the rule at gate 9. Rewrap the answer if a fraction collides;
  never shrink below house sizes and never drop physics.

#### 5.3.7 Layout on the rows

- One printed dotted row equals one line of ink. Start at `x = 45`, baseline
  at `row_y - BASELINE_UP` (2.2 pt). Never write the same row twice
  (`ink_line` asserts this).
- **One idea per row.** A row carries one statement or one equation, never
  two statements squeezed together. Surplus dotted rows are spread into the
  answer so the argument breathes. Leave breathing room at the right of
  most lines, roughly one or two words. Fill the full width only when space
  is genuinely tight. Where a page has no spare row, the wording gives up a
  word or two, never the physics.
- Each line is a complete clause that ends where the row ends, except staged
  six-mark paragraphs, which wrap inside their stage.
- **One relation per line (non-negotiable 8).** A formula and its numbers
  never share an equals sign. `F = ma = 2 x 5 = 10` is banned; write `F = ma`
  on one row and `F = 2 x 5 = 10 N` on the next, repeating the subject. Only
  the line that lands a result may chain the arithmetic. The build lints the
  main ink (`chaining_violation`) and the shipped bytes are linted again by
  `check_house_style.py --pdf`. MCQ margin notes keep the free treatment.
- Show working for calculations: relation row, substitution row with units,
  result. State the final answer in the tail box and as the last working
  row, rounded as the mark scheme asks.
- MCQ: a cross in the box (double locked, see 5.4) plus a 2 to 3 sentence
  note in the right-hand margin (`note_at`, 13 pt, 17 pt leading) linking
  the reason to the key and saying why the nearest wrong option fails.
  Notes follow the same plain-language and comma rules. **Every MCQ note
  carries a real explanation, always** (user rule, 2026-12-19): the
  student writes nothing for that mark, so the note exists purely to
  teach. Never leave a note bald ("X is the yield point so D is correct")
  because space or a spacing gate is tight; find wording and placement
  that fits.
- **Drawing answers: when a question asks the candidate to draw or complete
  a diagram, do not hand-draw it from scratch if the mark scheme contains
  that drawing. Crop the drawing out of the official mark scheme PDF, clean
  its background if needed, and place the crop into the answer space with
  `page.insert_image(clip=...)`, registered in `INKRECTS`. Only if the mark
  scheme has no drawing for that part do you draw it yourself with
  `draw_line` / `draw_circle`.** Exception proven in June 2020: when the
  mark scheme drawing merely duplicates the printed QP diagram, draw blue
  ink on the printed diagram following the mark scheme shape instead of
  pasting a black raster over it, and flag the judgement call. Never include
  a mark scheme footer in a crop. Every placement is asserted inside the
  answer area with no overlap of printed text, boxes or other ink.
- Answer length: roughly one row per mark, then spread into surplus rows.
  Leave unused rows blank. Never fill a row just because it exists.
- Diagram ink uses the same ink colour, white-filled circles for meters, and
  every drawn rectangle is registered in `INKRECTS` so later text cannot
  collide with it.

#### 5.3.8 Pupil route and mark-scheme conventions (June 2021 lessons)

June 2021 passed every mechanical gate twice while still containing
faults a pupil would trip on. The gates check form; they do not check
whether a student can follow the route. Correct is the floor, not the
standard: the product is an answer a pupil can learn the route from.
Most of the faults below are one class wearing different clothes:
**result stated, route missing.** User rules, 2026-12-19.

- **Symbolic equation before values.** State the relation in symbols
  first, then substitute, then result. A calculation that starts
  abruptly with numbers leaves the student unable to see what structure
  to copy. Example, June 2021 Q11(b): write total momentum before equals
  total momentum after in symbols (`m1 u1 + m2 u2 = (m1 + m2) v`) before
  the carriage masses and speeds appear.
- **Substitution behind every derived value.** Formula plus result is not
  enough. If a total is a sum, show the sum; if two objects contribute
  separately, show both terms; if a quantity is dropped or set to zero,
  say so before it disappears; if a division or rearrangement produces
  the number, show it. June 2021 Q11(c) stated initial and final kinetic
  energy with no substitutions; the same class hid in Q11(a)/(b), Q12,
  Q13(b)(ii) and Q16. Ordinary calculator arithmetic after a shown
  substitution needs no further bridging.
- **Printed substitution reproduces the printed result.** A pupil typing
  the substitution in must land on the result written. If a rounded
  intermediate would not reproduce the mark-scheme value, carry guard
  digits in the substitution and assert the rounding in code. Never fudge
  a substitution to match an answer (June 2021 Q14(a), Q11(c)).
- **One coherent route.** Never calculate a quantity and then abandon it
  for a shortcut; the pupil cannot tell which route earns the marks.
  Choose the route that makes the mark scheme points recognisable and
  follow it through (June 2021 Q13(b)(ii)).
- **Definitions complete, symbols introduced.** Carry every mark-scheme
  qualifier in a definition (terminal velocity is the constant maximum
  velocity *through liquid*; dropping the qualifier risks the mark).
  Introduce every symbol and derived quantity before use: radius from
  diameter, resultant force with drag zero stated, and so on.
- **Graph and diagram ink exact.** Gradient triangles and guide lines sit
  exactly on the printed line and a data point, never floating above the
  line they claim to measure (June 2021 Q18(c)(ii)).
- **Labels and pronouns unambiguous.** Stage labels must not collide with
  the question's own terminology (never "Stage 1/2/3" in a question about
  spacecraft stages). Conclusions name their referent; no ambiguous "it"
  where two readings are possible.
- **Signs follow the mark scheme. Never put a minus sign on an answer
  when the mark scheme gives a magnitude; it is a big risk.** State the
  size and say the direction or decrease in words, exactly as the mark
  scheme does. Audit every signed answer against the mark scheme sign
  convention before delivery.
- **Tails follow the mark scheme exactly: value, rounding and sign.**
  The mark scheme rounding is deliberate and a known mark-losing trap.
  Never align a tail to the working's extra digits, even when working
  and tail then look inconsistent; matching the examiner is the lesson.
- **Hostile whole-paper audit before delivery, as standard.** Not when
  the user catches something. Read the finished paper question by
  question as a pupil and as an examiner: symbolic equation present,
  substitution behind every value, printed arithmetic reproduces, one
  route, definitions complete, symbols introduced, graph ink on the
  line, labels and pronouns clear, signs and tails as the mark scheme,
  MCQ notes all explained, conclusions explicit. Read changed pages at
  full size after any fix, because row shifts strand conclusions.

#### 5.3.9 Examiner-evidence checks (cross-year research, 2026-12-19)

Research across 6PH01, WPH01 and WPH11 QP/MS/ER eras: the mark scheme
is not a model answer, and candidates lose marks most often by answering
a neighbouring question or disobeying silent MS annotations. Adopted
checks, in user-ranked order:

- **Annotation audit, per question.** List and obey every MS annotation:
  underlined essential words present in ink, bold **and** meaning both
  parts required, dependent marks, ignore and do-not-accept wording,
  acceptable ranges, error-carried-forward item by item.
- **Exact-question anchor (extremely important).** The answer names the
  exact object, stage and direction asked about, and applies the law to
  these forces in this situation, never merely restating it. Wrong
  object, stage or direction is the commonest candidate fault across
  eras; we must be careful too.
- **Command word, light check.** Final line performs the act asked:
  describe is observations without reasons, explain is reasoning,
  deduce/evaluate/assess ends in a judgement, suggest is a plausible
  proposal. Do not pad describe/state answers with explanation.
- **Show-that anti-fudge.** Delete the target value: an extra
  significant figure must emerge forwards (4.53 for a 4.5 target).
  Working that only works because the answer was known gets rewritten.
  Tails still follow the MS exactly.
- **Discriminating qualifier.** The one word carrying a definition mark
  (*appears* to act, *after removal*, *total*, laminar *flow*) is present
  and not buried.
- **Graph and diagram method.** Gradient is a tangent triangle, not a
  point ratio; area is the exact bounded region; axes in the order
  asked; labels specific; construction shown; no extra forces drawn,
  since examiners penalise them.
- **Final-line audit.** Formalising existing practice: last line checked
  separately from arithmetic for quantity, unit, sign, comparison and
  direction.
- **Margin mark ticks: experimental, next paper only.** Trial where
  each mark lands; user verdict before it becomes standard. Watch
  clutter and any implication our wording is the only credited wording.
- **Trap flags: occasionally.** Evidence-based warning in the white
  space below the question, never on answer lines, visually separate
  from ink so pupils do not copy flag language into answers.
- **Recovery map: rejected.** No ecf rescue map in ink or report.

#### 5.3.10 Rubric checklist (run before QA)

| Check | Pass condition |
| --- | --- |
| Fresh | Every sentence traces to a mark scheme point; nothing copied from an existing solved paper |
| Linked | Points structured with conjunctions; implied steps stated; explicit conclusion present |
| Bridging | Big mark-scheme jumps bridged with a line or two of route working; no new physics added; small steps not broken down everywhere |
| Plain | No fancy word outside QP/MS/spec vocabulary; audit list written |
| Commas | Count audited; zero before "so"; every survivor justified |
| Rhythm | Sentence length varied; no run of identical short sentences; linked points joined carefully without blurring marks |
| Six-mark | Staged paragraphs, blank row between stages, properties separate, examiner-report emphasis covered |
| Fractions | All stacked; zero inline division in main ink |
| Layout | Clause per row, surplus spread, right breathing room, one relation per line |
| Numbers | Every value asserted in code with printed rounding; MCQ double lock |
| Route | Symbolic equation before values; substitution behind every derived value; no result stated with route missing |
| Arithmetic | Every printed substitution reproduces its printed result when typed in; guard digits where needed |
| Coherence | One route per answer; nothing calculated then abandoned; definitions carry all MS qualifiers; every symbol introduced |
| Ink on graphs | Triangles and guides exactly on the line and a data point; labels do not collide with question terms; no ambiguous pronouns |
| Signs and tails | No minus where MS gives magnitude; direction in words; tails match MS value, rounding and sign exactly |
| MCQ notes | Every note explains the reasoning; none left bald for space |
| Hostile audit | Whole paper read question by question as pupil and examiner before delivery; changed pages read full size |
| Annotations | Every MS annotation listed and obeyed: underlined words in ink, bold and, dependent marks, do-not-accept, ranges, ecf |
| Exact question | Object, stage and direction as asked; law applied to this situation, not merely restated |
| Command word | Final line performs the act asked; describe/state unpadded (light check) |
| Show-that | Target deleted, extra sig fig emerges forwards; tail still MS |
| Qualifier | Discriminating definition word present and visible |
| Graph method | Tangent gradient, exact area region, axis order, specific labels, no extra forces |
| Final line | Quantity, unit, sign, comparison and direction checked separately from arithmetic |
| Ticks and traps | Mark ticks experimental next paper only; trap flags occasionally, white space below question, never on lines |

### 5.4 MCQ double lock

1. The generator checks that every option box it will cross exists in the live
   PDF at the expected `(x0, y0)`.
2. The generator asserts that the letters it crossed, in order, equal the
   letters transcribed from the MS.
3. The pixel audit later confirms blue pixels at each crossed box centre.

### 5.5 Guard rails inside the generator

- `_guard_text` rejects `U+2014`, `U+2013`, `:` and `;` in any ink string.
- Every character is checked for a glyph in Patrick Hand first, then WenKai
  Medium (the per-character fallback); a missing glyph in BOTH is collected in
  `PROBLEMS`.
- `check_width` flags any line whose right end passes `RIGHT` - collected in
  `PROBLEMS`, and `PROBLEMS` now FAILS the build (`SystemExit`) before the
  file can be saved as valid.
- The collision gate compares every ink span's VISIBLE rect (0.82 em above
  the baseline to 0.32 em below - the font bbox carries generous leading)
  against the printed text spans snapshotted BEFORE any ink was drawn, and
  FAILS the build on any overlap.
- The one-relation-per-line lint (`house_style.chaining_violation`) runs on
  every main-size ink line inside the build and fails it on a chained
  equation.
- `live_rows` / `HARD_ROWS` verify every dotted row the ink anchors to exists
  in the live PDF; `live_boxes` + the MS letters verify every MCQ box.
- `ROWS_USED` refuses to write a row twice.
- After saving: the QA chain runs (section 6), including
  `check_house_style.py --pdf` on the shipped bytes.

Superscripts and subscripts are separate segments (`sup('8')`, `sub('k')`),
drawn at 11.0 pt, raised 6.6 pt or lowered 5.2 pt. Square roots are drawn as
the `U+221A` glyph plus a drawn vinculum line; fractions are drawn as two
12.5 pt segments with a rule between them.

---

## 6. Phase D: the QA chain (all gates must pass, in this order)

Run from `/home/z/my-project`. Substitute the paper's script names.

| # | Gate | Command | What it proves |
| --- | --- | --- | --- |
| 1 | Generator asserts | `python3 scripts/paper-pipeline/make_solved_<unit>_<session>.py` | identity of QP and MS, mark totals, every number, every row exists, no collisions (failing gate), no chained equations (failing gate), no positioning problems (failing gate), no forbidden characters |
| 2 | Content QA | `python3 scripts/paper-pipeline/qa_<unit>_<session>.py` | enough ink spans, no banned punctuation, every expected answer phrase present, row usage equals the plan, MCQ note blocks count, comma audit (total reported, zero before "so", survivors justified), fancy-word audit, zero inline division in main ink |
| 3 | Printed layer identity | `python3 scripts/paper-pipeline/verify_<unit>_<session>_qp_layer.py` | the QP words on every page are identical to the original, ink excluded |
| 4 | House-style gate | `python3 scripts/audit/check_house_style.py --pdf download/<file>-solved.pdf` and `--generator scripts/paper-pipeline/make_solved_<...>.py` | the shipped bytes AND the generator match the January 2020 benchmark: one ink colour, house fonts only, house sizes, word spacing intact, no chained equations, banned characters absent, guard markers present |
| 5 | Style lint | `python3 scripts/audit/lint_answer_style.py --pdf download/<file>-solved.pdf` | every ink span is exactly `#142985`, no banned punctuation |
| 6 | Stamp scan | `python3 scripts/audit/scan_watermark_remnants.py download/<file>-solved.pdf` and `python3 scripts/audit/audit_library_stamps.py` | zero text, image and line-art stamp findings; the whole library stays clean |
| 6b | Vector stamp scan | `python3 scripts/audit/scan_vector_stamps.py` | zero vector-outline stamp findings in the library and the QP archive. Text and image scans cannot see this class (found the hard way on 2026-11-29, see section 8). Never skip it. |
| 6c | PDFium word gate | `python3 scripts/audit/pdfium_word_gate.py /home/z/my-project/public/papers` | every MuPDF word that paints ink also paints in PDFium (the Chrome/Edge/Android engine the reader's browser actually uses). MuPDF and poppler can both render a page that PDFium refuses to paint. See section 8, second incident. Accepted baseline flags: `wph02-2017-june` 5 en dashes on p13, `wph02-2018-oct` 2 `ground` labels, `wph02-2019-june` 10 multiplication signs, all inherent in the raw Pearson sources (verify against `work/qp-archive/wph02/raw/` before accepting). |
| 7 | Pixel audit | `python3 scripts/paper-pipeline/pixel_audit_<unit>_<session>.py` | ink bottom sits within -1.5 to 3.0 pt of the dots on every sampled row, all MCQ crosses present in blue, all drawn graphics present, writes a montage |
| 8 | Metadata | `python3 scripts/paper-pipeline/sweep_page1_and_meta.py` | no site name in PDF metadata or XMP, page 1 corner is clean |
| 9 | Visual check | render every page at low resolution and look | no overlap, no text running off the row, no missing glyph boxes, diagrams land on the right wires or axes |

Gate 9 is mandatory and cannot be automated away. Read the montage first, then
each page. Look specifically at: the MCQ pages (notes must not touch boxes or
question text), every diagram you drew on, the last page (dangling text), and
the boxed final answers.

A paper that fails any gate does not get copied to `public/papers/`.

Known gate gap, recorded 2026-12-19: `check_house_style.py` enforces
presentation (colour, fonts, sizes, spacing, chaining, banned characters)
but does not yet enforce the section 5.3 wording rubric (comma audit,
fancy-word audit, stacked-fraction semantics, fresh-from-MS). Those are
asserted in each new generator and its content QA instead. Adding them to
the house gate is future work; do not weaken existing gates to compensate.

---

## 7. Phase E: promote and publish (only on the user's word)

Promotion into `public/papers/` and any push happen only when the user says
so. Never push anything to `main` without asking. Development happens on a
local branch; the deliverable PDF is shown to the user first with gate
evidence. When the user approves publishing, the route is a branch and pull
request for review, never a direct push to `main` by an agent. The steps
below describe the mechanics once approval exists.

### 7.1 File placement and naming

```
public/papers/<code>-<year>-<season>-solved.pdf
```

Lower case code, four digit year, `jan` / `june` / `oct`, hyphens, no spaces.
Examples: `wph02-2017-june-solved.pdf`, `wph11-2023-oct-solved.pdf`,
`6ph01-2016-june-solved.pdf`. The generator writes the deliverable to
`download/` and copies the same bytes to `public/papers/`.

### 7.2 Register the paper in the site

Edit `src/lib/papers.ts`. Find the unit by `index`, the variant by `code`, and
add one entry at the front of `papers` (newest first):

```ts
{ code: 'WPH02/01', session: 'June 2017', href: '/papers/wph02-2017-june-solved.pdf', pages: 24, marks: 80 },
```

`pages` must equal the real PDF page count (read it with PyMuPDF, do not guess).
`marks` is 80 for every paper in this library. Update the comment line
"Frozen archive. N solved papers" to the new count. Nothing else in the UI
needs changing; `TOTAL_PAPERS` is derived.

### 7.3 Lock the archive

```bash
node scripts/update-papers-lock.mjs   # rewrites papers.lock.json from disk
node scripts/verify-papers.mjs        # must print OK for all papers
```

`update-papers-lock.mjs` is the only sanctioned way to change the lock, and
only immediately after a new paper has passed every gate. Never run it to make
a drift warning go away.

### 7.4 Build and check in the browser

```bash
bun run lint
bun run build
bun run dev            # http://localhost:3000
```

Open the site, switch to the unit, open the new paper in the preview viewer,
page through it, and use the batch download once. Confirm the file that is
served has the same sha256 as the lock:

```bash
curl -s http://localhost:3000/papers/<file> | sha256sum
```

### 7.5 Commit and deploy

```bash
git add public/papers/<file> papers.lock.json src/lib/papers.ts \
        scripts/paper-pipeline/make_solved_<...>.py scripts/paper-pipeline/qa_<...>.py \
        scripts/paper-pipeline/verify_<...>_qp_layer.py scripts/paper-pipeline/pixel_audit_<...>.py \
        scripts/paper-pipeline/survey_<...>.py scripts/paper-pipeline/fetch_ms_<...>.py
git commit -m "Add WPH02 June 2017 solved paper (P48424A), lock and registry"
# Push the branch and open a pull request ONLY when the user asks.
# Never push to main directly.
```

Merging to `main` triggers `.github/workflows/verify-papers.yml`, which runs
`verify-papers.mjs` and fails the build on any drift. Production deploy is the
platform build (`.zscripts/build.sh`: `bun install`, `bun run build`,
standalone output, `public/` copied into the bundle, Caddy on port 81 proxying
to the Next.js server on 3000, started by `.zscripts/start.sh`). There is no
manual upload step and nothing to do on a server.

After deploy, fetch the live PDF once and compare its sha256 with the lock.

### 7.6 Git gotcha

The PDFs in `public/papers/` have the executable bit set, so `git status` shows
them as modified even when the bytes are identical (`old mode 100644 / new mode
100755`). Confirm with `git diff <file>`: if only the mode line appears, the
content is untouched. Either `chmod 644` them before committing or set
`git config core.fileMode false`. Never "fix" this by re-running the lock.

---

## 8. Fixing a mistake in a shipped paper

The archive is frozen, but a real error must still be corrected. Procedure:

1. Back up the current file to `work/<paper>-backup.pdf`.
2. Fix the generator (or write a surgical repair script for stamp issues, as in
   `fix_wph02_2016june_stamp.py`), never the PDF by hand in an editor.
3. Re-run the entire QA chain, gates 1 to 9.
4. `node scripts/update-papers-lock.mjs`, then `verify-papers.mjs`.
5. Commit the PDF, the lock, the generator and the QA scripts together, with a
   message that says what was wrong and how it was found.
6. Note the incident in the paper's archive README if it affects provenance.

Known incidents so far:

- WPH02 June 2016 shipped with 48 orphan `www` / `com` spans after a partial
  stamp removal. Found by the library-wide stamp audit, fixed by redacting
  exactly those spans, proven by a word diff showing no other change.
- 2026-11-29, the invisible stamp. Every page of `wph01-2014-jan-solved.pdf`
  and `wph02-2018-jan-solved.pdf` carried `https://xtremepape.rs/` as light
  grey vector outlines at the bottom left, inherited from the XtremePapers
  QP source. It had no text layer and no image object, so every text and
  image scan in every QA chain had passed while the stamp stayed visible in
  every rendered page. It was found by eye, on page 1 of the January 2018
  paper. `scripts/audit/scan_vector_stamps.py` now sweeps the class, and
  `scripts/audit/fix_xtreme_vector_stamp.py` removed it from 20 files (2 shipped
  papers, 8 archive QPs and their download mirrors) with word stream, pixel
  bounding box and signature proofs per file. Lock updated, incident noted
  in the archive manifest. Raw originals are untouched. Lesson: a render
  and a look at page corners is part of the visual gate, and gate 6b is not
  optional.
- 2026-11-29, the erased front page. The redaction used in the vector stamp
  removal rewrites every touched page content stream. The rewritten streams
  paint correctly in MuPDF and poppler, which is all the QA chain looked at,
  but PDFium, the engine inside Chrome, Edge and Android, refuses to paint
  parts of the text: the WPH02 2018 covers came out as empty boxes with every
  word gone, and ink-page base streams of the June 2018 solved paper lost
  whole question lines (398 words across the file). Found by the reader
  reporting a blank front page; proven by rendering with `pypdfium2` and
  isolating the fault to the rewritten streams (swapping only the page 1
  stream bytes for the pre-repair backup restored PDFium while every other
  object stayed). Repaired by rebuilding ten files from `work/backup/` with
  the stamp operator span deleted from the raw streams
  (`scripts/audit/fix_pdfium_p1_surgery.py`, extended to find every stamp page,
  not just pages whose state ops match one syntax) and by restoring every
  base stream of `wph02-2018-june-solved.pdf` from the repaired QP with the
  ink streams kept and renamed xobjects re-aliased
  (`scripts/audit/fix_pdfium_restore_streams.py`). Lock and manifests recomputed.
  New permanent gates: 6c `scripts/audit/pdfium_word_gate.py` (every MuPDF word
  must paint in PDFium; the ink-ratio sweep `scripts/audit/pdfium_health_sweep.py`
  alone is not sufficient, it hid the partial text loss). The stamp surgery
  cross-validates span count against `get_drawings` cluster count per page,
  which is what caught that the first anchor-based pass had left 96 stamps
  behind on pages whose state ops differed. Lesson: the QA chain must render
  with the engine the reader actually uses, never only with the engine that
  wrote the file, and a build step that "just appends" must be re-verified
  for stream rewrites it may cause indirectly.

Accepted PDFium quirks, inherent in the raw Pearson sources and left alone
(verify against `work/qp-archive/wph02/raw/` before touching anything):
`wph02-2017-june` p13 five en dashes paint lighter in PDFium,
`wph02-2018-oct` p16 to p17 two `ground` labels (white on black) measure
differently, `wph02-2019-june` ten multiplication signs do not paint in
PDFium at all. All three reproduce identically in the untouched raw files.

---

## 9. Reproducing this for a new unit or subject

1. **Collect sources.** Write `download_<unit>_qps.py` from the WPH02 template.
   Change the unit number in the URL pattern, the `SESSIONS` list and the
   identity strings ("Unit 3", the unit title). Run it. Every file must verify.
2. **Audit and clean.** Copy `audit_<unit>_raw.py`, `clean_<unit>_archive.py`
   and `final_verify_<unit>.py`; change the unit code, the session table and
   the identity regex. Run in that order. Write the archive README with the
   source chain for every file.
3. **Fetch one MS** with `fetch_ms_<unit>_<session>.py` adapted to the unit.
4. **Survey** the QP with a copied `survey_` script. Read the output and the
   diagram crops.
5. **Write the generator** by copying a current generator for machinery only
   (house_style import, helpers, guards, fraction rendering, save block).
   Replace `SRC`, `MSF`, `OUT`, identity asserts, `MARKS`, `MS_MCQ`, every
   numeric block, `ROWS`, `TAIL_ROWS`, `MCQ`, graph and diagram blocks, and
   every `ink_line` / `tail_write` / `note_at` call. Answer text is written
   fresh from the mark scheme per section 5.3, never copied from the copied
   generator or any existing solved paper.
6. **Write the QA scripts** by copying `qa_`, `verify_*_qp_layer` and
   `pixel_audit_`. Replace the `must_have` phrase list with phrases from your
   new ink, the `plan` row counts, `SAMPLE_ROWS`, `TAILS`, `MCQ_BOXES` and
   `GRAPHICS`.
7. **Run gates 1 to 9.** Do not skip gate 9.
8. **Publish** per section 7.

What carries over unchanged: the ten non-negotiables, the section 5.3 rubric, the helper functions,
the forbidden-character set, the ink colour, the row-based layout, the MCQ
double lock, the lock-file discipline. What always changes: every coordinate,
every number, every phrase.

---

## 10. Lessons learned (read before trusting anything)

- Partial stamp removal is worse than no removal. Always re-scan for orphan
  tokens after redaction, and word-diff against the raw file.
- Text stamps, image stamps and vector stamps need different redaction flags.
  Using `images=REMOVE` for a text stamp destroys figures.
- `BLANK PAGE` markers in 2019 Pearson booklets are original. Do not delete.
- June series from 2018 onward show a May cover date. That is correct.
- The draw-space offset differs per PDF. Probe it every time.
- Row pitch and margins differ between units and years. Never copy `ROWS`
  from another paper.
- The obvious MCQ answer is sometimes wrong. The MS letter is the answer; the
  explanation is written to justify it.
- A mark scheme's "accept" and "reject" notes decide which alternative wording
  is safe. Read the full MS box, not just the first line.
- Do not let the explanation creep past the printed rows. The student needs
  the answer to fit the booklet they will write in.
- Superscripts are separate text segments. Writing `10^8` as one string
  produces a literal caret and fails the glyph and style checks.
- After any change to the site registry, re-check `TOTAL_PAPERS` on the home
  page. A stale count means the entry was added to the wrong variant.
- For draw-the-diagram questions the mark scheme itself usually carries a
  worked drawing with annotation. Cropping it is faster, safer and more
  accurate than reconstructing it from its description. Hand drawing is the
  fallback, not the default.
- Never trust a render from the library that produced the PDF. MuPDF wrote
  the streams, MuPDF reads them happily, and the reader's Chrome showed an
  erased cover. Gate 6c renders every shipped paper with PDFium and compares
  word by word against MuPDF. Run it after every PDF mutation, including
  builds that only append ink streams: the save step rewrites more than you
  think.
- PyMuPDF `apply_redactions` and stream-touching build steps rewrite page
  content streams. A rewritten stream is a new document with a new bug
  surface. Prefer deleting exact operator spans from raw stream bytes
  (atomic, byte-precise, provable) over any API call that rebuilds a page.
- When a repair tool finds "the stamp on some pages", prove it found ALL of
  them: cross-validate the operator spans per page against the drawing
  clusters per page. The first pass of the 2026-11-29 surgery matched one
  syntax (state ops `10 w 10 M` before the grey stroke) and silently left 96
  stamps on pages that spelled the same stamp differently.
- A rule the user approved by eye is not a rule enforced in code. The
  one-relation-per-line rule was believed to hold across the whole approved
  January 2020 paper until the chaining lint ran on it (2026-12-18): one line
  out of the whole paper read `m = rho V = 2000 x 1.5 x 10^-4 = 0.30 kg`,
  fusing the formula into the numbers - exactly the pattern the user had
  banned. The lint caught it, the line was re-wrapped (`m = rho V`, then
  `m = 2000 x 1.5 x 10^-4 = 0.30 kg`), and the paper was rebuilt through the
  full gate chain. Lesson: every style rule becomes a failing gate, not a
  memory, the moment it is decided.

- Copying an existing solved paper inherits its slips. The January 2020
  benchmark was mostly correct but not mark-scheme-faithful (glue-mechanism
  sentences in Q14, inline fractions, 65 commas). Patching it produced a
  paper that looked right and still carried the faults. Every recreation is
  written fresh from the mark scheme; existing generators supply geometry
  only. (User correction, 2026-12-18.)
- Layout experiments explored and rejected, June 2020 v3 to v5
  (2026-12-18): full-width prose wrapping felt suffocating on six-markers
  and wordy answers; hybrid staged paragraphs and adaptive wrap width were
  better but still not the standard. Final decision: benchmark clause-per-row
  layout everywhere, staged paragraphs for six-mark explain answers only,
  right breathing room, full width only when tight. Branches
  `feat/wph11-2020june-v3-fullwidth`, `-v4-hybrid`, `-v5-adaptive` keep the
  evidence. Do not relitigate without the user asking.
- Fancy words are a marking risk, not a style preference. "Coincide" for two
  graphs being the same line may or may not be credited; the assumption is
  unaffordable. Plain candidate language, or words from the QP/MS/spec only.
- One benchmark-grade paper per session is the comfortable pace. Two only
  when same unit with clean pre-verified sources. Speed loses to fidelity
  every time; there is no batch mode.

### Known discrepancies (resolved 2026-11-28)

The archive README had two wrong exam-date rows. Both were confirmed against
the QP cover text and corrected on 2026-11-28:

- June 2017 row said "Wednesday 7 June 2017"; the QP reads
  "Thursday 8 June 2017" (asserted by the generator and QA script).
- January 2018 row said "Tuesday 10 January 2018"; the QP reads
  "Thursday 18 January 2018" (asserted by the generator and QA script).

Lesson: the README was written from memory during bulk archiving. Always take
the exam date from the QP cover text assertion, never from the README.

### Scanner false positives to expect (added 2026-11-28)

`scan_watermark_remnants.py` flags ordinary words that contain marker
substrings ("Paper Reference" and "TOTAL FOR PAPER" match "paper", any text
with "opposite" matches "site"). Original Pearson photographs that reach into
the top band also appear as image findings, and the printed corner crop marks
appear as lineart findings. Baseline for a clean WPH02 build is roughly 200
lineart findings plus a handful of those text hits. The real stamp test is
STAMP_TOKENS (www, com, dynamicpapers, pmt, ...) as standalone spans, which
must find nothing. One URL text is authentic Pearson content and stays:
WPH11 Oct 2023 page 6 credits a NASA photograph inside the original QP layer.
`scan_vector_stamps.py` ignores original band content because the outlined
Pearson footer wordmark peaks at 32 items per cluster and outlined header
letterforms at 23, both far under the 60 item threshold, and neither uses a
light grey stroke. `sweep_page1_and_meta.py` can report `xmp flagged: True`
on a file whose XMP carries a base64 encoded thumbnail, because the letters
pmt can occur inside base64 by chance (wph01-2015-jan-solved.pdf). That is
not a stamp, nothing is rendered, leave the file alone.

---

## 11. Current state and status ledger (2026-12-19)

### Shipped archive (on `main`, live)

- 33 solved papers in `public/papers/`, all matching `papers.lock.json`;
  33 blank QPs in `public/qp/` and 33 mark schemes in `public/ms/`, locked
  likewise. Registry `src/lib/papers.ts` agrees.
  - WPH11 (new spec Unit 1): Jan 2020, Jun 2020, Jan 2022, Jun 2023, Oct 2023
  - WPH01 (old spec Unit 1): Jan/Jun 2014 to 2019 plus Oct 2017, Oct 2018 (14)
  - 6PH01 (GCE Unit 1): Jun 2016
  - WPH12 (new spec Unit 2): Jan 2020, Jun 2020, Jan 2021, Jun 2021
  - WPH02 (old spec Unit 2): Jan/Jun 2015 to 2019 (9)
- All shipped papers predate the section 5.3 rubric and are grandfathered
  until recreated. Plan: update all Unit 1 papers first, one per session,
  then expand to more IAL subjects and IGCSE. Launch and business model come
  after development; do not push launch planning ahead of the named work.

### Recreated, NOT promoted, NOT pushed (awaiting the user's word)

| Paper | Local branch | Deliverable | State |
| --- | --- | --- | --- |
| WPH11 June 2020 | `feat/wph11-2020june-final` (`d15cbd5`) | `download/wph11-2020-june-solved-final.pdf` | Benchmark layout, stacked fractions, Q14 staged. Written fresh from MS. Predates comma rule: 46 commas outside Q14, flagged for a possible comma pass. All nine gates pass. |
| WPH11 January 2020 | `feat/wph11-2020jan-linked` (`f85812f`) | `download/wph11-2020-jan-solved-linked.pdf` | Full current rubric: fresh from MS, linked plain language, staged Q14, stacked fractions, 2 commas total. All nine gates pass. Worked example of the standard. |

Neither file is in `public/papers/`, neither lock is updated for them, and
nothing has been pushed. Promotion and publishing happen only on the user's
word (section 7). Superseded experiment branches (`-v2` to `-v5` June 2020,
`-final` and `-rewrite` January 2020) are kept as evidence; do not build on
them. Full branch map: `docs/COWORKER-HANDOVER.md`.

### Historical build notes

- WPH02 QP archive: 14 clean papers, 2014 Jan to 2019 Jun, in
  `work/qp-archive/wph02/` with manifest, raw originals and contact sheet.
  On 2026-11-29 the hidden XtremePapers vector URL stamp was removed from 8
  of them (see section 8) and their `clean_sha256` values in the manifest
  were recomputed. Later the same day seven of them (2014 jan, 2015 jan,
  2015 june, 2016 jan, 2018 jan, 2018 june, 2019 june) were rebuilt from
  `work/backup/` for the PDFium incident, with the stamp operator span
  deleted from every page (the first pass had left it on pages whose state
  ops differed); `clean_sha256` recomputed again.
- Most recent build: WPH02 January 2018 (P51630A), 28 pages, generator
  `scripts/paper-pipeline/make_solved_wph02_2018jan.py`, all gates passed. First build under
  the crop-from-mark-scheme drawing rule (no draw questions in this paper, and
  the MS carries no drawings, so nothing was cropped or hand drawn). The
  shipped file was repaired twice on 2026-11-29: first the vector stamp
  incident, then the PDFium incident (rebuilt from `work/backup/` with
  surgical stream edits, PDFium word gate clean).
- Most recent build: WPH02 June 2018 (P51634A), 28 pages, generator
  `scripts/paper-pipeline/make_solved_wph02_2018june.py`, all eight gates passed. No draw
  questions in this paper and the MS carries no drawings, so nothing was
  cropped or hand drawn. This paper has nine structured questions (11 to 19),
  not the usual eight, and its 18(a)(ii) show-that target (about 300 ohm)
  disagrees with its own mark scheme answer (270 ohm), which the examiner
  report explicitly blesses as the correct calculation, see section 8.
  Its base streams were restored from the repaired QP on 2026-11-29 for the
  PDFium incident (the build save had rewritten them; ink streams kept,
  renamed xobjects re-aliased), PDFium word gate clean.
- Most recent build: WPH02 January 2016 (P46952A), 24 pages, generator
  `scripts/paper-pipeline/make_solved_wph02_2016jan.py`, all eight gates passed, built
  2026-11-30. The MS (publications code IA043310, 14 pages) carries no
  WPH02_01 internal token, so January MS identity is proven from the cover
  strings plus the publications code. This is the first paper to exercise
  the crop-from-mark-scheme rule end to end: the 12(a) thermistor I-V curve
  exists in the MS as a raster image with its own axes, so the generator
  extracts the curve strokes from that bitmap (axes, arrowheads and I/V
  labels removed, per-column mean, longest-contiguous-run filter per
  quadrant), asserts the two mark points on the extracted geometry (spans
  both quadrants, rises with p.d., point-symmetric about the origin within
  6 px) and maps the points onto the printed QP axes at scale 1.43. The
  14(b)(ii) second energy level (-3.03 eV) is drawn directly, the MS having
  no drawing for it. The Jan 2016 MS was fetched by
  `scripts/paper-pipeline/fetch_ms_wph02_2016jan.py` (XtremePapers, sha256 ad87e0ce…);
  the blank QP is the repaired archive copy (clean_sha256 df652176…),
  staged as-is by `scripts/paper-pipeline/stage_qp_library.py`.
- Most recent build: WPH02 June 2019 (P51605A), 28 pages, generator
  `scripts/paper-pipeline/make_solved_wph02_2019june.py`, all eight gates passed, built
  2026-12-05. Sources re-acquired in a fresh sandbox (`work/` had been lost):
  the MS is the Pearson official file WPH02_01_rms_20190815.pdf (13 pages),
  the QP came from PMT (last-resort source, XtremePapers has no June 2019
  WPH02) and its single shared 86-byte `(PMT)Tj` Form XObject was zeroed by
  `scripts/paper-pipeline/clean_wph02_2019june_pmt.py` (word diff drops only 28 PMT tokens).
  The paper has eight structured questions (11 to 18), two BLANK PAGE
  originals (p16, p20) and a printed source credit on p15
  (spiff.rit.edu, original Pearson content, left in place). One draw
  question, 17(c)(ii), whose drawing the MS does not carry: the refracted
  ray at the plastic-liquid interface is drawn from the printed geometry
  (incidence 52.24 degrees from the live hypotenuse, refraction 65.40
  degrees, away from the normal, with arrowhead and dashed normal). New
  guard added to the generator: notes are checked against printed
  full-width rules (strokes wider than 80 pt, thinner than 2.5 pt) after
  the Q1 note was found crossing the rule under its Total line by eye.
  18(b)(ii) reads the graph curve start live (4.86 V, written as 4.9 V)
  and asserts the MS windows. Note the printed show-that target is
  "about 1100 ohm", not 1000; the QP text layer carries Caesar-shifted
  runs, so given values must be confirmed by render, not extraction.
- Recreation 2026-12-06: WPH02 June 2016 (P46651A), 24 pages, generator
  `scripts/paper-pipeline/make_solved_wph02_2016june.py`, all eight gates passed. The ink had
  drifted into paraphrase and own terminology (semicircular wavefronts,
  "band gap", "extinction", "judged by eye", a 589 nm monochromatic comment
  the MS does not carry), and the shipped file no longer matched the script at
  all. Every line was rewritten in the mark scheme's own vocabulary; maths
  questions keep only brief working context. The QP source was switched to the
  clean archive copy (sha256 equals the locked blank QP) because the stale
  source still carried the 48 orphan www / com spans, and the generator now
  asserts zero orphan spans before inking. New QA scripts
  `verify_wph02_2016june_qp_layer.py` and `pixel_audit_wph02_2016june.py`
  close the gap the old build had left. Archive README date row corrected to
  Thursday 9 June 2016 (QP cover assertion).
- Next candidates: WPH02 Oct 2017, Oct 2018, Jan 2019,
  Jun 2019 (QPs already archived), then the earlier WPH02 sessions.
- Blank question paper library (2026-11-29): `public/qp/` holds the unsolved
  counterpart of every solved paper, frozen in `qp.lock.json` and verified by
  `node scripts/verify-qp.mjs` (CI runs it after verify-papers). Staged and
  treated by `scripts/paper-pipeline/stage_qp_library.py`, which also runs the battery:
  page count equal to the solved paper, zero stamp tokens, zero vector-stamp
  clusters, pdfium ink ratio >= 0.85, non-blank page 1. Three treatments were
  needed: vector-stamp surgery on `wph01-2014-jan` (raw stream span deletion),
  PMT logo form emptying on `wph01-2019-june` (each 86-byte `(PMT)Tj` Form
  XObject zeroed, word-diff plus corner pixel-diff proofs), and ink-stream
  stripping for `wph11-2023-june` (whose source QP never existed on disk; the
  blank was derived from the solved file by dropping every Contents stream
  carrying `/wkM`, `/wkR` or the ink blue, with an exact text-span word-diff
  against the solved file). Note the PMT print base paints `.08 .16 .52 RG`
  of its own, so blue pixels alone prove nothing there; classify streams, not
  colours. The reader toggle (PdfViewer `mode` + `onModeChange`,
  PreviewModal `PreviewShell`) preloads both documents and preserves the
  current page across swaps; S swaps, F toggles full screen practice mode,
  first Esc leaves practice mode, second closes the dialog.
- Mark scheme library (2026-12-08, extended same day): `public/ms/` now holds
  33 Edexcel-published mark schemes (18 when first written) — every old-spec Unit 2 (WPH02) solved
  paper plus every new-spec Unit 1 (WPH11) and Unit 2 (WPH12) paper —
  frozen in `ms.lock.json` and verified by `node scripts/verify-ms.mjs`.
  The WPH02 set was sourced with `scripts/paper-pipeline/download_wph02_ms.py`: the
  redesigned papers.xtremepape.rs serves its index through
  `index.php?dirpath=...` (directory listings 403; a `+` in a dirpath must
  pass through raw because PHP decodes it to a space), and each session's
  `Mark-scheme/` folder carries `Markscheme-Unit2(WPH02)-<Month><Year>.pdf`.
  Every WPH02 download is identity-checked with PyMuPDF (WPH02 + "Mark
  Scheme" on the cover, session month or "Summer" on June covers — June MS
  covers say Summer, not June — and never a question paper). June 2017 came
  from Pearson's own qualifications site (`WPH02_01_rms_20170816.pdf`)
  because the archive folder lists only 3 of its mark schemes; June 2016
  uses the user-supplied official PDF (whitespace-only text diff against
  the archive copy). The new-spec set (5 × WPH11, 4 × WPH12) was sourced
  with `scripts/paper-pipeline/download_wph_ms.py` from the same archive, pinned per
  session by the Pearson publication code on the cover (`WPH12_01_2106_MS`
  and friends; the January 2020 papers carry a year-only code,
  `WPH11_01_MS_2020`). June 2020 was never sat — the pandemic postponed
  those papers into the October 2020 sitting — so the June 2020 entries are
  marked by the October 2020 publications (`WPH11_01_2010_MS` /
  `WPH12_01_2010_MS`), the very documents the solved-paper generators
  cite; the pairing is proven by content (the MS works the exact question
  values of the frozen QP, e.g. the 12 kΩ + 55 kΩ voltmeter line, and
  `scripts/audit/crosscheck_wph_ms.py` + `scripts/audit/scan_wph_ms_stamps.py` gate
  every file). The reader grows a third mode: the BLANK/SOLVED capsule
  becomes BLANK/SOLVED/MS when `paper.ms` exists, the mark scheme renders
  its own page list (own page count and ratio, no ink layer, Annotate
  button and A-key disabled), and a search jump from MS mode returns to
  the solved paper first, print follows the active mode. /ms/ URLs join
  the checksum cache-busting like /papers/ and /qp/.
- View switching and side by side (2026-12-08): switching between blank,
  solved and the mark scheme keeps the reading place — solved and blank
  (the same pages) keep the exact scroll, and the mark scheme keeps its
  own remembered place: the first look carries the reader's current page
  across, clamped to the mark scheme's own length, and coming back
  returns to where it was left. The split toggle joins a second reference
  pane next to the practice pane — any two of blank, solved and the mark
  scheme together, each scrolling on its own, with the pane's document
  choice and scroll surviving close/reopen.

---

## 12. Handover prompt for a new session

Read `docs/COWORKER-HANDOVER.md`. It is the handover: who did what, branch
map, decisions log, environment differences, open questions, and the exact
steps to pick up the next paper. Keep it and this playbook updated in the
same commit as any rule change, so GLM, Muse, or any human colleague can
continue without confusion.

- Reader UX polish (2026-11-29): the dialog header no longer carries the
  "solved paper · pages · marks · press S to swap" caption (removed in both
  modes; the toolbar pills and button titles carry the mode instead). New
  reader controls: ArrowLeft/ArrowRight and PageUp/PageDown step pages,
  Home/End jump, the page counter doubles as a jump box (Enter commits,
  Esc cancels), +/- zoom, 0 or a click on the percentage resets, ctrl/cmd +
  wheel zooms (120 ms cooldown), and zoom changes are scroll-anchored so the
  reading line stays on the same content. Keyboard shortcuts are ignored
  while typing in the jump box. Verified in-browser: S swap keeps page,
  scroll and zoom pixel-identical at page 10 of WPH02 Jan 2017.
- Workstation resilience (2026-11-29): dev.sh now ignores SIGHUP (the whole
  bun/next tree survives terminal and session recycling), takes a
  single-instance supervisor lock (.zscripts/supervisor.lock) so two
  supervisors can never pkill-war each other's server, and the watchdog
  checks every 10 s with a restart after ~30 s of downtime. A duplicate
  dev.sh invocation exits immediately instead of fighting.
