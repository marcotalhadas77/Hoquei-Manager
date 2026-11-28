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

# ---------- Botão Voltar ao Gabinete no cabeçalho ----------
once('<button id="saveGame" hidden>Gravar jogo</button>',
     '<button id="saveGame" hidden>Gravar jogo</button><button id="closeSummary" class="primary" hidden>Voltar ao Gabinete</button>', "hdr")
once("  $('saveGame').hidden=!state||titleOpen||careerMenuOpen;\n",
     "  $('saveGame').hidden=!state||titleOpen||careerMenuOpen;\n"
     "  $('closeSummary').hidden=!state?.matchSummary||titleOpen||careerMenuOpen;\n"
     "  if(state?.matchSummary)$('closeSummary').textContent=state.match?'Ir para o próximo jogo':'Voltar ao Gabinete';\n", "hdr-vis")
once("$('saveGame').onclick=()=>{void saveNow();};",
     "$('saveGame').onclick=()=>{void saveNow();};\n"
     "$('closeSummary').onclick=()=>{if(!state?.matchSummary)return;recordMatchReaction(state.matchSummary);state.matchSummary=null;tab=tabs[0];commit();scrollTo(0,0);};", "hdr-click")
once("<button class=\"primary\" data-act=\"close-summary\">'+(state.match?'Ir para o próximo jogo':'Voltar ao Gabinete')+'</button></section>'",
     "</section>'", "summary-btn")

# ---------- Fim do tempo regulamentar: prolongamento / penáltis ----------
once("  }else if(live.minute===matchLength&&!live.actionQueue?.length)finishLive();\n  else if(atHalfTime(live)){",
     "  }else if(live.minute===matchLength&&!live.actionQueue?.length)endOfRegulation(live);\n  else if(atHalfTime(live)){", "resume")
once("function resolveChance(zone,quiet=false){\n  const live=state.match,chance=live?.pendingChance;",
     "function resolveChance(zone,quiet=false){\n  if(state.match?.et?.pending||state.match?.so?.pending)return tieShot(zone);\n  const live=state.match,chance=live?.pendingChance;", "hook")
once("  const title=attacking?'Oportunidade de golo':'Remate adversário';",
     "  const title=chance.title??(attacking?'Oportunidade de golo':'Remate adversário');", "title")
once("    activeMatchPanel='main';\n  }\n  if(atHalfTime(live)",
     "    activeMatchPanel='main';\n  }\n  if(live.so)return soView(live);\n  if(live.et)return etView(live);\n  if(atHalfTime(live)", "view")
once("    const extra=[poisson(.6),poisson(.6)];",
     "    const extra=live?.et?[live.et.a,live.et.b]:[poisson(.6),poisson(.6)];", "extra")
once("  const penalties=shootout(game.home,game.away,live);",
     "  const penalties=live?.so?.done?{winner:live.so.winner,score:[...live.so.score],shots:live.so.shots.map(s=>({team:s.team,name:s.name,scored:s.scored}))}:shootout(game.home,game.away,live);", "shootout")
once("  const completed={home,away,a,b,label,round,events,winner,penalties,fouls,shortHanded:live.shortHanded,managedMinutes:live.managedMinutes};",
     "  const completed={home,away,a,b,label,round,events,winner,penalties,fouls,shortHanded:live.shortHanded,managedMinutes:live.managedMinutes};\n"
     "  if(live.et)completed.extraLog=live.et.log;", "completed")
once("    case 'chance-auto':resolveChance(-1);break;",
     "    case 'chance-auto':resolveChance(-1);break;\n"
     "    case 'et-next':etNext();break;\n"
     "    case 'so-taker':soPick(id);break;\n"
     "    case 'so-finish':if(state.match?.so?.done)finishLive();break;", "clicks")

