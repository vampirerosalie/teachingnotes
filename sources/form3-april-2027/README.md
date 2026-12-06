# Form 3 English — April 2027

Original practice for **Close-Up B1 Units 7–8**, continuing January 1–2, February 3–4 and March 5–6. This is the teacher's monthly sequence, not a claim about an official national pacing calendar.

The 49-page PDF preserves the approved exam mother format: 12 integrated illustrated Part 1 stimuli, boxed error passage and fact file, paraphrased reading questions, mixed Part 4 blanks, two full-sized Part 5 passages with separate A–H boxes, 4 illustrated grammar pages, 20 grammar exercises, 40 bilingual vocabulary entries including phrasal verbs and idioms, 2 guided essays with five WH-question bubbles and separate ruled continuation pages, 25 listening questions, keys, models and complete transcripts.

## Source and review

`source_notes.json` records textbook/SoW references and adaptations. `format_requirements.json` and `audit/mother_format_contract.json` record the mother layout. The four grammar note pages cover core and extension grammar without shrinking the reference page size.

`reading.json`, `grammar_writing.json`, and `listening.json` are the content source. The dated audit files distinguish original-author review from independent review, first-build findings from final checks, and script checks from audio checks. `ten_checks.json` is the final PDF delivery checklist; `master_checks.json`, `format_checks.json`, and the render manifest identify the exact checked artifact.

## Restore and build

1. Download the PDF named in `delivery.json` into this directory.
2. With Python, install `reportlab pymupdf pillow`.
3. Run `python restore_assets.py`. This recovers the 17 exact illustration pixel arrays from the verified PDF; no images need to be regenerated.
4. On Windows with Times New Roman and SimSun installed, run `python build_pdf.py`.
5. Run `python verify_master.py` and `python verify_format.py`, render with Poppler and inspect all pages before publishing any revision.

The original verified PDF hash can change on a rebuild because PDF creation metadata changes; image pixels, source content and layout are the reproducible parts. A revised PDF requires a fresh manifest and visual review. Fonts are not redistributed.

## Listening audio status

The complete April listening exercises, answers and scripts are included. **No April MP3 has been generated or verified yet.** The user-approved February/March recordings were recently replaced from another chat; their actual synthesis settings could not be verified from the repository, and a filename or revision label is not evidence of the complete voice configuration. This April delivery does not alter those approved recordings or claim their voices were reproduced.

## R2 content revision — 2026-12-06

The supplied review has been implemented in Reading Parts 1, 2 and 5 and Listening Parts 1–5. See `REVISION_R2.md` for the page-level changes. The 49-page mother layout and image pixels are preserved; gap labels stay with their answer lines.

Current evidence: `audit/revision_independent_review.json`, `audit/revision_render_manifest.json`, `audit/revision_visual_reading.json`, `audit/revision_visual_listening.json`, and `audit/revision_drive_verified.json`. Twenty-one changed pages were inspected at readable scale; the other 28 have exactly the same pixels as the previously inspected revision. Historical audit files retain their original hashes and must not be presented as new R2 inspections. At commit preparation, Drive is verified and GitHub deployment is pending.
