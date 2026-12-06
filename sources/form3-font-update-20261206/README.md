# Form 3 font update — 2026-12-06

January already embeds genuine Times New Roman, including its internal aliases; all 25 Latin resources were checked with 2,350 matching glyph shape/metric comparisons. Its45-pagePDF stays byte-for-byte unchanged.

February's editable English font resources were changed from Liberation Serif/Times-Roman to embedded Windows Times New Roman. Original page content/form/image streams, text, character positions, font sizes, table graphics and metadata are preserved. All45pages were reviewed individually; selected pages were rendered independently with Poppler. Chinese fonts and lettering baked into artwork remain as supplied. There are no PV/ID vocabulary labels in either January or February.

The canonical February PDF is the same Drive file ID in february_delivery.json; its replacement bytes have been verified. Library deployment occurs after commit preparation. February and January audio are unchanged.

The conversion script and historical-source invariant checks document the transformation. They use PyMuPDF, ReportLab and locally installed Times New Roman files; Windows fonts are not redistributed separately. Any later edit should start from the current canonicalPDF and receive a new check.
