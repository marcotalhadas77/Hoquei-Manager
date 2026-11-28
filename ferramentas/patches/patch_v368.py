"""V3.68 · Calendário real (pré-época 02/09, Elite Cup final de outubro, ligas em novembro), letra única,
seta Voltar, menu Países, Palmarés e Recordes novos, Visão do clube limpa (avaliações mensais), particulares no calendário,
espectadores por estrelas/posição, previsão da próxima semana refeita, patrocinadores direto do Portal."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- calendário: a época começa a 02/09; o que era "1 de setembro" passa para 29 de outubro (como no hoqueipatins.pt) ---
once("const seasonDate=(year,month,day)=>Date.UTC(year,month-1,day);",
     "const seasonDate=(year,month,day)=>month===9?Date.UTC(year,9,28+day):month===8&&day===1?Date.UTC(year,8,2):Date.UTC(year,month-1,day);", "season")
once("end=Date.UTC(state.year,8,1)-7*DAY", "end=Date.UTC(state.year,9,29)-7*DAY", "aifriendly")
once("const sep1=Date.UTC(state.year,8,1);", "const sep1=Date.UTC(state.year,9,28);", "frbase")
once("openingDay:Math.round((f.day-sep1)/calendarDay)+1", "openingDay:Math.round((f.day-sep1)/calendarDay)", "frbase2")
# --- pavilhão sem "Pista" ---
html = html.replace("['Pista','40 m × 20 m (regulamentar)'],", "")
# --- Visão do clube: sem título repetido, sem "Época · Completar o calendário", avaliações mensais ---
once("""'<section class="panel open-panel board-page"><h2>Objetivos da direção</h2>'+boardPanel()+'</section>'""", """boardPanel()""", "boarddup")
once("""+
      objRow('Época','Completar o calendário',state.round+' de '+seasonLength+' rondas',Math.round(100*state.round/seasonLength),''))+""", ")+", "boardrow")
once("Avaliações a meio e no fim da época. A contagem dos minutos acompanha os jogos disputados sob a tua gestão.",
     "Avaliações mensais: no início de cada mês a direção revê a posição na liga e os minutos dados aos jovens. A contagem dos minutos acompanha os jogos disputados sob a tua gestão.", "boardnote")

JS = r"""
// ===== V3.68 =====
// --- avaliação mensal da direção (notícia no Portal) ---
newsKinds.board=['Direção','D'];
monthlyDevelopment=(prev=>function(pm){
  prev(pm);
  if(pm%12===6||pm%12===7)return;
  try{
    const g=boardProgress(false),b=state.board;
    const place=g.place==null?'ainda sem jogos na liga':g.place+'.º lugar ('+(g.league?'dentro':'abaixo')+' do objetivo: '+(b.goal==='title'?'título':b.goal==='survival'?'manutenção':'top '+b.target)+')';
    const youth=g.youth==null?'sem minutos registados':g.youth+'% dos minutos para jovens ('+(g.youth>=10?'cumprido':'por cumprir')+')';
    pushNews({kind:'board',mine:true,team:state.team,text:'Avaliação mensal da direção ('+monthNames[pm%12]+'): '+place+' · '+youth+'.'});
  }catch{}
})(monthlyDevelopment);

// --- seleções: a convocatória tem sempre 10 jogadores (2 GR), mesmo quando faltam jogadores dessa nacionalidade ---
buildNationalRosters=(prev=>function(st,index){
  const r=prev(st,index);
  for(const [country,list] of Object.entries(r)){
    const rating=(nationalRatings[country]??65)-15;let k=1;
    while(list.filter(p=>p.role==='GR').length<2)list.push({id:null,name:'Guarda-redes convocado '+(k++)+' · '+country,role:'GR',rating});
    while(list.length<10)list.push({id:null,name:'Jogador convocado '+(k++)+' · '+country,role:k%2?'DefesaMedio':'Avancado',rating});
  }
  return r;
})(buildNationalRosters);
// --- Portal: «Escolher patrocinadores» abre logo o separador Patrocínio ---
document.addEventListener('click',e=>{const t=e.target.closest?.('[data-act="open-pending"][data-view="sponsors"]');if(t)finView='patrocinio';},true);

