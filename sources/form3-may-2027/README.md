# Form 3 English - May 2027

Current revision: **55 pages**, dated 2026-12-13. The user-provided review has been applied to the current booklet. Only pages 4, 5, 11, 13, 15, 31, 33, 35, 38, 40, 47, 48, 49 and 51 changed. All other 41 pages are pixel-identical to the approved previous PDF. Listening Q5 changes from A to B; its script and explanation are synchronized. The standalone writing-planning lesson remains removed.

May retains all six grammar lessons and 44 grammar questions; its five practice pages keep the same 10/10/8/8/8 question groups, 12.8 pt Times New Roman, 32 pt leading within blank-containing prompts, and 31 pt spacing between full-sentence answer rules.

## Current sources and verification

`grammar_writing.json` sets `metadata.include_writing_planning_page` to false; `format_tail.py` omits the standalone page and rejects re-enabling it. Task-level `planning` fields remain editorial task guidance, not a printed standalone lesson. `page_index.json`, `format_page_groups.json`, `layout_log.json`, and `asset_manifest.json` describe this current revision. `audit/review_20261213/final_revision_audit.json` records the current hash and page-preservation check. `planning_removal_revision.json` remains historical.

Earlier `audit/`, `ten_checks.json`, and other pre-removal reports keep their original hashes. They are historical evidence only. Do not use an old page count or a previous hash as proof of this revision. The current verifiers are `verify_master.py` and `verify_format.py`; they no longer require a planning page. Rendering and readable-scale inspection remain necessary after a rebuild.

## Restore and build

Use Python with `reportlab`, `pymupdf`, and `pillow`, and the licensed Times New Roman and SimSun fonts expected by `build_pdf.py`.

1. Place the exact current delivered PDF beside these files as `Form_3_English_May_2027_Unit_9.pdf`. Its SHA-256 must match `asset_manifest.json`.
2. Run `python -X utf8 restore_assets.py --check-only` to verify its 19 embedded production images without writing files.
3. Run `python -X utf8 restore_assets.py` to recover images into `assets/`.
4. Preserve the canonical PDF if needed, then run `python -X utf8 build_pdf.py`. The builder overwrites its output and regenerates `page_index.json` and `layout_log.json`.
5. Run `python -X utf8 verify_master.py` and `python -X utf8 verify_format.py`. A rebuild has its own metadata/hash; the master check refreshes its image manifest after successful source and content checks. Render the rebuilt PDF with Poppler and inspect all pages before publication.

No May audio entry was found in the current library or the PDF's parent folder. This revision updates the PDF scripts for Listening Q3 and Q5; it does not generate or change any MP3. Any future recording must use the current scripts. Cloud copies are canonical; large local PDFs and renders can be cleared after cloud verification.

## Current page index

| Page | Material |
|---|---|
| 1 | PART 1 |
| 2 | PART 1 |
| 3 | PART 1 |
| 4 | PART 1 |
| 5 | PART 1 |
| 6 | PART 1 |
| 7 | PART 2 |
| 8 | PART 3 |
| 9 | Reading Part 3 - Fact file |
| 10 | PART 4 |
| 11 | Reading Part 4 - Questions |
| 12 | PART 5 |
| 13 | Reading Part 5 - Sentences A-H |
| 14 | PART 5 |
| 15 | Reading Part 5 - Sentences A-H |
| 16 | Grammar notes |
| 17 | Grammar notes |
| 18 | Grammar notes |
| 19 | Grammar notes |
| 20 | Grammar notes |
| 21 | Grammar notes |
| 22 | Grammar practice |
| 23 | Grammar practice continued |
| 24 | Grammar practice |
| 25 | Grammar practice |
| 26 | Grammar practice |
| 27 | QUESTION 1 - Email Writing |
| 28 | QUESTION 2 - Essay Writing |
| 29 | Writing continuation - Question 2 |
| 30 | Listening - PART 1 |
| 31 | Listening |
| 32 | Listening |
| 33 | Listening |
| 34 | Listening |
| 35 | Listening |
| 36 | Vocabulary and spelling |
| 37 | PART 1 - Answers and explanations |
| 38 | PART 1 - Answers and explanations |
| 39 | PART 2 - Answers |
| 40 | PART 3 - Answers |
| 41 | Grammar practice - Answers |
| 42 | Grammar practice - Answers |
| 43 | Grammar practice - Answers |
| 44 | Grammar practice - Answers |
| 45 | Grammar practice - Answers |
| 46 | Writing models |
| 47 | Listening - Answers and explanations |
| 48 | Listening - Answers and explanations |
| 49 | Listening - Answers and explanations |
| 50 | Listening - PART 1 transcript |
| 51 | Listening transcript |
| 52 | Listening - PART 2 transcript |
| 53 | Listening - PART 3 transcript |
| 54 | Listening - PART 4 transcript |
| 55 | Listening - PART 5 transcript |

