"""V5.01 · Fundo novo e ecrã inicial sem barra lateral (pedido do utilizador, com duas fotos):
- O fundo do jogo passa a ser feito a partir das fotos do utilizador (base/fundo/fundo.webp, criado com
  ferramentas/fundo_jogo.py): jogador e guarda-redes à esquerda, sticks e patins à direita; desfocado para não se lerem
  emblemas, logótipos nem letras, e sem as caras das jogadoras. Continua a preto e branco e pintado com a cor do clube.
- Ecrã inicial sem a barra de descer do lado direito (a página tinha a altura do ecrã inteiro mais as margens)."""
import pathlib, sys, base64, re

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

fundo = pathlib.Path(__file__).resolve().parents[2] / "base" / "fundo" / "fundo.webp"
B64 = base64.b64encode(fundo.read_bytes()).decode()
pat = re.compile(r'(body::before\{[^{}]*?background-image:linear-gradient\(rgba\(0,0,0,\.18\),rgba\(0,0,0,\.40\)\),url\("data:image/webp;base64,)[A-Za-z0-9+/=]+("\))')
html, n = pat.subn(lambda m: m.group(1) + B64 + m.group(2), html)
if n != 1:
    raise SystemExit(f"[fundo] expected 1 match, found {n}")

def once(old, new, label):
    global html
    k = html.count(old)
    if k != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {k}")
    html = html.replace(old, new)

CSS = r"""
/* ===== V5.01 · Ecrã inicial sem barra lateral ===== */
@media (min-width:1100px) and (min-height:600px){
  #app .title-wrap{min-height:100%;box-sizing:border-box;padding-top:16px;padding-bottom:12px}
  body>main>#app:has(>.title-wrap){overflow:hidden}
}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html), "fundo", len(B64))
