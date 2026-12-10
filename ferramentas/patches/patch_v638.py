"""V6.38 · Menu lateral de quem está sem clube sem a secção «Mundo» (pedido do utilizador com imagem:
«retirar todo o mundo do lado esquerdo, não faz sentido estando em cima»). Ligas e Taças abrem-se em Países
(menu de cima) e o Ranking Clubes em Mundo › Clube."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


once("    grp('Carreira',[b('Treinador','Treinador')])+\n"
     "    grp('Mundo',[b('Ligas','Competições'),b('Taças','Taças'),b('Ranking Clubes','Ranking Clubes')])+\n",
     "    grp('Carreira',[b('Treinador','Treinador')])+\n", "u33Nav sem Mundo")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.38 · menu sem clube sem a secção Mundo")
