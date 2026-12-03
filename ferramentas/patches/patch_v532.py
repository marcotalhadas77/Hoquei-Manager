"""V5.32 · Regras dos cartões e dos castigos (indicação do utilizador) e superioridade sem compensação.
- Superioridade numérica: deixa de haver menos oportunidades fora da superioridade (`PP531.cut` = 0; o utilizador:
  «o hóquei tem muitos golos»), os golos em superioridade somam-se aos outros.
- Cartão amarelo: o 2.º amarelo no mesmo jogo = vermelho por acumulação: expulso do jogo, SEM castigo para os jogos
  seguintes (antes ficava 1 jogo de fora).
- Cartão azul: 2 minutos com menos um (sem substituir o castigado) e livre direto só em situação clara de golo
  (já era assim, v475). O 3.º azul do mesmo jogador no mesmo jogo = vermelho: expulso + 1 jogo de castigo.
- Cartão vermelho direto (raro, `C532.red`): expulso + 1 jogo de castigo.
- Cumprimento do castigo: nos jogos oficiais da equipa (escalão) em que foi castigado, em qualquer competição
  (`p.banTeam`); enquanto não cumprir não joga por nenhuma equipa do clube (equipa A ou B). Jogos particulares não
  contam. Jogadores que mudam de clube cumprem no clube novo.
- Jogos simulados com as mesmas regras (`simulateCards`)."""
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
// ===== V5.32 · Regras dos cartões e castigos =====
PP531.cut=0;
// red = parte dos cartões que é vermelho direto (≈ 1 em cada 10 jogos)
const C532={red:.02};
function c532Official(label){return Boolean(label)&&label!=='Jogo particular';}
banPlayer=function(p,label){
  const bans=p.competitionBans??={};
  bans[label]=(bans[label]??0)+1;
  p.banTeam=p.team;
};
// castigado = fora de todos os jogos oficiais de qualquer equipa do clube até cumprir
bannedFor=function(p,label){
  if(!c532Official(label))return false;
  return Object.values(p.competitionBans??{}).some(n=>n>0);
};
kickoffBans=function(home,away,label,day){
  const ids=new Set();
  for(const team of [home,away]){
    const players=squad(team);
    if(c532Official(label))for(const p of players.filter(p=>bannedFor(p,label))){
      ids.add(p.id);
      const bt=p.banTeam??team;
      // só cumpre nos jogos da equipa em que foi castigado (se mudou de clube, cumpre no clube novo)
      if(bt===team||owningClub(bt)!==owningClub(team)){
        const k=Object.keys(p.competitionBans).find(k=>p.competitionBans[k]>0);
        if(k!=null&&--p.competitionBans[k]<=0)delete p.competitionBans[k];
        if(!Object.values(p.competitionBans).some(n=>n>0))delete p.banTeam;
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
addCard=function(live,side,color){
  const team=side==='a'?live.home:live.away;
  const onRink=activeFive(live,team);
  if(onRink.length<2)return addTeamFoul(live,side);
  let iso=false;try{iso=Boolean(bpIso);}catch{}
  if(color!=='red'&&!iso&&!live.so&&Math.random()<C532.red)color='red';
  const count=addTeamFoul(live,side,false);
  const player=state.players[disciplinePick(onRink.slice(1))];
  const event={type:'card',minute:live.minute,team,name:player.name,playerId:player.id,color};
  const mine=e=>e.type==='card'&&e.team===team&&!e.doubleYellow&&!e.thirdBlue&&(e.playerId===undefined?e.name===player.name:e.playerId===player.id);
  const secondYellow=color==='yellow'&&live.events.some(e=>mine(e)&&e.color==='yellow');
  const thirdBlue=color==='blue'&&live.events.filter(e=>mine(e)&&e.color==='blue').length>=2;
  if(color==='red')event.directRed=true;
  live.events.push(event);
  if(secondYellow){
    live.events.push({...event,color:'red',doubleYellow:true});
    (live.expulsions??=[]).push(player.id);
  }
  if(thirdBlue){
    live.events.push({...event,color:'red',thirdBlue:true});
    (live.expulsions??=[]).push(player.id);
    banPlayer(player,live.label);
  }
  if(color==='red'){
    (live.expulsions??=[]).push(player.id);
    banPlayer(player,live.label);
  }
  if(color==='blue'||color==='red'||secondYellow){
    (live.suspensions??=[]).push({id:player.id,team,until:live.minute+2});
    awardDirect(live,side,color==='blue'?'blue':'red');
  }else if(isDirectFoul(count))awardDirect(live,side,'foul');
};
playByPlay=(prev=>function(e,index){
  try{
    if(e?.type==='card'&&e.color==='red'){
      if(e.thirdBlue)return 'Terceiro cartão azul para '+reportName(e.name)+' neste jogo: vermelho e expulsão. Fica de fora do próximo jogo.';
      if(e.directRed)return 'Cartão vermelho direto para '+reportName(e.name)+'! Expulso do jogo, livre direto e castigo de 1 jogo.';
      if(e.doubleYellow)return 'Segundo amarelo para '+reportName(e.name)+': vermelho por acumulação e livre direto. Sai do jogo, mas não fica castigado para o próximo.';
    }
  }catch{}
  return prev(e,index);
})(playByPlay);
simulateCards=function(skaters,fouls,label){
  const cautions=new Set(),blues=new Map(),dismissed=new Set(),C=GS.cur,team=skaters[0]?.team;
  let yellow=0,blue=0;
  for(let i=0;i<fouls;i++){
    const eligible=skaters.filter(p=>!dismissed.has(p.id));
    if(!eligible.length)break;
    const draw=Math.random();
    if(draw>=.21)continue;
    const p=state.players[disciplinePick(eligible.map(q=>q.id))];
    if(draw<.21*C532.red){dismissed.add(p.id);banPlayer(p,label);if(C)C.cards.push([p.id,'r',team]);continue;}
    if(draw<.075){
      blue++;if(C)C.cards.push([p.id,'b',team]);
      const n=(blues.get(p.id)??0)+1;blues.set(p.id,n);
      if(n>=3){dismissed.add(p.id);banPlayer(p,label);if(C)C.cards.push([p.id,'r',team]);}
    }else{
      yellow++;
      if(cautions.has(p.id)){dismissed.add(p.id);if(C)C.cards.push([p.id,'r',team]);}
      else{cautions.add(p.id);if(C)C.cards.push([p.id,'y',team]);}
    }
  }
  return {yellow,blue,red:dismissed.size};
};
plBans=function(){
  for(const p of ixSquad()){
    const tot=Object.values(p.competitionBans??{}).reduce((a,b)=>a+b,0),seen=p.banSeen??0;
    if(tot>seen){const label=Object.entries(p.competitionBans).find(([,v])=>v>0)?.[0];
      pushNews({kind:'injury',mine:true,team:state.team,pid:p.id,banLabel:label,actions:['appeal','acceptban'],
        text:p.name+' foi castigado com '+tot+(tot===1?' jogo':' jogos')+' de suspensão (expulso em '+label+'). Cumpre nos próximos jogos oficiais da equipa e até lá não pode jogar por nenhuma equipa do clube.'});}
    p.banSeen=tot;
  }
};
// gravações antigas: castigos por 2.º amarelo já dados continuam (não há maneira de os distinguir)
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
