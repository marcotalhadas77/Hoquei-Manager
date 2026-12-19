"""V6.96 — patrocínios no 3D (pedido do utilizador «Patrocínios nas camisolas e nos calções, como fazer e como fica?»,
imagens aprovadas versoes/previa_patrocinios_3d.png e previa_patrocinios_editor_*.png, «Sim, avança»).
Cada clube do 3D (`m3dClub`) leva os patrocinadores que tem assinados (`state.sp7`, V5.27) da camisola e dos calções em
`r.spk` = {c: [empresa, logótipo|null], s: [empresa, logótipo|null]} (logótipos de `SP7_LOGO`, V5.29); equipas B sem
patrocínio usam os do clube principal; seleções não têm. O motor (ferramentas/motor3d/patro.js + jogo3d.js, que entram
pelo patch v673) põe o logótipo no peito (por baixo do emblema, também no guarda-redes) e atrás nos calções, com a cor
escolhida no Editor de equipamentos (`k.sp`) ou automática.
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
// ===== V6.96 · patrocinadores da camisola e dos calções para o 3D =====
function sp96For(id){
  const c=clubs[id];if(!c||c.nt22)return null;
  let s=null;try{s=sp7S();}catch{}
  if(!s||!s.c)return null;
  const yr=state.year,ok=d=>d&&d.co&&(d.y0==null||d.y0<=yr)?d:null;
  let rec=s.c[id],sh=ok(rec?.shirt),so=ok(rec?.shorts);
  const par=parentOf.get(id);
  if(!sh&&!so&&par!=null){rec=s.c[par];sh=ok(rec?.shirt);so=ok(rec?.shorts);}
  if(!sh&&!so)return null;
  const one=d=>d?[d.co,sp7LogoSrc(d.co)]:null;
  return {c:one(sh),s:one(so)};
}
m3dClub=(prev=>async function(id,full,P){
  const r=await prev(id,full,P);
  try{if(r&&full){const x=sp96For(id);if(x)r.spk=x;}}catch(e){console.error(e);}
  return r;
})(m3dClub);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
