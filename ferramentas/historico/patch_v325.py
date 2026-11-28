import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old,"/* ===== V3.25 · Sem rodapé em nenhuma página ===== */\nmain>footer{display:none!important}\n"+old).replace("Versão 3.24","Versão 3.25")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
