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

# ---------- Época começa a 1 de agosto ----------
once("function startSeason(s,ranks,previous,openingSeeds){\n  s.round=0;s.games=[];s.latest=[];",
     "function startSeason(s,ranks,previous,openingSeeds){\n  s.round=0;s.games=[];s.latest=[];\n"
     "  s.today=seasonDate(s.year,8,1);s.newsDay=s.today;s.newsCursor=(s.transfers??[]).length;\n"
     "  (s.dailyNews??=[]).push({day:s.today,kind:'club',text:'Arranca a pré-época '+s.year+'/'+String(s.year+1).slice(-2)+'. O plantel regressa ao trabalho.',mine:true});", "season-start")

# ---------- Cabeçalho: data + Avançar dia / JOGO ----------
once('<button id="advanceDay" class="primary" hidden>Avançar dia</button>',
     '<span id="todayChip" class="today-chip" hidden></span><button id="advanceDay" class="primary" hidden>Avançar dia</button>', "chip")
once("  $('advanceDay').hidden=!state||titleOpen||careerMenuOpen||Boolean(state.match||state.matchSummary);\n",
     "  $('advanceDay').hidden=!state||titleOpen||careerMenuOpen||Boolean(state.match||state.matchSummary);\n"
     "  $('todayChip').hidden=$('advanceDay').hidden;\n"
     "  if(!$('advanceDay').hidden){ensureToday();const lbl=dayButtonLabel();$('advanceDay').textContent=lbl;$('advanceDay').classList.toggle('match-day',lbl==='JOGO');$('todayChip').textContent=shortToday();}\n", "hdr-vis")
once("$('advanceDay').onclick=()=>{if(!state||state.match||state.matchSummary||careerMenuOpen)return;manageRound();};",
     "$('advanceDay').onclick=()=>{if(!state||state.match||state.matchSummary||careerMenuOpen)return;dayAction();};", "hdr-click")

# ---------- Próximo jogo: sem Jogar ronda nem Escolher o cinco ----------
once("    officeForm()+(finished?'':'<button class=\"primary\" data-act=\"next\">'+(pause?'Avançar para a ronda das seleções':upcoming?'Jogar ronda':'Avançar calendário')+\n"
     "    '</button>')+(!finished&&!pause&&next?' <button data-act=\"tab\" data-id=\"'+tabs.indexOf('Plantel')+'\">Escolher o cinco</button>':'')+",
     "    officeForm()+countdownLine(next,pause,finished)+", "office-btns")
once("  const playButton=!nationalPause(state)&&managedFixtures().length?\n    '<button class=\"primary\" data-act=\"next\">Jogar ronda</button>':'';",
     "  const playButton='';", "callup-btn")
# Gabinete: dia a dia logo a seguir ao próximo jogo
once("    pendingActions(finished)+'</div>'+officeNumbers()+",
     "    pendingActions(finished)+'</div>'+dailyFeed()+officeNumbers()+", "feed")
once("    case 'tab':profileId=null;",
     "    case 'news-filter':newsFilter=button.dataset.kind||'all';render();break;\n    case 'tab':profileId=null;", "click")

