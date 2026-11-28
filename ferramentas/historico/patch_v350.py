import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("function calendarOverview(){return calendarHub();}", "function calendarOverview(){return calendarTv();}", "entry")

JS = r"""
// ===== V3.50 · Calendário com o aspeto da página de jogo =====
const fxDay=new Intl.DateTimeFormat('pt-PT',{weekday:'short',timeZone:'UTC'});
function fxStage(g){
  if(g.stage)return g.stage;
  const group=leagues.indexOf(g.label);
  if(group>=0&&!cups.includes(g.label))return 'Jornada '+(promotionGroups.includes(group)?g.round-regularLength:g.round);
  return '';
}
function fxBug(g,{compact=false,open=false}={}){
  const done=isPlayed(g),d=fixtureDay(g),today=!done&&Number.isFinite(state.today)&&d===state.today;
  const mine=[g.home,g.away].includes(state.team),t=done&&mine?teamResult(g):null;
  const [h,a]=teamColours(g.home,g.away);
  const team=(id,away)=>'<div class="fx-team'+(away?' away':'')+(id===state.team?' mine':'')+'">'+crestBadge(id,compact?34:44)+'<strong>'+esc(club(id))+'</strong></div>';
  const score=done?'<div class="fx-score"><b>'+g.a+'</b><span>–</span><b>'+g.b+'</b></div>':
    '<div class="fx-score pending"><b>'+(today?'HOJE':compact?'VS':kickoff(g))+'</b></div>';
  const extra=done&&(g.penaltyScore||g.extraTime||g.aggregate)?'<small class="fx-note">'+[g.extraTime?'Prol. '+g.extraTime.join('–'):'',g.penaltyScore?'Pen. '+g.penaltyScore.join('–'):'',g.aggregate?'Agr. '+g.aggregate.join('–'):''].filter(Boolean).join(' · ')+'</small>':'';
  const side=compact?'':'<div class="fx-side">'+(t?'<i class="fx-res r-'+t.r+'">'+{v:'Vitória',e:'Empate',d:'Derrota'}[t.r]+'</i>':today?'<i class="fx-res live">Dia de jogo</i>':done?'':'<i class="fx-res">Por jogar</i>')+
    (done&&Array.isArray(g.events)?'<button data-act="calendar-game" data-key="'+esc(calendarKey(g))+'"'+(open?' aria-pressed="true"':'')+'>Resumo</button>':'')+'</div>';
  return '<div class="fx-bug'+(compact?' compact':'')+(done?' done':'')+(today?' today':'')+(open?' open':'')+(mine&&compact?' mine':'')+'" style="--h:'+h+';--a:'+a+'">'+
    '<div class="fx-meta"><b>'+(compact?kickoff(g):fxDay.format(d).replace('.','')+' '+calendarFormat.format(d).slice(0,5))+'</b>'+(compact?'':'<span>'+kickoff(g)+'</span>')+
    '<em>'+esc(compact?fxStage(g):g.label)+(!compact&&fxStage(g)?' · '+esc(fxStage(g)):'')+'</em></div>'+
    team(g.home,false)+'<div class="fx-mid">'+score+extra+'</div>'+team(g.away,true)+side+'</div>';
}
function calendarTv(){
  const calendar=teamCalendar(),played=calendar.filter(isPlayed);
  const selected=calendarGame?calendar.find(g=>calendarKey(g)===calendarGame&&isPlayed(g)&&Array.isArray(g.events)):null;
  const tally={v:0,e:0,d:0,gf:0,ga:0};
  for(const g of played){const t=teamResult(g);tally[t.r]++;tally.gf+=t.gf;tally.ga+=t.ga;}
  const tint=crestTint(state.team).club;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const head='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Calendário · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span>'+
    '<h2>'+esc(club(state.team))+'</h2><div class="fx-switch">'+[['team','Os meus jogos'],['round','Jornada']].map(([k,v])=>'<button data-act="cal-view" data-view="'+k+'"'+(calView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div></div></div>'+
    '<div class="fx-tiles">'+tile(played.length+'<span>/'+calendar.length+'</span>','Jogos')+tile(tally.v,'Vitórias','v')+tile(tally.e,'Empates')+tile(tally.d,'Derrotas','d')+tile(tally.gf+'–'+tally.ga,'Golos')+'</div></section>';
  if(calView==='round')return head+roundTv(calendar);
  const months=new Map();
  for(const g of calendar){const key=monthFormat.format(fixtureDay(g));if(!months.has(key))months.set(key,[]);months.get(key).push(g);}
  return head+(selected?calendarSummary(selected):'')+[...months].map(([month,games])=>'<section class="fx-month"><header><span>'+month.charAt(0).toUpperCase()+month.slice(1)+'</span><small>'+
    games.filter(isPlayed).length+'/'+games.length+' jogados</small></header>'+games.map(g=>fxBug(g,{open:selected===g})).join('')+'</section>').join('');
}
function roundTv(calendar){
  const labels=[...new Set(calendar.map(g=>g.label))];
  if(!labels.length)return '<section class="fx-month"><p>Sem competições.</p></section>';
  if(!labels.includes(calComp))calComp=labels[0];
  const rounds=competitionRounds(calComp);
  if(!rounds.length)return '<section class="fx-month"><p>Sem jornadas para mostrar.</p></section>';
  if(calRound===null||!rounds.some(r=>r.key===calRound))calRound=(rounds.find(r=>r.games.some(g=>!isPlayed(g)))??rounds.at(-1)).key;
  const index=rounds.findIndex(r=>r.key===calRound),r=rounds[index];
  const games=[...r.games].sort((a,b)=>fixtureDay(a)-fixtureDay(b)||kickoff(a).localeCompare(kickoff(b)));
  const days=new Map();
  for(const g of games){const k=fixtureDay(g);if(!days.has(k))days.set(k,[]);days.get(k).push(g);}
  const nav=(i,label)=>rounds[i]?'<button data-act="cal-round" data-round="'+rounds[i].key+'">'+label+'</button>':'<button disabled>'+label+'</button>';
  return '<section class="fx-round-bar"><select id="calComp" aria-label="Competição">'+labels.map(l=>option(l,l,calComp)).join('')+'</select>'+
    '<div class="fx-round-nav">'+nav(index-1,'‹')+'<strong>'+esc(r.name)+'<small>'+games.filter(isPlayed).length+'/'+games.length+' jogos</small></strong>'+nav(index+1,'›')+'</div></section>'+
    [...days].map(([day,list])=>'<section class="fx-month"><header><span>'+esc(longToday(day))+'</span><small>'+list.length+(list.length===1?' jogo':' jogos')+'</small></header>'+
      list.map(g=>fxBug(g,{compact:true})).join('')+'</section>').join('');
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.50 · Calendário estilo transmissão ===== */
.fx-hero{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;margin:0 0 16px;padding:20px 24px;border-radius:16px;border:1px solid #ffffff1f;
  background:linear-gradient(90deg,color-mix(in srgb,var(--h) 38%,#0c121b) 0%,#0c121b 55%);box-shadow:0 18px 40px -24px #000}
.fx-hero-id{display:flex;align-items:center;gap:16px;min-width:0}
.fx-hero-id .crest-badge{filter:drop-shadow(0 6px 12px #000a)}
.fx-kicker{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#ffd56e}
.fx-hero h2{margin:2px 0 10px;font-size:clamp(1.4rem,2.4vw,2rem);text-transform:uppercase;line-height:1.05}
.fx-switch{display:inline-flex;padding:3px;border-radius:99px;background:#00000066;border:1px solid #ffffff1a}
.fx-switch button{border:0;background:transparent;padding:6px 16px;border-radius:99px;font-weight:800;font-size:.82rem;color:var(--muted)}
.fx-switch button.on{background:#ffd56e;color:#1a1200}
.fx-tiles{display:flex;gap:8px;flex-wrap:wrap}
.fx-tile{display:grid;justify-items:center;gap:2px;min-width:86px;padding:8px 12px;border-radius:12px;background:#00000066;border:1px solid #ffffff1a}
.fx-tile b{font-size:1.6rem;line-height:1;color:#ffd56e;font-variant-numeric:tabular-nums}
.fx-tile b span{font-size:.9rem;color:var(--muted)}
.fx-tile small{font-size:.66rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.fx-tile.v b{color:#3ddc84}.fx-tile.d b{color:#ff5a5f}
.fx-month{margin:0 0 16px;border-radius:16px;border:1px solid #ffffff1a;background:#0c121bcc;overflow:hidden}
.fx-month>header{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 16px;border-bottom:1px solid #ffffff14;background:#ffffff08}
.fx-month>header span{display:flex;align-items:center;gap:8px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.85rem}
.fx-month>header span::before{content:"";width:8px;height:8px;border-radius:50%;background:#ffd56e;box-shadow:0 0 0 3px #ffd56e33}
.fx-month>header small{color:var(--muted);font-size:.75rem}
.fx-month>p{padding:16px;margin:0}
.fx-bug{position:relative;display:grid;grid-template-columns:150px minmax(0,1fr) auto minmax(0,1fr) 150px;align-items:center;gap:14px;padding:12px 16px;
  background:linear-gradient(90deg,color-mix(in srgb,var(--h) 26%,#0c121b) 0%,#0c121b 34%,#0c121b 66%,color-mix(in srgb,var(--a) 26%,#0c121b) 100%);border-top:1px solid #ffffff0f}
.fx-bug:first-of-type{border-top:0}
.fx-bug.today{box-shadow:inset 0 0 0 2px #ffd56e}
.fx-bug.open{box-shadow:inset 0 0 0 2px var(--club-glow)}
.fx-bug.compact{grid-template-columns:110px minmax(0,1fr) auto minmax(0,1fr);padding:9px 16px}
.fx-bug.compact.mine{box-shadow:inset 4px 0 0 #ffd56e}
.fx-meta{display:grid;gap:1px;line-height:1.2}
.fx-meta b{font-size:.95rem;text-transform:capitalize;font-variant-numeric:tabular-nums}
.fx-meta span{font-size:.85rem;font-weight:800;color:#ffd56e;font-variant-numeric:tabular-nums}
.fx-meta em{font-style:normal;font-size:.72rem;color:var(--muted);overflow-wrap:anywhere}
.fx-team{display:flex;align-items:center;gap:12px;min-width:0}
.fx-team.away{flex-direction:row-reverse;text-align:right}
.fx-team strong{font-size:1.02rem;line-height:1.15;overflow-wrap:anywhere}
.fx-team.mine strong{color:#ffd56e}
.fx-team .crest-badge{filter:drop-shadow(0 4px 8px #0009)}
.fx-mid{display:grid;justify-items:center;gap:3px}
.fx-score{display:flex;align-items:center;gap:5px}
.fx-score b{min-width:1.3em;padding:2px 10px;border-radius:10px;background:#00000080;border:1px solid #ffffff1a;font-size:1.5rem;font-weight:800;line-height:1.15;text-align:center;font-variant-numeric:tabular-nums}
.fx-score span{color:var(--muted);font-weight:800}
.fx-score.pending b{font-size:1rem;padding:6px 12px;color:#ffd56e;letter-spacing:.04em}
.fx-bug.today .fx-score.pending b{background:#ffd56e;color:#1a1200}
.fx-note{font-size:.68rem;color:var(--muted);white-space:nowrap}
.fx-side{display:flex;flex-direction:column;align-items:flex-end;gap:6px}
.fx-side button{padding:5px 12px;font-size:.78rem}
.fx-res{font-style:normal;font-size:.68rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;padding:3px 9px;border-radius:99px;background:#ffffff14;color:var(--muted)}
.fx-res.r-v{background:#2f9a5d;color:#fff}.fx-res.r-e{background:#6f7a8a;color:#fff}.fx-res.r-d{background:#d2443b;color:#fff}
.fx-res.live{background:#ffd56e;color:#1a1200}
.fx-round-bar{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:0 0 16px;padding:12px 16px;border-radius:16px;border:1px solid #ffffff1a;background:#0c121bcc}
.fx-round-bar select{min-width:260px;padding:8px 12px;font-weight:800}
.fx-round-nav{display:flex;align-items:center;gap:10px}
.fx-round-nav strong{display:grid;justify-items:center;min-width:10rem;font-size:1.15rem;text-transform:uppercase;letter-spacing:.04em}
.fx-round-nav strong small{font-size:.7rem;color:var(--muted);letter-spacing:0;text-transform:none}
.fx-round-nav button{width:40px;height:40px;padding:0;border-radius:50%;font-size:1.3rem;font-weight:800}
@media(max-width:1100px){.fx-bug{grid-template-columns:110px minmax(0,1fr) auto minmax(0,1fr)}.fx-side{grid-column:1/-1;flex-direction:row;justify-content:flex-end}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.49", "Versão 3.50")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
