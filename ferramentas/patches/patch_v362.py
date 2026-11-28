"""V3.62 · Tarefas do Portal nas notícias com prazos (treino até segunda-feira), jogos particulares no calendário,
Treino e Finanças em separadores, menu sem provas internacionais, Seleções na barra de cima,
ecrã de escolha do clube no estilo do jogo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once('<p class="ck-arena">🏟 <b>', '<p class="ck-arena"><b>', "arenaicon")
once("""const wo='<button class="cn-text cn-btn" data-nav-tab="World">Internacional</button>';""",
     """const wo='<button class="cn-text cn-btn" data-nav-tab="World">Internacional</button>',sel='<button class="cn-text cn-btn" data-nav-tab="Seleções">Seleções</button>';""", "selnav")
once("return items+europe+am+wo;", "return items+europe+am+wo+sel;", "selnav2")
once("[['resumo','Resumo'],['patrocinio','Patrocínio'],['bilhetes','Preço dos bilhetes']]",
     "[['resumo','Resumo'],['patrocinio','Patrocínio'],['bilhetes','Preço dos bilhetes'],['semana','Previsão próxima semana']]", "fintab")
once("  if(finView==='patrocinio')body=sponsorPanel(id);", "  if(finView==='semana')body='<div class=\"fin-week\">'+financePage()+'</div>';\n  else if(finView==='patrocinio')body=sponsorPanel(id);", "finweek")
once("trainingPage=(prev=>function(){return prev()+trainingDevelopmentPanel()+conditionPanel();})(trainingPage);",
     """let trainView='semanal';
