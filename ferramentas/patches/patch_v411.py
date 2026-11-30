"""V4.11 · Caixa de correio mais simples e «Deve responder» (como o FM):
- sai a caixa «Tarefas pendentes» do topo: as tarefas passam a mensagens no topo da lista («A fazer»);
- leitura de baixo para cima: abre a mensagem por ler mais antiga e «Seguinte ↑» sobe para a mais recente;
- menos botões: sai a fila Todas/Por ler/À espera e o «Marcar como não lida»;
- enquanto houver coisas por resolver (respostas, propostas, conferências/reuniões, numeração, patrocinadores,
  treino da semana) o botão «Avançar dia» passa a «DEVE RESPONDER» e abre a primeira coisa por resolver."""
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
// ===== V4.11 · Caixa de correio simples + «Deve responder» =====
let ibUserPick=false;
const IB_BLOCK=t=>['news','offers','numbers','sponsors','Treino'].includes(t.target)||String(t.target).startsWith('ix:');
function ibTasks(){try{return portalTasks();}catch{return [];}}
function ibBlockers(){if(window.__ibBypass||(typeof unemp==='function'&&unemp()))return [];return ibTasks().filter(IB_BLOCK);}
function ibOpenTask(t){
  if(!t)return;
  const b=document.createElement('button');b.dataset.act='open-pending';b.dataset.view=t.target;b.hidden=true;(document.getElementById('app')??document.body).append(b);
  try{b.click();}finally{b.remove();}
}
dailyFeed=function(){
  ensureToday();
  const tasks=ibTasks();
  const news=[...(state.dailyNews??[])].reverse()
    .filter(n=>newsFilter==='all'||(newsFilter==='mine'?n.mine:newsFilter==='injury'?['injury','return'].includes(n.kind):n.kind===newsFilter))
    .filter(n=>state.today-n.day<=ibDays*calendarDay);
  // lista de navegação: tarefas no topo, depois as notícias (mais recente em cima)
  const nav=[...tasks.map((t,i)=>({key:'t'+i,task:t})),...news.map(n=>({key:'n'+n.id,n}))];
  if(!ibUserPick&&String(ibSel).startsWith('t')&&nav.some(x=>x.n&&ixUnread(x.n)))ibSel=null;
  if(ibSel==null||!nav.some(x=>x.key===ibSel)){
    const oldestUnread=[...nav].reverse().find(x=>x.n&&(ixUnread(x.n)||ibPending(x.n)));
    ibSel=(oldestUnread??nav.find(x=>x.task&&IB_BLOCK(x.task))??nav[0])?.key??null;
  }
  const i=nav.findIndex(x=>x.key===ibSel),cur=nav[i];
  if(cur?.n&&ixUnread(cur.n))ixMarkRead(cur.n.id);
  const unread=news.filter(ixUnread).length;
  const chips='<div class="news-filters">'+Object.entries(newsFilters).map(([k,v])=>'<button data-act="news-filter" data-kind="'+k+'"'+(newsFilter===k?' aria-pressed="true" class="on"':'')+'>'+v+'</button>').join('')+'</div>';
  const item=(x)=>{
    if(x.task){const blk=IB_BLOCK(x.task);
      return '<button type="button" class="ib-item ib-task'+(blk?' must':'')+(x.key===ibSel?' sel':'')+'" data-ibk="'+x.key+'"><i class="news-ico">!</i><span class="ib-txt"><small>Tarefa'+(blk?' · <em>Deve responder</em>':'')+'</small><b>'+esc(x.task.text)+'</b></span></button>';}
    const n=x.n,[label,icon]=newsKinds[n.kind]??['Notícia','•'],un=ixUnread(n),pe=ibPending(n);
    return '<button type="button" class="ib-item k-'+n.kind+(n.mine?' mine':'')+(un?' unread':'')+(x.key===ibSel?' sel':'')+'" data-ibk="'+x.key+'"><i class="news-ico">'+icon+'</i>'+(clubs[n.team]?crestBadge(n.team,24):'')+
      '<span class="ib-txt"><small>'+esc(label)+(pe?' · <em>Responder</em>':un?' · <em class="ib-new">Por ler</em>':'')+'</small><b>'+esc(ibSubject(n.text))+'</b></span></button>';
  };
  let listHtml='';
  if(tasks.length)listHtml+='<div class="ib-day ib-todo"><h3>A fazer <small>('+tasks.length+')</small></h3>'+nav.filter(x=>x.task).map(item).join('')+'</div>';
  const days=[];for(const x of nav.filter(x=>x.n)){let d=days.find(y=>y.day===x.n.day);if(!d)days.push(d={day:x.n.day,items:[]});d.items.push(x);}
  listHtml+=days.map(d=>'<div class="ib-day"><h3>'+(d.day===state.today?'Hoje · ':'')+esc(longToday(d.day))+' <small>('+d.items.length+')</small></h3>'+d.items.map(item).join('')+'</div>').join('');
  if(news.length&&ibDays<60)listHtml+='<button class="ib-more" data-ib-more="1">Ver mensagens mais antigas</button>';
  if(!nav.length)listHtml='<p class="tb-empty">Sem mensagens. Carrega em «Avançar dia» para seguires o dia a dia do clube.</p>';
  // painel de leitura
  const up=nav[i-1],down=nav[i+1];
  const foot='<footer><button data-ibk="'+(down?.key??'')+'"'+(down?'':' disabled')+'>↓ Anterior</button><span></span>'+
    '<button class="primary" data-ibk="'+(up?.key??'')+'"'+(up?'':' disabled')+'>Seguinte ↑</button></footer>';
  let pane;
  if(!cur)pane='<div class="ib-read ib-none"><p>Nenhuma mensagem selecionada.</p></div>';
  else if(cur.task){const t=cur.task,blk=IB_BLOCK(t);
    pane='<div class="ib-read"><header><i class="news-ico">!</i><div><small>Tarefa'+(blk?' · deve responder antes de avançar':'')+'</small><h3>'+esc(t.text)+'</h3><span class="ib-date">'+esc(t.due)+'</span></div></header>'+
      '<div class="ib-body"><p>'+(blk?'Tens de tratar disto antes de avançar o dia.':'Lembrete: trata disto quando puderes.')+'</p><div class="news-actions"><button class="primary" data-ib-task="'+tasks.indexOf(t)+'">Abrir</button></div></div>'+foot+'</div>';}
  else{const n=cur.n,[label,icon]=newsKinds[n.kind]??['Notícia','•'],d=new Date(n.day);
    pane='<div class="ib-read" data-ib-open="'+n.id+'"><header>'+(clubs[n.team]?crestBadge(n.team,46):'<i class="news-ico">'+icon+'</i>')+'<div><small>'+esc(label)+(n.mine?' · O meu clube':'')+'</small><h3>'+esc(ibSubject(n.text))+'</h3>'+
      '<span class="ib-date">'+esc(longToday(n.day))+' de '+d.getUTCFullYear()+'</span></div></header><div class="ib-body"><p>'+esc(n.text)+'</p>'+ibCard(n)+newsButtons(n)+'</div>'+foot+'</div>';}
  const blk=ibBlockers().length;
  return '<section class="panel daily-feed ib-feed"><div class="bar"><div><div class="eyebrow">Caixa de correio'+(unread?' · '+unread+' por ler':'')+(blk?' · <span class="ib-must">'+blk+' por resolver</span>':'')+'</div><h2>'+esc(longToday())+' de '+new Date(state.today).getUTCFullYear()+'</h2></div>'+chips+'</div>'+
    (unread?'<div class="ib-status"><button class="news-readall" data-news-readall="1">Marcar todas como lidas</button></div>':'')+
    '<div class="ib-wrap"><div class="ib-list">'+listHtml+'</div>'+pane+'</div></section>';
};
window.addEventListener('click',e=>{
  if(!state||state.match)return;
  const t=e.target.closest?.('[data-ibk],[data-ib-task]');if(!t)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.ibTask!=null){ibOpenTask(ibTasks()[Number(t.dataset.ibTask)]);return;}
  if(!t.dataset.ibk)return;
  ibSel=t.dataset.ibk;ibUserPick=true;if(ibSel.startsWith('n'))ixMarkRead(Number(ibSel.slice(1)));render();
  document.querySelector('.ib-item.sel')?.scrollIntoView({block:'nearest'});
},true);
// «Abrir» de notícias à espera → abre-a na caixa
ixScrollToNews=function(){
  tab=tabs[0];playerPageId=null;newsFilter='all';
  const n=[...(state.dailyNews??[])].find(ibPending);ibSel=n?'n'+n.id:null;render();
  document.querySelector('.ib-feed')?.scrollIntoView({block:'start',behavior:'smooth'});
};
ixShowUnread=function(){
  if(!state||state.match||state.matchSummary||tab!==tabs[0]||playerPageId!=null)return;
  state.newsSeenId=state.newsSeq??0;ibSel=null;ibUserPick=false;render();
};
// «Avançar dia» bloqueado enquanto houver coisas por resolver
dayButtonLabel=(prev=>function(){const l=prev();if(state&&!state.match&&!state.matchSummary&&['Avançar dia','JOGO'].includes(l)&&!seasonOver?.()&&ibBlockers().length)return 'Deve responder';return l;})(dayButtonLabel);
dayAction=(prev=>function(...a){
  if(state&&!state.match&&!state.matchSummary){const b=ibBlockers();if(b.length&&!(typeof seasonOver==='function'&&seasonOver())){
    message('Antes de avançar tens de resolver: '+b.map(x=>x.text).join(' · ')+'.');
    tab=tabs[0];playerPageId=null;const i=ibTasks().findIndex(x=>x.text===b[0].text&&x.target===b[0].target);ibSel='t'+Math.max(0,i);ibUserPick=true;render();scrollTo(0,0);
    return;}}
  return prev(...a);
})(dayAction);
renderView=(prev=>function(){prev();try{const b=document.getElementById('advanceDay');if(b)b.classList.toggle('must-respond',b.textContent.trim()==='Deve responder');}catch{}})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.11 ===== */
#advanceDay.must-respond{background:#e01b24!important;border-color:#e01b24!important;color:#fff!important;text-transform:uppercase;letter-spacing:.06em}
.ib-must{color:#ff8f8f}
.ib-todo h3{color:#ffd56e}
.ib-item.ib-task{border-left-color:#ffd56e88}
.ib-item.ib-task.must{border-left-color:#ff5b5b;background:#ff5b5b10}
.ib-item.ib-task .news-ico{background:#ffd56e;color:#1a1a1a}
.ib-read footer .primary{background:#ffd56e;color:#1a1a1a;border-color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
