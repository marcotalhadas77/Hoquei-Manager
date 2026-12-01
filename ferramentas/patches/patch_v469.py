"""V4.69 · Pista 2D no jogo ao vivo (pedido do utilizador; plano guardado na memória «motor-2d-depois»).
- A pista mostra os lances do teu jogo ao vivo (como o CM4: só os lances; o resto continua relato e estatísticas):
  oportunidades (golo, defesa, remate ao lado) e livres diretos. Não decide nada: desenha o que o motor já decidiu
  (`live.events` + `e.via` do patch v457: quem recuperou, quem passou, quem fintou quem, quem rematou).
- Marcações da pista pela imagem do utilizador (40×20 m): linha de meio-campo, círculo central (3 m) com ponto, área
  retangular de 9 × 5,4 m à frente de cada baliza, ponto de penálti na frente da área (5,4 m) e ponto de livre direto (7,4 m),
  baliza desenhada como um círculo escuro na linha de golo (a 2,7 m do topo), cantos retos.
- Jogadores reais em pista (`activeFive`), número da camisola, cores das equipas (`teamColours`); a tua equipa ataca para a
  direita. Tipos de lance: contra-ataque (corte e saída rápida; no 1 contra 1 às vezes finta o guarda-redes), recuperação
  lá à frente, ataque organizado (circulação, passe, finta ao defesa, remate; 28% joga por trás da baliza: volta por trás e
  remate junto ao poste, ou passe de trás da baliza) e livre direto (do ponto dos 7,4 m: remate, ou 45% avança e tenta
  fintar o guarda-redes, que vai para o lado errado quando é golo). Variações ao acaso (lado, ângulo, passes de
  circulação), defesas a marcar e o defesa fintado fica para trás; guarda-redes acompanha a bola e atira-se nas defesas.
- Lugar: coluna da direita do ecrã ao vivo, por cima das estatísticas (o «Próxima ação» fica onde estava).
- Barra da pista: «Rever lance», velocidade 1×/2×/4× e «Desligar pista» (fica gravado em `state.p2d`). O desenho só corre
  enquanto o ecrã do jogo ao vivo está aberto."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.69 · Pista 2D (lances do jogo ao vivo) =====
const P2={box:null,cv:null,cap:null,raf:0,last:0,lance:null,lastLance:null,queue:[],match:null,seen:0,idle:null};
const P2_GL=2.7,P2_AREA_D=5.4,P2_AREA_W=9,P2_PEN=5.4,P2_FREE=7.4;
function p2Set(){return state.p2d??={off:false,speed:1};}
const p2rnd=(a,b)=>a+Math.random()*(b-a),p2pick=a=>a[Math.floor(Math.random()*a.length)],p2ease=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
function p2Box(){
  if(P2.box)return P2.box;
  const b=document.createElement('section');b.className='fx-month p2d';
  b.innerHTML='<header><span>Pista</span><div class="p2d-bar"><button type="button" data-p2="replay">Rever lance</button><button type="button" data-p2="speed">Velocidade 1×</button><button type="button" data-p2="off">Desligar pista</button></div></header>'+
    '<canvas width="800" height="400"></canvas><p class="p2d-cap"></p>';
  b.addEventListener('click',e=>{const t=e.target.closest('[data-p2]');if(!t)return;e.preventDefault();e.stopPropagation();const s=p2Set();
    if(t.dataset.p2==='replay'&&P2.lastLance){P2.lance=p2Clone(P2.lastLance);p2Start(P2.lance);}
    if(t.dataset.p2==='speed'){s.speed=s.speed===1?2:s.speed===2?4:1;}
    if(t.dataset.p2==='off'){s.off=!s.off;}
    p2Bar();});
  P2.box=b;P2.cv=b.querySelector('canvas');P2.cap=b.querySelector('.p2d-cap');return b;
}
function p2Bar(){const s=p2Set(),b=P2.box;if(!b)return;
  b.querySelector('[data-p2="speed"]').textContent='Velocidade '+s.speed+'×';
  b.querySelector('[data-p2="off"]').textContent=s.off?'Ligar pista':'Desligar pista';
  b.querySelector('[data-p2="replay"]').style.display=s.off?'none':'';b.querySelector('[data-p2="speed"]').style.display=s.off?'none':'';
  P2.cv.style.display=s.off?'none':'';P2.cap.style.display=s.off?'none':'';b.classList.toggle('p2d-off',s.off);}
// ---------- equipas em pista ----------
function p2Five(live,team){
  const ids=activeFive(live,team),ps=ids.map(id=>state.players[id]).filter(Boolean);
  const gk=ps.find(p=>p.role==='GR'),out=ps.filter(p=>p!==gk);
  const ord=out.sort((a,b)=>(a.role==='Avancado')-(b.role==='Avancado'));
  return {gk,d:ord.slice(0,2),a:ord.slice(2,4),all:[gk,...ord].filter(Boolean)};
}
const p2Num=p=>p?.shirt??'';
function p2Teams(live){
  const own=state.team,rival=live.home===own?live.away:live.home;
  const [ch,ca]=teamColours(live.home,live.away),colOwn=live.home===own?ch:ca,colRiv=live.home===own?ca:ch;
  return {own,rival,colOwn,colRiv};
}
// posições de partida (x no sentido do ataque: a baliza atacada está em 40-P2_GL)
function p2Base(att,def,shape){
  const A=[],D=[];const up=shape==='attack'?6:0;
  if(att.gk)A.push({p:att.gk,x:3.4,y:10});
  att.d.forEach((p,i)=>A.push({p,x:16+up,y:i?13.5:6.5}));
  att.a.forEach((p,i)=>A.push({p,x:25+up,y:i?14.5:5.5}));
  if(def.gk)D.push({p:def.gk,x:40-3.3,y:10});
  def.d.forEach((p,i)=>D.push({p,x:31.5,y:i?12.5:7.5}));
  def.a.forEach((p,i)=>D.push({p,x:24+up*.5,y:i?13:7}));
  return {A,D};
}
// ---------- montar um lance a partir do acontecimento ----------
function p2Build(live,e){
  const T=p2Teams(live),attTeam=e.team,ownAtt=attTeam===T.own;
  const att=p2Five(live,attTeam),def=p2Five(live,ownAtt?T.rival:T.own);
  if(!att.all.length||!def.all.length)return null;
  const outc=e.type==='goal'?'golo':e.type==='chance'?'defesa':e.type==='miss'?'fora':e.type==='direct'?(e.scored?'golo':'defesa'):null;
  if(!outc)return null;
  const v=e.via??{},by=n=>n?att.all.find(p=>p?.name===n)??def.all.find(p=>p?.name===n)??null:null;
  const fieldAtt=[...att.d,...att.a].filter(Boolean);
  const shooter=by(e.name)??by(v.s)??fieldAtt.at(-1);
  let kind,acts=[],text,text0='';
  const L={dir:ownAtt?1:-1,col:{att:ownAtt?T.colOwn:T.colRiv,def:ownAtt?T.colRiv:T.colOwn},outc,minute:e.minute};
  const st=p2Base(att,def,e.type==='direct'?'free':'attack');
  const posOf=(list,p)=>list.find(q=>q.p===p);
  if(e.type==='direct'){
    kind='Livre direto';
    st.A.forEach(q=>{if(q.p!==att.gk){q.x=p2rnd(19,22);}});st.D.forEach(q=>{if(q.p!==def.gk)q.x=p2rnd(18,21);});
    const s=posOf(st.A,shooter)??st.A.at(-1);s.x=40-P2_GL-P2_FREE;s.y=10;
    if(Math.random()<.45){
      const side=p2pick([8.2,11.8]);
      acts.push({k:'move',m:[[s.p,40-P2_GL-2.6,10]],d:1,o:s.p});
      acts.push({k:'move',m:[[s.p,40-P2_GL-1.1,side]],d:.45,o:s.p,fake:20-side});
      acts.push({k:'shot',f:s.p,d:.25,near:true});
      text=reportName(shooter?.name??'')+' avança no livre direto e tenta fintar o guarda-redes';
    }else{
      acts.push({k:'move',m:[[s.p,40-P2_GL-p2rnd(3.2,4.4),p2rnd(9.2,10.8)]],d:1.1,o:s.p});
      acts.push({k:'shot',f:s.p,d:.35});
      text=reportName(shooter?.name??'')+' bate o livre direto';
    }
  }else if(v.c&&v.r){
    kind='Contra-ataque';
    st.A.forEach(q=>{if(q.p!==att.gk){q.x-=8;}});st.D.forEach(q=>{if(q.p!==def.gk){q.x-=9;}});
    const rec=by(v.r),rc=by(v.rc)??shooter;
    const pr=posOf(st.A,rec)??st.A[1],prc=posOf(st.A,rc)??st.A.at(-1);
    acts.push({k:'move',m:[[pr.p,pr.x+2,pr.y]],d:.6,o:pr.p,cut:true});
    if(rc&&rc!==rec)acts.push({k:'pass',f:pr.p,to:prc.p,d:.7,m:[[prc.p,prc.x+6,prc.y]]});
    acts.push({k:'move',m:[[prc.p,40-P2_GL-p2rnd(6,7.5),p2rnd(8,12)],...fieldAtt.filter(p=>p!==prc.p).slice(0,1).map(p=>[p,40-P2_GL-p2rnd(7,9),p2rnd(11,14)])],d:1.3,o:prc.p,beat:v.m?by(v.m):null});
    if(shooter&&shooter!==prc.p){acts.push({k:'pass',f:prc.p,to:shooter,d:.45,m:[[shooter,40-P2_GL-p2rnd(4,5.5),p2rnd(11,13)]]});acts.push({k:'shot',f:shooter,d:.4});}
    else if(Math.random()<.35){const side=p2pick([8.2,11.8]);acts.push({k:'move',m:[[prc.p,40-P2_GL-1.2,side]],d:.5,o:prc.p,fake:20-side});acts.push({k:'shot',f:prc.p,d:.25,near:true});text0=' e tenta fintar o guarda-redes';}
    else acts.push({k:'shot',f:prc.p,d:.4});
    text=reportName(rec?.name??'')+' recupera'+(rc&&rc!==rec?' e lança '+reportName(rc.name):'')+text0;
  }else if(v.c){
    kind='Recuperação lá à frente';
    const rc=by(v.rc)??shooter,prc=posOf(st.A,rc)??st.A.at(-1);
    acts.push({k:'move',m:[[prc.p,prc.x+3,prc.y]],d:.6,o:prc.p,cut:true});
    acts.push({k:'move',m:[[prc.p,40-P2_GL-p2rnd(5,6.5),p2rnd(8.5,11.5)]],d:1,o:prc.p,beat:v.m?by(v.m):null});
    if(shooter&&shooter!==prc.p)acts.push({k:'pass',f:prc.p,to:shooter,d:.45,m:[[shooter,40-P2_GL-p2rnd(5,6.5),p2rnd(10,13)]]});
    acts.push({k:'shot',f:shooter??prc.p,d:.4});
    text=reportName(rc?.name??'')+' ganha a bola lá à frente';
  }else{
    kind='Ataque organizado';
    const rc=by(v.rc)??shooter,pas=by(v.p)??(v.rc?null:by(e.assist));
    const prc=posOf(st.A,rc)??st.A.at(-1);
    const circ=fieldAtt.filter(p=>p!==rc&&p!==pas);let hold=circ[0]??pas??rc;
    acts.push({k:'move',m:st.A.filter(q=>q.p!==att.gk).map(q=>[q.p,q.x+p2rnd(1,3),q.y+p2rnd(-1.5,1.5)]),d:1,o:hold});
    for(let i=0,n=Math.floor(p2rnd(0,3));i<n&&circ.length>1;i++){const to=p2pick(circ.filter(p=>p!==hold));if(!to)break;acts.push({k:'pass',f:hold,to,d:.55});hold=to;}
    if(pas&&pas!==hold){acts.push({k:'pass',f:hold,to:pas,d:.55});hold=pas;}
    if(rc&&rc!==hold){acts.push({k:'pass',f:hold,to:rc,d:.55,m:[[rc,prc.x+p2rnd(2,4),prc.y+(prc.y<10?1.5:-1.5)]]});hold=rc;}
    if(Math.random()<.28){
      const top=Math.random()<.5,y1=top?6.6:13.4,y2=top?13.2:6.8;
      acts.push({k:'move',m:[[hold,40-P2_GL-.6,y1]],d:.8,o:hold,beat:v.m?by(v.m):null});
      acts.push({k:'move',m:[[hold,40-.9,10]],d:.55,o:hold});
      if(shooter&&shooter!==hold){acts.push({k:'pass',f:hold,to:shooter,d:.4,m:[[shooter,40-P2_GL-p2rnd(3,4.5),p2rnd(9,11)]]});hold=shooter;acts.push({k:'shot',f:hold,d:.3});text0=', passe de trás da baliza';}
      else{acts.push({k:'move',m:[[hold,40-P2_GL-.2,y2]],d:.4,o:hold});acts.push({k:'shot',f:hold,d:.2,near:true});text0=', dá a volta por trás da baliza e remata junto ao poste';}
    }else{
      acts.push({k:'move',m:[[hold,40-P2_GL-p2rnd(5.5,7.5),p2rnd(8.5,11.5)]],d:.9,o:hold,beat:v.m?by(v.m):null});
      if(shooter&&shooter!==hold){acts.push({k:'pass',f:hold,to:shooter,d:.45,m:[[shooter,40-P2_GL-p2rnd(5,8),p2rnd(7,13)]]});hold=shooter;}
      acts.push({k:'shot',f:hold,d:.4});
    }
    text=(pas?reportName(pas.name)+' passa para '+reportName(rc?.name??''):reportName(rc?.name??'')+' conduz')+(v.m?', finta '+reportName(v.m):'')+text0;
  }
  L.kind=kind;L.acts=acts;L.text=text;L.st=st;L.shooter=shooter;
  L.end=outc==='golo'?'Golo de '+reportName(e.name??shooter?.name??'')+'!':outc==='defesa'?'Defesa do guarda-redes.':'Remate ao lado.';
  return L;
}
function p2Clone(L){return {...L,acts:L.acts.map(a=>({...a,m:a.m?.map(x=>[...x])})),st:{A:L.st.A.map(q=>({...q})),D:L.st.D.map(q=>({...q}))}};}
// ---------- animação ----------
function p2Start(L){
  L.A=L.st.A.map(q=>({...q}));L.D=L.st.D.map(q=>({...q}));L.i=0;L.t=0;L.done=false;L.beat=null;
  L.gk=L.D.find(q=>q.p?.role==='GR')??null;L.owner=L.acts[0]?.o??L.A[1]?.p;
  const o=L.A.find(q=>q.p===L.owner)??L.A[0];L.ball={x:o.x+.5,y:o.y};
  const mk=L.D.filter(q=>q!==L.gk),fa=L.A.filter(q=>q.p?.role!=='GR');mk.forEach((q,i)=>q.mark=fa[(i+2)%fa.length]);
  P2.cap.innerHTML='<b>'+formatClock(Math.round((L.minute??0)*60))+' · '+esc(L.kind)+'</b> · '+L.text;
  p2Prep(L);
}
function p2Prep(L){const A=L.acts[L.i];if(!A)return;
  A.s=L.A.map(q=>({x:q.x,y:q.y}));A.e=L.A.map(q=>({x:q.x,y:q.y}));
  for(const [p,x,y] of A.m??[]){const k=L.A.findIndex(q=>q.p===p);if(k>=0)A.e[k]={x,y};}
  A.b0={x:L.ball.x,y:L.ball.y};
  if(A.k==='shot'){const gy=L.gk?.y??10;A.tg=L.outc==='defesa'?{x:40-P2_GL-1.1,y:gy}:L.outc==='fora'?{x:40-P2_GL+.4,y:p2pick([7.3,12.7])}:{x:40-P2_GL+.2,y:p2pick([9.1,9.5,10.5,10.9])};A.sy=L.outc==='defesa'?A.tg.y:p2pick([8.4,11.6]);}
  if(A.beat)L.beat=A.beat;
  if(A.k==='shot'&&A.near&&L.outc==='golo'&&L.gk){A.tg={x:40-P2_GL+.2,y:L.gk.y<10?10.7:9.3};A.sy=L.gk.y;}
}
function p2Step(L,dt){
  if(!L||L.done)return;const A=L.acts[L.i];L.t+=dt*p2Set().speed;const p=Math.min(1,L.t/A.d),q=p2ease(p);
  L.A.forEach((r,i)=>{r.x=A.s[i].x+(A.e[i].x-A.s[i].x)*q;r.y=A.s[i].y+(A.e[i].y-A.s[i].y)*q;});
  const at=pl=>L.A.find(r=>r.p===pl);
  if(A.k==='move'){L.owner=A.o;const o=at(A.o);if(o){L.ball.x=o.x+.55;L.ball.y=o.y+.2;}}
  if(A.k==='pass'){const t=at(A.to);if(t){L.ball.x=A.b0.x+(t.x-A.b0.x)*p;L.ball.y=A.b0.y+(t.y-A.b0.y)*p;}if(p>=1)L.owner=A.to;}
  if(A.k==='shot'){L.ball.x=A.b0.x+(A.tg.x-A.b0.x)*p;L.ball.y=A.b0.y+(A.tg.y-A.b0.y)*p;if(L.gk)L.gk.y+=((L.outc==='golo'?A.sy:A.tg.y)-L.gk.y)*.2;}
  L.D.forEach(d=>{if(d===L.gk||!d.mark)return;const k=d.p===L.beat?.012:.06;const tx=d.mark.x+1.6,ty=d.mark.y+(10-d.mark.y)*.18;d.x+=(tx-d.x)*k;d.y+=(ty-d.y)*k;});
  if(L.gk&&A.fake!=null)L.gk.y+=(Math.max(8.4,Math.min(11.6,A.fake))-L.gk.y)*.2;
  else if(L.gk&&A.k!=='shot')L.gk.y+=(Math.max(8.6,Math.min(11.4,L.ball.y))-L.gk.y)*.12;
  if(p>=1){L.i++;L.t=0;if(L.i>=L.acts.length){L.done=true;L.doneAt=performance.now();
      if(L.outc==='defesa'){L.ball.x=40-P2_GL-p2rnd(2.5,4);L.ball.y=(L.gk?.y??10)+p2rnd(-2.5,2.5);}
      P2.cap.innerHTML+=' · <b class="p2d-res p2d-'+L.outc+'">'+L.end+'</b>';}else p2Prep(L);}
}
function p2Draw(){
  const cv=P2.cv,c=cv?.getContext('2d');if(!c)return;const W=cv.width,H=cv.height,S=W/40;
  const L=P2.lance,dir=L?.dir??1,X=x=>(dir>0?x:40-x)*S,Y=y=>y*S;
  c.clearRect(0,0,W,H);c.fillStyle='#dcdcd8';c.fillRect(0,0,W,H);
  c.strokeStyle='#1e1e1e';c.lineWidth=2.5;c.strokeRect(1.5,1.5,W-3,H-3);c.lineWidth=2;
  c.beginPath();c.moveTo(W/2,0);c.lineTo(W/2,H);c.stroke();c.beginPath();c.arc(W/2,H/2,3*S,0,7);c.stroke();
  c.fillStyle='#1e1e1e';c.beginPath();c.arc(W/2,H/2,4,0,7);c.fill();
  for(const side of [0,1]){const gx=side?W-P2_GL*S:P2_GL*S,s=side?-1:1;
    c.strokeRect(side?gx-P2_AREA_D*S:gx,(10-P2_AREA_W/2)*S,P2_AREA_D*S,P2_AREA_W*S);
    c.beginPath();c.arc(gx+s*P2_PEN*S,H/2,4,0,7);c.fill();c.beginPath();c.arc(gx+s*P2_FREE*S,H/2,4,0,7);c.fill();
    c.beginPath();c.arc(gx,H/2,1.3*S,0,7);c.fill();}
  const live=state?.match;let A,D,cA,cD;
  if(L){A=L.A;D=L.D;cA=L.col.att;cD=L.col.def;}
  else if(live){const T=p2Teams(live),own=p2Five(live,T.own),riv=p2Five(live,T.rival),b=p2Base(own,riv,'start');
    b.D.forEach(q=>{if(q.p?.role!=='GR')q.x=40-q.x+ (q.x>28?-2:2);});A=b.A;D=b.D.map(q=>q.p?.role==='GR'?q:{...q,x:Math.max(21,q.x)});cA=T.colOwn;cD=T.colRiv;}
  const dot=(q,col)=>{if(!q?.p)return;c.fillStyle=col;c.beginPath();c.arc(X(q.x),Y(q.y),13,0,7);c.fill();c.lineWidth=2;c.strokeStyle='#111';c.stroke();
    c.fillStyle=p2Ink(col);c.font='700 12px Archivo, sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(String(p2Num(q.p)),X(q.x),Y(q.y)+.5);};
  (D??[]).forEach(q=>dot(q,cD));(A??[]).forEach(q=>dot(q,cA));
  const b=L?.ball??{x:20,y:10};c.fillStyle='#f28c1b';c.beginPath();c.arc(X(b.x),Y(b.y),6,0,7);c.fill();c.lineWidth=1.5;c.strokeStyle='#5a2d00';c.stroke();
}
function p2Ink(col){try{const m=/^#?([0-9a-f]{6})$/i.exec(String(col).trim());if(!m)return '#fff';const n=parseInt(m[1],16),r=n>>16,g=n>>8&255,b=n&255;return (r*299+g*587+b*114)/1000>150?'#111':'#fff';}catch{return '#fff';}}
function p2Loop(ts){
  P2.raf=0;if(!P2.box||!document.body.contains(P2.box))return;
  const dt=P2.last?Math.min(.05,(ts-P2.last)/1000):0;P2.last=ts;
  if(!p2Set().off){
    if(P2.lance?.done&&P2.queue.length&&performance.now()-P2.lance.doneAt>900){P2.lance=P2.queue.shift();p2Start(P2.lance);}
    p2Step(P2.lance,dt);p2Draw();
  }
  P2.raf=requestAnimationFrame(p2Loop);
}
// novos lances do jogo
function p2Collect(){
  const live=state?.match;if(!live?.events)return;
  if(P2.match!==live){P2.match=live;P2.seen=live.events.length;P2.lance=null;P2.lastLance=null;P2.queue=[];return;}
  const fresh=live.events.slice(P2.seen);P2.seen=live.events.length;
  const ls=fresh.filter(e=>['goal','chance','miss','direct'].includes(e.type)&&!(e.type==='goal'&&e.direct)).map(e=>{try{return p2Build(live,e);}catch(err){console.error(err);return null;}}).filter(Boolean);
  if(!ls.length)return;
  const keep=ls.slice(-2);P2.lastLance=p2Clone(keep.at(-1));
  if(!P2.lance||P2.lance.done&&!P2.queue.length){P2.lance=keep.shift();P2.queue.push(...keep);if(P2.box)p2Start(P2.lance);}else P2.queue.push(...keep);
}
// a pista fica na coluna da direita do ecrã ao vivo, por cima das estatísticas (o «Próxima ação» não sai do lugar)
renderView=(prev=>function(){
  prev();
  try{
    const side=state?.match&&!state.match.so&&!state.match.et?document.querySelector('.match-screen .live-score-side'):null;
    if(!side)return;
    const box=p2Box();p2Collect();side.prepend(box);p2Bar();
    if(P2.lance&&!P2.lance.A)p2Start(P2.lance);
    if(!P2.raf){P2.last=0;P2.raf=requestAnimationFrame(p2Loop);}
  }catch(e){console.error(e);}
})(renderView);
"""
CSS = r"""
/* ===== V4.69 · Pista 2D ===== */
.p2d{margin:0 0 14px;padding:14px 16px;border-radius:14px;background:var(--card,#171b24);border:1px solid var(--line,#2a2f3a)}
.p2d>header{display:flex;align-items:center;justify-content:space-between;gap:10px}
.p2d .p2d-bar{display:flex;gap:6px;flex-wrap:wrap}
.p2d .p2d-bar button{padding:4px 10px;font-size:.78rem}
.p2d canvas{display:block;width:100%;max-width:600px;margin:6px auto 0;border-radius:8px;aspect-ratio:2/1}
.p2d .p2d-cap{margin:8px 0 0;font-size:.86rem;color:var(--muted,#b9b9b9);text-align:center;min-height:1.3em}
.p2d .p2d-cap b{color:var(--text,#fff)}
.p2d .p2d-res.p2d-golo{color:#ffd56e}
.p2d.p2d-off{padding-bottom:10px}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
