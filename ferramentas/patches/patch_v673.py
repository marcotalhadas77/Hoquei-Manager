"""V6.73 · Lances em 3D no jogo ao vivo (fase 1, pedido do utilizador «Sim, começa»).

Cada lance do teu jogo ao vivo (jogos de clubes, no pavilhão da casa) passa num ecrã grande em 3D e depois volta
ao jogo: o lance é o mesmo da pista 2D (posições, passes, remates, desfecho), com os jogadores verdadeiros (nome e
número nas costas), as camisolas dos clubes, o pavilhão do clube da casa (os 9 especiais feitos pelas fotos ou o
pavilhão geral com as cores, o emblema e os patrocinadores) e o público pela assistência do jogo. Golo = repetição
em câmara lenta. Velocidade 1× e 2×: todos os lances; 4×: só os golos; Rápido: nenhum. «Saltar» (ou Espaço) e
botão «Lances em 3D / 2D» na barra do jogo. Sem 3D (placa gráfica sem WebGL ou erro), os lances ficam em 2D.
Fora nesta fase: livres diretos, penáltis, prolongamento e desempate, campo neutro e seleções.

O motor 3D (three.js, bonecos do Mixamo, pavilhões) vem de ferramentas/motor3d (monta_motor.py) e fica no jogo em
<script> que só são ligados no 1.º jogo ao vivo com os lances 3D."""
import sys, os
SRC, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motor3d'))
from monta_motor import montar

s = open(SRC, encoding='utf-8').read()


