"""V4.09 · Caixa de correio no Portal (como o ecrã de notícias do CM4 visto com o REA / Football Manager):
- lista à esquerda agrupada por dia (ícone, emblema, categoria, assunto, «Por ler», «Responder»);
- a notícia completa abre ao lado: data, assunto, texto, cartão do jogador/clube, botões de resposta, anterior/seguinte;
- filtros por categoria (Tudo, Transferências, Rumores, Lesões, O meu clube) e por estado (Todas, Por ler, À espera de resposta);
- marcar todas como lidas, marcar como não lida; ao avançar o dia abre a primeira notícia nova;
- as tarefas pendentes continuam no topo; «Abrir» numa notícia à espera de resposta abre-a na caixa."""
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
// ===== V4.09 · Caixa de correio =====
let ibSel=null,ibStatus='all',ibDays=7;
ixShowRead=true;
function ibPending(n){return Boolean(n&&!n.answered&&n.actions?.length&&state.today-n.day<=7*calendarDay&&state.players[n.pid]?.team===state.team);}
function ibSubject(t){
  const s=String(t??'').replace(/\s+/g,' ').trim();
  const m=s.match(/^(.{25,110}?[.!?:])(\s|$)/);
  const sub=m?m[1]:s.slice(0,95)+(s.length>95?'…':'');
  return sub.replace(/[.:]$/,'');
}
function ibList(){
  const all=[...(state.dailyNews??[])].reverse();
  return all.filter(n=>newsFilter==='all'||(newsFilter==='mine'?n.mine:newsFilter==='injury'?['injury','return'].includes(n.kind):n.kind===newsFilter))
    .filter(n=>ibStatus==='all'||(ibStatus==='unread'?ixUnread(n):ibPending(n)))
    .filter(n=>state.today-n.day<=ibDays*calendarDay);
}
function ibCard(n){
  const p=state.players[n.pid];let h='';
  if(p&&!p.retired){
    h+='<div class="ib-card">'+(clubs[p.team]?crestBadge(p.team,34):'')+'<div><b>'+playerLink(p)+'</b><small>'+esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos · '+(clubs[p.team]?esc(club(p.team)):'Sem clube')+'</small></div>'+
      '<span>'+starRow(starsFromRating(p.rating))+'</span>'+(p.team===state.team?'<small class="muted">'+contractLabel(p)+'</small>':'')+'</div>';
  }
  const other=[n.suitor,n.team].find(t=>clubs[t]&&t!==state.team&&t!==p?.team);
  if(other!=null)h+='<div class="ib-card">'+crestBadge(other,34)+'<div><b><button class="plink" data-act="club" data-id="'+other+'">'+esc(club(other))+'</button></b><small>'+esc(leagues[clubs[other].group]??'')+' · '+esc(countries[clubs[other].country]??'')+'</small></div><span>'+clubStars(other)+'</span></div>';
  return h;
}
function ibRead(n,list){
  if(!n)return '<div class="ib-read ib-none"><p>Nenhuma notícia selecionada.</p><small>Escolhe uma mensagem na lista.</small></div>';
  const [label,icon]=newsKinds[n.kind]??['Notícia','•'];
  const i=list.findIndex(x=>x.id===n.id),prev=list[i-1],next=list[i+1];
  const d=new Date(n.day);
  return '<div class="ib-read" data-ib-open="'+n.id+'"><header>'+(clubs[n.team]?crestBadge(n.team,46):'<i class="news-ico">'+icon+'</i>')+'<div><small>'+esc(label)+(n.mine?' · O meu clube':'')+'</small><h3>'+esc(ibSubject(n.text))+'</h3>'+
    '<span class="ib-date">'+esc(longToday(n.day))+' de '+d.getUTCFullYear()+'</span></div></header>'+
    '<div class="ib-body"><p>'+esc(n.text)+'</p>'+ibCard(n)+newsButtons(n)+'</div>'+
    '<footer><button data-ib-unread="'+n.id+'">Marcar como não lida</button><span></span>'+
      '<button data-ib-go="'+(prev?.id??'')+'"'+(prev?'':' disabled')+'>← Anterior</button><button data-ib-go="'+(next?.id??'')+'"'+(next?'':' disabled')+'>Seguinte →</button></footer></div>';
}
dailyFeed=function(){
  ensureToday();
  const list=ibList();
  if(ibSel==null||!list.some(n=>n.id===ibSel)){const u=list.find(n=>ixUnread(n)||ibPending(n));ibSel=(u??list[0])?.id??null;}
  const sel=list.find(n=>n.id===ibSel);
  if(sel&&ixUnread(sel))ixMarkRead(sel.id);
  const unread=(state.dailyNews??[]).filter(n=>state.today-n.day<=30*calendarDay&&ixUnread(n)).length,pend=(state.dailyNews??[]).filter(ibPending).length;
  const chips='<div class="news-filters">'+Object.entries(newsFilters).map(([k,v])=>'<button data-act="news-filter" data-kind="'+k+'"'+(newsFilter===k?' aria-pressed="true" class="on"':'')+'>'+v+'</button>').join('')+'</div>';
  const st='<div class="ib-status">'+[['all','Todas'],['unread','Por ler'+(unread?' ('+unread+')':'')],['respond','À espera de resposta'+(pend?' ('+pend+')':'')]].map(([k,v])=>'<button data-ib-status="'+k+'"'+(ibStatus===k?' class="on"':'')+'>'+v+'</button>').join('')+
    (unread?'<button class="news-readall" data-news-readall="1">Marcar todas como lidas</button>':'')+'</div>';
  const days=[];for(const n of list){let d=days.find(x=>x.day===n.day);if(!d)days.push(d={day:n.day,items:[]});d.items.push(n);}
  const listHtml=days.length?days.map(d=>'<div class="ib-day"><h3>'+(d.day===state.today?'Hoje · ':'')+esc(longToday(d.day))+' <small>('+d.items.length+')</small></h3>'+
    d.items.map(n=>{const [label,icon]=newsKinds[n.kind]??['Notícia','•'];const un=ixUnread(n),pe=ibPending(n);
      return '<button type="button" class="ib-item k-'+n.kind+(n.mine?' mine':'')+(un?' unread':'')+(n.id===ibSel?' sel':'')+'" data-ib="'+n.id+'"><i class="news-ico">'+icon+'</i>'+(clubs[n.team]?crestBadge(n.team,24):'')+
        '<span class="ib-txt"><small>'+esc(label)+(pe?' · <em>Responder</em>':un?' · <em class="ib-new">Por ler</em>':'')+'</small><b>'+esc(ibSubject(n.text))+'</b></span></button>';}).join('')+'</div>').join('')+
    (ibDays<60?'<button class="ib-more" data-ib-more="1">Ver mensagens mais antigas</button>':''):
    '<p class="tb-empty">'+(ibStatus==='unread'?'Não há mensagens por ler.':ibStatus==='respond'?'Nenhuma mensagem à espera de resposta.':'Sem notícias'+(newsFilter==='all'?'. Carrega em «Avançar dia» para seguires o dia a dia do clube.':' nesta categoria.'))+'</p>';
  const tasks=portalTasks();
  const tbox=tasks.length?'<div class="news-day news-tasks"><h3>Tarefas pendentes</h3>'+tasks.map(t=>'<div class="news-item k-task mine'+(t.urgent?' urgent':'')+'"><i class="news-ico">!</i><div><small>Tarefa · '+esc(t.due)+'</small><p>'+esc(t.text)+'</p>'+
    '<div class="news-actions"><button data-act="open-pending" data-view="'+t.target+'">Abrir</button></div></div></div>').join('')+'</div>':'';
  return '<section class="panel daily-feed ib-feed"><div class="bar"><div><div class="eyebrow">Caixa de correio'+(unread?' · '+unread+' por ler':'')+'</div><h2>'+esc(longToday())+' de '+new Date(state.today).getUTCFullYear()+'</h2></div>'+chips+'</div>'+
    tbox+st+'<div class="ib-wrap"><div class="ib-list">'+listHtml+'</div>'+ibRead(sel,list)+'</div></section>';
};
// cliques da caixa
window.addEventListener('click',e=>{
  if(!state||state.match)return;
  const t=e.target.closest?.('[data-ib],[data-ib-status],[data-ib-go],[data-ib-unread],[data-ib-more]');if(!t)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.ib){ibSel=Number(t.dataset.ib);ixMarkRead(ibSel);render();return;}
  if(t.dataset.ibStatus){ibStatus=t.dataset.ibStatus;ibSel=null;render();return;}
  if(t.dataset.ibGo){if(!t.dataset.ibGo)return;ibSel=Number(t.dataset.ibGo);ixMarkRead(ibSel);render();document.querySelector('.ib-item.sel')?.scrollIntoView({block:'nearest'});return;}
  if(t.dataset.ibUnread){const id=Number(t.dataset.ibUnread);state.newsRead=(state.newsRead??[]).filter(x=>x!==id);const l=ibList(),i=l.findIndex(n=>n.id===id);ibSel=(l[i+1]??l[i-1])?.id??null;if(ibSel===id)ibSel=null;commit();return;}
  if(t.dataset.ibMore){ibDays=ibDays<30?30:60;render();return;}
},true);
// filtro de categoria: limpa a seleção
window.addEventListener('click',e=>{if(e.target.closest?.('[data-act="news-filter"]'))ibSel=null;},true);
// «Abrir» numa notícia à espera de resposta → abre-a na caixa
ixScrollToNews=function(){
  tab=tabs[0];playerPageId=null;ibStatus='respond';newsFilter='all';ibDays=Math.max(ibDays,7);
  const n=[...(state.dailyNews??[])].reverse().find(ibPending);ibSel=n?.id??null;render();
  document.querySelector('.ib-feed')?.scrollIntoView({block:'start',behavior:'smooth'});
};
// ao avançar o dia: abre a primeira mensagem nova
ixShowUnread=function(){
  if(!state||state.match||state.matchSummary||tab!==tabs[0]||playerPageId!=null)return;
  const from=state.newsNewFrom??0;state.newsSeenId=state.newsSeq??0;
  const l=ibList(),n=[...l].reverse().find(x=>x.id>from&&ixUnread(x))??l.find(x=>ixUnread(x));
  if(n&&n.id!==ibSel){ibSel=n.id;render();}
};
// depois de responder, mantém a mesma notícia aberta; nomes clicáveis no texto
renderView=(prev=>function(){
  prev();
  try{
    const pane=document.querySelector('.ib-read');if(!pane)return;
    try{linkPlayersIn([pane.querySelector('.ib-body')].filter(Boolean));}catch{}
    try{linkCoachesIn([pane.querySelector('.ib-body')].filter(Boolean));}catch{}
    const s=document.querySelector('.ib-item.sel'),box=document.querySelector('.ib-list');
    if(s&&box){const r=s.getBoundingClientRect(),b=box.getBoundingClientRect();if(r.top<b.top||r.bottom>b.bottom)box.scrollTop+=r.top-b.top-40;}
  }catch(err){console.error(err);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.09 · Caixa de correio ===== */
.ib-feed .bar{flex-wrap:wrap;gap:10px}
.ib-status{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:12px 0 10px}
.ib-status button{padding:5px 12px;border-radius:999px;font-size:.8rem}
.ib-status button.on{background:#ffd56e;color:#1a1a1a;border-color:#ffd56e}
.ib-status .news-readall{margin-left:auto}
.ib-wrap{display:grid;grid-template-columns:minmax(300px,400px) 1fr;gap:14px;align-items:start}
.ib-list{max-height:calc(100vh - 230px);min-height:320px;overflow:auto;border:1px solid #ffffff14;border-radius:14px;background:#00000026}
.ib-day h3{position:sticky;top:0;z-index:1;margin:0;padding:8px 12px;font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:#141821;border-bottom:1px solid #ffffff10}
.ib-day h3 small{font-weight:400}
.ib-item{display:flex;align-items:flex-start;gap:10px;width:100%;text-align:left;padding:10px 12px;border:0;border-bottom:1px solid #ffffff0d;border-left:3px solid transparent;border-radius:0;background:transparent;color:inherit;cursor:pointer}
.ib-item:hover{background:#ffffff0a}
.ib-item.unread{border-left-color:#ffd56e;background:#ffd56e0d}
.ib-item.unread b{color:#fff}
.ib-item.sel{background:#ffd56e24;border-left-color:#ffd56e}
.ib-item .news-ico{flex:none}
.ib-txt{display:flex;flex-direction:column;gap:2px;min-width:0}
.ib-txt small{font-size:.7rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.ib-txt small em{font-style:normal;color:#ff8f8f;font-weight:800}.ib-txt small em.ib-new{color:#ffd56e}
.ib-txt b{font-size:.9rem;font-weight:600;line-height:1.3;color:#d7dbe4}
.ib-read{position:sticky;top:12px;border:1px solid #ffffff14;border-radius:14px;background:#ffffff06;min-height:320px;display:flex;flex-direction:column}
.ib-read header{display:flex;gap:14px;align-items:center;padding:16px 18px;border-bottom:1px solid #ffffff12}
.ib-read header small{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.72rem;font-weight:800}
.ib-read header h3{margin:2px 0;font-size:1.15rem;line-height:1.3}
.ib-date{color:var(--muted);font-size:.8rem}
.ib-body{padding:16px 18px;flex:1}
.ib-body>p{font-size:1rem;line-height:1.55;margin:0 0 14px}
.ib-card{display:flex;align-items:center;gap:12px;padding:10px 12px;margin:10px 0;border-radius:12px;background:#ffffff08;border:1px solid #ffffff14}
.ib-card>div{display:flex;flex-direction:column;flex:1}.ib-card small{color:var(--muted)}
.ib-read footer{display:flex;gap:8px;align-items:center;padding:10px 18px;border-top:1px solid #ffffff12}
.ib-read footer span{flex:1}
.ib-read footer button{font-size:.8rem;padding:5px 10px}
.ib-none{align-items:center;justify-content:center;color:var(--muted)}
.ib-none p{font-size:1.05rem;margin:0}
.ib-more{display:block;width:calc(100% - 24px);margin:10px 12px}
.ib-feed .news-tasks{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px;margin-top:10px}
.ib-feed .news-tasks h3{grid-column:1/-1;margin:0}
.ib-feed .news-tasks .news-item{margin:0;padding:8px 10px}
.ib-feed .news-tasks .news-item p{margin:2px 0 6px;font-size:.88rem}
@media(max-width:1100px){.ib-wrap{grid-template-columns:1fr}.ib-read{position:static}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
