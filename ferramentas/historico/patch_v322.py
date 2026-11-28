import pathlib, sys
SRC=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
html=SRC.read_text(encoding="utf-8")
CSS = """
/* ===== V3.22 · Banco por baixo dos jogadores em pista ===== */
.live-team-panel .grid{grid-template-columns:minmax(0,1fr)!important;gap:18px}
.live-team-panel .grid>div:first-child{grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}
.live-team-panel .grid>div:last-child{padding-top:14px;border-top:1px solid var(--line)}
.live-team-panel .grid>div:last-child h3{margin:0 0 4px}
.live-team-panel .bench-list{grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}
"""
old="</style>\n</head>"
assert html.count(old)==1
html=html.replace(old, CSS+old).replace("Versão 3.21","Versão 3.22")
OUT.write_text(html,encoding="utf-8"); print("ok",len(html))
