"""V3.78 · Barra da energia no perfil, Direção no separador próprio, fichas de jogo sem barra, competições clicáveis,
Portal automático, «Abrir» desce à mensagem, dias a correr sozinhos, interações de 15 em 15 dias, pedidos com custos
e efeitos reais (finanças, lotação, formação, capitão, cláusulas de rescisão)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# perfil: barra também para a energia
once("""<p class="muted">Energia para o próximo jogo · '+Math.round(p.fitness)+'%</p>')+""",
     """<p class="muted pp-en">Energia para o próximo jogo · '+Math.round(p.fitness)+'%</p>'+meter(Math.round(p.fitness),60))+""", "energybar")
# «Abrir» das notícias: desce até à notícia à espera de resposta (e não para a caixa das tarefas)
once("else if(target==='news'){document.querySelector('.news-actions')?.scrollIntoView?.({block:'center'});}",
     "else if(target==='news'){ixScrollToNews();}", "newsscroll")
# interações: um acontecimento de cada vez, de 15 em 15 dias (mais ou menos)
once("  if(s.pending.length>=3)return;\n  const sq=ixSquad().filter(p=>isTransferable(p));\n  const r=Math.random();",
     "  ixClauseDay(day);\n  if(s.pending.length>=1)return;\n  if(s.nextEvent==null){s.nextEvent=day+(10+Math.floor(Math.random()*8))*DAY;return;}\n  if(day<s.nextEvent)return;\n  s.nextEvent=day+(12+Math.floor(Math.random()*7))*DAY;\n  const sq=ixSquad().filter(p=>isTransferable(p));\n  const r=Math.random()*.35;", "ixfreq")
# pedidos à direção: custos e efeitos reais
once("""      if(req==='pavilhao'){fx.fans=5;fx.team=2;fx.note='Obras aprovadas: melhores condições no pavilhão';}
      if(req==='formacao'){fx.board=4;fx.fans=2;fx.note='Mais apoio à formação aprovado';}
      if(req==='contrato'){const co=userCoach();if(co){co.contractEnd=Math.max(co.contractEnd??state.year,state.year)+1;fx.note='Contrato renovado até '+(co.contractEnd+1);}fx.board=2;}""",
     """      if(req==='pavilhao'){const cost=ixCost(.05,15000,120000),seats=ixSeatsGain();postFinance(state,owningClub(state.team),'works',-cost,'Obras no pavilhão aprovadas pela direção');
        const w=state.ix.works??={seats:0,count:0};w.seats+=seats;w.count++;fx.fans=5;fx.team=2;fx.cost=cost;fx.note='Obras aprovadas: +'+seats+' lugares no pavilhão (mais bilheteira em casa)';}
      if(req==='formacao'){const cost=ixCost(.03,8000,60000);postFinance(state,owningClub(state.team),'youth',-cost,'Investimento na formação aprovado pela direção');
        state.ix.youthBoost=(state.ix.youthBoost??0)+1;fx.board=4;fx.fans=2;fx.cost=cost;fx.note='Mais apoio à formação: os jovens da próxima época vão ter mais potencial';}
      if(req==='contrato'){const co=userCoach();if(co){co.contractEnd=Math.max(co.contractEnd??state.year,state.year)+1;co.wage=Math.round((co.wage??0)*1.05);fx.note='Contrato renovado até '+(co.contractEnd+1)+(co.wage?' · salário '+cash(co.wage)+'/mês':'');}fx.board=2;}""", "boardcosts")
once("if(fx.money)out.push('<span class=\"g\">Orçamento +'+cash(fx.money)+'</span>');",
     "if(fx.money)out.push('<span class=\"g\">Orçamento +'+cash(fx.money)+'</span>');if(fx.cost)out.push('<span class=\"r\">Custo '+cash(fx.cost)+' (Finanças)</span>');", "costchip")
# pedidos dos jogadores ligados ao contrato, ao salário, à capitania e às cláusulas
once("""        if(topic==='aumento'&&p1.wage){p1.wage=Math.round(p1.wage*1.1);fx.note='Salário de '+p1.name+' sobe 10%';fx.board=-2;}""",
     """        if(topic==='aumento')ixContractDeal(p1,c.qtext??'',fx);
        if(topic==='capitao'){try{state.leadership??={};const L=state.leadership[state.team]??={};L.captain=p1.id;fx.note=p1.name+' passa a ser o capitão';}catch(e){console.error(e);}}""", "playerdeal")
