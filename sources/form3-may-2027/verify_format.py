"""Structural mother-template checks against PDF paths, text baselines and page index."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,re
import pymupdf as fitz
BASE=Path(__file__).parent
PDF=BASE/'Form_3_English_May_2027_Unit_9.pdf'
def main():
    raw=PDF.read_bytes();d=fitz.open(stream=raw,filetype='pdf')
    index=json.loads((BASE/'page_index.json').read_text(encoding='utf-8'))
    log=json.loads((BASE/'layout_log.json').read_text(encoding='utf-8'))
    contract=json.loads((BASE/'audit/mother_format_contract.json').read_text(encoding='utf-8'))
    R=json.loads((BASE/'reading.json').read_text(encoding='utf-8'))
    G=json.loads((BASE/'grammar_writing.json').read_text(encoding='utf-8'))
    errors=[];count=0;details={}
    def check(ok,label,detail=None):
        nonlocal count
        count+=1
        if not ok:errors.append({'check':label,'detail':detail})
    def pages(section=None,title=None):
        return [p['page'] for p in index if (section is None or p['section']==section) and (title is None or p['title']==title)]
    def one(section=None,title=None):
        found=pages(section,title)
        if len(found)!=1:raise ValueError((section,title,found))
        return found[0]
    def drawings(pn):return d[pn-1].get_drawings()
    def rects(pn):return [tuple(item[1]) for path in drawings(pn) for item in path['items'] if item[0]=='re']
    def lines(pn):
        return [(item[1].x,item[1].y,item[2].x,item[2].y) for path in drawings(pn) for item in path['items'] if item[0]=='l']
    def close(a,b,tol=.25):return len(a)==len(b) and all(abs(x-y)<=tol for x,y in zip(a,b))
    def rect_check(pn,expected,label):
        check(any(close(r,expected) for r in rects(pn)),label,{'page':pn,'expected':expected})
    def line_check(pn,expected,label):
        check(any(close(l,expected) or close(l,(expected[2],expected[3],expected[0],expected[1])) for l in lines(pn)),label,{'page':pn,'expected':expected})
    def spans(pn):
        return [s for b in d[pn-1].get_text('dict')['blocks'] if b['type']==0 for ln in b['lines'] for s in ln['spans']]
    def body_baselines(pn,size,top):
        return sorted({round(s['origin'][1],2) for s in spans(pn) if abs(s['size']-size)<.1 and s['bbox'][1]>=top and s['bbox'][1]<790})
    def min_lead(pn,size,top,minimum):
        bs=body_baselines(pn,size,top);gaps=[b-a for a,b in zip(bs,bs[1:])]
        check(bool(gaps) and min(gaps)>=minimum-.25,'body leading retained',{'page':pn,'minimum':minimum,'actual':min(gaps) if gaps else None})

    check(len(d)==46,'46-page packet')
    expected_groups=[
      ('Reading Part 1',None,list(range(1,7))),('Reading Part 2',None,[7]),('PART 3',None,[8]),
      ('Reading Part 3 - Fact file',None,[9]),('PART 4',None,[10]),('Reading Part 4 - Questions',None,[11]),
      ('Reading Part 5',None,[12,14]),('Reading Part 5 - Sentences A-H',None,[13,15]),
      ('Grammar notes',None,[16,17]),('Grammar practice',None,[18]),('Grammar practice continued',None,[19]),
      (None,'Writing - Planning your answer',[20]),(None,'QUESTION 1 - Email Writing',[21]),(None,'QUESTION 2 - Essay Writing',[22]),
      ('Writing continuation - Question 2',None,[23]),
      ('Listening Part 1',None,[24,25]),('Listening Part 2',None,[26]),('Listening Part 3',None,[27]),('Listening Part 4',None,[28]),('Listening Part 5',None,[29]),
      ('Vocabulary',None,[30]),(None,'PART 1 - Answers and explanations',[31,32]),(None,'PART 2 - Answers',[33]),(None,'PART 3 - Answers',[34]),
      (None,'Grammar practice - Answers',[35,36]),(None,'Writing models',[37]),(None,'Listening - Answers and explanations',[38,39,40]),('Transcripts',None,list(range(41,47)))]
    for section,title,want in expected_groups:check(pages(section,title)==want,'section page flow',[section,title,pages(section,title),want])
    for pn in range(1,len(d)+1):
        ss=spans(pn);foot=[s for s in ss if s['bbox'][1]>800]
        check(len(foot)==1 and foot[0]['text']==str(pn),'centred numbered footer',pn)
        if foot:
            check(abs(foot[0]['size']-9)<.1 and abs(foot[0]['origin'][1]-(d[pn-1].rect.height-20))<.2,'footer baseline/font',pn)
            check(abs((foot[0]['bbox'][0]+foot[0]['bbox'][2])/2-d[pn-1].rect.width/2)<.3,'footer centred',pn)
        check(not any(s['bbox'][1]<20 for s in ss),'no new running header',pn)
    for i,pn in enumerate(pages(section='Reading Part 1')):
        images=d[pn-1].get_image_info()
        check(len(images)==2,'Part1 two complete image stimuli',pn)
        tops=[94,459] if i==0 else [50,415]
        for image,top in zip(sorted(images,key=lambda im:im['bbox'][1]),tops):
            x0,y0,x1,y1=image['bbox']
            check(abs(y0-top)<.2 and y1-y0<=208.2 and x1-x0<=511.5,'Part1 art block geometry',[pn,image['bbox']])
        if i>0:check('PART 1' not in d[pn-1].get_text(),'Part1 continuation no repeated title',pn)

    pn=one(section='Reading Part 2')
    rect_check(pn,(42,115,553.276,536),'Part2 passage rectangle')
    for x in (42,305):
        rect_check(pn,(x,554,x+248,704),'Part2 five-row answer rectangle')
        line_check(pn,(x+29,554,x+29,704),'Part2 number column')
        for k in range(1,5):line_check(pn,(x,554+30*k,x+248,554+30*k),'Part2 answer row line')
    for part,top,bottom in [(3,90,768),(4,88,786)]:
        pn=one(section='PART '+str(part));rect_check(pn,(42,top,553.276,bottom),'boxed reading article')
        min_lead(pn,13,top+30,19)
    pn=one(section='Reading Part 3 - Fact file')
    rect_check(pn,(43,62,552,94),'fact-file header rectangle')
    for k in range(10):
        top=94+k*60;rect_check(pn,(43,top,552,top+60),'fact-file 60pt answer row')
        entries=[a for a in log if a['page']==pn and a['text']==str(23+k)+'.']
        check(len(entries)==1 and abs(entries[0]['x']-329)<.2,'fact-file question number in answer cell',23+k)

    pn=one(section='Reading Part 4 - Questions')
    for n,y in {33:130,34:195,35:260,37:390,39:520}.items():line_check(pn,(61,y,546,y),'Part4 long answer line')
    tops={33:82,34:147,35:212,36:295,37:342,38:425,39:472,40:555}
    for n,y in tops.items():
        entries=[a for a in log if a['page']==pn and a['text'].startswith(str(n)+'. ')]
        check(len(entries)==1 and abs(entries[0]['top']-y)<.2,'Part4 item top/spacing',[n,y])
    for n,w in {36:190,38:150,40:150}.items():
        check(any(abs(l[3]-l[1])<.1 and abs(abs(l[2]-l[0])-w)<.25 and tops[n]<=l[1]<=tops[n]+58 for l in lines(pn)),'Part4 inline answer line',[n,w])
    rect_check(pn,(44,665,551,690),'vocabulary meaning/word table header')
    for top in (690,734):rect_check(pn,(44,top,551,top+44),'vocabulary meaning/word table row')
    for pn in pages(section='Reading Part 5'):
        check(not rects(pn),'Part5 passage unboxed',pn);min_lead(pn,13,125,23)
    for pn in pages(section='Reading Part 5 - Sentences A-H'):
        rect_check(pn,(44,62,551,482),'Part5 single boxed A-H list')
        check(len(rects(pn))==1,'Part5 no substitute cards',pn)
        for i,a in enumerate('ABCDEFGH'):
            label=[s for s in spans(pn) if s['text']==a and abs(s['bbox'][0]-58)<.3]
            check(len(label)==1,'Part5 letter labels aligned',[pn,a])

    for pn in pages(section='Grammar notes'):
        images=d[pn-1].get_image_info();check(len(images)==1,'one whole-page grammar infographic',pn)
        if images:
            b=images[0]['bbox'];check(close(b,(50,31,545,773.5),.5),'grammar infographic rectangle',[pn,b])
        check(d[pn-1].get_text().strip()==str(pn),'no added header on grammar art',pn)
    for pn in pages(section='Grammar practice')+pages(section='Grammar practice continued'):check(not rects(pn),'open grammar practice layout',pn)

    ep=one(title='QUESTION 1 - Email Writing')
    rect_check(ep,(44,100,551,255),'email incoming box')
    rect_check(ep,(44,327,551,782),'email ruled response box')
    for i in range(1,15):line_check(ep,(44,327+i*455/15,551,327+i*455/15),'email generous30pt rows')
    signoffs=[a for a in log if a['page']==ep and a['text']==G['email']['sender']]
    check(len(signoffs)==1 and signoffs[0]['x']==58,'email incoming signoff left')

    for essay in G['essays']:
        pn=one(title='QUESTION '+str(essay['number'])+' - Essay Writing')
        # ReportLab closes its ellipse by returning the fourth Bezier to the
        # initial point; PyMuPDF need not set the separate closePath flag.
        ellipses=[path for path in drawings(pn) if len(path['items'])==4 and all(it[0]=='c' for it in path['items']) and path.get('fill') is not None]
        check(len(ellipses)==6,'central topic plus five oval questions',[pn,len(ellipses)])
        answer=[r for r in rects(pn) if close((r[0],r[2],r[3]),(44,551,782))]
        check(len(answer)==1,'essay outer ruled response rectangle',pn)
        if answer:
            r=answer[0];ys=sorted([r[1],r[3]]+[l[1] for l in lines(pn) if close((l[0],l[2]),(44,551)) and abs(l[3]-l[1])<.1 and r[1]+.1<l[1]<r[3]-.1])
            gaps=[b-a for a,b in zip(ys,ys[1:])]
            check(len(gaps)>=10 and min(gaps)>=28-.2,'essay generous rows',[pn,len(gaps),min(gaps)])
        continuation=one(section='Writing continuation - Question '+str(essay['number']))
        check(continuation==pn+1,'essay immediately followed by continuation',pn)
        rect_check(continuation,(44,42,551,782),'full-page continuation rectangle')
        check(d[continuation-1].get_text().strip()==str(continuation) and not d[continuation-1].get_images(),'continuation only rules/footer',continuation)
        horizontal=[l for l in lines(continuation) if abs(l[3]-l[1])<.1]
        check(len(horizontal)==23,'continuation24rows',continuation)
        for i in range(1,24):line_check(continuation,(44,42+i*740/24,551,42+i*740/24),'continuation even30.83pt rows')

    for ix,pn in enumerate(pages(section='Listening Part 1')):
        check(len(rects(pn))==9,'Listening Part1 nine separate picture boxes',pn)
        first=106 if ix==0 else 72
        for row in range(3):
            for col in range(3):
                x=43+col*171;top=first+row*214+26
                rect_check(pn,(x,top,x+161,top+145),'Listening picture-choice box/gutter')
    for part in (2,3):
        pn=one(section='Listening Part '+str(part))
        grey=[p for p in drawings(pn) if p.get('fill') and any(i[0]=='re' for i in p['items'])]
        check(len(grey)==1 and abs(grey[0]['rect'].width-505)<.3,'Listening example wide shaded box',pn)
    for part in (4,5):
        pn=one(section='Listening Part '+str(part));rr=rects(pn)
        headers=[r for r in rr if abs((r[2]-r[0])-505)<.2 and abs((r[3]-r[1])-47)<.2]
        check(len(headers)==1,'Listening form merged title',pn)
        if headers:
            top=headers[0][3]
            for i in range(6):
                y=top+i*61
                rect_check(pn,(44,y,269,y+61),'Listening form label row')
                rect_check(pn,(269,y,549,y+61),'Listening form answer row')
            for i in range(1,6):line_check(pn,(300,top+i*61+47,534,top+i*61+47),'Listening form blank length')
    pn=one(section='Vocabulary')
    for x in (43,303.64):
        for top in (138,471):
            rect_check(pn,(x,top,x+248.64,top+296),'weekly vocabulary outer table')
            for k in range(11):line_check(pn,(x,top+26+k*27,x+248.64,top+26+k*27),'vocabulary row rule')

    report={'status':'passed' if not errors else 'failed','checked_at_utc':datetime.now(timezone.utc).isoformat(),'pdf':PDF.name,'sha256':hashlib.sha256(raw).hexdigest(),'pages':len(d),'checks':count,'errors':errors,'scope':'Automated structural checks of actual PDF paths, text baselines, image placement and page index. Not a substitute for readable-scale visual review or semantic answer checking.'}
    (BASE/'format_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()

