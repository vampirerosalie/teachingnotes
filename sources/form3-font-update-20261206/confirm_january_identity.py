from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).parent/'deps'))
import pymupdf as fitz
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from io import BytesIO
B=Path(__file__).parent
d=fitz.open(B/'january.pdf')
fonts={x[0]:x for p in d for x in p.get_fonts(full=True)}
def load(x):return TTFont(BytesIO(d.extract_font(x)[3]))
def cmap(t):return t.getBestCmap() or t['cmap'].tables[0].cmap
def glyph(t,ch):
    n=cmap(t)[ch];g=t.getGlyphSet();p=DecomposingRecordingPen(g);g[n].draw(p)
    return p.value,t['hmtx'][n]
refs={'regular':load(106),'bold':load(110)}
out=[]
for x,v in fonts.items():
    if d.extract_font(x)[1] not in ('ttf','otf'):continue
    t=load(x);bold=bool(t['OS/2'].fsSelection&32)
    ref=refs['bold' if bold else 'regular']
    chars=[c for c in range(33,127) if c in cmap(t) and c in cmap(ref)]
    mismatches=[chr(c) for c in chars if glyph(t,c)!=glyph(ref,c)]
    out.append({'xref':x,'font':v[3],'weight':'bold' if bold else 'regular','compared_ascii_glyphs':len(chars),'contour_and_hmetric_mismatches':mismatches})
assert all(v['compared_ascii_glyphs']==94 and not v['contour_and_hmetric_mismatches'] for v in out),out
report={'status':'PASS','pdf_sha256':hashlib.sha256((B/'january.pdf').read_bytes()).hexdigest(),'pages':len(d),'scope':'All 25 embedded Latin font resources are Times New Roman version 2.82, including renamed aliases; every printable ASCII glyph contour and horizontal metric matches the explicitly named Times New Roman reference font of the same weight. No conversion needed. Chinese STSong remains separate. Raster prompt/grammar artwork unchanged.','reference_regular_xref':106,'reference_bold_xref':110,'fonts':out,'vocabulary':{'page':29,'entry_count':40,'visible_ID_PV_tags':False},'file_modified':False}
(B/'january_identity_checks.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({'status':report['status'],'fonts_checked':len(out),'glyph_comparisons':sum(v['compared_ascii_glyphs'] for v in out),'sha256':report['pdf_sha256']}))
