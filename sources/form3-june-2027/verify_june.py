"""Content and geometry checks; manual visual review is recorded separately."""
from pathlib import Path
from collections import Counter
import json, re, hashlib
import pymupdf as fitz
from PIL import Image
B=Path(__file__).parent
R=json.loads((B/'reading.json').read_text(encoding='utf-8'))
G=json.loads((B/'grammar_writing.json').read_text(encoding='utf-8'))
I=json.loads((B/'page_index.json').read_text(encoding='utf-8'))
L=json.loads((B/'layout_log.json').read_text(encoding='utf-8'))
P=B/'Form_3_English_June_2027_Unit_10.pdf'
d=fitz.open(P)
checks=[]
def check(ok,name,detail=None):checks.append(dict(pass_=bool(ok),name=name,detail=detail))
def norm(s):return re.sub(r'\s+',' ',s.replace('’',"'").replace('–','-').replace('—',' - ')).strip().lower()
T=[norm(p.get_text()) for p in d]
def pages(s):return [x['page'] for x in I if x['section']==s]
def printed(s,ps):return any(norm(s) in T[p-1] for p in ps)
check(len(d)==33,'33 total pages',len(d))
check(I[24]['section']=='Vocabulary' and I[25]['section']=='Answers','25 student pages before answer section')
check([x['page'] for x in I]==list(range(1,len(d)+1)),'continuous page index')
check('June 2027' in d.metadata['title'] and 'Unit 10' in d.metadata['title'],'June Unit10 PDF metadata')
check(not any('listening' in x['section'].lower() or 'transcript' in x['section'].lower() for x in I),'No listening or transcripts')
check(not any('planning your answer' in t for t in T),'No standalone planning lesson')
for s,n in [('Reading Part 1',6),('Grammar notes',3),('Grammar practice',3),('Writing',2),('Writing continuation - Question 2',1),('Vocabulary',1)]:
    check(len(pages(s))==n,s+' page count',pages(s))
for p in d:
    check(abs(p.rect.width-595.276)<.1 and abs(p.rect.height-841.89)<.1,'A4 page '+str(p.number+1))
    fonts=[f[3] for f in p.get_fonts()]
    check(all(any(k in f for k in ['TimesNewRoman','SimSun']) for f in fonts),'Embedded text font family p'+str(p.number+1),fonts)
    check(str(p.number+1) in p.get_text(),'Page number p'+str(p.number+1))
check([q['number'] for q in R['part1']]==list(range(1,13)),'Part1 numbering')
check(Counter(q['answer'] for q in R['part1'])==dict(A=4,B=4,C=4),'Part1 balanced answer positions')
for q in R['part1']:
    n=q['number'];pn=(n+1)//2
    check(len(q['options'])==3 and q['answer'] in 'ABC','Part1 three options '+str(n))
    for s in [str(n)+'. '+q['question']]+q['options']:check(printed(s,[pn]),'Part1 printed text '+str(n),s)
    a=B/'assets'/f'prompt_{n:02}.png'
    check(a.is_file(),'Part1 image asset '+str(n))
    if a.is_file():
        w,h=Image.open(a).size;check(w/h>2,'Landscape stimulus '+str(n),(w,h))
markers=re.findall(r'\[\[(\d+)\|([^\]]+)\]\]',' '.join(R['part2']['paragraphs']))
check([int(n) for n,_ in markers]==list(range(13,23)),'Ten correction markers13-22')
for q in R['part2']['answers']:
    check(len(q['correction'].split())==1,'One-word correction '+str(q['number']))
    check(printed(q['correction'],pages('Answers')),'Correction printed '+str(q['number']))
for part,start,limit in [('part3',23,3),('part4',33,5)]:
    data=R[part];source=norm(' '.join(data['paragraphs']))
    check([q['number'] for q in data['questions']]==list(range(start,start+10)),part+' numbering')
    for q in data['questions']:
        n=q['number'];wl=1 if n>40 else limit
        check(len(q['answer'].split())<=wl,part+' word limit '+str(n),q['answer'])
        check(norm(q['answer']) in source,part+' verbatim main answer '+str(n),q['answer'])
        check(printed(q['answer'],pages('Answers')),part+' key printed '+str(n),q['answer'])
