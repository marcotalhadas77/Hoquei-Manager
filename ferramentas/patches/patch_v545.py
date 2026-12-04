"""V5.45 · Mensagem da assessoria de imprensa (apresentação do treinador) sem as caixas «Biografia» e «Marcos na carreira»
(pedido do utilizador com imagem). Fica só o título e o texto. Os estilos dessas caixas saem com ferramentas/limpeza_css.js
(relatório em ferramentas/historico/limpeza_css_v545.txt).
Também: a notícia da abertura do mercado (verão e inverno) diz as datas da janela (1/8–15/10, 2/1–15/1) e sai numa de
4 frases (regras novas no `V43_TEXT` do patch v543)."""
import pathlib, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
raiz = pathlib.Path(__file__).resolve().parent.parent.parent
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
hist = raiz / "ferramentas" / "historico"; hist.mkdir(parents=True, exist_ok=True)
html = SRC.read_text(encoding="utf-8")

i = html.index("function ap537Html(A){\n")
j = html.index("\n}\n", i) + 3
old = html[i:j]
if "Marcos na carreira" not in old or "Biografia" not in old:
    raise SystemExit("[ap537Html] não encontrei as caixas")
html = html[:i] + """function ap537Html(A){
  return '<article class="ap-art"><span class="ap-src">'+esc(A.outlet)+'</span><h4>'+esc(A.head)+'</h4>'+A.p.map(t=>'<p>'+esc(t)+'</p>').join('')+'</article>';
}
""" + html[j:]

# notícia da abertura do mercado com as datas da janela, em várias frases (pedido do utilizador)
JS = r"""
// ===== V5.45 · Abertura do mercado com as datas =====
V43_TEXT.push(
  [/^Mercado aberto: os clubes começam a preparar a época\. Vê tudo em Mercado › Todas as transferências\.$/,()=>{const v=' Vê tudo em Mercado › Todas as transferências.';return [
    'Mercado aberto: os clubes começam a preparar a época. A janela de transferências está aberta de 1 de agosto a 15 de outubro.'+v,
    'O mercado de transferências está aberto até 15 de outubro. A janela abriu a 1 de agosto e os clubes já procuram reforços para a nova época.'+v,
    'Arrancou o mercado de verão. De 1 de agosto a 15 de outubro, os clubes podem contratar, vender e emprestar jogadores.'+v,
    'Começa a corrida aos reforços. O mercado está aberto de 1 de agosto a 15 de outubro e os plantéis vão mudar nas próximas semanas.'+v];}],
  [/^Abriu a janela de inverno: os clubes podem fazer ajustes até 15 de janeiro\.$/,()=>[
    'Abriu a janela de inverno: o mercado está aberto de 2 a 15 de janeiro para os últimos ajustes nos plantéis.',
    'Mercado de inverno aberto. De 2 a 15 de janeiro, os clubes podem reforçar-se para a segunda metade da época.',
    'Reabre o mercado de transferências. A janela de inverno vai de 2 a 15 de janeiro e serve para corrigir o que falhou na primeira volta.',
    'Duas semanas para mexer no plantel. O mercado de inverno está aberto de 2 a 15 de janeiro.']]
);
"""
k = "\n// ===== V3.1 · Menu lateral"
if html.count(k) != 1:
    raise SystemExit("[v545-js] âncora")
html = html.replace(k, JS + k)

mid = OUT.with_suffix(".pre545.html"); mid.write_text(html, encoding="utf-8")
try:
    r = subprocess.run([node, str(raiz / "ferramentas" / "limpeza_css.js"), str(mid), str(OUT), str(hist / "limpeza_css_v545.txt")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        raise SystemExit("limpeza CSS falhou")
finally:
    mid.unlink(missing_ok=True)
