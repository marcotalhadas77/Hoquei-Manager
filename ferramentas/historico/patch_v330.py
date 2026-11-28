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

once("const matchPanels={sheets:'Fichas de jogo',tactics:'Tática',feed:'Jogada a jogada'}",
     "const matchPanels={main:'Jogo',tactics:'Tática',feed:'Jogada a jogada'}", "panels")
once("function liveView(){\n  const live=state.match;\n  if(activePanelMatch!==live){\n    activePanelMatch=live;\n    activeMatchPanel='sheets';\n  }\n",
     "function liveView(){\n  const live=state.match;\n  if(activePanelMatch!==live){\n    activePanelMatch=live;\n    activeMatchPanel='main';\n  }\n"
     "  if((activeMatchPanel==='tactics'||activeMatchPanel==='feed')&&!live.pendingChance&&!live.pendingDirect)return matchPage(live);\n", "page-switch")
# Lado direito: Estatísticas + Fichas de jogo; comentador por baixo
once("matchCentre(live)+latestAction(live)+commentatorBox(live)",
     "matchCentre(live)+'<div class=\"side-sheets\">'+teamSheets(live)+'</div>'+commentatorBox(live)", "side")
# Banco técnico: botões das páginas + desconto de tempo + última ação
once("advanceButtons+timeoutPanel(live)+courtEnergy(live)+decisionInsight(live)+'</div>",
     "advanceButtons+matchPageButtons(live)+timeoutPanel(live)+latestAction(live)+decisionInsight(live)+'</div>", "bench")
# Sem separadores por baixo do ecrã de jogo
m = re.search(r"suspensionPanel\(live\)\+matchPanelNav\(live\)\+.*?\+'</div>';\n\}", html, re.S)
if not m:
    raise SystemExit("tail")
html = html[:m.start()] + "suspensionPanel(live)+'</div>';\n}" + html[m.end():]
once("      activeMatchPanel=button.dataset.view;\n      render();",
     "      activeMatchPanel=button.dataset.view;\n      render();\n      scrollTo(0,0);", "scroll")

JS = r"""
// ===== V3.30 · Tática e Jogada a jogada em página própria =====
function matchPageButtons(live){
  if(live.pendingChance||live.pendingDirect)return '';
  return '<div class="page-links"><button data-act="match-panel" data-view="tactics">Tática</button><button data-act="match-panel" data-view="feed">Jogada a jogada</button></div>';
}
function matchPage(live){
  const tacticsPage=activeMatchPanel==='tactics';
  const body=tacticsPage?'<section class="panel match-tactics">'+tacticalControls(live.tactic,true)+individualPanel(live)+'</section>'+closingControls(live):
    '<section class="panel match-feed pf-panel">'+centeredFeed(live,false)+'</section>';
  return '<div class="match-screen">'+matchBug(live,false)+
    '<div class="match-page-head"><button class="primary" data-act="match-panel" data-view="main">Voltar ao jogo</button>'+
    '<h2>'+(tacticsPage?'Tática':'Jogada a jogada')+'</h2>'+
    '<button data-act="match-panel" data-view="'+(tacticsPage?'feed':'tactics')+'">'+(tacticsPage?'Jogada a jogada':'Tática')+'</button></div>'+body+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.30 · Fichas ao lado das estatísticas, páginas próprias ===== */
.match-screen .live-score-side{grid-template-columns:minmax(0,1fr) minmax(0,1.35fr)}
.side-sheets{min-width:0}
.side-sheets .sheets-grid{grid-template-columns:minmax(0,1fr);gap:10px;margin:0}
.side-sheets .sheet-head{padding:8px 12px}
.side-sheets .sheet-table{font-size:.8rem}
.side-sheets .sheet-table th,.side-sheets .sheet-table td{padding:4px 8px}
.side-sheets .sheet-table tr.sh-group td{padding:4px 8px}
.side-sheets .sh-energy{min-width:92px}
.side-sheets .sh-energy .energy{width:44px}
.side-sheets .sh-sub select{min-width:120px;padding:3px 6px;font-size:.75rem}
.live-score-main .latest-action{float:none;width:100%;margin:0}
.page-links{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.match-page-head{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:0 0 14px}
.match-page-head h2{margin:0;flex:1;text-align:center;font-size:1.4rem}
@media(max-width:1200px){.match-screen .live-score-side{grid-template-columns:minmax(0,1fr)}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.29", "Versão 3.30")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