JS = r"""
// ===== V3.42 · Prolongamento e penáltis jogados =====
const etLength=10;
function firstLegOf(live){
  if(live.firstLeg===undefined)return null;
  const cup=[...(state.clubCups??[]),...domesticCupEditions()].find(c=>c.label===live.label);
  return cup?.games?.find(g=>g.round===live.firstLeg&&g.home===live.away&&g.away===live.home)??null;
}
function tieRules(live){
  if(live.slot!==undefined){
    const first=firstLegOf(live);
    return {first,agg:first?[live.a+first.b,live.b+first.a]:[live.a,live.b],
      extra:Boolean(first||live.knockout&&domesticCupEditions().some(c=>c.label===live.label)),
      pens:Boolean(live.knockout||first)};
  }
  return {first:null,agg:[live.a,live.b],extra:false,pens:Boolean(live.knockout)};
}
function endOfRegulation(live){
  const rules=tieRules(live),et=live.et;
  const agg=[rules.agg[0]+(et?.a??0),rules.agg[1]+(et?.b??0)];
  if(agg[0]===agg[1]){
    if(rules.extra&&!et){
      live.et={minute:0,a:0,b:0,log:[],pending:null};
      playSound('whistle');
      scrollTo(0,0);
      return commit('Empate'+(rules.first?' na eliminatória':'')+'. Vamos para prolongamento: duas partes de 5 minutos.');
    }
    if(et&&(et.minute<etLength||et.pending))return commit();
    if(rules.pens&&!live.so){
      live.so={shots:[],score:[0,0],pending:null,last:null,done:false,winner:null};
      soPrepare(live);
      playSound('whistle');
      scrollTo(0,0);
      return commit('Tudo empatado. A decisão vai para os penáltis!');
    }
    if(live.so&&!live.so.done)return commit();
  }
  finishLive();
}
function tieShotChance(live,chance,penalty){
  const team=chance.side==='a'?live.home:live.away,attacking=team===state.team;
  const shooter=state.players[chance.shooter],keeper=state.players[chance.keeper];
  const s=skillValues(shooter),g=skillValues(keeper),gk=average([g.reflexes,g.oneOnOne]);
  const quality=penalty?(penaltySkill(shooter)-gk)*.023:(average([s.finishing,s.shooting])-gk)*.023+(shooter.fitness-keeper.fitness)*.0018;
  return {team,attacking,shooter,keeper,quality};
}
function positioningBonus(zone,chance,attacking){
  if(zone===-1)return 0;
  return attacking?(zone===chance.zone?-.36:.14):(zone===chance.zone?-.42:.14);
}
function etNext(){
  const live=state.match,et=live?.et;
  if(!et||et.pending)return;
  if(et.minute>=etLength)return endOfRegulation(live);
  while(et.minute<etLength){
    et.minute++;
    for(const id of [...activeFive(live,live.home),...activeFive(live,live.away)]){
      const p=state.players[id];
      if(p)p.fitness=Math.max(5,p.fitness-.8);
    }
    for(const side of Math.random()<.5?['a','b']:['b','a']){
      const team=side==='a'?live.home:live.away,defend=side==='a'?live.away:live.home;
      const skaters=activeFive(live,team).slice(1).map(id=>state.players[id]).filter(Boolean);
      const keeper=state.players[activeFive(live,defend)[0]];
      if(!skaters.length||!keeper)continue;
      if(Math.random()>.075*(.7+average(skaters.map(p=>p.fitness))/250))continue;
      const chance=makeChance(side,scorerFrom(skaters),keeper);
      if(Math.random()<.6){
        chance.title=team===state.team?'Oportunidade no prolongamento':'Remate adversário no prolongamento';
        et.pending=chance;
        commit('Jogada de perigo no prolongamento!');
        return $('chanceTitle')?.focus();
      }
      if(etShot(live,chance,-1))return commit('Golo no prolongamento!');
    }
    if(et.minute===etLength/2)return commit('Intervalo do prolongamento.');
  }
  commit('Fim do prolongamento.');
}
function etShot(live,chance,zone){
  const et=live.et,c=tieShotChance(live,chance,false);
  const goal=chance.roll<Math.max(.08,Math.min(.9,.6+c.quality+positioningBonus(zone,chance,c.attacking)));
  if(goal)et[chance.side]++;
  et.log.push({minute:matchLength+et.minute,team:c.team,name:c.shooter.name,keeper:c.keeper.name,scored:goal});
  playSound(goal?'goal':'save');
  return goal;
}
function tieShot(zone){
  const live=state.match;
  if(![-1,0,1,2].includes(zone))return;
  if(live.et?.pending){
    const chance=live.et.pending;
    live.et.pending=null;
    const goal=etShot(live,chance,zone);
    return commit(goal?'Golo no prolongamento!':'Defesa do guarda-redes.');
  }
  if(live.so?.pending)soShot(live,zone);
}
function soKeeper(live,team){
  const own=team===state.team,first=state.players[(own?live.five:live.opponent)[0]];
  if(first?.role==='GR'&&!isExpelled(live,first.id))return first;
  return (own?live.called:live.opponentCalled).map(id=>state.players[id]).find(p=>p?.role==='GR'&&!isExpelled(live,p.id))??first;
}
function soTakers(live,team){
  const called=(team===state.team?live.called:live.opponentCalled).map(id=>state.players[id]);
  const list=called.filter(p=>p&&p.role!=='GR'&&!isExpelled(live,p.id)&&canEnterLive(p,live));
  return list.length?list:activeFive(live,team).slice(1).map(id=>state.players[id]).filter(Boolean);
}
function soKicks(live,id){return live.so.shots.filter(s=>s.id===id).length;}
function soAllowed(live,team){
  const takers=soTakers(live,team),min=Math.min(...takers.map(p=>soKicks(live,p.id)));
  return takers.map(p=>({p,ok:soKicks(live,p.id)===min}));
}
function soTurn(live){
  const side=live.so.shots.length%2===0?'a':'b';
  return {side,team:side==='a'?live.home:live.away};
}
function soPrepare(live){
  const so=live.so;
  if(so.done)return;
  const {side,team}=soTurn(live);
  if(team===state.team){so.pending=null;return;}
  const options=soAllowed(live,team).filter(x=>x.ok).map(x=>x.p).sort((a,b)=>penaltySkill(b)-penaltySkill(a)||a.id-b.id);
  const taker=options[0];
  so.pending=Object.assign(makeChance(side,taker,soKeeper(live,state.team)),{title:'Penálti de '+club(team)+' · '+(so.shots.length+2>>1)+'.º'});
}
function soPick(id){
  const live=state.match,so=live?.so;
  if(!so||so.done||so.pending)return;
  const {side,team}=soTurn(live);
  if(team!==state.team)return;
  const pick=soAllowed(live,team).find(x=>x.p.id===id&&x.ok);
  if(!pick)return;
  const rival=team===live.home?live.away:live.home;
  so.pending=Object.assign(makeChance(side,pick.p,soKeeper(live,rival)),{title:'Penálti · '+pick.p.name});
  commit('Marcador escolhido: '+pick.p.name+'.');
  $('chanceTitle')?.focus();
}
function soDecided(so){
  const n=[0,0],g=so.score;
  so.shots.forEach((_,i)=>n[i%2]++);
  if(n[0]<=5&&n[1]<=5&&!(n[0]===5&&n[1]===5))return g[0]+(5-n[0])<g[1]||g[1]+(5-n[1])<g[0];
  return n[0]===n[1]&&g[0]!==g[1];
}
function soShot(live,zone){
  const so=live.so,chance=so.pending,c=tieShotChance(live,chance,true);
  so.pending=null;
  const scored=chance.roll<Math.max(.1,Math.min(.93,.64+c.quality+positioningBonus(zone,chance,c.attacking)));
  const shot={team:c.team,id:c.shooter.id,name:c.shooter.name,keeper:c.keeper.name,scored};
  so.shots.push(shot);
  if(scored)so.score[chance.side==='a'?0:1]++;
  so.last=shot;
  playSound(scored?'goal':'save');
  if(soDecided(so)){
    so.done=true;
    so.winner=so.score[0]>so.score[1]?live.home:live.away;
    playSound('whistle');
    return commit(club(so.winner)+' vence nos penáltis por '+Math.max(...so.score)+'–'+Math.min(...so.score)+'.');
  }
  soPrepare(live);
  commit(scored?'Golo de '+shot.name+'.':'Falhou '+shot.name+'.');
  if(so.pending)$('chanceTitle')?.focus();
}
function soDots(live,side){
  const shots=live.so.shots.filter((_,i)=>i%2===(side==='a'?0:1));
  const slots=Math.max(5,shots.length);
  return '<span class="so-dots" aria-label="Penáltis">'+Array.from({length:slots},(_,i)=>{
    const s=shots[i];
    return '<i class="so-dot'+(s?s.scored?' in':' out':'')+'" title="'+(s?esc(s.name)+(s.scored?' · golo':' · falhou'):'Por marcar')+'"></i>';
  }).join('')+'</span>';
}
function tieBoard(live){
  const rules=tieRules(live),et=live.et,so=live.so;
  const goals=[live.a+(et?.a??0),live.b+(et?.b??0)];
  const phase=so?(so.done?'Penáltis · terminado':'Desempate por penáltis'):
    et.minute>=etLength?'Fim do prolongamento':'Prolongamento · '+(matchLength+et.minute)+'′ · '+(et.minute<etLength/2||et.minute===etLength/2&&!et.pending?'1.ª':'2.ª')+' parte';
  const notes=['Tempo regulamentar '+live.a+'–'+live.b];
  if(et)notes.push('Prolongamento '+et.a+'–'+et.b);
  if(rules.first)notes.push('Agregado '+(rules.agg[0]+(et?.a??0))+'–'+(rules.agg[1]+(et?.b??0)));
  const team=(id,side)=>'<div class="tb-team'+(side==='b'?' away':'')+'">'+crestBadge(id,60)+'<div><strong>'+esc(club(id))+'</strong>'+(so?soDots(live,side):'')+'</div></div>';
  return '<section class="panel tb-board">'+team(live.home,'a')+
    '<div class="tb-score"><span class="tb-phase">'+phase+'</span><b>'+goals[0]+' – '+goals[1]+'</b>'+
    (so?'<em>Penáltis '+so.score[0]+' – '+so.score[1]+'</em>':'')+'<small>'+notes.join(' · ')+'</small></div>'+team(live.away,'b')+'</section>';
}
function etView(live){
  const et=live.et;
  const label=et.minute>=etLength?'Terminar prolongamento':et.minute===0?'Começar o prolongamento':et.minute===etLength/2?'Começar a 2.ª parte':'Próximo lance';
  const log=et.log.length?'<ul class="tb-log">'+et.log.map(e=>'<li class="'+(e.scored?'goal':'save')+'"><b>'+e.minute+'′</b>'+crestBadge(e.team,24)+
    '<span>'+(e.scored?'Golo de '+esc(e.name)+'!':'Defesa de '+esc(e.keeper)+' ao remate de '+esc(e.name))+'</span></li>').join('')+'</ul>':
    '<p class="tb-empty">Ainda sem lances de perigo no prolongamento.</p>';
  return '<div class="match-screen tb-screen">'+tieBoard(live)+(et.pending?chancePanel(et.pending):'')+
    '<section class="panel tb-panel"><div class="tb-head"><h2>Prolongamento</h2><div class="tb-clock" aria-label="Tempo do prolongamento"><span style="width:'+(et.minute/etLength*100)+'%"></span></div>'+
    (et.pending?'':'<button class="primary tb-next" data-act="et-next">'+label+'</button>')+'</div>'+log+'</section></div>';
}
function soView(live){
  const so=live.so;
  const last=so.last?'<div class="so-last '+(so.last.scored?'in':'out')+'">'+crestBadge(so.last.team,30)+'<strong>'+
    (so.last.scored?'Golo! '+esc(so.last.name)+' não falha.':'Falhou! '+esc(so.last.name)+' · defesa de '+esc(so.last.keeper)+'.')+'</strong></div>':'';
  let body;
  if(so.done){
    const mine=so.winner===state.team;
    body='<section class="panel so-done'+(mine?' mine':'')+'">'+crestBadge(so.winner,64)+'<div><span class="trophy-tag">'+(mine?'Vitória nos penáltis!':'Derrota nos penáltis')+'</span><h2>'+esc(club(so.winner))+' vence nos penáltis</h2><p>'+so.score[0]+' – '+so.score[1]+'</p></div>'+
      '<button class="primary" data-act="so-finish">Terminar jogo</button></section>';
  }else if(so.pending)body=chancePanel(so.pending);
  else{
    const {team}=soTurn(live),n=(so.shots.length>>1)+1;
    body='<section class="panel so-pick"><h2 tabindex="-1" id="chanceTitle">Escolhe quem marca o '+n+'.º penálti</h2>'+
      '<p class="tb-empty">'+(n>5?'Morte súbita: quem falhar pode perder a eliminatória.':'Cinco penáltis para cada lado. Ninguém repete antes de todos terem marcado.')+'</p><div class="so-takers">'+
      soAllowed(live,team).sort((a,b)=>Number(b.ok)-Number(a.ok)||penaltySkill(b.p)-penaltySkill(a.p)).map(({p,ok})=>{
        const done=so.shots.filter(s=>s.id===p.id);
        return '<button class="so-taker" data-act="so-taker" data-id="'+p.id+'"'+(ok?'':' disabled')+'><strong>'+esc(p.name)+'</strong>'+
          '<small>'+roles[p.role]+' · Penáltis '+Math.round(penaltySkill(p))+'/20 · '+Math.round(p.fitness)+'%</small>'+
          (done.length?'<span class="so-history">'+done.map(s=>'<i class="so-dot '+(s.scored?'in':'out')+'"></i>').join('')+'</span>':'')+'</button>';
      }).join('')+'</div></section>';
  }
  return '<div class="match-screen tb-screen">'+tieBoard(live)+last+body+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.42 · Prolongamento e penáltis ===== */
#closeSummary{white-space:nowrap}
.tb-screen{display:grid;gap:14px}
.tb-screen>.panel{margin:0}
.tb-board{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:20px;padding:22px 26px}
.tb-team{display:flex;align-items:center;gap:14px;min-width:0}
.tb-team.away{flex-direction:row-reverse;text-align:right}
.tb-team>div{display:grid;gap:8px;min-width:0}
.tb-team strong{font-size:1.3rem}
.tb-score{display:grid;gap:4px;text-align:center}
.tb-phase{font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#ffd56e}
.tb-score b{font-size:clamp(2.4rem,5vw,3.6rem);line-height:1.05;font-variant-numeric:tabular-nums}
.tb-score em{font-style:normal;font-weight:800;color:#ffd56e;font-size:1.1rem}
.tb-score small{color:var(--muted)}
.so-dots{display:flex;gap:6px;flex-wrap:wrap}
.tb-team.away .so-dots{justify-content:flex-end}
.so-dot{display:inline-block;width:15px;height:15px;border-radius:50%;border:2px solid #ffffff55;font-style:normal}
.so-dot.in{background:#3ddc84;border-color:#3ddc84}
.so-dot.out{background:#ff5a5f;border-color:#ff5a5f}
.tb-head{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.tb-head h2{margin:0}
.tb-clock{flex:1;min-width:160px;height:8px;border-radius:99px;background:#ffffff1a;overflow:hidden}
.tb-clock span{display:block;height:100%;background:#ffd56e;transition:width .3s}
.tb-next{padding:12px 22px;font-size:1rem}
.tb-log{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:6px}
.tb-log li{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:10px;background:#ffffff0d}
.tb-log li.goal{background:rgb(255 213 110 / .16)}
.tb-log b{min-width:34px;font-variant-numeric:tabular-nums}
.tb-empty{color:var(--muted);margin:10px 0 0}
.so-pick h2{margin:0}
.so-takers{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:14px}
.so-taker{display:grid;gap:4px;text-align:left;padding:12px 14px}
.so-taker small{color:var(--muted);font-weight:600}
.so-taker:disabled{opacity:.38;cursor:not-allowed}
.so-history{display:flex;gap:4px}
.so-history .so-dot{width:11px;height:11px}
.so-last{display:flex;align-items:center;gap:12px;padding:12px 18px;border-radius:12px;font-size:1.05rem}
.so-last.in{background:rgb(61 220 132 / .14);border:1px solid #3ddc8466}
.so-last.out{background:rgb(255 90 95 / .14);border:1px solid #ff5a5f66}
.so-done{display:flex;align-items:center;gap:20px;flex-wrap:wrap;border:1px solid var(--line-strong)}
.so-done.mine{border-color:#ffd56e;background:linear-gradient(120deg,rgb(255 213 110 / .18),var(--card) 60%)}
.so-done>div{flex:1;min-width:200px}
.so-done h2{margin:.2rem 0}
.so-done p{margin:0;font-size:1.7rem;font-weight:800;font-variant-numeric:tabular-nums}
.so-done button{padding:12px 22px;font-size:1rem}
@media(max-width:800px){.tb-board{grid-template-columns:1fr}.tb-team.away{flex-direction:row;text-align:left}.tb-team.away .so-dots{justify-content:flex-start}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.41", "Versão 3.42")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
