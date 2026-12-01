"""V4.70 · Página do jogo refeita (pedido do utilizador; ideia do ecrã de jogo do CM4: pista ao centro, relógio a andar).
- Fica só a parte de cima (equipas, resultado, tempo, linha do jogo); sem o comentador nem a «Última ação» no cabeçalho
  (o relato passa para o painel por baixo da pista).
- O tempo anda sozinho (`LV`, `lvTick`): Pausa/Continuar, velocidade 1×/2×/4×/Rápido (1,5 s / 0,75 s / 0,35 s / 0,06 s por
  minuto de jogo; em «Rápido» a pista não desenha os lances). À velocidade normal o relógio espera que a pista acabe de
  mostrar o lance. Pára sozinho enquanto escolhes uma substituição (lista aberta) e quando vais à Tática.
- Decide tudo sozinho (escolha do utilizador): oportunidades (`resolveChance(-1)`), livres diretos (melhor marcador),
  palestra ao intervalo («Acalmar e manter o plano»), prolongamento e penáltis (marcador automático).
- Ecrã: barra de controlo (Pausa, velocidade, Rever lance, Lance seguinte, Tática, Desconto de tempo) · ficha da equipa da casa à
  esquerda · pista grande ao centro com relato e estatísticas por baixo · ficha do visitante à direita.
- Pista mais bonita: piso azul com linhas brancas, tabelas escuras com cantos arredondados, balizas com rede vista de
  cima, jogadores com contorno e número, portador com anel dourado e nome, rasto da bola, «GOLO!» no fim do lance;
  a equipa da casa ataca para a direita (como no cabeçalho)."""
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
// ===== V4.70 · Página do jogo refeita: relógio a andar, pista ao centro, fichas dos lados =====
const LV={paused:false,timer:0};
const LV_DELAY={1:1500,2:750,4:350,8:60};
function lvSpeed(){const s=p2Set().speed;return LV_DELAY[s]?s:1;}
function lvOn(){const m=state?.match;return Boolean(m&&(document.querySelector('.lv2')||(m.so||m.et)&&document.querySelector('.match-screen')));}
function lvSchedule(ms){clearTimeout(LV.timer);LV.timer=0;if(LV.paused||!lvOn())return;LV.timer=setTimeout(lvTick,ms??LV_DELAY[lvSpeed()]);}
function lvTalkIndex(){const i=teamTalks.findIndex(t=>/calm/i.test(t.label));return i<0?0:i;}
function lvTick(){
  LV.timer=0;const live=state?.match;if(!live||LV.paused||!lvOn())return;
  const ae=document.activeElement;if(ae&&ae.tagName==='SELECT'&&ae.closest('.lv2'))return lvSchedule(400);
  const fast=lvSpeed()===8;
  if(fast){P2.lance=null;P2.queue=[];}
  else if(!p2Set().off&&((P2.lance&&!P2.lance.done)||P2.queue.length))return lvSchedule(150);
  try{lvStep(live);}catch(e){console.error(e);LV.paused=true;render();}
}
function lvStep(live){
  if(live.so){const so=live.so;if(so.done)return finishLive();if(so.pending)return resolveChance(-1);
    const {team}=soTurn(live);if(team===state.team){const a=soAllowed(live,team).find(x=>x.ok);if(a)return soPick(a.p.id);}
    soPrepare(live);return render();}
  if(live.et){if(live.et.pending)return resolveChance(-1);return etNext();}
  if(live.pendingDirect){const b=bestTaker(activeFive(live,state.team).map(id=>state.players[id]).filter(Boolean));return chooseDirect(b.id);}
  if(live.pendingChance)return resolveChance(-1);
  if(atHalfTime(live)&&live.halfTimeTalk==null)return giveTeamTalk(lvTalkIndex());
  if(live.minute>=matchLength&&!live.actionQueue?.length)return endOfRegulation(live);
  advanceLive(1);
}
function lvFeed(live){
  const list=live.events.map((e,i)=>({e,i})).filter(x=>x.e.type!=='phase').slice(-9).reverse();
  if(!list.length)return '<p class="lv2-empty">O jogo vai começar.</p>';
  return '<ol class="lv2-feed">'+list.map(({e,i})=>{let t='';try{t=playByPlay(e,i);}catch{}
    if(!t)return '';const big=e.type==='goal';
    return '<li class="'+(big?'goal':'')+'"><b>'+formatClock(Math.round((e.minute??0)*60))+'</b>'+crestBadge(e.team,20)+'<span>'+t+'</span></li>';}).join('')+'</ol>';
}
function lv2View(live){
  const sh=teamSheets(live),parts=sh.split('<section class="panel sheet">').slice(1).map((x,i,a)=>'<section class="panel sheet">'+(i===a.length-1?x.replace(/<\/div>\s*$/,''):x));
  const s=lvSpeed(),half=atHalfTime(live),status=LV.paused?'Em pausa':half?'Intervalo':live.minute>=matchLength?'Fim do tempo':'A jogar';
  const sp=[[1,'1×'],[2,'2×'],[4,'4×'],[8,'Rápido']].map(([v,l])=>'<button type="button" data-lv="sp" data-v="'+v+'"'+(s===v?' class="on" aria-pressed="true"':'')+'>'+l+'</button>').join('');
  const bar='<div class="lv2-bar"><button type="button" class="primary lv2-play" data-lv="pause">'+(LV.paused?'▶ Continuar':'❚❚ Pausa')+'</button>'+
    '<span class="lv2-status'+(LV.paused?' paused':'')+'">'+status+'</span><div class="lv2-speed"><small>Velocidade</small>'+sp+'</div>'+
    '<div class="lv2-tools"><button type="button" data-lv="replay">Rever lance</button><button type="button" data-act="live-action">Lance seguinte</button><button type="button" data-act="match-panel" data-view="tactics" data-lv="tactics">Tática</button><button type="button" data-act="live-timeout">Desconto de tempo</button></div></div>';
  return '<div class="match-screen lv2">'+matchBug(live,false)+bar+
    '<div class="lv2-grid"><aside class="lv2-side">'+(parts[0]??'')+'</aside>'+
    '<main class="lv2-centre"><div id="lv2Pista"></div><div class="lv2-low"><section class="panel lv2-panel"><h2 class="col-title">Relato</h2>'+lvFeed(live)+'</section>'+
    '<section class="panel lv2-panel lv2-stats">'+matchCentre(live)+'</section></div></main>'+
    '<aside class="lv2-side">'+(parts[1]??'')+'</aside></div>'+suspensionPanel(live)+'</div>';
}
liveView=(prev=>function(){
  const live=state?.match;
  if(!live||live.so||live.et||activeMatchPanel==='tactics'||activeMatchPanel==='feed')return prev();
  if(activePanelMatch!==live){activePanelMatch=live;activeMatchPanel='main';}
  try{return lv2View(live);}catch(e){console.error(e);return prev();}
})(liveView);
// controlo do relógio
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-lv]');if(!b||!state?.match)return;
  const k=b.dataset.lv;
  if(k==='tactics'){LV.paused=true;return;}
  e.preventDefault();e.stopImmediatePropagation();
  if(k==='pause'){LV.paused=!LV.paused;render();if(!LV.paused)lvSchedule(200);}
  if(k==='sp'){p2Set().speed=Number(b.dataset.v)||1;render();lvSchedule(200);}
  if(k==='replay'&&P2.lastLance&&P2.box){P2.lance=p2Clone(P2.lastLance);p2Start(P2.lance);}
},true);
// a pista vai para o centro; depois de cada ecrã o relógio continua
renderView=(prev=>function(){
  prev();
  try{
    const slot=document.getElementById('lv2Pista');
    if(slot){const box=p2Box();p2Collect();if(lvSpeed()===8){P2.lance=null;P2.queue=[];}slot.replaceWith(box);p2Bar();
      if(P2.cv&&P2.cv.width!==1000){P2.cv.width=1000;P2.cv.height=500;}
      if(P2.lance&&!P2.lance.A)p2Start(P2.lance);if(!P2.raf){P2.last=0;P2.raf=requestAnimationFrame(p2Loop);}}
    if(lvOn()){if(!LV.paused&&!LV.timer)lvSchedule();}else{clearTimeout(LV.timer);LV.timer=0;}
  }catch(e){console.error(e);}
})(renderView);
// novo jogo começa a andar
{const _b=p2Collect;p2Collect=function(){const m=P2.match;_b();if(state?.match&&m!==state.match){LV.paused=false;}};}
// a equipa da casa ataca para a direita (como no cabeçalho)
p2Build=(prev=>function(live,e){const L=prev(live,e);if(L)L.dir=e.team===live.home?1:-1;return L;})(p2Build);
// a animação não encrava se a janela ficar em segundo plano (passos maiores e limite de 12 s por lance)
p2Loop=function(ts){
  P2.raf=0;if(!P2.box||!document.body.contains(P2.box))return;
  const dt=P2.last?Math.min(.25,(ts-P2.last)/1000):0;P2.last=ts;
  if(!p2Set().off){
    if(P2.lance?.done&&P2.queue.length&&performance.now()-P2.lance.doneAt>900){P2.lance=P2.queue.shift();p2Start(P2.lance);}
    const L=P2.lance;if(L&&!L.done){L.age=(L.age??0)+dt;if(L.age>12){L.done=true;L.doneAt=performance.now();}}
    p2Step(P2.lance,dt);p2Draw();
  }
  P2.raf=requestAnimationFrame(p2Loop);
};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&P2.lance&&!P2.lance.done){P2.lance.done=true;P2.lance.doneAt=0;P2.queue=[];}});
// ---------- pista mais bonita ----------
function p2RR(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
p2Draw=function(){
  const cv=P2.cv,c=cv?.getContext('2d');if(!c)return;const W=cv.width,H=cv.height,S=W/40;
  const L=P2.lance,dir=L?.dir??1,X=x=>(dir>0?x:40-x)*S,Y=y=>y*S,WL='rgba(255,255,255,.88)';
  c.clearRect(0,0,W,H);
  c.fillStyle='#0d1320';p2RR(c,0,0,W,H,S*1.2);c.fill();
  c.fillStyle='#2160b4';p2RR(c,6,6,W-12,H-12,S*1);c.fill();
  c.fillStyle='rgba(255,255,255,.05)';for(let i=0;i<20;i+=2)c.fillRect(6,6+i*S,W-12,S);
  c.strokeStyle=WL;c.lineWidth=3;
  c.beginPath();c.moveTo(W/2,6);c.lineTo(W/2,H-6);c.stroke();c.beginPath();c.arc(W/2,H/2,3*S,0,7);c.stroke();
  c.fillStyle=WL;c.beginPath();c.arc(W/2,H/2,5,0,7);c.fill();
  for(const side of [0,1]){const gx=side?W-P2_GL*S:P2_GL*S,s=side?-1:1;
    c.strokeStyle=WL;c.lineWidth=3;c.strokeRect(side?gx-P2_AREA_D*S:gx,(10-P2_AREA_W/2)*S,P2_AREA_D*S,P2_AREA_W*S);
    c.beginPath();c.moveTo(gx,(10-P2_AREA_W/2)*S);c.lineTo(gx,(10+P2_AREA_W/2)*S);c.lineWidth=2;c.stroke();
    c.fillStyle=WL;c.beginPath();c.arc(gx+s*P2_PEN*S,H/2,5,0,7);c.fill();c.beginPath();c.arc(gx+s*P2_FREE*S,H/2,5,0,7);c.fill();
    // baliza vista de cima: rede atrás da linha
    const gw=1.7*S,gd=.95*S,bx=side?gx:gx-gd;
    c.fillStyle='rgba(235,240,248,.35)';c.fillRect(bx,H/2-gw/2,gd,gw);
    c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=1;for(let k=1;k<5;k++){c.beginPath();c.moveTo(bx,H/2-gw/2+k*gw/5);c.lineTo(bx+gd,H/2-gw/2+k*gw/5);c.stroke();}
    c.strokeStyle='#e8433a';c.lineWidth=4;c.beginPath();c.moveTo(gx,H/2-gw/2);c.lineTo(side?gx+gd:gx-gd,H/2-gw/2);c.lineTo(side?gx+gd:gx-gd,H/2+gw/2);c.lineTo(gx,H/2+gw/2);c.stroke();}
  const live=state?.match;let A,D,cA,cD;
  if(L&&L.A){A=L.A;D=L.D;cA=L.col.att;cD=L.col.def;}
  else if(live){const [ch,ca]=teamColours(live.home,live.away),hm=p2Five(live,live.home),aw=p2Five(live,live.away),b=p2Base(hm,aw,'start');
    A=b.A;D=b.D.map(q=>q.p?.role==='GR'?q:{...q,x:q.x>28?q.x-4:q.x+3});cA=ch;cD=ca;}
  // rasto da bola
  if(L?.trail?.length>1){c.lineCap='round';for(let i=1;i<L.trail.length;i++){const a=L.trail[i-1],b=L.trail[i];c.strokeStyle='rgba(255,213,110,'+(i/L.trail.length*.6)+')';c.lineWidth=4*(i/L.trail.length)+1;c.beginPath();c.moveTo(X(a.x),Y(a.y));c.lineTo(X(b.x),Y(b.y));c.stroke();}}
  const owner=L&&!L.done?L.owner:null;
  const dot=(q,col)=>{if(!q?.p)return;const x=X(q.x),y=Y(q.y),r=S*.62;
    if(q.p===owner){c.strokeStyle='#ffd56e';c.lineWidth=4;c.beginPath();c.arc(x,y,r+6,0,7);c.stroke();}
    c.fillStyle='rgba(0,0,0,.28)';c.beginPath();c.ellipse(x+2,y+4,r,r*.85,0,0,7);c.fill();
    c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.lineWidth=2.5;c.strokeStyle='#fff';c.stroke();
    c.fillStyle=p2Ink(col);c.font='800 '+Math.round(r*1.05)+'px Archivo, sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(String(p2Num(q.p)),x,y+1);
    if(q.p===owner){const n=String(q.p.name??'').split(' ').slice(-1)[0];c.font='700 15px Archivo, sans-serif';c.lineWidth=4;c.strokeStyle='rgba(8,12,22,.85)';c.strokeText(n,x,y-r-16);c.fillStyle='#fff';c.fillText(n,x,y-r-16);}};
  (D??[]).forEach(q=>dot(q,cD));(A??[]).forEach(q=>dot(q,cA));
  const b=L?.ball??{x:20,y:10};c.fillStyle='#ff7a1a';c.beginPath();c.arc(X(b.x),Y(b.y),8,0,7);c.fill();c.lineWidth=2;c.strokeStyle='#3b1600';c.stroke();
  if(L&&!L.done){(L.trail??=[]).push({x:b.x,y:b.y});if(L.trail.length>14)L.trail.shift();}
  if(L?.done&&L.outc==='golo'&&performance.now()-(L.doneAt??0)<1800){
    c.font='900 92px Archivo, sans-serif';c.textAlign='center';c.textBaseline='middle';c.lineWidth=10;c.strokeStyle='rgba(8,12,22,.85)';c.strokeText('GOLO!',W/2,H/2);c.fillStyle='#ffd56e';c.fillText('GOLO!',W/2,H/2);}
};
"""
CSS = r"""
/* ===== V4.70 · Página do jogo refeita ===== */
.lv2 .bug-commentator,.lv2 .bug-latest{display:none}
.lv2-bar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:12px 0;padding:10px 14px;border-radius:14px;background:var(--card,#171b24);border:1px solid var(--line,#2a2f3a)}
.lv2-bar .lv2-play{min-width:130px}
.lv2-status{font-weight:800;letter-spacing:.06em;text-transform:uppercase;font-size:.78rem;color:#7ee2a0}
.lv2-status.paused{color:#ffd56e}
.lv2-speed{display:flex;align-items:center;gap:6px}.lv2-speed small{opacity:.7;margin-right:4px}
.lv2-speed button{padding:5px 11px;font-size:.8rem}.lv2-speed button.on{background:#ffd56e;color:#1a1300;border-color:#ffd56e}
.lv2-tools{display:flex;gap:8px;margin-left:auto;flex-wrap:wrap}.lv2-tools button{padding:6px 12px;font-size:.82rem}
.lv2-grid{display:grid;grid-template-columns:minmax(300px,1fr) minmax(0,2.15fr) minmax(300px,1fr);gap:14px;align-items:start}
.lv2-centre{min-width:0}
.lv2 .p2d{margin:0 0 14px;padding:10px}.lv2 .p2d canvas{max-width:none;margin:0}.lv2 .p2d>header{display:none}
.lv2 .p2d .p2d-cap{margin:8px 0 2px}
.lv2 .p2d [data-p2="speed"],.lv2 .p2d [data-p2="off"]{display:none}
.lv2-low{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}
.lv2-panel{padding:14px 16px}
.lv2-feed{list-style:none;margin:0;padding:0;display:grid;gap:6px;font-size:.86rem}
.lv2-feed li{display:grid;grid-template-columns:46px 22px 1fr;gap:8px;align-items:start;padding:6px 8px;border-radius:8px;background:rgba(255,255,255,.03)}
.lv2-feed li.goal{background:rgba(255,213,110,.12);border:1px solid rgba(255,213,110,.35)}
.lv2-feed b{color:#ffd56e;font-variant-numeric:tabular-nums}
.lv2-empty{opacity:.7;margin:0}
.lv2-side .sheet{margin:0}.lv2-side .sheet-table{font-size:.8rem}
.lv2-side .sheet-table th:first-child,.lv2-side .sheet-table td:first-child{width:14px;padding-left:4px;padding-right:0}
.lv2-side .sheet-table select{max-width:118px;font-size:.74rem;padding:3px 4px}
.lv2-side .sh-energy .energy,.lv2-side .sh-energy .energy-bar{max-width:46px}
@media (max-width:1280px){.lv2-grid{grid-template-columns:minmax(0,1fr)}.lv2-low{grid-template-columns:minmax(0,1fr)}}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