check([q['number'] for q in R['part4']['questions'] if q.get('kind')=='blank']==[36,38],'Mixed Part4 blank forms retained after Q40 refinement')
for q in R['part4']['questions'][8:]:check(not re.search(r'paragraph|line \d',q['prompt'],re.I),'No location hint '+str(q['number']))
for part in R['part5']:
    ns=[a['number'] for a in part['answers']]
    check(re.findall(r'\[\[(\d+)\]\]',' '.join(part['paragraphs']))==list(map(str,ns)),'Part5 matching gaps '+part['title'])
    check([x['letter'] for x in part['options']]==list('ABCDEFGH'),'Part5 A-H '+part['title'])
    check(len(set(a['letter'] for a in part['answers']))==6,'Part5 six used two extras '+part['title'])
    for o in part['options']:check(printed(o['text'],pages('Reading Part 5 - Sentences A-H')),'Part5 option printed',o['letter'])
check([q['number'] for q in G['grammar_practice']]==list(range(1,25)),'24 grammar items')
check(len(G['grammar_notes'])==3,'Three grammar lessons')
for q in G['grammar_practice']:
    check(printed(str(q['number'])+'. '+q['prompt'],pages('Grammar practice')),'Grammar prompt printed '+str(q['number']))
    check(printed(q['answer'],pages('Answers')),'Grammar key printed '+str(q['number']),q['answer'])
    if q['kind']=='rewrite':check(q.get('answer_lines')==2,'Two rewrite lines '+str(q['number']))
check(len(G['vocabulary'])==40 and len(set(v['word'] for v in G['vocabulary']))==40,'40 distinct vocabulary items')
check(Counter(v['week'] for v in G['vocabulary'])=={1:10,2:10,3:10,4:10},'Ten words weekly')
for v in G['vocabulary']:
    check(printed(v['word'],pages('Vocabulary')),'Vocabulary printed '+v['word'])
    check(printed(v['meaning'],pages('Vocabulary')) or norm(v['meaning']).replace(' ','') in T[24].replace(' ',''),'Chinese meaning printed '+v['word'])
check(not re.search(r'\((pv|id)\)',T[24]),'No PV/ID tags')
check(len(G['essays'])==1 and len(G['essays'][0]['notes'])==5,'One essay five bubbles')
for s in G['essays'][0]['notes']:check(printed(s,pages('Writing')),'Bubble printed '+s)
check(printed('In about 80 words, write an email to '+G['email']['sender']+'.',pages('Writing')),'Exact email instruction')
for x in L:check(x['top']>=20 and x['top']+x['h']<=805,'Text vertical bounds',{'page':x['page'],'text':x['text'][:45]})
overlaps=[]
for i,a in enumerate(L):
    for b in L[i+1:]:
        if a['page']!=b['page']:continue
        dx=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x'])
        dy=min(a['top']+a['h'],b['top']+b['h'])-max(a['top'],b['top'])
        if dx>3 and dy>2:overlaps.append([a['page'],a['text'][:40],b['text'][:40],round(dy,2)])
check(not overlaps,'No overlapping logged text boxes',overlaps)
for pn in pages('Grammar practice'):
    qs=[a for a in L if a['page']==pn and re.match(r'\d+\.',a['text'])]
    check(len(qs)==8,'Eight grammar items p'+str(pn))
    for a,b in zip(qs,qs[1:]):check(b['top']-(a['top']+a['h'])>=24,'Grammar inter-item spacing p'+str(pn))
cp=d[pages('Writing continuation - Question 2')[0]-1]
check(norm(cp.get_text())==str(cp.number+1),'Continuation contains only rules and page number')
check(len(cp.get_drawings())>=24,'Full ruled continuation page')
result={'pdf_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'pages':len(d),'student_pages':25,'checks':len(checks),'failures':[x for x in checks if not x['pass_']],'all_results':checks}
(B/'audit'/'automated_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='all_results'},ensure_ascii=False,indent=2))
raise SystemExit(bool(result['failures']))