once("if(['minutos','jovem','posicao','capitao'].includes(topic))", "if(['minutos','jovem','posicao'].includes(topic))", "promisetopics")
once("const out=ixResolve(sess,tone);", "sess.ctx.qtext=IX_BANK[it.cat][it.i][0];const out=ixResolve(sess,tone);", "qtext2")

JS = r"""
// ===== V3.78 =====
financeTypes.works='Obras no pavilhão';financeTypes.youth='Investimento na formação';financeTypes.playerDeal='Prémios e regalias a jogadores';
function ixCost(pct,min,max){const bal=Math.abs(state.finances?.[owningClub(state.team)]?.balance??100000);return Math.round(ixClamp(bal*pct,min,max)/500)*500;}
function ixSeatsGain(){return 150+Math.floor(Math.random()*4)*50;}
// --- lotação do pavilhão aumenta com as obras ---
gameEconomics=(prev=>function(game,actual=false){
  const e=prev(game,actual),seats=state?.ix?.works?.seats??0;
  if(!seats||game.neutral||game.home!==state.team)return e;
  const cap=e.capacity+seats,att=Math.min(cap,Math.round(e.attendance*(cap/Math.max(1,e.capacity))));
  const gate=att*e.price;
  return {...e,capacity:cap,attendance:att,shares:[gate,0]};
})(gameEconomics);
// --- formação: os jovens da época seguinte têm mais potencial ---
academyPlayer=(prev=>function(s,team,role,names){
  prev(s,team,role,names);
  const boost=s.ix?.youthBoost??0;
  if(boost>0&&owningClub(team)===owningClub(s.team)){const p=s.players[s.players.length-1];p.potential=Math.min(95,(p.potential??60)+6*boost);p.rating=Math.min(60,p.rating+2*boost);}
})(academyPlayer);
advanceSeason=(prev=>function(...a){const r=prev(...a);try{if(state?.ix?.youthBoost)state.ix.youthBoost=0;}catch{}return r;})(advanceSeason);
// --- contratos, salários, prémios e cláusulas pedidos pelos jogadores ---
function ixContractDeal(p,q,fx){
  const t=q.toLowerCase();
  if(/cláusula/.test(t)){p.releaseClause=Math.round(price(p)*1.6/1000)*1000;fx.note='Contrato com cláusula de rescisão de '+cash(p.releaseClause)+': outro clube pode pagá-la e levá-lo';return;}
  if(/prémio|bónus|carro|casa|seguro|deve-me/.test(t)){const v=Math.max(1000,Math.round((p.wage??2000)*1.5/100)*100);postFinance(state,owningClub(state.team),'playerDeal',-v,'Pedido de '+p.name);fx.cost=v;fx.note='Pago a '+p.name+' (vê em Finanças)';return;}
  if(/renov|contrato|épocas|estabilidade|acaba/.test(t)){p.contractEnd=Math.max(p.contractEnd??state.year,state.year)+2;if(p.wage)p.wage=Math.round(p.wage*1.08);fx.note='Contrato de '+p.name+' renovado até '+(p.contractEnd+1)+(p.wage?' · '+p.wage.toLocaleString('pt-PT')+' €/mês':'');return;}
  if(p.wage){p.wage=Math.round(p.wage*1.1);fx.note='Salário de '+p.name+' sobe 10% · '+p.wage.toLocaleString('pt-PT')+' €/mês';fx.board=-2;}
}
function ixClauseDay(day){
  if(!windowOpen())return;
  for(const p of ixSquad()){
    if(!p.releaseClause||Math.random()>.02)continue;
    const buyers=clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&(state.finances[owningClub(c.id)]?.balance??0)>=p.releaseClause&&clubBase(c)>=p.rating-6);
    if(!buyers.length||!canRelease(p))continue;
    const b=newsRandom(buyers),fee=p.releaseClause;p.releaseClause=null;
    completeTransfer(p,b.id,fee,3);
    pushNews({kind:'transfer',mine:true,team:b.id,text:'O '+b.name+' pagou a cláusula de rescisão de '+p.name+' ('+cash(fee)+'). O jogador sai do clube.'});
    state.newsCursor=(state.transfers??[]).length;
    break;
  }
}
contractLabel=(prev=>function(p){const t=prev(p);return p?.releaseClause&&playerPageId===p.id?t+' · Cláusula '+cash(p.releaseClause):t;})(contractLabel);
// --- Visão do clube: a Direção sai de «Adeptos e imprensa» e vai para o separador Direção ---
pressPage=function(){
  return officeMediaPanel().replace(/<div class="mr-item [gyr]"><span class="mr-ring"[^>]*><b>\d+<\/b><\/span><div><strong>Direção<\/strong><small>[^<]*<\/small><\/div><\/div>/,'').replace('class="mr-grid"','class="mr-grid mr-two"')
    .replace('O anel fica verde a partir de 60, amarelo entre 40 e 59 e vermelho abaixo de 40. Muda com os resultados, as respostas à imprensa e o cumprimento dos objetivos.','O anel fica verde a partir de 60, amarelo entre 40 e 59 e vermelho abaixo de 40. Muda com os resultados e com as respostas à imprensa e aos adeptos.');
};
boardPage=(prev=>function(){
  const v=boardSatisfaction();
  return '<section class="panel"><h2>Satisfação da direção</h2><div class="mr-grid mr-one">'+moodRing(v,'Direção',toneWord(v)+' · objetivos da época e reuniões')+'</div><p class="tr-how">Verde a partir de 60, amarelo entre 40 e 59, vermelho abaixo de 40.</p></section>'+prev();
})(boardPage);
// --- «Abrir» desce até à notícia que está à espera ---
function ixScrollToNews(){
  tab=tabs[0];playerPageId=null;render();
  const el=[...document.querySelectorAll('.news-day:not(.news-tasks) .news-item')].find(n=>n.querySelector('.news-actions button'));
  if(el){el.scrollIntoView({block:'center',behavior:'smooth'});el.classList.add('ix-flash');setTimeout(()=>el.classList.remove('ix-flash'),2400);}
}
// --- depois de tratar uma tarefa pendente, volta ao Portal ---
let ixTaskFrom=null;
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-act="open-pending"]');if(!t||!state)return;
  const box=t.closest('.news-item');ixTaskFrom=box?box.querySelector('p')?.textContent??null:null;
},true);
renderView=(prev=>function(){
  prev();
  if(!ixTaskFrom||!state||state.match||state.matchSummary||ixOpen!=null)return;
  if(tab===tabs[0]&&!playerPageId){ixTaskFrom=null;return;}
  let still=true;try{still=portalTasks().some(r=>r.text===ixTaskFrom);}catch{}
  if(!still){ixTaskFrom=null;setTimeout(()=>{tab=tabs[0];playerPageId=null;try{prematchOpen=false;}catch{}render();scrollTo(0,0);},350);}
})(renderView);
// fechar uma interação vinda das tarefas também volta ao Portal
document.addEventListener('click',e=>{if(e.target.closest?.('[data-ix-close]')&&state&&!state.match&&!state.matchSummary){setTimeout(()=>{if(ixOpen==null&&tab!==tabs[0]){tab=tabs[0];playerPageId=null;render();}},0);}},true);
// --- «Avançar dia»: vai para o Portal e os dias correm sozinhos até haver algo para fazer ---
let ixRun=null;
function ixWatch(){
  let tasks=0,news=0,ix=0,inj=0;
  try{tasks=portalTasks().length;}catch{}
  try{news=openNews().length;}catch{}
  ix=state.ix?.pending?.length??0;
  inj=(state.dailyNews??[]).filter(n=>n.mine&&['injury','offer','transfer','unrest','contract'].includes(n.kind)).length;
  return {tasks,news,ix,inj,seq:state.newsSeq};
}
function ixShouldStop(before){
  if(!state||state.match||state.matchSummary||titleOpen)return true;
  if(dayButtonLabel()!=='Avançar dia')return true;
  const now=ixWatch();
  return now.tasks>before.tasks||now.news>before.news||now.ix>before.ix||now.inj>before.inj;
}
function ixRunLabel(on){const b=$('advanceDay');if(b){b.classList.toggle('ix-running',on);if(on)b.textContent='A avançar… (parar)';}}
dayAction=(prev=>function(...a){
  if(ixRun){clearTimeout(ixRun.timer);ixRun=null;ixRunLabel(false);render();return;}
  const label=state?dayButtonLabel():'';
  const r=prev(...a);
  if(!state||state.match||state.matchSummary||label!=='Avançar dia')return r;
  tab=tabs[0];playerPageId=null;try{coachPageId=null;}catch{}
  render();scrollTo(0,0);
  const run={before:ixWatch(),n:0};
  if(ixShouldStop(run.before))return r;
  ixRun=run;ixRunLabel(true);
  const step=()=>{
    if(ixRun!==run)return;
    try{prev();}catch(e){console.error(e);ixRun=null;ixRunLabel(false);return;}
    run.n++;
    if(state&&!state.match&&!state.matchSummary){tab=tabs[0];playerPageId=null;render();}
    if(run.n>=45||ixShouldStop(run.before)){ixRun=null;ixRunLabel(false);render();return;}
    ixRunLabel(true);
    run.timer=setTimeout(step,260);
  };
  run.timer=setTimeout(step,260);
  return r;
})(dayAction);
// --- competições clicáveis (como os jogadores) ---
let ixCompRe=null,ixCompMap=null,ixCompKey='';
function ixCompIndex(){
  const own=clubs[state.team]?.country??0,key=own+':'+leagues.length;
  if(ixCompKey===key&&ixCompRe)return;
  const map=new Map();
  leagues.forEach((l,j)=>{if(l&&l.length>4)map.set(l,{league:j});});
  cups.forEach((c,i)=>map.set(c,{euro:i}));
  for(const i of [own,0,1,3].filter((v,k,a)=>a.indexOf(v)===k)){
    let list=[];try{list=countryCups(i).map(x=>x.rule.label);}catch{}
    for(const l of list)if(l&&l.length>4&&!map.has(l))map.set(l,{cup:l,country:i});
  }
  const names=[...map.keys()].sort((a,b)=>b.length-a.length);
  ixCompRe=new RegExp('(?<![\\p{L}\\p{N}])('+names.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\p{L}\\p{N}])','gu');
  ixCompMap=map;ixCompKey=key;
}
function linkCompsIn(root){
  if(!root||!state)return;
  ixCompIndex();
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>!n.nodeValue.trim()||n.parentElement?.closest('button,a,select,option,svg,input,textarea,.cn-menu,.game-header,.tk-overlay,.plink,summary')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const list=[];while(walker.nextNode())list.push(walker.currentNode);
  for(const node of list){
    const text=node.nodeValue;ixCompRe.lastIndex=0;if(!ixCompRe.test(text))continue;ixCompRe.lastIndex=0;
    const frag=document.createDocumentFragment();let last=0;
    for(const m of text.matchAll(ixCompRe)){
      const d=ixCompMap.get(m[1]);if(!d)continue;
      frag.append(text.slice(last,m.index));
      const b=document.createElement('button');b.type='button';b.className='plink clink';b.textContent=m[1];
      if(d.league!=null)b.dataset.navLeague=d.league;else if(d.euro!=null)b.dataset.navEuro=d.euro;else{b.dataset.navCup=d.cup;b.dataset.country=d.country;}
      frag.append(b);last=m.index+m[1].length;
    }
    frag.append(text.slice(last));node.replaceWith(frag);
  }
}
renderView=(prev=>function(){prev();try{if(state&&!titleOpen&&!state.match)linkCompsIn(document.getElementById('app'));}catch(e){console.error(e);}})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.78 ===== */
.pp-en{margin-top:14px}
.mr-grid.mr-two{grid-template-columns:repeat(2,minmax(0,1fr))}
.mr-grid.mr-one{grid-template-columns:minmax(0,420px)}
.clink{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-decoration:underline dotted #ffd56e88;text-underline-offset:3px}
.clink:hover{color:#ffd56e}
.ix-flash{outline:2px solid #ffd56e;outline-offset:2px;transition:outline-color .4s}
#advanceDay.ix-running{background:#ffd56e!important;color:#1a1206!important}
/* fichas de jogo do resumo: as duas iguais e sem barra de deslocamento */
.side-sheets .sheet,.side-sheets .sheet>*{overflow:visible!important}
.side-sheets .sheet-table{white-space:normal;table-layout:auto;width:100%}
.side-sheets .sheet-table td,.side-sheets .sheet-table th{padding-left:6px;padding-right:6px}
.side-sheets .sh-energy{min-width:0!important}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
