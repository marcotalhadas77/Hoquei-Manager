import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
def once(old,new,label):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f"[{label}] expected 1, found {n}")
    html=html.replace(old,new)
once("  document.body.classList.toggle('title-screen',titleOpen);\n",
     "  document.body.classList.toggle('title-screen',titleOpen);\n"
     "  document.body.classList.toggle('in-match',Boolean(!titleOpen&&(state?.match||state?.matchSummary)));\n","toggle")
once("</style>\n</head>","/* ===== V3.24 · Sem rodapé no ecrã de jogo ===== */\nbody.in-match main>footer{display:none}\n</style>\n</head>","css")
html=html.replace("Versão 3.23","Versão 3.24")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
