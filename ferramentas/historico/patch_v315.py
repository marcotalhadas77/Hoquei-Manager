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

# Placard de TV + linha do tempo no topo do jogo ao vivo e do resumo final
once("""  return '<div class="match-screen"><section class="panel hero match-scoreboard live-scoreboard"><div class="live-score-main"><div class="eyebrow">'+""",
     """  return '<div class="match-screen">'+matchBug(live,false)+'<section class="panel hero match-scoreboard live-scoreboard"><div class="live-score-main"><h2 class="bench-title">Banco técnico</h2><div class="eyebrow">'+""",
     "live")
once("""  return '<section class="panel hero match-scoreboard">'+latestAction(game)+""",
     """  return matchBug(game,true)+'<section class="panel hero match-scoreboard">'+latestAction(game)+""",
     "summary")
once("advanceButtons+'</div><aside class=\"live-score-side\">'", "advanceButtons+liveStatsMini(live)+'</div><aside class=\"live-score-side\">'", "stats")
once("      if(tab==='Adversário')render();", "      if(tab==='Adversário'||state?.match||state?.matchSummary)render();", "tint-render")

CSS = r"""
/* ===== V3.15 · Dia de jogo: placard de TV e linha do tempo ===== */
.match-bug{position:relative;isolation:isolate;overflow:hidden;display:grid;grid-template-columns:minmax(120px,auto) minmax(0,1fr) auto minmax(0,1fr) auto;
  align-items:center;gap:12px 18px;padding:16px 20px 12px;margin:0 0 16px;border-radius:16px;border:1px solid #ffffff1f;
  background:linear-gradient(90deg,color-mix(in srgb,var(--h) 34%,#0c121b) 0%,#0c121b 38%,#0c121b 62%,color-mix(in srgb,var(--a) 34%,#0c121b) 100%);
  box-shadow:0 18px 40px -24px #000}
.bug-comp{display:grid;gap:3px;padding:8px 12px;border-radius:10px;background:#ffffff0f;font-size:.72rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;line-height:1.3;max-width:220px}
.bug-comp span{font-weight:500;letter-spacing:0;text-transform:none;color:var(--muted);font-size:.8rem}
.bug-team{display:flex;align-items:center;gap:12px;min-width:0}
.bug-team.away{flex-direction:row-reverse;text-align:right}
.bug-team strong{display:block;font-size:clamp(1.05rem,1.8vw,1.45rem);line-height:1.1;overflow-wrap:anywhere}
.bug-team small{display:flex;align-items:center;gap:6px;flex-wrap:wrap;color:var(--muted);margin-top:4px}
.bug-team.away small{justify-content:flex-end}
.bug-team .crest-badge{filter:drop-shadow(0 6px 12px #000a)}
.pips{display:inline-flex;gap:3px}
.pips i{width:7px;height:7px;border-radius:50%;background:#ffffff26}
.pips i.on{background:#ffd56e}
.pips i.ld{box-shadow:0 0 0 1.5px #ff6868}
.bug-score{display:flex;align-items:center;gap:6px}
.bug-score b{min-width:1.25em;padding:2px 12px;border-radius:12px;background:#00000066;border:1px solid #ffffff1a;font-size:clamp(2.2rem,4vw,3.2rem);font-weight:800;line-height:1.1;text-align:center;font-variant-numeric:tabular-nums}
.bug-score span{font-size:1.6rem;color:var(--muted)}
.bug-clock{display:grid;justify-items:center;gap:2px;padding:6px 12px;border-radius:10px;background:#ffffff0f;min-width:92px}
.bug-clock b{font-size:1.6rem;color:#ffd56e;font-variant-numeric:tabular-nums;line-height:1}
.bug-clock small{color:var(--muted);font-size:.78rem}
.match-timeline{grid-column:1/-1;display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:10px;font-size:.75rem;color:var(--muted)}
.tl-track{position:relative;height:34px}
.tl-track::before{content:"";position:absolute;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:#ffffff26;border-radius:2px}
.tl-fill{position:absolute;left:0;top:50%;height:4px;margin-top:-2px;border-radius:4px;background:linear-gradient(90deg,#ffffff40,#fff)}
.tl-half{position:absolute;left:50%;top:6px;bottom:6px;width:1px;background:#ffffff59}
.tl-mark{position:absolute;transform:translateX(-50%)}
.tl-mark.top{top:0}.tl-mark.bottom{bottom:0}
.tl-goal{width:13px;height:13px;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px #fff}
.tl-card{width:7px;height:10px;border-radius:2px;background:var(--c)}
.tl-injury{width:11px;height:11px;background:linear-gradient(#ff8c95,#ff8c95) center/100% 3px no-repeat,linear-gradient(#ff8c95,#ff8c95) center/3px 100% no-repeat}
.goal-banner{grid-column:1/-1;display:flex;align-items:baseline;justify-content:center;gap:14px;flex-wrap:wrap;padding:10px 20px;border-radius:12px;
  background:#ffd56e;color:#1a1200;animation:goal-in .7s cubic-bezier(.16,1,.3,1) both}
.goal-banner span{font-size:1.5rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
.goal-banner strong{font-size:1.15rem}
.goal-banner small{font-weight:700;opacity:.75}
@keyframes goal-in{from{clip-path:inset(0 100% 0 0);transform:translateX(-12px)}to{clip-path:inset(0 0 0 0);transform:none}}
.match-bug.has-goal .bug-score b{animation:score-flash 1.2s ease-out 2}
@keyframes score-flash{50%{background:#ffd56e;color:#1a1200}}
.live-stats{margin-top:16px;padding-top:12px;border-top:1px solid var(--line)}
.live-stats-head{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:8px;font-size:.75rem;color:var(--muted);margin-bottom:6px}
.live-stats-head span:last-child{text-align:right}
.stat-row{display:grid;grid-template-columns:2.2rem minmax(0,1fr) 2.2rem;gap:2px 8px;align-items:center;margin:6px 0;text-align:center;font-size:.85rem}
.stat-row b{font-variant-numeric:tabular-nums}
.stat-bar{grid-column:1/-1;display:flex;gap:2px;height:5px}
.stat-bar i{display:block;height:100%;border-radius:3px;min-width:2px}
.bench-title{font-size:1.1rem;margin:0 0 .35rem;color:var(--club-glow)}
.match-screen .live-score-main>.eyebrow,.match-screen .live-score-main>.score,.match-screen .live-score-main>p:first-of-type{display:none}
.match-screen .live-score-main .actions .primary{font-size:1.05rem;padding:12px 20px}
.match-screen .commentator{position:relative}
.match-screen .commentator h2{display:flex;align-items:center;gap:8px}
.match-screen .commentator h2::before{content:"";width:9px;height:9px;border-radius:50%;background:#ff3b30;box-shadow:0 0 0 3px #ff3b3033;animation:on-air 1.6s ease-in-out infinite}
@keyframes on-air{50%{opacity:.35}}
@media(max-width:1000px){.match-bug{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr)}.bug-comp,.bug-clock{grid-column:span 1}.bug-comp{grid-column:1/3}.bug-clock{grid-column:3;justify-self:end}}
@media(prefers-reduced-motion:reduce){.goal-banner,.match-bug.has-goal .bug-score b,.match-screen .commentator h2::before{animation:none}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.15 · Dia de jogo: placard de TV e linha do tempo =====
function liveStatsMini(live){
  const shotTypes=['goal','chance','miss','direct'];
  const count=(team,test)=>live.events.filter(e=>test(e,team)).length;
  const rows=[
    ['Remates',(e,t)=>e.team===t&&shotTypes.includes(e.type)&&!(e.type==='goal'&&e.direct)],
    ['Defesas do guarda-redes',(e,t)=>e.team!==t&&[live.home,live.away].includes(e.team)&&(e.type==='chance'||e.type==='direct'&&!e.scored&&e.keeper)],
    ['Cartões',(e,t)=>e.team===t&&e.type==='card']
  ];
  const th=crestTint(live.home).club,ta=crestTint(live.away).club;
  return '<div class="live-stats"><div class="live-stats-head"><span>'+esc(club(live.home))+'</span><span>Estatísticas</span><span>'+esc(club(live.away))+'</span></div>'+
    rows.map(([label,test])=>{const h=count(live.home,test),a=count(live.away,test),total=Math.max(1,h+a);
      return '<div class="stat-row"><b>'+h+'</b><span>'+label+'</span><b>'+a+'</b><div class="stat-bar"><i style="width:'+(100*h/total)+'%;background:'+th+'"></i><i style="width:'+(100*a/total)+'%;background:'+ta+'"></i></div></div>';
    }).join('')+'</div>';
}
function foulPips(count){
  const block=count<10?{size:10,on:count}:{size:5,on:(count-10)%5};
  return '<span class="pips" aria-hidden="true">'+Array.from({length:block.size},(_,i)=>'<i class="'+(i<block.on?'on':'')+(i===block.size-1?' ld':'')+'"></i>').join('')+'</span>';
}
function matchTimeline(game,final){
  const pct=m=>Math.min(100,Math.max(0,m/matchLength*100));
  const th=crestTint(game.home).club,ta=crestTint(game.away).club;
  const cardColours={yellow:'#ffd56e',blue:'#75b9ff',red:'#ff6868'};
  const marks=game.events.filter(e=>['goal','card','injury'].includes(e.type)&&[game.home,game.away].includes(e.team)).map(e=>{
    const top=e.team===game.home;
    const colour=e.type==='goal'?(top?th:ta):e.type==='card'?cardColours[e.color]??'#ffd56e':'#ff8c95';
    const label=(e.type==='goal'?'Golo':e.type==='card'?'Cartão':'Lesão')+' · '+e.minute+'′'+(e.name?' · '+plainName(e.name):'')+' · '+club(e.team);
    return '<i class="tl-mark tl-'+e.type+' '+(top?'top':'bottom')+'" style="left:'+pct(e.minute)+'%;--c:'+colour+'" title="'+esc(label)+'"></i>';
  }).join('');
  return '<div class="match-timeline" role="img" aria-label="Linha do tempo: golos, cartões e lesões. Em cima a equipa da casa, em baixo o visitante.">'+
    '<span>0′</span><div class="tl-track"><span class="tl-fill" style="width:'+(final?100:pct(game.minute??0))+'%"></span><span class="tl-half"></span>'+marks+'</div><span>50′</span></div>';
}
function matchBug(game,final){
  const half=!final&&atHalfTime(game);
  const period=final?'Final':half?'Intervalo':(game.minute??0)<matchLength/2?'1.ª parte':'2.ª parte';
  const th=crestTint(game.home),ta=crestTint(game.away);
  const fouls=game.fouls??{a:0,b:0};
  const side=(team,count,away)=>'<div class="bug-team'+(away?' away':'')+'">'+crestBadge(team,52)+
    '<div><strong>'+esc(club(team))+'</strong><small>'+count+(count===1?' falta':' faltas')+foulPips(count)+'</small></div></div>';
  const visible=game.events.filter(e=>e.type!=='direct'||!e.scored);
  const lastGoal=!final&&visible.at(-1)?.type==='goal'?visible.at(-1):null;
  return '<section class="match-bug'+(lastGoal?' has-goal':'')+'" style="--h:'+th.club+';--a:'+ta.club+'" aria-label="Marcador">'+
    '<div class="bug-comp">'+esc(game.label)+(game.stage?' · '+esc(game.stage):'')+'<span>'+matchDate(game)+(game.neutral?' · Recinto neutro':'')+'</span></div>'+
    side(game.home,fouls.a,false)+
    '<div class="bug-score" aria-label="Resultado '+game.a+' a '+game.b+'"><b>'+game.a+'</b><span>–</span><b>'+game.b+'</b></div>'+
    side(game.away,fouls.b,true)+
    '<div class="bug-clock"><b>'+formatClock((final?matchLength:game.minute??0)*60)+'</b><small>'+period+'</small></div>'+
    matchTimeline(game,final)+
    (lastGoal?'<div class="goal-banner" role="status"><span>Golo</span><strong>'+reportName(lastGoal.name)+'</strong><small>'+esc(club(lastGoal.team))+' · '+lastGoal.a+'–'+lastGoal.b+'</small></div>':'')+
    '</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
html = html.replace("Versão 3.14", "Versão 3.15")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
