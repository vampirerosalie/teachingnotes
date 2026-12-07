# Form 3 English — May 2027

Original teaching materials aligned with **Close-Up B1 Unit 9: High-Tech World**, printed pages 109–120. This 56-page packet follows the approved January–April mother layout and uses one email task and one essay task.

May retains its one-unit main topic. At the user’s request, four grammar lessons and 24 matching questions integrate omissions identified in the March resource; learner pages do not label them by original month or unit. This revision does not change the earlier monthly packets or claim that every gap identified elsewhere is closed.

May covers one unit by deliberate pacing. January covered Units 1–2, February 3–4, March 5–6 and April 7–8. The researched KPM-authored Form 3 Scheme of Work covers Units 1–11: **Units 10 and 11 remain after May**. This is a custom monthly sequence, not an official national monthly timetable or an official 2027 examination paper. See [source_notes.json](source_notes.json) for textbook links, the public SoW mirror and adaptation notes.

## Contents and page order

| Pages | Material |
|---|---|
| 1–15 | Reading Parts 1–5, Questions 1–54: 12 integrated illustrated prompts, boxed passages, a fact file, mixed direct questions and inline blanks, and two gapped texts with separate A–H option pages |
| 16–21 | Six illustrated grammar lessons: two passive-voice pages plus future forms and conditionals |
| 22–26 | Forty-four grammar questions; added Questions 21–44 are on pages 24–26 |
| 27–30 | Planning; one 80-word email; one 120-word essay with five WH bubbles; plain ruled continuation |
| 31–36 | Twenty-five listening questions across five parts |
| 37 | Forty bilingual vocabulary entries, including eight phrasal verbs and two idioms |
| 38–41 | Reading answers |
| 42–46 | Grammar answers; added Questions 21–44 are on pages 44–46 |
| 47 | Email and essay models |
| 48–50 | Listening answers and explanations |
| 51–56 | Complete listening transcripts |

The model email contains 80 words including its greeting and sign-off. The model essay contains 120 words excluding its title. Contractions and hyphenated words count as one. Vocabulary classifications remain internal metadata; `(PV)`, `(ID)` and classification legends are not printed.

The textbook's Unit 9 writing section teaches sentence transformation. The email and essay here are original adaptations requested for this packet; they apply the unit's technology, equipment-choice and explanation themes rather than reproducing the textbook writing exercise.

## Editable sources and review evidence

- [reading.json](reading.json), [grammar_writing.json](grammar_writing.json) and [listening.json](listening.json) contain the content, keys and scripts.
- [build_pdf.py](build_pdf.py) and the three `format_*.py` segments create the PDF. [audit/mother_format_contract.json](audit/mother_format_contract.json) records the approved geometry and page sequence.
- [part1_image_briefs.json](part1_image_briefs.json), [grammar_notes_draft.json](grammar_notes_draft.json) and [listening_image_brief.json](listening_image_brief.json) record illustration content. Exact production images are recoverable through [asset_manifest.json](asset_manifest.json); regenerating images is unnecessary for a rebuild.
- `author_audit_*.json` records author review. `audit/independent_*.json` and the page-specific visual reports record separate checks and their limits.
- [CHECKS.md](CHECKS.md) explains the evidence. The final `ten_checks.json`, `master_checks.json`, `format_checks.json` and delivery records must be read with their recorded PDF hashes. A preliminary or historical report is not proof that a later revision passed.

## Restore, check and build

Use Python with `reportlab`, `pymupdf` and `pillow`. The builder expects licensed Windows **Times New Roman** files (`times.ttf`, `timesbd.ttf`, `timesi.ttf`, `timesbi.ttf`) and **SimSun** (`simsun.ttc`) in `C:/Windows/Fonts`. Fonts are not redistributed and must not silently be substituted.

1. Download the exact delivered May PDF identified by `delivery.json`, once publication is final, and place it beside these sources as `Form_3_English_May_2027_Unit_9.pdf`. The SHA-256 must match `asset_manifest.json`.
2. Check the PDF and its 19 production images without writing any image files:

   ```powershell
   python -X utf8 restore_assets.py --check-only
   ```

3. Restore the exact image pixels into `assets/`, then build and run the two automated checks:

   ```powershell
   python -X utf8 restore_assets.py
   python -X utf8 build_pdf.py
   python -X utf8 verify_master.py
   python -X utf8 verify_format.py
   ```

4. Render every page with Poppler and inspect the actual images at readable scale. Use a second renderer for Chinese text and any changed or suspect page. For example, create a `render` directory, then run:

   ```powershell
   pdftoppm -scale-to 1500 -png Form_3_English_May_2027_Unit_9.pdf render/page
   ```

5. Check questions against answers and scripts independently. For this revision, original-page pixel preservation is checked by `audit/revision_verifier.py`, and `audit/grammar_revision_render_delta.json` binds the final two reminder edits to the reviewed predecessor.

Rebuilds may change the complete PDF hash because creation metadata changes. Refresh the manifest and delivery checks for any new artifact; do not alter an old manifest merely to bypass the exact-PDF check.

`build_pdf.py` writes the PDF, `page_index.json` and `layout_log.json`; the two verifier scripts write their check reports. Preserve the downloaded canonical PDF separately if needed before rebuilding, because the builder uses the same output filename.

## Listening audio and storage

The packet includes listening exercises, answers and complete scripts. **No May MP3 has been generated or verified.** Script completion does not establish audio completion or voice quality. The approved February/March recordings are outside this source revision.

The source publication consists of small text files, code, manifests and review records. It does not need duplicate PDF binaries, generated PNGs, page renders, audio files, temporary dependencies or ZIP archives in the source directory of the repository. Large local working files can be removed only after the corresponding cloud delivery is verified; `restore_assets.py` enables later recovery from the canonical PDF.
