"""Replace editable February Latin font resources; never touch page content streams."""
from pathlib import Path
import hashlib, json, re
import pymupdf as fitz
from reportlab.pdfbase.ttfonts import TTFontFile
from reportlab.pdfbase import pdfmetrics

B = Path(__file__).parent
SRC = B / 'february.pdf'
OUT = B / 'february_times_trial.pdf'
doc = fitz.open(SRC)
font_files = {'regular':'times.ttf', 'bold':'timesbd.ttf', 'italic':'timesi.ttf', 'bolditalic':'timesbi.ttf'}
psnames = {'regular':'TimesNewRomanPSMT', 'bold':'TimesNewRomanPS-BoldMT', 'italic':'TimesNewRomanPS-ItalicMT', 'bolditalic':'TimesNewRomanPS-BoldItalicMT'}
reports = []

def ref(key):
    m = re.match(r'(\d+)\s+\d+\s+R', key)
    return int(m.group(1)) if m else None

def new_object(text):
    n=doc.get_new_xref(); doc.update_object(n,text); return n

def new_stream(data, extra=''):
    n=new_object('<< '+extra+' >>'); doc.update_stream(n,data); return n

def unicode_map(cmap):
    out={}
    for block in re.findall(r'beginbfchar(.*?)endbfchar',cmap,re.S):
        for a,b in re.findall(r'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>',block):
            s=bytes.fromhex(b).decode('utf-16-be')
            if len(s)==1: out[int(a,16)]=ord(s)
    for block in re.findall(r'beginbfrange(.*?)endbfrange',cmap,re.S):
        for a,b,c in re.findall(r'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>',block):
            av,bv,cv=int(a,16),int(b,16),int(c,16)
            for i in range(av,bv+1): out[i]=cv+i-av
    return out

def replace_descriptor(old_xref, name, data):
    # Keeping descriptor metrics retains the original text extent and baselines.
    desc=new_object(doc.xref_object(old_xref,compressed=False))
    file=new_stream(data, '/Length1 %d'%len(data))
    doc.xref_set_key(desc,'FontFile2',f'{file} 0 R')
    doc.xref_set_key(desc,'FontName','/'+name)
    return desc

seen=set()
for page in doc:
    for entry in page.get_fonts(full=True):
        xref,ext,kind,base,*_=entry
        if xref in seen: continue
        seen.add(xref)
        if 'LiberationSerif' not in base and 'Liberation Serif' not in base and base!='Times-Roman': continue
        style='bolditalic' if 'Bold' in base and 'Italic' in base else 'bold' if 'Bold' in base else 'italic' if 'Italic' in base else 'regular'
        fp=Path('C:/Windows/Fonts')/font_files[style]
        target=TTFontFile(str(fp))
        target_name='FEBTNR+'+psnames[style]
        cmapref=ref(doc.xref_get_key(xref,'ToUnicode')[1])
        umap=unicode_map(doc.xref_stream(cmapref).decode('latin1')) if cmapref else {}
        if kind=='Type0':
            descendants=doc.xref_get_key(xref,'DescendantFonts')[1]
            child=int(re.search(r'(\d+)\s+0\s+R',descendants).group(1))
            desc=ref(doc.xref_get_key(child,'FontDescriptor')[1])
            gidmap=bytearray((max(umap)+1)*2)
            missing=[]
            for cid,uni in umap.items():
                gid=target.charToGlyph.get(uni,0)
                gidmap[cid*2:cid*2+2]=gid.to_bytes(2,'big')
                if not gid and uni: missing.append(uni)
            gm=new_stream(bytes(gidmap))
            nd=replace_descriptor(desc,target_name,fp.read_bytes())
            doc.xref_set_key(child,'FontDescriptor',f'{nd} 0 R')
            doc.xref_set_key(child,'CIDToGIDMap',f'{gm} 0 R')
            doc.xref_set_key(child,'BaseFont','/'+target_name)
            doc.xref_set_key(xref,'BaseFont','/'+target_name)
            reports.append({'xref':xref,'old':base,'new':target_name,'type':kind,'mapped_codes':len(umap),'unavailable_unicode_in_unused_font_cmap':missing})
        elif kind=='TrueType':
            desc=ref(doc.xref_get_key(xref,'FontDescriptor')[1])
            codes=[umap.get(i,0) for i in range(max(umap)+1)]
            nd=replace_descriptor(desc,target_name,target.makeSubset(codes))
            doc.xref_set_key(xref,'FontDescriptor',f'{nd} 0 R')
            doc.xref_set_key(xref,'BaseFont','/'+target_name)
            reports.append({'xref':xref,'old':base,'new':target_name,'type':kind,'mapped_codes':len(umap)})
        elif kind=='Type1' and base=='Times-Roman':
            # The only rendered uses are page-number digits; encode WinAnsi exactly.
            codes=[]
            for i in range(256):
                try: codes.append(ord(bytes([i]).decode('cp1252')))
                except UnicodeDecodeError: codes.append(0)
            file=new_stream(target.makeSubset(codes))
            desc=new_object('<< /Type /FontDescriptor /FontName /'+target_name+' /Flags 4 /FontBBox [-568 -307 2000 1007] /ItalicAngle 0 /Ascent 683 /Descent -217 /CapHeight 662 /StemV 80 /FontFile2 '+str(file)+' 0 R >>')
            widths=[]
            for uni in codes:
                widths.append(pdfmetrics.stringWidth(chr(uni),'Times-Roman',1000) if uni else 0)
            cmap=['/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def /CMapName /FEBTimesRoman def /CMapType 2 def 1 begincodespacerange <00> <FF> endcodespacerange']
            for i in range(0,256,64):
                cmap.append('64 beginbfchar')
                cmap.extend('<%02X> <%04X>'%(j,codes[j]) for j in range(i,i+64))
                cmap.append('endbfchar')
            cmap.append('endcmap CMapName currentdict /CMap defineresource pop end end')
            cm=new_stream('\n'.join(cmap).encode())
            doc.update_object(xref,'<< /Type /Font /Subtype /TrueType /BaseFont /'+target_name+' /FirstChar 0 /LastChar 255 /FontDescriptor '+str(desc)+' 0 R /ToUnicode '+str(cm)+' 0 R /Widths ['+' '.join(str(x) for x in widths)+'] >>')
            reports.append({'xref':xref,'old':base,'new':target_name,'type':kind,'mapped_codes':256})
        else: raise RuntimeError((xref,kind,base))

