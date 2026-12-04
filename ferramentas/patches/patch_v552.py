"""V5.52 · Cada liga joga nas suas datas (alicerce pedido pelo utilizador: «cada jogo com a sua data», antes de ir liga a liga).
Antes todas as ligas do mundo jogavam a jornada N no mesmo dia (`state.round`, de 29/10 a 1/6). Agora cada liga tem a sua
lista de datas (`ld52Dates`): as datas reais da época 2026/27 tiradas do Excel Mestre do utilizador
(base/calendario_ligas.json, feito por ferramentas/calendario_ligas.py: Placard, 2.ª e 3.ª Divisão, OK Liga, N1 Élite,
Serie A1, Bundesliga, Premier League) e, nas outras, um sábado por semana a partir de 7/11, sem jogos no Natal.
Nas épocas seguintes as datas avançam o mesmo número de semanas (o dia da semana fica igual).
Cada liga tem o seu contador de jornadas (`state.ld52.lr`); as jornadas das outras equipas jogam-se no seu dia
(`ld52CatchUp` todos os dias), a da tua equipa é o teu dia de jogo. As taças e a Europa continuam no calendário antigo
(`state.round` = rondas das taças, agora espalhadas até depois do fim das ligas); a época acaba quando todas as ligas e
taças acabaram. Os apuramentos da 2.ª/3.ª Divisão começam quando a fase regular dessa divisão acaba (junho).
Precisa de carreira nova (as gravações antigas continuam a abrir: o contador de cada liga começa na ronda em que estavam)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
RAIZ = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

cal = json.loads((RAIZ / "base" / "calendario_ligas.json").read_text(encoding="utf-8"))
dados = {"epoca": cal["epoca"], "ligas": cal["ligas"]}

# ---------- jornadas por liga ----------
once("return leagueSchedule(group)[state.round-(promotionGroups.includes(group)?regularLength:0)]??[];",
     "return leagueSchedule(group)[ld52Played(group)]??[];", "roundFixtures")
once("if(state.round<regularLength)return [];", "if(!ld52RegDone(group))return [];", "apuramentos")
# datas: jogos das ligas pela tabela de cada liga; rondas das taças espalhadas até depois do fim das ligas
once("const start=seasonDate(year,9,1),end=seasonDate(year+1,6,1);",
     "const start=seasonDate(year,9,1),end=Math.max(seasonDate(year+1,6,1),ld52End(year)+3*86400000);", "fim-epoca")
once("roundDay(cups.includes(game.label)?europeanRounds[game.round]+1:game.round,year);",
     "(ld52Game(game,year)??roundDay(cups.includes(game.label)?europeanRounds[game.round]+1:game.round,year));", "data-jogo")
once("function dayShift(g){return isLeagueGame(g)?textSeed('dia',g.label,g.round,g.home,g.away)%2:0;}",
     "function dayShift(g){return 0;}", "dayshift")
# o teu próximo dia de jogo
once("if(state.openingDay)return seasonDate(state.year,9,state.openingDay);",
     "if(state.openingDay){const own=managedFixtures();return own.length?Math.min(...own.map(g=>fixtureDay(g))):seasonDate(state.year,9,state.openingDay);}",
     "health-abertura")
once("state.playedMatches?.length].join('|');", "state.playedMatches?.length,ld52Key()].join('|');", "health-chave")
once("return roundDay(Math.min(state.round+1,seasonLength));", "return ld52Idle();", "health-fim")
once("""function managedFixtures(){
  if(state.openingDay)return openingFixtures().filter(g=>[g.home,g.away].includes(state.team));
  const fixtures=[];
  for(const group of [teamGroup(),promotion2,promotion3]){
    const domestic=roundFixtures(group).find(pair=>pair.includes(state.team));
    if(domestic)fixtures.push({home:domestic[0],away:domestic[1],label:leagues[group],round:state.round+1,knockout:false});
  }
  const round=europeanRounds.indexOf(state.round);
  if(round>=0)state.cups.forEach((cup,i)=>{
    const fixture=cup.pairs.find(pair=>pair.includes(state.team));
    if(fixture)fixtures.push({home:fixture[0],away:fixture[1],label:cups[i],round,knockout:true});
  });
  return fixtures.concat(clubCupGamesAt(state.round).filter(g=>[g.home,g.away].includes(state.team)));
}""", """function managedFixtures(){
  const lg=ld52OwnLeague(),ld=lg.length?Math.min(...lg.map(g=>fixtureDay(g))):Infinity;
  if(state.openingDay){
    const od=seasonDate(state.year,9,state.openingDay);
    return ld<od?lg.filter(g=>fixtureDay(g)===ld):openingFixtures().filter(g=>[g.home,g.away].includes(state.team));
  }
  const sl=ld52OwnSlot();
  const sd=state.round>=seasonLength||nationalPause(state)?Infinity:sl.length?Math.min(...sl.map(g=>fixtureDay(g))):roundDay(state.round+1);
  const E=Math.min(ld,sd);
  return [...lg.filter(g=>fixtureDay(g)===E),...(sd===E?sl:[])];
}""", "managedFixtures")
# fecho de cada dia de jogo
once("if(state.round===seasonLength)return advanceSeason();", "if(state.round===seasonLength&&ld52AllDone())return advanceSeason();", "manage-fim")
once("roundDay(Math.max(1,state.round));", "(ld52S().prev??roundDay(Math.max(1,state.round)));", "manage-descanso")
once("""if(state.openingDay)return finishOpeningDay();
  for(let i=0;i<leagues.length;i++){
    for(const [home,away] of roundFixtures(i)){
      const game=play(home,away,leagues[i],state.round+1,false);
      state.games.push(game);
      if(home===state.team||away===state.team)state.latest.push(game);
    }
  }
  const euroRound=europeanRounds.indexOf(state.round);""", """if(state.openingDay&&!ld52LeagueOnly())return finishOpeningDay();
  ld52CatchUp(state.today);
  const ld52Slot=ld52SlotDue();
  const euroRound=ld52Slot?europeanRounds.indexOf(state.round):-1;""", "finish-ligas")
once("""  finishClubCupRound();
  finishPortugueseCupRound();
  finishSpanishCupRound();
  finishFrenchCupRound();
  payClubs();
  state.preparedTraining=null;
  state.round++;
  updateBoard();""", """  if(ld52Slot){
  finishClubCupRound();
  finishPortugueseCupRound();
  finishSpanishCupRound();
  finishFrenchCupRound();}
  payClubs();
  state.preparedTraining=null;
  if(ld52Slot){state.round++;
  updateBoard();}
  ld52S().prev=state.today;""", "finish-taças")
once("if(state.round===seasonLength)archiveSeasonBackup();", "if(ld52Slot&&state.round===seasonLength)archiveSeasonBackup();", "finish-arquivo")
# todos os dias: jornadas das outras equipas até ontem (as de hoje fecham ao fim do dia ou depois do teu jogo)
once("payMonthlyWages();\n  for(let guard=0;", "payMonthlyWages();\n  ld52CatchUp(state.today-calendarDay);\n  for(let guard=0;", "dia")
once("const games=state.games.filter(g=>g.round===state.round+1);", "const games=ld52PayGames();", "encargos")
once("if(!scheduleLength||state.round<scheduleLength)continue;", "if(!scheduleLength||ld52Played(group)<scheduleLength)continue;", "titulos")
once("for(const [h,a] of roundFixtures(li))out.push({home:h,away:a,label,round:state.round+1,knockout:false});",
     "for(const [h,a] of roundFixtures(li))out.push({home:h,away:a,label,round:ld52Round(li),knockout:false});", "jr-jogos")
once("'r'+state.round)+'|'+f.label;", "'r'+(isLeagueGame(f)?'L'+f.round:state.round))+'|'+f.label;", "jr-antevisao")

# pausa das seleções: o teu jogo do campeonato não fica à espera (as ligas continuam nas suas datas)
once("return seasonDate(state.year,9,1)+(baseRoundDay(nationalBreakRound,state.year)+6+round*daysPerRound)*calendarDay;\n  }",
     "const nd=seasonDate(state.year,9,1)+(baseRoundDay(nationalBreakRound,state.year)+6+round*daysPerRound)*calendarDay;\n"
     "    const lg=ld52OwnLeague();return lg.length?Math.min(nd,...lg.map(g=>fixtureDay(g))):nd;\n  }", "health-selecoes")
once("if(nationalPause(state))return playNationalDate();", "if(nationalPause(state)&&!ld52LeagueFirst())return playNationalDate();", "manage-selecoes")
once("nationalPause(state)?'Começa a pausa para as seleções.':''", "ld52Slot&&nationalPause(state)?'Começa a pausa para as seleções.':''", "finish-msg")

# taças e Europa (ainda no calendário antigo): nunca no mesmo dia de um jogo do campeonato de uma das equipas
once("const fixtureDay=(game,year=state.year)=>baseFixtureDay(game,year)+dayShift(game)*86400000;",
     "const fixtureDay=(game,year=state.year)=>ld52Cup(game,year,baseFixtureDay(game,year)+dayShift(game)*86400000);", "taças-livres")

JS = r"""
// ===== V5.52 · Cada liga joga nas suas datas =====
const LD52=__LD52__;
const LD52C=new Map(),LD52E=new Map(),DAY52=86400000;
function ld52Shift(year){return Math.round((year-LD52.epoca)*365.2425/7)*7*DAY52;}
function ld52Xmas(t){const d=new Date(t),m=d.getUTCMonth(),dd=d.getUTCDate();return (m===11&&dd>=20)||(m===0&&dd<=2);}
function ld52Next(t){t+=7*DAY52;while(ld52Xmas(t))t+=7*DAY52;return t;}
function ld52R(g){
  if(promotionGroups.includes(g)){const n=(g===promotion2?second:third).length;return n<2?0:(n%2?n:n-1)*2;}
  const n=state?.groups?.[g]?.length??0;if(n<2)return 0;
  const r=n%2?n:n-1;return g===2?r:2*r;
}
function ld52Base(g,R){
  const t=LD52.ligas[leagues[g]];
  if(!t){const a=[Date.UTC(LD52.epoca,10,7)];while(a.length<R)a.push(ld52Next(a.at(-1)));return a.slice(0,R);}
  const N=Math.max(t.total,...Object.keys(t.jornadas).map(Number));
  const a=Array.from({length:N},(_,i)=>t.jornadas[i+1]?Date.parse(t.jornadas[i+1]+'T00:00:00Z'):null);
  let last=-1;
  for(let i=0;i<N;i++)if(a[i]!=null){
    if(last>=0&&i-last>1)for(let j=last+1;j<i;j++)a[j]=a[last]+Math.round((a[i]-a[last])*(j-last)/(i-last)/DAY52)*DAY52;
    last=i;
  }
  const first=a.findIndex(x=>x!=null);
  for(let j=first-1;j>=0;j--)a[j]=a[j+1]-7*DAY52;
  for(let j=last+1;j<N;j++)a[j]=ld52Next(a[j-1]);
  if(N>=R)return R<=1?a.slice(0,R):Array.from({length:R},(_,k)=>a[Math.round(k*(N-1)/(R-1))]);
  const b=a.slice();while(b.length<R)b.push(ld52Next(b.at(-1)));return b;
}
function ld52Dates(g,year=state.year){
  const R=ld52R(g),key=g+'|'+year+'|'+R;
  let v=LD52C.get(key);if(v)return v;
  let base;
  if(promotionGroups.includes(g)){
    const src=g===promotion2?second:third;
    const end=Math.max(0,...src.map(s=>ld52Dates(s,LD52.epoca).at(-1)??0));
    base=[];let t=end+4*DAY52;for(let i=0;i<R;i++){base.push(t);t+=(i%2?4:3)*DAY52;}
  }else base=ld52Base(g,R);
  const sh=ld52Shift(year);v=base.map(t=>t+sh);LD52C.set(key,v);return v;
}
function ld52Day(g,k,year=state.year){
  const d=ld52Dates(g,year);
  if(k<d.length)return d[k];
  return (d.at(-1)??Date.UTC(year,10,7))+7*DAY52*(k-d.length+1);
}
function ld52End(year){
  if(!state?.groups)return 0;
  const key=year+'|'+state.groups.map(x=>x?.length??0).join(',');
  if(LD52E.has(key))return LD52E.get(key);
  let e=0;for(let g=0;g<leagues.length;g++){const d=ld52Dates(g,year);if(d.length)e=Math.max(e,d.at(-1));}
  LD52E.set(key,e);return e;
}
function ld52Game(game,year=state.year){
  if(!game||game.slot!==undefined||game.openingDay!==undefined||cups.includes(game.label))return null;
  const g=leagues.indexOf(game.label);if(g<0||!Number.isInteger(game.round))return null;
  return ld52Day(g,Math.max(0,game.round-1-(promotionGroups.includes(g)?regularLength:0)),year);
}
function ld52S(){
  let L=state.ld52;
  if(!L||L.y!==state.year){
    const lr={};
    if(state.round>0)for(let g=0;g<leagues.length;g++)lr[g]=promotionGroups.includes(g)?Math.max(0,state.round-regularLength):Math.min(state.round,ld52R(g));
    L=state.ld52={y:state.year,lr,pay:(state.games??[]).length,prev:null};
  }
  L.lr??={};return L;
}
function ld52Played(g){return ld52S().lr[g]??0;}
function ld52Round(g){return ld52Played(g)+1+(promotionGroups.includes(g)?regularLength:0);}
function ld52Key(){const L=ld52S();return L.y+':'+Object.values(L.lr).join(',');}
function ld52RegDone(g){return (g===promotion2?second:third).every(s=>ld52Played(s)>=ld52R(s));}
function ld52Done(g){
  if(promotionGroups.includes(g))return ld52RegDone(g)&&ld52Played(g)>=leagueSchedule(g).length;
  return ld52Played(g)>=ld52R(g);
}
function ld52AllDone(){for(let g=0;g<leagues.length;g++)if(!ld52Done(g))return false;return true;}
function ld52DueOn(g,day){
  if(promotionGroups.includes(g)&&!ld52RegDone(g))return false;
  if(ld52Done(g))return false;
  return ld52Day(g,ld52Played(g))===day;
}
function ld52Me(){return (typeof unemp==='function'&&unemp())?null:state.team;}
function ld52CatchUp(day){
  const L=ld52S(),me=ld52Me();let n=0;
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
      if(me!=null&&pairs.some(p=>p.includes(me))&&!(state.playedMatches??[]).some(m=>m.label===leagues[g]&&m.round===round&&(m.home===me||m.away===me)))break;
      for(const [home,away] of pairs){
        const game=play(home,away,leagues[g],round,false);
        state.games.push(game);
        if(home===state.team||away===state.team)state.latest.push(game);
      }
      L.lr[g]=k+1;n++;
    }
  }
  return n;
}
function ld52OwnLeague(){
  const out=[];
  if(typeof unemp==='function'&&unemp())return out;
  for(const group of [teamGroup(),promotion2,promotion3]){
    if(!Number.isInteger(group)||group<0)continue;
    if(promotionGroups.includes(group)&&!ld52RegDone(group))continue;
    const k=ld52Played(group),pair=(leagueSchedule(group)[k]??[]).find(p=>p.includes(state.team));
    if(pair)out.push({home:pair[0],away:pair[1],label:leagues[group],round:ld52Round(group),knockout:false});
  }
  return out;
}
function ld52OwnSlot(){
  if(state.round>=seasonLength||nationalPause(state)||(typeof unemp==='function'&&unemp()))return [];
  const sl=[],round=europeanRounds.indexOf(state.round);
  if(round>=0)state.cups.forEach((cup,i)=>{const f=cup.pairs.find(p=>p.includes(state.team));if(f)sl.push({home:f[0],away:f[1],label:cups[i],round,knockout:true});});
  return sl.concat(clubCupGamesAt(state.round).filter(g=>[g.home,g.away].includes(state.team)));
}
function ld52Same(a,b){return a.home===b.home&&a.away===b.away&&a.label===b.label&&a.round===b.round;}
function ld52SlotDue(){
  if(state.openingDay||state.round>=seasonLength||nationalPause(state))return false;
  const own=ld52OwnSlot();
  if(own.length)return own.every(f=>(state.playedMatches??[]).some(m=>ld52Same(m,f)));
  return roundDay(state.round+1)<=state.today;
}
function ld52LeagueFirst(){
  const lg=ld52OwnLeague();if(!lg.length)return false;
  const round=state.nationalBreaks[state.year]?.round??0;
  const nd=seasonDate(state.year,9,1)+(baseRoundDay(nationalBreakRound,state.year)+6+round*daysPerRound)*calendarDay;
  return Math.min(...lg.map(g=>fixtureDay(g)))<=nd;
}
function ld52LeagueOnly(){
  return (state.playedMatches??[]).some(m=>leagues.includes(m.label)&&m.slot===undefined&&m.openingDay===undefined&&!cups.includes(m.label));
}
function ld52Idle(){
  if(state.round<seasonLength)return roundDay(state.round+1);
  let t=Infinity;
  for(let g=0;g<leagues.length;g++)if(!ld52Done(g))t=Math.min(t,ld52Day(g,ld52Played(g)));
  return Number.isFinite(t)?Math.max(t,state.today??t):(state.today??roundDay(seasonLength));
}
const LD52B=new Map();
function ld52Busy(team,year){
  const key=year+'|'+team+'|'+(state.ld52?.y??0);
  let b=LD52B.get(key);if(b)return b;
  b=new Set();
  try{const g=membership(state.groups,team);if(g>=0)for(const t of ld52Dates(g,year))b.add(t);}catch{}
  if(LD52B.size>4000)LD52B.clear();LD52B.set(key,b);return b;
}
function ld52Cup(game,year,t){
  if(!state?.groups||!game||game.openingDay!==undefined||game.friendly)return t;
  if(!game.slot&&game.slot!==0&&!cups.includes(game.label))return t;
  const h=ld52Busy(game.home,year),a=ld52Busy(game.away,year);
  for(const d of [0,1,-1,2,-2,3,-3,4]){const x=t+d*DAY52;if(!h.has(x)&&!a.has(x))return x;}
  return t;
}
function ld52PayGames(){
  const L=ld52S(),from=Math.min(L.pay??0,state.games.length);L.pay=state.games.length;
  return state.games.slice(from).filter(g=>leagues.includes(g.label));
}
seasonOver=function(){return state.round===seasonLength&&!nationalPause(state)&&ld52AllDone();};
startSeason=(prev=>function(s,...a){const r=prev(s,...a);s.ld52={y:s.year,lr:{},pay:0,prev:null};return r;})(startSeason);
// «Outros jogos» ao vivo: só as ligas que jogam nesse dia
othComps=function(live){
  const out=new Map(),add=(label,args)=>{if(args[0]===live.home&&args[1]===live.away&&label===live.label)return;if(!out.has(label))out.set(label,[]);out.get(label).push(args);};
  const day=fixtureDay(live);
  for(let i=0;i<leagues.length;i++)if(ld52DueOn(i,day))for(const [h,a] of roundFixtures(i))add(leagues[i],[h,a,leagues[i],ld52Round(i),false]);
  const slotNow=state.round<seasonLength&&(!isLeagueGame(live)||!ld52OwnSlot().length&&roundDay(state.round+1)<=day);
  if(slotNow){
    const er=europeanRounds.indexOf(state.round);
    if(er!==-1)(state.cups??[]).forEach((c,i)=>{for(const [h,a] of c.pairs??[])add(cups[i],[h,a,cups[i],er,true]);});
    for(const f of clubCupGamesAt(state.round))add(f.label,[f.home,f.away,f.label,f.round,f.knockout,f]);
  }
  return out;
};
""".replace("__LD52__", json.dumps(dados, ensure_ascii=False, separators=(",", ":")))

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "v552-js")
OUT.write_text(html, encoding="utf-8")
