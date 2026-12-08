"""V6.11 · Competições da seleção: quando não há títulos, 2.º ou 3.º lugares aparece «—» (como no Melhor resultado)
em vez de 0 (pedido do utilizador com imagem da página de Portugal, «aplicar para todos»)."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


once("""const n=v=>v?'<b>'+v+'</b>':'<span class="muted">0</span>';""",
     """const n=v=>v?'<b>'+v+'</b>':'<span class="muted">—</span>';""", 'traco')
OUT.write_text(html, encoding="utf-8")
print("V6.11 aplicado: «—» em vez de 0 nas Competições das seleções")
