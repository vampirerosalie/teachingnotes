"""June Unit 10. Approved mother format, no listening."""
def tail_page(title='',section='',size=14):
    global PAGE
    if PAGE:C.showPage()
    PAGE+=1
    INDEX.append({'page':PAGE,'title':title,'section':section})
    C.setFont('TNR',9);C.setFillColor(colors.black)
    C.drawCentredString(W/2,20,str(PAGE))
    if title:paragraph(title,44,38,507,size,size+4,'TNR-B')
    return 69

def tail_line(x,y,w):line(x,y,w,colors.black,.55)

def tail_instruction(text,top=69,size=12.5):
    return top+paragraph(text,44,top,507,size,16,'TNR-B')

def answer_block(number,answer,reason,top,size=12.5,reason_size=12.5):
    top+=paragraph(str(number)+'. '+answer,44,top,507,size,18,'TNR-B')+6
    top+=paragraph(reason,56,top,495,reason_size,17)+17
    return top

# Illustrated grammar pages: the reference has whole-page illustrated lessons,
# with words integral to the art and Chinese explanation boxes under the panels.
for note in G['grammar_notes']:
    tail_page('', 'Grammar notes')
    art=BASE/'assets'/('grammar_'+note['asset_key']+'.png')
    if art.exists():
        C.drawImage(str(art),50,H-31-742.5,width=495,height=742.5,preserveAspectRatio=True,anchor='c',mask='auto')
    else:
        raise FileNotFoundError('Required illustrated lesson: '+str(art))

# Grammar practice keeps each original question chunk and gives inline blanks
# more vertical room. Positions are measured from text baselines, not box tops.
def grammar_practice_chunk(questions, first_baseline):
    layouts = []
    for q in questions:
        number = q['number']
        text = str(number)+'. '+q['prompt']
        leading = 32 if '___' in q['prompt'] else 18
        answer_lines = q.get('answer_lines', 0)
        ph = paragraph(text, 44, 0, 507, 12.8, leading, draw=False)
        occupied = ph-leading + (30.2+(answer_lines-1)*31 if answer_lines else 4)
        layouts.append((text, leading, answer_lines, ph, occupied))
    gap = (778-first_baseline-sum(item[4] for item in layouts))/(len(layouts)-1)
    if gap < 24:
        raise ValueError('Grammar practice needs more vertical space, not smaller text')
    baseline = first_baseline
    for text, leading, answer_lines, ph, occupied in layouts:
        paragraph(text, 44, baseline-12.8, 507, 12.8, leading)
        # Log the font's drawn bounds, not Paragraph's trailing-leading padding.
        # This keeps the existing strict overlap checker meaningful at 32 pt leading.
        ascent, descent = pdfmetrics.getAscentDescent('TNR', 12.8)
        if LOG and LOG[-1]['text'] == text:
            LOG[-1]['top'] = round(baseline-ascent, 2)
            LOG[-1]['h'] = round(ph-leading+ascent-descent, 2)
        for j in range(answer_lines):
            tail_line(64, baseline+(ph-leading)+30.2+j*31, 487)
        if baseline+occupied > 778.001:
            raise ValueError('Grammar practice extends beyond the writing area')
        baseline += occupied+gap


for chunk in range(3):
    tail_page('Grammar practice', 'Grammar practice')
    tail_instruction('Complete each sentence or follow the instruction. Report past speech using backshift where needed.')
    grammar_practice_chunk(G['grammar_practice'][chunk*8:(chunk+1)*8], 120.8)

# June: one email in the February box/ruled layout, one essay with WH bubbles.
# The standalone writing-planning lesson is omitted at the user's request.
if G.get('metadata', {}).get('include_writing_planning_page', False):
    raise ValueError('Standalone writing planning pages are disabled for this booklet')

email=G['email']
tail_page('QUESTION 1 - Email Writing','Writing')
tail_instruction('Read the email from your friend, '+email['sender']+'.',69)
rect(44,100,507,155,None,lw=.7)
paragraph('Hi,',58,114,479,13,19)
eh=paragraph(email['prompt'],58,143,479,13,20)
if eh>80:raise ValueError('Incoming email needs shortening, not a smaller font')
paragraph(email['sender'],58,143+eh+13,479,13,19)
tail_instruction('In about 80 words, write an email to '+email['sender']+'.',273)
rect(44,327,507,455,None,lw=.55)
for i in range(1,15):tail_line(44,327+i*455/15,507)

