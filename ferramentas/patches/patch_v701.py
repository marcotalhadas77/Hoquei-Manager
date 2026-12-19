"""V7.01 — recuperação ao intervalo (pergunta do utilizador «como é que a energia dos jogadores se gasta em jogo?» →
«está bom então?» → medição numa época simulada → «Sim, põe»).

Medido (carreira sem clube, novembro a meados de janeiro, ≈ 24 500 presenças): entre jogos a energia está bem
(titulares chegam com 95% em média, 72% com 2 jogos em 2 dias); dentro do jogo os titulares acabam perto de 65% e o
guarda-redes passa de 96% a 67%. Faltava o intervalo: aos 25 minutos ninguém recuperava nada.
Agora ao intervalo todos os convocados recuperam o que recuperariam em 10 minutos no banco (0,85% por minuto, como o
`recoverBench`): +8,5%, sem passar a energia com que começaram o jogo. No jogo ao vivo (`queueMinute` embrulhado,
uma vez quando o relógio chega aos 25, nunca no prolongamento nem nos penáltis, `live.ht701`) e nos jogos simulados
(depois do bloco dos 20–30 minutos, `h701Rest`).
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


once("      recoverBench(called,five,opening,10);\n    }\n    for(const id of returning){",
     "      recoverBench(called,five,opening,10);\n      if(elapsed===20)h701Rest(called,opening);\n    }\n    for(const id of returning){",
     'simulados')

JS = r"""
// ===== V7.01 · recuperação ao intervalo =====
const H701={min:10,rate:.85};
function h701Rest(ids,opening){
  for(const id of ids??[]){
    const p=state.players[id],o=opening?.[id];
    if(!p||o==null||!(p.fitness<o))continue;
    p.fitness=Math.min(o,p.fitness+H701.rate*H701.min);
  }
}
queueMinute=(prev=>function(live){
  const r=prev(live);
  try{
    if(live&&!live.ht701&&!live.et&&!live.so&&live.minute>=25&&live.minute<matchLength){
      live.ht701=1;
      h701Rest(live.called,live.openingEnergy);
      h701Rest(live.opponentCalled,live.openingEnergy);
    }
  }catch(e){console.error(e);}
  return r;
})(queueMinute);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
