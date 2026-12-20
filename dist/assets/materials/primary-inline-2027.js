const $=(s,e=document)=>e.querySelector(s), $$=(s,e=document)=>Array.from(e.querySelectorAll(s));
const book=JSON.parse($('#book').textContent),root=document.documentElement,byId=new Map(),esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const icons={
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14M5 9l4 1m6 0 4-1',
 pen:'M15 5l4 4M3 21l5-1L21 7q2-2-4-4L4 16zM13 21h8',
 list:'M6 4h12q2 0 2 2v14H4V6q0-2 2-2M7 10l2 2 3-4m2 2h3M7 16h10',
 cards:'M6 6h14v15H6zM3 17V3h14M10 16l3-6 3 6m-5-2h4',
 prev:'M15 5l-7 7 7 7',next:'M9 5l7 7-7 7',up:'M5 15l7-7 7 7',
 show:'M2 12Q12-3 22 12 12 27 2 12zM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 check:'M4 12l5 5 11-11',no:'M6 6l12 12M6 18 18 6',
 undo:'M3 10a9 9 0 1 1 1 7M3 4v6h6',wide:'M3 10V4h6m6 0h6v6m0 4v6h-6m-6 0H3v-6'
};
const icon=n=>'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="'+icons[n]+'"/></svg>';
const btn=(a,t,c='',extra='')=>'<button type="button" data-act="'+a+'" class="'+c+'" '+extra+'>'+t+'</button>';
const pressed=b=>'aria-pressed="'+!!b+'"';
const main=$('main'),header=$('header'),modes={notes:'Notes',practice:'Practice',uasa:'UASA',spelling:'Spelling'},tabs=['book','pen','list','cards'];
let grade=book.grades[0],mode='notes',font=21,words=true,wide=false,active=[],current=null;
const memo={},mobile=matchMedia('(max-width:735px)');
header.innerHTML='<div class="bar"><div class="row"><div class="brand"><div class="logo">'+icon('book')+'</div><div><div class="eyebrow">'+esc(book.month)+' 2027</div><h1>Year '+book.grades.join(' + ')+' English</h1></div></div>'+
 (book.grades.length>1?'<div class="levels" role="group" aria-label="Year group">'+book.grades.map(g=>btn('grade','Year '+g,'','data-grade="'+g+'"')).join('')+'</div>':'')+
 '<div class="tools">'+btn('words','中文','wordToggle',pressed(words)+' title="Word meanings · 题目和解析中的中文词义"')+
 '<div class="fit">'+btn('minus','A−','','aria-label="Smaller activity text"')+btn('size','21px','size','title="Reset text size"')+btn('plus','A+','','aria-label="Larger activity text"')+'</div>'+
 btn('wide',icon('wide')+'<span class="wideText">Wide</span>','wide',pressed(false)+' title="Expand the page"')+'</div></div></div>'+
 '<div class="nav"><div class="row"><nav class="modes" aria-label="Sections">'+Object.keys(modes).map((m,i)=>btn('mode',icon(tabs[i])+modes[m],'','data-mode="'+m+'"')).join('')+'</nav>'+
 '<div class="jump">'+btn('source',icon('book')+'查看原页','orig','hidden aria-haspopup="dialog" title="View original PDF page"')+btn('prev',icon('prev'),'','aria-label="Previous sheet"')+'<select id="choose" aria-label="Go to a lesson or page"></select>'+btn('next',icon('next'),'','aria-label="Next sheet"')+'</div></div></div>';