// --- particulares no calendário ---
let calWithFriendlies=false;
teamCalendar=(prev=>function(){
  const list=prev();
  if(!calWithFriendlies||!state?.friendlies)return list;
  const fr=state.friendlies.filter(f=>f.mine).map(f=>({...friendlyFixture(f),...(f.played?{a:f.a,b:f.b,winner:f.a>f.b?f.home:f.b>f.a?f.away:null}:{})}));
  return [...list,...fr].sort((a,b)=>fixtureDay(a)-fixtureDay(b));
})(teamCalendar);
calendarOverview=(prev=>function(){calWithFriendlies=true;try{return prev();}finally{calWithFriendlies=false;}})(calendarOverview);
firstOfficialDay=function(){
  const was=calWithFriendlies;calWithFriendlies=false;
  try{let first=Infinity;for(const g of teamCalendar()){if(g.friendly)continue;const d=fixtureDay(g);if(d<first)first=d;}return first===Infinity?null:first;}
  finally{calWithFriendlies=was;}
};

// --- espectadores: estrelas do adversário e posição da equipa na liga ---
function leaguePosPct(id){
  try{const g=state.groups.findIndex(x=>x.includes(id));const rows=table(g);const i=rows.findIndex(r=>r.id===id);if(i<0||!rows.some(r=>r.j>0))return .5;return i/Math.max(1,rows.length-1);}catch{return .5;}
}
gameEconomics=(prev=>function(game,actual=false){
  const e=prev(game,actual);
  if(game?.neutral)return e;
  const opp=clubStarValue(game.away),home=clubStarValue(game.home);
  const derby=(()=>{try{return distanceBetween(travelLocations.get(game.home),travelLocations.get(game.away))<=55;}catch{return false;}})();
  let fill=.14+opp*.1+home*.03+(1-leaguePosPct(game.home))*.22+(derby?.1:0)+(game.knockout||game.stage==='Final'?.15:0)+(game.friendly?-.15:0);
  let base=e.price;try{base=ticketBase(game.home);}catch{}
  fill*=Math.pow(base/Math.max(1,e.price),.65);
  const variation=actual?.92+Math.random()*.16:1;
  const attendance=Math.max(60,Math.min(e.capacity,Math.round(e.capacity*Math.max(.08,Math.min(1,fill))*variation)));
  const gate=attendance*e.price;
  return {...e,attendance,shares:[gate,0]};
})(gameEconomics);

// --- previsão da próxima semana ---
function weekForecast(){
  const from=state.today,to=state.today+7*DAY;
  const games=teamCalendar().filter(g=>!isPlayed(g)&&fixtureDay(g)>=from&&fixtureDay(g)<to);
  const fr=(state.friendlies??[]).filter(f=>f.mine&&!f.played&&f.day>=from&&f.day<to).map(friendlyFixture);
  const list=[...games,...fr].sort((a,b)=>fixtureDay(a)-fixtureDay(b));
  let tIn=0,tOut=0;
  const rows=list.map(g=>{
    const home=g.home===state.team,i=home?0:1;let e=null;try{e=gameEconomics(g);}catch{}
    const gate=e?(e.shares[i]||0):0,trip=e?.costs?.[i],cost=trip?journeyCost(trip):0,sup=e?.support?.[i]??0;
    const net=gate+sup-cost;tIn+=gate+sup;tOut+=cost;
    const opp=home?g.away:g.home;
    return '<tr><td>'+esc(new Date(fixtureDay(g)).toLocaleDateString('pt-PT',{timeZone:'UTC',weekday:'short',day:'2-digit',month:'2-digit'}))+'</td><td>'+crestBadge(opp,20)+' '+esc(club(opp))+'</td><td>'+esc(g.label)+'</td><td>'+(home?'Casa':g.neutral?'Neutro':'Fora')+'</td>'+
      '<td>'+(e?e.attendance.toLocaleString('pt-PT')+' / '+e.capacity.toLocaleString('pt-PT'):'—')+'</td><td class="g">'+(gate?cash(gate):'—')+'</td><td>'+(sup?cash(sup):'—')+'</td><td class="r">'+(cost?'−'+cash(cost):'—')+'</td><td><b class="'+(net>=0?'g':'r')+'">'+cash(net)+'</b></td></tr>';
  }).join('');
  const d0=new Date(from),monthEnd=Date.UTC(d0.getUTCFullYear(),d0.getUTCMonth()+1,1);
  let wages=0;if(monthEnd<to&&new Date(monthEnd).getUTCMonth()!==6)for(const p of state.players)if(p.wage&&!p.retired&&owningClub(p.team)===owningClub(state.team))wages+=p.wage;
  tOut+=wages;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  return '<section class="fx-month"><header><span>Previsão próxima semana</span><small>'+shortDate(from)+' a '+shortDate(to-DAY)+'</small></header>'+
    '<div class="fx-tiles wk-tiles">'+tile(list.length,'Jogos')+tile(cash(tIn),'Receitas previstas')+tile(cash(tOut),'Despesas previstas','d')+tile(cash(tIn-tOut),'Saldo previsto',tIn-tOut<0?'d':'')+'</div>'+
    (list.length?'<div class="scroll"><table class="fx-table wk-table"><thead><tr><th>Dia</th><th>Adversário</th><th>Prova</th><th>Local</th><th>Espectadores</th><th>Bilheteira</th><th>Apoios</th><th>Deslocação</th><th>Saldo</th></tr></thead><tbody>'+rows+'</tbody></table></div>':'<p class="fx-empty">Sem jogos nos próximos 7 dias.</p>')+
    (wages?'<p class="tr-how">Inclui os salários do mês ('+cash(wages)+'), pagos a 1 de '+monthNames[new Date(monthEnd).getUTCMonth()]+'.</p>':'')+'</section>';
}
financePage=function(){return weekForecast();};

