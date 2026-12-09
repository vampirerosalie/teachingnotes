"""Remove only standalone planning pages; preserve retained bodies and fix May inline-blank leading."""
from pathlib import Path
import io,json,re,hashlib,sys
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
B=Path(__file__).resolve().parent
FONT='C:/Windows/Fonts/times.ttf'
pdfmetrics.registerFont(TTFont('TNR',FONT))
G=json.loads((B.parent/'may2027/grammar_writing.json').read_text(encoding='utf-8'))['grammar_practice']
inventory=json.loads((B/'inventory.json').read_text())
all_geometry=[];results=[]
def question_groups(page,pn):
 groups=[]
 for block in page.get_text('dict')['blocks']:
  for ln in block.get('lines',[]):
   spans=ln['spans'];text=''.join(s['text'] for s in spans);y=spans[0]['origin'][1]
   if not ((25 if pn==23 else 95)<y<800):continue
   m=re.match(r'^(\d+)\. ',text)
   if m:groups.append({'number':int(m[1]),'lines':[]})
   if groups:groups[-1]['lines'].append(text)
 return groups
def redraw_grammar(page,pn):
 groups=question_groups(page,pn)
 expected={22:list(range(1,11)),23:list(range(11,21)),24:list(range(21,29)),25:list(range(29,37)),26:list(range(37,45))}[pn]
 assert [g['number'] for g in groups]==expected
 start=130.8 if pn==22 else 40.8 if pn==23 else 114.8
 for g in groups:
  q=G[g['number']-1]
  assert re.sub(r'\s+',' ', ' '.join(g['lines'])).strip()==str(q['number'])+'. '+re.sub(r'\s+',' ',q['prompt']).strip()
  g['leading']=32 if '___' in q['prompt'] else 18
  g['answer_lines']=q.get('answer_lines',0) if q['number']>20 else (1 if q['number'] in[9,10] else 2 if q['number']>=17 else 0)
  g['occupied']=(len(g['lines'])-1)*g['leading']+(30.2+(g['answer_lines']-1)*31 if g['answer_lines'] else 4)
 gap=(778-start-sum(g['occupied'] for g in groups))/(len(groups)-1)
 assert gap>=24,(pn,gap)
 stream=io.BytesIO();c=canvas.Canvas(stream,pagesize=(page.rect.width,page.rect.height));c.setFont('TNR',12.8);c.setLineWidth(.55)
 y=start
 for g in groups:
  g['baseline_y']=[y+i*g['leading'] for i in range(len(g['lines']))]
  for text,base in zip(g['lines'],g['baseline_y']):c.drawString(44,page.rect.height-base,text)
  last=g['baseline_y'][-1]
  g['rule_y']=[last+30.2+j*31 for j in range(g['answer_lines'])]
  for rule in g['rule_y']:c.line(64,page.rect.height-rule,551,page.rect.height-rule)
  y+=g['occupied']+gap
 c.save();overlay=fitz.open(stream=stream.getvalue(),filetype='pdf')
 page.add_redact_annot(fitz.Rect(35,111 if pn==22 else 25 if pn==23 else 95,560,805),fill=(1,1,1))
 page.apply_redactions(images=0,graphics=2)
 page.show_pdf_page(page.rect,overlay,0)
 all_geometry.append({'old_page':pn,'new_page':pn,'font_size':12.8,'between_question_gap':gap,'questions':groups})
def footer(page,num):
 # Replace only the isolated two-digit page-number operand. Avoid rewriting
 # unrelated content streams, image clips or CJK text through redaction.
 pattern=rb'(BT 1 0 0 1 [0-9.]+ 20 Tm /F2\+0 9 Tf 10\.8 TL \()(\d{2})(\) Tj T\* ET)'
 found=0
 for xref in page.get_contents():
  stream=page.parent.xref_stream(xref)
  def replace(m):
   assert int(m[2])==num+1
   return m[1]+str(num).encode()+m[3]
  updated,count=re.subn(pattern,replace,stream)
  if count:page.parent.update_stream(xref,updated);found+=count
 assert found==1,(num,found)
def body_hash(page):
 fitz.TOOLS.store_shrink(100)
 p=page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),clip=fitz.Rect(0,0,page.rect.width,805),alpha=False)
 return hashlib.sha256(p.samples).hexdigest()
for entry in inventory:
 m=entry['month'];src=B/f'original_{m}.pdf';old=fitz.open(src)
 if '--may-only' in sys.argv and m in [3,4]:
  results.append(next(r for r in json.loads((B/'revision_results.json').read_text()) if r['month']==m));continue
 if not entry['planning_pages']:
  assert m in[1,2];results.append({'month':m,'changed':False,'pages':len(old),'sha256':entry['sha256'],'planning_pages':[]});continue
 assert entry['planning_pages']=={3:[20],4:[22],5:[27]}[m]
 doc=fitz.open(src)
 if m==5:
  for pn in range(22,27):redraw_grammar(doc[pn-1],pn)
 drop=entry['planning_pages'][0];doc.delete_page(drop-1)
 for i in range(drop-1,len(doc)):footer(doc[i],i+1)
 dest=B/f'revised_{m}.pdf';doc.save(dest,garbage=4,deflate=True);doc.close();new=fitz.open(dest)
 mappings=[]
 for ni,p in enumerate(new):
  oi=ni if ni<drop-1 else ni+1
  changedbody=m==5 and 22<=oi+1<=26
  same=body_hash(old[oi])==body_hash(p)
  assert same or changedbody,(m,oi+1,ni+1)
  text=p.get_text();assert not re.search(r'planning\s+your\s+answer',text,re.I)
  fs=[s['text'].strip() for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['bbox'][1]>805 and s['text'].strip().isdigit()]
  assert fs==[str(ni+1)],(m,ni+1,fs)
  mappings.append({'old_page':oi+1,'new_page':ni+1,'body_identical':same,'approved_grammar_relayout':changedbody})
 data=dest.read_bytes();results.append({'month':m,'changed':True,'old_pages':len(old),'pages':len(new),'deleted_old_page':drop,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'md5':hashlib.md5(data).hexdigest(),'mapping':mappings})
(B/'revision_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
(B/'grammar_spacing.json').write_text(json.dumps(all_geometry,indent=2),encoding='utf-8')
print(json.dumps([{k:v for k,v in x.items() if k!='mapping'} for x in results]))