trainingPage=(prev=>function(){
  const tint=crestTint(state.team).club;
  const sw='<div class="fx-switch vs-switch">'+[['semanal','Treino semanal'],['evolucao','Evolução mensal dos atributos'],['condicao','Condição física e recuperação']].map(([k,v])=>'<button data-train-view="'+k+'"'+(trainView===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Treino · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span><h2>'+esc(club(state.team))+'</h2>'+
    '<p class="ck-sub">'+trainingDeadlineText()+'</p>'+sw+'</div></div></section>';
  let body;
  if(trainView==='evolucao')body=trainingDevelopmentPanel();
  else if(trainView==='condicao'){let med='';try{med=squad().some(p=>injuredOn(p,healthDay())||returningOn(p,healthDay()))?medicalPanel():'';}catch{}body=conditionPanel()+med;}
  else body=prev();
  return '<div class="fx-page tr-page">'+hero+body+'</div>';
})(trainingPage);""", "traintabs")

JS = r"""
// ===== V3.62 =====
// --- menu lateral sem provas internacionais (estão na barra de cima) ---
fixNav=function(){if(navFixed)return;navFixed=true;navGroups.splice(0,navGroups.length,
  ['',['Gabinete','Clube','Visão do clube']],
  ['Equipa',['Plantel','Calendário','Tática','Treino']],
  ['Próximo jogo',['Adversário']],
  ['Gestão',['Finanças','Mercado']],
  ['Carreira',['Treinador','Ranking Clubes']]);};
// --- Visão do clube sem "Histórico da carreira" ---
clubVisionPage=(prev=>function(){return prev().replace(/<section class="panel open-panel"><h2>Histórico da carreira<\/h2>[\s\S]*?<\/section>/,'');})(clubVisionPage);

// --- treino semanal: valida-se à segunda-feira ---
const DAY=calendarDay;
const weekStart=ms=>{const d=Math.floor(ms/DAY);return (d-((d+3)%7))*DAY;}; // segunda-feira
const weekId=ms=>Math.floor(weekStart(ms)/DAY/7);
const shortDate=ms=>new Date(ms).toLocaleDateString('pt-PT',{timeZone:'UTC',day:'2-digit',month:'2-digit'});
function trainingLocked(){const c=state.trainingConfirmed;return Boolean(c&&c.team===state.team&&c.week===weekId(state.today));}
function trainingValidated(){const c=state.trainingConfirmed;return trainingLocked()&&c.focus===(state.training??'recovery');}
validateTraining=(prev=>function(){
  if(trainingLocked()){message('O treino desta semana já foi validado.');return;}
  prev();
  if(state.trainingConfirmed)state.trainingConfirmed.week=weekId(state.today);
  render();
})(validateTraining);
function trainingDue(){
  state.careerStart??=state.today;
  const mon=weekStart(state.today),next=mon+7*DAY;
  if(mon<state.careerStart)return {late:false,today:false,due:next};
  return {late:state.today>mon,today:state.today===mon,due:mon};
}
function trainingDeadlineText(){
  const mon=weekStart(state.today),next=mon+7*DAY,d=trainingDue();
  if(trainingLocked())return '✔ Treino desta semana validado · próximo prazo: segunda-feira, '+shortDate(next);
  return d.today?'⚠ Valida hoje o treino da semana (segunda-feira, '+shortDate(mon)+')':d.late?'⚠ Treino em atraso · o prazo era segunda-feira, '+shortDate(mon):'Valida o treino até segunda-feira, '+shortDate(d.due);
}

// --- tarefas do Portal dentro das notícias, com prazos ---
newsKinds.task=['Tarefa','!'];newsKinds.friendly=['Jogo particular','⚑'];
function firstOfficialDay(){
  let first=Infinity;
  for(const g of teamCalendar()){const d=fixtureDay(g);if(d<first)first=d;}
  return first===Infinity?null:first;
}
function portalTasks(){
  const finished=state.round===seasonLength,rows=[];
  const preferred=naturalStarters();
  const mon=weekStart(state.today),next=mon+7*DAY;
  if(!finished&&!nationalPause(state)&&!trainingLocked()){
    const d=trainingDue();
    rows.push({text:d.late?'Validar o treino semanal (em atraso)':'Validar o treino semanal',due:d.today?'Prazo: hoje, segunda-feira '+shortDate(mon):d.late?'Prazo: era segunda-feira '+shortDate(mon)+' · ainda podes validar até domingo':'Prazo: segunda-feira, '+shortDate(d.due),urgent:d.today||d.late,target:'Treino'});
  }
  const first=firstOfficialDay();
  if(!finished&&Object.keys(sponsorSlots).some(slot=>sponsorOffers(state,state.team,slot).length))
    rows.push({text:'Escolher patrocinadores',due:first&&first>state.today?'Prazo: '+shortDate(first)+' (primeiro jogo oficial)':'Prazo: o mais cedo possível',urgent:first&&first-state.today<=7*DAY,target:'sponsors'});
  const waiting=openNews().length;
  if(waiting)rows.push({text:waiting+(waiting===1?' notícia à espera da tua resposta':' notícias à espera da tua resposta'),due:'Responde antes do próximo jogo',target:'news'});
  const rebels=squad().filter(p=>mood(p).wantsOut).length;
  if(rebels)rows.push({text:rebels+(rebels===1?' jogador quer sair':' jogadores querem sair'),due:'Fala com eles no balneário',target:'dressing'});
  if(state.coach.offers.length)rows.push({text:state.coach.offers.length+(state.coach.offers.length===1?' convite de outro clube':' convites de outros clubes'),due:'O convite expira no fim da janela de treinadores',target:'Treinador'});
  const talks=squad().filter(p=>isTransferable(p)&&expectedSquadRole(p,preferred)==='starter'&&(p.benchStreak??0)>=3).length;
  if(talks)rows.push({text:talks+(talks===1?' jogador pede uma conversa':' jogadores pedem uma conversa'),due:'Antes do próximo jogo',target:'confidence'});
  const expiring=squad().filter(p=>isTransferable(p)&&!activeLoan(p)&&p.contractEnd===state.year);
  if(!finished&&state.round>=seasonLength-5&&expiring.length)rows.push({text:expiring.length+' contratos a terminar',due:'Prazo: 30/06',target:'squad-list'});
  if(finished)rows.push({text:'Rever o fecho da época',due:'Antes de avançar para a próxima época',urgent:true,target:'season-review'});
  return rows;
}
function pendingActions(){return '';}
dailyFeed=(prev=>function(){
  const html=prev(),tasks=portalTasks();
  if(!tasks.length)return html;
  const box='<div class="news-day news-tasks"><h3>Tarefas pendentes</h3>'+tasks.map(t=>'<div class="news-item k-task mine'+(t.urgent?' urgent':'')+'"><i class="news-ico">!</i><div><small>Tarefa · '+esc(t.due)+'</small><p>'+esc(t.text)+'</p>'+
    '<div class="news-actions"><button data-act="open-pending" data-view="'+t.target+'">Abrir</button></div></div></div>').join('')+'</div>';
  const i=html.indexOf('<div class="news-day">');
  return i<0?html.replace(/<\/section>$/,box+'</section>'):html.slice(0,i)+box+html.slice(i);
})(dailyFeed);

// --- jogos particulares ---
financeTypes.friendly='Jogos particulares';
let frDraft={day:null,country:null,opp:null,venue:'casa'};
function friendlyDeadline(){const f=firstOfficialDay();return f==null?null:f-7*DAY;}
function busyDays(team){
  const s=new Set((state.friendlies??[]).filter(f=>f.home===team||f.away===team).map(f=>f.day));
  for(const g of teamCalendar())if(g.home===team||g.away===team)s.add(fixtureDay(g));
  return s;
}
function sameLeague(a,b){
  const ga=state.groups.findIndex(g=>g.includes(a)),gb=state.groups.findIndex(g=>g.includes(b));
  return ga>=0&&ga===gb;
}
function friendlyBlocked(a,b){return a===b||owningClub(a)===owningClub(b)||sameLeague(a,b);}
function scheduleAiFriendlies(){
  state.friendlies??=[];
  if(state.friendlyYear===state.year)return;
  state.friendlyYear=state.year;
  state.friendlies=state.friendlies.filter(f=>f.mine||f.day>=Date.UTC(state.year,6,1));
  const start=state.today+6*DAY,end=Date.UTC(state.year,8,1)-7*DAY;
  if(end<=start)return;
  const days=Math.floor((end-start)/DAY);
  const own=owningClub(state.team);
  const taken=new Map();
  const mark=(t,d)=>{const s=taken.get(t)??new Set();s.add(d);taken.set(t,s);};
  for(const c of clubs){
    if(owningClub(c.id)===own)continue;
    for(let k=0;k<2;k++){
      const pool=clubs.filter(o=>!friendlyBlocked(c.id,o.id)&&owningClub(o.id)!==own&&clubContinent(o.country)===clubContinent(c.country));
      const near=pool.filter(o=>o.country===c.country);
      const opp=(near.length&&Math.random()<.8?near:pool)[Math.floor(Math.random()*(near.length&&Math.random()<.8?near:pool).length)];
      if(!opp)continue;
      const day=start+Math.floor(Math.random()*days)*DAY;
      if(taken.get(c.id)?.has(day)||taken.get(opp.id)?.has(day))continue;
      mark(c.id,day);mark(opp.id,day);
      const home=Math.random()<.5?c.id:opp.id;
      state.friendlies.push({day,home,away:home===c.id?opp.id:c.id,played:false,mine:false});
    }
  }
}
function poisson(l){let L=Math.exp(-l),k=0,p=1;do{k++;p*=Math.random();}while(p>L&&k<20);return k-1;}
function playFriendly(f){
  const sa=clubStrength(f.home)+.4,sb=clubStrength(f.away);
  f.a=poisson(Math.max(.6,3+(sa-sb)*.45));f.b=poisson(Math.max(.6,3+(sb-sa)*.45));f.played=true;
  let price=6;try{price=Math.max(3,Math.round(ticketPrice(f.home)*.6));}catch{}
  const cap=clubArenas.get(f.home)?.capacity??600,fill=.3+Math.random()*.3;
  const gate=Math.round(cap*fill)*price;f.attendance=Math.round(cap*fill);
  if(state.finances[f.home])postFinance(state,f.home,'friendly',gate,'Jogo particular · '+club(f.away));
  let cost=0;try{cost=journeyCost(travelBudget(f.away,gameVenue({home:f.home,away:f.away,label:'Jogo particular'})));}catch{}
  if(cost&&state.finances[f.away])postFinance(state,f.away,'travel',-cost,'Deslocação · jogo particular em '+club(f.home));
  f.gate=gate;f.cost=cost;
  for(const t of [f.home,f.away])for(const p of squad(t).filter(p=>!p.retired).sort((x,y)=>y.rating-x.rating).slice(0,10)){p.prep=Math.min(100,(p.prep??60)+3);p.fitness=Math.max(40,p.fitness-8);}
  if(f.mine)pushNews({kind:'friendly',mine:true,team:state.team,text:'Jogo particular: '+club(f.home)+' '+f.a+'–'+f.b+' '+club(f.away)+' · '+f.attendance.toLocaleString('pt-PT')+' espectadores.'+(f.home===state.team?' Receita de bilheteira: '+cash(gate)+'.':cost?' Deslocação: '+cash(cost)+'.':'')});
}
updateCondition=(prev=>function(){
  prev();
  if(!state?.players)return;
  if(state.round===0)scheduleAiFriendlies();
  for(const f of state.friendlies??[])if(!f.played&&f.day<=state.today)playFriendly(f);
})(updateCondition);
function friendlyPanel(){
  state.friendlies??=[];
  const dl=friendlyDeadline(),open=dl!=null&&state.today<dl&&state.round===0;
  const mine=state.friendlies.filter(f=>f.home===state.team||f.away===state.team).sort((a,b)=>a.day-b.day);
  let form='';
  if(open){
    const busy=busyDays(state.team),days=[];
    for(let d=state.today+DAY;d<=dl;d+=DAY)if(!busy.has(d))days.push(d);
    if(!days.includes(frDraft.day))frDraft.day=days[0]??null;
    frDraft.country??=clubs[state.team].country;
    const opps=clubs.filter(c=>c.country===frDraft.country&&!friendlyBlocked(state.team,c.id)&&!busyDays(c.id).has(frDraft.day)).sort((a,b)=>clubStrength(b.id)-clubStrength(a.id));
    if(!opps.some(c=>c.id===frDraft.opp))frDraft.opp=opps[0]?.id??null;
    const withClubs=countries.map((n,i)=>[n,i]).filter(([,i])=>clubs.some(c=>c.country===i));
    form='<div class="fr-form">'+
      '<label>Dia<select id="frDay">'+days.map(d=>'<option value="'+d+'"'+(d===frDraft.day?' selected':'')+'>'+esc(new Date(d).toLocaleDateString('pt-PT',{timeZone:'UTC',weekday:'short',day:'2-digit',month:'2-digit'}))+'</option>').join('')+'</select></label>'+
      '<label>País<select id="frCountry">'+withClubs.map(([n,i])=>option(i,n,frDraft.country)).join('')+'</select></label>'+
      '<label>Adversário<select id="frOpp">'+opps.map(c=>option(c.id,c.name+' · '+starText(clubStrength(c.id)*5),frDraft.opp)).join('')+'</select></label>'+
      '<label>Local<select id="frVenue">'+option('casa','Em casa',frDraft.venue)+option('fora','Fora',frDraft.venue)+'</select></label>'+
      '<button class="primary" data-fr="marcar"'+(frDraft.day&&frDraft.opp!=null?'':' disabled')+'>Marcar jogo</button></div>'+
      '<p class="tr-how">Em casa recebes a receita da bilheteira; fora pagas a deslocação. Equipas da tua liga e as tuas equipas B não podem ser escolhidas. Os jogos particulares dão ritmo e preparação física.</p>';
  }else form='<p class="fx-empty">'+(dl==null?'Sem competições marcadas.':'O prazo para marcar jogos particulares terminou a '+shortDate(dl)+' (uma semana antes do primeiro jogo oficial).')+'</p>';
  const list=mine.length?'<div class="scroll"><table class="fx-table"><thead><tr><th>Dia</th><th>Jogo</th><th>Resultado</th><th>Finanças</th></tr></thead><tbody>'+mine.map(f=>
    '<tr><td>'+shortDate(f.day)+'</td><td>'+crestBadge(f.home,18)+' '+esc(club(f.home))+' × '+esc(club(f.away))+' '+crestBadge(f.away,18)+'</td><td>'+(f.played?'<b>'+f.a+'–'+f.b+'</b>':'<span class="muted">Agendado</span>')+'</td><td>'+
    (f.played?(f.home===state.team?'<span class="g">+'+cash(f.gate)+'</span>':f.cost?'<span class="r">−'+cash(f.cost)+'</span>':'—'):(f.home===state.team?'Bilheteira em casa':'Deslocação'))+'</td></tr>').join('')+'</tbody></table></div>':'';
  return '<section class="fx-month fr-sec"><header><span>Jogos particulares</span><small>'+(dl!=null?'Marcações até '+shortDate(dl)+' · uma semana antes do primeiro jogo oficial':'')+'</small></header>'+form+list+'</section>';
}
calendarOverview=(prev=>function(){const h=prev(),i=h.indexOf('</section>');return i<0?friendlyPanel()+h:h.slice(0,i+10)+friendlyPanel()+h.slice(i+10);})(calendarOverview);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.id?.startsWith('fr'))return;
  if(el.id==='frDay')frDraft.day=Number(el.value);
  else if(el.id==='frCountry'){frDraft.country=Number(el.value);frDraft.opp=null;}
  else if(el.id==='frOpp')frDraft.opp=Number(el.value);
  else if(el.id==='frVenue')frDraft.venue=el.value;
  else return;
  e.stopImmediatePropagation();render();
},true);