def essay_bubble_map(essay, top):
    """A central topic with five complete WH questions around it."""
    assert len(essay['notes']) == 5
    center = (297.5, top + 153)
    bubbles = [(195.5, top, 204, 66),
               (44, top + 83, 170, 76), (381, top + 83, 170, 76),
               (44, top + 212, 170, 76), (381, top + 212, 170, 76)]
    C.setStrokeColor(colors.black); C.setLineWidth(.75)
    for x, y, w, h in bubbles:
        C.line(center[0], H-center[1], x+w/2, H-y-h/2)

    def bubble(text, x, y, w, h, font='TNR', size=13, text_width=142, fill=colors.white):
        ph = paragraph(text, 0, 0, text_width, size, 17.5, font, align=1, draw=False)
        if ph > h-20:
            raise ValueError('Essay bubble text needs more space: '+text)
        C.setFillColor(fill); C.setStrokeColor(colors.black); C.setLineWidth(.8)
        C.ellipse(x, H-y-h, x+w, H-y, stroke=1, fill=1)
        paragraph(text, x+(w-text_width)/2, y+(h-ph)/2, text_width,
                  size, 17.5, font, align=1)

    for point, bounds in zip(essay['notes'], bubbles):
        bubble(point, *bounds, text_width=170 if bounds[2] == 204 else 142)
    bubble(essay['title'], 218.5, top+116, 158, 74, 'TNR-B', 13.5, 132,
           colors.HexColor('#f4f4f4'))
    return top+288

for essay in G['essays']:
    tail_page('QUESTION '+str(essay['number'])+' - Essay Writing','Writing')
    end=tail_instruction(essay['prompt'],70)+16
    y=essay_bubble_map(essay,end)+18
    paragraph('Write your essay in about 120 words.',44,y,507,12.5,18,'TNR-B')
    top=y+34;bottom=782
    rect(44,top,507,bottom-top,None,lw=.55)
    n=max(10,int((bottom-top)/28))
    for i in range(1,n):tail_line(44,top+i*(bottom-top)/n,507)
    tail_page('', 'Writing continuation - Question '+str(essay['number']))
    top=42;bottom=782;n=24
    rect(44,top,507,bottom-top,None,lw=.55)
    for i in range(1,n):tail_line(44,top+i*(bottom-top)/n,507)

# Forty items in the same four 10-row tables. No shaded modern card headers.
def vocab_meaning_wrap(text,width):
    if pdfmetrics.stringWidth(text,'CN',9.5)<=width:return text
    if '；' in text:return text.replace('；','；\n',1)
    if '（' in text:return text.replace('（','\n（',1)
    lines=[];current=''
    for ch in text:
        if current and pdfmetrics.stringWidth(current+ch,'CN',9.5)>width:
            lines.append(current);current=''
        current+=ch
    if current:lines.append(current)
    return '\n'.join(lines)

