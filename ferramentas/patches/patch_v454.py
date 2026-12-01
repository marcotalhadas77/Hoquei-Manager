"""V4.54 · Motor jogada a jogada, fase 2: os jogos das outras equipas (simulados) usam as mesmas jogadas, em versão
rápida. O resultado continua a vir da força das equipas (igual ao que era, para não mexer no equilíbrio das ligas),
mas os marcadores e as assistências saem de quem ganhou os duelos das posses de bola (passe × corte, finta × marcação),
e cada jogador recebe uma nota (média da época p.mr, como no teu jogo)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

JS = r"""
// ===== V4.54 · Jogadas rápidas nos jogos das outras equipas =====
let plAi=null;
function plAiChains(team,att){
  const c=plAi.chains[team];if(c)return c;
  const other=team===plAi.home?plAi.away:plAi.home;
  let def=[];try{def=selection(other).slice(1).filter(Boolean);}catch{}
  const list=[],n=poisson(PL_POSS*matchLength);
  for(let i=0;i<n;i++){const r=plPossession(plAi,team===plAi.home?'a':'b',att,def,null);if(r)list.push(r);}
  for(const r of list){plAdd(plAi,r.shooter.id,'rem');}
  return plAi.chains[team]=list;
}
scorerFrom=(prev=>function(skaters,markedId=null){
  if(!plAi||!skaters?.length)return prev(skaters,markedId);
  try{
    const team=skaters[0].team,chains=plAiChains(team,skaters).filter(c=>skaters.includes(c.shooter));
    if(chains.length){
      const c=plPick(chains,x=>1.5+x.margin*.15);plAi.chains[team].splice(plAi.chains[team].indexOf(c),1);
      plAdd(plAi,c.shooter.id,'remP');plAi.lastAssist=c.assist&&skaters.includes(c.assist)?c.assist:null;plAi.lastShooter=c.shooter;
      plAi.goals.push({team,scorerId:c.shooter.id,assistId:plAi.lastAssist?.id??null});
      return c.shooter;
    }
  }catch(e){console.error(e);}
  const s=prev(skaters,markedId);plAi.lastShooter=s;plAi.lastAssist=undefined;plAi.goals.push({team:s.team,scorerId:s.id,assistId:null,fallback:true});
  return s;
})(scorerFrom);
supportPass=(prev=>function(skaters,shooter){
  if(plAi&&plAi.lastShooter===shooter&&plAi.lastAssist!==undefined){const a=plAi.lastAssist;plAi.lastAssist=undefined;return a;}
  const a=prev(skaters,shooter);
  if(plAi){const g=plAi.goals.at(-1);if(g&&g.fallback&&g.scorerId===shooter?.id)g.assistId=a?.id??null;}
  return a;
})(supportPass);
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  const already=state.playedMatches?.find(g=>g.home===home&&g.away===away&&g.label===label&&g.round===round);
  if(already||plAi)return prev(home,away,label,round,knockout,fixture);
  plCache=new Map();
  plAi={home,away,chains:{},goals:[],pst:{},plt:null};
  let game;
  try{game=prev(home,away,label,round,knockout,fixture);}
  finally{
    const ctx=plAi;plAi=null;
    try{
      if(game&&Number.isFinite(game.a)&&Number.isFinite(game.b)){
        const apps=new Set(Object.keys(ctx.pst).map(Number));
        for(const t of [home,away]){try{const k=selection(t)[0];if(k)apps.add(k.id);}catch{}}
        const g={home,away,a:game.a,b:game.b,pst:ctx.pst,appearances:[...apps],
          events:ctx.goals.map(x=>({type:'goal',team:x.team,scorerId:x.scorerId,assistId:x.assistId}))};
        for(const x of plRatings(g)){const p=state.players[x.id];if(!p)continue;if(p.mr?.y!==state.year)p.mr={y:state.year,n:0,s:0};p.mr.n++;p.mr.s=Math.round((p.mr.s+x.r)*10)/10;}
      }
    }catch(e){console.error(e);}
  }
  return game;
})(play);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
