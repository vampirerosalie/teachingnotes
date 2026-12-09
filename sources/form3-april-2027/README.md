# Form 3 English - April 2027

Current revision: **48 pages**, dated 2026-12-09. The standalone `Writing - Planning your answer` / `Essay Writing - Planning your answer` page was removed at the user's request. Actual writing questions, their five-WH bubble maps, and ruled continuation pages remain. Later printed page numbers are consecutive.

The removal and footer renumbering preserve every retained page body exactly.

## Current sources and verification

`grammar_writing.json` sets `metadata.include_writing_planning_page` to false; `format_tail.py` omits the standalone page and rejects re-enabling it. Task-level `planning` fields remain editorial task guidance, not a printed standalone lesson. `page_index.json`, `format_page_groups.json`, `layout_log.json`, and `asset_manifest.json` describe this current revision. `planning_removal_revision.json` records its hash and the old-to-new page mapping.

Earlier `audit/`, `ten_checks.json`, and other pre-removal reports keep their original hashes. They are historical evidence only. Do not use an old page count or a previous hash as proof of this revision. The current verifiers are `verify_master.py` and `verify_format.py`; they no longer require a planning page. Rendering and readable-scale inspection remain necessary after a rebuild.

## Restore and build

Use Python with `reportlab`, `pymupdf`, and `pillow`, and the licensed Times New Roman and SimSun fonts expected by `build_pdf.py`.

1. Place the exact current delivered PDF beside these files as `Form_3_English_April_2027_Units_7_8.pdf`. Its SHA-256 must match `asset_manifest.json`.
2. Run `python -X utf8 restore_assets.py --check-only` to verify its 17 embedded production images without writing files.
3. Run `python -X utf8 restore_assets.py` to recover images into `assets/`.
4. Preserve the canonical PDF if needed, then run `python -X utf8 build_pdf.py`. The builder overwrites its output and regenerates `page_index.json` and `layout_log.json`.
5. Run `python -X utf8 verify_master.py` and `python -X utf8 verify_format.py`. A rebuild has its own metadata/hash; the master check refreshes its image manifest after successful source and content checks. Render the rebuilt PDF with Poppler and inspect all pages before publication.

No audio is changed by this revision. Refer to the library's existing audio entry; old source audio-status text does not describe the current publication. Cloud copies are canonical; large local PDFs and renders can be cleared after cloud verification.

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
| 20 | Grammar practice |
| 21 | Grammar practice continued |
| 22 | QUESTION 1 - Essay Writing |
| 23 | Writing continuation - Question 1 |
| 24 | QUESTION 2 - Essay Writing |
| 25 | Writing continuation - Question 2 |
| 26 | Listening - PART 1 |
| 27 | Listening |
| 28 | Listening |
| 29 | Listening |
| 30 | Listening |
| 31 | Listening |
| 32 | Vocabulary and spelling |
| 33 | PART 1 - Answers and explanations |
| 34 | PART 1 - Answers and explanations |
| 35 | PART 2 - Answers |
| 36 | PART 3 - Answers |
| 37 | Grammar practice - Answers |
| 38 | Grammar practice - Answers |
| 39 | Essay writing models |
| 40 | Listening - Answers and explanations |
| 41 | Listening - Answers and explanations |
| 42 | Listening - Answers and explanations |
| 43 | Listening - PART 1 transcript |
| 44 | Listening transcript |
| 45 | Listening - PART 2 transcript |
| 46 | Listening - PART 3 transcript |
| 47 | Listening - PART 4 transcript |
| 48 | Listening - PART 5 transcript |
