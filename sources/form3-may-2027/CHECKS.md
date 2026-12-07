# May grammar revision review

The current PDF has **56 pages**, six illustrated grammar lessons and **44 grammar questions**. The user requested that missing March grammar be integrated into May, without original unit/month labels on learner pages. Four lessons, 24 practice items and their keys were added. The main May topic remains Unit 9.

`ten_checks.json` records ten distinct review areas against the current PDF SHA-256. These are source, grammar and layout checks, not ten repetitions of a command. Cloud delivery is recorded separately by Drive readback and `public_verification.json` after publication.

The original 46 page bodies are preserved exactly: `audit/revision_preservation_checks.json` compares pixel hashes at 90 dpi, ignoring only page-number footers, plus original source objects and printed text. The original reading, passive lessons, first 20 grammar questions, writing, vocabulary, listening questions and scripts are unchanged.

All 56 pages were rendered with Poppler. All ten new pages were read at full-page scale; the 46 retained pages were reviewed in contact sheets with full-page checks of key layouts. The final reminder enlargement changes only pages 18 and 19; `audit/grammar_revision_render_delta.json` proves the other 54 page bodies match the reviewed predecessor. The two edited pages were rerendered and reread. Chinese vocabulary was also inspected with PyMuPDF.

`audit/independent_grammar_revision.json` records the independent review of 24 new questions, keys, variants and the 14-row coverage map. `audit/grammar_revision_art_review.json` binds bilingual image proofreading to exact final asset hashes. An extra hand was corrected and small reminder text was enlarged before final delivery.

`master_checks.json` and `format_checks.json` verify numbering, printed answers, fonts, layouts and image recovery. They do not independently establish semantic accuracy or raster text correctness. Earlier audit reports retain their earlier artifact hashes and are not relabelled as fresh reviews.

The packet still has 40 vocabulary entries (8 phrasal verbs, 2 idioms), one 80-word email, one 120-word essay, 25 listening questions and complete scripts. No May MP3 is produced or verified by this revision.
