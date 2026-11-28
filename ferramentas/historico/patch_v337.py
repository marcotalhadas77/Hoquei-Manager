import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("  commit('Desconto de tempo. Os jogadores em pista recuperaram energia.');",
     "  activeMatchPanel='tactics';\n  commit('Desconto de tempo. Ajusta a tática e volta ao jogo.');\n  scrollTo(0,0);","timeout")
once("""    '<button data-act="match-panel" data-view="'+(tacticsPage?'feed':'tactics')+'">'+(tacticsPage?'Jogada a jogada':'Tática')+'</button></div>'+body+'</div>';""",
     """    '<button data-act="match-panel" data-view="'+(tacticsPage?'feed':'tactics')+'">'+(tacticsPage?'Jogada a jogada':'Tática')+'</button></div>'+
    (tacticsPage&&live.timeoutAt?.[matchHalf(live)]===live.minute?'<div class="timeout-banner"><strong>Desconto de tempo</strong><span>Os jogadores em pista recuperaram 6% de energia. Aproveita para ajustar a tática e as instruções, e depois volta ao jogo.</span></div>':'')+
    body+'</div>';""","banner")
CSS=r"""
/* ===== V3.37 · Desconto de tempo abre a tática ===== */
.timeout-banner{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin:0 0 14px;padding:12px 18px;border-radius:12px;border:1px solid #ffd56e;background:rgb(255 213 110 / .1)}
.timeout-banner strong{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.85rem}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.36","Versão 3.37")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
