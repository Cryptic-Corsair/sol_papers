# scripts/

Tooling for the site and the solved-paper production pipeline. Paths inside the
scripts assume the project root is `/home/z/my-project/` and most scripts are
run from there.

## Layout

| Location | Contents |
| --- | --- |
| `scripts/` (root) | App and deploy infrastructure plus the shared QA module. **Do not move these files**: `package.json` postinstall, CI and import paths depend on the exact locations. |
| `scripts/paper-pipeline/` | Per-paper production scripts — `fetch_ms_*` / `fetch_sources_*` / `download_*`, `clean_*`, `make_solved_<unit>_<session>.py`, `qa_<unit>_<session>.py`, `verify_<unit>_<session>_qp_layer.py`, `pixel_audit_<unit>_<session>.py`, `survey_<unit>_<session>.py`, `stage_qp_library.py`, `freeze_wph_ms.py` — plus `house_style.py`, the single source of truth for the presentation standard every generator imports. |
| `scripts/audit/` | Library-wide gates and repair tools shared across papers: the benchmark gate (`check_house_style.py` — audits a solved PDF and a generator source against the WPH11 January 2020 standard), style lint (`lint_answer_style.py`), stamp scanners (`scan_vector_stamps.py`, `scan_watermark_remnants.py`, `scan_wph_ms_stamps.py`, `audit_library_stamps.py`), PDFium gates (`pdfium_word_gate.py`, `pdfium_health_sweep.py`, `health_sweep_full.py`), PDFium incident repair (`fix_pdfium_p1_surgery.py`, `fix_pdfium_restore_streams.py`, `fix_xtreme_vector_stamp.py`). |
| `scripts/archive/` | One-off exploration, measurement and debug scripts kept for provenance. Nothing in the live pipeline imports them; safe to read, not expected to run again. |

## Frozen paths (never rename)

| File | Why |
| --- | --- |
| `copy-pdf-worker.mjs` | `package.json` `postinstall` copies the pdf.js worker into `public/`. |
| `verify-papers.mjs` | CI (`.github/workflows/verify-papers.yml`) checks `public/papers` byte-for-byte against `papers.lock.json`. |
| `verify-qp.mjs` | CI checks `public/qp` against `qp.lock.json`. |
| `qa_common.py` | Per-paper `qa_*.py` scripts import it via a hardcoded `sys.path.insert(0, "/home/z/my-project/scripts")`. |

`ms.lock.json`, `papers.lock.json` and `qp.lock.json` at the repo root are
frozen manifests: finished PDFs must never be edited, renamed or regenerated;
update a lock only when a new paper joins the archive or a rebuilt paper
replaces a shipped file after a full QA pass, then run the verifiers.

## How to build a new solved paper

`docs/COWORKER-HANDOVER.md` is the current-state and branch map for anyone
(GLM, Muse, human) picking up work. `docs/SOLVED-PAPERS-PLAYBOOK.md` is the
operating manual and answer-writing rubric — it walks the full pipeline
(survey, fetch MS and examiner report, write answers fresh from the mark
scheme, the nine verification gates) and references the exact scripts to
run. The layout standard of record is the WPH11 January 2020 solved paper;
every new paper must also meet the playbook section 5.3 rubric (linked plain
language, minimal commas, stacked fractions, staged six-markers) and pass
`python3 scripts/audit/check_house_style.py --pdf <file>` and
`--generator <make_solved_*.py>` before it ships. Nothing is promoted or
pushed without the owner's word.
