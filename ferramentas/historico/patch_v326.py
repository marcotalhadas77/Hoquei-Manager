import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

def replace_function(name, body):
    global html
    m = re.search(r"function " + name + r"\(.*?\n\}\n", html, re.S)
    if not m:
        raise SystemExit("function " + name)
    html = html[:m.start()] + body.strip("\n") + "\n" + html[m.end():]

# ---------- Sem «Simular até ao fim» nem «Modo rápido» ----------
once("""  const advanceButtons=live.pendingDirect||live.pendingChance?'':'<div class="actions"><button class="primary" data-act="live-action">Próxima ação</button><button data-act="live-step" data-id="'+size+'">'+(live.minute<25||size===0?'Ir para o intervalo':'Simular até ao fim')+'</button><button data-act="live-quick">Modo rápido</button></div>'+quickMatchPanel();""",
     """  const advanceButtons=live.pendingDirect||live.pendingChance?'':'<div class="actions"><button class="primary" data-act="live-action">Próxima ação</button>'+
    (live.minute<matchLength/2&&size>0?'<button data-act="live-step" data-id="'+size+'">Ir para o intervalo</button>':'')+'</div>'+
    '<p class="key-hint">Atalho: tecla Espaço para a próxima ação.</p>';""", "advance")

# ---------- Fichas de jogo ----------
once("const matchPanels={team:'A tua equipa',tactics:'Tática',opponent:'Adversário',feed:'Jogada a jogada'}",
     "const matchPanels={team:'A tua equipa',tactics:'Tática',opponent:'Adversário',sheets:'Fichas de jogo',feed:'Jogada a jogada'}", "panels")
once("activeMatchPanel==='opponent'?'<section class=\"panel opp-panel live-team-panel\">'+opponentHeader(live)+opponentCards(live)+'</section>':",
     "activeMatchPanel==='opponent'?'<section class=\"panel opp-panel live-team-panel\">'+opponentHeader(live)+opponentCards(live)+'</section>':\n"
     "    activeMatchPanel==='sheets'?teamSheets(live):", "sheets-tab")
once("  state.matchSummary=completed;\n",
     "  completed.sheet={called:[...live.called],opponentCalled:[...live.opponentCalled],openingFive:[...(live.openingFive??[])],five:[...live.five],opponent:[...live.opponent],minute:matchLength};\n"
     "  state.matchSummary=completed;\n", "snapshot")
once("matchBudgetPanel(game,state.team,true)+matchAnalysis(game)+", "matchBudgetPanel(game,state.team,true)+matchAnalysis(game)+(game.sheet?teamSheets(game):'')+", "summary-sheets")

# ---------- Banco técnico: duelo em números nos momentos decisivos ----------
once("advanceButtons+timeoutPanel(live)+courtEnergy(live)+'</div>", "advanceButtons+timeoutPanel(live)+courtEnergy(live)+decisionInsight(live)+'</div>", "bench")

# ---------- Som no placard ----------
once("'<div class=\"bug-clock\"><b>'+formatClock((final?matchLength:game.minute??0)*60)+'</b><small>'+period+'</small></div>'",
     "'<div class=\"bug-clock\"><b>'+formatClock((final?matchLength:game.minute??0)*60)+'</b><small>'+period+'</small>'+soundToggle()+'</div>'", "sound-btn")

# ---------- Energia em pista com substituição rápida ----------
replace_function("courtEnergy", r"""
function courtEnergy(live){
  if(live.pendingChance||live.pendingDirect)return '';
  const bench=live.called.filter(id=>!live.five.includes(id)&&id!==live.extraAttacker&&canEnterLive(state.players[id],live)&&!isSuspended(live,id)).map(id=>state.players[id]);
  return '<div class="court-energy"><h3>Energia em pista</h3>'+live.five.map((id,i)=>{
    const p=state.players[id];
    if(!p)return '';
    const v=Math.round(p.fitness),locked=isSuspended(live,id)||i===0&&extraSkater(live);
    const sub=v<60&&!locked?bench.filter(q=>(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.fitness-a.fitness)[0]:null;
    const button=sub&&sub.fitness>=p.fitness+10?'<button class="quick-sub" data-act="quick-sub" data-id="'+i+'" data-in="'+sub.id+'">Trocar por '+esc(surname(sub.name))+' · '+Math.round(sub.fitness)+'%</button>':'';
    return '<div class="ce-row"><span>'+esc(surname(p.name))+'<small>'+roles[p.role]+'</small></span><b class="'+(v<50?'low':v<70?'mid':'')+'">'+v+'%</b>'+energyBar(p.fitness)+button+'</div>';
  }).join('')+'<small>Abaixo de 50% o rendimento cai. O botão «Trocar» sugere o suplente mais fresco da mesma posição.</small></div>';
}
""")

