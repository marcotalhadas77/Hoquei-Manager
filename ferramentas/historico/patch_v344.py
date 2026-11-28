import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once('<span id="todayChip" class="today-chip" hidden></span>',
     '<button id="toMenu" class="menu-mini" hidden title="Menu principal: continuar, novo jogo ou carregar jogo">☰ Menu</button><span id="todayChip" class="today-chip" hidden></span>', "btn")
once("  $('todayChip').hidden=$('advanceDay').hidden;\n",
     "  $('todayChip').hidden=$('advanceDay').hidden;\n  $('toMenu').hidden=titleOpen;\n", "vis")
once("$('advanceDay').onclick=",
     "$('toMenu').onclick=()=>{titleOpen=true;careerMenuOpen=false;render();scrollTo(0,0);};\n$('advanceDay').onclick=", "click")

CSS = r"""
/* ===== V3.44 · Cabeçalho limpo e botão Menu ===== */
#identity{display:none!important}
.game-header .menu-mini{padding:6px 12px;font-size:.82rem;font-weight:700;min-height:0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.43", "Versão 3.44")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
