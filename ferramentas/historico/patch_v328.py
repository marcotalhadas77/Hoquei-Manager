import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("'<div class=\"bug-comp\">'+esc(game.label)+(game.stage?' · '+esc(game.stage):'')+'<span>'+matchDate(game)+(game.neutral?' · Recinto neutro':'')+'</span></div>'",
     "'<div class=\"bug-comp\">'+esc(game.label)+(game.stage?' · '+esc(game.stage):'')+'<span>'+matchDate(game)+(game.neutral?' · Recinto neutro':'')+'</span>'+bugVenue(game,final)+'</div>'","bug")
JS=r"""
// ===== V3.28 · Pavilhão e lotação no placard =====
function bugVenue(game,final){
  try{
    const venue=gameVenue(game),e=final&&game.finance?game.finance:gameEconomics(game);
    const place=venue.name??(venue.city?'Pavilhão de '+venue.city:'Pavilhão por confirmar');
    const fill=e?.capacity?Math.round(100*e.attendance/e.capacity):null;
    return '<span class="bug-venue"><b>'+esc(place)+'</b>'+(e?'<em>'+(final?'':'≈ ')+e.attendance.toLocaleString('pt-PT')+' / '+e.capacity.toLocaleString('pt-PT')+' lugares'+(fill!==null?' · '+fill+'%':'')+'</em>':'')+'</span>';
  }catch{return '';}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS+"\n// ===== V3.1 · Menu lateral","js")
CSS="""
/* ===== V3.28 · Pavilhão no placard ===== */
.bug-comp{max-width:260px}
.bug-venue{display:grid;gap:1px;margin-top:4px;padding-top:5px;border-top:1px solid #ffffff1f;text-transform:none;letter-spacing:0}
.bug-venue b{font-size:.8rem;font-weight:700;color:var(--ink);line-height:1.25}
.bug-venue em{font-style:normal;font-size:.75rem;color:var(--muted);font-variant-numeric:tabular-nums}
"""
once("</style>\n</head>",CSS+"</style>\n</head>","css")
html=html.replace("Versão 3.27","Versão 3.28")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
