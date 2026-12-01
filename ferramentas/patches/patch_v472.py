"""V4.72 · Prolongamento e penáltis no ecrã novo do jogo (pedido do utilizador: «fazer como no jogo normal»).
- O prolongamento e os penáltis usam o mesmo ecrã (`lv2View`): cabeçalho com o resultado total (tempo regulamentar +
  prolongamento), barra com Pausa/velocidade, separadores (Pista, Estatísticas, Notas, Relato…), fichas dos lados e faixa
  dourada do relato. Faixa própria por baixo da barra com a fase (Prolongamento 53′ · 1.ª parte / Penáltis), resultados
  parciais e as bolinhas dos penáltis de cada equipa (`soDots`).
- O relógio anda minuto a minuto no prolongamento (`etNext` com `window.__etOne`); «Lance seguinte» avança um passo.
- Penáltis: marcador da tua equipa escolhido pelo melhor a bater penáltis (`penaltySkill`), um a um com pausa entre eles.
- Pista: os lances do prolongamento (golo/defesa) e cada penálti (do ponto dos 5,4 m, guarda-redes atira-se) são
  desenhados; relato e faixa mostram os lances do prolongamento e os penáltis."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# prolongamento minuto a minuto quando o relógio do ecrã novo está a andar
once("    if(et.minute===etLength/2)return commit('Intervalo do prolongamento.');",
     "    if(et.minute===etLength/2)return commit('Intervalo do prolongamento.');\n    if(window.__etOne)return commit();", "et-one")

JS = r"""
// ===== V4.72 · Prolongamento e penáltis no ecrã novo =====
lvStep=(prev=>function(live){
  if(live.et&&!live.so&&!live.et.pending&&live.et.minute<etLength){window.__etOne=true;try{return etNext();}finally{window.__etOne=false;}}
  if(live.so&&!live.so.done&&!live.so.pending){const {team}=soTurn(live);
    if(team===state.team){const ok=soAllowed(live,team).filter(x=>x.ok).map(x=>x.p).sort((a,b)=>penaltySkill(b)-penaltySkill(a)||a.id-b.id);if(ok[0])return soPick(ok[0].id);}}
  return prev(live);
})(lvStep);
function lvTieStrip(live){
  const et=live.et,so=live.so;
  const phase=so?(so.done?'Penáltis · terminado':'Desempate por penáltis'):et.minute>=etLength?'Fim do prolongamento':'Prolongamento · '+(matchLength+et.minute)+'′ · '+(et.minute<etLength/2?'1.ª':'2.ª')+' parte';
  const notes=['Tempo regulamentar '+live.a+'–'+live.b];if(et)notes.push('Prolongamento '+et.a+'–'+et.b);
  try{const r=tieRules(live);if(r.first)notes.push('Agregado '+(r.agg[0]+(et?.a??0))+'–'+(r.agg[1]+(et?.b??0)));}catch{}
  return '<div class="lv2-tie"><b class="ph">'+phase+'</b><span>'+notes.join(' · ')+'</span>'+
    (so?'<div class="lv2-pens">'+crestBadge(live.home,22)+soDots(live,'a')+'<b>'+so.score[0]+' – '+so.score[1]+'</b>'+soDots(live,'b')+crestBadge(live.away,22)+'</div>':'')+'</div>';
}
lv2View=(prev=>function(live){
  if(!live.et&&!live.so)return prev(live);
  const et=live.et,a0=live.a,b0=live.b;let h;
  live.a=a0+(et?.a??0);live.b=b0+(et?.b??0);
  try{h=prev(live);}finally{live.a=a0;live.b=b0;}
  const st=live.so?(live.so.done?'Penáltis · fim':'Penáltis'):et.minute>=etLength?'Fim do prolongamento':'Prolongamento';
  h=h.replace(/(<span class="lv2-status[^"]*">)(?!Em pausa)[^<]*(<\/span>)/,'$1'+st+'$2');
  h=h.replace('data-act="live-action">Lance seguinte','data-lv="step">'+(live.so?'Próximo penálti':'Lance seguinte'));
  h=h.replace('<button type="button" data-act="live-timeout">Desconto de tempo</button>','');
  return h.replace('<div class="lv2-grid">',lvTieStrip(live)+'<div class="lv2-grid">');
})(lv2View);
liveView=(prev=>function(){
  const live=state?.match;
  if(live&&(live.so||live.et)&&activeMatchPanel!=='tactics'&&activeMatchPanel!=='feed'){try{return lv2View(live);}catch(e){console.error(e);}}
  return prev();
})(liveView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-lv="step"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();try{lvStep(state.match);}catch(err){console.error(err);}
},true);
// lances do prolongamento e penáltis na pista
function p2PenLance(live,s,minute){
  const L=p2Build(live,{type:'direct',team:s.team,name:s.name,keeper:s.keeper,scored:s.scored,minute});if(!L)return null;
  const sh=L.st.A.find(q=>q.p?.name===s.name)??L.st.A.at(-1);sh.x=40-P2_GL-P2_PEN-.6;sh.y=10;
  L.acts=[{k:'move',m:[[sh.p,40-P2_GL-P2_PEN,10]],d:.5,o:sh.p},{k:'shot',f:sh.p,d:.3}];
  L.kind='Penálti';L.text=reportName(s.name)+' bate o penálti';L.end=s.scored?'Golo de '+reportName(s.name)+'!':'Defesa de '+reportName(s.keeper??'')+'!';
  return L;
}
p2Collect=(prev=>function(){
  const m=P2.match;prev();const live=state?.match;if(!live)return;
  if(m!==live){P2.etN=live.et?.log?.length??0;P2.soN=live.so?.shots?.length??0;return;}
  const ls=[];
  const log=live.et?.log??[];for(const x of log.slice(P2.etN??0)){try{const L=p2Build(live,{type:x.scored?'goal':'chance',team:x.team,name:x.name,keeper:x.keeper,minute:x.minute});if(L)ls.push(L);}catch(e){console.error(e);}}
  P2.etN=log.length;
  const shots=live.so?.shots??[];for(const x of shots.slice(P2.soN??0)){try{const L=p2PenLance(live,x,matchLength+etLength);if(L)ls.push(L);}catch(e){console.error(e);}}
  P2.soN=shots.length;
  if(!ls.length)return;
  const keep=ls.slice(-2);P2.lastLance=p2Clone(keep.at(-1));
  if(!P2.lance||P2.lance.done&&!P2.queue.length){P2.lance=keep.shift();P2.queue.push(...keep);if(P2.box)p2Start(P2.lance);}else P2.queue.push(...keep);
})(p2Collect);
// relato e faixa com os lances do prolongamento e os penáltis
function lvTieLines(live){
  const out=[];
  (live.et?.log??[]).forEach(x=>out.push({min:x.minute,team:x.team,goal:x.scored,t:x.scored?'Golo de <strong>'+reportName(x.name)+'</strong> no prolongamento!':'Defesa de '+reportName(x.keeper)+' ao remate de <strong>'+reportName(x.name)+'</strong>.'}));
  (live.so?.shots??[]).forEach((x,i)=>out.push({pen:true,n:(i>>1)+1,team:x.team,goal:x.scored,t:'Penálti: '+(x.scored?'<strong>'+reportName(x.name)+'</strong> marca!':'<strong>'+reportName(x.name)+'</strong> falha · defesa de '+reportName(x.keeper)+'.')}));
  return out;
}
lvTicker=(prev=>function(live){
  if(!live.et&&!live.so)return prev(live);
  const x=lvTieLines(live).at(-1);if(!x)return prev(live);
  return '<div class="lv2-ticker'+(x.goal?' goal':'')+'" aria-live="polite"><b>'+(x.pen?'Pen. '+x.n:formatClock(x.min*60))+'</b><span>'+x.t+'</span></div>';
})(lvTicker);
lvRelato=(prev=>function(live){
  const extra=lvTieLines(live).reverse();const base=prev(live);if(!extra.length)return base;
  const li=extra.map(x=>'<li class="'+(x.goal?'goal':'')+'"><b>'+(x.pen?'Pen. '+x.n:formatClock(x.min*60))+'</b>'+crestBadge(x.team,20)+'<span>'+x.t+'</span></li>').join('');
  return '<ol class="lv2-feed">'+li+'</ol>'+base.replace(/^<p class="lv2-empty">[^<]*<\/p>$/,'');
})(lvRelato);
"""
CSS = r"""
/* ===== V4.72 · Prolongamento e penáltis no ecrã novo ===== */
.lv2-tie{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:0 0 8px;padding:10px 14px;border-radius:12px;background:rgba(255,213,110,.08);border:1px solid rgba(255,213,110,.35)}
.lv2-tie .ph{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.8rem}
.lv2-tie span{opacity:.85;font-size:.85rem}
.lv2-pens{display:flex;align-items:center;gap:10px;margin-left:auto}
.lv2-pens>b{font-size:1.1rem;font-variant-numeric:tabular-nums;color:#ffd56e}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
