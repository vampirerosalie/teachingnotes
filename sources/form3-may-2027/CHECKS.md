# May review evidence

The intended packet has **46 pages**, covers **Unit 9 only**, and contains one email, one essay, 20 grammar questions, 40 vocabulary entries and 25 listening questions. Its final artifact status is recorded in `ten_checks.json` and the delivery records after final verification. This document does not mark pending checks as complete or freeze a preliminary PDF hash.

## Ten distinct review areas

1. **Scope and source alignment:** Unit 9 pages and passive-voice coverage checked against the book and SoW; Units 10–11 remain. Original email/essay adaptations identified honestly.
2. **Mother format:** 46-page sequence, Times New Roman, integrated Part 1 images, boxed structures, answer spaces, five WH bubbles and ruled continuation checked against `audit/mother_format_contract.json`.
3. **Reading numbering and keys:** Questions 1–54, ten one-word corrections, primary short-answer evidence and word limits, six distinct answers out of eight options in each gapped text.
4. **Reading difficulty:** Plausible Part 1 distractors, paraphrase in Parts 3–4, and contextual/cohesive rather than exclusive-keyword clues in Part 5. Independent review separate from the author's explanations.
5. **Grammar:** All 20 answers and accepted alternatives, tense constraints, passive constructions, and English/Chinese note accuracy. The Q10 ambiguity and overbroad reminder wording were corrected during review.
6. **Vocabulary:** Exactly ten entries in each of four weeks; 40 accurate English/Chinese meanings; eight phrasal verbs and two idioms; no printed `(PV)` or `(ID)` labels.
7. **Writing:** One approximately 80-word email and one approximately 120-word essay; model counts verified; all task points answered; five complete WH prompts; ample writing space and a separate plain continuation page.
8. **Listening paper and scripts:** Questions 1–25, examples, unique supported keys, meaningful competing details, paraphrase, and answer/script consistency. This is not an MP3 or voice-quality check.
9. **Actual PDF inspection:** All pages rendered and reviewed at readable scale; prompt words, English/Chinese note artwork, spacing, page boundaries and answer presentation inspected visually. The reports identify reviewed pages and their hashes. A later revision requires reinspection or proven pixel identity for unchanged pages.
10. **Delivered artifact:** Final PDF SHA-256, image-pixel recovery, Drive metadata/sharing, GitHub deployment and the public download checked. Record actual completion separately; local build success is not cloud publication success.

## Reports and their limits

`master_checks.json` covers automated source, extracted text, numbering, answer occurrences, glyph/font checks and image integrity. `format_checks.json` covers actual PDF paths, placements, baselines and page order. Their check totals do not replace semantic or visual review.

`author_audit_reading.json`, `author_audit_grammar.json` and `author_audit_listening.json` explain author checks. The `audit/independent_*.json` records contain separate reviews. `audit/grammar_art_review.json` and the visual page reports describe direct image inspection. Historical reports retain their original hashes and scope, including any report explicitly marked as preceding the Listening Part 3 replacement.

For a final claim of completion, compare the hash in `ten_checks.json`, the verifier outputs, `asset_manifest.json` and the delivery record. Any reviewed predecessor pages carried forward must have an explicit unchanged-pixel comparison. Do not simply relabel an earlier inspection with the newest PDF hash.

The May listening script is complete. **May MP3 generation and audio checking are not completed by these paper checks.** No claim of ten audio reviews or matching an earlier voice is made.
