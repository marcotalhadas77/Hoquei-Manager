"""V6.87 — volta de afinações do 3D («Sim, começa»).
Adeptos das seleções: o 3D só tinha a cor da camisola (Portugal e Espanha ficavam os dois de vermelho, a 2.ª cor amarela da
Espanha era tratada como «clara» e trocada por branco). `m3dClub` embrulhado dá aos clubes provisórios das seleções (`nt22`)
a 2.ª cor do país (`NT607_COL`: verde de Portugal, amarelo de Espanha, branco de Itália…; a Argentina leva o azul-celeste)
em `r.f2`; o motor mistura-a nos adeptos (`PAV.fansPal`).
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


JS = r"""
// ===== V6.87 · 2.ª cor das seleções para os adeptos do 3D =====
m3dClub=(prev=>async function(id,full,P){
  const r=await prev(id,full,P);
  try{const c=clubs[id],L=c?.nt22&&NT607_COL?.[c.name];if(r&&L)r.f2=L[2]||L[1]||null;}catch(e){console.error(e);}
  return r;
})(m3dClub);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