doc.save(OUT,garbage=0,deflate=False)
outdoc=fitz.open(OUT); srcdoc=fitz.open(SRC)
def stream_hashes(d, kind):
    result={}
    for x in range(1,d.xref_length()):
        if d.xref_is_stream(x) and d.xref_get_key(x,'Subtype')[1]==kind:
            result[x]=hashlib.sha256(d.xref_stream(x)).hexdigest()
    return result

invariants={'page_count':len(outdoc)==len(srcdoc),'page_sizes':all(a.rect==b.rect for a,b in zip(srcdoc,outdoc)),
    'page_content_streams_identical':all([srcdoc.xref_stream(x) for x in a.get_contents()]==[outdoc.xref_stream(x) for x in b.get_contents()] for a,b in zip(srcdoc,outdoc)),
    'image_streams_identical':stream_hashes(srcdoc,'/Image')==stream_hashes(outdoc,'/Image'),
    'form_streams_identical':stream_hashes(srcdoc,'/Form')==stream_hashes(outdoc,'/Form'),
    'text_identical_per_page':all(a.get_text()==b.get_text() for a,b in zip(srcdoc,outdoc)),
    'drawing_objects_identical_per_page':all(a.get_drawings()==b.get_drawings() for a,b in zip(srcdoc,outdoc))}

def chars(p):
    return [(s['font'],s['size'],c['c'],c['origin']) for b in p.get_text('rawdict')['blocks'] if 'lines'in b for l in b['lines'] for s in l['spans'] for c in s['chars']]
diffs=[]
for i,(a,b) in enumerate(zip(srcdoc,outdoc),1):
    aa,bb=chars(a),chars(b)
    if len(aa)!=len(bb): diffs.append({'page':i,'count_before':len(aa),'count_after':len(bb)});continue
    for ca,cb in zip(aa,bb):
        if ca[1:]!=cb[1:]:
            if ca[1]!=cb[1] or ca[2]!=cb[2] or max(abs(x-y) for x,y in zip(ca[3],cb[3]))>0.001:
                diffs.append({'page':i,'before':ca,'after':cb})
invariants['character_origins_and_sizes_identical_0_001pt']=not diffs
invariants['character_origin_differences']=diffs[:25]
result={'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'candidate_bytes':OUT.stat().st_size,'converted_resources':reports,'invariants':invariants}
(B/'feb_trial_report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='converted_resources'},ensure_ascii=True,indent=2))
