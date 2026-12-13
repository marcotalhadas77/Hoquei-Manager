"""V6.59 · Visão do clube mais simples (pedido do utilizador com imagens: «retirar situação do treinador, clube em
números, tirar as tuas palavras — não fazem sentido»).
1. Saem os separadores «Situação» (caixa «Situação do treinador») e «Clube em números»; ficam Direção · Adeptos ·
   Imprensa e a página abre na Direção. O fecho da época (antes na Situação) aparece no topo da Direção, e a tarefa
   «Rever o fecho da época» abre a Direção.
2. Sai a caixa «As tuas palavras» do separador Imprensa (as respostas às conferências continuam a contar para a
   imprensa e a direção, só deixam de aparecer em lista)."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        sys.exit(f"[{label}] encontrado {c} vezes (esperado {n})")
    html = html.replace(old, new)


# 1) só Direção · Adeptos · Imprensa; o fecho da época passa para o topo da Direção
once("const VS_TABS=[['situacao','Situação'],['direcao','Direção'],['adeptos','Adeptos'],['imprensa','Imprensa'],['numeros','Clube em números']];\n"
     "  if(!VS_TABS.some(([k])=>k===vsTab))vsTab='situacao';",
     "const VS_TABS=[['direcao','Direção'],['adeptos','Adeptos'],['imprensa','Imprensa']];\n"
     "  if(!VS_TABS.some(([k])=>k===vsTab))vsTab='direcao';",
     "vs-tabs")
once("const body={situacao:review+job,direcao:board+meet,adeptos:fans+next,imprensa:press,numeros:nums}[vsTab];",
     "const body={direcao:review+board+meet,adeptos:fans+next,imprensa:press}[vsTab];",
     "vs-body")
once("let vsTab='situacao';", "let vsTab='direcao';", "vs-default")
once("else if(target==='season-review'){tab='Visão do clube';vsTab='situacao';render();scrollTo(0,0);}",
     "else if(target==='season-review'){tab='Visão do clube';vsTab='direcao';render();scrollTo(0,0);}",
     "vs-review")

# 2) sem a caixa «As tuas palavras» na Imprensa
once("try{if(vsTab!=='imprensa'||!state?.ix?.cw)return h;",
     "try{return h;",
     "vs-words")

open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
