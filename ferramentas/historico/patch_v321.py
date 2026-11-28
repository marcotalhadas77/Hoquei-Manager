import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("<aside class=\"live-score-side\">'+matchControlPanel(live)+latestAction(live)+commentatorBox(live)",
     "<aside class=\"live-score-side\">'+matchCentre(live)+latestAction(live)+commentatorBox(live)", "side")
once("advanceButtons+timeoutPanel(live)+liveStatsMini(live)+'</div>",
     "advanceButtons+timeoutPanel(live)+courtEnergy(live)+'</div>", "bench")

JS = r"""
// ===== V3.21 · Centro do jogo: estatísticas, probabilidade de vitória e destaques =====
function normalCdf(x){
  const t=1/(1+.3275911*Math.abs(x)/Math.SQRT2);
  const erf=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-(x*x)/2);
  return x>=0?(1+erf)/2:(1-erf)/2;
}
function winProbability(live){
  const remaining=Math.max(0,matchLength-live.minute)/matchLength;
  const diff=live.a-live.b;
  const edge=(squadStrength(live.home)-squadStrength(live.away))/10*1.6+(live.neutral?0:.25);
  const mean=diff+edge*remaining,sd=Math.sqrt(9*remaining)+.05;
  const home=1-normalCdf((.5-mean)/sd),away=normalCdf((-.5-mean)/sd);
  const draw=Math.max(0,1-home-away);
  const pct=[home,draw,away].map(v=>Math.round(v*100));
  pct[1]=100-pct[0]-pct[2];
  return pct;
}
function livePerformers(live){
  const scores=new Map();
  const add=(name,team,points,what)=>{
    if(!name||!clubs[team])return;
    const key=team+'|'+name,row=scores.get(key)??{name,team,points:0,goals:0,assists:0,saves:0};
    row.points+=points;row[what]++;scores.set(key,row);
  };
  for(const e of live.events){
    if(e.type==='goal'){add(e.name,e.team,3,'goals');if(typeof e.assist==='string'&&e.assist)add(e.assist,e.team,2,'assists');}
    if(e.type==='chance'&&e.keeper)add(e.keeper,e.team===live.home?live.away:live.home,1,'saves');
    if(e.type==='direct'&&!e.scored&&e.keeper)add(e.keeper,e.team===live.home?live.away:live.home,1.5,'saves');
  }
  const best=team=>[...scores.values()].filter(r=>r.team===team).sort((a,b)=>b.points-a.points)[0]??null;
  return [best(live.home),best(live.away)];
}
function performerLine(row){
  if(!row)return '<small>Ainda sem destaque</small>';
  const bits=[row.goals?row.goals+(row.goals===1?' golo':' golos'):'',row.assists?row.assists+(row.assists===1?' assistência':' assistências'):'',
    row.saves?row.saves+(row.saves===1?' defesa':' defesas'):''].filter(Boolean).join(' · ');
  return '<strong>'+reportName(row.name)+'</strong><small>'+bits+'</small>';
}
function matchCentre(live){
  const th=crestTint(live.home).club,ta=crestTint(live.away).club;
  const shotTypes=['goal','chance','miss','direct'];
  const count=(team,test)=>live.events.filter(e=>test(e,team)).length;
  const rows=[
    ['Remates',t=>count(t,(e,x)=>e.team===x&&shotTypes.includes(e.type)&&!(e.type==='goal'&&e.direct))],
    ['Golos de bola corrida',t=>count(t,(e,x)=>e.team===x&&e.type==='goal'&&!e.direct)],
    ['Defesas do guarda-redes',t=>count(t,(e,x)=>e.team!==x&&[live.home,live.away].includes(e.team)&&(e.type==='chance'||e.type==='direct'&&!e.scored&&e.keeper))],
    ['Livres diretos (marcados/batidos)',t=>count(t,(e,x)=>e.team===x&&e.type==='direct'&&e.scored)+'/'+count(t,(e,x)=>e.team===x&&e.type==='direct')],
    ['Faltas de equipa',t=>t===live.home?live.fouls.a:live.fouls.b],
    ['Cartões',t=>count(t,(e,x)=>e.team===x&&e.type==='card')]
  ];
  const bar=(h,a)=>{const hv=parseFloat(h)||0,av=parseFloat(a)||0,total=Math.max(1,hv+av);
    return '<div class="stat-bar"><i style="width:'+(100*hv/total)+'%;background:'+th+'"></i><i style="width:'+(100*av/total)+'%;background:'+ta+'"></i></div>';};
  const [ph,pd,pa]=winProbability(live);
  const [bh,ba]=livePerformers(live);
  return '<section class="rink-control match-centre"><h2>Estatísticas</h2>'+
    '<div class="live-stats-head"><span>'+esc(club(live.home))+'</span><span></span><span>'+esc(club(live.away))+'</span></div>'+
    rows.map(([label,fn])=>{const h=fn(live.home),a=fn(live.away);
      return '<div class="stat-row"><b>'+h+'</b><span>'+label+'</span><b>'+a+'</b>'+bar(h,a)+'</div>';}).join('')+
    '<h3 class="centre-sub">Probabilidade de vitória</h3>'+
    '<div class="win-prob" role="img" aria-label="Vitória '+esc(club(live.home))+' '+ph+'%, empate '+pd+'%, vitória '+esc(club(live.away))+' '+pa+'%">'+
      '<i style="width:'+ph+'%;background:'+th+'"></i><i class="draw" style="width:'+pd+'%"></i><i style="width:'+pa+'%;background:'+ta+'"></i></div>'+
    '<div class="win-labels"><span>'+ph+'%</span><span>Empate '+pd+'%</span><span>'+pa+'%</span></div>'+
    '<h3 class="centre-sub">Em destaque</h3><div class="stars-row"><div class="star-box">'+crestBadge(live.home,26)+'<div>'+performerLine(bh)+'</div></div>'+
    '<div class="star-box">'+crestBadge(live.away,26)+'<div>'+performerLine(ba)+'</div></div></div></section>';
}
function courtEnergy(live){
  if(live.pendingChance||live.pendingDirect)return '';
  const players=activeFive(live,state.team).map(id=>state.players[id]).filter(Boolean);
  return '<div class="court-energy"><h3>Energia em pista</h3>'+players.map(p=>{
    const v=Math.round(p.fitness);
    return '<div class="ce-row"><span>'+esc(surname(p.name))+'<small>'+roles[p.role]+'</small></span><b class="'+(v<50?'low':v<70?'mid':'')+'">'+v+'%</b>'+energyBar(p.fitness)+'</div>';
  }).join('')+'<small>Abaixo de 50% o rendimento cai. Muda no separador «A tua equipa».</small></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.21 · Centro do jogo ===== */
.match-centre h2{font-size:1rem;margin:0 0 8px}
.match-centre .stat-row{font-size:.82rem;margin:7px 0}
.centre-sub{margin:14px 0 6px;font-size:.75rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.win-prob{display:flex;height:14px;border-radius:99px;overflow:hidden;gap:2px;background:#0004}
.win-prob i{display:block;height:100%;min-width:2px;transition:width .6s cubic-bezier(.16,1,.3,1)}
.win-prob i.draw{background:#6f7a8a}
.win-labels{display:flex;justify-content:space-between;font-size:.8rem;font-weight:700;margin-top:4px;font-variant-numeric:tabular-nums}
.win-labels span:nth-child(2){color:var(--muted);font-weight:500}
.stars-row{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.star-box{display:flex;gap:8px;align-items:center;padding:8px;border-radius:10px;background:#ffffff0a;border:1px solid var(--line);min-width:0}
.star-box>div{display:grid;min-width:0}
.star-box strong{font-size:.88rem;overflow-wrap:anywhere}
.star-box small{color:var(--muted);font-size:.75rem}
.court-energy{display:grid;gap:6px;margin-top:6px;padding:12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.court-energy h3{margin:0 0 2px;font-size:.9rem}
.ce-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;align-items:center}
.ce-row span{display:flex;gap:6px;align-items:baseline;min-width:0}
.ce-row span small{color:var(--muted);font-size:.72rem}
.ce-row b{font-variant-numeric:tabular-nums;color:#82dcb0}.ce-row b.mid{color:#ffd56e}.ce-row b.low{color:#ff9caa}
.ce-row .energy{grid-column:1/-1;height:5px}
.court-energy>small{color:var(--muted);font-size:.75rem}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.20", "Versão 3.21")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
