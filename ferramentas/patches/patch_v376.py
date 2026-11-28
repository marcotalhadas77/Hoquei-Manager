"""V3.76 · Equipas B nunca aparecem como compradoras: rumores, propostas e vendas só com equipas principais."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# rumores de mercado: só equipas principais
once("const suitors=p?clubs.filter(c=>c.id!==p.team&&clubBase(c)>=p.rating-10):[];",
     "const suitors=p?clubs.filter(c=>c.id!==p.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(p.team)&&clubBase(c)>=p.rating-10):[];", "rumours")
# venda de jogadores do utilizador: compradores só equipas principais
once("const interested=buy?[]:clubs.filter(c=>c.id!==state.team&&state.finances",
     "const interested=buy?[]:clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&state.finances", "sell")

JS = r"""
// ===== V3.76 · Equipas B não contratam =====
// gravações antigas: um rumor/proposta de uma equipa B passa para a equipa principal
rumourHit=(prev=>function(p,suitor){return prev(p,parentOf.has(suitor)?owningClub(suitor):suitor);})(rumourHit);
offerNews=(prev=>function(p,suitor){
  if(parentOf.has(suitor))suitor=owningClub(suitor);
  if(suitor===owningClub(state.team))return;
  return prev(p,suitor);
})(offerNews);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
