"""V6.90 — equipamentos do editor no 3D (opção «1»: o jogo veste os jogadores com o que se pinta no editor).
O editor de equipamentos fica à parte (ferramentas/editor, «Editor de equipamentos» no Ambiente de Trabalho) e exporta
equipamentos.json; esse ficheiro vai para base/equipamentos.json e entra no jogo em cada construção (`EQ90`).
Cada clube do 3D (`m3dClub`) leva o seu equipamento (`r.eq` = {m, alt, gk}): chave «cl:<clube>»; equipas B sem
equipamento próprio usam o do clube principal (`parentOf`); clubes provisórios das seleções (`nt22`) usam «nt:<país>».
O motor (ferramentas/motor3d/equip.js, que entra pelo patch v673) pinta-os como o boneco do editor, põe o alternativo
do visitante quando as cores chocam e o guarda-redes do editor; as camisolas passam todas pela conversão sRGB.
"""
import sys, os, json

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


kits = {}
f = os.path.join(RAIZ, 'base', 'equipamentos.json')
if os.path.exists(f):
    d = json.load(open(f, encoding='utf-8'))
    kits = d.get('kits', d) if isinstance(d, dict) else {}
    kits = {k: v for k, v in kits.items() if isinstance(v, dict) and (k.startswith('cl:') or k.startswith('nt:'))}
print('equipamentos do editor:', len(kits))
EQ = json.dumps({'kits': kits}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

JS = r"""
// ===== V6.90 · equipamentos do editor (base/equipamentos.json) para o 3D =====
const EQ90=__EQ__;
function eq90For(id){
  const K=EQ90.kits||{},c=clubs[id];if(!c)return null;
  if(c.nt22)return K['nt:'+c.name]||null;
  let e=K['cl:'+c.name];
  if(!e){const par=parentOf.get(id);if(par!=null&&clubs[par])e=K['cl:'+clubs[par].name];}
  return e&&!e.same?e:null;
}
m3dClub=(prev=>async function(id,full,P){
  const r=await prev(id,full,P);
  try{if(r){const e=eq90For(id);if(e)r.eq=e;}}catch(e){console.error(e);}
  return r;
})(m3dClub);
"""
once("\n// ===== V3.1 · Menu lateral", JS.replace('__EQ__', EQ) + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
