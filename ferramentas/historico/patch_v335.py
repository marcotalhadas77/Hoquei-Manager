import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("  if((activeMatchPanel==='tactics'||activeMatchPanel==='feed')&&!live.pendingChance&&!live.pendingDirect)return matchPage(live);\n",
     "  if(atHalfTime(live)&&live.halfTimeTalk==null&&!live.pendingChance&&!live.pendingDirect)return talkPage(live);\n"
     "  if((activeMatchPanel==='tactics'||activeMatchPanel==='feed')&&!live.pendingChance&&!live.pendingDirect)return matchPage(live);\n","page")
JS=r"""
// ===== V3.35 · Palestra ao intervalo num ecrã próprio =====
function talkPage(live){
  return '<div class="match-screen talk-screen">'+matchBug(live,false)+halfTimeTalkPanel(live)+'</div>';
}
"""
once("\n// ===== V3.1 · Menu lateral",JS+"\n// ===== V3.1 · Menu lateral","js")
CSS="""
/* ===== V3.35 · Ecrã da palestra ===== */
.talk-screen .talk-panel{max-width:1100px;margin:24px auto;padding:28px 32px}
.talk-screen .talk-panel h2{font-size:1.8rem}
.talk-screen .talk-options{grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:10px}
.talk-screen .talk-options .taker-card{padding:20px;gap:10px}
.talk-screen .talk-options strong{font-size:1.15rem}
.talk-screen .talk-options small{font-size:.95rem}
@media(max-width:800px){.talk-screen .talk-options{grid-template-columns:minmax(0,1fr)}}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,CSS+old).replace("Versão 3.34","Versão 3.35")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
