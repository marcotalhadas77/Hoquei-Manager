"""V4.56 · Táticas variadas nos outros clubes + livres diretos com probabilidade:
- o estilo de cada clube passa a vir do seu treinador (treinador novo traz estilo novo);
- antes de cada jogo o treinador adapta a tática ao adversário: contra equipas mais fortes muitas vezes fecha-se
  (bloco baixo e contra-ataque), contra mais fracas pode pressionar alto, e às vezes surpreende com outro sistema;
- entrosamento também nos outros clubes (state.famAI): o sistema do treinador sobe com os jogos (+1 por jogo),
  treinador novo começa nos 50%; adaptar a tática ao adversário custa entrosamento (mesma conta da tua equipa);
- livres diretos: deixam de ser «certo/impossível» conforme quem é melhor; probabilidade 42% ± 6,5% por ponto de
  diferença entre o marcador e o guarda-redes (entre 10% e 85%)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("  return difference===0?Math.random()<.5:difference>0;",
     "  return Math.random()<Math.max(.1,Math.min(.85,.42+.065*difference));", "direct")

JS = r"""
// ===== V4.56 · Táticas variadas e entrosamento nos outros clubes =====
const profileByLabel=l=>coachProfiles.find(p=>p.label===l);
function coachStyle(team){
  const c=clubs[team];let co=null;try{co=clubCoach(team);}catch{}
  const seed=co?(co.id*7+String(co.first??'').length*3+String(co.last??'').length):(c.id+c.country+c.seed);
  return coachProfiles[Math.abs(seed)%coachProfiles.length];
}
function aiMatchPlan(team,opp,prof){
  let diff=0;try{diff=clubStrength(team)-clubStrength(opp);}catch{}
  const r=Math.random();
  if(diff<=-1.2&&r<.55)return {...(profileByLabel('Bloco baixo e contra-ataque')??prof).plan};
  if(diff>=1.2&&r<.45)return {...(profileByLabel('Pressão alta')??prof).plan};
  if(r>.88){const o=coachProfiles[Math.floor(Math.random()*coachProfiles.length)];return {...o.plan};}
  return {...prof.plan};
}
opponentProfile=(prev=>function(team){
  let prof;try{prof=state?.coaches&&clubs[team]?coachStyle(team):prev(team);}catch{prof=prev(team);}
  if(plAi&&(team===plAi.home||team===plAi.away)&&team!==state.team){
    plAi.plans??={};
    if(!plAi.plans[team])plAi.plans[team]=aiMatchPlan(team,team===plAi.home?plAi.away:plAi.home,prof);
    return {...prof,plan:plAi.plans[team]};
  }
  return prof;
})(opponentProfile);
opponentPlan=function(live,team){
  if(!live.aiPlan||live.aiPlanTeam!==team){live.aiPlan=aiMatchPlan(team,state.team,opponentProfile(team));live.aiPlanTeam=team;}
  return {...live.aiPlan,...opponentAdjustments[live.opponentMode??'base'].plan};
};
function aiFamEntry(team){
  const f=state.famAI??={};let co=null;try{co=clubCoach(team)?.id??null;}catch{}
  let e=f[team];
  if(!e||e.c!==co){e=f[team]={c:co,k:famKey(coachStyle(team).plan),v:e?50:70};}
  return e;
}
function aiFamOf(team,plan){
  const e=aiFamEntry(team),a=e.k.split('|'),b=famKey(plan).split('|');
  const same=a.filter((x,i)=>x===b[i]).length;
  return Math.round(e.v*(.2+.8*same/4));
}
function aiFamGrow(team,plan){try{const e=aiFamEntry(team);if(famKey(plan)===e.k)e.v=Math.min(100,e.v+1);}catch(e){console.error(e);}}
strength=(prev=>function(team,five,plan,instructions){
  const r=prev(...arguments);
  try{
    if(team!==state.team&&clubs[team]&&r){
      const f=famFactor(aiFamOf(team,plan??standardPlan));
      for(const k of ['organizedAttack','attackingTransition','organizedDefense','defensiveTransition'])if(Number.isFinite(r[k]))r[k]*=f;
    }
  }catch(e){console.error(e);}
  return r;
})(strength);
finishLive=(prev=>function(){
  const live=state?.match;let rival=null,plan=null;
  try{if(live&&!live.friendly){rival=live.home===state.team?live.away:live.home;plan=live.aiPlan;}}catch{}
  const r=prev();
  if(rival!=null&&plan)aiFamGrow(rival,plan);
  return r;
})(finishLive);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
# entrosamento da IA sobe nos jogos simulados (o contexto plAi tem os planos do jogo)
once("    const ctx=plAi;plAi=null;\n", "    const ctx=plAi;plAi=null;\n    try{for(const [t,pl] of Object.entries(ctx.plans??{}))if(!fixture.friendly)aiFamGrow(Number(t),pl);}catch(e){console.error(e);}\n", "aigrow")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
