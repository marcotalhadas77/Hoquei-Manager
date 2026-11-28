import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("'<div class=\"side-sheets\">'+teamSheets(live)+'</div>'",
     "'<div class=\"side-sheets\"><h2 class=\"col-title\">Fichas de jogo</h2>'+teamSheets(live)+'</div>'","sheets-title")
CSS=r"""
/* ===== V3.31 · Ecrã de jogo uniforme: três colunas iguais ===== */
.match-screen .live-scoreboard{display:grid;grid-template-columns:minmax(270px,.95fr) minmax(0,1.15fr) minmax(0,1.55fr);gap:16px;align-items:stretch;
  background:none;border:0;box-shadow:none;padding:0;margin:0 0 16px}
.match-screen .live-score-side{display:contents}
.match-screen .live-score-main,.match-screen .match-centre,.match-screen .side-sheets,.match-screen .live-score-side>.commentator{
  margin:0;padding:16px 18px;border-radius:14px;background:var(--card);border:1px solid var(--line);box-shadow:0 2px 6px #00000040,0 16px 36px -20px #000000a6;min-width:0}
.match-screen .live-score-side>.commentator{grid-column:1/-1;background:var(--card)}
.match-screen .live-score-main{display:flex;flex-direction:column;gap:12px}
.match-screen .bench-title,.match-screen .match-centre>h2,.match-screen .col-title,.match-screen .live-score-side>.commentator>h2{
  margin:0 0 12px;padding-bottom:10px;border-bottom:1px solid var(--line);font-size:.82rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--club-glow)}
.match-screen .live-score-side>.commentator>h2{color:var(--club-glow)}
.match-screen .live-score-main>.bench-title{margin-bottom:0}
/* Blocos interiores sem moldura própria */
.match-screen .live-score-main .interaction-box,.match-screen .live-score-main .latest-action,.match-screen .live-score-main .insight-box{
  background:none;border:0;border-top:1px solid var(--line);border-radius:0;padding:12px 0 0;box-shadow:none}
.match-screen .live-score-main .latest-action.is-goal .goal-heading{color:#ffd56e}
.match-screen .side-sheets .sheets-grid{gap:0}
.match-screen .side-sheets .sheet{background:none;border:0;box-shadow:none;border-radius:0}
.match-screen .side-sheets .sheet+.sheet{border-top:1px solid var(--line);margin-top:6px;padding-top:6px}
.match-screen .side-sheets .sheet-head{padding:6px 0 8px;border-bottom:0}
.match-screen .side-sheets .sheet-table th:first-child,.match-screen .side-sheets .sheet-table td:first-child{padding-left:0}
.match-screen .match-centre .star-box{background:none;border:0;border-top:1px solid var(--line);border-radius:0;padding:8px 0 0}
@media(max-width:1200px){.match-screen .live-scoreboard{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.match-screen .side-sheets{grid-column:1/-1}}
@media(max-width:760px){.match-screen .live-scoreboard{grid-template-columns:minmax(0,1fr)}}
"""
once("</style>\n</head>",CSS+"</style>\n</head>","css")
html=html.replace("Versão 3.30","Versão 3.31")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
