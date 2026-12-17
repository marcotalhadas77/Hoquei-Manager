"""V6.74 — os jogos particulares também passam em 3D (imagem do utilizador: Benfica × SC Tomar, particular a 03/09, «n deu 3d»).
Na V6.73 o `m3dClubLive` deixava de fora os jogos com `openingDay` (as taças de abertura, em campo neutro: Elite Cup,
Supertaças), mas o `friendlyFixture` também põe `openingDay` (dias contados até à fase de abertura) nos particulares, que se
jogam no pavilhão do clube da casa. Agora só ficam de fora os jogos de abertura que não são particulares.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


once("if(!live||live.nt22||live.neutral||live.openingDay!==undefined)return false;",
     "if(!live||live.nt22||live.neutral||(live.openingDay!==undefined&&!live.friendly))return false;",
     "particulares em 3D")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
