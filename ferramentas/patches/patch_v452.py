"""V4.52 · Limpeza (não muda nada no que se vê no jogo):
- código: corre de novo ferramentas/limpeza.js (funções que deixaram de ser chamadas depois das versões 4.44–4.51);
- estilos: ferramentas/limpeza_css.js tira os estilos de ecrãs que já não existem (motor de jogo antigo, cartões da
  antiga preparação do jogo, calendário/plantel/configuração antigos…). Só sai um estilo cuja classe não aparece em
  lado nenhum do código. Verificado no browser: nenhum ecrã (menus, separadores, perfis, jogo ao vivo) os usava.
Relatórios em ferramentas/historico/limpeza_v452.txt e limpeza_css_v452.txt."""
import pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
mid = OUT.with_suffix(".pre452.html")
for args in ([str(raiz / "ferramentas" / "limpeza.js"), str(SRC), str(mid), str(hist / "limpeza_v452.txt")],
             [str(raiz / "ferramentas" / "limpeza_css.js"), str(mid), str(OUT), str(hist / "limpeza_css_v452.txt")]):
    r = subprocess.run([node, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        mid.unlink(missing_ok=True)
        raise SystemExit("limpeza falhou")
mid.unlink(missing_ok=True)
