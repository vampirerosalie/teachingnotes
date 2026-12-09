from pathlib import Path
import json, hashlib, re, io
import pymupdf as fitz
from PIL import Image

BASE=Path(__file__).parent
pdf=BASE/'Form_3_English_March_2027_Units_5_6.pdf'
d=fitz.open(pdf)
R=json.loads((BASE/'reading.json').read_text(encoding='utf-8'))
G=json.loads((BASE/'grammar_writing.json').read_text(encoding='utf-8'))
L=json.loads((BASE/'listening.json').read_text(encoding='utf-8'))
log=json.loads((BASE/'layout_log.json').read_text(encoding='utf-8'))
index=json.loads((BASE/'page_index.json').read_text(encoding='utf-8'))
assert len(d)==46 and len(index)==46
assert [p['page'] for p in index]==list(range(1,47))
assert len(G['vocabulary'])==40 and len(G['grammar_practice'])==20 and len(G['essays'])==2
assert [sum(v['week']==w for v in G['vocabulary']) for w in range(1,5)]==[10]*4
assert [q['number'] for q in R['part1']]==list(range(1,13))
assert [q['number'] for q in R['part2']['answers']]==list(range(13,23))
assert [q['number'] for q in R['part3']['questions']]==list(range(23,33))
assert [q['number'] for q in R['part4']['questions']]==list(range(33,43))
assert [a['number'] for p in R['part5'] for a in p['answers']]==list(range(43,55))

def norm(s):
    return re.sub(r'\s+',' ',s.replace('’',"'").replace('–','-').replace('—',' - ')).strip().lower()

texts=[p.get_text() for p in d]
full=norm(' '.join(texts))
for pn,limit,page in [(3,3,7),(4,5,9)]:
    for q in R['part'+str(pn)]['questions']:
        assert norm(q['answer']) in norm(texts[page]),(q['number'],q['answer'])
        assert len(q['answer'].split())<=limit
assert 'after the trial' not in norm(texts[8])
assert norm('Group that would keep the reopened room in good condition') in norm(texts[8])
for v in G['vocabulary']:
    assert norm(v['word']) in norm(texts[29]),v['word']
# Check actual glyph bounds, not merely allocated Paragraph widths.
for b in d[29].get_text('dict')['blocks']:
    if b['type']!=0:continue
    for ln in b['lines']:
        for s in ln['spans']:
            if 'SimSun' not in s['font']:continue
            right=291.64 if s['bbox'][0]<300 else 552.28
            assert s['bbox'][2]<=right-5,(s['text'],s['bbox'],right)
for e in G['essays']:
    assert norm(e['model']) in norm(texts[36]),e['title']
    assert len(e['notes'])==5
    assert all(re.match(r'^(What|Where|Who|How|Why)\b.+\?$',q) for q in e['notes'])
    assert len(e['model'].split())==e['model_word_count']
assert 'planning your answer' not in full
assert not G.get('metadata',{}).get('include_writing_planning_page',False)

overlaps=[]
for i,a in enumerate(log):
    assert 0<=a['x'] and a['x']+a['w']<=596
    assert a['top']>=0 and a['top']+a['h']<=805,(a['page'],a['text'])
    for b in log[i+1:]:
        if a['page']!=b['page']:continue
        ox=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x'])
        oy=min(a['top']+a['h'],b['top']+b['h'])-max(a['top'],b['top'])
        if ox>1 and oy>1:overlaps.append([a['page'],a['text'][:55],b['text'][:55],ox,oy])
assert not overlaps,overlaps
fonts=sorted({s['font'] for p in d for b in p.get_text('dict')['blocks'] if b['type']==0 for l in b['lines'] for s in l['spans']})
assert all('TimesNewRoman' in f or 'SimSun' in f for f in fonts),fonts
for p in d:
    assert abs(p.rect.width-595.276)<.1 and abs(p.rect.height-841.89)<.1
    assert p.get_text().strip()

# All production illustrations are recoverable from the delivered PDF.
# Thus large generated PNGs need not remain on the user's computer.
xrefs=sorted({im[0] for p in d for im in p.get_images(full=True)})
byhash={}
for x in xrefs:
    im=Image.open(io.BytesIO(d.extract_image(x)['image'])).convert('RGB')
    byhash[hashlib.sha256(im.tobytes()).hexdigest()]={'xref':x,'size':list(im.size)}
used=[f'prompt_{i:02}.png' for i in range(1,13)]+['grammar_unit5.png','grammar_unit6.png','listening.png']
assets=[]
for name in used:
    im=Image.open(BASE/'assets'/name).convert('RGB')
    h=hashlib.sha256(im.tobytes()).hexdigest()
    assert h in byhash,('image not recoverable',name)
    assets.append({'file':name,'pixel_sha256':h,**byhash[h]})
manifest={'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'pdf_name':pdf.name,'pages':len(d),'image_count':len(assets),'assets':assets}
(BASE/'asset_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
report={'pdf':pdf.name,'bytes':pdf.stat().st_size,'sha256':manifest['pdf_sha256'],'pages':len(d),'text_overlap_count':len(overlaps),'fonts':fonts,'max_text_bottom':max(a['top']+a['h'] for a in log),'recoverable_images':len(assets),'reading_answers_in_passages':20,'vocabulary_items':40,'grammar_items':20,'essay_models':2,'q32_correction_verified':True}
(BASE/'master_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))