// --- ecrã de escolha do clube no estilo do jogo ---
function setupScreen(){
  const list=clubs.filter(c=>c.country===setupCountry&&(setupCountry!==0||c.group===setupGroup)).sort((a,b)=>clubStrength(b.id)-clubStrength(a.id));
  if(!list.some(c=>c.id===setupClub))setupClub=list[0]?.id??null;
  const sel=clubs[setupClub],arena=sel?clubArenas.get(sel.id):null,info=sel?realDb.info[sel.id]??[]:[];
  const withClubs=countries.map((name,i)=>({name,i})).filter(({i})=>clubs.some(c=>c.country===i));
  const tint=sel?crestTint(sel.id).club:'#555';
  return '<div class="fx-page su-page"><section class="fx-hero su-hero"><div class="fx-hero-id"><div><span class="fx-kicker">Novo jogo · Época 2026/27</span><h2>Escolhe o teu clube</h2>'+
      '<p class="ck-sub">Clubes reais, plantéis atualizados e três divisões em Portugal. Escolhe o país, a divisão e o clube que vais levar à glória.</p></div></div></section>'+
    '<section class="fx-month su-sec"><header><span>País</span><small>'+withClubs.length+' países</small></header><div class="su-countries">'+withClubs.map(({name,i})=>
      '<button class="su-flag'+(i===setupCountry?' on':'')+'" data-act="setup-country" data-id="'+i+'"'+(i===setupCountry?' aria-pressed="true"':'')+'>'+flagIcon(name)+'<span>'+esc(name)+'</span></button>').join('')+'</div>'+
      (setupCountry===0?'<label class="su-division">Divisão e zona <select id="setupGroup">'+[0,...second,...third].map(i=>option(i,leagues[i],setupGroup)).join('')+'</select></label>':'')+'</section>'+
    '<div class="su-body"><section class="fx-month su-sec"><header><span>Clubes</span><small>'+list.length+' clubes · ordenados pela força do plantel</small></header><div class="su-clubs">'+list.map(c=>
      '<button class="su-club'+(c.id===setupClub?' on':'')+'" data-act="setup-club" data-id="'+c.id+'"'+(c.id===setupClub?' aria-pressed="true"':'')+'>'+crestBadge(c.id,40)+'<span class="su-name"><b>'+esc(c.name)+'</b>'+starRow(clubStarValue(c.id))+'</span></button>').join('')+'</div></section>'+
    (sel?'<aside class="fx-month su-preview" style="--h:'+tint+'"><header><span>O teu clube</span></header><div class="su-prev">'+crestBadge(sel.id,110)+'<h3>'+esc(sel.name)+'</h3>'+
      '<p class="ck-sub">'+flagIcon(countries[sel.country])+' '+esc(countries[sel.country])+' · '+esc(leagues[sel.group])+'</p>'+clubStars(sel.id)+
      clubRows([['Pavilhão',esc(arena?.name??'Por confirmar')],['Lotação',arena?.capacity?arena.capacity.toLocaleString('pt-PT')+' lugares':'—'],['Cidade',esc(info[0]??travelLocations.get(sel.id)?.city??'—')],
        ['Fundação',info[3]??'—'],['Orçamento',info[5]?cash(info[5]):'—']])+
      '<input type="hidden" id="setupTeam" value="'+sel.id+'"><button class="primary su-start" data-act="start">Começar carreira</button></div></aside>':'')+
    '</div></div>';
}

