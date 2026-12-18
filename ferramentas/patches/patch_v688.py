"""V6.88 — gravação do utilizador que não abria («HC Vasco da Gama 2028-29.hoquei», «Sim, corrige»).
Os pré-contratos do teu clube podem ser de 1 a 4 épocas (V5.41). No fim da época o jogo executa-os antes da mudança de
época com `years:x.years+1` (o contrato só começa na época seguinte), por isso um pré-contrato de 4 épocas ficava no
histórico das transferências com 5 épocas. A validação ao abrir só aceitava 1–4 («Histórico de transferências inválido.»)
e a carreira deixava de abrir (enquanto se jogava não se notava, porque só se valida ao abrir).
- a validação aceita 1–5 e acerta os registos de 5 épocas para 4 (o contrato do jogador não muda);
- daqui para a frente o registo fica com as épocas do pré-contrato (embrulho do `advanceSeason`).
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


once("""(t.seller!==freeAgent||t.fee===0)&&[1,2,3,4].includes(t.years)))
    throw Error('Histórico de transferências inválido.');""",
     """(t.seller!==freeAgent||t.fee===0)&&[1,2,3,4,5].includes(t.years)))
    throw Error('Histórico de transferências inválido.');
  for(const t of s.transfers)if(t.years===5)t.years=4;""", 'validar')

JS = r"""
// ===== V6.88 · pré-contratos de 4 épocas no histórico das transferências =====
// os pré-contratos são executados antes da mudança de época com mais uma época (o contrato começa na época seguinte);
// o registo da transferência fica com as épocas acordadas (antes um de 4 ficava com 5 e a gravação deixava de abrir)
advanceSeason=(prev=>function(...a){
  let L=null,y=null;
  try{y=state.year;L=(state.futureTransfers??[]).filter(x=>x.year===y).map(x=>[x.pid,x.buyer,x.years]);}catch{}
  const r=prev(...a);
  try{if(L&&L.length)for(const t of state?.transfers??[]){if(t.year!==y)continue;const m=L.find(q=>q[0]===t.player&&q[1]===t.buyer);if(m&&t.years===m[2]+1)t.years=m[2];}}catch(e){console.error(e);}
  return r;
})(advanceSeason);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
