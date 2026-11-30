"""V4.28 · Rumores sobre jogadores de outros clubes com sentido:
- só aparecem clubes que precisam daquela posição e podem pagar (as mesmas necessidades da V4.26);
- um clube não «prepara proposta» pela estrela de um clube muito maior: o interessado tem de ser do mesmo
  nível ou maior (exceto para jogadores com 31 anos ou mais, que descem de nível com naturalidade);
- a mensagem passa a mostrar o cartão do jogador."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("const suitors=p?clubs.filter(c=>c.id!==p.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(p.team)&&clubBase(c)>=p.rating-10&&(c.country===clubs[p.team].country||clubBase(c)>=p.rating)&&(state.finances?.[c.id]?.balance??0)>=price(p)*.8):[];",
     "const suitors=p?rmOtherSuitors(p):[];", "suitors")
once("pushNews({kind:'rumour',mine:ownTarget,team:s.id,pid:ownTarget?p.id:undefined,suitor:s.id,",
     "pushNews({kind:'rumour',mine:ownTarget,team:s.id,pid:p.id,suitor:s.id,", "pid")

JS = r"""
// ===== V4.28 · Rumores de outros clubes só com interesse real =====
function rmOtherSuitors(p){
  try{
    const seller=clubBase(clubs[owningClub(p.team)]),fee=price(p);
    return interestedClubs(p,fee,c=>(c.country===clubs[p.team].country||clubBase(c)>=seller)&&(clubBase(c)>=seller-3||(p.age??25)>=31)).map(x=>x.c);
  }catch(e){console.error(e);return [];}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
