"""Review-scope regression checks and Poppler rendering of revised pages."""
from pathlib import Path
import json, hashlib, re, subprocess, sys
import pymupdf as fitz
B=Path(__file__).parent
P=B/'Form_3_English_June_2027_Unit_10.pdf'
before=fitz.open(B/'before_refine.pdf');after=fitz.open(P)
r=json.loads((B/'reading.json').read_text(encoding='utf8'))
g=json.loads((B/'grammar_writing.json').read_text(encoding='utf8'))
oldr=json.loads((B/'audit/refine_before_reading.json').read_text(encoding='utf8'))
oldg=json.loads((B/'audit/refine_before_grammar_writing.json').read_text(encoding='utf8'))
changed=[2,4,5,11,13,15,18,21,26,27,29,32]
checks=[]
def check(ok,label,detail=None):
    checks.append({'pass':bool(ok),'check':label,'detail':detail})
def normal(s):return re.sub(r'\s+',' ',s).strip()
check(len(before)==len(after)==33,'33 pages unchanged')
unchanged=[]
for i in range(33):
    if i+1 in changed:continue
    a=before[i].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
    b=after[i].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
    same=a.samples==b.samples
    check(same,'Unchanged page pixels '+str(i+1))
    if same:unchanged.append(i+1)
check([(q['number'],q['answer']) for q in r['part1']]==[(q['number'],q['answer']) for q in oldr['part1']],'Part1 keys unchanged')
for q,old in zip(r['part1'],oldr['part1']):
    check(q['stimulus']==old['stimulus'],'Stimulus unchanged Q'+str(q['number']))
    if q['number'] not in [3,4,8,9]:check(q==old,'Unrelated Part1 item unchanged Q'+str(q['number']))
for key in ['part2','part3']:check(r[key]==oldr[key],key+' unchanged')
check(r['part4']['paragraphs']==oldr['part4']['paragraphs'],'Part4 article unchanged')
for q,old in zip(r['part4']['questions'],oldr['part4']['questions']):
    if q['number']!=40:check(q==old,'Unrelated Part4 item unchanged Q'+str(q['number']))
for p,old in zip(r['part5'],oldr['part5']):
    check(p['paragraphs']==old['paragraphs'],'Part5 passage unchanged '+p['title'])
    check([a['letter'] for a in p['answers']]==[a['letter'] for a in old['answers']],'Part5 keys unchanged '+p['title'])
    check(p['options'][:7]==old['options'][:7],'Part5 A-G unchanged '+p['title'])
for q,old in zip(g['grammar_practice'],oldg['grammar_practice']):
    if q['number']!=22:check(q==old,'Unrelated grammar item unchanged '+str(q['number']))
for key in ['email','essays','vocabulary']:check(g[key]==oldg[key],key+' unchanged')
q=g['grammar_practice'][21]
for answer in [q['answer']]+q['alternatives']:
    check(normal(answer) in normal(after[31].get_text()),'Grammar Q22 accepted answer printed',answer)
for answer in [r['part4']['questions'][7]['answer']]+r['part4']['questions'][7]['alternatives']:
    check(normal(answer) in normal(after[28].get_text()),'Reading Q40 answer printed',answer)
check('not a question about ability' not in after[20].get_text(),'Old Q22 exclusion removed from question')
check('not asked if someone could' not in after[31].get_text(),'Old incorrect Q22 explanation removed')
summary={'pdf_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'expected_revised_pages':changed,'unchanged_pages_pixel_verified':unchanged,'checks':len(checks),'failures':[c for c in checks if not c['pass']],'results':checks}
(B/'audit/refine_regression.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if k!='results'},ensure_ascii=False))
if summary['failures']:raise SystemExit(1)
if '--render' in sys.argv:
    poppler=Path('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    dest=B/'refine_render';dest.mkdir(exist_ok=True)
    for page in changed:
        subprocess.run([str(poppler),'-f',str(page),'-l',str(page),'-r','125','-png','-singlefile',str(P),str(dest/f'page-{page:02}')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    print('Rendered all 12 affected pages with Poppler.')
