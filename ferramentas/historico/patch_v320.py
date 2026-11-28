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

replace_function("tacticalControls", r"""
function tacticalControls(plan,live=false){
  const match=live?state.match:null;
  const players=match?activeFive(match,state.team).map(id=>state.players[id]):selection(state.team);
  const tint=crestTint(state.team);
  const option=(id,phase)=>'<div class="phase-card"><div class="phase-head"><strong>'+phase.label+'</strong></div>'+
    '<div class="phase-options" role="group" aria-label="'+phase.label+'">'+Object.entries(phase.options).map(([value,label])=>
      '<button data-act="tactic-pick" data-phase="'+id+'" data-value="'+value+'" data-live="'+live+'" aria-pressed="'+(plan[id]===value)+'">'+esc(label)+'</button>').join('')+
    '</div><p class="phase-hint">'+esc(phase.systems?.[plan[id]]?.hint??phase.hint)+'</p></div>';
  return '<div class="tactic-board">'+
    '<div class="tactic-rinks"><figure><figcaption><span>Ataque organizado</span><strong>'+esc(tacticalPhases.organizedAttack.options[plan.organizedAttack])+'</strong></figcaption>'+
      rinkSvg(players,plan,'attack',tint)+'</figure>'+
    '<figure><figcaption><span>Defesa organizada</span><strong>'+esc(tacticalPhases.organizedDefense.options[plan.organizedDefense])+'</strong></figcaption>'+
      rinkSvg(players,plan,'defense',tint)+'</figure></div>'+
    '<div class="tactic-phases"><div class="phase-column"><h3>Com bola</h3>'+option('organizedAttack',tacticalPhases.organizedAttack)+option('attackingTransition',tacticalPhases.attackingTransition)+'</div>'+
    '<div class="phase-column"><h3>Sem bola</h3>'+option('organizedDefense',tacticalPhases.organizedDefense)+option('defensiveTransition',tacticalPhases.defensiveTransition)+'</div></div></div>';
}
""")

replace_function("individualPanel", r"""
function individualPanel(live=null){
  const players=live?activeFive(live,state.team).map(id=>state.players[id]):selection(state.team);
  const rules=live?.instructions??state.instructions?.[state.team]??{};
  const choices=[['','Sem instrução'],...Object.entries(individualRoles)];
  return '<div class="instr-panel"><h3>Instruções individuais</h3><p class="phase-hint">Base protege a transição. Pivô reforça o ataque. Marcação apertada melhora a defesa organizada e aumenta o desgaste.</p>'+
    '<div class="instr-grid">'+players.filter(p=>p.role!=='GR').map(p=>'<div class="phase-card instr-card"><div class="phase-head"><strong>'+esc(p.name)+'</strong>'+
      '<span class="role-pill">'+roles[p.role]+'</span></div>'+energyBar(p.fitness)+'<div class="phase-options">'+choices.map(([value,label])=>
        '<button data-act="instr-pick" data-id="'+p.id+'" data-value="'+value+'" data-live="'+Boolean(live)+'" aria-pressed="'+((rules[p.id]??'')===value)+'">'+label+'</button>').join('')+
      '</div></div>').join('')+'</div></div>';
}
""")

replace_function("closingControls", r"""
function closingControls(live){
  if(live.minute<40)return '';
  const extra=extraSkater(live);
  const eligible=live.called.map(id=>state.players[id]).filter(p=>
    p.role!=='GR'&&!live.five.includes(p.id)&&canEnterLive(p,live));
  const locked=live.pendingChance||live.pendingDirect||servingSuspensions(live,state.team).length;
  return '<section class="panel closing-panel"><div class="duel-head"><h2>Últimos minutos</h2><span class="duel-read"><b>Reta final</b> '+
    (matchLength-live.minute)+' minutos para jogar</span></div><div class="tactic-phases">'+
    '<div class="phase-card"><div class="phase-head"><strong>Abordagem</strong></div><div class="phase-options">'+
      Object.entries(closingPlans).map(([id,p])=>'<button data-act="closing-pick" data-value="'+id+'" aria-pressed="'+((live.closingPlan??'normal')===id)+'">'+esc(p.label)+'</button>').join('')+
    '</div><p class="phase-hint">Gerir a vantagem fecha a defesa. Pressionar arrisca mais no ataque e cansa mais.</p></div>'+
    '<div class="phase-card"><div class="phase-head"><strong>Guarda-redes ou jogador extra</strong></div>'+
      '<select id="extraAttacker" '+(locked?'disabled':'')+'>'+option('','Guarda-redes em pista',extra?.id??'')+eligible.map(p=>option(p.id,p.name,extra?.id)).join('')+'</select>'+
      '<p class="phase-hint">'+(extra?'Baliza aberta · '+esc(extra.name)+' em pista.':'Um jogador extra reforça o ataque e deixa a baliza aberta. O guarda-redes regressa para os livres diretos.')+'</p></div>'+
    '</div></section>';
}
""")

