import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

CSS = """
/* ===== V3.4 · Fundo do pavilhão com a cor do clube ===== */
:root{--card:#f7f9fb;--bg:#eef1f5;--on-photo:#eef2f7;--on-photo-dim:#b9c5d4}
body{background:#0b1016}
body::before{display:block;filter:grayscale(1) brightness(.62) contrast(1.05)}
body::after{display:block;background:
  linear-gradient(180deg,color-mix(in srgb,var(--club) 34%,rgb(9 13 19 / .5)) 0%,rgb(9 13 19 / .62) 45%,rgb(9 13 19 / .86) 100%)}
.panel{box-shadow:0 2px 6px #0000002e,0 14px 32px -18px #00000080;border-color:#ffffff1a}
header.game-header,nav.side-nav{border:1px solid #ffffff17;box-shadow:0 10px 30px -16px #000000b3}
#notice{color:var(--on-photo);font-weight:600}
main>footer,main>footer summary,main>footer p{color:var(--on-photo-dim)}
main>footer a,main>footer a:visited{color:var(--on-photo)}
main>footer summary{cursor:pointer}
/* Secções fechadas ficam escuras; ao abrir passam a cartão claro */
details.panel:not([open]){background:rgb(15 21 30 / .78);border-color:#ffffff1f;color:var(--on-photo);box-shadow:none}
details.panel:not([open]) summary small{color:var(--on-photo-dim)}
details.panel:not([open]):hover{border-color:color-mix(in srgb,var(--club) 70%,#fff)}
details.panel:not([open]) summary:focus-visible{outline:2px solid #fff;outline-offset:4px}
"""
old = "</style>\n</head>"
if html.count(old) != 1:
    raise SystemExit("style anchor")
html = html.replace(old, CSS + old)
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
