"""V3.79 · Acontecimentos ao ritmo do ambiente (adeptos, direção, jogadores), mensagens novas no Portal ao avançar,
Contrato e Promessas no perfil do jogador, numeração confirmada volta ao Portal, equipas B com as cores e camisolas da A."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# notícias com identificador (para saber quais são novas)
once("""'<div class="news-item k-'+n.kind+(n.mine?' mine':'')+'"><i class="news-ico">'+icon""",
     """'<div class="news-item k-'+n.kind+(n.mine?' mine':'')+(n.id>(state.newsNewFrom??Infinity)?' unread':'')+'" data-nid="'+n.id+'"><i class="news-ico">'+icon""", "nid")
# ao avançar: mostrar logo as mensagens novas
once("if(ixShouldStop(run.before))return r;", "if(ixShouldStop(run.before)){ixShowUnread();return r;}", "unread1")
once("if(run.n>=45||ixShouldStop(run.before)){ixRun=null;ixRunLabel(false);render();return;}",
     "if(run.n>=45||ixShouldStop(run.before)){ixRun=null;ixRunLabel(false);render();ixShowUnread();return;}", "unread2")
once("if(ixRun){clearTimeout(ixRun.timer);ixRun=null;ixRunLabel(false);render();return;}",
     "if(ixRun){clearTimeout(ixRun.timer);ixRun=null;ixRunLabel(false);render();ixShowUnread();return;}", "unread3")
once("tab=tabs[0];playerPageId=null;try{coachPageId=null;}catch{}\n  render();scrollTo(0,0);",
     "tab=tabs[0];playerPageId=null;try{coachPageId=null;}catch{}\n  state.newsNewFrom=state.newsSeenId??0;render();", "unread0")
# perfil do jogador: separadores Contrato e Promessas
once("[['overview','Visão geral'],['history','Histórico']].map(([k,v])=>'<button data-pp-tab=",
     "[['overview','Visão geral'],['contract','Contrato'],['promises','Promessas'],['history','Histórico']].map(([k,v])=>'<button data-pp-tab=", "pptabs")
once("""  if(playerPageTab==='history')return '<div class="fx-page pp-page">'+nav+hero+playerHistoryPage(p)+'</div>';""",
     """  if(playerPageTab==='history')return '<div class="fx-page pp-page">'+nav+hero+playerHistoryPage(p)+'</div>';
  if(playerPageTab==='contract')return '<div class="fx-page pp-page">'+nav+hero+ppContractPage(p)+'</div>';
  if(playerPageTab==='promises')return '<div class="fx-page pp-page">'+nav+hero+ppPromisesPage(p)+'</div>';""", "pppages")
# promessas: registar se foram cumpridas ou quebradas
once("if(pr.type==='start'?started:used){p.promise=null;", "if(pr.type==='start'?started:used){p.promise=null;p.promiseResult='kept';", "kept")
once("else if(--pr.left<=0){p.promise=null;", "else if(--pr.left<=0){p.promise=null;p.promiseResult='broken';", "broken")
# acordos de contrato ficam registados no separador Contrato
once("function ixContractDeal(p,q,fx){\n  const t=q.toLowerCase();",
     "function ixContractDeal(p,q,fx){\n  ixContractDealLog(p,q,fx);\n}\nfunction ixContractDealRaw(p,q,fx){\n  const t=q.toLowerCase();", "deal")

JS = r"""
// ===== V3.79 =====
// --- acontecimentos ao ritmo do ambiente (sem dias fixos) ---
function ixContractDealLog(p,q,fx){
  ixContractDealRaw(p,q,fx);
  if(fx.note){p.dealLog??=[];p.dealLog.push({day:state.today,text:fx.note});p.dealLog=p.dealLog.slice(-12);}
}
function ixUnhappy(day){
  let pref=[];try{pref=naturalStarters();}catch{}
  return ixSquad().filter(p=>isTransferable(p)&&!(p.talkCooldownUntil&&day<p.talkCooldownUntil)).map(p=>{
    const m=mood(p);let w=0;
    if(m.wantsOut)w+=3;
    if((m.unrest??0)>=40)w+=2;
    try{if((p.benchStreak??0)>=2&&expectedSquadRole(p,pref)==='starter')w+=2;}catch{}
    if(p.promise&&(p.promise.left??9)<=1)w+=1;
    if((p.confidence??70)<45)w+=1;
    return [p,w];
  }).filter(([,w])=>w>0);
}
function ixDaily(day){
  if(!state?.players||!state.coachProfileDone||state.match)return;
  const s=ixState();
  if(new Date(day).getUTCDay()===1){s.boardMod=Math.round((s.boardMod??0)*.85);s.pressMod=Math.round((s.pressMod??0)*.85);}
  for(const p of [...s.pending]){
    if(day-p.day<=7*DAY)continue;
    s.pending=s.pending.filter(x=>x!==p);
    const n=state.dailyNews?.find(x=>x.ix===p.id);if(n)n.answered='Ficou sem resposta.';
    const fx={pid:p.ctx.pid};
    if(p.kind==='player')fx.p1={c:-2,u:6};else if(p.kind==='locker')fx.team=-1;else if(p.kind==='fans')fx.fans=-2;else fx.board=-3;
    ixApply(fx);
    pushNews({kind:'board',mine:true,team:state.team,text:'Ficou sem resposta: '+p.title.toLowerCase()+'.'+(p.kind==='player'&&state.players[p.ctx.pid]?' '+state.players[p.ctx.pid].name+' sentiu-se ignorado.':'')});
  }
  ixClauseDay(day);
  if(s.pending.length>=1)return;
  if(s.lastEvent!=null&&day-s.lastEvent<5*DAY)return;
  // o que pesa: adeptos zangados exigem, direção insatisfeita chama, jogadores sem minutos pedem conversa
  const fans=fansState().mood,board=boardSatisfaction(),unhappy=ixUnhappy(day);
  const low=ixSquad().filter(p=>(p.confidence??70)<45).length;
  const need={
    player:.018+Math.min(.09,unhappy.reduce((a,[,w])=>a+w,0)*.01),
    fans:.012+(fans<40?(40-fans)*.003:fans>=80?.008:0),
    board:.006+(board<45?(45-board)*.003:0),
    locker:.016+low*.005
  };
  const total=Object.values(need).reduce((a,b)=>a+b,0);
  if(Math.random()>Math.min(.3,total))return;
  let r=Math.random()*total,kind='locker';
  for(const [k,v] of Object.entries(need)){r-=v;if(r<=0){kind=k;break;}}
  const sq=ixSquad().filter(p=>isTransferable(p));
  if(kind==='player'){
    let p=null;
    if(unhappy.length){let t=Math.random()*unhappy.reduce((a,[,w])=>a+w,0);for(const [q,w] of unhappy){t-=w;if(t<=0){p=q;break;}}}
    p??=newsRandom(sq.filter(q=>!(q.talkCooldownUntil&&day<q.talkCooldownUntil)));
    if(!p)return;
    const topic=ixPlayerTopic(p),ctx=ixCtx({pid:p.id,extra:{topic}}),sess=ixNew('player','Pedido de conversa',['jogador_'+topic],ctx);
    if(!sess.items.length)return;
    ixQueue(sess,p.name+' pede para falar contigo no gabinete.',p.id);
  }else if(kind==='fans'){
    const cat=fans<40?'adeptos_protesto':fans>=70?'adeptos_festa':'adeptos_geral';
    const ctx=ixCtx({extra:{cat}}),sess=ixNew('fans',fans<40?'Os adeptos exigem respostas':'Adeptos',[cat],ctx);
    if(!sess.items.length)return;
    ixQueue(sess,(fans<40?'Adeptos descontentes: ':'Adeptos: ')+ixFill(IX_BANK[cat][sess.items[0].i][0],ctx).replace(/\s*(O que fazes\?|Aceitas\?|Vais ter com eles\?)$/,''),ctx.pid);
  }else if(kind==='board'){
    const ctx=ixCtx(),sess=ixNew('board_ask',board<45?'A direção está insatisfeita':'A direção quer falar contigo',['direcao_avaliacao'],ctx);
    if(!sess.items.length)return;
    ixQueue(sess,board<45?'A direção está insatisfeita ('+board+'/100) e chama-te ao gabinete do presidente.':'A direção chama-te ao gabinete do presidente.',null);
  }else{
    if(sq.length<2)return;
    const a=newsRandom(sq),b=newsRandom(sq.filter(x=>x!==a));
    const ctx=ixCtx({pid:a.id,pid2:b.id}),sess=ixNew('locker','Balneário',['balneario'],ctx);
    if(!sess.items.length)return;
    ixQueue(sess,'Balneário: '+ixFill(IX_BANK.balneario[sess.items[0].i][0],ctx).replace(/\s*(O que fazes\?|Como reages\?)$/,''),a.id);
  }
  s.lastEvent=day;
}
// --- Portal: mensagens novas ao avançar o dia ---
function ixShowUnread(){
  if(!state||state.match||state.matchSummary)return;
  if(tab!==tabs[0]||playerPageId!=null)return;
  const from=state.newsNewFrom??0;
  state.newsSeenId=state.newsSeq??0;
  const first=[...document.querySelectorAll('.news-day:not(.news-tasks) .news-item[data-nid]')].find(el=>Number(el.dataset.nid)>from);
  if(first){const y=first.getBoundingClientRect().top+scrollY-110;scrollTo({top:Math.max(0,y),behavior:'smooth'});}
  else scrollTo(0,0);
}
// --- numeração confirmada: volta ao Portal ---
document.addEventListener('click',e=>{
  if(!e.target.closest?.('[data-num="confirm"]')||!state)return;
  setTimeout(()=>{if(state&&!state.match&&!state.matchSummary){tab=tabs[0];playerPageId=null;render();scrollTo(0,0);}},120);
},true);
// --- promessas: registo de tudo o que foi prometido a cada jogador ---
const IX_PROM={start:'Ser titular nos próximos jogos',play:'Jogar nos próximos jogos',renew:'Falar da renovação no fim da época'};
function ixPromiseScan(){
  if(!state?.players)return;
  const log=state.promiseLog??=[];
  for(const p of ixSquad()){
    const open=log.filter(x=>x.pid===p.id&&x.status==='open');
    if(p.promise){
      let e=open.find(x=>x.type===p.promise.type);
      if(!e){for(const o of open){o.status='replaced';o.end=state.today;}
        e={pid:p.id,type:p.promise.type,day:state.today,status:'open',left:p.promise.left??null,total:p.promise.left??null,year:p.promise.year??state.year};log.push(e);}
      e.left=p.promise.left??null;
    }else if(open.length){
      for(const o of open){o.status=p.promiseResult==='broken'?'broken':p.promiseResult==='kept'?'kept':'kept';o.end=state.today;o.left=0;}
      p.promiseResult=null;
    }
  }
  state.promiseLog=log.slice(-120);
}
moodDay=(prev=>function(day){prev(day);try{ixPromiseScan();}catch(e){console.error(e);}})(moodDay);
renderView=(prev=>function(){try{ixPromiseScan();}catch(e){console.error(e);}prev();})(renderView);
// promessa de renovação: vê-se no fim da época
advanceSeason=(prev=>function(...a){
  try{for(const p of ixSquad()){if(p.promise?.type!=='renew')continue;
    const ok=(p.contractEnd??state.year)>state.year;
    p.promise=null;p.promiseResult=ok?'kept':'broken';
    if(!ok){const m=mood(p);m.unrest=Math.min(100,(m.unrest??0)+25);p.confidence=Math.max(25,(p.confidence??70)-8);
      pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' sente-se enganado: prometeste falar da renovação e o contrato não foi renovado.'});}
  }ixPromiseScan();}catch(e){console.error(e);}
  return prev(...a);
})(advanceSeason);
function ppPromisesPage(p){
  const log=(state.promiseLog??[]).filter(x=>x.pid===p.id).slice().reverse();
  const st=x=>x.status==='open'?['Em curso','y',x.type==='renew'?'Até ao fim da época':x.left!=null?'Faltam '+x.left+' jogo'+(x.left===1?'':'s'):'—']:x.status==='kept'?['Cumprida','g','']:x.status==='broken'?['Quebrada','r','']:['Substituída','n',''];
  const rows=log.map(x=>{const [lab,c,extra]=st(x);return '<tr><td>'+shortDate(x.day)+'</td><td>'+esc(IX_PROM[x.type]??x.type)+'</td><td>'+(x.total?x.total+' jogos':x.type==='renew'?'Fim da época':'—')+'</td><td><span class="pr-st '+c+'">'+lab+'</span> <small class="muted">'+esc(extra)+'</small></td><td>'+(x.end?shortDate(x.end):'—')+'</td></tr>';}).join('');
  const own=p.team===state.team;
  return '<section class="fx-month"><header><span>Promessas</span><small>'+(own?'O que prometeste a '+esc(p.name)+' e se está a ser cumprido':'Só vês as promessas feitas a jogadores do teu plantel')+'</small></header>'+
    (rows?'<div class="scroll"><table class="fx-table"><thead><tr><th>Data</th><th>Promessa</th><th>Prazo</th><th>Estado</th><th>Fechada</th></tr></thead><tbody>'+rows+'</tbody></table></div>':
      '<p class="fx-empty">'+(own?'Ainda não fizeste promessas a este jogador. As promessas nascem nas conversas do gabinete.':'Sem promessas.')+'</p>')+
    '<p class="tr-how">Promessa cumprida: o jogador ganha confiança. Promessa quebrada: fica inquieto e pode pedir para sair.</p></section>';
}
// --- separador Contrato ---
function ppContractPage(p){
  const free=p.team===freeAgent,loan=activeLoan(p),own=p.team===state.team,v=price(p);
  const end=p.contractEnd??state.year,left=Math.max(0,end-state.year+1);
  const rows=[
    ['Clube',free?'Sem clube':esc(club(p.team))],
    ['Contrato até',free?'—':'30/06/'+(end+1)+' · '+left+' época'+(left===1?'':'s')],
    ['Salário mensal',p.wage?p.wage.toLocaleString('pt-PT')+' €':'—'],
    ['Salário anual',p.wage?(p.wage*12).toLocaleString('pt-PT')+' €':'—'],
    ['Valor de mercado',Math.round(v*.85/1000)+' – '+Math.round(v*1.25/1000)+' mil €'],
    ['Cláusula de rescisão',p.releaseClause?cash(p.releaseClause)+' · outro clube pode pagá-la na janela de mercado':'Sem cláusula'],
    ['Empréstimo',loan?'Emprestado':'Não'],
    ['Renovação prometida',p.promise?.type==='renew'?'Sim · até ao fim da época':'Não']
  ];
  const deals=(p.dealLog??[]).slice().reverse();
  return '<div class="pp-two"><section class="fx-month"><header><span>Contrato</span><small>'+(own?'Jogador do teu plantel':'Informação pública')+'</small></header><table class="fx-table pp-ct"><tbody>'+
    rows.map(([a,b])=>'<tr><th>'+a+'</th><td>'+b+'</td></tr>').join('')+'</tbody></table></section>'+
    '<section class="fx-month"><header><span>Acordos e alterações</span><small>O que mudou no contrato depois das conversas</small></header>'+
    (deals.length?'<ul class="pp-deals">'+deals.map(d=>'<li><small>'+shortDate(d.day)+'</small> '+esc(d.text)+'</li>').join('')+'</ul>':'<p class="fx-empty">Sem alterações ao contrato.</p>')+'</section></div>';
}
// --- equipas B: cores e camisola da equipa A ---
crestTint=(prev=>function(team){return prev(parentOf.has(team)?owningClub(team):team);})(crestTint);
kitCard=(prev=>function(id){const n=clubs[id]?.name;if(parentOf.has(id)&&!clubKits[n])return prev(owningClub(id));return prev(id);})(kitCard);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.79 ===== */
.news-item.unread{box-shadow:inset 3px 0 0 #ffd56e}
.news-item.unread>div>small::after{content:' · NOVA';color:#ffd56e;font-weight:800}
.pr-st{font-size:.78rem;font-weight:700;padding:2px 9px;border-radius:999px;background:#ffffff0d}
.pr-st.g{color:#7be0a0}.pr-st.r{color:#ff8f8f}.pr-st.y{color:#ffd56e}.pr-st.n{color:var(--muted)}
.pp-two{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:16px}
.pp-ct th{text-align:left;color:var(--muted);font-weight:600;width:42%}
.pp-deals{list-style:none;margin:0;padding:6px 16px 14px;display:grid;gap:8px}
.pp-deals small{color:#ffd56e;margin-right:6px}
@media(max-width:1000px){.pp-two{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
