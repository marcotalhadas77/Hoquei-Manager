"""V6.95 — pele escura nos jogadores de Angola e Moçambique no 3D (pedido do utilizador: «consegue-se pôr os africanos
com pele escura? castanho escuro? só com o boneco que temos» → tom «Mais escuro» da imagem versoes/pele_angola.png).

Cada jogador de um lance 3D leva `e.lk` = 1 quando a nacionalidade é Angola ou Moçambique (ou, sem nacionalidade na
base, quando joga num clube de Angola). O motor 3D (ferramentas/motor3d/jogo3d.js, `M3.look`) escurece a pele do
boneco (cara, orelhas, pescoço, braços; a cara do guarda-redes atrás da grade) e põe o cabelo e as sobrancelhas
pretos. Os outros jogadores ficam como estavam (o utilizador recusou cores de pele e cabelo para todos).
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
// ===== V6.95 · pele escura no 3D para os jogadores de Angola e Moçambique =====
const LK95_NAT=new Set(['Angola','Moçambique']),LK95_CTRY=new Set([10]);   // país 10 = Angola
function lk95Dark(p){
  if(!p)return 0;
  if(p.nationality)return LK95_NAT.has(p.nationality)?1:0;
  const c=clubs[p.team];return c&&LK95_CTRY.has(c.country)?1:0;
}
m3dRec=(prev=>function(L){const R=prev.apply(this,arguments);
  try{if(R&&R.ents&&R.ents.length){const want=new Set(R.ents.map(e=>e.pid)),by=new Map();
    for(const p of state.players)if(want.has(p.id))by.set(p.id,p);
    for(const e of R.ents)e.lk=lk95Dark(by.get(e.pid));}}catch(err){console.error(err);}
  return R;})(m3dRec);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
