"""V5.84 · Itália: a Coppa Italia e a Supercoppa afastam os jogos do campeonato (pedido do utilizador «faz a 1, 2, 3»).

Em Portugal (V5.53), França (V5.61) e Alemanha (V5.62) um jogo do campeonato marcado para o dia de um jogo de taça
de uma das equipas passa para o dia livre seguinte. Em Itália isso não acontecia (item 12 de docs/liga_a_liga.md):
a Final Four da Coppa Italia (sábado 06/03 e domingo 07/03) calhava em cima de uma jornada da Serie A1 e as equipas
jogavam duas vezes no mesmo dia ou em dias seguidos. Agora os dias da Coppa Italia (`ci`) e da Supercoppa (`sc`)
entram no `ld53TeamDays`, como o `fr61TeamDays`/`de62TeamDays`.
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.84 · Itália: dias da Coppa Italia e da Supercoppa afastam os jogos do campeonato =====
const IT84_K=new Set(['ci','sc']);
const IT84T={st:null,key:'',m:new Map()};
function it84TeamDays(team){
  const key=state.year+'|'+[...IT84_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??0):'-';}).join(',');
  if(IT84T.st!==state||IT84T.key!==key){
    IT84T.st=state;IT84T.key=key;IT84T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!IT84T.m.has(id))IT84T.m.set(id,new Set());IT84T.m.get(id).add(d);};
    for(const k of IT84_K){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(IT84_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return IT84T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  let x=null;try{x=team==null||!state?null:it84TeamDays(team);}catch(e){console.error(e);}
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.84 aplicado: Coppa Italia e Supercoppa afastam os jogos do campeonato")
