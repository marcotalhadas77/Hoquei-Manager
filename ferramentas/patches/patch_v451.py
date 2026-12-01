"""V4.51 · Clubes que crescem:
1) A dimensão do clube (clubBase) passa a acompanhar a reputação que o clube ganha (state.clubReputations), em vez de
   ficar presa ao ranking mundial do início: interesse dos jogadores, propostas e respostas da IA, rumores, empréstimos,
   particulares e mercado de treinadores (vagas e convites) veem o clube como ele é agora.
   Ficam com a dimensão do início só as contas do arranque: níveis iniciais dos jogadores, calendários/sorteios,
   direção inicial, condições iniciais da formação e a validação das gravações.
2) Teto das condições dos clubes da IA pela reputação e pelo dinheiro (um clube pequeno rico ou que cresceu chega às
   5 estrelas / ao máximo das camadas jovens)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# 2) tetos da IA
once("const f=facilOf(id),cap=Math.min(5,Math.round(1+stars*.8)+1),cost=facilCost(id);",
     "const rep=clubReputation(state,id),cost=facilCost(id);\n    const cap=bal>=cost*12?5:Math.min(5,Math.max(2,Math.round((rep-45)/10)+(stars>=4?1:0)));const f=facilOf(id);", "cap-train")
once("const v=youthFacility(id),ycap=Math.min(95,facilityBase(id)+20);",
     "const v=youthFacility(id),ycap=Math.min(95,Math.max(facilityBase(id)+20,Math.round(clubReputation(state,id))+5,bal>=400000?95:0));", "cap-youth")

JS = r"""
// ===== V4.51 · A dimensão do clube acompanha a reputação =====
const clubBaseStatic=clubBase;
let baseStaticDepth=0;
clubBase=function(c){
  const st=clubBaseStatic(c);
  if(baseStaticDepth||!c||!state?.clubReputations)return st;
  const r=state.clubReputations[c.id];
  return Number.isFinite(r)?Math.round(r):st;
};
// contas do arranque e validação: dimensão do início
const staticBase=prev=>function(...a){baseStaticDepth++;try{return prev.apply(this,a);}finally{baseStaticDepth--;}};
validate=staticBase(validate);initBoard=staticBase(initBoard);rankedLeague=staticBase(rankedLeague);
createFrenchCup=staticBase(createFrenchCup);reviewedRating=staticBase(reviewedRating);facilityBase=staticBase(facilityBase);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