// --- Palmarés (Vencedor / Vice / Terceiro lugar por prova) ---
function palmaresData(id){
  const by=new Map();
  const add=(label,pos,year)=>{const m=by.get(label)??{label,w:[],v:[],t:[]};(pos===0?m.w:pos===1?m.v:m.t).push(year);by.set(label,m);};
  for(const h of state.compHistory??[])h.podium.forEach((t,i)=>{if(t===id&&i<3)add(h.label,i,h.year);});
  for(const t of clubTitles(id)){const m=by.get(t.label);if(!m||!m.w.includes(t.year))add(t.label,0,t.year);}
  return [...by.values()].sort((a,b)=>b.w.length-a.w.length||b.v.length-a.v.length||a.label.localeCompare(b.label,'pt'));
}
function palmaresHtml(id){
  const data=palmaresData(id);
  if(!data.length)return '<p class="fx-empty">Ainda sem títulos nem pódios desde o início da tua carreira.</p>';
  const yrs=l=>[...new Set(l)].sort((a,b)=>a-b).map(y=>y+'/'+String(y+1).slice(-2)).join(', ');
  return '<div class="pl-grid">'+data.map(m=>'<div class="pl-comp"><div class="pl-head">'+compLogo(m.label,28)+'<b>'+esc(m.label)+'</b></div>'+
    (m.w.length?'<div class="pl-row win"><span>Vencedor 🏆 <em>('+m.w.length+')</em></span><span>'+yrs(m.w)+'</span></div>':'')+
    (m.v.length?'<div class="pl-row"><span>Vice <em>('+m.v.length+')</em></span><span>'+yrs(m.v)+'</span></div>':'')+
    (m.t.length?'<div class="pl-row"><span>Terceiro lugar <em>('+m.t.length+')</em></span><span>'+yrs(m.t)+'</span></div>':'')+'</div>').join('')+'</div>';
}

