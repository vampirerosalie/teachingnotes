"""Restore the exact production illustrations from the verified delivered April PDF."""
from pathlib import Path
import hashlib, io, json
import pymupdf as fitz
from PIL import Image

b = Path(__file__).parent
m = json.loads((b / 'asset_manifest.json').read_text(encoding='utf-8'))
p = b / 'Form_3_English_April_2027_Units_7_8.pdf'
assert hashlib.sha256(p.read_bytes()).hexdigest() == m['pdf_sha256'], 'Use the exact delivered PDF'
d = fitz.open(p)
(b / 'assets').mkdir(exist_ok=True)
for a in m['assets']:
    im = Image.open(io.BytesIO(d.extract_image(a['xref'])['image'])).convert('RGB')
    assert hashlib.sha256(im.tobytes()).hexdigest() == a['pixel_sha256']
    im.save(b / 'assets' / a['file'])
print('Restored', len(m['assets']), 'verified images')
