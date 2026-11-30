"""V4.21 · Caixa de correio sem «Ver mensagens mais antigas»:
a lista mostra sempre todas as mensagens guardadas (por dia, mais recentes em cima); para ver as antigas basta descer."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.21 · Todas as mensagens na lista =====
ibDays=100000;
dailyFeed=(prev=>function(){ibDays=100000;return prev().replace(/<button class="ib-more"[^>]*>[^<]*<\/button>/g,'');})(dailyFeed);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
