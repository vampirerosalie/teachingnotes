"""May content/integrity checks. This program makes no visual-pass claims."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib, io, json, re
import pymupdf as fitz
from PIL import Image

BASE=Path(__file__).parent
PDF=BASE/'Form_3_English_May_2027_Unit_9.pdf'
def read(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
def norm(s):
    return re.sub(r'\s+',' ',str(s).replace('’',"'").replace('‘',"'").replace('–','-').replace('—',' - ').replace('\u2011','-')).strip().lower()
NUMBERS=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty']
def spoken_norm(s):
    s=norm(s)
    for n,w in enumerate(NUMBERS):
        s=re.sub(r'\bhalf past '+w+r'\b',f'{n}:30',s)
        s=re.sub(r'\b'+w+r' thirty\b',f'{n}:30',s)
    s=re.sub(r'\b(\d{1,2})[.:](\d{2})\b',r'\1:\2',s)
    for n,w in reversed(list(enumerate(NUMBERS))):s=re.sub(r'\b'+w+r'\b',str(n),s)
    return s.replace('-',' ')

def main():
    if not PDF.is_file():raise FileNotFoundError('Build May PDF first: '+str(PDF))
    pdf_bytes=PDF.read_bytes();d=fitz.open(stream=pdf_bytes,filetype='pdf');R=read('reading.json');G=read('grammar_writing.json');L=read('listening.json')
    log=read('layout_log.json');index=read('page_index.json')
    errors=[];check_count=0
    def check(ok,label,detail=None):
        nonlocal check_count
        check_count+=1
        if not ok:errors.append({'check':label,'detail':detail})
    def pages(section=None,title=None):
        return [p['page'] for p in index if (section is None or p['section']==section) and (title is None or p['title']==title)]
    def one(section=None,title=None):
        result=pages(section,title)
        if len(result)!=1:raise ValueError(f'Expected one page for {section}/{title}: {result}')
        return result[0]
    texts={i+1:p.get_text() for i,p in enumerate(d)}
    def text(pn):return norm(texts[pn])
    digest=hashlib.sha256(pdf_bytes).hexdigest()
    check(len(d)==G['metadata']['expected_pdf_pages']==55,'55 pages',len(d))
    check([p['page'] for p in index]==list(range(1,len(d)+1)),'index matches PDF')
    check('May 2027' in (d.metadata.get('title') or '') and 'Unit 9' in (d.metadata.get('title') or ''),'May PDF title')
    check([q['number'] for q in R['part1']]==list(range(1,13)),'Reading1-12')
    check([q['number'] for q in R['part2']['answers']]==list(range(13,23)),'Reading13-22')
    for pn,a,b in [(3,23,33),(4,33,43)]:check([q['number'] for q in R['part'+str(pn)]['questions']]==list(range(a,b)),f'Reading Part{pn} numbering')
    check(len(R['part5'])==2 and [a['number'] for p in R['part5'] for a in p['answers']]==list(range(43,55)),'Reading43-54')
    for q in R['part1']:
        check(len(q['options'])==3 and q['answer'] in 'ABC',f'Reading Q{q["number"]} choices')
        pn=pages(section='Reading Part 1')[(q['number']-1)//2]
        for s in [q['question']]+q['options']:check(norm(s) in text(pn),f'Reading Q{q["number"]} text printed',s)
    markers=re.findall(r'\[\[(\d+)\|([^\]]+)\]\]',' '.join(R['part2']['paragraphs']))
    check([int(n) for n,_ in markers]==list(range(13,23)),'Part2 ten marked errors')
    for a in R['part2']['answers']:check(len(a['correction'].split())==1,'Part2 correction one word',a['number'])
    key_page=one(title='PART 3 - Answers');reading_count=0
    for pn,limit in [(3,3),(4,5)]:
        source=one(section='PART '+str(pn))
        for q in R['part'+str(pn)]['questions']:
            check(norm(q['answer']) in text(source),f'Q{q["number"]} primary answer in source',q['answer'])
            for a in [q['answer']]+q.get('alternatives',[]):check(len(a.split())<=(1 if q['number'] in (41,42) else limit),'Reading word limit',[q['number'],a])
            check(norm(str(q['number'])+'. '+q['answer']) in text(key_page),'Reading key printed',q['number'])
            reading_count+=1
    check([q['number'] for q in R['part4']['questions'][:8] if q['kind']=='blank']==[36,38,40],'Part4 inline blanks retained')
    for q in R['part4']['questions'][-2:]:check(not re.search(r'paragraph|para\.?\s*\d|line\s*\d',q['prompt'],re.I),'Q41/42 no location hints',q['number'])
    for p in R['part5']:
        check([o['letter'] for o in p['options']]==list('ABCDEFGH'),'Part5 A-H')
        check(len(p['answers'])==6 and len(set(a['letter'] for a in p['answers']))==6 and all(a['letter'] in 'ABCDEFGH' for a in p['answers']),'Part5 six distinct valid keys')

    note_keys=[n['asset_key'] for n in G['grammar_notes']]
    check(len(note_keys)==6 and len(set(note_keys))==6 and note_keys[:2]==['u9_passive_core','u9_passive_extension'],'six grammar records; original two retained first')
    check(len(pages(section='Grammar notes'))==6 and all(len(n['sections'])==4 for n in G['grammar_notes']),'six grammar pages/four panels each')
    check([q['number'] for q in G['grammar_practice']]==list(range(1,45)),'grammar1-44')
    grammar_key_pages=pages(title='Grammar practice - Answers')
    key_splits=[10,10,8,8,8]
    check(key_splits==[10,10,8,8,8] and len(grammar_key_pages)==len(key_splits),'five grammar answer pages in 10/10/8/8/8 split')
    key_page_by_number={};offset=0
    for pn,amount in zip(grammar_key_pages,key_splits):
        for q in G['grammar_practice'][offset:offset+amount]:key_page_by_number[q['number']]=pn
        offset+=amount
    for q in G['grammar_practice']:
        pn=key_page_by_number.get(q['number'])
        check(pn is not None and norm(str(q['number'])+'. '+q['answer']) in text(pn),'Grammar primary key printed',q['number'])
        check(pn is not None and norm(q['reason']) in text(pn),'Grammar explanation printed',q['number'])
    vocab_page=one(section='Vocabulary')
    check([v['number'] for v in G['vocabulary']]==list(range(1,41)),'vocabulary1-40')
    check([sum(v['week']==w for v in G['vocabulary']) for w in range(1,5)]==[10]*4,'ten vocab/week')
    check(len(set(v['word'].lower() for v in G['vocabulary']))==40,'no duplicate vocabulary')
    kinds=Counter(v['kind'] for v in G['vocabulary'])
    check(kinds['phrasal verb']>0 and kinds['idiom']>0,'PV and idioms present')
    for v in G['vocabulary']:check(norm(v['word']) in text(vocab_page),'vocabulary headword printed',v['word'])
    cjk_count=0
    for b in d[vocab_page-1].get_text('dict')['blocks']:
        if b['type']!=0:continue
        for ln in b['lines']:
            for s in ln['spans']:
                if 'SimSun' not in s['font']:continue
                cjk_count+=1;right=291.64 if s['bbox'][0]<300 else 552.28
                check(s['bbox'][2]<=right-5,'actual Chinese glyph bounds',[s['text'],s['bbox'],right])
    model_page=one(title='Writing models');counts=[]
    check(len(G['essays'])==1,'one essay')
    for e in G['essays']:
        count=len(e['model'].split());counts.append(count)
        check(count==e['model_word_count'] and 100<=count<=140,'model actual/about120 count',[e['number'],count,e['model_word_count']])
        check(norm(e['model']) in text(model_page),'complete model printed',e['number'])
        check(len(e['notes'])==5 and all(re.match(r'^(What|Where|Who|How|Why|When)\b.+\?$',q) for q in e['notes']),'five full WH questions',e['number'])
        pn=one(title='QUESTION '+str(e['number'])+' - Essay Writing')
        for q in e['notes']:check(norm(q) in text(pn),'WH prompt printed',q)
    check(all('planning your answer' not in text(pn) for pn in texts),'no standalone planning page')
    check(not G.get('metadata',{}).get('include_writing_planning_page',False),'planning page disabled')
    em=G['email'];count=len(em['model'].split())
    check(count==em['model_word_count'] and 70<=count<=90,'email model about80 words',[count,em['model_word_count']])
    check(norm(em['model']) in text(model_page),'complete email model printed')
    ep=one(title='QUESTION 1 - Email Writing')
    check(norm(em['prompt']) in text(ep),'incoming email complete')
    check('in about 80 words, write an email to '+em['sender'].lower()+'.' in text(ep),'exact email instruction')
    check(not re.search(r'\((PV|ID)\)',texts[vocab_page]),'no PV/ID vocabulary labels')

    answers=[]
    for pn in range(1,6):
        p=L['part'+str(pn)];items=p.get('items',p.get('answers',[]));answers.extend(items)
        check(len(items)==5 and 'example' in p,f'Listening Part{pn} five items/example')
        check('twice' in p['instruction'].lower(),f'Listening Part{pn} repeat instruction')
        if pn in (1,3):
            for q in [p['example']]+items:check(len(q['options'])==3 and q['answer'] in 'ABC',f'Listening Part{pn} ABC')
        if pn==2:
            check([o['letter'] for o in p['options']]==list('ABCDEFGH'),'Listening matching A-H')
            used=[p['example']['answer']]+[q['answer'] for q in items]
            check(len(set(used))==6 and all(a in 'ABCDEFGH' for a in used),'matching six distinct used options')
        if pn in (4,5):
            script=spoken_norm(' '.join(u['text'] for u in p['dialogue']))
            for q in items:
                aa=[q['answer']]+q.get('alternatives',[])
                check(all(len(a.split())<=3 for a in aa),'Listening word limit',[q['number'],aa])
                check(any(spoken_norm(a) in script for a in aa),'Listening form key in script (normalised numbers)',[q['number'],aa])
    check([q['number'] for q in answers]==list(range(1,26)),'Listening1-25')
    key_text=norm(' '.join(texts[p] for p in pages(title='Listening - Answers and explanations')))
    for q in answers:check(norm(str(q['number'])+'. '+q['answer']) in key_text,'Listening key printed',q['number'])
    transcript=norm(' '.join(texts[p] for p in pages(section='Transcripts')));utterances=[]
    for q in [L['part1']['example']]+L['part1']['items']:utterances.extend(q['dialogue'])
    for pn in (2,3,4,5):
        if pn==3:utterances.extend(L['part3']['example']['dialogue'])
        utterances.extend(L['part'+str(pn)]['dialogue'])
    for u in utterances:check(norm(u['speaker']+': '+u['text']) in transcript,'complete transcript utterance',u)

    overlaps=[];groups=defaultdict(list)
    for a in log:
        check(a['page'] in texts and 0<=a['x'] and a['x']+a['w']<=596 and a['top']>=0 and a['top']+a['h']<=805,'allocated paragraph on page',a)
        groups[a['page']].append(a)
    for pn,items in groups.items():
        for i,a in enumerate(items):
            for b in items[i+1:]:
                ox=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x'])
                oy=min(a['top']+a['h'],b['top']+b['h'])-max(a['top'],b['top'])
                if ox>1 and oy>1:overlaps.append([pn,a['text'][:70],b['text'][:70],ox,oy])
    check(not overlaps,'no logged text overlaps',overlaps)
    fonts=sorted({s['font'] for p in d for b in p.get_text('dict')['blocks'] if b['type']==0 for ln in b['lines'] for s in ln['spans']})
    check(all('TimesNewRoman' in f or 'SimSun' in f for f in fonts),'approved fonts',fonts)
    # ReportLab may retain an unused base14 Helvetica resource. Check only
    # resources whose font names occur in actual text spans.
    used_font_xrefs={f[0] for p in d for f in p.get_fonts() if f[3].split('+')[-1] in fonts}
    for xref in used_font_xrefs:check(bool(d.extract_font(xref)[3]),'used text font embedded',xref)
    for pn,p in enumerate(d,1):
        check(abs(p.rect.width-595.276)<.1 and abs(p.rect.height-841.89)<.1,'A4',pn)
        check(bool(p.get_text().strip()),'page has text/footer',pn)
    by_hash={}
    for xref in sorted({im[0] for p in d for im in p.get_images(full=True)}):
        im=Image.open(io.BytesIO(d.extract_image(xref)['image'])).convert('RGB')
        by_hash[hashlib.sha256(im.tobytes()).hexdigest()]={'xref':xref,'size':list(im.size)}
    used=[f'prompt_{i:02}.png' for i in range(1,13)]+['grammar_'+k+'.png' for k in note_keys]+['listening.png'];assets=[]
    check(len(used)==19,'19 required image assets')
    for name in used:
        path=BASE/'assets'/name;check(path.is_file(),'required art file exists',name)
        if not path.is_file():continue
        im=Image.open(path).convert('RGB');h=hashlib.sha256(im.tobytes()).hexdigest()
        check(h in by_hash,'production pixels recoverable',name)
        if h in by_hash:assets.append({'file':name,'pixel_sha256':h,**by_hash[h]})
    report={'status':'passed' if not errors else 'failed','checked_at_utc':datetime.now(timezone.utc).isoformat(),'pdf':PDF.name,'bytes':PDF.stat().st_size,'sha256':digest,'pages':len(d),'check_count':check_count,'errors':errors,'fonts':fonts,'text_overlap_count':len(overlaps),'max_logged_text_bottom':max(a['top']+a['h'] for a in log),'recoverable_images':len(assets),'reading_primary_answers_checked_in_passages':reading_count,'vocabulary_items':len(G['vocabulary']),'vocabulary_kinds':dict(kinds),'cjk_glyph_spans_checked':cjk_count,'grammar_items':len(G['grammar_practice']),'essay_model_word_counts':counts,'listening_items':len(answers),'transcript_utterances_checked':len(utterances),'scope':'Automated source/extracted-text/log-geometry/font/image-integrity checks only. No image-text proofreading, semantic uniqueness, paraphrase quality, audio matching or human visual-inspection claim.'}
    (BASE/'master_checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    for a in assets:
        a['pages']=[pn for pn,p in enumerate(d,1) if any(im[0]==a['xref'] for im in p.get_images(full=True))]
    if not errors:(BASE/'asset_manifest.json').write_text(json.dumps({'pdf_sha256':digest,'pdf_name':PDF.name,'pages':len(d),'image_count':len(assets),'assets':assets},indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()

