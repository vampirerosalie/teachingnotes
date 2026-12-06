"""Compare printed answer material against source; no semantic/visual claims."""
from pathlib import Path
from datetime import datetime, timezone
import json, re, hashlib
import pymupdf as fitz

B=Path(__file__).resolve().parent.parent
def read(n):return json.loads((B/n).read_text(encoding='utf-8'))
def norm(s):return re.sub(r'\s+',' ',str(s).replace('’',"'").replace('‘',"'").replace('–','-').replace('—',' - ')).strip().lower()
raw=(B/'Form_3_English_April_2027_Units_7_8.pdf').read_bytes()
d=fitz.open(stream=raw,filetype='pdf')
R=read('reading.json');G=read('grammar_writing.json');L=read('listening.json')
texts={pn:norm(d[pn-1].get_text()) for pn in range(34,50)}
checks=[]
def has(pn,s,label):checks.append({'page':pn,'check':label,'passed':norm(s) in texts[pn],'expected':s})
for q in R['part1']:
    pn=34+(q['number']-1)//6
    has(pn,f"{q['number']}. {q['answer']}",f"Reading {q['number']} key")
    has(pn,q['options']['ABC'.index(q['answer'])],f"Reading {q['number']} correct option")
    has(pn,q['reason'],f"Reading {q['number']} explanation")
for q in R['part2']['answers']:
    has(36,q['correction'],f"Reading {q['number']} correction")
    has(36,q['reason'],f"Reading {q['number']} explanation")
for part in ['part3','part4']:
    for q in R[part]['questions']:
        has(37,f"{q['number']}. {q['answer']}",f"Reading {q['number']} key")
        for a in q.get('alternatives',[]):has(37,a,f"Reading {q['number']} alternative")
for p in R['part5']:
    for q in p['answers']:has(37,f"{q['number']}. {q['letter']}",f"Reading {q['number']} key")
for q in G['grammar_practice']:
    pn=38+(q['number']-1)//10
    has(pn,f"{q['number']}. {q['answer']}",f"Grammar {q['number']} key")
    has(pn,q['reason'],f"Grammar {q['number']} explanation")
    for a in q.get('alternatives',[]):has(pn,a,f"Grammar {q['number']} alternative")
for e in G['essays']:
    has(40,e['title'],f"Essay {e['number']} title")
    has(40,e['model'],f"Essay {e['number']} model")
    has(40,f"({e['model_word_count']} words)",f"Essay {e['number']} word count")
for p in range(1,6):
    part=L['part'+str(p)]
    for q in part.get('items',part.get('answers',[])):
        if 'answer' not in q:continue
        n=q['number'];pn=41 if n<=9 else 42 if n<=18 else 43
        has(pn,f"{n}. {q['answer']}",f"Listening {n} key")
        has(pn,q['reason'],f"Listening {n} explanation")
        for a in q.get('alternatives',[]):has(pn,a,f"Listening {n} alternative")
report={'pdf_sha256':hashlib.sha256(raw).hexdigest(),'checked_at_utc':datetime.now(timezone.utc).isoformat(),
        'source_snapshot_sha256':{n:hashlib.sha256((B/n).read_bytes()).hexdigest() for n in ['reading.json','grammar_writing.json','listening.json']},
        'checks':len(checks),'missing':[c for c in checks if not c['passed']],
        'scope':'Printed answers, currently allowed alternatives, explanation text and models match source. Does not detect extra stale alternatives, image text, semantic answer correctness or layout.'}
(B/'audit/printed_answer_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
