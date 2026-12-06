from pathlib import Path
import json, re, html, math
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image

BASE = Path(__file__).parent
OUT = BASE / 'Form_3_English_March_2027_Units_5_6.pdf'
R = json.loads((BASE/'reading.json').read_text(encoding='utf-8'))
G = json.loads((BASE/'grammar_writing.json').read_text(encoding='utf-8'))
L = json.loads((BASE/'listening.json').read_text(encoding='utf-8'))
for name, file in [('TNR','times.ttf'),('TNR-B','timesbd.ttf'),('TNR-I','timesi.ttf'),('TNR-BI','timesbi.ttf')]:
    pdfmetrics.registerFont(TTFont(name, 'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('TNR',normal='TNR',bold='TNR-B',italic='TNR-I',boldItalic='TNR-BI')
pdfmetrics.registerFont(TTFont('CN','C:/Windows/Fonts/simsun.ttc',subfontIndex=0))
W,H=595.276,841.89
M=42
CW=W-2*M
TEAL=colors.HexColor('#087f85')
CORAL=colors.HexColor('#e96452')
PALE=colors.HexColor('#edf7f5')
GRAY=colors.HexColor('#eeeeee')
C=canvas.Canvas(str(OUT),pagesize=(W,H),pageCompression=1)
C.setTitle('Form 3 English - March 2027 - Units 5 and 6')
C.setAuthor('Mr. Ren')
C.setSubject('Reading, illustrated grammar, writing, listening, 40 vocabulary items, answers and transcripts')
PAGE=0
LOG=[]
INDEX=[]

def rich(text):
    text=str(text).replace('\u2011','-').replace('\u2013','-').replace('\u2014',' - ')
    text=html.escape(text).replace('\n','<br/>')
    text=re.sub(r'\[\[(\d+)\|([^\]]+)\]\]',lambda m:'('+m[1]+') <u>'+m[2]+'</u>',text)
    text=re.sub(r'\[\[(\d+)\]\]',lambda m:'('+m[1]+') ____________________',text)
    text=re.sub(r'([\u3000-\u303f\u3400-\u9fff\uff00-\uffef]+)',r'<font name="CN">\1</font>',text)
    return text

def paragraph(text,x,top,width,size=13,leading=None,font='TNR',align=0,color=colors.black,draw=True):
    style=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.42,textColor=color,alignment=align,splitLongWords=False,allowWidows=0,allowOrphans=0)
    p=Paragraph(rich(text),style)
    _,h=p.wrap(width,2000)
    if draw:
        if top+h>805: raise ValueError(f'Page {PAGE} overflows: {text[:85]} ends {top+h:.1f}')
        p.drawOn(C,x,H-top-h)
        LOG.append({'page':PAGE,'x':round(x,2),'top':round(top,2),'w':round(width,2),'h':round(h,2),'text':str(text)})
    return h

def txt(text,x,top,size=13,font='TNR',color=colors.black):
    C.setFont(font,size);C.setFillColor(color);C.drawString(x,H-top-size,text)

def rect(x,top,w,h,fill=None,stroke=colors.black,rounding=0,lw=.7):
    C.setLineWidth(lw);C.setStrokeColor(stroke)
    if fill is not None:C.setFillColor(fill)
    if rounding:C.roundRect(x,H-top-h,w,h,rounding,stroke=1,fill=int(fill is not None))
    else:C.rect(x,H-top-h,w,h,stroke=1,fill=int(fill is not None))

def line(x,top,w,color=colors.HexColor('#777777'),lw=.6):
    C.setLineWidth(lw);C.setStrokeColor(color);C.line(x,H-top,x+w,H-top)

def start(title,section='',instruction=None):
    global PAGE
    if PAGE:C.showPage()
    PAGE+=1
    INDEX.append({'page':PAGE,'title':title,'section':section})
    txt('FORM 3 ENGLISH  |  MARCH 2027  |  UNITS 5-6',M,16,8,'TNR',colors.HexColor('#666666'))
    C.setFont('TNR',9);C.setFillColor(colors.black);C.drawCentredString(W/2,20,str(PAGE))
    paragraph(title,M,42,CW,17,21,'TNR-B')
    top=78
    if instruction:top+=paragraph(instruction,M,top,CW,12.5,17,'TNR-B')+16
    return top

def sprite(file,col,row,cols,rows,x,top,w,h):
    path=BASE/'assets'/file
    iw,ih=Image.open(path).size
    ratio=(iw/cols)/(ih/rows)
    if w/h>ratio:dw=h*ratio;dh=h
    else:dw=w;dh=w/ratio
    xx=x+(w-dw)/2;tt=top+(h-dh)/2
    C.saveState();p=C.beginPath();p.rect(xx,H-tt-dh,dw,dh);C.clipPath(p,stroke=0)
    C.drawImage(str(path),xx-col*dw,H-tt-(rows-row)*dh,width=cols*dw,height=rows*dh,mask='auto')
    C.restoreState()

def table(headers,rows,x,top,widths,heights,size=12.5,pad=9,headerh=34,headerfill=GRAY):
    total=sum(widths);rect(x,top,total,headerh,headerfill)
    xx=x
    for j,h in enumerate(headers):
        paragraph(h,xx+pad,top+8,widths[j]-2*pad,size,16,'TNR-B')
        if j:C.setLineWidth(.6);C.line(xx,H-top,xx,H-top-headerh)
        xx+=widths[j]
    yy=top+headerh
    for row,rh in zip(rows,heights):
        rect(x,yy,total,rh,None)
        xx=x
        for j,t in enumerate(row):
            ph=paragraph(t,xx+pad,yy+pad,widths[j]-2*pad,size,17,draw=False)
            if ph>rh-2*pad:raise ValueError(f'table cell too tall p{PAGE}: {t[:60]} {ph}>{rh-2*pad}')
            paragraph(t,xx+pad,yy+pad,widths[j]-2*pad,size,17)
            if j:line_vertical(xx,yy,rh)
            xx+=widths[j]
        yy+=rh
    return yy

def line_vertical(x,top,h):
    C.setStrokeColor(colors.black);C.setLineWidth(.6);C.line(x,H-top,x,H-top-h)

def longtext(title,paragraphs,part,instruction,gapped=False):
    t=start(part,part,instruction)
    t+=paragraph(title,M,t,CW,17,22,'TNR-B',align=1)+20
    # Spacious leading is distributed through the available page, never reduced below 19 pt.
    base=sum(paragraph(p,M,0,CW,13,19,draw=False) for p in paragraphs)
    nlines=base/19
    lead=min(25.2,(780-t-14*(len(paragraphs)-1))/nlines)
    if lead<19:raise ValueError(f'text too long for readable page: {title}')
    for p in paragraphs:t+=paragraph(p,M,t,CW,13,lead)+14


for segment in ['format_part1.py','format_reading.py','format_tail.py']:
    exec(compile((BASE/segment).read_text(encoding='utf-8'),str(BASE/segment),'exec'),globals())

C.save()
(BASE/'layout_log.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2),encoding='utf-8')
(BASE/'page_index.json').write_text(json.dumps(INDEX,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'file':str(OUT),'pages':PAGE,'bytes':OUT.stat().st_size}))
