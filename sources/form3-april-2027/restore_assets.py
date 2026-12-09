"""Restore exact production image pixels from the current delivered PDF."""
from pathlib import Path
import argparse,hashlib,io,json
import pymupdf as fitz
from PIL import Image
B=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pdf',type=Path,default=B/'Form_3_English_April_2027_Units_7_8.pdf')
    p.add_argument('--manifest',type=Path,default=B/'asset_manifest.json')
    p.add_argument('--check-only',action='store_true')
    a=p.parse_args();m=json.loads(a.manifest.read_text(encoding='utf-8'));raw=a.pdf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==m['pdf_sha256'],'Use the exact delivered PDF bound by the manifest'
    d=fitz.open(stream=raw,filetype='pdf');assert len(d)==m['pages']
    assert len(m['assets'])==m['image_count']
    names=[e['file'] for e in m['assets']]
    assert len(set(names))==len(names) and all(Path(n).name==n for n in names)
    restored=[]
    for e in m['assets']:
        im=Image.open(io.BytesIO(d.extract_image(e['xref'])['image'])).convert('RGB')
        assert hashlib.sha256(im.tobytes()).hexdigest()==e['pixel_sha256'],e['file']
        assert list(im.size)==e['size'],e['file']
        restored.append((e['file'],im))
    if not a.check_only:
        (B/'assets').mkdir(exist_ok=True)
        for name,im in restored:im.save(B/'assets'/name)
    print(json.dumps({'status':'verified' if a.check_only else 'restored','pages':len(d),'images':len(restored),'pdf_sha256':m['pdf_sha256']}))
if __name__=='__main__':main()
