import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("""  return '<aside class="latest-action'+(goal?' is-goal':save?' is-save':'')+'" role="status">'+
    '<div class="eyebrow">Última ação</div>'+
    (goal?goalHeading(event):save?'<strong>DEFESA!</strong>':'')+
    (event?matchEvents(game,[event],false):'<p>À espera da primeira jogada.</p>')+
    (event&&(team===game.home||team===game.away)&&clubs[team]?actionClubBadge(team):'')+'</aside>';""",
"""  const crest=event&&(team===game.home||team===game.away)&&clubs[team]?crestBadge(team,30):'';
  return '<aside class="latest-action'+(goal?' is-goal':save?' is-save':'')+'" role="status">'+
    '<div class="eyebrow">Última ação</div><div class="la-row">'+crest+'<div class="la-body">'+
    (goal?goalHeading(event):save?'<strong>DEFESA!</strong>':'')+
    (event?matchEvents(game,[event],false):'<p>À espera da primeira jogada.</p>')+'</div></div></aside>';""","latest")
CSS="""
/* ===== V3.32 · Última ação com emblema à frente ===== */
.la-row{display:flex;gap:10px;align-items:flex-start}
.la-row>.crest-badge{flex:none;width:30px!important;height:30px!important;margin-top:2px}
.la-body{min-width:0;display:grid;gap:4px}
.la-body .fixture{padding:0;border:0}
"""
once("</style>\n</head>".replace("\\n","\n"),CSS+"</style>\n</head>".replace("\\n","\n"),"css") if False else None
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.31","Versão 3.32")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