const choose=$('#choose'),navHeight=()=>header.getBoundingClientRect().height;
function resize(){root.style.setProperty('--h',Math.ceil(navHeight())+'px')}
new ResizeObserver(resize).observe(header);resize();
const src=new URL(book.file,document.baseURI).href;
let pdfPromise;
function pdf(){
 if(!pdfPromise)pdfPromise=import('../vendor/pdf.mjs').then(m=>{
 m.GlobalWorkerOptions.workerSrc=new URL('../vendor/pdf.worker.mjs',import.meta.url).href;
 return m.getDocument({url:src,cMapUrl:new URL('../vendor/cmaps/',import.meta.url).href,cMapPacked:true,standardFontDataUrl:new URL('../vendor/standard_fonts/',import.meta.url).href,isEvalSupported:false}).promise
 }).catch(e=>{pdfPromise=null;throw e});
 return pdfPromise
}
let rendering=0;
const visible=new Set();
const surfaces=new Map();
const observer=new IntersectionObserver(entries=>{
 for(const e of entries){
 const rec=surfaces.get(e.target);
 if(e.isIntersecting&&!rec.el.hidden){visible.add(rec);rec.near=true}
 else{visible.delete(rec);release(rec)}
 }
 schedule()
},{rootMargin:'580px 0px'});
function release(r){
 r.near=false;r.job?.cancel();
 const old=$('canvas',r.page);if(old){old.width=old.height=0;old.remove()}
 r.loading.hidden=false;r.renderW=0
}
function targetW(r){return Math.min(2140,Math.max(1300,Math.round(r.page.clientWidth*Math.max(1.9,window.devicePixelRatio||1))))}
function schedule(){
 if(rendering>=2)return;
 const need=[...visible].filter(r=>r.near&&!r.el.hidden&&!r.busy&&!r.error&&(!r.renderW||r.renderW<targetW(r)*.8)).sort((a,b)=>Math.abs(a.page.getBoundingClientRect().top-navHeight())-Math.abs(b.page.getBoundingClientRect().top-navHeight()));
 for(const r of need){if(rendering>=2)break;paint(r)}
}
async function paint(r){
 r.busy=true;rendering++;
 try{
 const doc=await pdf(),p=await doc.getPage(r.p);
 if(!r.near||r.el.hidden)return;
 const w=targetW(r),[x,y,right,bottom]=r.clip,scale=w/(right-x),vp=p.getViewport({scale});
 const c=document.createElement('canvas');c.width=Math.round(vp.width);c.height=Math.round((bottom-y)*scale);c.setAttribute('aria-label',book.month+' · Page '+r.p+' · '+r.title);c.setAttribute('role','img');
 r.job=p.render({canvasContext:c.getContext('2d',{alpha:false}),viewport:vp,transform:[1,0,0,1,-x*scale,-y*scale]});
 await r.job.promise;if(!r.near||r.el.hidden)return;
 $('canvas',r.page)?.remove();r.page.prepend(c);r.renderW=w;r.loading.hidden=true;r.page.dataset.ready='yes';
 p.cleanup()
 }catch(e){
 if(e.name!=='RenderingCancelledException'){console.error(e);r.error=true;r.loading.classList.add('failure');r.loading.innerHTML='Page '+r.p+' could not load.'+btn('retry','Try again','border')+'<a href="'+esc(src)+'#page='+r.p+'" target="_blank" rel="noopener">View original PDF</a>'}
 }finally{r.job=null;r.busy=false;rendering--;schedule()}
}
function storePosition(){if(current)memo[mode+(mode==='uasa'?'':grade)]=current.id}
function updatePos(r){
 if(!r||current===r)return;
 current=r;choose.value=r.id;storePosition();
 $('[data-act=prev]').disabled=r===active[0];$('[data-act=next]').disabled=r===active.at(-1)
}
function go(r){if(!r)return;updatePos(r);r.el.scrollIntoView({block:'start',behavior:'instant'});schedule()}
function openMode(next,g=grade,id){
 storePosition();grade=g;mode=next;current=null;
 $('.orig',header).hidden=!(mode==='practice'||mode==='uasa');
 const sid=id||memo[mode+(mode==='uasa'?'':grade)];
 active=[];
 for(const r of byId.values()){
 const match=r.mode===mode&&(mode==='uasa'||r.grade===grade);
 if(!match){if(!r.el.hidden){for(const f of r.surfaces){observer.unobserve(f.page);visible.delete(f);release(f)}r.el.hidden=true}continue}
 active.push(r);r.el.hidden=false;for(const f of r.surfaces)observer.observe(f.page);
 if(r.panel)spellPanel(r)
 }
 for(const b of $$('[data-grade]')){b.setAttribute('aria-pressed',mode!=='uasa'&&Number(b.dataset.grade)===grade);b.title=mode==='uasa'?'Shared UASA · Return to Year '+b.dataset.grade:''}
 for(const b of $$('[data-mode]'))b.setAttribute('aria-pressed',b.dataset.mode===mode);
 choose.innerHTML=active.map(r=>'<option value="'+r.id+'">'+esc('p. '+r.p+'  ·  '+r.jump)+'</option>').join('');
 go(active.find(r=>r.id===sid)||active[0]);schedule()
}
let ticking=false;window.addEventListener('scroll',()=>{
 if(ticking)return;ticking=true;requestAnimationFrame(()=>{
 ticking=false;const top=navHeight()+Math.min(140,window.innerHeight*.22);
 updatePos(active.find(r=>r.el.getBoundingClientRect().bottom>top)||active.at(-1))
 })
},{passive:true});
choose.onchange=()=>go(byId.get(choose.value));
function titleInfo(r){
 const info=r.mode==='notes'?'Note '+r.num+' · Year '+r.grade:r.mode==='spelling'?'Word bank · Year '+r.grade:r.mode==='uasa'?'UASA · Year '+book.grades.join(' + '):'Practice '+(r.tag||'')+' · Year '+r.grade;
 const jump=r.link?btn('link',r.mode==='notes'?'Practise '+icon('next'):icon('book')+' Note','border','title="Open the matching '+(r.mode==='notes'?'practice':'note')+'"'):'';
 return '<div class="sheetbar"><div><div class="label">'+esc(info)+(r.cut?' · Q'+esc(r.questions[0].n)+'–'+esc(r.questions.at(-1).n):'')+'</div><h2>'+esc(r.title)+'</h2></div><span class="pnum">p. '+r.p+'</span>'+jump+'</div>'
}
function cropHtml(area,p){
 const [x,y,x2,y2]=area.length===2?[0,area[0],595.28,area[1]]:area;
 return '<span class="pdfslice" data-crop="'+[x,y,x2,y2].join(',')+'" style="aspect-ratio:'+(x2-x)+' / '+(y2-y)+'"><span class="loading" role="status">Loading page '+p+'…</span></span>'
}
function rich(t){
 let s=esc(t).replace(/\n/g,'<br>');
 return s.replace(/_{3,}|__([^_\n]+?)__/g,(match,w)=>w?'<u>'+w+'</u>':'<span class="lineblank" aria-label="blank"></span>')
}
function part(val,r){
 if(Array.isArray(val))return cropHtml(val,r.p);
 if(val.includes('\t')){
 const rows=val.trim().split('\n').filter(s=>s.trim());
 return '<span class="tabular"><table>'+rows.map((row,i)=>'<tr>'+row.split('\t').map(x=>i?'<td>'+rich(x)+'</td>':'<th>'+rich(x)+'</th>').join('')+'</tr>').join('')+'</table></span>'
 }
 return rich(val)
}
function intro(q,r){
 if(!q.before?.length)return '';
 return '<div class="context page">'+q.before.map((x,j)=>{
 if(Array.isArray(x))return '<div class="fragment">'+part(x,r)+'</div>';
 if(x.includes(' · ')&&x.split(' · ').length>2&&!x.includes('\t'))return '<div class="bankline">'+x.split(' · ').map(s=>'<span>'+rich(s.trim())+'</span>').join('')+'</div>';
 const instr=/^(?:part\s+\d|read\b|look (?:at|for)|choose\b|match\b|circle\b|complete\b|fill\b|put\b|which (?:person|pupil|child|student|friend)|tick\b|write\b|answer\b|use\b|rearrange\b|find\b|rewrite\b|change\b|correct\b|form\b|say\b|label\b|underline\b|ask\b|decide\b|replace\b|make\b|add\b|for each\b|sort\b|number\b|study\b|tell\b|join\b|order\b|listen\b|give\b|name\b|think\b|check\b|draw\b|follow\b|work\b|build\b|identify\b|pick\b|cross\b|turn\b|compare\b|describe\b|report\b|questions?\s+\d)/i.test(x)&&x.length<330&&!x.includes('\t');
 return '<div class="'+(instr?'direction':x.length<52&&!/[.?!\n\t]/.test(x)?'subheading':'reading')+'">'+part(x,r)+'</div>'
 }).join('')+'</div>'
}
function lines(q,i,r){
 const num=String(q.n);
 const nm=/^\d+[a-z]?$|^[A-Z]$/.test(num)?num:'';
 const stem=part(q.t,r);const key=nm?'<span class="printnumber">'+esc(nm)+'.</span>':'';
 const ask=btn('ask',key+'<span class="askbody">'+stem+'</span>','ask','aria-controls="response-'+r.id+'-'+i+'" title="Review Answer"');
 const review=btn('review',icon('show')+'<span>Review Answer</span>','review-answer','aria-expanded="false" aria-controls="response-'+r.id+'-'+i+'"');
 const opts=q.options||[],multi=Array.isArray(q.key);
 const labels=opts.map((_,j)=>label(q,j));
 const word=labels.every(x=>x.length<=22)&&labels.join(' ').length<130;
 const choices=opts.length?'<div class="responses '+(word?'short':'long')+(opts.length>=5?' bank':'')+'" role="group" aria-label="Choices">'+opts.map((item,j)=>{
 const text=labels[j],key=q.abc?'<span class="ab">'+letter(j)+'</span>':'';
 return btn('pick',key+(text?'<span class="ot">'+esc(text)+'</span>':'')+'<span class="verdict"></span>','response','data-i="'+j+'" '+pressed(false))
 }).join('')+'</div>':'';
 return intro(q,r)+'<article class="item" data-index="'+i+'"><div class="page question">'+ask+(q.extra?'<div class="source-note">'+esc(q.extra)+'</div>':'')+(multi?'<span class="select-some">Choose '+q.key.length+' answers</span>':'')+choices+'</div><div class="reveal-line">'+review+'</div><div class="feedback" aria-live="polite" id="response-'+r.id+'-'+i+'" hidden></div></article>'
}
function addCues(r){
 for(const [i,b,en,zh] of r.cues||[]){
  const item=r.items[i];
  const target=b<0?$('.askbody',item):item.previousElementSibling.children[b];
  const walker=document.createTreeWalker(target,NodeFilter.SHOW_TEXT);
  const re=new RegExp('(^|[^a-zA-Z])('+en+')(?![a-zA-Z])','i');
  let node;
  while((node=walker.nextNode())){
   if(node.parentElement.closest('.lexeme,.bankline,table,u'))continue;
   const m=re.exec(node.data);if(!m)continue;
   const start=m.index+m[1].length;
   node.splitText(start+m[2].length);
   const word=node.splitText(start);
   const group=document.createElement('span'),gloss=document.createElement('span');
   group.className='lexeme';gloss.className='cue-zh';gloss.lang='zh-Hans';
   gloss.textContent='（'+zh+'）';
   word.replaceWith(group);group.append(word,gloss);break
  }
 }
}
function build(o,m){
 const r={...o,mode:m,id:m+o.p,results:{},partial:{},week:0,hide:'cn',flips:new Set(),surfaces:[]};
 byId.set(r.id,r);r.jump=(o.tag?o.tag+' · ':'')+r.title;
 const el=document.createElement('section');r.el=el;el.hidden=true;el.className='lesson '+m;el.dataset.id=r.id;
 if(r.questions){
 el.innerHTML='<div class="frame lessonBody">'+titleInfo(r)+'<div class="exercise">'+r.questions.map((q,i)=>lines(q,i,r)).join('')+'</div></div>';
 r.items=$$('.item',el);addCues(r)
 }else{
 el.innerHTML='<div class="'+(m==='notes'?'':'spread')+'"><div class="frame">'+titleInfo(r)+'<div class="page">'+cropHtml([0,0,595.28,841.89],r.p)+'</div></div>'+(m==='notes'?'':'<aside class="panel" aria-label="Spelling activity"></aside>')+'</div>';
 r.panel=$('.panel',el)
 }
 for(const page of $$('.pdfslice',el)){
 const surface={p:r.p,title:r.title,el,clip:page.dataset.crop.split(',').map(Number),page,loading:$('.loading',page),near:false,renderW:0};
 r.surfaces.push(surface);surfaces.set(page,surface)
 }
 main.appendChild(el)
}
function hints(t){
 if(/[\u3400-\u9fff]/.test(t))return words?esc(t).replace(/ *([\u3400-\u9fff]+)/g,'<span class="word" lang="zh-Hans">（$1）</span>'):esc(t.replace(/ *[\u3400-\u9fff]+/g,''));
 if(!words)return esc(t);
 const used=new Set();
 return esc(t).replace(/[a-zA-Z]+(?:[-'][a-zA-Z]+)*/g,s=>{
 const k=s.toLowerCase(),v=book.gloss[k];if(!v||used.has(k)||used.size>=3)return s;
 used.add(k);return s+'<span class="word" lang="zh-Hans">（'+esc(v)+'）</span>'
 })
}
const keys=q=>Array.isArray(q.key)?q.key:[q.key];
const letter=i=>String.fromCharCode(65+i);
function label(q,i){const s=(q.labels||q.options)[i];if(!q.abc)return s;return String(s).trim()===letter(i)?'':String(s).replace(new RegExp('^'+letter(i)+'[.)] +'),'')}
function spellPanel(r){
 const week=r.weeks[r.week];
 r.panel.innerHTML='<div class="panelHead"><div class="label">Spelling</div>'+btn('reset',icon('undo')+' Reset','clear')+'</div><div class="nums">'+r.weeks.map((_,i)=>btn('week','W'+(i+1),'','data-i="'+i+'" '+pressed(i===r.week)+' aria-label="Week '+(i+1)+'"')).join('')+'</div>'+
 '<div class="quiz"><div class="spellmode">'+btn('hidecn','Hide 中文','',pressed(r.hide==='cn'))+btn('hideen','Hide English','',pressed(r.hide==='en'))+'</div><div class="cards">'+week.map(([en,cn],i)=>btn('flip','<span><small>'+(i+1)+'</small>'+esc(r.hide==='cn'?en:cn)+'</span>'+(r.flips.has(i)?'<span class="back">'+esc(r.hide==='cn'?cn:en)+'</span>':icon('show')),'flash','data-i="'+i+'" '+pressed(r.flips.has(i)))).join('')+'</div></div>'
}
function solve(r,i,j){
 const q=r.questions[i],answers=keys(q);
 if(answers.length===1||!answers.includes(j)){delete r.partial[i];r.results[i]={at:j};return}
 delete r.results[i];
 const part=r.partial[i]??=[];
 if(part.includes(j)){r.partial[i]=part.filter(a=>a!==j);return}
 part.push(j);if(part.length===answers.length){delete r.partial[i];r.results[i]={at:j}}
}
function redraw(r,i) {
 const item=r.items[i], q=r.questions[i], state=r.results[i],partial=r.partial[i]||[],correct=keys(q),at=state?.at,ok=at>=0&&correct.includes(at);
 const a=$('.ask',item),f=$('.feedback',item);
 const reveal=$('.review-answer',item);
 reveal.setAttribute('aria-expanded',!!state);$('span',reveal).textContent=state?'Hide Answer':'Review Answer';
 for(const b of $$('.response',item)){
 const j=+b.dataset.i,good=!!state&&correct.includes(j),bad=!good&&at===j,marked=partial.includes(j);
 b.classList.toggle('right',good);b.classList.toggle('wrong',bad);b.classList.toggle('chosen',marked);
 b.setAttribute('aria-pressed',marked||at===j||ok&&good);
 $('.verdict',b).innerHTML=good?icon('check'):bad?icon('no'):marked?icon('check'):''
 }
 const many=$('.select-some',item);if(many)many.textContent='Choose '+correct.length+' answers'+(partial.length?' · '+partial.length+' selected':'');
 const holes=$$('.lineblank',a);
 if(holes.length===1){
 const v=String(q.a).trim();
 const fill=!!state&&!q.abc&&v.length<31&&!/[.,!?;:()\/]/.test(v)&&!/^example/i.test(v)&&!/\b(accepted|possible)\b/i.test(v);
 holes[0].textContent=fill?v:'';holes[0].classList.toggle('filled',fill)
 }
 f.hidden=!state;
 if(!state){f.innerHTML='';return}
 const answer=q.options&&q.abc&&correct.length===1&&(q.a===letter(correct[0])||label(q,correct[0])===q.a)?letter(correct[0])+(label(q,correct[0])?' · '+label(q,correct[0]):''):q.a;
 const verdict=at>=0?(ok?'Correct':'Correct answer'):(q.options?'Correct answer':'Answer');
 f.innerHTML='<div class="keyline"><div><b>'+verdict+'</b> <span>'+esc(answer)+'</span></div>'+'</div><div class="because"><b>Why</b> <span>'+hints(q.why)+'</span></div>'
}
function act(r,item,b,action){
 const i=Number(item.dataset.index);
 if(action==='pick')solve(r,i,Number(b.dataset.i));
 else if(action==='review'||action==='ask'){
 delete r.partial[i];if(r.results[i]&&action==='review')delete r.results[i];else if(!r.results[i])r.results[i]={at:-1}
 }else return;
 redraw(r,i);

 if(!r.results[i])return;
 const f=$('.feedback',item),info=f.getBoundingClientRect();
 if(info.bottom>window.innerHeight-14){
 const offset=Math.max(0,info.top-navHeight()-65);
 const delta=Math.min(offset,info.bottom-window.innerHeight+20);
 if(delta>0)window.scrollBy({top:delta,behavior:'instant'})
 }
}
const reader=document.createElement('dialog');
reader.className='preview';
reader.setAttribute('aria-labelledby','source-title');
reader.innerHTML='<div class="originTop"><strong id="source-title"></strong><div class="originTools">'+btn('pageMinus','−','','aria-label="Zoom out original"')+btn('pageFit','100%','','aria-label="Fit original to width"')+btn('pagePlus','+','','aria-label="Zoom in original"')+'</div>'+btn('closeSource',icon('no')+'关闭','closeSource','autofocus aria-label="关闭原页"')+'</div><div class="originalView"><div class="originalSheet"></div></div>';
document.body.append(reader);
const viewer=$('.originalView',reader),paper=$('.originalSheet',reader);
let previewSeq=0,previewJob=null,originalSheet=null,zoom=100,trigger=null,savedTop=0;
function pageZoom(n){
 const old=zoom;zoom=Math.max(75,Math.min(250,n));
 const top=viewer.scrollTop,mid=viewer.scrollLeft+viewer.clientWidth/2;
 paper.style.width=zoom+'%';
 $('[data-act=pageFit]',reader).textContent=zoom+'%';
 $('[data-act=pageMinus]',reader).disabled=zoom<=75;
 $('[data-act=pagePlus]',reader).disabled=zoom>=250;
 viewer.scrollTo({left:Math.max(0,mid*zoom/old-viewer.clientWidth/2),top:top*zoom/old,behavior:'instant'})
}
function clearPreview(){
 previewSeq++;previewJob?.cancel();previewJob=null;
 const c=$('canvas',paper);if(c){c.height=c.width=0}paper.replaceChildren()
}
async function preview(r,b){
 if(!r?.questions)return;
 clearPreview();const seq=previewSeq;originalSheet=r;
 if(!reader.open){
  savedTop=window.scrollY;trigger=b;root.classList.add('viewing');reader.showModal()
 }
 $('#source-title').textContent='原页 · p. '+r.p;
 paper.innerHTML='<div class="loading">Loading page '+r.p+'…</div>';
 pageZoom(100);viewer.scrollTo(0,0);
 try{
 const doc=await pdf(),page=await doc.getPage(r.p);
 if(seq!==previewSeq||!reader.open)return;
 const w=Math.max(1800,Math.min(2200,viewer.clientWidth*2.15)),vp=page.getViewport({scale:w/page.getViewport({scale:1}).width});
 const c=document.createElement('canvas');c.width=Math.ceil(vp.width);c.height=Math.ceil(vp.height);
 c.setAttribute('role','img');c.setAttribute('aria-label','Original PDF page '+r.p);
 previewJob=page.render({canvasContext:c.getContext('2d',{alpha:false}),viewport:vp});
 await previewJob.promise;
 if(seq!==previewSeq||!reader.open)return;
 paper.style.aspectRatio=c.width+' / '+c.height;
 paper.replaceChildren(c);previewJob=null;page.cleanup()
 }catch(err){
 if(seq!==previewSeq||err.name==='RenderingCancelledException')return;
 paper.innerHTML='<div class="loading failure">Page '+r.p+' could not load.'+btn('pageRetry','Try again','border')+'</div>'
 }
}
reader.addEventListener('close',()=>{
 if(reader.open)return;
 clearPreview();root.classList.remove('viewing');
 trigger?.focus({preventScroll:true});window.scrollTo({top:savedTop,behavior:'instant'})
});
reader.addEventListener('click',e=>{if(e.target===reader)reader.close()});
function withPlace(edit){
 if(!current?.questions){edit();return}
 const y=navHeight()+Math.min(72,window.innerHeight*.1);
 const sheet=active.find(r=>r.el.getBoundingClientRect().bottom>y)||current;
 const focus=$$('.sheetbar, .context, .item',sheet.el).find(el=>el.getBoundingClientRect().bottom>y)||sheet.el;
 const before=focus.getBoundingClientRect();
 const depth=Math.max(0,Math.min(1,(y-before.top)/Math.max(1,before.height)));
 edit();
 const after=focus.getBoundingClientRect();
 const shift=after.top-before.top+(after.height-before.height)*depth;
 if(Math.abs(shift)>.5)window.scrollBy({top:shift,behavior:'instant'});
 updatePos(sheet)
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-act]');if(!b)return;
 const a=b.dataset.act,i=Number(b.dataset.i);
 if(a==='source')return preview(byId.get(b.closest('.lesson')?.dataset.id)||current,b);
 if(a==='closeSource')return reader.close();
 if(a==='pageRetry')return preview(originalSheet,trigger);
 if(a==='pageFit'||a==='pageMinus'||a==='pagePlus')return pageZoom(a==='pageFit'?100:zoom+(a==='pageMinus'?-25:25));
 if(a==='grade')return openMode(mode==='uasa'?'notes':mode,Number(b.dataset.grade));
 if(a==='mode')return openMode(b.dataset.mode);
 if(a==='prev'||a==='next')return go(active[active.indexOf(current)+(a==='next'?1:-1)]);
 if(a==='wide'){wide=!wide;b.setAttribute('aria-pressed',wide);withPlace(()=>document.body.classList.toggle('is-wide',wide));if(!current?.questions)go(current);schedule();return}
 if(a==='words'){words=!words;b.setAttribute('aria-pressed',words);withPlace(()=>{root.classList.toggle('gloss-off',!words);for(const r of byId.values())if(r.questions)for(const i of Object.keys(r.results))redraw(r,+i)});return}
 if(['minus','plus','size'].includes(a)){
 font=a==='size'?21:Math.max(15,Math.min(35,font+(a==='plus'?2:-2)));withPlace(()=>root.style.setProperty('--font',font+'px'));
 $('[data-act=size]').textContent=font+'px';$('[data-act=plus]').disabled=font>=35;$('[data-act=minus]').disabled=font<=15;return
 }
 const r=byId.get(b.closest('.lesson')?.dataset.id);if(!r)return;
 if(a==='retry'){
 const surface=surfaces.get(b.closest('.pdfslice'));if(surface){surface.error=false;surface.loading.classList.remove('failure');surface.loading.textContent='Loading page '+surface.p+'…';schedule()}return
 }
 if(a==='link')return openMode(r.mode==='notes'?'practice':'notes',grade,r.link);
 if(r.questions){
 if(a==='reset'){const touched=new Set([...Object.keys(r.results),...Object.keys(r.partial)]);r.results={};r.partial={};for(const i of touched)redraw(r,+i);return}
 const item=b.closest('.item');if(item)act(r,item,b,a);return
 }
 switch(a){
 case 'reset':r.flips.clear();break;
 case 'flip':r.flips.has(i)?r.flips.delete(i):r.flips.add(i);break;
 case 'week':r.week=i;r.flips.clear();break;
 case 'hidecn':case 'hideen':r.hide=a.slice(4);r.flips.clear();break;
 default:return
 }
 spellPanel(r)
});
for(const m of Object.keys(modes))for(const sheet of book[m])build(sheet,m);
document.fonts?.load('21px NotesPrint').catch(()=>{});openMode(mode);window.addEventListener('resize',schedule);
