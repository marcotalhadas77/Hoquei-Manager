import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---------- Dias diferentes dentro da jornada ----------
once("const fixtureDay=(game,year=state.year)=>game.openingDay!==undefined?",
     "const baseFixtureDay=(game,year=state.year)=>game.openingDay!==undefined?", "base")
once("const matchDate=(game,year=state.year)=>calendarFormat.format(fixtureDay(game,year));",
     "const fixtureDay=(game,year=state.year)=>baseFixtureDay(game,year)+dayShift(game)*86400000;\n"
     "const matchDate=(game,year=state.year)=>calendarFormat.format(fixtureDay(game,year));", "shift")
# O botão JOGO aparece no dia do primeiro jogo da equipa
once("  return roundDay(Math.min(state.round+1,seasonLength));\n}",
     "  const hk=[state.year,state.round,state.team,state.openingDay,state.playedMatches?.length].join('|');\n"
     "  const hc=healthDay.cache??={};if(hc.key!==hk){const own=managedFixtures();healthDay.cache={key:hk,day:own.length?Math.min(...own.map(g=>fixtureDay(g))):null};}\n"
     "  if(healthDay.cache.day!==null)return healthDay.cache.day;\n"
     "  return roundDay(Math.min(state.round+1,seasonLength));\n}", "health")

# ---------- Calendário novo ----------
m = re.search(r"function calendarOverview\(\)\{.*?\n\}\n", html, re.S)
if not m: raise SystemExit("overview")
html = html[:m.start()] + "function calendarOverview(){return calendarHub();}\n" + html[m.end():]
once("    case 'calendar-close':calendarGame=null;render();break;",
     "    case 'calendar-close':calendarGame=null;render();break;\n"
     "    case 'cal-view':calView=button.dataset.view;render();break;\n"
     "    case 'cal-round':calRound=Number(button.dataset.round);render();break;", "clicks")
once("  if(el.id==='setupGroup'){", "  if(el.id==='calComp'){calComp=el.value;calRound=null;render();}\n  if(el.id==='setupGroup'){", "change")

