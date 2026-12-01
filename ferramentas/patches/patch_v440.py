"""V4.40 · Limpeza do código que já não era usado (não muda nada no que se vê no jogo):
- versões antigas de funções que mais à frente foram refeitas por completo;
- declarações repetidas (só a última contava);
- funções que nunca eram chamadas (ecrãs antigos, botões que já não aparecem, como o antigo «Pôr à venda»).
A análise é feita por ferramentas/limpeza.js; o relatório fica em ferramentas/historico/limpeza_v440.txt.
Este patch tem de ser o último: os patches seguintes só devem mexer em código que continue a existir."""
import pathlib, subprocess, shutil, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
rel = raiz / "ferramentas" / "historico" / "limpeza_v440.txt"
rel.parent.mkdir(parents=True, exist_ok=True)
r = subprocess.run([node, str(raiz / "ferramentas" / "limpeza.js"), str(SRC), str(OUT), str(rel)],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print((r.stdout + r.stderr).strip())
if r.returncode:
    raise SystemExit("limpeza falhou")
