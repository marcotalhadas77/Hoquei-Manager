import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("advanceButtons+matchPageButtons(live)+timeoutPanel(live)+latestAction(live)+decisionInsight(live)+'</div>",
     "advanceButtons+matchPageButtons(live)+timeoutPanel(live)+decisionInsight(live)+'</div>","bench")
once("    (!final&&state.match===game?commentatorStrip(game):'')+\n",
     "    (!final&&state.match===game?commentatorStrip(game)+'<div class=\"bug-latest\">'+latestAction(game)+'</div>':'')+\n","bug")
CSS=r"""
/* ===== V3.34 · Última ação no placard; fichas na horizontal ===== */
.bug-latest{grid-column:1/-1}
.bug-latest .latest-action{float:none;width:100%;margin:0;display:flex;align-items:flex-start;gap:14px;padding:10px 16px;border-radius:12px;background:rgb(0 0 0 / .32);border:1px solid #ffffff1a}
.bug-latest .latest-action>.eyebrow{flex:none;margin:3px 0 0;min-width:96px;font-size:.72rem;font-weight:800;letter-spacing:.1em;color:var(--club-glow)}
.bug-latest .latest-action.is-goal{border-color:#ffd56e;background:rgb(255 213 110 / .1)}
.bug-latest .latest-action.is-save{border-color:#8bd8ef;background:rgb(139 216 239 / .08)}
.bug-latest .la-row{flex:1;min-width:0}
.bug-latest .la-body{gap:2px}
.bug-latest .goal-heading{font-size:1.1rem!important}
.match-screen .live-scoreboard{grid-template-columns:minmax(300px,1fr) minmax(0,1.5fr)}
.match-screen .side-sheets{grid-column:1/-1}
.match-screen .side-sheets .sheets-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:0}
.match-screen .side-sheets .sheet+.sheet{border-top:0;margin-top:0;padding-top:0;border-left:1px solid var(--line);padding-left:18px}
.match-screen .side-sheets .sheet{padding-right:18px}
.match-screen .side-sheets .sheet+.sheet{padding-right:0}
.match-screen .side-sheets .sheet-table{font-size:.86rem}
.match-screen .side-sheets .sh-energy .energy{width:64px}
@media(max-width:1000px){.match-screen .live-scoreboard{grid-template-columns:minmax(0,1fr)}.match-screen .side-sheets .sheets-grid{grid-template-columns:minmax(0,1fr)}
  .match-screen .side-sheets .sheet+.sheet{border-left:0;padding-left:0;border-top:1px solid var(--line);margin-top:8px;padding-top:8px}}
@media(max-width:700px){.bug-latest .latest-action{flex-direction:column;gap:4px}}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.33","Versão 3.34")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