def once(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f'{label}: {n} ocorrências'
    s = s.replace(old, new)


JS = r"""
// ===== V6.73 · Lances em 3D no jogo ao vivo (fase 1) =====
// Motor 3D (ferramentas/motor3d): o jogo liga os <script> escondidos no 1.º jogo ao vivo com 3D, monta o pavilhão do clube da
// casa (m3dBoot) e, em cada lance da pista 2D, grava o lance (m3dRec) e passa-o no ecrã grande (#m3d). A pista 2D fica parada
// (L.m3) até o 3D acabar; depois salta para o fim do lance e o jogo continua como sempre.
const M3D={st:'off',match:null,eng:null,root:null,busy:false,L:null,err:null,mod:null,libs:false,gl:null,rec:false};
const M3D_S=new Set(['Azzurra Novara','Azzurra Novara B','CE Lleida','Hispano','Candelária']);
function m3dGL(){
  if(M3D.gl==null){try{const c=document.createElement('canvas');M3D.gl=Boolean(c.getContext('webgl2')||c.getContext('webgl'));}catch{M3D.gl=false;}}
  return M3D.gl;
}
function m3dOn(){const s=p2Set();return s.d3!==false&&!s.off&&m3dGL();}
// jogos de clubes no pavilhão da casa (fase 1: sem seleções nem campo neutro)
function m3dClubLive(live){
  if(!live||live.nt22||live.neutral||live.openingDay!==undefined)return false;
  try{const v=gameVenue(live),a=clubArenas.get(live.home);if(v?.name&&a?.name&&v.name!==a.name)return false;}catch{}
  return clubs[live.home]&&clubs[live.away];
}
function m3dLibs(){
  if(M3D.libs)return;
  for(const id of ['m3d-libs','m3d-motor']){const src=document.getElementById(id);if(!src)throw new Error('motor 3D em falta');
    const sc=document.createElement('script');sc.textContent=src.textContent;document.head.appendChild(sc);}
  M3D.libs=true;
  if(!window.THREE||typeof window.m3dBoot!=='function')throw new Error('motor 3D não arrancou');
}
// ---- dados dos clubes para o pavilhão 3D (o mesmo formato da prévia) ----
const m3dImg=src=>new Promise(r=>{if(!src)return r(null);const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});
function m3dCv(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d',{willReadFrequently:true})];}
const m3dHex=a=>'#'+a.map(v=>Math.round(Math.max(0,Math.min(255,v))).toString(16).padStart(2,'0')).join('');
const m3dDist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
function m3dClusters(px){
  const m=new Map();for(const p of px){const k=(p[0]>>4)<<8|(p[1]>>4)<<4|(p[2]>>4);const e=m.get(k)||{n:0,r:0,g:0,b:0};e.n++;e.r+=p[0];e.g+=p[1];e.b+=p[2];m.set(k,e);}
  const L=[...m.values()].sort((a,b)=>b.n-a.n),C=[];
  for(const e of L){const c=[e.r/e.n,e.g/e.n,e.b/e.n];const f=C.find(x=>m3dDist(x.c,c)<70);if(f){const t=f.n+e.n;f.c=f.c.map((v,i)=>(v*f.n+c[i]*e.n)/t);f.n=t;}else C.push({c,n:e.n});}
  C.sort((a,b)=>b.n-a.n);const T=px.length||1;return C.map(x=>({c:x.c,f:x.n/T}));
}
// camisola: cor principal, 2.ª cor, mangas e desenho (s = lisa, h = listas, v = riscas)
function m3dKit(im){
  const W=120,H=Math.round(120*im.height/im.width),[c,g]=m3dCv(W,H);g.drawImage(im,0,0,W,H);const d=g.getImageData(0,0,W,H).data;
  let x0=W,x1=0,y0=H,y1=0;
  for(let y=0;y<H;y++){let n=0,a=W,b=0;for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]>200){n++;if(x<a)a=x;if(x>b)b=x;}if(n>W*.3){if(y<y0)y0=y;if(y>y1)y1=y;if(a<x0)x0=a;if(b>x1)x1=b;}}
  if(x1<=x0||y1<=y0)return null;const bw=x1-x0,bh=y1-y0;
  const zone=(ax,bx,ay,by)=>{const P=[];for(let y=Math.round(y0+ay*bh);y<=y0+by*bh;y++)for(let x=Math.round(x0+ax*bw);x<=x0+bx*bw;x++){const i=(y*W+x)*4;if(d[i+3]>200)P.push([d[i],d[i+1],d[i+2],x,y]);}return P;};
  const T=zone(.3,.7,.42,.95),Cs=m3dClusters(T);if(!Cs.length)return null;
  const A=Cs[0],B=Cs.slice(1).find(x=>m3dDist(x.c,A.c)>80);let pat='s';
  if(B&&B.f>.18){const col=new Map(),row=new Map();
    for(const p of T){const da=m3dDist(p,A.c),db=m3dDist(p,B.c);if(Math.min(da,db)>75)continue;const isA=da<db?1:0;
      const cc=col.get(p[3])||[0,0];cc[0]+=isA;cc[1]++;col.set(p[3],cc);const rr=row.get(p[4])||[0,0];rr[0]+=isA;rr[1]++;row.set(p[4],rr);}
    const v=M=>{const f=[...M.values()].filter(x=>x[1]>=4).map(x=>x[0]/x[1]);if(f.length<4)return 0;const m=f.reduce((a,b)=>a+b,0)/f.length;return f.reduce((a,b)=>a+(b-m)**2,0)/f.length;};
    const vc=v(col),vr=v(row);if(Math.max(vc,vr)>.05){if(vc>vr*1.4)pat='v';else if(vr>vc*1.4)pat='h';}}
  const S=m3dClusters(zone(.03,.15,.16,.3).concat(zone(.85,.97,.16,.3)));
  return {p:pat,a:m3dHex(A.c),b:B?m3dHex(B.c):null,s:S.length?m3dHex(S[0].c):null};
}
function m3dIni(n){
  const sp={'Sporting':'SCP','Benfica':'SLB','Académica':'AAC','Vilafranquense':'UDV'};if(sp[n])return sp[n];
  const w=n.replace(/[«»"]/g,'').split(/\s+/).filter(x=>x&&!/^(Os|As|de|da|do|dos|das|di|del|la|le|y|e)$/.test(x));
  if(w.length===1)return w[0].normalize('NFD').replace(/[̀-ͯ]/g,'').slice(0,3).toUpperCase();
  let s='';for(const x of w){s+=/^[A-ZÀ-Ý.]{2,5}$/.test(x)?x.replace(/\./g,''):x[0].toUpperCase();}return s.slice(0,4);
}
async function m3dClub(id,full,P){
  const c=clubs[id],par=parentOf.get(id),A=clubArenas.get(id)||{},city=travelLocations.get(id)?.city||realDb.info?.[id]?.[0]||null;
  const nm=c.name,pn=par!=null?clubs[par]?.name:null;
  const src=crestFor(id)||(par!=null?crestFor(par):null);let crest=null,dom=null;
  if(src){const im=await m3dImg(src);if(im){crest=P.crests.push(src)-1;try{const [,g]=m3dCv(48,48);g.drawImage(im,0,0,48,48);dom=dominantCrestColour(g.getImageData(0,0,48,48).data);}catch{}}}
  const kc=kitColors[nm]||(pn?kitColors[pn]:null);
  let kit=null;
  if(full){const kim=await m3dImg(clubKits[nm]||(pn?clubKits[pn]:null));if(kim){try{kit=m3dKit(kim);}catch{}}if(kit&&M3D_S.has(nm))kit.p='s';}
  const g=trLeague(id);let div=null;try{div=g>=0?division(g):null;}catch{}
  return {id,n:nm,co:countries[c.country]??null,lg:g>=0?leagues[g]??null:null,div,pv:A.name||null,cap:A.capacity||null,city,par:null,pid:par??null,
    rgb:kc?.rgb||dom||null,wh:kc?.white?1:0,crest,kit,ini:m3dIni(pn||nm),fem:jrFem(id)?1:0,pl:jrPl(id)?1:0,sq:[]};
}
async function m3dCfg(live){
  const H=live.home,A=live.away,P={clubs:[],crests:[],sp:{}},seen=new Map();
  const add=async(id,full)=>{if(id==null||seen.has(id)||!clubs[id])return;seen.set(id,P.clubs.length);P.clubs.push(null);const k=seen.get(id);P.clubs[k]=await m3dClub(id,full,P);};
  await add(H,true);await add(A,true);
  for(const id of [H,A]){const par=parentOf.get(id);if(par!=null)await add(par,true);}
  const g=trLeague(H);for(const id of (state.groups?.[g]||[]).slice(0,18))await add(id,false);
  for(const c of P.clubs)if(c.pid!=null&&seen.has(c.pid))c.par=seen.get(c.pid);
  for(const [id,k] of [[H,seen.get(H)],[A,seen.get(A)]]){const f=p2Five(live,id),L=[f.gk,...f.d,...f.a];P.clubs[k].sq=L.map(p=>p?[p.name,p.shirt??'']:['','']);}
  // patrocinadores: os do clube da casa (placas) e depois as empresas do país, só os que têm logótipo
  const co=P.clubs[0].co,sp=[],had=new Set(),put=n=>{if(!n||had.has(n)||sp.length>=8)return;const src=sp7LogoSrc(n);if(!src)return;had.add(n);sp.push([n,src]);};
  try{for(const d of state.sp7?.c?.[owningClub(H)]?.b||[])put(d?.co);}catch{}
  for(const L of SP7_CO[co]||[])for(const n of L)put(n);
  if(co)P.sp[co]=sp;
  let occ=.92;try{const e=gameEconomics(live);if(e?.capacity)occ=Math.max(.04,Math.min(1,e.attendance/e.capacity));}catch{}
  let clash=false;try{clash=teamColours(H,A)[1]==='#ffd39b';}catch{}
  return {PAVD:P,away:seen.get(A),clash,qs:'?clube='+encodeURIComponent(P.clubs[0].n)+'&lotacao='+Math.round(occ*100)};
}
// ---- ecrã do 3D ----
function m3dRootMake(){
  const r=document.createElement('div');r.id='m3d';r.setAttribute('aria-hidden','true');
  r.innerHTML='<canvas id="c"></canvas><div class="vig"></div>'+
    '<div class="bug"><div class="lg">HM</div><div class="clk" id="clk">00:00</div><div class="t"><i></i><img id="i1" alt="">CASA</div><div class="sc" id="sc">0 – 0</div><div class="t"><img id="i2" alt="">FORA<i></i></div></div>'+
    '<div class="rep" id="rep"><i></i>REPETIÇÃO</div><div class="nm" id="nm"></div>'+
    '<div class="goal" id="goal"><div class="g">GOLO!</div><div class="n"><b></b><small></small></div></div>'+
    '<div class="tick" id="tick"><b>LANCE</b><span id="tk"></span></div><div class="flash" id="flash"></div>'+
    '<div class="ctl" id="ctl"><button data-c="fm" class="on">.</button><button data-c="all">.</button><button data-c="top">.</button><button data-c="tv">.</button><button data-c="free">.</button><i></i><button data-s="fast">.</button><button data-s="pause">.</button><button data-s="again">.</button></div>'+
    '<div class="help"></div><div class="tag"></div>'+
    '<div class="load" id="load"><b>A PREPARAR O PAVILHÃO 3D…</b><small>Só no início do jogo</small></div>'+
    '<div class="m3d-bar"><button type="button" data-m3d="skip">Saltar <small>Espaço</small></button><button type="button" data-m3d="off">Ver lances em 2D</button></div>';
  document.body.appendChild(r);return r;
}
function m3dDrop(){
  try{M3D.eng?.dispose();}catch(e){console.error(e);}
  M3D.root?.remove();Object.assign(M3D,{st:'off',match:null,eng:null,root:null,busy:false,L:null});
}
async function m3dStart(live){
  M3D.st='boot';M3D.match=live;M3D.err=null;
  const wasP=LV.paused;LV.paused=true;clearTimeout(LV.timer);
  let root=null;
  try{
    root=m3dRootMake();M3D.root=root;root.classList.add('boot');
    await new Promise(r=>setTimeout(r,80));
    m3dLibs();
    if(!M3D.mod)M3D.mod=JSON.parse(document.getElementById('m3d-modelos').textContent);
    const CFG=await m3dCfg(live);
    if(state.match!==live)throw new Error('o jogo acabou');
    CFG.root=root;CFG.modelos=M3D.mod;
    const eng=window.m3dBoot(CFG);M3D.eng=eng;
    await Promise.race([eng.ready,new Promise((_,no)=>setTimeout(()=>no(new Error('o 3D demorou demasiado')),45000))]);
    if(state.match!==live)throw new Error('o jogo acabou');
    eng.warm();M3D.st='ready';
  }catch(e){
    const gone=state.match!==live;if(!gone){console.error(e);M3D.err=String(e?.message||e);}
    try{M3D.eng?.dispose();}catch{}M3D.eng=null;root?.remove();M3D.root=null;M3D.st=gone?'off':'fail';if(gone)M3D.match=null;
  }finally{
    root?.classList.remove('boot');
    if(state.match===live){LV.paused=wasP;try{render();}catch{}if(!LV.paused)lvSchedule(200);}
  }
}
// ---- quando há lance em 3D ----
function m3dWant(L){
  const live=state?.match;
  if(M3D.st!=='ready'||M3D.busy||!live||live!==M3D.match||!m3dOn()||document.hidden)return false;
  if(live.et||live.so||!L?.ev||!L.st)return false;
  const e=L.ev;if(e.type==='direct'||e.pen||e.direct)return false;
  const sp=lvSpeed();if(sp===8||(sp===4&&L.outc!=='golo'))return false;
  for(const side of [L.st.A,L.st.D]){const gk=side.filter(q=>q.p?.role==='GR').length;if(gk>1||side.length-gk>4)return false;}
  return true;
}
const M3D_DP=new DOMParser(),m3dTxt=t=>{const x=String(t??'');if(!x)return '';return (M3D_DP.parseFromString(x,'text/html').body.textContent||'').replace(/\s+/g,' ').trim();};
// grava o lance da pista 2D numa cópia (as mesmas jogadas, passo a passo, sem mexer no ecrã)
function m3dRec(L){
  const live=state.match,ev=L.ev,attH=ev.team===live.home?1:0,ps=p2Set(),sp=ps.speed,box=P2.box,cap=P2.cap,Hs=1/60,dt=Hs*P2_SLOW;
  M3D.rec=true;ps.speed=1;P2.box=null;P2.cap={innerHTML:''};
  try{
    const Lc=p2Clone(L);p2Start(Lc);
    const ents=[...Lc.A.map(q=>[q,attH]),...Lc.D.map(q=>[q,1-attH])].filter(([q])=>q.p).map(([q,team])=>({q,pid:q.p.id,name:q.p.name,num:q.p.shirt??'',team,gk:q.p.role==='GR',x:[],y:[]}));
    const acts=[],put=()=>{for(const e of ents){e.x.push(e.q.x);e.y.push(e.q.y);}};
    let tau=0,i=-1,n=0;put();
    const mark=()=>{if(Lc.i===i||Lc.done)return;if(i>=0)acts[i].t1=tau;i=Lc.i;const A=Lc.acts[i];
      acts[i]={k:A.k,o:A.o?.id,f:A.f?.id,to:A.to?.id,via:A.via?{x:A.via.x,y:A.via.y}:null,near:!!A.near,lob:!!A.lob,post:!!A.post,low:!!A.low,tg:A.tg?{x:A.tg.x,y:A.tg.y}:null,t0:tau};};
    mark();
    while(!Lc.done&&n<6000){p2Step(Lc,Hs);tau+=dt;n++;put();mark();}
    if(i>=0)acts[i].t1=tau;
    const k=live.events.indexOf(ev),before=k>=0?live.events.slice(0,k):[];
    const sc=[before.filter(e=>e.type==='goal'&&e.team===live.home).length,before.filter(e=>e.type==='goal'&&e.team===live.away).length];
    const sh=Lc.acts.findLast?.(a=>a.k==='shot')??null,who=sh?.f?.name??ev.name??'';
    return {att:attH,outc:Lc.outc,kind:Lc.kind,min:Lc.minute??ev.minute??0,sc,dt,n:ents[0]?.x.length??0,
      ents:ents.map(({q,...e})=>e),acts,lines:acts.map((a,j)=>[a.t0,m3dTxt(Lc.lines?.[j])]).filter(x=>x[1]),fin:m3dTxt(Lc.end),
      after:Lc.ball?{x:Lc.ball.x,y:Lc.ball.y}:null,gWho:(who?String(who).replace(/[“”"«»]/g,'')+' · ':'')+club(ev.team),gSub:m3dTxt(Lc.kind)+' · '+Math.max(1,Math.ceil(Lc.minute??ev.minute??0))+'′'};
  }finally{M3D.rec=false;ps.speed=sp;P2.box=box;P2.cap=cap;}
}
async function m3dPlay(L,R){
  M3D.busy=true;M3D.L=L;const root=M3D.root,eng=M3D.eng;
  const guard=setTimeout(()=>{try{eng.stop();}catch{}},60000);
  try{eng.load(R);eng.resize();root.classList.add('on');root.setAttribute('aria-hidden','false');await eng.play({rep:true});}
  catch(e){console.error(e);}
  clearTimeout(guard);root.classList.remove('on');root.setAttribute('aria-hidden','true');
  setTimeout(()=>{
    L.m3=0;let n=0;while(!L.done&&n++<20000)p2Step(L,.05);
    M3D.busy=false;M3D.L=null;try{render();}catch{}
  },120);
}
p2Start=(prev=>function(L){
  if(M3D.rec||!L)return prev(L);
  let R=null;try{if(m3dWant(L))R=m3dRec(L);}catch(e){console.error(e);R=null;}
  prev(L);
  if(R&&R.n>2&&R.acts.length){L.m3=1;m3dPlay(L,R);}
})(p2Start);
// a pista 2D fica parada enquanto o lance passa em 3D (e o lance não acaba à força ao fim de 12 s)
p2Step=(prev=>function(L,dt){if(L&&L.m3)return;return prev(L,dt);})(p2Step);
p2Loop=(prev=>function(ts){const L=P2.lance;if(L&&L.m3)L.age=0;return prev(ts);})(p2Loop);
// botão na barra do jogo: lances em 3D ou em 2D
function m3dBar(){
  const tools=document.querySelector('.lv2 .lv2-tools');if(!tools)return;
  if(!m3dGL()||!m3dClubLive(state?.match)){tools.querySelector('[data-m3d]')?.remove();return;}
  let b=tools.querySelector('[data-m3d="tog"]');if(!b){b=document.createElement('button');b.type='button';b.dataset.m3d='tog';b.className='m3d-tog';tools.prepend(b);}
  const on=p2Set().d3!==false;
  b.textContent=!on?'Lances em 2D':M3D.st==='fail'?'3D indisponível':M3D.st==='boot'?'3D: a preparar…':'Lances em 3D';
  b.classList.toggle('on',on&&M3D.st!=='fail');
  b.title=!on?'Os lances passam na pista 2D. Carrega para os ver em 3D.':M3D.st==='fail'?'O 3D não arrancou neste computador ('+(M3D.err||'erro')+'). Os lances ficam em 2D.':'Cada lance passa num ecrã grande em 3D e volta ao jogo. Carrega para passar a 2D.';
}
function m3dTick(){
  const live=state?.match;
  if(M3D.match&&M3D.match!==live&&M3D.st!=='boot'){if(M3D.busy){try{M3D.eng?.stop();}catch{}}else m3dDrop();}
  if(!live||!document.querySelector('.lv2'))return;
  m3dBar();
  if(!m3dOn()||!m3dClubLive(live)){if(M3D.eng&&!M3D.busy)m3dDrop();return;}
  if(M3D.match!==live&&M3D.st!=='boot')m3dStart(live);
}
renderView=(prev=>function(){prev();try{m3dTick();}catch(e){console.error(e);}})(renderView);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-m3d]');if(!b)return;e.preventDefault();e.stopPropagation();
  const k=b.dataset.m3d;
  if(k==='skip'){try{M3D.eng?.stop();}catch{}}
  else if(k==='off'){p2Set().d3=false;try{M3D.eng?.stop();}catch{}}
  else if(k==='tog'){if(M3D.st==='fail'){M3D.st='off';M3D.match=null;}p2Set().d3=p2Set().d3===false;try{render();}catch{}}
},true);
window.addEventListener('keydown',e=>{
  if(!M3D.busy||!M3D.root?.classList.contains('on'))return;
  if(e.key===' '||e.key==='Escape'||e.key==='Enter'){e.preventDefault();e.stopPropagation();try{M3D.eng?.stop();}catch{}}
},true);
window.__m3d=M3D;
"""

CSS = r"""
/* ===== V6.73 · ecrã dos lances em 3D ===== */
#m3d{position:fixed;inset:0;z-index:9000;background:#000;color:#fff;font-family:"Archivo",system-ui,sans-serif;overflow:hidden;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .33s ease,visibility 0s linear .33s}
#m3d.on,#m3d.boot{opacity:1;visibility:visible;pointer-events:auto;transition:opacity .33s ease}
#m3d canvas{display:block;width:100vw;height:100vh}
#m3d .vig{position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 62%,rgba(0,0,0,.35) 100%)}
#m3d .bug{position:absolute;left:0;top:0;display:flex;align-items:stretch;height:44px;font-weight:800;letter-spacing:.02em;box-shadow:0 6px 18px rgba(0,0,0,.45)}
#m3d .bug .lg{display:grid;place-items:center;background:#b3121f;padding:0 22px 0 12px;color:#ffd56e;font-size:.85rem;letter-spacing:.14em;clip-path:polygon(0 0,100% 0,86% 100%,0 100%)}
#m3d .bug .clk{display:grid;place-items:center;padding:0 18px 0 10px;background:#0b0f18;font-size:1.25rem;font-variant-numeric:tabular-nums;margin-left:-10px;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%)}
#m3d .bug .t{display:flex;align-items:center;gap:8px;padding:0 16px;background:#f4f5f7;color:#111;font-size:1rem;margin-left:-8px;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%)}
#m3d .bug .t img{height:26px}#m3d .bug .t i{width:5px;align-self:stretch;margin:7px 0}
#m3d .bug .sc{display:grid;place-items:center;min-width:74px;background:#1c1840;color:#fff;font-size:1.25rem;margin-left:-8px;clip-path:polygon(10px 0,100% 0,calc(100% - 10px) 100%,0 100%)}
#m3d .rep{position:absolute;right:24px;top:64px;display:none;align-items:center;gap:10px;padding:8px 16px;border-radius:4px;background:rgba(11,15,24,.85);border-left:4px solid #ffd56e;font-weight:800;letter-spacing:.18em}
#m3d .rep.on{display:flex}#m3d .rep i{width:10px;height:10px;border-radius:50%;background:#ff3b30;animation:m3dbl 1s infinite}
@keyframes m3dbl{50%{opacity:.2}}
#m3d .nm{position:absolute;transform:translate(-50%,-100%);padding:3px 9px;border-radius:4px;background:rgba(18,22,30,.78);border:1px solid rgba(255,255,255,.18);font-size:.82rem;font-weight:600;white-space:nowrap;pointer-events:none;opacity:0;transition:opacity .15s}
#m3d .tick{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);display:flex;align-items:stretch;min-width:min(760px,70vw);box-shadow:0 8px 24px rgba(0,0,0,.5)}
#m3d .tick b{display:grid;place-items:center;background:#0b0f18;color:#ffd56e;padding:0 14px;font-size:.95rem}
#m3d .tick span{flex:1;background:#ffd56e;color:#111;font-weight:800;padding:10px 18px;font-size:1.02rem}
#m3d .tick.gl span{background:#fff;color:#b3121f;animation:m3dgp .6s ease-in-out 3}
@keyframes m3dgp{50%{background:#ffd56e}}
#m3d .goal{position:absolute;left:50%;top:28%;transform:translate(-50%,-50%) scale(.9);opacity:0;transition:all .35s;display:flex;align-items:stretch;box-shadow:0 10px 30px rgba(0,0,0,.6);pointer-events:none}
#m3d .goal.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
#m3d .goal .g{background:#ffd56e;color:#111;font-weight:900;font-size:2.4rem;letter-spacing:.08em;padding:8px 24px}
#m3d .goal .n{background:#0b0f18;padding:6px 18px;display:flex;flex-direction:column;justify-content:center}#m3d .goal .n b{font-size:1.1rem}#m3d .goal .n small{color:#c5ccd8}
#m3d .flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;transition:opacity .25s}
#m3d .flash.on{opacity:.8;transition:none}
#m3d .ctl,#m3d .help,#m3d .tag{display:none!important}
#m3d .load{position:absolute;inset:0;display:none;place-content:center;justify-items:center;gap:10px;background:#05070b;text-align:center}
#m3d .load b{color:#ffd56e;font-weight:800;letter-spacing:.2em;font-size:1.1rem}#m3d .load small{color:#8b93a1;font-size:.82rem;letter-spacing:.06em}
#m3d.boot .load{display:grid}
#m3d .m3d-bar{position:absolute;right:14px;top:10px;display:flex;gap:6px;padding:5px;border-radius:8px;background:rgba(11,15,24,.78)}
#m3d.boot .m3d-bar{display:none}
#m3d .m3d-bar button{font:inherit;font-weight:700;font-size:.82rem;padding:7px 12px;border-radius:6px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#e8ecf3;cursor:pointer}
#m3d .m3d-bar button:first-child{border-color:#ffd56e;color:#ffd56e}
#m3d .m3d-bar small{opacity:.65;font-weight:600;margin-left:4px}
.lv2 .lv2-tools .m3d-tog.on{border-color:#ffd56e;color:#ffd56e}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')
once("</style>\n</head>", CSS + "</style>\n</head>", 'CSS')

libs, mod, motor = montar()
i = s.rfind('</body>')
assert s.count('</body>') == 1 and i > s.rfind('</script>'), 'fim da página'
blocos = ('\n<script type="text/plain" id="m3d-libs">' + libs + '</script>'
          '\n<script type="text/plain" id="m3d-motor">' + motor + '</script>'
          '\n<script type="application/json" id="m3d-modelos">' + mod + '</script>\n')
s = s[:i] + blocos + s[i:]
open(OUT, 'w', encoding='utf-8').write(s)