document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-train-view],[data-fr]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.trainView){trainView=t.dataset.trainView;render();return;}
  if(t.dataset.fr==='marcar'){
    const dl=friendlyDeadline();
    if(!frDraft.day||frDraft.opp==null||dl==null||frDraft.day>dl||state.round!==0)return message('Já não é possível marcar este jogo.');
    if(busyDays(state.team).has(frDraft.day)||busyDays(frDraft.opp).has(frDraft.day))return message('Um dos clubes já tem jogo nesse dia.');
    if(friendlyBlocked(state.team,frDraft.opp))return message('Não podes defrontar equipas da tua liga nem as tuas equipas B.');
    const home=frDraft.venue==='casa'?state.team:frDraft.opp,away=home===state.team?frDraft.opp:state.team;
    (state.friendlies??=[]).push({day:frDraft.day,home,away,played:false,mine:true});
    pushNews({kind:'friendly',mine:true,team:state.team,text:'Jogo particular marcado: '+club(home)+' × '+club(away)+' a '+shortDate(frDraft.day)+'.'});
    frDraft.day=null;commit('Jogo particular marcado.');
  }
},true);
renderView=(prev=>function(){prev();document.body.classList.toggle('setup-mode',!state&&!titleOpen&&!careerMenuOpen);})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.62 ===== */
.news-tasks{border-left:3px solid #ffd56e;padding-left:8px;margin-bottom:10px}
.news-tasks h3{color:#ffd56e}
.news-item.k-task .news-ico{background:#ffd56e;color:#1a1300}
.news-item.k-task.urgent{box-shadow:inset 3px 0 0 #ff6b6b}
.news-item.k-task small{color:#ffd56e}
.news-item.k-task.urgent small{color:#ff8f8f}
.fr-sec{margin:12px 0 14px}
.fr-form{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end;padding:10px 14px 4px}
.fr-form label{display:flex;flex-direction:column;gap:4px;font-size:.75rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.fr-form select{min-width:150px}
.fr-sec .g{color:#7be0a0}.fr-sec .r{color:#ff8f8f}
.tr-page .train-head,.tr-page>.panel{margin-top:12px}
.fin-week{margin-top:12px}
body.setup-mode .game-brand img{height:64px;width:auto}
body.setup-mode .game-header{padding-top:10px;padding-bottom:10px}
.su-page{max-width:1600px;margin:0 auto}
.su-sec{margin-top:12px}
.su-countries{display:flex;flex-wrap:wrap;gap:8px;padding:12px 14px}
.su-flag{display:flex;align-items:center;gap:8px;padding:8px 12px;border-radius:999px;background:#ffffff0a;border:1px solid #ffffff1a;font-weight:700}
.su-flag .flag{width:22px;height:14px}
.su-flag.on{background:#ffd56e22;border-color:#ffd56e;color:#ffd56e}
.su-division{display:flex;align-items:center;gap:10px;padding:0 14px 14px;color:var(--muted)}
.su-body{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:12px;margin-top:12px;align-items:start}
.su-clubs{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px;padding:12px 14px 14px}
.su-club{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff14;text-align:left}
.su-club:hover{border-color:#ffd56e88}
.su-club.on{border-color:#ffd56e;background:linear-gradient(135deg,#ffd56e22,#ffffff08)}
.su-name{display:flex;flex-direction:column;gap:2px;min-width:0}
.su-name b{font-size:.95rem}
.su-name .pp-stars i{font-size:.8rem}
.su-preview{position:sticky;top:12px;background:linear-gradient(160deg,color-mix(in srgb,var(--h) 30%,transparent),transparent 60%),var(--panel,#141a26)}
.su-prev{display:flex;flex-direction:column;align-items:center;gap:6px;padding:16px 14px}
.su-prev h3{margin:6px 0 0;font-size:1.5rem;letter-spacing:.02em}
.su-prev .pp-stars i{font-size:1.3rem}
.su-prev .ck-rows{width:100%;padding:8px 0}
.su-start{width:100%;margin-top:8px;padding:14px;font-size:1.05rem;letter-spacing:.06em;text-transform:uppercase}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
