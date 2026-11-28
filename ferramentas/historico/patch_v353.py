import pathlib, sys
SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1: raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)
once("""  return '<div class="fx-round-bar inner"><select data-result-scope="'+esc(key)+'" aria-label="Escolher jornada ou fase">'+entries.map((x,i)=>option(i,x.label,active)).join('')+'</select>'+""",
     """  return '<div class="fx-round-bar inner">'+""", "select")
once("</style>\n</head>", "/* ===== V3.53 ===== */\n.fx-round-bar.inner{justify-content:center}\n</style>\n</head>", "css")
html = html.replace("Versão 3.52", "Versão 3.53")
OUT.write_text(html, encoding="utf-8"); print("ok")
