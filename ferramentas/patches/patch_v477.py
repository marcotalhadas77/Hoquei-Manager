"""V4.77 · Limpeza (pedido do utilizador: «todos os comandos que não fazem nada apagar»; não muda nada no que se vê):
ferramentas/limpeza.js (funções substituídas por completo, declarações repetidas, funções nunca chamadas) e
ferramentas/limpeza_css.js (estilos cujas classes já não aparecem). Relatórios em ferramentas/historico/limpeza_v477.txt e
limpeza_css_v477.txt. Patches depois do v477 só podem usar âncoras de código e estilos que ainda existem."""
import pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
mid = OUT.with_suffix(".pre477.html")
try:
    for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(SRC), str(mid), str(hist / "limpeza_v477.txt")],
                 [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid), str(OUT), str(hist / "limpeza_css_v477.txt")]):
        r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise SystemExit("limpeza falhou")
finally:
    mid.unlink(missing_ok=True)
