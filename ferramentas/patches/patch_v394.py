"""V3.94 · Mercado refeito (inspirado no CM4): cabeçalho com estado da janela e orçamentos; separadores
Procurar jogadores (pesquisa com filtros: estado, país, posição, idade, nível, valor, ordenação) · Lista de alvos ·
O meu plantel no mercado (estado, preço pedido e propostas de cada jogador) · Propostas · Empréstimos ·
Treinadores livres · Transferências. Corrige os separadores que não abriam ao clicar."""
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
// ===== V3.94 · Mercado refeito =====
const MK_VIEWS=[['search','Procurar jogadores'],['targets','Lista de alvos'],['squad','O meu plantel no mercado'],['offers','Propostas'],['loans','Empréstimos'],['coaches','Treinadores livres'],['transfers','Transferências']];
const mkF={st:'lista',scope:'pt',pos:'all',age:99,stars:0,val:0,sort:'rating',limit:100};
function mkView(){
  const alias={listed:'search',free:'search',squads:'search'};
  if(alias[marketView]){if(marketView==='free')mkF.st='livre';if(marketView==='listed')mkF.st='lista';marketView=alias[marketView];}
  if(!MK_VIEWS.some(([k])=>k===marketView))marketView='search';
  return marketView;
}
function mkStatusOf(p,listMap){
  if(p.team===freeAgent)return {k:'livre',l:'Livre',why:'Sem clube'};
  const l=listMap.get(p.id);
  if(l)return {k:l.kind,l:l.kind==='lista'?'Na lista':'Empréstimo',why:l.why};
  if(p.contractEnd===state.year)return {k:'fim',l:'Fim de contrato',why:'Contrato acaba esta época'};
  return {k:'normal',l:'—',why:''};
}
function mkHeader(){
  const d=new Date(state.today),w=marketWindowOn(state.today);
  let left='';
  if(w){const end=w===1?Date.UTC(d.getUTCFullYear(),9,15):Date.UTC(d.getUTCFullYear(),0,15);left=Math.max(0,Math.round((end-state.today)/DAY));}
  let b=null;try{b=trBudgetGet();}catch{}
  const tl=b?trBudgetLeft():0,wt=trWageTotal();
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  return '<section class="fx-hero mk-hero" style="--h:'+crestTint(state.team).club+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Mercado de transferências</span><h2>'+esc(club(state.team))+'</h2>'+
    '<p class="ck-sub"><span class="mk-dot '+(w?'on':'off')+'"></span>'+(w?'Mercado aberto · fecha a '+(w===1?'15/10':'15/01')+' (faltam '+left+(left===1?' dia':' dias')+')':'Mercado fechado · abre a '+(d.getUTCMonth()>=9||d.getUTCMonth()===0?'02/01':'01/08')+(trPreSeason()?' · pré-contratos possíveis':''))+'</p></div></div>'+
    '<div class="fx-tiles">'+(b?tile(cash(tl),'Verba para transferências',tl<0?'d':'')+tile(wt.toLocaleString('pt-PT')+' / '+b.wage.toLocaleString('pt-PT')+' €','Salários por mês',wt>b.wage?'d':'')+tile(b.pct+'%','Das vendas é reinvestido'):'')+
    tile(ofOpenIn().length,'Propostas recebidas',ofOpenIn().length?'g':'')+'</div></section>';
}
function mkNav(){
  const v=mkView(),n=ofOpenIn().length;
  return '<nav class="mk-nav" aria-label="Mercado">'+MK_VIEWS.map(([k,l])=>'<button type="button" data-mk="'+k+'"'+(v===k?' class="on" aria-current="true"':'')+'>'+l+(k==='offers'&&n?' <span class="of-n">'+n+'</span>':'')+(k==='targets'&&state.marketTargets?.length?' <span class="mk-c">'+state.marketTargets.length+'</span>':'')+'</button>').join('')+'</nav>';
}
function mkPlayerRow(p,st){
  const own=p.team===state.team;
  const ask=p.team===freeAgent?0:trSellerAsk(p),rec=p.scoutRep?trScoutRec(p):null,queued=state.scoutQueue?.some(x=>x.pid===p.id);
  const label=p.team===freeAgent?'Contratar':st.k==='fim'&&trPreSeason()&&!windowOpen()?'Pré-contrato':'Fazer proposta';
  const can=(windowOpen()||(st.k==='fim'&&trPreSeason()))&&squad().length<22&&p.preAgreed==null;
  const saved=state.marketTargets?.includes(p.id);
  return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td><td>'+(p.team===freeAgent?'<span class="muted">Sem clube</span>':crestBadge(p.team,18)+' '+esc(club(p.team)))+'</td>'+
    '<td>'+starRow(starsFromRating(p.rating))+'</td><td>'+cash(price(p))+'</td><td class="trl-ask">'+(p.team===freeAgent?'—':cash(ask))+'</td>'+
    '<td>'+(st.k!=='normal'?'<span class="mk-st mk-'+st.k+'" title="'+esc(st.why)+'">'+esc(st.l)+'</span>':'<span class="muted">—</span>')+'</td><td>'+contractLabel(p)+'</td>'+
    '<td>'+(rec?'<b class="sc-l sc-'+rec[0]+' sc-mini" title="'+esc(rec[1])+'">'+rec[0]+'</b>':queued?'<span class="muted">a observar</span>':'<button class="mk-mini" data-scout="'+p.id+'">Olheiro</button>')+'</td>'+
    '<td class="mk-acts">'+(own?'':'<button data-act="buy" data-id="'+p.id+'"'+(can?'':' disabled')+'>'+label+'</button>')+
    '<button class="mk-mini mk-star'+(saved?' on':'')+'" data-act="target-toggle" data-id="'+p.id+'" title="'+(saved?'Retirar dos alvos':'Guardar como alvo')+'">★</button></td></tr>';
}
const MK_HEAD='<thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Valor</th><th>Pedem</th><th>Estado</th><th>Contrato</th><th>Olheiro</th><th></th></tr></thead>';
function mkSearch(){
  const listMap=new Map(trAiListedAll().map(x=>[x.p.id,x]));
  const me=trLeague(state.team);let budget=0;try{budget=trBudgetLeft();}catch{}
  let rows=state.players.filter(p=>!p.retired&&isTransferable(p)&&owningClub(p.team)!==owningClub(state.team)).map(p=>({p,st:mkStatusOf(p,listMap)}));
  if(mkF.st!=='all')rows=rows.filter(r=>r.st.k===mkF.st);
  if(mkF.scope==='pt')rows=rows.filter(r=>(r.p.team===freeAgent?countries.indexOf(r.p.nationality)===0:clubs[r.p.team]?.country===0));
  if(mkF.scope==='liga')rows=rows.filter(r=>trLeague(r.p.team)===me);
  if(mkF.pos!=='all')rows=rows.filter(r=>mkF.pos==='GR'?r.p.role==='GR':mkF.pos==='DM'?r.p.role==='DefesaMedio':r.p.role==='Avancado');
  rows=rows.filter(r=>(r.p.age??25)<=mkF.age&&starsFromRating(r.p.rating)>=mkF.stars);
  if(mkF.val===-1)rows=rows.filter(r=>price(r.p)<=budget);else if(mkF.val>0)rows=rows.filter(r=>price(r.p)<=mkF.val);
  const sorters={rating:(a,b)=>b.p.rating-a.p.rating,value:(a,b)=>price(a.p)-price(b.p),age:(a,b)=>(a.p.age??30)-(b.p.age??30),pot:(a,b)=>(b.p.potential??0)-(a.p.potential??0)};
  rows.sort(sorters[mkF.sort]??sorters.rating);
  const chip=(k,v,l)=>'<button type="button" data-mkf="'+k+'" data-v="'+v+'"'+(String(mkF[k])===String(v)?' class="on" aria-pressed="true"':'')+'>'+l+'</button>';
  const sel=(k,opts)=>'<select data-mkf-sel="'+k+'">'+opts.map(([v,l])=>'<option value="'+v+'"'+(String(mkF[k])===String(v)?' selected':'')+'>'+l+'</option>').join('')+'</select>';
  const filters='<div class="mk-filters">'+
    '<div class="mk-frow"><span>Estado</span><div class="fx-switch">'+chip('st','lista','Na lista')+chip('st','emprest','Para empréstimo')+chip('st','fim','Fim de contrato')+chip('st','livre','Livres')+chip('st','all','Todos')+'</div></div>'+
    '<div class="mk-frow"><span>Onde</span><div class="fx-switch">'+chip('scope','pt','Portugal')+chip('scope','liga','A minha liga')+chip('scope','all','Todo o mundo')+'</div>'+
      '<span>Posição</span><div class="fx-switch">'+chip('pos','all','Todas')+chip('pos','GR','GR')+chip('pos','DM','Def./Méd.')+chip('pos','AV','Avançados')+'</div></div>'+
    '<div class="mk-frow"><span>Idade até</span>'+sel('age',[[99,'Qualquer'],[21,'21'],[23,'23'],[26,'26'],[30,'30']])+
      '<span>Nível mínimo</span>'+sel('stars',[[0,'Qualquer'],[2,'2 ★'],[3,'3 ★'],[3.5,'3,5 ★'],[4,'4 ★'],[4.5,'4,5 ★']])+
      '<span>Valor até</span>'+sel('val',[[0,'Sem limite'],[-1,'O meu orçamento'],[25000,'25 mil €'],[50000,'50 mil €'],[100000,'100 mil €'],[250000,'250 mil €']])+
      '<span>Ordenar</span>'+sel('sort',[['rating','Nível'],['pot','Potencial'],['value','Mais barato'],['age','Mais novo']])+'</div></div>';
  const shown=rows.slice(0,mkF.limit);
  return '<section class="fx-month mk-sec"><header><span>Procurar jogadores</span><small>'+rows.length+' encontrados · clica no nome para ver o perfil · ★ guarda como alvo</small></header>'+filters+
    (shown.length?'<div class="scroll"><table class="fx-table mk-table">'+MK_HEAD+'<tbody>'+shown.map(r=>mkPlayerRow(r.p,r.st)).join('')+'</tbody></table></div>'+
      (rows.length>mkF.limit?'<div class="tr-more"><button data-mk-more>Mostrar mais ('+(rows.length-mkF.limit)+')</button></div>':''):'<p class="fx-empty">Nenhum jogador com estes filtros. Experimenta «Todos» ou «Todo o mundo».</p>')+
    '<p class="tr-how">«Na lista»: os clubes querem vender e pedem menos. «Fim de contrato»: a partir de janeiro podes fazer pré-contrato sem pagar ao clube. Pede um relatório ao olheiro antes de gastar.</p></section>';
}
function mkTargets(){
  const listMap=new Map(trAiListedAll().map(x=>[x.p.id,x]));
  const list=(state.marketTargets??[]).map(id=>state.players[id]).filter(p=>p&&!p.retired&&p.team!==state.team);
  return '<section class="fx-month mk-sec"><header><span>Lista de alvos</span><small>'+list.length+' jogadores que estás a seguir</small></header>'+
    (list.length?'<div class="scroll"><table class="fx-table mk-table">'+MK_HEAD+'<tbody>'+list.map(p=>mkPlayerRow(p,mkStatusOf(p,listMap))).join('')+'</tbody></table></div>':
      '<p class="fx-empty">Ainda não tens alvos. Em «Procurar jogadores» carrega na ★ para seguir um jogador.</p>')+'</section>';
}
function mkSquad(){
  const list=squad().filter(p=>!p.retired&&isTransferable(p)).sort((a,b)=>b.rating-a.rating);
  const offers=ofOpenIn();
  const rows=list.map(p=>{const n=offers.filter(o=>o.pid===p.id),best=n.reduce((m,o)=>Math.max(m,o.fee),0),m=mood(p);
    return '<tr><td>'+playerLink(p)+(m.wantsOut?' <span class="mk-st mk-out">Quer sair</span>':'')+(p.preAgreed!=null?' <span class="mk-st mk-fim">Acordo c/ '+esc(club(p.preAgreed))+'</span>':'')+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+(p.age??'—')+'</td><td>'+starRow(starsFromRating(p.rating))+'</td><td>'+cash(price(p))+'</td>'+
      '<td><select data-mk-status="'+p.id+'">'+Object.entries(TR_STATUS).map(([k,l])=>'<option value="'+k+'"'+(trStatus(p)===k?' selected':'')+'>'+l+'</option>').join('')+'</select></td>'+
      '<td>'+(p.askPrice?cash(p.askPrice):'<span class="muted">—</span>')+'</td><td>'+(n.length?'<button class="mk-mini" data-mk="offers">'+n.length+' · até '+cash(best)+'</button>':'<span class="muted">—</span>')+'</td>'+
      '<td>'+contractLabel(p)+'</td><td>'+(p.wage?p.wage.toLocaleString('pt-PT')+' €':'—')+'</td><td><button class="mk-mini" data-mk-manage="'+p.id+'">Gerir</button></td></tr>';}).join('');
  return '<section class="fx-month mk-sec"><header><span>O meu plantel no mercado</span><small>Muda o estado de cada jogador; o preço pedido e as regras estão em «Gerir» (perfil › Contrato)</small></header>'+
    '<div class="scroll"><table class="fx-table mk-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Nível</th><th>Valor</th><th>Estado</th><th>Preço pedido</th><th>Propostas</th><th>Contrato</th><th>Salário</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<p class="tr-how">Na lista e dispensáveis recebem mais propostas (mais baixas); intransferíveis quase nenhuma. Pôr um titular na lista deixa-o ofendido; quem quer sair agradece.</p></section>';
}
market=function(){
  const v=mkView();
  const body={search:mkSearch,targets:mkTargets,squad:mkSquad,offers:marketOffers,loans:loanView,coaches:marketCoaches,transfers:allTransfers}[v]();
  return '<div class="fx-page mk-page">'+mkHeader()+mkNav()+(v==='loans'?loanProposal():'')+transferProposal()+body+'</div>';
};
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-mk],[data-mkf],[data-mk-more],[data-mk-manage]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.mk){marketView=b.dataset.mk;if(b.dataset.mk==='offers')ofView='in';tab='Mercado';playerPageId=null;negotiation=null;loanCandidate=null;render();scrollTo(0,0);return;}
  if(b.dataset.mkf){const k=b.dataset.mkf;mkF[k]=b.dataset.v;mkF.limit=100;render();return;}
  if(b.hasAttribute('data-mk-more')){mkF.limit+=100;render();return;}
  if(b.dataset.mkManage){playerPageId=Number(b.dataset.mkManage);playerPageTab='contract';render();scrollTo(0,0);return;}
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state)return;
  if(el?.dataset?.mkfSel){const k=el.dataset.mkfSel;mkF[k]=['age','stars','val'].includes(k)?Number(el.value):el.value;mkF.limit=100;render();return;}
  if(el?.dataset?.mkStatus){const p=state.players[Number(el.dataset.mkStatus)];if(p&&p.team===state.team){trSetStatus(p,el.value);commit('Estado de '+p.name+': '+TR_STATUS[el.value]+'.');}}
},true);
// o botão antigo «market-tab» (de outros sítios) passa a aceitar todos os separadores
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-act="market-tab"]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();marketView=b.dataset.view;tab='Mercado';render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.94 · Mercado ===== */
.mk-page{display:flex;flex-direction:column;gap:14px}
.mk-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;vertical-align:middle}
.mk-dot.on{background:#7be0a0;box-shadow:0 0 8px #7be0a0}.mk-dot.off{background:#ff8f8f}
.mk-hero .fx-tile.g b{color:#7be0a0}
.mk-nav{display:flex;flex-wrap:wrap;gap:6px;padding:6px;border-radius:14px;background:#ffffff08;border:1px solid #ffffff12}
.mk-nav button{padding:9px 14px;border-radius:10px;background:none;border:0;font-weight:700;color:var(--muted)}
.mk-nav button.on{background:#ffd56e;color:#1a1206}
.mk-nav button:hover:not(.on){color:#fff;background:#ffffff0d}
.mk-c{display:inline-grid;place-items:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#ffffff22;font-size:.7rem;margin-left:4px}
.mk-filters{display:grid;gap:8px;padding:12px 16px 6px}
.mk-frow{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.mk-frow>span{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e;font-weight:800}
.mk-frow select{padding:6px 10px;border-radius:8px}
.mk-table td{vertical-align:middle}
.mk-st{font-size:.74rem;font-weight:700;padding:2px 9px;border-radius:999px;background:#ffffff10;white-space:nowrap}
.mk-lista{color:#ffd56e}.mk-emprest{color:#8fc3ff}.mk-fim{color:#ff8f8f}.mk-livre{color:#7be0a0}.mk-out{color:#ff8f8f}
.mk-mini{padding:4px 9px;font-size:.78rem;border-radius:8px}
.mk-acts{display:flex;gap:6px;align-items:center;white-space:nowrap}
.mk-star{color:var(--muted)}.mk-star.on{color:#ffd56e;border-color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
