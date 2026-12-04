"""V5.53 · Taça de Portugal e Europa nas datas reais (pedido do utilizador, datas aprovadas a 04/12/2026).
Cada uma destas provas tem a sua lista de datas por ronda (`LD53`) e é jogada no seu dia, sem esperar pelo calendário antigo
das taças (`state.round`):
- Taça de Portugal: fase regional 10/10 e 29/11, 32 avos 19/12 (reais); 16 avos 16/01, oitavos 13/02, quartos 14/03,
  Final Four 1–2/05 (estimadas, em dias sem campeonato nem Europa).
- WSE Champions League: grupos às quintas 26/11, 10/12, 07/01, 21/01, 11/02, 25/02; Final Eight 26, 29 e 30/05 (reais).
- WSE Cup: oitavos 12/12 e 23/01, quartos 27/02 e 13/03, Final Four 08 e 09/05 (reais).
Nas épocas seguintes as datas avançam semanas inteiras (o dia da semana fica igual).
Quando uma equipa tem uma destas provas no dia de um jogo do campeonato, esse jogo do campeonato passa para o dia livre
seguinte (jogo adiado, `state.ld52.pp`). As outras taças (Copa del Rey, Taça de França, Sul-Americano, Mundial)
continuam no calendário antigo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.53 · Taça de Portugal e Europa nas datas reais =====
const LD53=[
  {k:'por',label:'Taça de Portugal',cup:()=>state?.portugueseCup,slots:[1,4,7,12,18,22,30,31],
   d:['2026-10-10','2026-11-29','2026-12-19','2027-01-16','2027-02-13','2027-03-14','2027-05-01','2027-05-02']},
  {k:'cl',label:cups[0],idx:0,cup:()=>state?.clubCups?.[0],slots:[5,8,11,14,17,20,24,27,30],
   d:['2026-11-26','2026-12-10','2027-01-07','2027-01-21','2027-02-11','2027-02-25','2027-05-26','2027-05-29','2027-05-30']},
  {k:'wc',label:cups[1],idx:1,cup:()=>state?.clubCups?.[1],slots:[6,9,13,16,23,28],
   d:['2026-12-12','2027-01-23','2027-02-27','2027-03-13','2027-05-08','2027-05-09']}
];
const LD53E=new Set(),LD53T={st:null,sig:'',m:new Map()};
function ld53Comp(g){return g?LD53.find(c=>c.label===g.label):null;}
function ld53IsDated(g){
  if(!g||g.slot===undefined||g.openingDay!==undefined)return false;
  const c=ld53Comp(g);return Boolean(c&&c.slots.includes(g.slot));
}
function ld53Day(g,year=state.year){
  if(!ld53IsDated(g))return null;
  const c=ld53Comp(g);
  return Date.parse(c.d[c.slots.indexOf(g.slot)]+'T00:00:00Z')+ld52Shift(year);
}
function ld53S(){
  const L=ld52S();
  if(!L.cs){L.cs={};for(const c of LD53)L.cs[c.k]=c.slots.filter(s=>s<state.round).length;}
  return L;
}
function ld53Done(c){const cup=c.cup();return !cup||(ld53S().cs[c.k]??0)>=c.slots.length;}
function ld53Next(c){const i=ld53S().cs[c.k]??0;return i<c.slots.length?c.slots[i]:null;}
function ld53Own(){
  if(typeof unemp==='function'&&unemp())return [];
  const out=[];
  for(const c of LD53){
    const cup=c.cup(),slot=ld53Next(c);if(!cup||slot===null)continue;
    out.push(...cup.schedule.filter(g=>g.slot===slot&&(g.home===state.team||g.away===state.team)));
  }
  return out;
}
function ld53PorAdvance(cup,slot,fixtures){
  const regional=portugueseCup.regional.indexOf(slot);
  if(regional!==-1){
    cup.regions=cup.regions.map((region,i)=>{
      const played=fixtures.filter(g=>g.region===i);
      const losers=new Set(played.map(g=>{const r=cup.games.find(x=>compareCupGame(g,x));return r?.winner===g.home?g.away:g.home;}));
      return region.filter(id=>!losers.has(id));
    });
    if(regional===0)addPortugueseRegionalRound(cup,1);
    else addPortugueseNationalRound(cup,[...cup.national,...cup.regions.flat()],0);
    return;
  }
  const national=portugueseCup.national.indexOf(slot);
  if(national===-1)return;
  const winners=cup.games.filter(g=>g.slot===slot).map(g=>g.winner);
  if(national===portugueseCup.national.length-1)cup.champion=winners[0];
  else addPortugueseNationalRound(cup,winners,national+1);
}
function ld53CatchUp(day){
  const L=ld53S(),me=ld52Me();let n=0;
  for(const c of LD53){
    const cup=c.cup();if(!cup)continue;
    for(let guard=0;guard<12;guard++){
      const i=L.cs[c.k]??0;if(i>=c.slots.length)break;
      const slot=c.slots[i];
      if(ld53Day({label:c.label,slot})>day)break;
      const fx=cup.schedule.filter(g=>g.slot===slot);
      if(me!=null&&fx.some(g=>(g.home===me||g.away===me)&&!(state.playedMatches??[]).some(m=>compareCupGame(m,g))))break;
      for(const f of fx){
        const game=play(f.home,f.away,f.label,f.round,f.knockout,f);
        cup.games.push(game);
        if([game.home,game.away].includes(state.team))state.latest.push(game);
      }
      if(c.k==='por')ld53PorAdvance(cup,slot,fx);else advanceClubCup(cup,clubCupRules[c.idx],slot);
      L.cs[c.k]=i+1;n++;
    }
  }
  return n;
}
function ld53TeamDays(team){
  if(team==null||!state)return LD53E;
  const sig=state.year+'|'+LD53.map(c=>c.cup()?.schedule?.length??0).join(',');
  if(LD53T.st!==state||LD53T.sig!==sig){
    LD53T.st=state;LD53T.sig=sig;LD53T.m=new Map();
    for(const c of LD53)for(const g of c.cup()?.schedule??[]){
      const d=ld53Day(g);if(d==null)continue;
      for(const id of [g.home,g.away]){if(!LD53T.m.has(id))LD53T.m.set(id,new Set());LD53T.m.get(id).add(d);}
    }
  }
  return LD53T.m.get(team)??LD53E;
}
// datas: estas provas pela sua tabela; jogo do campeonato no mesmo dia → dia livre seguinte (adiado)
ld52Cup=(prev=>function(game,year,t){
  const d=ld53Day(game,year);if(d!=null)return d;
  const x=prev(game,year,t);
  // outras taças (calendário antigo): nunca no dia de Taça de Portugal/Europa de uma das equipas
  if(game?.slot===undefined||game.openingDay!==undefined||game.friendly||game.home==null||year!==state?.year||!state?.groups)return x;
  const h=ld53TeamDays(game.home),a=ld53TeamDays(game.away);
  if(!h.has(x)&&!a.has(x))return x;
  const lh=ld52Busy(game.home,year),la=ld52Busy(game.away,year);
  for(const k of [1,-1,2,-2,3,-3,4,5,6]){const y=x+k*DAY52;if(!h.has(y)&&!a.has(y)&&!lh.has(y)&&!la.has(y))return y;}
  return x;
})(ld52Cup);
ld52Game=(prev=>function(game,year=state.year){
  const t=prev(game,year);
  if(t==null||year!==state?.year||game?.home==null)return t;
  const h=ld53TeamDays(game.home),a=ld53TeamDays(game.away);
  if(!h.has(t)&&!a.has(t))return t;
  const lh=ld52Busy(game.home,year),la=ld52Busy(game.away,year);
  for(let k=1;k<=14;k++){const x=t+k*DAY52;if(!h.has(x)&&!a.has(x)&&!lh.has(x)&&!la.has(x))return x;}
  return t;
})(ld52Game);
// jornadas por dia, com jogos adiados, e depois estas provas
ld52CatchUp=function(day){
  const L=ld52S(),me=ld52Me();let n=0;L.pp??=[];
  const played=(g,round,h,a)=>(state.playedMatches??[]).some(m=>m.label===leagues[g]&&m.round===round&&m.home===h&&m.away===a);
  const run=(g,round,home,away)=>{
    const game=play(home,away,leagues[g],round,false);
    state.games.push(game);
    if(home===state.team||away===state.team)state.latest.push(game);
    n++;
  };
  for(let i=0;i<L.pp.length;i++){
    const [g,round,home,away]=L.pp[i];
    if(ld52Game({label:leagues[g],round,home,away})>day)continue;
    if(me!=null&&(home===me||away===me)&&!played(g,round,home,away))continue;
    run(g,round,home,away);L.pp.splice(i--,1);
  }
  for(let g=0;g<leagues.length;g++){
    const promo=promotionGroups.includes(g);
    if(promo&&!ld52RegDone(g))continue;
    if(!promo&&(L.lr[g]??0)>=ld52R(g))continue;
    if(ld52Day(g,L.lr[g]??0)>day)continue;
    const sch=leagueSchedule(g);
    while((L.lr[g]??0)<sch.length){
      const k=L.lr[g]??0;
      if(ld52Day(g,k)>day)break;
      const round=k+1+(promo?regularLength:0),pairs=sch[k];
      const dOf=p=>ld52Game({label:leagues[g],round,home:p[0],away:p[1]});
      const mine=me!=null?pairs.find(p=>p.includes(me)):null;
      if(mine&&dOf(mine)<=day&&!played(g,round,mine[0],mine[1]))break;
      for(const p of pairs){if(dOf(p)>day)L.pp.push([g,round,p[0],p[1]]);else run(g,round,p[0],p[1]);}
      L.lr[g]=k+1;
    }
  }
  return n+ld53CatchUp(day);
};
ld52OwnLeague=(prev=>function(){
  if(typeof unemp==='function'&&unemp())return [];
  const out=prev(),me=state.team;
  for(const [g,round,home,away] of ld52S().pp??[])if(home===me||away===me)out.push({home,away,label:leagues[g],round,knockout:false});
  return out.concat(ld53Own());
})(ld52OwnLeague);
ld52AllDone=(prev=>function(){return prev()&&!(ld52S().pp?.length)&&LD53.every(ld53Done);})(ld52AllDone);
ld52LeagueOnly=(prev=>function(){return prev()||(state.playedMatches??[]).some(ld53IsDated);})(ld52LeagueOnly);
ld52Idle=(prev=>function(){
  const t=prev();if(state.round<seasonLength)return t;
  let m=Infinity;
  for(const [g,round,home,away] of ld52S().pp??[])m=Math.min(m,ld52Game({label:leagues[g],round,home,away}));
  for(const c of LD53)if(!ld53Done(c))m=Math.min(m,ld53Day({label:c.label,slot:ld53Next(c)}));
  return Number.isFinite(m)?Math.min(t,Math.max(m,state.today??m)):t;
})(ld52Idle);
// o calendário antigo das taças deixa de jogar estas provas
clubCupGamesAt=(prev=>function(slot){return prev(slot).filter(g=>!ld53IsDated(g));})(clubCupGamesAt);
finishPortugueseCupRound=function(){};
finishClubCupRound=function(){
  (state.clubCups??[]).forEach((cup,i)=>{
    if(LD53.some(c=>c.idx===i))return;
    for(const fixture of cup.schedule.filter(g=>g.slot===state.round)){
      const game=play(fixture.home,fixture.away,fixture.label,fixture.round,fixture.knockout,fixture);
      cup.games.push(game);
      if([game.home,game.away].includes(state.team))state.latest.push(game);
    }
    advanceClubCup(cup,clubCupRules[i],state.round);
  });
};
function ld53DueGames(label,day){
  const out=[];
  for(const c of LD53){
    if(label!=null&&c.label!==label)continue;
    const cup=c.cup(),slot=ld53Next(c);if(!cup||slot===null)continue;
    if(day!=null&&ld53Day({label:c.label,slot})!==day)continue;
    out.push(...cup.schedule.filter(g=>g.slot===slot));
  }
  return out;
}
othComps=(prev=>function(live){
  const out=prev(live);
  try{
    for(const f of ld53DueGames(null,fixtureDay(live))){
      if(f.home===live.home&&f.away===live.away&&f.label===live.label)continue;
      if(!out.has(f.label))out.set(f.label,[]);
      out.get(f.label).push([f.home,f.away,f.label,f.round,f.knockout,f]);
    }
  }catch(e){console.error(e);}
  return out;
})(othComps);
jrRoundGames=(prev=>function(label){
  const out=prev(label);
  try{if(!state.openingDay)for(const g of ld53DueGames(label,null))out.push({...g});}catch(e){console.error(e);}
  return out;
})(jrRoundGames);
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v553-js")
OUT.write_text(html, encoding="utf-8")