JS = r"""
// ===== V3.49 · Calendário com horários e jornadas =====

function isLeagueGame(g){return leagues.includes(g.label)&&g.slot===undefined&&g.openingDay===undefined&&!cups.includes(g.label);}
function dayShift(g){return isLeagueGame(g)?textSeed('dia',g.label,g.round,g.home,g.away)%2:0;}
const kickoffTimes={0:['16:00','17:00','18:00','19:00','21:00'],1:['12:00','17:00','19:00','20:30'],3:['18:00','20:00','20:30'],4:['18:00','20:30','20:45']};
function kickoff(g){
  const list=cups.includes(g.label)?['18:00','19:30','20:00','20:30']:!isLeagueGame(g)?['15:00','17:00','18:30','21:00']:
    kickoffTimes[clubs[g.home]?.country]??['18:00','19:00','20:00'];
  return list[textSeed('hora',g.label,g.round,g.home,g.away)%list.length];
}
let calView='team',calComp=null,calRound=null;
const calShortDay=new Intl.DateTimeFormat('pt-PT',{weekday:'short',day:'2-digit',month:'2-digit',timeZone:'UTC'});
function calTeam(id,away,size=28){
  return '<div class="cal-team'+(away?' away':'')+(id===state.team?' mine':'')+'">'+(away?'<span>'+esc(club(id))+'</span>'+crestBadge(id,size):crestBadge(id,size)+'<span>'+esc(club(id))+'</span>')+'</div>';
}
function calDateCell(g){
  const d=fixtureDay(g);
  return '<div class="cal-date"><strong>'+calendarFormat.format(d).slice(0,5)+'</strong><small>'+weekdayFormat.format(d)+' · '+kickoff(g)+'</small></div>';
}
function calendarHub(){
  const calendar=teamCalendar(),played=calendar.filter(isPlayed);
  const selected=calendarGame?calendar.find(g=>calendarKey(g)===calendarGame&&isPlayed(g)&&Array.isArray(g.events)):null;
  const tally={v:0,e:0,d:0,gf:0,ga:0};
  for(const g of played){const t=teamResult(g);tally[t.r]++;tally.gf+=t.gf;tally.ga+=t.ga;}
  const head='<section class="panel cal-head"><div class="bar"><div><div class="eyebrow">Época '+state.year+'/'+String(state.year+1).slice(-2)+'</div><h2>Calendário</h2></div>'+
    '<div class="news-filters">'+[['team','Os meus jogos'],['round','Jornada']].map(([k,v])=>'<button data-act="cal-view" data-view="'+k+'"'+(calView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div></div>'+
    '<div class="cal-stats"><div><b>'+played.length+'<small>/'+calendar.length+'</small></b><span>Jogos</span></div><div class="v"><b>'+tally.v+'</b><span>Vitórias</span></div><div><b>'+tally.e+'</b><span>Empates</span></div>'+
    '<div class="d"><b>'+tally.d+'</b><span>Derrotas</span></div><div><b>'+tally.gf+'–'+tally.ga+'</b><span>Golos</span></div><div><b>'+new Set(calendar.map(g=>g.label)).size+'</b><span>Competições</span></div></div></section>';
  if(calView==='round')return head+roundView(calendar);
  const months=new Map();
  for(const g of calendar){const key=monthFormat.format(fixtureDay(g));if(!months.has(key))months.set(key,[]);months.get(key).push(g);}
  const row=g=>{
    const done=isPlayed(g),open=selected===g,t=done?teamResult(g):null,today=!done&&Number.isFinite(state.today)&&fixtureDay(g)===state.today;
    return '<div class="cal-row'+(open?' open':'')+(done?' done':'')+(today?' today':'')+'">'+calDateCell(g)+
      '<div class="cal-comp"><small>'+esc(g.label)+(g.stage?' · '+esc(g.stage):'')+'</small></div>'+calTeam(g.home,false)+
      '<div class="cal-score">'+(done?g.a+'–'+g.b+'<span class="chip form-'+t.r+'">'+t.r.toUpperCase()+'</span>':today?'<span class="cal-today">HOJE</span>':kickoff(g))+'</div>'+calTeam(g.away,true)+
      '<div class="cal-action">'+(done&&Array.isArray(g.events)?'<button data-act="calendar-game" data-key="'+esc(calendarKey(g))+'"'+(open?' aria-pressed="true"':'')+'>Resumo</button>':
        done?'<small>Sem resumo</small>':'<small>Por jogar</small>')+'</div></div>';
  };
  return head+(selected?calendarSummary(selected):'')+
    [...months].map(([month,games])=>'<section class="panel cal-month"><h3>'+month.charAt(0).toUpperCase()+month.slice(1)+'<small>'+games.length+(games.length===1?' jogo':' jogos')+'</small></h3>'+games.map(row).join('')+'</section>').join('');
}
function competitionRounds(label){
  const group=leagues.indexOf(label);
  if(group>=0&&!cups.includes(label)){
    const start=promotionGroups.includes(group)?regularLength:0;
    return leagueSchedule(group).map((pairs,i)=>{
      const round=start+i+1;
      return {key:round,name:'Jornada '+(i+1),games:pairs.map(([home,away])=>state.games.find(g=>g.label===label&&g.round===round&&g.home===home&&g.away===away)??{home,away,label,round})};
    });
  }
  const cup=allCupEditions().find(c=>c.label===label);
  if(!cup)return [];
  const all=[...new Map([...(cup.schedule??[]),...(cup.games??[]),...(cup.pairs??[]).map(([home,away])=>({home,away,label,round:cup.round}))]
    .map(g=>[[g.round,g.home,g.away].join('|'),{...g,label}])).values()];
  const byRound=new Map();
  for(const g of all){const k=g.stage??('Ronda '+(g.round+1));if(!byRound.has(k))byRound.set(k,[]);byRound.get(k).push(g);}
  return [...byRound].map(([name,games],i)=>({key:i,name,games}));
}
function roundView(calendar){
  const labels=[...new Set(calendar.map(g=>g.label))];
  if(!labels.length)return '<section class="panel"><p>Sem competições.</p></section>';
  if(!labels.includes(calComp))calComp=labels[0];
  const rounds=competitionRounds(calComp);
  if(!rounds.length)return '<section class="panel"><p>Sem jornadas para mostrar.</p></section>';
  if(calRound===null||!rounds.some(r=>r.key===calRound)){
    const next=rounds.find(r=>r.games.some(g=>!isPlayed(g)));
    calRound=(next??rounds.at(-1)).key;
  }
  const index=rounds.findIndex(r=>r.key===calRound),r=rounds[index];
  const games=[...r.games].sort((a,b)=>fixtureDay(a)-fixtureDay(b)||kickoff(a).localeCompare(kickoff(b)));
  const days=new Map();
  for(const g of games){const k=fixtureDay(g);if(!days.has(k))days.set(k,[]);days.get(k).push(g);}
  const nav=(i,label)=>rounds[i]?'<button data-act="cal-round" data-round="'+rounds[i].key+'">'+label+'</button>':'<button disabled>'+label+'</button>';
  return '<section class="panel cal-round"><div class="bar"><label class="setup-division">Competição <select id="calComp">'+labels.map(l=>option(l,l,calComp)).join('')+'</select></label>'+
    '<div class="cal-round-nav">'+nav(index-1,'‹ Anterior')+'<strong>'+esc(r.name)+'</strong>'+nav(index+1,'Seguinte ›')+'</div></div>'+
    [...days].map(([day,list])=>'<div class="news-day"><h3>'+esc(longToday(day))+'</h3>'+list.map(g=>{
      const done=isPlayed(g),mine=[g.home,g.away].includes(state.team);
      return '<div class="cal-row'+(mine?' mine-row':'')+(done?' done':'')+'"><div class="cal-date"><strong>'+kickoff(g)+'</strong><small>'+esc(g.stage??'')+'</small></div>'+
        calTeam(g.home,false,26)+'<div class="cal-score">'+(done?g.a+'–'+g.b:'×')+'</div>'+calTeam(g.away,true,26)+'</div>';
    }).join('')+'</div>').join('')+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.49 · Calendário ===== */
.cal-head h2{margin:2px 0 0}
.cal-stats{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:16px}
.cal-stats>div{display:grid;gap:2px;padding:12px 14px;border-radius:12px;background:#ffffff0a;border:1px solid var(--line)}
.cal-stats b{font-size:1.6rem;font-variant-numeric:tabular-nums;line-height:1.1}
.cal-stats b small{font-size:.9rem;color:var(--muted)}
.cal-stats span{font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.cal-stats .v b{color:#3ddc84}.cal-stats .d b{color:#ff5a5f}
.cal-month h3{display:flex;align-items:baseline;justify-content:space-between;margin:0 0 10px;font-size:.85rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.cal-month h3 small{letter-spacing:0;text-transform:none;font-weight:600}
.cal-month .cal-row,.cal-round .cal-row{border-top:0;margin-bottom:6px;padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid transparent}
.cal-row.done{opacity:.92}
.cal-row.today{border-color:#ffd56e;background:rgb(255 213 110 / .1)}
.cal-row.mine-row{border-color:#ffffff26;background:#ffffff12}
.cal-today{display:inline-block;padding:2px 8px;border-radius:99px;background:#ffd56e;color:#1a1200;font-size:.72rem;letter-spacing:.08em}
.cal-score{font-variant-numeric:tabular-nums}
.cal-round .cal-row{grid-template-columns:6.5rem minmax(0,1fr) 4.5rem minmax(0,1fr)}
.cal-round .bar{gap:12px;flex-wrap:wrap}
.cal-round-nav{display:flex;align-items:center;gap:10px}
.cal-round-nav strong{min-width:9rem;text-align:center;font-size:1.05rem}
.cal-round-nav button{padding:6px 12px;font-size:.85rem}
@media(max-width:1100px){.cal-stats{grid-template-columns:repeat(3,minmax(0,1fr))}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.48", "Versão 3.49")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
