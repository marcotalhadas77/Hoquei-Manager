"""V5.33 · O castigo cumpre-se na competição em que o jogador foi expulso (correção do utilizador ao v532).
- Castigado no campeonato = falha os próximos jogos do campeonato; pode jogar a taça e a Europa entretanto.
- Enquanto não cumprir, não pode jogar por outra equipa do clube (equipa B / equipa A), em nenhuma competição
  oficial; esses jogos não contam para o castigo.
- Jogos particulares não contam. Quem muda de clube cumpre na mesma competição no clube novo."""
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
// ===== V5.33 · Castigo cumprido na competição da expulsão =====
// a jogar por outra equipa do mesmo clube (A ↔ B) enquanto tem castigo por cumprir
function c533OtherTeam(p,team=p.team){
  return p.banTeam!=null&&team!==p.banTeam&&owningClub(team)===owningClub(p.banTeam);
}
function c533Any(p){return Object.values(p.competitionBans??{}).some(n=>n>0);}
bannedFor=function(p,label){
  if(!c532Official(label))return false;
  return (p.competitionBans?.[label]??0)>0||(c533Any(p)&&c533OtherTeam(p));
};
kickoffBans=function(home,away,label,day){
  const ids=new Set();
  for(const team of [home,away]){
    const players=squad(team);
    if(c532Official(label))for(const p of players){
      const here=(p.competitionBans?.[label]??0)>0,other=c533Any(p)&&c533OtherTeam(p,team);
      if(!here&&!other)continue;
      ids.add(p.id);
      // só cumpre na mesma competição e pela equipa em que foi castigado
      if(here&&!other){
        if(--p.competitionBans[label]<=0)delete p.competitionBans[label];
        if(!c533Any(p))delete p.banTeam;
      }
    }
    const eligible=players.filter(p=>!playerUnavailable(p,day)&&!ids.has(p.id));
    const keepers=eligible.filter(p=>p.role==='GR').length;
    const names=new Set(state.players.map(p=>p.name));
    for(const [role,count] of [['GR',Math.max(0,1-keepers)],['DefesaMedio',Math.max(0,4-(eligible.length-keepers))]]){
      for(let i=0;i<count;i++)academyPlayer(state,team,role,names);
    }
  }
  return ids;
};
plBans=function(){
  for(const p of ixSquad()){
    const tot=Object.values(p.competitionBans??{}).reduce((a,b)=>a+b,0),seen=p.banSeen??0;
    if(tot>seen){const label=Object.entries(p.competitionBans).find(([,v])=>v>0)?.[0];
      pushNews({kind:'injury',mine:true,team:state.team,pid:p.id,banLabel:label,actions:['appeal','acceptban'],
        text:p.name+' foi castigado com '+tot+(tot===1?' jogo':' jogos')+' de suspensão em '+label+'. Cumpre nos próximos jogos dessa competição e até lá não pode jogar por outra equipa do clube.'});}
    p.banSeen=tot;
  }
};
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
