"""V4.06 · Numeração única no clube (equipa A + equipas B):
- os números 1–99 são partilhados: um jogador da A e outro da B não podem ter o mesmo número;
- quem desce à B ou sobe à A mantém o número;
- gravações e carreiras novas: números repetidos entre A e B são corrigidos uma vez (a B escolhe outro livre);
- na escolha do número aparece também quem o usa na equipa B;
- (a coluna de contrato do Plantel deixa de ter o botão «Renovar»: renovações no perfil › Contrato e nas notícias)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("(h?'. '+esc(h.name):", "(h?'. '+esc(h.name)+(h.team!==team?' · '+esc(club(h.team)):''):", "numopt")

JS = r"""
// ===== V4.06 · Numeração única no clube (A + B) =====
teamShirts=function(team,except=null){
  const m=new Map();
  for(const t of reserveTeams(team))for(const q of squad(t))if(q!==except&&!q.retired&&Number.isInteger(q.shirt))m.set(q.shirt,q);
  return m;
};
normalizeShirts=function(team){
  const fam=reserveTeams(team),owner=fam[0];
  const list=fam.flatMap(t=>squad(t)).filter(q=>!q.retired).sort((a,b)=>(b.numberLock===state.year)-(a.numberLock===state.year)||(a.team===owner?0:1)-(b.team===owner?0:1)||(a.role==='GR')-(b.role==='GR')||b.rating-a.rating);
  const used=new Set();
  for(const q of list){if(shirtOk(q,q.shirt)&&!used.has(q.shirt))used.add(q.shirt);else q.shirt=null;}
  for(const q of list)if(q.shirt==null){q.shirt=freeShirt(q,q.team);if(q.shirt!=null)used.add(q.shirt);}
};
function shFamilyFix(){
  if(!state?.players||state.shirtFamFix)return;
  const owners=new Set([...parentOf.values()]);
  for(const o of owners){
    const seen=new Set();let dup=false;
    for(const t of reserveTeams(o))for(const q of squad(t))if(!q.retired&&Number.isInteger(q.shirt)){if(seen.has(q.shirt))dup=true;seen.add(q.shirt);}
    if(dup)normalizeShirts(o);
  }
  state.shirtFamFix=true;
}
renderView=(prev=>function(){try{shFamilyFix();}catch(e){console.error(e);}prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
