# WPH02 Unit 2 question paper archive (old spec, 2014 to 2019)

Purpose: clean, watermark free question papers for the 14 old specification
Edexcel IAL Physics Unit 2 (WPH02/01, Physics at Work) sittings, kept ready
as source material for future solved papers.

## Sessions (14 files, all verified)

| File | Session | Paper reference | Pages | Source |
| --- | --- | --- | --- | --- |
| wph02-2014-jan.pdf | Wednesday 22 January 2014 | P43113A | 28 | papers.xtremepape.rs |
| wph02-2014-june.pdf | Wednesday 4 June 2014 | P42927A | 28 | pastpaperhub workers.dev mirror |
| wph02-2015-jan.pdf | Monday 12 January 2015 | P45036A | 24 | papers.xtremepape.rs |
| wph02-2015-june.pdf | Thursday 4 June 2015 | P44925A | 28 | papers.xtremepape.rs |
| wph02-2016-jan.pdf | Monday 25 January 2016 | P46952A | 24 | papers.xtremepape.rs |
| wph02-2016-june.pdf | Tuesday 7 June 2016 | P46651A | 24 | pastpaperhub workers.dev mirror |
| wph02-2017-jan.pdf | Wednesday 11 January 2017 | P48361A | 28 | papers.xtremepape.rs |
| wph02-2017-june.pdf | Thursday 8 June 2017 | P48424A | 24 | papers.xtremepape.rs |
| wph02-2017-oct.pdf | Tuesday 17 October 2017 | P50792A | 24 | papers.xtremepape.rs |
| wph02-2018-jan.pdf | Thursday 18 January 2018 | P51630A | 28 | papers.xtremepape.rs |
| wph02-2018-june.pdf | Friday 18 May 2018 | P51634A | 28 | papers.xtremepape.rs |
| wph02-2018-oct.pdf | Tuesday 16 October 2018 | P55443A | 24 | PMT (no stamp present on this file) |
| wph02-2019-jan.pdf | Thursday 17 January 2019 | P54558A | 24 | papers.xtremepape.rs |
| wph02-2019-june.pdf | Friday 17 May 2019 | P51605A | 28 | papers.xtremepape.rs |

Notes:
- IAL papers from 2018 onward carry a May cover date for the June series.
  That is how Pearson printed them, so it is correct.
- wph02-2019-june.pdf has Pearson BLANK PAGE markers on pages 16, 20, 26,
  27 and 28. Those are part of the original booklet.
- The October 2018 sitting is the only file taken from PMT, used as a last
  resort because no other open source carried that QP. The file was audited
  and no PMT stamp is present in it. Every other session avoided PMT.

## Watermark removal record

- wph02-2014-june.pdf: 28 corner banner images reading
  "Downloaded from: shawonnotes.com" (320x56 px, alternating right and left
  top corners) removed by image redaction. Nothing else touched.
- All other files arrived with zero stamps and were re-saved after an
  identity audit only.
- 2026-11-29 correction to the line above. Eight files carried an
  https://xtremepape.rs/ URL drawn on every page as light grey vector
  outlines at the bottom left. It has no text layer and no image object,
  so the text and image stamp scans in this section passed while the
  stamp stayed visible on rendered pages. Found by eye on the shipped
  January 2018 solved paper, swept with the new vector signature scanner,
  removed from wph02-2014-jan, 2015-jan, 2015-june, 2016-jan, 2017-oct,
  2018-jan, 2018-june and 2019-june by scripts/fix_xtreme_vector_stamp.py
  with word stream and pixel proofs per page. clean_sha256 values in
  manifest.json were recomputed. Detection now lives in
  scripts/scan_vector_stamps.py and runs as QA gate 5b for every build.
- 2026-11-29 second correction, same day. The redaction used above rewrote
  the page content streams of every cleaned file, and PDFium, the PDF engine
  inside Chrome, Edge and Android, refused to paint parts of the text in the
  rewritten streams: the 2018 covers rendered as empty boxes and other pages
  lost question lines, while MuPDF and poppler (and every automated check)
  still showed the pages complete. Seven archive files (2014-jan, 2015-jan,
  2015-june, 2016-jan, 2018-jan, 2018-june, 2019-june) were rebuilt from
  their pre-repair backups with the stamp operator span deleted from the raw
  stream bytes instead (scripts/fix_pdfium_p1_surgery.py, now covering all
  28 stamp pages per file), proven by word streams, pixel confinement and
  the new PDFium word gate (scripts/pdfium_word_gate.py, QA gate 5c).
  clean_sha256 values in manifest.json were recomputed again. raw/ is
  untouched throughout.
- raw/ keeps the untouched originals for provenance. sha256 values for
  raw and clean files are in manifest.json.

## Verification performed on every file

1. Identity: cover carries WPH02, "Unit 2: Physics at Work", the session
   date, an official paper reference and "total mark for this paper is 80".
2. Structure: data and formulae list present; page counts match Pearson
   originals.
3. Stamp scan: text tokens (www, com, pmt, dynamicpapers, shawonnotes and
   similar), corner banner images and header band art all scanned, zero
   findings after cleaning.
4. Word diff: the cleaned file was diffed word by word against the raw
   download. No word moved, changed or disappeared except stamp content.
5. Visual check: contact-sheet.png shows all 14 first pages.

Scripts: scripts/download_wph02_qps.py, scripts/audit_wph02_raw.py,
scripts/clean_wph02_archive.py, scripts/final_verify_wph02.py.