JS = r"""
// ===== V3.43 · Dia a dia: calendário diário e notícias =====
let newsFilter='all';
const longDayFormat=new Intl.DateTimeFormat('pt-PT',{weekday:'long',day:'numeric',month:'long',timeZone:'UTC'});
const shortDayFormat=new Intl.DateTimeFormat('pt-PT',{weekday:'short',day:'2-digit',month:'2-digit',year:'numeric',timeZone:'UTC'});
function ensureToday(){
  if(!state)return;
  if(!Number.isFinite(state.today))state.today=state.round===0&&!state.playedMatches?.length?Math.min(seasonDate(state.year,8,1),healthDay()):healthDay();
  if(!Number.isFinite(state.newsDay))state.newsDay=state.today;
  if(!Number.isInteger(state.newsCursor))state.newsCursor=(state.transfers??[]).length;
  state.dailyNews??=[];
}
function shortToday(){return shortDayFormat.format(state.today).replace(/\.,?/,',');}
function longToday(day=state.today){const t=longDayFormat.format(day);return t.charAt(0).toUpperCase()+t.slice(1);}
function seasonOver(){return state.round===seasonLength&&!nationalPause(state);}
function daysToEvent(){return Math.max(0,Math.round((healthDay()-state.today)/calendarDay));}
function dayButtonLabel(){
  if(seasonOver())return 'Fechar época';
  if(state.today>=healthDay()){
    if(nationalPause(state))return 'Seleções';
    if(managedFixtures().length)return 'JOGO';
  }
  return 'Avançar dia';
}
function dayAction(){
  ensureToday();
  if(seasonOver())return manageRound();
  if(state.today>=healthDay()&&(nationalPause(state)||managedFixtures().length)){
    state.today=Math.max(state.today,healthDay());
    return manageRound();
  }
  state.today+=calendarDay;
  dayNews(state.today);
  for(let guard=0;guard<6&&!seasonOver()&&!nationalPause(state)&&state.today>=healthDay()&&!managedFixtures().length;guard++)manageRound();
  state.dailyNews=state.dailyNews.slice(-160);
  commit();
}
function pushNews(item){state.dailyNews.push({day:state.today,...item});}
function newsRandom(list){return list[Math.floor(Math.random()*list.length)];}
function dayNews(day){
  const from=state.newsDay??day-calendarDay;
  state.newsDay=day;
  const md=new Date(day).toISOString().slice(5,10);
  const mine=squad();
  // Transferências oficiais (a conta-gotas)
  const transfers=state.transfers??[];
  const fresh=transfers.slice(state.newsCursor??transfers.length);
  fresh.sort((a,b)=>Number([b.seller,b.buyer].includes(state.team))-Number([a.seller,a.buyer].includes(state.team)));
  const today=fresh.slice(0,4);
  state.newsCursor=Math.min(transfers.length,(state.newsCursor??0)+today.length);
  for(const t of today){
    const p=state.players[t.player];
    if(!p)continue;
    const ours=[t.seller,t.buyer].includes(state.team);
    const fee=t.fee?' por '+cash(t.fee):'';
    pushNews({kind:'transfer',mine:ours,team:t.buyer,text:t.seller===freeAgent||!clubs[t.seller]?
      'Oficial: '+p.name+' assina pelo '+club(t.buyer)+' (estava livre).':
      'Oficial: '+p.name+' troca o '+club(t.seller)+' pelo '+club(t.buyer)+fee+'.'});
  }
  // Lesões e regressos
  for(const p of state.players){
    const inj=p.injury;
    if(!inj||p.retired||p.team<0)continue;
    const ours=p.team===state.team;
    if(inj.from>from&&inj.from<=day&&(ours||p.rating>=74))
      pushNews({kind:'injury',mine:ours,team:p.team,text:(ours?'Boletim clínico: ':'Baixa no '+club(p.team)+': ')+p.name+' está lesionado. Regresso previsto a '+calendarFormat.format(inj.until)+'.'});
    if(ours&&inj.until>from&&inj.until<=day)
      pushNews({kind:'return',mine:true,team:p.team,text:p.name+' recebeu alta clínica e volta a treinar com o grupo.'});
  }
  // Aniversários
  for(const p of mine)if(md!=='09-01'&&p.birth?.slice(5,10)===md)
    pushNews({kind:'birthday',mine:true,team:state.team,text:'Parabéns! '+p.name+' faz hoje '+(new Date(day).getUTCFullYear()-Number(p.birth.slice(0,4)))+' anos. Bolo no balneário.'});
  // Rumores de mercado
  const market=windowOpen();
  if(Math.random()<(market?.75:.35)){
    const outlet=newsRandom(outletsFor(state.team));
    const ownTarget=Math.random()<.3;
    const pool=(ownTarget?mine:state.players.filter(p=>p.team!==state.team&&p.team>=0&&p.rating>=70)).filter(p=>!p.retired&&isTransferable(p));
    const p=pool.length?newsRandom(pool):null;
    const suitors=p?clubs.filter(c=>c.id!==p.team&&clubBase(c)>=p.rating-10):[];
    if(p&&suitors.length){
      const s=newsRandom(suitors);
      const text=ownTarget?newsRandom([outlet+' avança: o '+s.name+' está de olho em '+p.name+'. O clube não comenta.',
          'Rumor: '+p.name+' terá recebido uma proposta do '+s.name+'.','Empresário de '+p.name+' visto em reunião com o '+s.name+'.']):
        newsRandom([outlet+' avança: o '+s.name+' quer '+p.name+' ('+club(p.team)+').','Rumor: '+p.name+' pode trocar o '+club(p.team)+' pelo '+s.name+'.',
          'O '+s.name+' prepara proposta por '+p.name+'. O '+club(p.team)+' pede valores elevados.']);
      pushNews({kind:'rumour',mine:ownTarget,team:s.id,text:text+(market?'':' Negócio só na próxima janela.')});
    }
  }
  // Contratos a acabar (às segundas)
  if(new Date(day).getUTCDay()===1){
    const expiring=mine.filter(p=>isTransferable(p)&&p.contractEnd===state.year);
    if(expiring.length)pushNews({kind:'contract',mine:true,team:state.team,text:newsRandom(expiring).name+' continua sem renovação. O contrato termina no fim da época.'});
  }
  // Treino
  if(Math.random()<.45&&mine.length){
    const p=newsRandom(mine.filter(x=>!injuredOn(x,day)));
    if(p)pushNews({kind:'training',mine:true,team:state.team,text:newsRandom(['Treino: '+p.name+' esteve em destaque na sessão de hoje.',
      'Treino intenso hoje. '+p.name+' terminou a sessão com trabalho específico.','A equipa técnica elogiou a atitude de '+p.name+' no treino.'])});
  }
  // Contagem para o próximo jogo
  const left=Math.round((healthDay()-day)/calendarDay),fixture=managedFixtures()[0];
  if(fixture&&!nationalPause(state)){
    const who=club(fixture.home)+' × '+club(fixture.away)+' · '+fixture.label;
    if(left<=0)pushNews({kind:'match',mine:true,team:state.team,text:'Dia de jogo! '+who+'. Carrega em JOGO quando estiveres pronto.'});
    else if([1,3,7].includes(left))pushNews({kind:'match',mine:true,team:state.team,text:'Faltam '+left+(left===1?' dia':' dias')+' para '+who+'.'});
  }else if(nationalPause(state)&&left<=0)pushNews({kind:'match',mine:true,team:state.team,text:'Pausa internacional: as seleções entram em campo.'});
}
const newsKinds={transfer:['Transferência','T'],rumour:['Rumor','R'],injury:['Lesão','+'],return:['Alta clínica','✓'],birthday:['Aniversário','★'],
  contract:['Contrato','C'],training:['Treino','E'],match:['Jogo','J'],club:['Clube','◆']};
const newsFilters={all:'Tudo',transfer:'Transferências',rumour:'Rumores',injury:'Lesões',mine:'O meu clube'};
function countdownLine(next,pause,finished){
  if(!state||finished)return '<p class="countdown">'+(seasonOver()?'Época terminada. Carrega em «Fechar época» no topo.':'')+'</p>';
  ensureToday();
  const left=daysToEvent();
  const what=pause?'a ronda das seleções':next?'o próximo jogo':'a próxima jornada';
  return '<p class="countdown"><span class="countdown-pill'+(left===0?' now':'')+'">'+(left===0?'Hoje':left===1?'Amanhã':'Daqui a '+left+' dias')+'</span> '+
    (left===0?(pause?'Carrega em «Seleções» no topo.':'É dia de jogo: carrega em «JOGO» no topo.'):'Falta'+(left===1?'':'m')+' '+left+(left===1?' dia':' dias')+' para '+what+'. Usa «Avançar dia» no topo.')+'</p>';
}
function dailyFeed(){
  ensureToday();
  const all=[...state.dailyNews].reverse();
  const list=all.filter(n=>newsFilter==='all'||(newsFilter==='mine'?n.mine:newsFilter==='injury'?['injury','return'].includes(n.kind):n.kind===newsFilter));
  const days=[];
  for(const n of list){
    let d=days.find(x=>x.day===n.day);
    if(!d){if(days.length>=7)break;days.push(d={day:n.day,items:[]});}
    d.items.push(n);
  }
  const chips='<div class="news-filters">'+Object.entries(newsFilters).map(([k,v])=>'<button data-act="news-filter" data-kind="'+k+'"'+(newsFilter===k?' aria-pressed="true" class="on"':'')+'>'+v+'</button>').join('')+'</div>';
  const body=days.length?days.map(d=>'<div class="news-day"><h3>'+(d.day===state.today?'Hoje · ':'')+esc(longToday(d.day))+'</h3>'+
    d.items.map(n=>{
      const [label,icon]=newsKinds[n.kind]??['Notícia','•'];
      return '<div class="news-item k-'+n.kind+(n.mine?' mine':'')+'"><i class="news-ico">'+icon+'</i>'+(clubs[n.team]?crestBadge(n.team,26):'')+
        '<div><small>'+label+'</small><p>'+esc(n.text)+'</p></div></div>';
    }).join('')+'</div>').join(''):'<p class="tb-empty">Sem notícias'+(newsFilter==='all'?'. Carrega em «Avançar dia» para seguires o dia a dia do clube.':' nesta categoria.')+'</p>';
  return '<section class="panel daily-feed"><div class="bar"><div><div class="eyebrow">Dia a dia</div><h2>'+esc(longToday())+' de '+new Date(state.today).getUTCFullYear()+'</h2></div>'+chips+'</div>'+body+'</section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.43 · Dia a dia ===== */
.today-chip{display:inline-flex;align-items:center;padding:6px 12px;border-radius:99px;border:1px solid #ffffff33;background:#ffffff10;color:#fff;font-weight:700;font-size:.85rem;white-space:nowrap;text-transform:capitalize}
.game-header #advanceDay.match-day{background:#ffd56e;border-color:#ffd56e;color:#1a1200;letter-spacing:.12em;animation:match-day-pulse 1.6s ease-in-out infinite}
@keyframes match-day-pulse{50%{box-shadow:0 0 0 6px rgb(255 213 110 / .25)}}
@media(prefers-reduced-motion:reduce){.game-header #advanceDay.match-day{animation:none}}
.countdown{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:12px 0 0;color:var(--muted)}
.countdown-pill{padding:3px 10px;border-radius:99px;background:#ffffff14;border:1px solid #ffffff33;color:var(--ink);font-weight:800;font-size:.8rem}
.countdown-pill.now{background:#ffd56e;border-color:#ffd56e;color:#1a1200}
.daily-feed .bar{align-items:flex-end;gap:12px;flex-wrap:wrap}
.daily-feed h2{margin:2px 0 0}
.news-filters{display:flex;gap:6px;flex-wrap:wrap}
.news-filters button{padding:6px 12px;font-size:.82rem}
.news-filters button.on{background:var(--club);border-color:var(--club);color:var(--club-ink)}
.news-day{margin-top:16px}
.news-day h3{margin:0 0 8px;font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.news-item{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid transparent;margin-bottom:6px}
.news-item.mine{border-color:#ffffff1f;background:#ffffff0f}
.news-item>div{min-width:0}
.news-item small{font-size:.68rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.news-item p{margin:2px 0 0}
.news-ico{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:8px;font-style:normal;font-weight:900;font-size:.85rem;background:#ffffff1a;color:#fff}
.k-transfer .news-ico{background:#3b82f6}
.k-rumour .news-ico{background:#a855f7}
.k-injury .news-ico{background:#ef4444}
.k-return .news-ico{background:#22c55e}
.k-birthday .news-ico{background:#f59e0b;color:#1a1200}
.k-contract .news-ico{background:#64748b}
.k-match .news-ico{background:#ffd56e;color:#1a1200}
.k-match small{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.42", "Versão 3.43")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
