"""V6.89 — Visão do clube e Ficha do clube › Direção lentas (pergunta do utilizador, «sim»).
Os objetivos das taças (`competitionGoals` na Visão do clube, `ob47CupRows` na Direção dos outros clubes) ordenam os
participantes de cada taça pela força (`squadStrength`) e a ordenação pedia a força do mesmo clube centenas de vezes;
cada pedido percorria a lista de todos os jogadores (13 580 na carreira do utilizador). Medido: Visão do clube 0,54 s,
Direção do FC Porto 0,2 s. Enquanto o ecrã é desenhado (`renderView`), os plantéis vêm do mapa do V5.90 (`SQ90`) e a
força de cada clube é contada uma só vez (`SS89`); no fim do desenho tudo é deitado fora (nada fica desatualizado).
Também: a validação aceita o jogo ao vivo no minuto 50 à espera do último lance (gravação nesse momento não abria).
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
// ===== V6.89 · contar os plantéis uma só vez enquanto o ecrã é desenhado =====
const SS89={on:0,m:null};
squadStrength=(prev=>function(team){
  if(!SS89.on||!SS89.m)return prev(team);
  if(SS89.m.has(team))return SS89.m.get(team);
  const v=prev(team);SS89.m.set(team,v);return v;
})(squadStrength);
renderView=(prev=>function(...a){
  if(!state)return prev(...a);
  SS89.on++;if(SS89.on===1)SS89.m=new Map();
  SQ90.on++;SQ90.map=null;SQ90.hd=undefined;
  try{return prev(...a);}
  finally{SQ90.on--;SQ90.map=null;SQ90.hd=undefined;SS89.on--;if(!SS89.on)SS89.m=null;}
})(renderView);
"""
# Gravação feita no último minuto do jogo ao vivo: desde a V6.83 o fim do jogo espera pelo último lance (minuto 50 sem
# nada por decidir) e a validação recusava esse momento («Jogo inválido.»): se o jogo gravasse aí, a carreira não abria.
# Ao abrir, o jogo continua e acaba no passo seguinte.
once("(live.minute===50&&!live.et&&!live.so&&!live.pendingDirect&&!live.pendingChance&&!live.actionQueue?.length)||",
     "", 'minuto 50')
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