// --- Recordes: resultados e jogadores ---
function seasonGamesAll(){
  let cupGames=[];try{cupGames=allCupEditions().flatMap(c=>c.games??[]);}catch{}
  return [...state.games,...cupGames].filter(g=>Number.isInteger(g.a)&&Number.isInteger(g.b));
}
function scanRecords(rec,id,games,year){
  for(const g of games){
    if(g.home!==id&&g.away!==id)continue;
    const gf=g.home===id?g.a:g.b,ga=g.home===id?g.b:g.a,opp=g.home===id?g.away:g.home,m=gf-ga;
    const row={gf,ga,opp,year,label:g.label};
    if(m>0&&(!rec.win||m>rec.win.gf-rec.win.ga||(m===rec.win.gf-rec.win.ga&&gf>rec.win.gf)))rec.win=row;
    if(m<0&&(!rec.loss||-m>rec.loss.ga-rec.loss.gf||(-m===rec.loss.ga-rec.loss.gf&&ga>rec.loss.ga)))rec.loss=row;
    const cnt=new Map();
    for(const e of g.events??[])if(e.type==='goal'&&e.team===id){const k=e.scorerId??e.name;cnt.set(k,(cnt.get(k)??0)+1);}
    for(const [k,n] of cnt)if(!rec.match||n>rec.match.n){const p=typeof k==='number'?state.players[k]:null;rec.match={n,name:p?.name??k,pid:p?.id,opp,year};}
  }
}
function seasonGoalsFor(id){
  let best=null;
  for(const p of state.players){
    const n=p.teamStats?.[id]?.goals??(p.team===id?p.goals:0);
    if(n>0&&(!best||n>best.n))best={n,name:p.name,pid:p.id,year:state.year};
  }
  return best;
}
function storeSeasonRecords(){
  state.clubRecords??={};
  const games=seasonGamesAll();
  for(const c of clubs){
    const rec=state.clubRecords[c.id]??={};
    scanRecords(rec,c.id,games,state.year);
    const sg=seasonGoalsFor(c.id);if(sg&&(!rec.season||sg.n>rec.season.n))rec.season=sg;
  }
}
advanceSeason=(prev=>function(...a){if(state&&state.recordsYear!==state.year){state.recordsYear=state.year;try{storeSeasonRecords();}catch(e){console.error(e);}}return prev(...a);})(advanceSeason);
function clubRecordsFor(id){
  const rec=JSON.parse(JSON.stringify(state.clubRecords?.[id]??{}));
  if(state.recordsYear!==state.year){scanRecords(rec,id,seasonGamesAll(),state.year);const sg=seasonGoalsFor(id);if(sg&&(!rec.season||sg.n>rec.season.n))rec.season=sg;}
  const games=new Map();
  for(const r of state.playerSeasons??[]){
    const n=r.teamStats?.[id]?.gamesPlayed??(r.clubs?.length===1&&r.clubs[0]===id?r.gamesPlayed??0:0);
    if(n)games.set(r.id,(games.get(r.id)??0)+n);
  }
  for(const p of state.players){const n=p.teamStats?.[id]?.gamesPlayed??(p.team===id?p.gamesPlayed??0:0);if(n)games.set(p.id,(games.get(p.id)??0)+n);}
  let most=null;for(const [pid,n] of games)if(!most||n>most.n)most={n,pid,name:state.players[pid]?.name??'—'};
  rec.games=most;
  return rec;
}
function recordesHtml(id){
  const r=clubRecordsFor(id),ep=y=>y+'/'+String(y+1).slice(-2);
  const who=x=>x.pid!=null&&state.players[x.pid]?playerLink(state.players[x.pid]):esc(x.name);
  const res=x=>x?'<b>'+x.gf+'–'+x.ga+'</b> frente ao '+esc(club(x.opp))+' · '+ep(x.year)+(x.label?' <span class="muted">('+esc(x.label)+')</span>':''):'<span class="muted">Ainda sem registo</span>';
  return '<div class="ck-grid"><section class="fx-month"><header><span>Resultados</span></header>'+clubRows([['Maior vitória de sempre',res(r.win)],['Maior derrota de sempre',res(r.loss)]])+'</section>'+
    '<section class="fx-month"><header><span>Jogadores</span></header>'+clubRows([
      ['Recorde de jogos no clube',r.games?'<b>'+r.games.n+'</b> · '+who(r.games):'<span class="muted">Ainda sem registo</span>'],
      ['Recorde de golos numa época',r.season?'<b>'+r.season.n+'</b> · '+who(r.season)+' · '+ep(r.season.year):'<span class="muted">Ainda sem registo</span>'],
      ['Recorde de golos num encontro',r.match?'<b>'+r.match.n+'</b> · '+who(r.match)+' · frente ao '+esc(club(r.match.opp))+' · '+ep(r.match.year):'<span class="muted">Ainda sem registo</span>']])+'</section></div>';
}
clubTabsPage=(prev=>function(id,own,extra={}){
  const html=prev(id,own,extra),cur=own?clubTab:oppTab;
  if(cur!=='palmares'&&cur!=='recordes')return html;
  const i=html.indexOf('<section class="fx-month ck-one">');
  if(i<0)return html;
  const body=cur==='palmares'?'<section class="fx-month ck-one"><header><span>Palmarés</span><small>Desde o início da tua carreira</small></header>'+palmaresHtml(id)+'</section>':recordesHtml(id);
  return html.slice(0,i)+body+'</div>';
})(clubTabsPage);

