import pathlib, re, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
m=re.search(r"matchBudgetPanel\(game,state\.team,true\)\+matchAnalysis\(game\)\+\(game\.sheet\?teamSheets\(game\):''\)\+.*?\n\}\n",html,re.S)
if not m: raise SystemExit("tail")
html=html[:m.start()]+"summaryOverview(game);\n}\n"+html[m.end():]
JS=r"""
// ===== V3.41 · Resumo final no mesmo formato do jogo ao vivo =====
function summaryOverview(game){
  const final={...game,minute:matchLength,fouls:game.fouls??{a:0,b:0}};
  const stats=matchCentre(final).replace(/<h3 class="centre-sub">Probabilidade de vitória<\/h3>.*?(?=<h3 class="centre-sub">Em destaque<\/h3>)/s,'');
  const penalties=Array.isArray(game.penaltyShots)?'<section class="panel penalties-panel"><h2 class="col-title">Desempate por penáltis</h2>'+
    game.penaltyShots.filter(p=>p&&clubs[p.team]&&typeof p.name==='string').map(p=>'<div class="pf-item">'+crestBadge(p.team,20)+'<span>'+esc(p.name)+' · '+(p.scored?'Golo':'Falhou')+'</span></div>').join('')+'</section>':'';
  return '<div class="summary-overview">'+stats+
    (game.sheet?'<div class="side-sheets"><h2 class="col-title">Fichas de jogo</h2>'+teamSheets(game)+'</div>':'')+
    '</div>'+penalties+
    '<section class="panel match-feed pf-panel"><h2 class="col-title">Jogada a jogada</h2>'+centeredFeed(final,true)+'</section>';
}
"""
anchor="\n// ===== V3.1 · Menu lateral"
assert html.count(anchor)==1
html=html.replace(anchor,JS+anchor)
CSS=r"""
/* ===== V3.41 · Resumo final ===== */
.summary-overview{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:16px;margin:0 0 16px;align-items:stretch}
.summary-overview>.match-centre,.summary-overview>.side-sheets{margin:0;padding:16px 18px;border-radius:14px;background:var(--card);border:1px solid var(--line);box-shadow:0 2px 6px #00000040,0 16px 36px -20px #000000a6;min-width:0}
.summary-overview .match-centre>h2,.summary-overview .col-title,.match-feed>.col-title,.penalties-panel>.col-title{margin:0 0 12px;padding-bottom:10px;border-bottom:1px solid var(--line);font-size:.82rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--club-glow)}
.summary-overview .side-sheets .sheets-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:0;margin:0}
.summary-overview .side-sheets .sheet{background:none;border:0;box-shadow:none;border-radius:0;padding-right:16px}
.summary-overview .side-sheets .sheet+.sheet{border-left:1px solid var(--line);padding-left:16px;padding-right:0}
.summary-overview .side-sheets .sheet-head{padding:6px 0 8px;border-bottom:0}
.summary-overview .sheet-table{font-size:.84rem}
.summary-overview .sheet-table th,.summary-overview .sheet-table td{padding:4px 8px}
.summary-overview .match-centre .star-box{background:none;border:0;border-top:1px solid var(--line);border-radius:0;padding:8px 0 0}
@media(max-width:1100px){.summary-overview{grid-template-columns:minmax(0,1fr)}.summary-overview .side-sheets .sheets-grid{grid-template-columns:minmax(0,1fr)}
  .summary-overview .side-sheets .sheet+.sheet{border-left:0;padding-left:0;border-top:1px solid var(--line);margin-top:8px;padding-top:8px}}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.40","Versão 3.41")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