tail_page('Vocabulary and spelling','Vocabulary')
paragraph('40 words and expressions - 10 each week',43,66,509,12,16,'TNR-B')
ww=248.64
for week in range(1,5):
    x=43+((week-1)%2)*260.64;top=115+((week-1)//2)*333
    paragraph('Week '+str(week),x,top,ww,12.5,17,'TNR-B')
    y=top+23;headers=['No.','English','Meaning'];widths=[29,121,98.64]
    rect(x,y,ww,296,None,lw=.5)
    xx=x
    for j,tx in enumerate(headers):
        paragraph(tx,xx+6,y+8,widths[j]-12,9.5,11)
        if j:line_vertical(xx,y,296)
        xx+=widths[j]
    y+=26;tail_line(x,y,ww)
    for v in [v for v in G['vocabulary'] if v['week']==week]:
        label=v['word']
        xx=x
        for j,tx in enumerate([str(v['number']),label,v['meaning']]):
            if j==2:tx=vocab_meaning_wrap(tx,widths[j]-12)
            ph=paragraph(tx,xx+6,0,widths[j]-12,9.5,10.7,draw=False)
            if ph>22:raise ValueError('Vocabulary phrase too tall '+str(v['number']))
            paragraph(tx,xx+6,y+(27-ph)/2,widths[j]-12,9.5,10.7)
            xx+=widths[j]
        y+=27;tail_line(x,y,ww)

# Reference answer-page pattern: two Part 1 explanation pages, one error table,
# one concise Parts 3–5 page, two grammar pages, one writing-model page.
for chunk in range(2):
    tail_page('PART 1 - Answers and explanations','Answers');t=80
    for q in R['part1'][chunk*6:(chunk+1)*6]:
        ans=q['answer']+'  '+q['options']['ABC'.index(q['answer'])]
        t=answer_block(q['number'],ans,q['reason'],t,12.5,12)

tail_page('PART 2 - Answers','Answers')
paragraph(R['part2']['title'],44,69,507,12.5,17,'TNR-B')
top=97;widths=[32,124,351];heads=['No.','Correction','Reason'];rows=[]
for a in R['part2']['answers']:
    old=re.search(r'\[\['+str(a['number'])+r'\|([^\]]+)\]\]',' '.join(R['part2']['paragraphs']))
    rows.append([str(a['number']),(old[1]+' > ' if old else '')+a['correction'],a['reason']])
for idx,row in enumerate([heads]+rows):
    size=10.8;pad=6
    rh=max(24,max(paragraph(tx,0,0,widths[j]-2*pad,size,14,draw=False) for j,tx in enumerate(row))+12)
    rect(44,top,507,rh,None,lw=.55);xx=44
    for j,tx in enumerate(row):
        paragraph(tx,xx+pad,top+6,widths[j]-2*pad,size,14,'TNR-B' if idx==0 else 'TNR')
        if j:line_vertical(xx,top,rh)
        xx+=widths[j]
    top+=rh

tail_page('PART 3 - Answers','Answers');t=70
for pn in [3,4]:
    if pn==4:
        t+=17;t+=paragraph('PART 4 - Answers',44,t,507,14,19,'TNR-B')+10
    for q in R['part'+str(pn)]['questions']:
        ans=q['answer']
        if q.get('alternatives'):ans+=' / '+' / '.join(q['alternatives'])
        t+=paragraph(str(q['number'])+'. '+ans,44,t,507,12.3,18)+2
t+=14;t+=paragraph('PART 5 - Answers',44,t,507,14,19,'TNR-B')+10
# Both passages in one two-column answer list, avoiding an unnecessary extra page.
for col,p in enumerate(R['part5']):
    y=t;x=44+col*254
    for a in p['answers']:y+=paragraph(str(a['number'])+'. '+a['letter'],x,y,240,12.3,18)+2


for chunk in range(3):
    tail_page('Grammar practice - Answers','Answers');t=74
    for q in G['grammar_practice'][chunk*8:(chunk+1)*8]:
        ans=q['answer']
        if q.get('alternatives'):ans+=' / '+' / '.join(q['alternatives'])
        t=answer_block(q['number'],ans,q['reason'],t,12.3,11.8)

tail_page('Writing models','Answers');t=76
t+=paragraph('Email 1: '+email['title'],44,t,507,13,18,'TNR-B')+12
for para in email['model'].split('\n\n'):
    t+=paragraph(para,44,t,507,12.5,18)+9
t+=paragraph('('+str(email['model_word_count'])+' words)',44,t,507,11,15,'TNR-I',align=2)+18
for essay in G['essays']:
    t+=paragraph('Essay '+str(essay['number'])+': '+essay['title'],44,t,507,13,18,'TNR-B')+12
    for para in essay['model'].split('\n\n'):
        t+=paragraph(para,44,t,507,12.5,18)+9
    t+=paragraph('('+str(essay['model_word_count'])+' words)',44,t,507,11,15,'TNR-I',align=2)+18
paragraph('These are sample responses. Accept relevant ideas, clear organisation and accurate language.',44,t,507,11.5,16,'TNR-I')

