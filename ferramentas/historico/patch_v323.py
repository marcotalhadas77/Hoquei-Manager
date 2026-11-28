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

# Momento decisivo logo por baixo do placard
once("'</aside></section>'+(live.pendingDirect?directPanel:live.pendingChance?chancePanel(live.pendingChance):'')+",
     "'</aside></section>'+", "remove-below")
once("'<div class=\"match-screen\">'+matchBug(live,false)+",
     "'<div class=\"match-screen\">'+matchBug(live,false)+(live.pendingDirect?directPanel:live.pendingChance?chancePanel(live.pendingChance):'')+",
     "move-top")

# Sem botões Esquerda / Centro / Direita nem texto nas zonas da baliza
once("'<div class=\"aim-direct\"><small>Ou escolhe diretamente</small><div>'+goalZones.map((zone,i)=>'<button data-act=\"chance-shot\" data-id=\"'+i+'\">'+zone+'</button>').join('')+'</div>'+",
     "'<div class=\"aim-direct\">'+", "direct-buttons")
once("goalZones.map((zone,i)=>'<span class=\"chance-zone'+(i===chance.cue?' marked':'')+'\" aria-hidden=\"true\">'+zone+'</span>')",
     "goalZones.map((zone,i)=>'<span class=\"chance-zone'+(i===chance.cue?' marked':'')+'\" aria-hidden=\"true\"></span>')", "zone-text")

# Ao aparecer um momento decisivo, a página sobe até ele
once("  renderView();\n",
     "  renderView();\n  if(!titleOpen&&(state?.match?.pendingChance||state?.match?.pendingDirect)){\n"
     "    const key=JSON.stringify([state.match.minute,state.match.events.length,Boolean(state.match.pendingDirect)]);\n"
     "    if(key!==lastDecisionKey){lastDecisionKey=key;document.querySelector('.match-bug')?.scrollIntoView({block:'start'});}\n  }\n",
     "scroll")
once("\n// ===== V3.1 · Menu lateral", "\nlet lastDecisionKey=null;\n// ===== V3.1 · Menu lateral", "var")

CSS = r"""
/* ===== V3.23 · Momento decisivo compacto, logo abaixo do placard ===== */
.match-screen>.chance-duel,.match-screen>.direct-duel{margin:0 0 16px;padding:14px 18px}
.chance-duel .duel-head{margin-bottom:8px}
.chance-duel .duel-cards{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:10px;margin-bottom:10px}
.chance-duel .duel-card{padding:8px 10px;gap:10px}
.chance-duel .duel-card strong{font-size:1rem}
.chance-duel .duel-card .crest-badge{width:32px!important;height:32px!important}
.chance-duel .aim-stage{grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:18px}
.chance-duel .chance-goal.has-keeper{width:min(100%,300px)}
.chance-duel .chance-zone{min-height:0}
.chance-duel .aim-side{gap:8px}
.chance-duel .aim-fire{padding:20px 22px!important;font-size:1.6rem!important}
.chance-duel .aim-direct{border-top:0;padding-top:0}
.direct-duel .taker-card{padding:10px}
.direct-duel .direct-layout{gap:12px}
@media(max-width:900px){.chance-duel .aim-stage{grid-template-columns:minmax(0,1fr)}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.22", "Versão 3.23")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