// --- barra de cima: seta Voltar e menu Países ---
const navStack=[];let navRestoring=false;
const navLoc=()=>({tab,pp:playerPageId,ppt:playerPageTab,cp:clubProfile});
const navKey=l=>[l.tab,l.pp,l.ppt,l.cp].join('|');
function navTrack(){
  if(!state||titleOpen||careerMenuOpen||state.match||state.matchSummary)return;
  const l=navLoc();
  if(navRestoring){navRestoring=false;return;}
  if(!navStack.length||navKey(navStack.at(-1))!==navKey(l))navStack.push(l);
  if(navStack.length>40)navStack.shift();
}
function navBack(){
  if(navStack.length<2)return;
  navStack.pop();
  const l=navStack.at(-1);
  tab=l.tab;playerPageId=l.pp;playerPageTab=l.ppt??'overview';clubProfile=l.cp;prematchOpen=false;
  navRestoring=true;render();window.scrollTo(0,0);
}
function headerNavHtml(){
  const blocks=countries.map((name,i)=>{
    const ls=leagues.map((l,j)=>[l,j]).filter(([,j])=>standingCountry(j)===i);
    const cs=[0,1,3].includes(i)?countryCups(i).map(x=>x.rule.label):[];
    if(!ls.length&&!cs.length)return '';
    return '<div class="cn-country"><h5>'+flagIcon(name)+' '+esc(name)+'</h5>'+ls.map(([l,j])=>'<button data-nav-league="'+j+'">'+esc(l)+'</button>').join('')+
      cs.map(l=>'<button class="cn-cup" data-nav-cup="'+esc(l)+'" data-country="'+i+'">🏆 '+esc(l)+'</button>').join('')+'</div>';
  }).join('');
  const countriesMenu='<details class="cn-item cn-text"><summary>🌍 Países</summary><div class="cn-menu cn-wide">'+blocks+'</div></details>';
  const europe='<details class="cn-item cn-text"><summary>Europa</summary><div class="cn-menu"><h5>Europa</h5>'+cups.map((n,i)=>'<button data-nav-euro="'+i+'">'+esc(n)+'</button>').join('')+'</div></details>';
  return countriesMenu+europe+'<button class="cn-text cn-btn" data-nav-tab="América-CPRS">América</button><button class="cn-text cn-btn" data-nav-tab="World">Internacional</button><button class="cn-text cn-btn" data-nav-tab="Seleções">Seleções</button>';
}
renderView=(prev=>function(){
  prev();
  let b=$('navBack');
  if(!b){b=document.createElement('button');b.id='navBack';b.className='nav-back';b.type='button';b.title='Voltar ao ecrã anterior';b.textContent='← Voltar';$('todayChip').before(b);}
  navTrack();
  b.hidden=!state||titleOpen||careerMenuOpen||Boolean(state?.match||state?.matchSummary)||navStack.length<2;
})(renderView);
document.addEventListener('click',e=>{const t=e.target.closest?.('#navBack');if(!t)return;e.preventDefault();e.stopImmediatePropagation();navBack();},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.68 ===== */
html,body,button,input,select,textarea,h1,h2,h3,h4,h5,h6,p,span,small,b,strong,em,td,th,label,a,li,dt,dd,summary,figcaption{font-family:"Archivo",system-ui,sans-serif!important}
.nav-back{height:34px;padding:0 12px;border-radius:999px;background:#ffffff0d;border:1px solid #ffffff22;color:var(--ink);font-weight:700}
.nav-back:hover{border-color:#ffd56e;color:#ffd56e}
.nav-back[hidden]{display:none!important}
.cn-wide{display:grid!important;grid-template-columns:repeat(4,minmax(190px,1fr));gap:12px;min-width:860px;max-height:70vh;overflow:auto}
.cn-country{display:flex;flex-direction:column;gap:1px;padding:8px;border-radius:10px;background:#ffffff06}
.cn-country h5{margin:0 0 4px}
.cn-cup{color:#ffd56e!important}
.pl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:12px;padding:12px 14px 14px}
.pl-comp{background:#ffffff06;border:1px solid #ffffff12;border-radius:12px;padding:10px 12px}
.pl-head{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.pl-row{display:grid;grid-template-columns:170px 1fr;gap:10px;padding:7px 8px;border-radius:6px;color:var(--muted)}
.pl-row:nth-child(odd){background:#ffffff06}
.pl-row span:first-child{color:var(--ink);font-weight:700}
.pl-row em{font-style:normal;color:var(--muted)}
.pl-row.win span:first-child{color:#ffd56e}
.wk-tiles{padding:12px 14px 0}
.wk-table .g{color:#7be0a0}.wk-table .r{color:#ff8f8f}
.ck-grid .ck-rows dd{flex-wrap:wrap}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