once("    case 'chance-auto':resolveChance(-1);break;",
     "    case 'chance-auto':resolveChance(-1);break;\n"
     "    case 'quick-sub':{\n"
     "      const live=state.match,inId=Number(button.dataset.in),outgoing=state.players[live?.five[id]],incoming=state.players[inId];\n"
     "      if(!live||live.pendingChance||live.pendingDirect||inId===live.extraAttacker||id===0&&extraSkater(live)||!live.called.includes(inId)||!outgoing||!incoming||\n"
     "        !canEnterLive(incoming,live)||isSuspended(live,outgoing.id)||isSuspended(live,inId)||(incoming.role==='GR')!==(outgoing.role==='GR')||live.five.includes(inId))break;\n"
     "      substituteLive(live,live.five,id,incoming);\n"
     "      commit('Substituição: sai '+outgoing.name+', entra '+incoming.name+'.');break;\n"
     "    }\n"
     "    case 'sound-toggle':setSound(!soundEnabled());render();if(soundEnabled())playSound('whistle');break;", "handlers")

# ---------- Sons e teclado ligados ao render ----------
once("  renderView();\n", "  renderView();\n  soundHook();\n", "sound-hook")

JS = r"""
// ===== V3.26 · Fichas de jogo, substituição rápida, teclado, sons e duelo em números =====
function sheetData(g){
  const s=g.sheet??g;
  return {called:s.called,opponentCalled:s.opponentCalled,openingFive:s.openingFive,five:s.five,opponent:s.opponent,minute:s.minute??g.minute,events:g.events,home:g.home,away:g.away};
}
function teamSheets(g){
  const d=sheetData(g);
  if(!Array.isArray(d.called)||!Array.isArray(d.opponentCalled))return '';
  const roleShort={GR:'GR',DefesaMedio:'DM',Avancado:'AV'};
  const sheet=team=>{
    const own=team===state.team,called=own?d.called:d.opponentCalled,current=own?d.five:d.opponent;
    const idBy=name=>called.find(id=>state.players[id]?.name===name);
    const subs=d.events.filter(e=>e.type==='sub'&&e.team===team).sort((a,b)=>a.minute-b.minute);
    let opening=own&&d.openingFive?.length?[...d.openingFive]:null;
    if(!opening){
      opening=[...current];
      for(const e of [...subs].reverse()){const k=opening.indexOf(idBy(e.in)),out=idBy(e.out);if(k>=0&&out!=null)opening[k]=out;}
    }
    const halves=new Map(),on=new Map(opening.map(id=>[id,0]));
    const mark=(id,from,to)=>{if(id==null)return;const s=halves.get(id)??new Set();if(from<matchLength/2)s.add(1);if(to>matchLength/2)s.add(2);halves.set(id,s);};
    for(const e of subs){
      const out=idBy(e.out),inn=idBy(e.in);
      if(on.has(out)){mark(out,on.get(out),Math.max(e.minute,on.get(out)+.01));on.delete(out);}
      if(inn!=null)on.set(inn,e.minute);
    }
    const end=d.minute??matchLength;
    for(const [id,from] of on)mark(id,from,Math.max(end,from+.01));
    const order=[...opening,...called.filter(id=>!opening.includes(id))];
    const ev=d.events.filter(e=>e.team===team);
    const captain=own&&state.match===g?captainInPlay(g)?.id:null;
    const rows=order.map(id=>{
      const p=state.players[id];
      if(!p)return '';
      const cards=ev.filter(e=>e.type==='card'&&(e.playerId===id||e.name===p.name)).map(e=>'<i class="sh-card '+esc(e.color)+'" title="Cartão '+({yellow:'amarelo',blue:'azul',red:'vermelho'}[e.color]??'')+' · '+e.minute+'′"></i>').join('');
      const h=halves.get(id);
      const played=h&&h.size?[1,2].filter(x=>h.has(x)).map(x=>'<i class="sh-half" title="'+x+'.ª parte">'+x+'</i>').join(''):'<i class="sh-half none" title="Não jogou">–</i>';
      const goals=ev.filter(e=>e.type==='goal'&&e.name===p.name),assists=ev.filter(e=>e.type==='goal'&&e.assist===p.name);
      const directs=ev.filter(e=>e.type==='direct'&&e.name===p.name);
      const icons=goals.map(e=>'<i class="sh-ball'+(e.direct?' ld':'')+'" title="Golo · '+e.minute+'′'+(e.direct?' · livre direto':'')+'"></i>').join('')+
        assists.map(e=>'<i class="sh-ass" title="Assistência · '+e.minute+'′">A</i>').join('');
      const ld=directs.map(e=>'<i class="sh-bp '+(e.scored?'ok':'miss')+'" title="Livre direto '+(e.scored?'marcado':'falhado')+' · '+e.minute+'′">L</i>').join('');
      return '<tr'+(opening.includes(id)?' class="starter"':'')+'><td>'+cards+'</td><td class="sh-play">'+played+'</td><td><span class="role-pill">'+(roleShort[p.role]??'')+'</span></td>'+
        '<td><strong>'+esc(p.name)+'</strong>'+(id===captain?' <small>(C)</small>':'')+'</td><td class="sh-count">'+(goals.length?goals.length:'')+'</td><td class="sh-icons">'+icons+'</td><td>'+ld+'</td></tr>';
    }).join('');
    const coach=own?'Treinador · tu':'Treinador · estilo '+opponentProfile(team).label.toLowerCase();
    return '<section class="panel sheet"><header class="sheet-head">'+crestBadge(team,28)+'<strong>'+esc(club(team))+'</strong><small>5 inicial em destaque · '+called.length+' convocados</small></header>'+
      '<div class="scroll"><table class="sheet-table"><thead><tr><th>Cart.</th><th>Jog.</th><th>Pos.</th><th>Jogador</th><th colspan="2">Golos</th><th>LD</th></tr></thead><tbody>'+rows+
      '<tr class="coach"><td></td><td class="sh-play"><i class="sh-half coach-t">T</i></td><td></td><td colspan="4"><em>'+esc(coach)+'</em></td></tr></tbody></table></div></section>';
  };
  return '<div class="sheets-grid">'+sheet(d.home)+sheet(d.away)+'</div>';
}
function decisionInsight(live){
  const c=live.pendingChance,d=live.pendingDirect;
  if(!c&&!d)return '';
  const ev=live.events,shotTypes=['goal','chance','miss','direct'];
  let rows,action;
  if(c){
    const shooter=state.players[c.shooter],keeper=state.players[c.keeper];
    const attackTeam=c.side==='a'?live.home:live.away;
    const goals=ev.filter(e=>e.type==='goal'&&e.name===shooter.name).length;
    const shots=ev.filter(e=>e.name===shooter.name&&shotTypes.includes(e.type)).length;
    const saves=ev.filter(e=>e.keeper===keeper.name&&(e.type==='chance'||e.type==='direct'&&!e.scored)).length;
    const teamShots=ev.filter(e=>e.team===attackTeam&&shotTypes.includes(e.type)&&!(e.type==='goal'&&e.direct)).length;
    const teamGoals=ev.filter(e=>e.team===attackTeam&&e.type==='goal').length;
    rows=[[surname(shooter.name)+' neste jogo',goals+(goals===1?' golo':' golos')+' em '+shots+(shots===1?' remate':' remates')],
      [surname(shooter.name)+' na época',(shooter.goals??0)+' golos'],
      ['Defesas de '+surname(keeper.name)+' neste jogo',String(saves)],
      ['Eficácia de '+club(attackTeam),teamShots?Math.round(100*teamGoals/teamShots)+'%':'—']];
    action=attackTeam===state.team?'rematar':'mergulhar';
  }else{
    const keeper=state.players[live.opponent[0]];
    const mine=ev.filter(e=>e.type==='direct'&&e.team===state.team);
    const stops=ev.filter(e=>e.type==='direct'&&!e.scored&&e.keeper===keeper.name).length;
    rows=[['Livres diretos da tua equipa',mine.filter(e=>e.scored).length+' marcados em '+mine.length],
      ['Defesas de livre de '+surname(keeper.name),String(stops)],
      ['Especialidade do guarda-redes',skillValues(keeper).directStops+'/20']];
    action='bater com o recomendado';
  }
  return '<div class="insight-box"><h3>Duelo em números</h3>'+rows.map(([k,v])=>'<div class="insight-row"><span>'+esc(k)+'</span><b>'+esc(v)+'</b></div>').join('')+
    '<small>Tecla Espaço ou Enter para '+action+'.</small></div>';
}
// Sons (desligados por defeito; preferência guardada só neste computador)
let audioCtx=null,soundMatchKey=null,soundEventCount=0,soundHalfKey=null;
function soundEnabled(){try{return localStorage.getItem('hoquei-manager-sound')==='1';}catch{return false;}}
function setSound(on){try{localStorage.setItem('hoquei-manager-sound',on?'1':'0');}catch{}}
function soundToggle(){
  const on=soundEnabled();
  return '<button class="sound-toggle" data-act="sound-toggle" aria-pressed="'+on+'" title="'+(on?'Desligar':'Ligar')+' os sons do jogo">'+(on?'Som ligado':'Som desligado')+'</button>';
}
function playTone(ctx,freq,start,duration,type,volume){
  const osc=ctx.createOscillator(),gain=ctx.createGain();
  osc.type=type;osc.frequency.value=freq;
  gain.gain.setValueAtTime(0,start);gain.gain.linearRampToValueAtTime(volume,start+.015);gain.gain.exponentialRampToValueAtTime(.0001,start+duration);
  osc.connect(gain).connect(ctx.destination);osc.start(start);osc.stop(start+duration+.05);
  return osc;
}
function playNoise(ctx,start,duration,volume,frequency){
  const buffer=ctx.createBuffer(1,Math.floor(ctx.sampleRate*duration),ctx.sampleRate),data=buffer.getChannelData(0);
  for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
  const source=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain();
  source.buffer=buffer;filter.type='bandpass';filter.frequency.value=frequency;
  gain.gain.setValueAtTime(0,start);gain.gain.linearRampToValueAtTime(volume,start+.18);gain.gain.exponentialRampToValueAtTime(.0001,start+duration);
  source.connect(filter).connect(gain).connect(ctx.destination);source.start(start);source.stop(start+duration);
}
function playSound(kind){
  if(!soundEnabled())return;
  try{
    audioCtx??=new (globalThis.AudioContext||globalThis.webkitAudioContext)();
    if(audioCtx.state==='suspended')audioCtx.resume();
    const t=audioCtx.currentTime+.02;
    if(kind==='whistle')for(const [offset,length] of [[0,.16],[.22,.55]]){
      const osc=playTone(audioCtx,2900,t+offset,length,'sine',.1);
      const lfo=audioCtx.createOscillator(),depth=audioCtx.createGain();
      lfo.frequency.value=36;depth.gain.value=150;lfo.connect(depth).connect(osc.frequency);lfo.start(t+offset);lfo.stop(t+offset+length);
    }
    if(kind==='goal'){[392,494,587,784].forEach((f,i)=>playTone(audioCtx,f,t+i*.09,.7,'sawtooth',.04));playNoise(audioCtx,t,2.4,.3,900);}
    if(kind==='save'){playNoise(audioCtx,t,.28,.35,320);playTone(audioCtx,150,t,.22,'sine',.18);}
  }catch{}
}
function soundHook(){
  const live=state?.match;
  if(live&&!titleOpen){
    const key=[live.home,live.away,live.label,live.round].join('|');
    if(soundMatchKey!==key){soundMatchKey=key;soundEventCount=live.events.length;if(live.minute===0&&!live.events.length)playSound('whistle');return;}
    const fresh=live.events.slice(soundEventCount);
    soundEventCount=live.events.length;
    if(fresh.some(e=>e.type==='goal'))playSound('goal');
    else if(fresh.some(e=>e.type==='chance'||e.type==='direct'&&!e.scored))playSound('save');
    if(atHalfTime(live)&&soundHalfKey!==key){soundHalfKey=key;playSound('whistle');}
  }else if(state?.matchSummary&&soundMatchKey){soundMatchKey=null;playSound('whistle');}
}
// Atalhos de teclado no jogo
document.addEventListener('keydown',event=>{
  if(titleOpen||!state?.match||event.ctrlKey||event.altKey||event.metaKey)return;
  const tag=event.target?.tagName;
  if(['INPUT','SELECT','TEXTAREA','BUTTON'].includes(tag))return;
  if(event.code==='Space'||event.key===' '){
    const target=document.querySelector('.aim-fire')||document.querySelector('.taker-card.best')||document.querySelector('[data-act=live-action]');
    if(target){event.preventDefault();target.click();}
  }else if(event.key==='Enter'){
    const target=document.querySelector('.aim-fire')||document.querySelector('.taker-card.best');
    if(target){event.preventDefault();target.click();}
  }
});
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.26 · Fichas de jogo, substituição rápida, som e duelo em números ===== */
.key-hint{margin:0;font-size:.78rem;color:var(--muted)}
.quick-sub{grid-column:1/-1;justify-self:start;margin-top:2px;padding:5px 10px;font-size:.8rem;border-radius:99px;background:var(--club-wash);border-color:var(--club-glow)}
.insight-box{display:grid;gap:6px;padding:12px;border-radius:12px;background:rgb(255 213 110 / .08);border:1px solid #ffd56e88}
.insight-box h3{margin:0 0 2px;font-size:.9rem;color:#ffd56e}
.insight-row{display:flex;justify-content:space-between;gap:10px;font-size:.88rem;padding:4px 0;border-bottom:1px solid var(--line)}
.insight-row b{font-variant-numeric:tabular-nums;white-space:nowrap}
.insight-box small{color:var(--muted)}
.sound-toggle{margin-top:4px;padding:3px 8px;font-size:.7rem;border-radius:99px;background:#ffffff10;border-color:#ffffff2e}
.sound-toggle[aria-pressed=true]{background:#ffd56e;border-color:#ffd56e;color:#1a1200}
.sheets-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:0 0 16px}
.sheets-grid>.panel{margin:0;padding:0;overflow:hidden}
.sheet-head{display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line)}
.sheet-head strong{text-transform:uppercase;letter-spacing:.02em}
.sheet-head small{margin-left:auto;color:var(--muted);font-size:.75rem}
.sheet-table{width:100%;font-size:.88rem;white-space:nowrap}
.sheet-table th{font-size:.7rem;text-transform:uppercase;letter-spacing:.06em;padding:8px 10px}
.sheet-table td{padding:7px 10px;vertical-align:middle}
.sheet-table tr.starter td{background:rgb(70 165 150 / .12)}
.sheet-table tr.coach td{color:var(--muted)}
.sh-play,.sh-icons{white-space:nowrap}
.sh-play>i+i,.sh-icons>i+i{margin-left:3px}
.sh-half,.sh-ball,.sh-ass,.sh-bp{vertical-align:middle}
.sh-half{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:#ffd56e;color:#1a1200;font-size:.68rem;font-weight:800;font-style:normal}
.sh-half.none{background:#ffffff1a;color:var(--muted)}
.sh-half.coach-t{background:#e8edf4;color:#18202b}
.sh-card{display:inline-block;width:9px;height:13px;border-radius:2px;margin-right:2px}
.sh-card.yellow{background:#ffd56e}.sh-card.blue{background:#4f8df5}.sh-card.red{background:#ff5a5a}
.sh-count{font-weight:800;color:#ff9caa;text-align:right}
.sh-ball{display:inline-block;width:12px;height:12px;border-radius:50%;background:#f4f6f9;box-shadow:inset 0 -2px 0 #0003}
.sh-ball.ld{background:#ffd56e}
.sh-ass,.sh-bp{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;font-size:.62rem;font-weight:800;font-style:normal}
.sh-ass{background:#8bd8ef;color:#0b2a35}
.sh-bp.ok{background:#2f9a5d;color:#fff}.sh-bp.miss{background:#d2443b;color:#fff}
@media(max-width:1100px){.sheets-grid{grid-template-columns:minmax(0,1fr)}}
@media(max-height:820px){.match-bug{padding:10px 16px 8px;gap:8px 14px}.bug-score b{font-size:2.2rem}.match-bug .crest-badge{width:40px!important;height:40px!important}
  .match-screen>.chance-duel{padding:10px 14px}.chance-duel .duel-cards{margin-bottom:6px}.chance-duel .chance-goal.has-keeper{width:min(100%,250px)}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.25", "Versão 3.26")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
