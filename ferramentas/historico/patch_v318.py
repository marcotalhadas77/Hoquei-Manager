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

once("'<section class=\"panel opp-panel\">'+opponentHeader(live)+opponentLineup(live)+'</section>'",
     "'<section class=\"panel opp-panel live-team-panel\">'+opponentHeader(live)+opponentCards(live)+'</section>'", "opp")

JS = r"""
// ===== V3.18 · Adversário no mesmo estilo de «A tua equipa» =====
function opponentCards(live){
  const team=live.home===state.team?live.away:live.home,day=fixtureDay(live);
  const active=activeFive(live,team);
  const squadIds=[...new Set([...live.opponent,...live.opponentCalled])];
  const bench=squadIds.filter(id=>!active.includes(id));
  const keepers=squadIds.filter(id=>state.players[id].role==='GR').length;
  const status=(p,id)=>isExpelled(live,id)?'Expulso':injuredOn(p,day)?'Lesionado':isSuspended(live,id)?'Suspenso':active.includes(id)?'Em pista':'Banco';
  const courtCard=id=>{
    const p=state.players[id],s=status(p,id),flag=s==='Em pista'?'':s;
    return '<div class="court-card opp-card'+(flag?' flagged':'')+'"><div class="court-top"><span class="role-pill">'+roles[p.role]+'</span>'+
      '<span class="lvl-pill" title="Nível">'+scale20(p.rating)+'/20</span></div><strong>'+esc(p.name)+'</strong>'+
      '<small>'+Math.round(p.fitness)+'% de energia'+(returningOn(p,day)?' · Regresso gradual':'')+(flag?' · '+flag:'')+'</small>'+energyBar(p.fitness)+
      '<small class="opp-extra">Livres diretos '+scale20(p.directFreeHit)+'/20 · '+(p.goals??0)+' golos na época</small></div>';
  };
  const benchCard=id=>{
    const p=state.players[id],s=status(p,id);
    return '<div class="bench-card'+(s==='Banco'?'':' flagged')+'"><div><strong>'+esc(p.name)+'</strong><small>'+roles[p.role]+(s==='Banco'?'':' · '+s)+'</small></div>'+
      '<b>'+Math.round(p.fitness)+'%</b>'+energyBar(p.fitness)+'</div>';
  };
  const changes=live.events.filter(e=>e.type==='sub'&&e.team===team);
  return '<h2>Jogadores em pista</h2><p>'+squadIds.length+' / 10 convocados · '+keepers+' / 2 GR · '+active.length+' em pista</p>'+
    '<div class="grid"><div>'+active.map(courtCard).join('')+'</div>'+
    '<div><h3>Banco</h3>'+(bench.length?'<div class="bench-list">'+bench.map(benchCard).join('')+'</div>':'<p>Sem jogadores no banco.</p>')+'</div></div>'+
    (changes.length?'<h3 class="opp-subs-title">Substituições do adversário</h3><div class="opp-subs">'+changes.slice().reverse().map(e=>
      '<div class="bench-card"><div><strong>'+e.minute+'′</strong><small>Sai '+reportName(e.out)+(Number.isFinite(e.outEnergy)?' ('+e.outEnergy+'%)':'')+
      ' · Entra '+reportName(e.in)+(Number.isFinite(e.inEnergy)?' ('+e.inEnergy+'%)':'')+'</small></div></div>').join('')+'</div>':'');
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.18 · Adversário em cartões ===== */
.opp-panel .opp-head{margin-bottom:16px}
.opp-card{border-color:color-mix(in srgb,#ffd39b 35%,var(--line))}
.lvl-pill{font-size:.75rem;font-weight:800;padding:2px 8px;border-radius:99px;background:#ffd39b26;color:#ffd39b}
.opp-extra{color:var(--muted);font-size:.78rem}
.opp-subs-title{margin-top:18px}
.opp-subs{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px}
.bench-card.flagged{opacity:.6}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.17", "Versão 3.18")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
