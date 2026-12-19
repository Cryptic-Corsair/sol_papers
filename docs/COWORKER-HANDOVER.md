# Coworker Handover

For GLM, Muse, and any human or agent picking up this project. The user
develops this site with more than one AI coworker in more than one
environment. This file is how we avoid confusing each other: who did what,
what state everything is in, what was decided and why, and how to continue.

Read this first in a new session. Then read
`docs/SOLVED-PAPERS-PLAYBOOK.md` for method and the answer-writing rubric.
`docs/agent/*.md` are the site assistant's tutor prompts, not developer
documentation. Do not repurpose them.

Last updated: 2026-12-19, by Muse, promoted to `main` on the user's
explicit instruction (see GLM notice below).

## Vercel Analytics — 2026-12-19

`@vercel/analytics` is installed and `<Analytics />` (from
`@vercel/analytics/next`) renders in the root layout
(`src/app/layout.tsx`). Code alone does not switch it on: **enable Web
Analytics in the Vercel dashboard** for this project (Project → Analytics
→ Enable), then deploy. Data appears in the dashboard after the first
visits to the deployed site.

## GLM: read this first — 2026-12-19 promotion to main

On the user's explicit instruction, Muse integrated eleven ticked solved
papers onto `main` (on top of the user's `308e731`), replacing previous
versions and deleting superseded ones. The site now ships **39 papers**.

Replaced in `public/papers/` (old ink gone, same URLs, cache-busted by lock
checksum): WPH11 Jan 2020, June 2020, Jan 2022; WPH01 Jan 2014 (now 27
pages, matching its cleaned QP) and June 2014. Their QP/MS in
`public/qp/` and `public/ms/` were replaced with watermark-cleaned sources
where they differed (2014 pair, Jan 2022 MS).

New papers added with QP/MS and registry entries: 6PH01 Jan 2011; WPH11
Jan 2021, June 2021, June 2022, Oct 2022, Jan 2023.

Deleted as superseded previous versions: the Jan 2020 `final` and `rewrite`
generator/QA/pixel/verify scripts and the June 2020 `v2` script set. Do not
resurrect them; the `linked`/`final` generators named in the branch map
below are the only current ones. Unrelated papers (Unit 2, other WPH01/6PH01)
were not touched.

All eleven carry the margin-tick standard the user approved ("game
changer"): small blue ticks at x 541.5-548.5 pt in the right margin where
each Section B mark lands, exactly 70 per paper, no MCQ ticks, clear of
the border. Trap flags appear only occasionally, in white space below a
question, never on answer lines.

### The recipe (full detail in the playbook)

`docs/SOLVED-PAPERS-PLAYBOOK.md` sections 5.3.8 and 5.3.9 are canonical.
In short: write fresh from the mark scheme, never copy an existing solved
paper; examiner report for emphasis only; plain linked candidate language,
no fancy terminology; commas near-zero and never before "so"; symbolic
equation before substitution, every derived value with its substitution,
printed substitution must reproduce printed result; bridge big MS jumps
with route-only working; never a minus sign where the MS gives a magnitude;
side tail follows the MS exactly in value, rounding and sign; every MCQ
margin note carries a real explanation; stacked fractions only; staged
six-mark explains; contextual gap rows. Examiner-evidence checks: annotation
audit (underlined words, bold **and**, dependent marks, do-not-accept,
ranges, ecf), exact-question anchor (object, stage, direction — extremely
important), command-word terminal act with extra caution, show-that
anti-fudge, discriminating qualifier present, graph/diagram method audit,
final-line audit. Sources: official Pearson first; PMT only with every
watermark visually checked and removed with word-diff/pixel proof. Before
delivery: nine gates, hostile whole-paper audit, then a personal final
read-through as a pupil. Tick retrofits must prove answers verbatim
span-for-span.

Known flag carried over: June 2020 still has 46 commas outside Q14 from
before the comma rule; a comma pass awaits the user's word. June 2021 used
the provisional MS (teacher-assessed series, no examiner report).


## The one rule about pushing

Never push anything to `main` without the user asking. Development happens
on local branches. Finished papers are shown to the user with gate evidence
first. Promotion into `public/papers/`, lock updates, branch pushes and pull
requests all wait for the user's explicit word.

## Who did what

- **The user** owns the project and every decision recorded below. Their
  quality bar is non-negotiable: meticulous, mark-scheme-faithful, no
  invented answers, no slips. They set the sequence and name the next task.
- **GLM** built the site and the original solved-paper pipeline with the user
  in the `/home/z/my-project` sandbox: Next.js reader, annotation tools,
  paper assistant, 39 shipped solved papers (33 before the 2026-12-19 promotion), the playbook, the house style,
  and the January 2020 benchmark paper. GLM is also the local-development
  fallback model for the site assistant (`z-ai-web-dev-sdk`); production
  uses Groq via environment variables. See `README.md`.
- **Muse** joined on 2026-12-18 in a separate clone
  (`~/workspace/sol-papers-work/repo`). Muse removed the tracked `.env`
  via PR #9 (merged, commit `7197cf1`, the current `main`), then recreated
  WPH11 June 2020 and January 2020 through several style experiments to the
  settled rubric. All of that paper work is local and unpushed (below).
  Muse also wrote this handover and the 2026-12-19 playbook rubric update.

## Branch map (Muse's clone, 2026-12-19)

`main` is `7197cf1` (merge of PR #9, `.env` untracked). Everything else is
local to Muse's clone and has NOT been pushed. If you are GLM reading this
after a push, the branch names and commits below are how to recognise the
work; if the branches are absent in your environment, the deliverable PDFs
and scripts need to come across with the push, not just this document.

| Branch | Commit | Contains | Status |
| --- | --- | --- | --- |
| `docs/methodology-rubric-2026-12` | this commit | Playbook rubric, this handover, README pointers, house_style comments | Docs only. No PDFs, no scripts. |
| `feat/wph11-2020jan-linked` | `f85812f` | Jan 2020 generator + QA scripts; PDF in `download/` | **Current standard worked example.** Awaiting promotion decision. |
| `feat/wph11-2020june-final` | `d15cbd5` | June 2020 generator + QA scripts; PDF in `download/` | Awaiting promotion decision. Predates comma rule (46 commas outside Q14). |
| `feat/wph11-2020jan-rewrite` | `dc17489` | Jan 2020 fresh-from-MS, zero commas, unlinked points | Superseded by `-linked`. Evidence only. |
| `feat/wph11-2020jan-final` | `25e81d5` | Jan 2020 copied benchmark wording, patched | Superseded. Do not build on it. |
| `feat/wph11-2020june-v2` | `f1fd3ea` | June 2020 first recreation | Superseded by `-final`. |
| `feat/wph11-2020june-v3-fullwidth` | `c906dcf` | Full-width wrapping experiment | Rejected. Evidence only. |
| `feat/wph11-2020june-v4-hybrid` | `fac818b` | Hybrid staged experiment | Rejected as layout standard; staging kept for 6-markers. |
| `feat/wph11-2020june-v5-adaptive` | `79f4d21` | Adaptive wrap width experiment | Rejected. Evidence only. |

Deliverable PDFs (gitignored working files, not in any commit):
`download/wph11-2020-jan-solved-linked.pdf` and
`download/wph11-2020-june-solved-final.pdf`. Neither is in
`public/papers/`; no lock has been updated for either.

## Decisions log

- **2026-12-18, benchmark.** January 2020 set as layout standard: clause per
  row, surplus rows spread, Patrick Hand 17.5/13/11 pt, +0.12 em word
  spacing, one ink `#142985`, one relation per line, MCQ cross plus margin
  note. Constants in `scripts/paper-pipeline/house_style.py`.
- **2026-12-18, programme.** Update all Unit 1 solved papers to the
  standard, starting with June 2020. Later: more IAL subjects and IGCSE.
  Launch is far off; development first, business model later. Do not push
  launch planning.
- **2026-12-18, fractions.** Proper stacked fractions always. Never inline
  `a/b` or a division sign in main ink. Notes use words. Units superscript.
- **2026-12-18, layout experiments rejected.** Full-width, hybrid and
  adaptive wrapping (June 2020 v3 to v5) were tried and rejected. Final:
  benchmark layout everywhere, staged paragraphs for six-mark explain
  answers only, right breathing room, full width only when tight, white
  space below the question allowed if rows run out.
- **2026-12-18, never copy.** Answers are written fresh from the official
  mark scheme plus examiner report. Existing solved papers are mostly
  correct but not mark-scheme-faithful; copying inherits slips. Existing
  generators are reused for geometry and machinery only.
- **2026-12-18/19, commas.** Minimal, only sometimes. Never before "so".
  Short declarative sentences, conjunctions for linkage. Audit and justify
  survivors. January 2020 linked revision: 2 commas in the whole paper.
- **2026-12-19, linked plain language.** Structure and link mark scheme
  points; never quote them in sequence. State implied steps inside points
  and end with the explicit conclusion. No fancy terminology unless in the
  QP, mark scheme or specification ("the two graphs are the same line",
  never "coincide"). A solved paper makes the same credited physics clearer
  than the mark scheme. Full rubric: playbook section 5.3.
- **2026-12-19, bridge big jumps.** Mark schemes skip steps; most of the
  time Edexcel skips one or two crucial steps and sometimes the jump is
  big. Do not break down every question, but where the jump is big add a
  line or two of bridging working so students can grasp the route.
  Example: January 2020 Q16(a)(i), where the mark scheme jumps to
  `h = ½ a t²`; the bridge runs `v = 0` at maximum height, so
  `u = -a t` from `v = u + a t`, then `s = u t + ½ a t²` gives
  `s = -½ a t²`, and `a = -g` gives `s = ½ g t²`. Bridging adds route,
  never new credited physics. Flagged: the January 2020 linked revision
  states `h = half g t²` in its Q16(a)(i) check note unexplained, so it
  is a candidate for a bridging fix next time that paper is touched; it
  has not been changed under this rule. Playbook section 5.3.2.
- **2026-12-19, sentence rhythm.** Do not repeatedly write in identical
  short sentences; it looks awkward. Vary sentence length and join up or
  link two points or sentences with conjunctions (and, so, but, because,
  then, therefore) carefully and sensibly where the physics links them.
  Linkage must not blur which marking point is which or introduce fancy
  words or a comma before "so". Playbook section 5.3.4.
- **2026-12-19, export bundle.** An export bundle of all local branches
  plus the two current final PDFs exists at
  `~/workspace/sol-papers-work/export/sol-papers-export-2026-12-19.zip`
  in Muse's workspace (folder alongside it), with a `MANIFEST.md` inside
  covering branch tips, PDF checksums, restore instructions and the push
  checklist. It is a download/backup copy for the user, not a push; the
  branches in it are still unpushed and unpromoted until the user says so.
- **2026-12-19, June 2021 lessons (pupil route).** June 2021 passed all
  gates while containing faults a pupil would trip on; gates check form,
  not whether a student can follow the route. Most faults were one class:
  result stated, route missing. Standing rules: symbolic equation before
  substituting values (June 2021 Q11(b) momentum); substitution behind
  every derived value, whole paper audited for that class; printed
  substitution must reproduce the printed result, guard digits carried;
  one coherent route, never abandon a calculated quantity for a
  shortcut; definitions complete with mark-scheme qualifiers; every
  symbol and quantity introduced; graph guides exactly on the line and
  data; stage labels must not collide with the question's terminology;
  no ambiguous pronouns. Playbook section 5.3.8.
- **2026-12-19, signs and tails.** Never put a minus sign on an answer
  when the mark scheme gives a magnitude; it is a big risk. State size
  and direction or decrease in words. Tail answers follow the mark
  scheme exactly (value, rounding, sign); its rounding is deliberate
  and a known mark-losing trap, so never align a tail to the working.
- **2026-12-19, MCQ notes.** Every margin note carries a real
  explanation, always. The student writes nothing for that mark, so the
  note is pure teaching; never leave it bald for space or a gate.
- **2026-12-19, hostile audit.** A hostile whole-paper audit before
  delivery is standard, not a response to being caught: read question by
  question as pupil and examiner against playbook 5.3.8, then read
  changed pages full size. Correct is the floor; the product is a route
  a pupil can learn from.
- **2026-12-19, examiner-evidence checks.** Cross-year QP/MS/ER
  research adopted, playbook 5.3.9: annotation audit per question;
  exact-question anchor (object, stage, direction, law applied to this
  situation) marked extremely important; command-word final act as a
  light check only; show-that anti-fudge test, tails still MS;
  discriminating qualifier visible; graph/diagram method audit;
  final-line audit formalised. Margin mark ticks experimental on the
  next paper only, user verdict before standard. Trap flags
  occasionally, in white space below the question, never on answer
  lines. Recovery map rejected.
- **2026-12-19, OpenRouter bench.** Three free OpenRouter models joined the
  assistant beside the Groq pair, under codenames (models are coworkers, not
  model strings): Gemma 4 31B `google/gemma-4-31b-it:free` = **Drill**,
  Nemotron 3 Ultra `nvidia/nemotron-3-ultra-550b-a55b:free` = **Probe**,
  GLM 5.3 `z-ai/glm-5.3:free` = **Mentor**. Credential is one variable,
  `OPENROUTER_API_KEY` (base URL fixed in code, `OPENROUTER_BASE_URL`
  overrides for testing); absent key → the three options stay out of the
  selector (health check `providers.openrouter`) and any direct request
  fails with the honest action line. Free tier is request-counted
  (≈20/min, 50/day per model), so OpenRouter gets a plain `max_tokens`
  ceiling — never Groq's 8K TPM clamp — and the ladder rung cache is
  per-provider so a cheap OpenRouter answer cannot drag Groq up past its
  minute window. GLM 5.3 reasons always-on (effort pinned `high`), Nemotron
  `medium`, Gemma 4's optional thinking is switched OFF; both reasoners get
  the same "private thinking never reaches the student" addendum register
  as GPT-OSS. Slugs verified on openrouter.ai on 2026-12-19. Registry:
  `src/lib/assistant/models.ts`; tests pin all of it.
- **Standing.** One benchmark-grade paper per session comfortably. Never
  push `main` without asking. Site footer Unit 02 label stays as is. Do not
  push IAL planner or exam-series questions; the user brings topics.

## How to pick up the next paper

1. Wait for the user to name the paper. Do not start one unasked and do not
   reopen settled style.
2. Read this file and the playbook. Check `git status` and branch first;
   confirm what is local, what is pushed, and what awaits promotion.
3. Phase A: identity-verified QP, official MS and examiner report for the
   exact sitting. Stamp-scan everything.
4. Phase B: survey that paper's geometry fresh. Never copy row tables.
5. Build the mark map and mark-by-mark ledger from the MS. Verify the MCQ
   key from the MS, never from an existing solved paper.
6. Write the generator: machinery from a current generator, answer text
   fresh per playbook section 5.3. Assert every number with printed
   rounding. MCQ double lock.
7. Run all nine QA gates (playbook section 6), including comma and
   fancy-word audits and a visual read of every page.
8. Deliver the PDF to the user with evidence: gates, comma count, judgement
   calls, anything uncertain. Flag older papers that predate a rule instead
   of silently applying it.
9. Promote, lock, push or open a PR only when the user says so.

## How we communicate changes

- Any rule change updates the playbook and this handover in the same commit
  as the work that introduced it. A rule that lives only in chat will be
  lost or contradicted.
- Commit messages say what changed and why, in the existing style:
  `Recreate WPH11 June 2020 solved paper to Jan 2020 benchmark with stacked
  fractions`, `Docs: codify answer-writing rubric and coworker handover`.
- Experiment branches are kept as evidence and named for the experiment.
  Superseded work is labelled superseded here, never deleted silently and
  never built on.
- If your environment cannot see a branch named here, say so plainly
  instead of recreating the work or assuming it was pushed.
- Flag factual inconsistencies you find in docs instead of quietly
  rewriting history. Historical build notes in the playbook stay as record.

## Environment differences

| | GLM sandbox | Muse clone |
| --- | --- | --- |
| Root | `/home/z/my-project` | `~/workspace/sol-papers-work/repo`, with `/home/z/my-project` symlinked to it |
| Python | System PyMuPDF, WenKai in `/usr/share/fonts` | Venv outside repo (PyMuPDF), WenKai fonts symlinked into system path |
| Site preview | Dev server in sandbox | `127.0.0.1:3000` in Muse workspace, not user-reachable |
| Production build | Platform build (`.zscripts/`) | Fails only on Google Fonts fetch through sandbox proxy; lint and tests pass |
| Assistant model | Local GLM fallback via `z-ai-web-dev-sdk` | Same code; production Groq via `ZAI_*` env vars |

Scripts hardcode `/home/z/my-project` paths. That is intentional and works
in both environments via the symlink. Do not "fix" the paths in one
environment in a way that breaks the other without updating this file.

## Open questions awaiting the user

1. Promote January 2020 linked and June 2020 final into the archive, and
   by what route (deploy key plus PR, or files handed over)?
2. Apply the comma rule pass to June 2020 final (46 commas outside Q14
   predate the rule), or leave it until its next recreation?
3. Which Unit 1 paper is next, and in what order should the remaining
   Unit 1 papers be recreated?
4. Add comma, fancy-word and stacked-fraction checks to
   `check_house_style.py` so the wording rubric is mechanically gated?
5. README model selector description versus live Study/Focus UI: which is
   intended? (Noticed 2026-12-18, undecided, untouched by this update.)
