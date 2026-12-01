"""V4.71 · Centro do jogo ao jeito do CM4 (pedido do utilizador, com a imagem do ecrã de jogo do CM4):
- Separadores por cima da zona central (como «Overview / Match Stats / 2D Pitch / Report» no CM4): Resumo · Estatísticas ·
  Pista · Notas · Relato · Outros jogos (`LV.tab`, a Pista é o separador de partida). Tudo à vista sem descer a página.
- Com a identidade do nosso jogo (pedido do utilizador: «sem perder a nossa essência»): fundo escuro, dourado #ffd56e,
  Archivo, títulos em maiúsculas com ponto dourado nos separadores.
- Faixa dourada do relato por baixo (como a faixa amarela do CM4): a frase do último acontecimento (`playByPlay`).
- Notas ao vivo: 1–10 de cada jogador com as estatísticas das jogadas do jogo (`plRatings` com `live.pst`), melhor em campo.
- Outros jogos: os jogos do mesmo dia (todas as competições), com resultado quando já acabaram.
- Fora do separador Pista os lances não se desenham e o relógio não espera por eles."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# o relógio só espera pelos lances se a pista estiver no ecrã
once("  else if(!p2Set().off&&((P2.lance&&!P2.lance.done)||P2.queue.length))return lvSchedule(150);",
     "  else if(!p2Set().off&&P2.box&&document.body.contains(P2.box)&&((P2.lance&&!P2.lance.done)||P2.queue.length))return lvSchedule(150);", "wait")

JS = r"""
// ===== V4.71 · Centro do jogo ao jeito do CM4: separadores e faixa do relato =====
LV.tab='pista';
const LV_TABS=[['resumo','Resumo'],['stats','Estatísticas'],['pista','Pista'],['notas','Notas'],['relato','Relato'],['outros','Outros jogos']];
function lvRatings(live){
  try{
    const apps=[...new Set([...(live.five??[]),...(live.opponent??[]),...Object.keys(live.pst??{}).map(Number)])];
    return plRatings({home:live.home,away:live.away,a:live.a,b:live.b,pst:live.pst??{},appearances:apps,events:live.events});
  }catch(e){console.error(e);return [];}
}
function lvNotas(live){
  const list=lvRatings(live),best=list.slice().sort((a,b)=>b.r-a.r)[0];
  const col=v=>v>=7.5?'#7ee2a0':v>=6.5?'#ffd56e':v>=5.5?'#e9e9e9':'#ff8a80';
  const side=team=>{const rows=list.filter(x=>x.team===team).sort((a,b)=>b.r-a.r);
    return '<div class="lv2-rt"><header>'+crestBadge(team,22)+'<b>'+esc(club(team))+'</b></header>'+(rows.length?'<table><tbody>'+rows.map(x=>{const p=state.players[x.id];
      return '<tr'+(best&&x.id===best.id?' class="best"':'')+'><td class="pos">'+({GR:'GR',DefesaMedio:'DM',Avancado:'AV'}[x.role]??'')+'</td><td>'+esc(x.name)+(x.g?' <small>⚽'+(x.g>1?'×'+x.g:'')+'</small>':'')+(x.a?' <small>A'+(x.a>1?'×'+x.a:'')+'</small>':'')+'</td><td class="r" style="color:'+col(x.r)+'">'+x.r.toFixed(1).replace('.',',')+'</td></tr>';}).join('')+'</tbody></table>':'<p class="lv2-empty">Ainda sem notas.</p>')+'</div>';};
  return (best?'<p class="lv2-best">Melhor em campo até agora: <b>'+esc(best.name)+'</b> · '+best.r.toFixed(1).replace('.',',')+'</p>':'')+'<div class="lv2-rts">'+side(live.home)+side(live.away)+'</div>';
}
function lvOutros(live){
  const day=matchDate(live);let all=[];
  try{all=[...state.games,...state.cups.flatMap(c=>c.games),...(state.clubCups??[]).flatMap(c=>c.games),...domesticCupEditions().flatMap(c=>c.games),...(state.openingCups??[]).flatMap(c=>c.games)];}catch{}
  const seen=new Set(),games=all.filter(g=>g&&g.home!==undefined&&!(g.home===live.home&&g.away===live.away)&&(()=>{try{return matchDate(g)===day;}catch{return false;}})()&&!seen.has(g.home+'-'+g.away)&&seen.add(g.home+'-'+g.away));
  if(!games.length)return '<p class="lv2-empty">Não há outros jogos neste dia.</p>';
  const by=new Map();for(const g of games){const k=g.label??'Outros';if(!by.has(k))by.set(k,[]);by.get(k).push(g);}
  return [...by].map(([k,gs])=>'<h3 class="lv2-h3">'+esc(k)+'</h3><div class="lv2-og">'+gs.slice(0,16).map(g=>'<div class="lv2-ogr"><span class="h">'+esc(club(g.home))+' '+crestBadge(g.home,18)+'</span><b>'+(g.a!=null?g.a+' – '+g.b:'–')+'</b><span>'+crestBadge(g.away,18)+' '+esc(club(g.away))+'</span></div>').join('')+'</div>').join('');
}
function lvRelato(live){
  const list=live.events.map((e,i)=>({e,i})).filter(x=>x.e.type!=='phase').reverse();
  if(!list.length)return '<p class="lv2-empty">O jogo vai começar.</p>';
  return '<ol class="lv2-feed">'+list.map(({e,i})=>{let t='';try{t=playByPlay(e,i);}catch{}if(!t)return '';
    return '<li class="'+(e.type==='goal'?'goal':'')+'"><b>'+formatClock(Math.round((e.minute??0)*60))+'</b>'+crestBadge(e.team,20)+'<span>'+t+'</span></li>';}).join('')+'</ol>';
}
function lvTicker(live){
  const e=live.events.filter(x=>x.type!=='phase').at(-1);let t='';
  if(e){try{t=playByPlay(e,live.events.indexOf(e));}catch{}}
  if(!t){try{t=commentatorLine(live)??'';}catch{}}
  return '<div class="lv2-ticker'+(e?.type==='goal'?' goal':'')+'" aria-live="polite">'+(e?'<b>'+formatClock(Math.round((e.minute??0)*60))+'</b>':'')+'<span>'+(t||'O jogo vai começar.')+'</span></div>';
}
lv2View=function(live){
  const sh=teamSheets(live),parts=sh.split('<section class="panel sheet">').slice(1).map((x,i,a)=>'<section class="panel sheet">'+(i===a.length-1?x.replace(/<\/div>\s*$/,''):x));
  const s=lvSpeed(),half=atHalfTime(live),status=LV.paused?'Em pausa':half?'Intervalo':live.minute>=matchLength?'Fim do tempo':'A jogar';
  const sp=[[1,'1×'],[2,'2×'],[4,'4×'],[8,'Rápido']].map(([v,l])=>'<button type="button" data-lv="sp" data-v="'+v+'"'+(s===v?' class="on" aria-pressed="true"':'')+'>'+l+'</button>').join('');
  const bar='<div class="lv2-bar"><button type="button" class="primary lv2-play" data-lv="pause">'+(LV.paused?'▶ Continuar':'❚❚ Pausa')+'</button>'+
    '<span class="lv2-status'+(LV.paused?' paused':'')+'">'+status+'</span><div class="lv2-speed"><small>Velocidade</small>'+sp+'</div>'+
    '<div class="lv2-tools"><button type="button" data-lv="replay">Rever lance</button><button type="button" data-act="live-action">Lance seguinte</button><button type="button" data-act="match-panel" data-view="tactics" data-lv="tactics">Tática</button><button type="button" data-act="live-timeout">Desconto de tempo</button></div></div>';
  const tab=LV_TABS.some(([k])=>k===LV.tab)?LV.tab:'pista';
  const tabs='<nav class="lv2-tabs">'+LV_TABS.map(([k,l])=>'<button type="button" data-lv="tab" data-t="'+k+'"'+(k===tab?' class="on" aria-pressed="true"':'')+'>'+l+'</button>').join('')+'</nav>';
  let body;
  if(tab==='pista')body='<div id="lv2Pista"></div>';
  else if(tab==='stats')body='<div class="lv2-pane lv2-stats">'+matchCentre(live)+'</div>';
  else if(tab==='notas')body='<div class="lv2-pane">'+lvNotas(live)+'</div>';
  else if(tab==='relato')body='<div class="lv2-pane">'+lvRelato(live)+'</div>';
  else if(tab==='outros')body='<div class="lv2-pane">'+lvOutros(live)+'</div>';
  else body='<div class="lv2-pane lv2-resumo">'+(()=>{try{return centeredFeed(live,false);}catch{return lvRelato(live);}})()+'</div>';
  return '<div class="match-screen lv2">'+matchBug(live,false)+bar+
    '<div class="lv2-grid"><aside class="lv2-side">'+(parts[0]??'')+'</aside>'+
    '<main class="lv2-centre">'+tabs+'<div class="lv2-stage">'+body+'</div>'+lvTicker(live)+'</main>'+
    '<aside class="lv2-side">'+(parts[1]??'')+'</aside></div>'+suspensionPanel(live)+'</div>';
};
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-lv="tab"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();LV.tab=b.dataset.t;render();
},true);
// fora do separador Pista: os lances não ficam em fila
renderView=(prev=>function(){
  prev();
  try{if(state?.match&&document.querySelector('.lv2')&&!document.getElementById('lv2Pista')&&!(P2.box&&document.body.contains(P2.box))){p2Collect();P2.lance=null;P2.queue=[];}}catch{}
})(renderView);
"""
CSS = r"""
/* ===== V4.71 · Centro do jogo ao jeito do CM4 ===== */
.lv2-tabs{display:flex;gap:4px;margin:0 0 8px;flex-wrap:wrap}
.lv2-tabs button{flex:1 1 0;padding:9px 10px;font-size:.74rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;border-radius:10px;background:var(--card,#171b24);border:1px solid var(--line,#2a2f3a);color:#cfd3da}
.lv2-tabs button.on{color:#ffd56e;border-color:rgba(255,213,110,.6);box-shadow:inset 0 -3px 0 #ffd56e}
.lv2-tabs button.on::before{content:'';display:inline-block;width:7px;height:7px;border-radius:50%;background:#ffd56e;margin-right:7px;vertical-align:1px}
.lv2-stage{min-height:420px}
.lv2 .lv2-bar{margin:8px 0}
.lv2 .lv2-grid{margin-top:0}
.lv2 .p2d{padding:8px;margin:0}
.lv2 .lv2-tabs{margin:0 0 6px}
.lv2-pane{padding:14px 16px;border-radius:14px;background:var(--card,#171b24);border:1px solid var(--line,#2a2f3a);height:437px;overflow:auto}
.lv2 .p2d .p2d-cap{display:none}
.lv2-ticker{display:flex;gap:12px;align-items:center;margin-top:10px;padding:12px 16px;border-radius:12px;background:#ffd56e;color:#1a1300;font-weight:700;font-size:.95rem;min-height:48px}
.lv2-ticker b{font-variant-numeric:tabular-nums;opacity:.75}
.lv2-ticker strong{color:#1a1300}
.lv2-ticker.goal{background:#ffe9a8;box-shadow:0 0 0 2px #ffd56e inset}
.lv2-rts{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
.lv2-rt header{display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:.95rem}
.lv2-rt table{width:100%;border-collapse:collapse;font-size:.86rem}
.lv2-rt td{padding:5px 6px;border-bottom:1px solid rgba(255,255,255,.06)}
.lv2-rt td.pos{width:30px;opacity:.7;font-size:.75rem}.lv2-rt td.r{text-align:right;font-weight:800;font-variant-numeric:tabular-nums}
.lv2-rt tr.best td{background:rgba(255,213,110,.1)}
.lv2-best{margin:0 0 12px}.lv2-best b{color:#ffd56e}
.lv2-h3{margin:12px 0 6px;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e}
.lv2-og{display:grid;gap:4px}
.lv2-ogr{display:grid;grid-template-columns:1fr 64px 1fr;gap:10px;align-items:center;padding:6px 8px;border-radius:8px;background:rgba(255,255,255,.03);font-size:.86rem}
.lv2-ogr .h{text-align:right}.lv2-ogr b{text-align:center;font-variant-numeric:tabular-nums}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
