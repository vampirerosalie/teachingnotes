FORM 3 ENGLISH MARCH 2027 - UNITS 5 AND 6
Production source and reusable PDF master

Approved layout reference: January Units 1-2; refined February Units 3-4 V6.
Use format_requirements.json as the page-by-page master. Do not replace illustrated prompts with a small thumbnail plus separate typeset text.

Restore workflow:
1. Download the delivered Form_3_English_March_2027_Units_5_6.pdf into this source folder.
   Drive: https://drive.google.com/file/d/1rZEVlDRvq8nedmK8F-9K1n89VmOFHOxq/view
2. Use Python 3.12 or 3.13 (tested: 3.12.14). Install reportlab, pymupdf and pillow in an isolated Python environment.
3. Run restore_assets.py. It verifies the exact original PDF and restores all 15 production illustrations from it.
4. Edit reading.json, grammar_writing.json or listening.json only as requested.
5. Run build_pdf.py, then verify_master.py. Render and visually inspect every page.
6. Preserve the integrated text in all prompt and grammar images. If their words change, regenerate/edit the complete corresponding image and proofread it.

Font files: the builder uses Windows Times New Roman and SimSun from C:/Windows/Fonts. Supply locally licensed equivalents and update font paths on other systems.
Current delivered audio: the user-selected Drive file, 21:40 (1299.568167 seconds), 15,595,927 bytes.
Drive: https://drive.google.com/file/d/10CdPrDy9g7K1hPLixZkAkps2j9rW4RZt/view
SHA-256: fead872ea93b2602c190de9c64611810160907be848e31f811dafbc5b2ed3ba2
This file was published without regeneration. Its generator and voice identities are not asserted.

Historical audio source: build_audio.py and audio_requirements.txt describe the earlier local Kokoro production, not the current user-selected recording. Rebuilding that script will not recreate the delivered 21:40 MP3.
The earlier model provenance, voice settings and timings are retained only in audio_delivery.json under historical_generation_record.
Historical rebuild commands:
    python -m pip install -r audio_requirements.txt
    python download_kokoro.py
    python build_audio.py
    python check_audio.py
The model download needs internet access. Historical synthesis is local.

Do not commit model binaries, dependencies, generated audio caches, intermediate PDFs or PNG renders.

Content: 54 reading questions, 20 grammar questions, 40 vocabulary items (8 phrasal verbs,4 idioms), two guided essays,25 listening questions,answers and full transcripts.
Page structure: 47 pages, following the reference sequence. The user replaced the email section with an essay planning page and two guided essays. Each essay has five complete WH questions around a central bubble-map topic and one additional page containing only ruled writing rows and its page-number footer.
Cloud delivery is canonical. Local working artifacts may be deleted after Drive and GitHub publication has been verified.


