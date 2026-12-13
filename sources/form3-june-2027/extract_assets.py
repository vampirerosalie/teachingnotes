"""Restore exact reusable illustration pixels from the verified delivered PDF.

Usage: python extract_assets.py path/to/downloaded/June.pdf
No new image generation, conversion or editing is performed.
"""
from pathlib import Path
import sys, hashlib, json
import pymupdf as fitz
B=Path(__file__).parent
manifest=json.loads((B/'asset_manifest.json').read_text(encoding='utf-8'))
source=Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest()!=manifest['pdf_sha256']:
    raise ValueError('Use the exact verified June PDF listed in delivery.json')
d=fitz.open(source)
(B/'assets').mkdir(exist_ok=True)
for a in manifest['assets']:
    raw=d.extract_image(a['xref'])
    target=B/'assets'/a['file']
    target.write_bytes(raw['image'])
    print(target)
