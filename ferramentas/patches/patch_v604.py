"""V6.04 · Internacionalizações reais (pedido do utilizador: «colocar todas as internacionalizações e golos nos
jogadores, para depois irem somando»).
- Fonte: zerozero.pt, página «Jogadores» de cada seleção masculina (todas as competições), recolhida a 08/12/2026
  (`base/selecoes/zerozero_internacionalizacoes.txt`) e ligada aos jogadores do jogo pela
  `ferramentas/internacionalizacoes_dados.py` → `base/selecoes/internacionalizacoes.json`
  [seleção, nome na base, nascimento, jogos, golos, tipo 'db'|'nt92'].
- Cada jogador ligado começa com os jogos e golos reais em `p.nt91` {c, g} (o mesmo contador das V5.91/V5.92), que
  depois soma as convocatórias e os golos das provas das seleções na carreira. `p.nt91.r604` guarda o valor real.
- Ligação no jogo: jogadores da base pelo nome no plantel inicial (`realDb.rosters`) + data de nascimento → `p.db`;
  jogadores livres das seleções (V5.92, `NT92_P`) pelo nome.
- Carreira nova: aplicado no início (`startSeason`). Carreiras já começadas: aplicado uma vez ao abrir (`validate`),
  somado ao que já jogaram (`s.nt604`).
- Jogadores sem nacionalidade na base ficam com a da seleção por que jogaram (`nt604Nat`, em cada abertura: a validação
  refaz a nacionalidade a partir da base). Nas carreiras já começadas sai a «estreia» que a carreira lhes tinha dado.
- Como `p.nt91.c` já não começa a zero, a notícia de estreia só sai a quem nunca foi internacional (já era assim:
  só quando o contador passa a 1)."""
import json
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")
DATA = json.loads((ROOT / 'base' / 'selecoes' / 'internacionalizacoes.json').read_text(encoding='utf-8'))


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.04 · Internacionalizações reais (zerozero, 08/12/2026) a somar na carreira =====
const NT604=""" + json.dumps(DATA, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + r""";
function nt604Apply(s){
  if(!s||!Array.isArray(s.players)||s.nt604)return;
  const key=new Map();
  for(const r of Object.values(realDb.rosters??{}))for(const e of r??[])if(e)key.set(e[0]+'|'+(realDb.players[e[2]]?.[2]??''),e[2]);
  const byDb=new Map(),byName=new Map();
  for(const [c,n,b,j,g,t] of NT604){
    if(t==='db'){const k=key.get(n+'|'+(b??''));if(k!=null)byDb.set(k,[j,g,c]);}
    else byName.set(nationalityKey(n),[j,g,c]);
  }
  for(const p of s.players){
    if(!p)continue;
    let x=p.db!=null?byDb.get(p.db):null;
    if(!x&&p.db==null&&Number.isInteger(p.nt92y)){const y=byName.get(nationalityKey(p.name));if(y&&(!p.nationality||p.nationality===y[2]))x=y;}
    if(!x||p.nt91?.r604)continue;
    const r=p.nt91??={c:0,g:0};r.c+=x[0];r.g+=x[1];r.r604=[x[0],x[1],x[2]];
    delete r.d;  // já era internacional: a «estreia» desta carreira não foi estreia
  }
  s.nt604=1;
}
// jogadores sem nacionalidade na base: a seleção por que jogaram diz qual é (a validação volta a pô-la a vazio)
function nt604Nat(s){
  for(const p of s?.players??[])if(p&&!p.nationality&&p.nt91?.r604?.[2])p.nationality=p.nt91.r604[2];
}
validate=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{const x=r&&r.players?r:s;nt604Apply(x);nt604Nat(x);}catch(e){console.error(e);}
  return r;
})(validate);
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{nt604Apply(s);nt604Nat(s);}catch(e){console.error(e);}
  return r;
})(startSeason);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print(f"V6.04 aplicado: internacionalizações reais de {len(DATA)} jogadores")
