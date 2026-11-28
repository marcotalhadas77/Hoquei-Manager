import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("""  return '<div class="page-links"><button data-act="match-panel" data-view="tactics">Tática</button><button data-act="match-panel" data-view="feed">Jogada a jogada</button></div>';""",
     """  const closing=live.minute>=40&&live.minute<matchLength&&!live.closingVisited;
  return '<div class="page-links"><button data-act="match-panel" data-view="tactics"'+(closing?' class="blink-gold"':'')+'>'+(closing?'Tática · Últimos minutos':'Tática')+'</button>'+
    '<button data-act="match-panel" data-view="feed">Jogada a jogada</button></div>'+
    (closing?'<p class="closing-alert">Últimos minutos! Vai à Tática para gerir o fim do jogo: segurar a vantagem, pressionar ou jogar com o guarda-redes fora.</p>':'');""","buttons")
once("      activeMatchPanel=button.dataset.view;\n",
     "      activeMatchPanel=button.dataset.view;\n      if(activeMatchPanel==='tactics'&&state.match.minute>=40)state.match.closingVisited=true;\n","handler")
CSS=r"""
/* ===== V3.39 · Aviso de últimos minutos ===== */
@keyframes blink-gold{0%,100%{background:#ffd56e;border-color:#ffd56e;color:#1a1200;box-shadow:0 0 0 0 #ffd56e99}50%{background:rgb(255 213 110 / .15);border-color:#ffd56e;color:#ffd56e;box-shadow:0 0 0 6px #ffd56e00}}
.blink-gold{animation:blink-gold 1.1s ease-in-out infinite;font-weight:800}
.closing-alert{margin:0;padding:8px 12px;border-radius:10px;border:1px solid #ffd56e;background:rgb(255 213 110 / .08);color:#ffd56e;font-size:.85rem;font-weight:600}
@media(prefers-reduced-motion:reduce){.blink-gold{animation:none;background:#ffd56e;color:#1a1200}}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.38","Versão 3.39")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
