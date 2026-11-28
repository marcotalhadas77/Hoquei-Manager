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

# 1. Pelo menos uma oportunidade interativa em cada parte
once("  if(Math.random()<.36)live.pendingChance=makeChance(side,scorer,keeper,supportPass(skaters,scorer),buildUp);",
     "  if(Math.random()<.6||chanceOverdue(live)){live.pendingChance=makeChance(side,scorer,keeper,supportPass(skaters,scorer),buildUp);markChance(live);}",
     "chance")

# 2. Painéis de interação: desconto de tempo no banco técnico e palestra ao intervalo
once("advanceButtons+liveStatsMini(live)+'</div><aside class=\"live-score-side\">'",
     "advanceButtons+timeoutPanel(live)+liveStatsMini(live)+'</div><aside class=\"live-score-side\">'", "timeout-ui")
once("    halfTimeReport(live)+suspensionPanel(live)+matchPanelNav(live)+",
     "    halfTimeTalkPanel(live)+halfTimeReport(live)+suspensionPanel(live)+matchPanelNav(live)+", "talk-ui")
once("    case 'chance-auto':resolveChance(-1);break;",
     "    case 'chance-auto':resolveChance(-1);break;\n"
     "    case 'live-timeout':callTimeout();break;\n"
     "    case 'live-talk':giveTeamTalk(id);break;", "handlers")

JS = r"""
// ===== V3.19 · Mais interação no jogo: oportunidades garantidas, desconto de tempo e palestra =====
function matchHalf(live){return live.minute<matchLength/2||live.minute===matchLength/2&&live.actionQueue?.length?0:1;}
function chanceOverdue(live){
  const half=matchHalf(live);
  return !live.chancesShown?.[half]&&live.minute-half*matchLength/2>=8;
}
function markChance(live){
  live.chancesShown??=[0,0];
  live.chancesShown[matchHalf(live)]++;
}
function timeoutPanel(live){
  if(live.pendingChance||live.pendingDirect||atHalfTime(live))return '';
  const half=matchHalf(live),used=live.timeouts?.[half];
  return '<div class="interaction-box"><div><strong>Desconto de tempo</strong><small>'+(used?'Já pediste o desconto de tempo nesta parte.':
    'Um por parte. Os cinco em pista recuperam 6% de energia e a equipa reorganiza-se.')+'</small></div>'+
    '<button data-act="live-timeout"'+(used?' disabled':'')+'>'+(used?'Usado':'Pedir tempo')+'</button></div>';
}
function callTimeout(){
  const live=state.match;
  if(!live||live.pendingChance||live.pendingDirect)return;
  const half=matchHalf(live);
  live.timeouts??=[false,false];
  if(live.timeouts[half])return;
  live.timeouts[half]=true;
  for(const id of activeFive(live,state.team))state.players[id].fitness=Math.min(100,state.players[id].fitness+6);
  commit('Desconto de tempo. Os jogadores em pista recuperaram energia.');
}
const teamTalks=[
  {label:'Acalmar e manter o plano',quote:'Estamos a fazer bem. Calma, paciência e cabeça fria.',energy:5,confidence:1},
  {label:'Exigir mais intensidade',quote:'Quero mais pressão e mais vontade na segunda parte!',energy:0,confidence:3},
  {label:'Elogiar o grupo',quote:'Grande primeira parte. Continuem assim, estou orgulhoso.',energy:2,confidence:4}
];
function halfTimeTalkPanel(live){
  if(!atHalfTime(live)||live.pendingChance||live.pendingDirect)return '';
  const done=teamTalks[live.halfTimeTalk];
  const diff=live.home===state.team?live.a-live.b:live.b-live.a;
  const mood=diff>0?'A equipa vai a ganhar.':diff<0?'A equipa está a perder.':'O jogo está empatado.';
  return '<section class="panel talk-panel"><div class="duel-head"><h2>Palestra ao intervalo</h2><span class="duel-read"><b>Balneário</b> '+mood+' O que dizes aos jogadores?</span></div>'+
    (done?'<p class="press-result"><strong>'+esc(done.label)+'.</strong> «'+esc(done.quote)+'»<br><small>'+talkEffect(done)+'</small></p>':
      '<div class="talk-options">'+teamTalks.map((t,i)=>'<button class="taker-card" data-act="live-talk" data-id="'+i+'"><strong>'+esc(t.label)+'</strong>'+
        '<small>«'+esc(t.quote)+'»</small><span class="edge even">'+talkEffect(t)+'</span></button>').join('')+'</div>')+'</section>';
}
function talkEffect(t){return [t.energy?'+'+t.energy+'% de energia':'',t.confidence?'+'+t.confidence+' de confiança':''].filter(Boolean).join(' · ');}
function giveTeamTalk(index){
  const live=state.match,talk=teamTalks[index];
  if(!live||!talk||!atHalfTime(live)||live.halfTimeTalk!=null)return;
  live.halfTimeTalk=index;
  for(const id of live.called){
    const p=state.players[id];
    p.fitness=Math.min(100,p.fitness+talk.energy);
    p.confidence=Math.max(25,Math.min(100,(p.confidence??70)+talk.confidence));
  }
  commit('Palestra dada: '+talk.label+'.');
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.19 · Desconto de tempo e palestra ===== */
.interaction-box{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.interaction-box>div{display:grid;gap:2px}
.interaction-box small{color:var(--muted)}
.talk-panel{border:1px solid #ffd56e;box-shadow:0 0 0 1px #ffd56e55,0 18px 40px -22px #000;background:linear-gradient(180deg,rgb(255 213 110 / .1),var(--card) 40%)}
.talk-panel h2{color:#ffd56e}
.talk-options{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.talk-options small{color:var(--muted);font-style:italic}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.18", "Versão 3.19")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
