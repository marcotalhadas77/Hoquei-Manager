"""V4.58 · Motor de jogo afinado com resultados reais do Campeonato Placard (zerozero: 2025/26 jornadas 1–5 e 7–26,
2026/27 jornadas 1–4; 202 jogos: 7,33 golos por jogo, 14% de empates, 53% de vitórias em casa, diferenças 0/1/2/3–4/5+ =
14/22/21/22/21%).
- duelos menos decisivos (as diferenças de qualidade pesavam demais → goleadas a mais e poucos empates);
- golo por remate perigoso 59% nos jogos simulados (7,3 golos por jogo);
- vantagem de jogar em casa reforçada (+14% nas jogadas da equipa da casa, −8% na visitante), também no teu jogo ao vivo
  (exceto em campo neutro);
- nos jogos simulados os golos são contados oportunidade a oportunidade (cada remate perigoso é golo ou não), em vez de um
  segundo sorteio sobre o total — menos resultados extremos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("let PL_DNG=.1,PL_GOAL=.66;const PLK={m1:.009,m2:.012,d:.006,rateExp:.4};",
     "let PL_DNG=.1,PL_GOAL=.59;const PLK={m1:.005,m2:.0065,d:.0035,rateExp:.2};const PL_HOME=[1.14,.92];", "consts")
# jogos simulados: vantagem de casa + golos contados oportunidade a oportunidade
once("        const sides={a:plSide(a,planOf(ta),prev(a,d,homeBonus)),b:plSide(d,planOf(td),prev(d,a,0))};",
     "        const sides={a:plSide(a,planOf(ta),prev(a,d,homeBonus)),b:plSide(d,planOf(td),prev(d,a,0))};\n        if(homeBonus>0){sides.a.rate*=PL_HOME[0];sides.b.rate*=PL_HOME[1];}", "ai-home")
once("        plAi.xg.set(a,plClamp(xa,.3,10));plAi.xg.set(d,plClamp(xb,.3,10));",
     "        plAi.xg.set(a,plClamp(xa,.3,10));plAi.xg.set(d,plClamp(xb,.3,10));\n"
     "        const draw=(list,keeper)=>list.reduce((s,c)=>s+(Math.random()<plGoalProb(c.shooter,keeper)?1:0),0);\n"
     "        plAi.goalsOf=new Map([[plAi.xg.get(a),draw(res.a,d.keeper)],[plAi.xg.get(d),draw(res.b,a.keeper)]]);", "ai-draw")
# teu jogo ao vivo: vantagem de casa (a equipa da casa é sempre o lado 'a')
once("    const sides=own==='a'?{a:sOwn,b:sRiv}:{a:sRiv,b:sOwn};",
     "    const sides=own==='a'?{a:sOwn,b:sRiv}:{a:sRiv,b:sOwn};\n    if(!live.neutral){sides.a.rate*=PL_HOME[0];sides.b.rate*=PL_HOME[1];}", "live-home")

JS = r"""
// ===== V4.58 · golos contados oportunidade a oportunidade nos jogos simulados =====
poisson=(prev=>function(l){
  if(plAi?.goalsOf?.has(l)){const v=plAi.goalsOf.get(l);plAi.goalsOf.delete(l);return v;}
  return prev(l);
})(poisson);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