once("""const rinkDefense={
  individual:{spots:[[100,46],[100,154],[160,74],[160,126]],zone:''},
  zone:{spots:[[85,72],[85,128],[135,72],[135,128]],zone:'<rect x="68" y="55" width="86" height="90" rx="10" class="zone-shape"/>'},
  zoneDiamond:{spots:[[78,100],[112,56],[112,144],[150,100]],zone:'<polygon points="64,100 112,40 166,100 112,160" class="zone-shape"/>'},
  mixed:{spots:[[84,72],[84,128],[128,100],[185,100]],zone:'<rect x="68" y="58" width="76" height="84" rx="10" class="zone-shape"/><circle cx="185" cy="100" r="17" class="mark-ring"/>'}
};""", """const rinkDefense={
  individual:{spots:[[108,40],[108,160],[172,68],[172,132]],zone:''},
  zone:{spots:[[90,60],[90,140],[152,60],[152,140]],zone:'<rect x="70" y="42" width="104" height="116" rx="12" class="zone-shape"/>'},
  zoneDiamond:{spots:[[82,100],[124,46],[124,154],[172,100]],zone:'<polygon points="64,100 124,30 192,100 124,170" class="zone-shape"/>'},
  mixed:{spots:[[88,62],[88,138],[140,100],[196,100]],zone:'<rect x="70" y="44" width="92" height="112" rx="12" class="zone-shape"/><circle cx="196" cy="100" r="17" class="mark-ring"/>'},
  mixedTwo:{spots:[[92,70],[92,130],[180,58],[180,142]],zone:'<rect x="70" y="52" width="48" height="96" rx="12" class="zone-shape"/><circle cx="180" cy="58" r="17" class="mark-ring"/><circle cx="180" cy="142" r="17" class="mark-ring"/>'}
};""", "rink-defense")
once("    case 'scout-view':",
     "    case 'tactic-pick':{\n"
     "      const phase=button.dataset.phase,value=button.dataset.value;\n"
     "      if(!Object.hasOwn(tacticalPhases,phase)||!Object.hasOwn(tacticalPhases[phase].options,value))break;\n"
     "      const live=button.dataset.live==='true'?state.match:null;\n"
     "      const plan=live?.tactic??state.tactic;\n"
     "      if(plan[phase]===value)break;\n"
     "      plan[phase]=value;\n"
     "      if(live)live.events.push({type:'phase',minute:live.minute,team:state.team,phase,value});\n"
     "      commit(live?'':'Tática atualizada.');break;\n"
     "    }\n"
     "    case 'instr-pick':{\n"
     "      const value=button.dataset.value,live=button.dataset.live==='true'?state.match:null;\n"
     "      if(state.players[id]?.team!==state.team||state.players[id].role==='GR'||value!==''&&!Object.hasOwn(individualRoles,value))break;\n"
     "      state.instructions??={};\n"
     "      const rules=live?(live.instructions??={}):(state.instructions[state.team]??={});\n"
     "      if(value)rules[id]=value;else delete rules[id];\n"
     "      save();render();break;\n"
     "    }\n"
     "    case 'closing-pick':{\n"
     "      const value=button.dataset.value;\n"
     "      if(!state.match||state.match.minute<40||!Object.hasOwn(closingPlans,value)||state.match.closingPlan===value)break;\n"
     "      state.match.closingPlan=value;\n"
     "      state.match.events.push({type:'closing-plan',minute:state.match.minute,team:state.team,mode:value});\n"
     "      commit();break;\n"
     "    }\n"
     "    case 'scout-view':", "handlers")

CSS = r"""
/* ===== V3.20 · Tática redesenhada ===== */
.tactic-board{display:grid;gap:16px}
.tactic-rinks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.tactic-rinks figure{margin:0;padding:12px;border-radius:14px;background:var(--bg);border:1px solid var(--line-strong);display:grid;gap:8px}
.tactic-rinks figcaption{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap}
.tactic-rinks figcaption span{font-size:.75rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.tactic-rinks figcaption strong{color:var(--club-glow)}
.tactic-phases{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.phase-column{display:grid;gap:10px;align-content:start}
.phase-column h3{margin:0;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.phase-card{display:grid;gap:8px;padding:12px 14px;border-radius:12px;background:var(--bg);border:1px solid var(--line-strong)}
.phase-head{display:flex;justify-content:space-between;align-items:center;gap:8px}
.phase-options{display:flex;flex-wrap:wrap;gap:6px}
.phase-options button{padding:7px 12px;border-radius:99px;font-size:.88rem}
.phase-options button[aria-pressed=true]{background:var(--club);border-color:var(--club);color:var(--club-ink);font-weight:700}
.phase-hint{margin:0;font-size:.85rem;color:var(--muted);line-height:1.45}
.instr-panel{display:grid;gap:8px;margin-top:6px}
.instr-panel h3{margin:6px 0 0}
.instr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.instr-card .energy{grid-column:auto}
.closing-panel{border:1px solid #ffd56e;box-shadow:0 0 0 1px #ffd56e55,0 18px 40px -22px #000;background:linear-gradient(180deg,rgb(255 213 110 / .1),var(--card) 40%)}
.closing-panel h2{color:#ffd56e}
.closing-panel select{width:100%}
.match-tactics>h2{margin-bottom:12px}
@media(max-width:900px){.tactic-rinks,.tactic-phases{grid-template-columns:minmax(0,1fr)}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.19", "Versão 3.20")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
