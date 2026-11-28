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

once("function calendarOverview(){return calendarTv();}", "function calendarOverview(){return calendarMonths();}", "entry")
once("    case 'cal-round':calRound=Number(button.dataset.round);render();break;",
     "    case 'cal-round':calRound=Number(button.dataset.round);render();break;\n"
     "    case 'cal-month':calMonth=button.dataset.month;render();break;\n"
     "    case 'result-step':resultSelections.set(button.dataset.scope,Number(button.dataset.index));render();break;", "clicks")

JS = r"""
// ===== V3.51 · Calendário por meses, ligas e taças no estilo de transmissão =====
let calMonth=null;
const competitionLogos={};
function compLogo(label,size=64){
  if(competitionLogos[label])return '<img class="comp-logo" src="'+competitionLogos[label]+'" alt="" width="'+size+'" height="'+size+'">';
  if(label==='Elite Cup')return '<span class="comp-logo svg" style="width:'+size+'px;height:'+size+'px">'+eliteCupSvg()+'</span>';
  const initials=String(label).replace(/[·\-]/g,' ').split(/\s+/).filter(w=>w&&/^[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9]/.test(w)).slice(0,3).map(w=>w[0]).join('')||String(label).slice(0,2).toUpperCase();
  return '<span class="comp-logo mono" style="width:'+size+'px;height:'+size+'px;font-size:'+Math.round(size*.3)+'px">'+esc(initials)+'</span>';
}
function compHero(label,subtitle,controls='',extra=''){
  return '<section class="fx-hero comp-hero"><div class="fx-hero-id">'+compLogo(label,72)+'<div><span class="fx-kicker">'+esc(subtitle)+'</span><h2>'+esc(label)+'</h2>'+extra+'</div></div>'+
    (controls?'<div class="comp-controls">'+controls+'</div>':'')+'</section>';
}
function fxGamesList(games){
  const list=[...games].sort((a,b)=>fixtureDay(a)-fixtureDay(b)||kickoff(a).localeCompare(kickoff(b)));
  const days=new Map();
  for(const g of list){const k=fixtureDay(g);if(!days.has(k))days.set(k,[]);days.get(k).push(g);}
  return [...days].map(([day,gs])=>'<div class="fx-dayhead">'+esc(longToday(day))+'</div>'+gs.map(g=>fxBug(g,{compact:true})).join('')).join('');
}
function resultTabs(scope,entries,empty='Ainda sem jogos disponíveis.'){
  if(!entries.length)return '<p class="fx-empty">'+empty+'</p>';
  const key=state.year+':'+scope;
  const stored=resultSelections.get(key);
  const latest=entries.findLastIndex(e=>e.played);
  const active=entries[stored]?stored:Math.max(0,latest);
  const e=entries[active];
  const step=(i,label)=>entries[i]?'<button data-act="result-step" data-scope="'+esc(key)+'" data-index="'+i+'" aria-label="'+label+'">'+(label==='Anterior'?'‹':'›')+'</button>':'<button disabled>'+(label==='Anterior'?'‹':'›')+'</button>';
  const count=e.games?'<small>'+e.games.filter(isPlayed).length+'/'+e.games.length+' jogos</small>':'';
  return '<div class="fx-round-bar inner"><select data-result-scope="'+esc(key)+'" aria-label="Escolher jornada ou fase">'+entries.map((x,i)=>option(i,x.label,active)).join('')+'</select>'+
    '<div class="fx-round-nav">'+step(active-1,'Anterior')+'<strong>'+esc(e.label)+count+'</strong>'+step(active+1,'Seguinte')+'</div></div>'+
    '<div class="fx-round-games">'+(e.games?fxGamesList(e.games):'<div class="fx-legacy">'+e.html+'</div>')+'</div>';
}
function fxTable(rows,{full=true,zones=null}={}){
  return '<div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Clube</th><th>J</th>'+(full?'<th>V</th><th>E</th><th>D</th><th>GM</th><th>GS</th>':'')+'<th>DG</th><th>Pts</th></tr></thead><tbody>'+
    rows.map((r,i)=>'<tr class="'+(r.id===state.team?'mine ':'')+(zones?zones(i,rows.length):'')+'"><td><span class="pos">'+(i+1)+'</span></td><td><span class="fx-club">'+crestBadge(r.id,24)+esc(club(r.id))+'</span></td><td>'+r.j+'</td>'+
      (full?'<td>'+r.v+'</td><td>'+r.e+'</td><td>'+r.d+'</td><td>'+r.f+'</td><td>'+r.a+'</td>':'')+'<td>'+((r.f-r.a)>0?'+':'')+(r.f-r.a)+'</td><td><strong>'+r.p+'</strong></td></tr>').join('')+'</tbody></table></div>';
}
function standings(){
  const country=standingCountry(league);
  const divisions=leagues.flatMap((name,i)=>standingCountry(i)===country?[option(i,name,league)]:[]);
  const start=promotionGroups.includes(league)?regularLength:0;
  const entries=leagueSchedule(league).map((pairs,i)=>{
    const round=start+i+1;
    const games=pairs.map(([home,away])=>state.games.find(g=>g.round===round&&g.label===leagues[league]&&g.home===home&&g.away===away)??{home,away,label:leagues[league],round});
    return {label:'Jornada '+(i+1),played:games.some(isPlayed),games};
  });
  const note=league===0?'Os três últimos descem à 2.ª Divisão.':second.includes(league)?'Sobe o primeiro elegível. O segundo elegível disputa o apuramento. As equipas B ficam fora da subida. Descem três equipas por zona.':third.includes(league)?'Sobe o primeiro elegível. Os segundos elegíveis disputam as duas vagas restantes. As equipas B ficam fora da subida.':promotionGroups.includes(league)?'Apuramento de subida · fase final.':league>=17?'Competição sénior · calendário adaptado para o jogo.':league===2?'Campeonato Argentino · 20 clubes · 19 jornadas.':league===8?'Liga de Honor chilena · 8 clubes.':'Na simulação, a classificação nacional determina as vagas nas provas internacionais da época seguinte.';
  const rows=table(league);
  const zones=league===0?(i,n)=>i===0?'z-top':i>=n-3?'z-down':'':null;
  const controls='<select id="standingCountry" aria-label="País">'+countries.map((name,i)=>option(i,name,country)).join('')+'</select><select id="league" aria-label="Divisão ou zona">'+divisions.join('')+'</select>';
  return compHero(leagues[league],'Ligas · '+countries[country]+' · Época '+state.year+'/'+String(state.year+1).slice(-2),controls)+
    '<div class="comp-grid"><section class="fx-month"><header><span>Classificação</span><small>'+esc(note)+'</small></header>'+fxTable(rows,{zones})+'</section>'+
    '<section class="fx-month"><header><span>Jornadas</span><small>Dia, hora e resultados</small></header>'+resultTabs('liga-'+league,entries)+'</section></div>';
}
function renderClubCup(cup,rule,intro=''){
  const groupTables=cup.groups.map((group,i)=>'<section class="fx-month"><header><span>Grupo '+String.fromCharCode(65+i)+'</span></header>'+
    fxTable(competitionTable(group,cup.games.filter(g=>g.stage.startsWith('Grupo'))),{full:false,zones:(r)=>r<2?'z-top':''})+'</section>').join('');
  const entries=[...new Set(cup.schedule.map(g=>g.slot))].sort((a,b)=>a-b).map(slot=>{
    const fixtures=cup.schedule.filter(g=>g.slot===slot);
    const stages=fixtures.map(g=>g.stage);
    const first=stages[0];
    const label=first.startsWith('Grupo ')?first.split(' · ')[1]:
      first.startsWith('Fase regional')?'Regional · '+first.split(' · ').at(-1):
      new Set(stages).size>1?'Jogos de classificação e '+(stages.includes('Final')?'final':'meias-finais'):first;
    return {label,played:cup.games.some(g=>g.slot===slot),games:fixtures.map(g=>{const r=cup.games.find(x=>compareCupGame(g,x));return r?{...g,...r,label:rule.label}:{...g,label:rule.label};})};
  });
  const champ=cup.champion===null?'':'<div class="comp-champ">'+crestBadge(cup.champion,26)+'<span>Campeão · <strong>'+esc(club(cup.champion))+'</strong></span></div>';
  return compHero(rule.label,'Taça · Época '+state.year+'/'+String(state.year+1).slice(-2),'',champ)+
    '<section class="fx-month comp-info"><header><span>Sobre a competição</span></header><div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section>'+
    (groupTables?'<div class="comp-groups">'+groupTables+'</div>':'')+
    '<section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,entries)+'</section>';
}
function calendarMonths(){
  const calendar=teamCalendar(),played=calendar.filter(isPlayed);
  const selected=calendarGame?calendar.find(g=>calendarKey(g)===calendarGame&&isPlayed(g)&&Array.isArray(g.events)):null;
  const tally={v:0,e:0,d:0,gf:0,ga:0};
  for(const g of played){const t=teamResult(g);tally[t.r]++;tally.gf+=t.gf;tally.ga+=t.ga;}
  const months=new Map();
  for(const g of calendar){const d=new Date(fixtureDay(g)),key=d.getUTCFullYear()+'-'+String(d.getUTCMonth()+1).padStart(2,'0');if(!months.has(key))months.set(key,[]);months.get(key).push(g);}
  const keys=[...months.keys()];
  if(!months.has(calMonth)){
    const next=calendar.find(g=>!isPlayed(g));
    const d=new Date(next?fixtureDay(next):Number.isFinite(state.today)?state.today:Date.now());
    const k=d.getUTCFullYear()+'-'+String(d.getUTCMonth()+1).padStart(2,'0');
    calMonth=months.has(k)?k:keys[0]??null;
  }
  const monthName=k=>{const [y,m]=k.split('-').map(Number);return new Intl.DateTimeFormat('pt-PT',{month:'short',timeZone:'UTC'}).format(Date.UTC(y,m-1,1)).replace('.','');};
  const strip='<nav class="cal-strip" aria-label="Meses">'+keys.map(k=>{
    const gs=months.get(k);
    const dots=gs.map(g=>{const t=isPlayed(g)?teamResult(g).r:'';return '<i class="'+(t?'r-'+t:'')+'"></i>';}).join('');
    return '<button data-act="cal-month" data-month="'+k+'"'+(k===calMonth?' class="on" aria-pressed="true"':'')+'><b>'+monthName(k)+'</b><small>'+k.slice(0,4)+'</small><span class="cal-dots">'+dots+'</span></button>';
  }).join('')+'</nav>';
  const tint=crestTint(state.team).club;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const form=played.slice(-5).map(g=>'<i class="fx-res r-'+teamResult(g).r+'">'+teamResult(g).r.toUpperCase()+'</i>').join('');
  const head='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Calendário · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span>'+
    '<h2>'+esc(club(state.team))+'</h2>'+(form?'<div class="cal-form"><small>Forma</small>'+form+'</div>':'')+'</div></div>'+
    '<div class="fx-tiles">'+tile(played.length+'<span>/'+calendar.length+'</span>','Jogos')+tile(tally.v,'Vitórias','v')+tile(tally.e,'Empates')+tile(tally.d,'Derrotas','d')+tile(tally.gf+'–'+tally.ga,'Golos')+'</div></section>';
  const games=months.get(calMonth)??[];
  const title=calMonth?(()=>{const [y,m]=calMonth.split('-').map(Number);const t=monthFormat.format(Date.UTC(y,m-1,1));return t.charAt(0).toUpperCase()+t.slice(1);})():'Sem jogos';
  return head+strip+(selected?calendarSummary(selected):'')+
    '<section class="fx-month"><header><span>'+esc(title)+'</span><small>'+games.filter(isPlayed).length+'/'+games.length+' jogados</small></header>'+
    (games.length?games.map(g=>fxBug(g,{open:selected===g})).join(''):'<p class="fx-empty">Sem jogos neste mês.</p>')+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

# Taças e Europa: barras de seleção no novo estilo
once("  return '<section class=\"panel\"><div class=\"bar\"><h2>Taças</h2><label>País <select id=\"nationalCupCountry\">'+\n"
     "    [0,1,3].map(id=>option(id,countries[id],nationalCupCountry)).join('')+'</select></label></div></section>'+",
     "  return '<section class=\"fx-round-bar\"><span class=\"fx-kicker\">Taças nacionais</span><div class=\"fx-switch\">'+\n"
     "    [0,1,3].map(id=>'<button data-act=\"cup-country\" data-id=\"'+id+'\"'+(id===nationalCupCountry?' class=\"on\" aria-pressed=\"true\"':'')+'>'+esc(countries[id])+'</button>').join('')+'</div></section>'+", "cups-bar")
once("  const selector='<section class=\"panel\"><div class=\"bar\"><h2>Europa-WSE</h2><label>Competição <select id=\"europeanCupSelection\">'+\n"
     "    cups.map((name,id)=>option(id,name,i)).join('')+'</select></label></div></section>';",
     "  const selector='<section class=\"fx-round-bar\"><span class=\"fx-kicker\">Europa-WSE</span><div class=\"fx-switch\">'+\n"
     "    cups.map((name,id)=>'<button data-act=\"euro-cup\" data-id=\"'+id+'\"'+(id===i?' class=\"on\" aria-pressed=\"true\"':'')+'>'+esc(name)+'</button>').join('')+'</div></section>';", "euro-bar")
once("    case 'cal-month':", "    case 'cup-country':if([0,1,3].includes(id)){nationalCupCountry=id;render();}break;\n"
     "    case 'euro-cup':if([0,1].includes(id)){europeanCupSelection=id;render();}break;\n    case 'cal-month':", "clicks2")

CSS = r"""
/* ===== V3.51 · Competições e calendário ===== */
.comp-hero{background:linear-gradient(90deg,#1a2433 0%,#0c121b 60%)}
.comp-controls{display:flex;gap:8px;flex-wrap:wrap}
.comp-controls select,.fx-round-bar select{min-width:200px;padding:8px 12px;font-weight:800;border-radius:10px;background:#00000066;border:1px solid #ffffff26;color:var(--ink)}
.comp-logo{display:grid;place-items:center;flex:none;object-fit:contain;filter:drop-shadow(0 6px 12px #000a)}
.comp-logo.svg svg{width:100%;height:100%}
.comp-logo.mono{border-radius:50%;background:radial-gradient(circle at 30% 25%,#ffe8a6,#c99a3c 60%,#8a6624);color:#1a1200;font-weight:900;letter-spacing:.02em;box-shadow:inset 0 0 0 3px #ffffff55}
.comp-champ{display:inline-flex;align-items:center;gap:8px;padding:5px 12px;border-radius:99px;background:rgb(255 213 110 / .15);border:1px solid #ffd56e66}
.comp-champ strong{color:#ffd56e}
.comp-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:16px;align-items:start}
.comp-groups{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.comp-text{padding:12px 16px;color:var(--muted)}
.comp-text p{margin:0 0 6px}
.fx-table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.fx-table th{padding:8px 10px;font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);text-align:center;border-bottom:1px solid #ffffff14}
.fx-table th:nth-child(2){text-align:left}
.fx-table td{padding:7px 10px;text-align:center;border-bottom:1px solid #ffffff0a}
.fx-table td:nth-child(2){text-align:left}
.fx-table tr.mine td{background:rgb(255 213 110 / .1)}
.fx-table tr.mine .fx-club{color:#ffd56e;font-weight:800}
.fx-table .pos{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:7px;background:#ffffff10;font-weight:800;font-size:.8rem}
.fx-table tr.z-top .pos{background:#2f9a5d;color:#fff}
.fx-table tr.z-down .pos{background:#d2443b;color:#fff}
.fx-club{display:inline-flex;align-items:center;gap:8px}
.fx-table td strong{color:#ffd56e}
.fx-round-bar.inner{margin:0;border:0;border-bottom:1px solid #ffffff14;border-radius:0;background:transparent}
.fx-round-games .fx-bug.compact{border-top:1px solid #ffffff0f}
.fx-dayhead{padding:8px 16px;font-size:.72rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);background:#ffffff06;border-top:1px solid #ffffff0f}
.fx-legacy{padding:10px 16px}
.fx-empty{padding:16px;margin:0;color:var(--muted)}
.fx-round-bar>.fx-kicker{font-size:.8rem}
.cal-strip{display:flex;gap:8px;overflow-x:auto;margin:0 0 16px;padding-bottom:4px}
.cal-strip button{display:grid;justify-items:center;gap:2px;min-width:84px;padding:10px 12px;border-radius:14px;background:#0c121bcc;border:1px solid #ffffff1a}
.cal-strip button b{font-size:1rem;text-transform:uppercase;letter-spacing:.06em}
.cal-strip button small{font-size:.68rem;color:var(--muted)}
.cal-strip button.on{background:linear-gradient(180deg,#ffd56e,#e0b24a);border-color:#ffd56e;color:#1a1200}
.cal-strip button.on small{color:#3a2a00}
.cal-dots{display:flex;gap:3px;flex-wrap:wrap;justify-content:center;max-width:70px;min-height:7px}
.cal-dots i{width:7px;height:7px;border-radius:50%;background:#ffffff33}
.cal-dots i.r-v{background:#3ddc84}.cal-dots i.r-e{background:#a0a9b6}.cal-dots i.r-d{background:#ff5a5f}
.cal-strip button.on .cal-dots i{box-shadow:0 0 0 1px #1a120055}
.cal-form{display:flex;align-items:center;gap:5px}
.cal-form small{font-size:.66rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-right:4px}
.cal-form .fx-res{padding:2px 7px}
@media(max-width:1200px){.comp-grid{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.50", "Versão 3.51")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
