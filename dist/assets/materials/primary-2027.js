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
let grade=book.grades[0],mode='notes',font=19,words=true,wide=false,active=[],current=null;
const memo={},mobile=matchMedia('(max-width:735px)');
header.innerHTML='<div class="bar"><div class="row"><div class="brand"><div class="logo">'+icon('book')+'</div><div><div class="eyebrow">'+esc(book.month)+' 2027</div><h1>Year '+book.grades.join(' + ')+' English</h1></div></div>'+
 (book.grades.length>1?'<div class="levels" role="group" aria-label="Year group">'+book.grades.map(g=>btn('grade','Year '+g,'','data-grade="'+g+'"')).join('')+'</div>':'')+
 '<div class="tools">'+btn('words','中文','wordToggle',pressed(words)+' title="Word meanings in explanations · 显示词义"')+
 '<div class="fit">'+btn('minus','A−','','aria-label="Smaller activity text"')+btn('size','19px','size','title="Reset text size"')+btn('plus','A+','','aria-label="Larger activity text"')+'</div>'+
 btn('wide',icon('wide')+'<span class="wideText">Wide</span>','wide',pressed(false)+' title="Expand the page"')+'</div></div></div>'+
 '<div class="nav"><div class="row"><nav class="modes" aria-label="Sections">'+Object.keys(modes).map((m,i)=>btn('mode',icon(tabs[i])+modes[m],'','data-mode="'+m+'"')).join('')+'</nav>'+
 '<div class="jump">'+btn('prev',icon('prev'),'','aria-label="Previous sheet"')+'<select id="choose" aria-label="Go to a lesson or page"></select>'+btn('next',icon('next'),'','aria-label="Next sheet"')+'</div></div></div>';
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
const observer=new IntersectionObserver(entries=>{
 for(const e of entries){
 const rec=byId.get(e.target.dataset.id);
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
 const w=targetW(r),vp=p.getViewport({scale:w/p.getViewport({scale:1}).width});
 const c=document.createElement('canvas');c.width=Math.round(vp.width);c.height=Math.round(vp.height*(r.cut||1));c.setAttribute('aria-label',book.month+' · Page '+r.p+' · '+r.title);c.setAttribute('role','img');
 r.job=p.render({canvasContext:c.getContext('2d',{alpha:false}),viewport:vp});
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
 const sid=id||memo[mode+(mode==='uasa'?'':grade)];
 active=[];
 for(const r of byId.values()){
 const match=r.mode===mode&&(mode==='uasa'||r.grade===grade);
 if(!match){if(!r.el.hidden){observer.unobserve(r.page);visible.delete(r);release(r);r.el.hidden=true}continue}
 active.push(r);r.el.hidden=false;observer.observe(r.page);
 if(r.panel)panel(r)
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
function build(o,m){
 const r={...o,mode:m,id:m+o.p,qi:0,results:{},partial:{},week:0,hide:'cn',flips:new Set(),near:false,renderW:0};
 byId.set(r.id,r);r.jump=(o.tag?o.tag+' · ':'')+r.title;
 const el=document.createElement('section');r.el=el;el.hidden=true;el.className='lesson '+m;el.dataset.id=r.id;
 el.innerHTML='<div class="'+(m==='notes'?'':'spread')+'"><div class="frame">'+titleInfo(r)+'<div class="page" style="aspect-ratio:595.28 / '+(841.89*(r.cut||1))+'" data-id="'+r.id+'"><div class="loading" role="status">Loading page '+r.p+'…</div></div></div>'+(m==='notes'?'':'<aside class="panel" aria-label="Page '+r.p+' activity"></aside>')+'</div>';
 r.page=$('.page',el);r.panel=$('.panel',el);r.loading=$('.loading',el);
 if(r.questions){
 const hot=(i,v,j=-1)=>btn('hot','',j===-1?'hot num':'hot opt','data-q="'+i+'" data-opt="'+j+'" aria-label="'+esc('Question '+r.questions[i].n+(j===-1?'':' · '+r.questions[i].options[j]))+'" style="top:'+v[1]+'%;height:'+v[3]+'%;'+(j<0?'':'left:'+v[0]+'%;width:'+v[2]+'%;')+'"');
 r.page.insertAdjacentHTML('beforeend','<div class="band" hidden></div>'+r.questions.map((q,i)=>(q.pos?hot(i,q.pos):'')+(q.areas||[]).map((a,j)=>hot(i,a,j)).join('')).join(''))
 }
 main.appendChild(el)
}
function hints(t){
 if(!words)return esc(t);
 const used=new Set();
 return esc(t).replace(/[a-zA-Z]+(?:[-'][a-zA-Z]+)*/g,s=>{
 const k=s.toLowerCase(),v=book.gloss[k];if(!v||used.has(k)||used.size>=6)return s;
 used.add(k);return s+'<span class="word" lang="zh-Hans">（'+esc(v)+'）</span>'
 })
}
const keys=q=>Array.isArray(q.key)?q.key:[q.key];
const letter=i=>String.fromCharCode(65+i);
function label(q,i){const s=(q.labels||q.options)[i];if(!q.abc)return s;return String(s).trim()===letter(i)?'':String(s).replace(new RegExp('^'+letter(i)+'[.)] +'),'')}
function mark(r){
 const q=r.questions[r.qi],band=$('.band',r.el);
 band.hidden=!q.pos;
 if(q.pos){band.style.top=(q.pos[1]-q.pos[3]/2)+'%';band.style.height=q.pos[3]+'%'}
 for(const b of $$('.hot',r.page)){
 const i=+b.dataset.q,j=+b.dataset.opt,v=r.results[i],good=keys(r.questions[i]).includes(j);
 b.classList.toggle('on',r.qi===i);b.classList.toggle('done',!!v);b.classList.toggle('good',!!v&&j>=0&&good);b.classList.toggle('bad',!!v&&j>=0&&v.at===j&&!good)
 }
}
function spellPanel(r){
 const week=r.weeks[r.week];
 r.panel.innerHTML='<div class="panelHead"><div class="label">Spelling</div>'+btn('reset',icon('undo')+' Reset','clear')+'</div><div class="nums">'+r.weeks.map((_,i)=>btn('week','W'+(i+1),'','data-i="'+i+'" '+pressed(i===r.week)+' aria-label="Week '+(i+1)+'"')).join('')+'</div>'+
 '<div class="quiz"><div class="spellmode">'+btn('hidecn','Hide 中文','',pressed(r.hide==='cn'))+btn('hideen','Hide English','',pressed(r.hide==='en'))+'</div><div class="cards">'+week.map(([en,cn],i)=>btn('flip','<span><small>'+(i+1)+'</small>'+esc(r.hide==='cn'?en:cn)+'</span>'+(r.flips.has(i)?'<span class="back">'+esc(r.hide==='cn'?cn:en)+'</span>':icon('show')),'flash','data-i="'+i+'" '+pressed(r.flips.has(i)))).join('')+'</div></div>'
}
function selectOpt(r,j){
 const i=r.qi,answers=keys(r.questions[i]);
 if(answers.length>1&&answers.includes(j)){
 const partial=r.partial[i]??=[];
 if(!partial.includes(j))partial.push(j);
 if(partial.length<answers.length&&!r.results[i])return
 }
 delete r.partial[i];r.results[i]={at:j}
}
function panel(r){
 if(r.mode==='spelling'){spellPanel(r);return}
 const q=r.questions[r.qi],res=r.results[r.qi],opts=q.options,correct=keys(q),chosen=res?.at,wasTap=chosen>=0,ok=wasTap&&correct.includes(chosen);
 const wordOnly=opts&&opts.every((s,i)=>label(q,i)==='');
 const num=String(q.n),name=/^\d+[a-z]?$/i.test(num)?'Question '+num:num;
 const choices=opts?'<div class="choices'+(wordOnly?' compact':'')+'">'+opts.map((s,i)=>{
 let text=label(q,i),part=r.partial[r.qi]?.includes(i),good=!!res&&correct.includes(i),bad=chosen===i&&!good;
 return btn('pick',(q.abc?'<span class="key">'+letter(i)+'</span>':'')+(text?'<span>'+esc(text)+'</span>':'')+(good?icon('check'):bad?icon('no'):''),'pick'+(good?' good':bad?' bad':part?' marked':''),'data-i="'+i+'" '+pressed(chosen===i||part)+' aria-label="'+esc((q.abc?letter(i)+' ':'')+text+(good?' · correct':bad?' · incorrect':''))+'"')
 }).join('')+'</div>':'';
 const ans=opts&&q.abc?correct.map(i=>letter(i)+(label(q,i)?' · '+label(q,i):'')).join(' / '):q.a;
 const alt=opts&&q.abc&&q.a&&!correct.some(i=>[letter(i),opts[i],label(q,i),letter(i)+'. '+label(q,i)].includes(q.a))&&!/^[A-J][). :—–-]/.test(q.a)&&correct.length===1&&!label(q,correct[0])?' · '+q.a:'';
 const reveal=res?'<div class="answer" role="status"><div class="ansLabel">'+(wasTap&&ok?'Correct':(!opts?'Suggested answer':'Correct answer'))+'</div><div class="correct">'+esc(ans+alt)+'</div><div class="explain"><b>Why</b>'+hints(q.why)+'</div>'+btn('again',icon('undo')+' Try again','again')+'</div>':'<p class="hint">'+(opts?(correct.length>1?'Choose '+correct.length+' answers · '+(r.partial[r.qi]?.length||0)+' selected.':'Choose an option or reveal the answer.'):'Try it on the page, then check your answer.')+'</p>'+btn('review',icon('show')+' Review Answer','review');
 r.panel.innerHTML='<div class="panelHead"><div class="label">Questions</div>'+btn('back',icon('up')+' Page '+r.p,'rewind')+btn('reset',icon('undo')+' Reset','clear','title="Reset this page"')+'</div><div class="nums">'+r.questions.map((v,i)=>btn('num',esc(v.n),r.results[i]?'done':'','data-i="'+i+'" '+pressed(i===r.qi))).join('')+'</div><div class="quiz"><div class="qtitle">'+esc(name)+'</div>'+(q.stem?'<p class="stem">'+esc(q.stem)+'</p>':'')+choices+reveal+'</div>';
 mark(r)
}
function focusLine(r){
 if(mobile.matches)return;
 let spot=$('.hot.num.on',r.page);
 if(spot){const b=spot.getBoundingClientRect();if(b.top<navHeight()+16||b.bottom>innerHeight-86)window.scrollBy({top:b.top-navHeight()-(innerHeight-navHeight())*.32,behavior:'instant'})}
}
function showPanel(r,act){
 if(mobile.matches){
 if(act==='hot')r.panel.scrollIntoView({block:'start',behavior:'instant'});
 else if(['pick','review'].includes(act))$('.answer',r.panel)?.scrollIntoView({block:'nearest',behavior:'instant'});
 return
 }
 if(act==='num'||act==='hot'){r.panel.scrollTop=0;focusLine(r)}
 const b=r.panel.getBoundingClientRect();
 if(b.top<navHeight()||b.top>innerHeight-145)window.scrollBy({top:b.top-navHeight()-14,behavior:'instant'});
 if(['pick','review','hot'].includes(act)){
 const answer=$('.answer',r.panel);if(!answer)return;
 const dy=answer.getBoundingClientRect().bottom-r.panel.getBoundingClientRect().bottom;
 if(dy>2)r.panel.scrollTop+=Math.min(dy+10,answer.offsetTop-8);
 }else if(act==='again'||act==='reset')r.panel.scrollTop=0
}
document.addEventListener('click',e=>{
 const b=e.target.closest('button[data-act]');if(!b)return;
 const a=b.dataset.act,i=Number(b.dataset.i);
 if(a==='grade')return openMode(mode==='uasa'?'notes':mode,Number(b.dataset.grade));
 if(a==='mode')return openMode(b.dataset.mode);
 if(a==='prev'||a==='next')return go(active[active.indexOf(current)+(a==='next'?1:-1)]);
 if(a==='wide'){wide=!wide;b.setAttribute('aria-pressed',wide);document.body.classList.toggle('is-wide',wide);go(current);schedule();return}
 if(a==='words'){words=!words;b.setAttribute('aria-pressed',words);for(const r of active)if(r.panel&&r.results[r.qi])panel(r);return}
 if(['minus','plus','size'].includes(a)){
 font=a==='size'?19:Math.max(15,Math.min(35,font+(a==='plus'?2:-2)));root.style.setProperty('--font',font+'px');
 $('[data-act=size]').textContent=font+'px';$('[data-act=plus]').disabled=font>=35;$('[data-act=minus]').disabled=font<=15;return
 }
 const r=byId.get(b.closest('.lesson')?.dataset.id);if(!r)return;
 switch(a){
 case 'retry':r.error=false;r.loading.classList.remove('failure');r.loading.textContent='Loading page '+r.p+'…';schedule();return;
 case 'link':return openMode(r.mode==='notes'?'practice':'notes',grade,r.link);
 case 'back':return go(r);
 case 'reset':r.results={};r.partial={};r.flips.clear();break;
 case 'flip':r.flips.has(i)?r.flips.delete(i):r.flips.add(i);break;
 case 'week':r.week=i;r.flips.clear();break;
 case 'hidecn':case 'hideen':r.hide=a.slice(4);r.flips.clear();break;
 case 'num':r.qi=i;break;
 case 'pick':selectOpt(r,i);break;
 case 'hot':r.qi=+b.dataset.q;if(+b.dataset.opt>=0)selectOpt(r,+b.dataset.opt);break;
 case 'review':delete r.partial[r.qi];r.results[r.qi]={at:-1};break;
 case 'again':delete r.partial[r.qi];delete r.results[r.qi];break;
 default:return
 }
 panel(r);showPanel(r,a)
});
for(const mode of Object.keys(modes))for(const sheet of book[mode])build(sheet,mode);
openMode(mode);window.addEventListener('resize',schedule);
