"""V7.07 · Pedido do utilizador com imagem: «retirar o número à frente do Departamento médico, não faz sentido estar
ali». O botão do menu deixa de mostrar o número de lesionados (o número continua no cabeçalho da página)."""
import sys
SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)

once("""  try{const i=tabs.indexOf('Departamento médico'),day=healthDay(),n=squad(state.team).filter(p=>injuredOn(p,day)).length;
    if(n)h=h.replace(new RegExp('(<button data-act="tab" data-id="'+i+'"[^>]*>Departamento médico)(?!<span)'),'$1<span class="side-badge md706-b">'+n+'</span>');}catch(e){console.error(e);}
""", "", "badge")
once(".side-badge.md706-b{background:#e5112b}\n", "", "badge-css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
