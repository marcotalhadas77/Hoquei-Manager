"""V3.92 · Ideias do CM4 (segunda leitura):
1) Orçamento de transferências e orçamento salarial por época, com % das vendas que a direção deixa reinvestir;
   anúncio no início da época, corte se gastaste demais, pedido novo à direção «Mais verba para salários».
2) Jogadores recusam clubes financeiramente instáveis.
3) Relatórios de olheiro (demoram 3 dias) com recomendação, potencial estimado, personalidade e o que o jogador vai pedir.
4) Jogadores que querem sair pedem para ir para a lista; recusar tem consequências."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# pedidos à direção: orçamento soma à verba de transferências; novo pedido de salários
once("fx.money=Math.round(ixClamp(bal*.06,10000,120000)/1000)*1000;fx.note='Pedido aprovado';}",
     "fx.money=Math.round(ixClamp(bal*.06,10000,120000)/1000)*1000;fx.note='Pedido aprovado: a verba entra no orçamento de transferências';try{trBudgetGet().transfer+=fx.money;}catch{}}\n      if(req==='salarios'){const b=trBudgetGet(),add=Math.round(b.wage*.12/100)*100;b.wage+=add;fx.board=1;fx.note='Orçamento salarial aumentado em '+add.toLocaleString('pt-PT')+' €/mês';}", "salreq")

JS = r"""
// ===== V3.92 · Orçamentos, clube instável, olheiros, pedidos para a lista =====
IX_REQ.salarios='Mais verba para salários';
function trWageTotal(){return squad().filter(p=>!p.retired).reduce((s,p)=>s+(p.wage??0),0);}
function trBudgetGet(){
  let b=state.trBudget;
  if(b&&b.year===state.year)return b;
  const prev=b&&b.year===state.year-1?b:null;
  const over=prev?Math.max(0,prev.spent-(prev.transfer+prev.earned)):0;
  let sat=60;try{sat=boardSatisfaction();}catch{}
  const pct=Math.max(20,Math.min(70,Math.round((30+(sat-50)*.4)/5)*5));
  const bal=Math.max(0,trBal(state.team));
  b={year:state.year,transfer:trRound(Math.max(0,bal*.3-over)),spent:0,earned:0,wage:Math.round(trWageTotal()*1.08/100)*100,pct,cut:over};
  state.trBudget=b;
  if(state.coachProfileDone)pushNews({kind:'board',mine:true,team:state.team,text:'A direção anunciou o orçamento da época: '+cash(b.transfer)+' para transferências, '+b.wage.toLocaleString('pt-PT')+' €/mês para salários e '+pct+'% do dinheiro das vendas para novos reforços.'+(over?' O orçamento foi cortado em '+cash(trRound(over))+' por causa dos gastos excessivos da época passada.':'')});
  return b;
}
function trBudgetLeft(){const b=trBudgetGet();return b.transfer+b.earned-b.spent;}
// gastos e receitas contam para o orçamento
trExecute=(prev=>function(x){
  const ok=prev(x);
  if(ok&&owningClub(x.buyer)===owningClub(state.team)){const b=trBudgetGet();b.spent+=(x.fee||0)+(x.sign||0)+(x.comp||0);}
  return ok;
})(trExecute);
completeTransfer=(prev=>function(p,buyer,fee,years){
  const seller=p.team;prev(p,buyer,fee,years);
  if(fee>0&&seller!==freeAgent&&owningClub(seller)===owningClub(state.team)&&owningClub(buyer)!==owningClub(state.team)){
    try{const b=trBudgetGet(),add=trRound(fee*b.pct/100);b.earned+=add;}catch{}
  }
})(completeTransfer);
function trBudgetBox(){
  try{const b=trBudgetGet(),left=trBudgetLeft(),wt=trWageTotal();
    return '<div class="mk-budget"><div><small>Transferências</small><b class="'+(left<0?'r':'')+'">'+cash(left)+'</b><span>disponíveis de '+cash(b.transfer)+(b.earned?' + '+cash(b.earned)+' das vendas':'')+'</span></div>'+
      '<div><small>Salários</small><b class="'+(wt>b.wage?'r':'')+'">'+wt.toLocaleString('pt-PT')+' €</b><span>por mês · limite '+b.wage.toLocaleString('pt-PT')+' €</span></div>'+
      '<div><small>Vendas reinvestidas</small><b>'+b.pct+'%</b><span>do valor de cada venda volta ao orçamento</span></div></div>';
  }catch(e){console.error(e);return '';}
}
market=(prev=>function(){return trBudgetBox()+prev();})(market);
moodDay=(prev=>function(day){prev(day);try{if(state.coachProfileDone)trBudgetGet();trScoutDay(day);trListRequestDay(day);}catch(e){console.error(e);}})(moodDay);
// limites na negociação (window: corre antes dos outros ouvintes)
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-tn="send-club"],[data-tn="accept-counter"],[data-tn="send-terms"]');if(!b||!state||!tnOpen)return;
  const n=tnOpen,p=state.players[n.pid];
  if(b.dataset.tn==='send-club'||b.dataset.tn==='accept-counter'){
    const fee=b.dataset.tn==='accept-counter'?n.counter:Math.max(0,Math.round(Number($('tnFee')?.value)||0));
    const left=trBudgetLeft();
    if(fee>left){e.preventDefault();e.stopImmediatePropagation();n.msg='Esta proposta ultrapassa o orçamento de transferências (restam '+cash(Math.max(0,left))+'). Vende alguém ou pede mais verba à direção.';n.msgKind='bad';render();}
  }else{
    const w=Math.max(0,Math.round(Number($('tnWage')?.value)||0)),b2=trBudgetGet(),after=trWageTotal()+w-(p.team===state.team?p.wage??0:0);
    const sign=Math.max(0,Math.round(Number($('tnSign')?.value)||0));
    if(after>b2.wage){e.preventDefault();e.stopImmediatePropagation();n.msg='Com este salário a massa salarial passa para '+after.toLocaleString('pt-PT')+' €/mês, acima do limite da direção ('+b2.wage.toLocaleString('pt-PT')+' €). Oferece menos ou pede mais verba para salários.';n.msgKind='bad';render();}
    else if(sign>trBudgetLeft()&&!n.pre&&sign>0){e.preventDefault();e.stopImmediatePropagation();n.msg='O prémio de assinatura ultrapassa o orçamento de transferências que resta.';n.msgKind='bad';render();}
  }
},true);
// 2) clube financeiramente instável
trSetupTerms=(prev=>function(n){
  prev(n);
  const p=state.players[n.pid];
  if(!n.block&&p.rating>=55&&trBal(state.team)<trWageTotal()*2){
    n.block={reason:'não quer ir para um clube financeiramente instável',breakAt:1.5};
    n.hint+=' Atenção: o jogador não quer ir para um clube financeiramente instável.';
  }
})(trSetupTerms);
// 3) relatórios de olheiro
function trScoutQuality(){return Math.max(.25,Math.min(.95,(trRep(state.team)-50)/42));}
function trScoutRequest(p){
  const q=state.scoutQueue??=[];
  if(q.some(x=>x.pid===p.id))return message('O olheiro já está a observar '+p.name+'.');
  if(q.length>=3)return message('O olheiro já tem 3 jogadores para observar. Espera pelos relatórios.');
  q.push({pid:p.id,due:state.today+3*DAY});
  commit('O olheiro vai observar '+p.name+'. O relatório chega em 3 dias.');
}
function trScoutDay(day){
  const q=state.scoutQueue??[];if(!q.length)return;
  for(const x of [...q]){if(day<x.due)continue;
    const p=state.players[x.pid];state.scoutQueue=state.scoutQueue.filter(y=>y!==x);if(!p)continue;
    const qual=trScoutQuality(),noise=(trHash(p.id,state.year%89+31)-.5)*2;
    p.scoutRep={day,year:state.year,est:Math.round((p.potential??p.rating)+noise*(1-qual)*18),cur:Math.round(p.rating+noise*(1-qual)*6),q:qual};
    pushNews({kind:'club',mine:true,team:state.team,pid:p.id,text:'Relatório do olheiro sobre '+p.name+' ('+(p.team===freeAgent?'sem clube':club(p.team))+'): '+trScoutRec(p)[1]+'. Vê o perfil do jogador.'});
  }
}
function trScoutRec(p){
  const r=p.scoutRep;if(!r)return null;
  const role=trExpectedRole({...p,rating:r.cur},state.team);
  if(role==='chave'||role==='titular')return ['A','Recomendado: reforço imediato para o cinco inicial'];
  if((p.age??30)<=22&&r.est-r.cur>=10)return ['B','Boa aposta para o futuro'];
  if(role==='rotacao')return ['C','Opção para a rotação'];
  return ['D','Não melhora o plantel'];
}
function trScoutPanel(p){
  if(p.team===state.team||!isTransferable(p))return '';
  const r=p.scoutRep,q=state.scoutQueue?.some(x=>x.pid===p.id);
  if(!r)return '<section class="fx-month sc-rep"><header><span>Relatório do olheiro</span><small>Observação de 3 dias</small></header><div class="sc-body"><p class="muted">Ainda não há relatório sobre '+esc(p.name)+'.</p>'+
    (q?'<p class="muted">O olheiro está a observá-lo. O relatório chega em breve.</p>':'<button data-scout="'+p.id+'">Pedir relatório ao olheiro</button>')+'</div></section>';
  const [letter,txt]=trScoutRec(p);
  const pot=r.est>=85?'tem um potencial enorme':r.est>=75?'tem muito bom potencial':r.est>=65?'tem um potencial interessante':r.est>=55?'tem algum potencial':'tem pouco potencial';
  const disc=attrOf(p,'Disciplina',10),lead=attrOf(p,'Liderança',10);
  const pers=[disc>=15?'muito profissional':disc<=6?'com fama de indisciplinado':'profissional',lead>=15?'líder natural':null].filter(Boolean).join(', ');
  let terms='';try{const t={pid:p.id};trSetupTerms(t);terms='Deve pedir à volta de '+(Math.round(t.demand/50)*50).toLocaleString('pt-PT')+' €/mês'+(t.block?', mas '+t.block.reason:'')+'.';}catch{}
  const qual=r.q>=.75?'Olheiro experiente: avaliação fiável.':r.q>=.5?'Avaliação razoável, pode haver erros.':'Olheiro pouco experiente: trata a avaliação com cuidado.';
  return '<section class="fx-month sc-rep"><header><span>Relatório do olheiro</span><small>'+shortDate(r.day)+' · '+esc(qual)+'</small></header><div class="sc-body">'+
    '<div class="sc-rec"><b class="sc-l sc-'+letter+'">'+letter+'</b><div><strong>'+esc(txt)+'</strong><span>'+esc(p.name)+' '+pot+'. Jogador '+esc(pers)+'.</span></div></div>'+
    '<p>'+esc(terms)+'</p><div class="tk-actions"><button data-scout="'+p.id+'">Pedir novo relatório</button></div></div></section>';
}
playerPage=(prev=>function(p){
  let html=prev(p);
  if(p&&playerPageTab==='overview'&&p.team!==state.team&&owningClub(p.team)!==owningClub(state.team)){const s=trScoutPanel(p);if(s)html=html.replace(/<\/div>\s*$/,s+'</div>');}
  return html;
})(playerPage);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-scout]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const p=state.players[Number(b.dataset.scout)];if(p){p.scoutRep=undefined;trScoutRequest(p);}
},true);
// coluna do olheiro na lista dos outros clubes
marketListed=(prev=>function(){
  let html=prev();
  return html.replace(/(<button data-act="buy" data-id="(\d+)")/g,(m,a,id)=>{const r=trScoutRec(state.players[Number(id)]);return (r?'<b class="sc-l sc-'+r[0]+' sc-mini" title="'+esc(r[1])+'">'+r[0]+'</b> ':'')+a;});
})(marketListed);
// 4) pedidos para ir para a lista e recusa
newsActions.refuselist='Recusar';
function trListRequestDay(day){
  for(const p of ixSquad()){
    const m=mood(p);
    if(!m.wantsOut||trStatus(p)==='lista'||p.preAgreed!=null||(p.listReqDay&&day-p.listReqDay<30*DAY)||Math.random()>.03)continue;
    p.listReqDay=day;
    pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,actions:['list','refuselist'],text:p.name+' pediu formalmente para ser posto na lista de transferências.'});
    break;
  }
}
newsAnswer=(prev=>function(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(n&&p&&!n.answered&&n.actions?.includes(key)&&key==='refuselist'){
    if(p.team!==state.team){n.answered='Já não está no clube.';return commit();}
    const m=mood(p);moodShift(p,{unrest:12,confidence:-3});m.rel=Math.max(-10,(m.rel??0)-2);
    let out='Recusaste pôr '+p.name+' na lista. Ficou mais inquieto e menos confiante em ti.';
    if(Math.random()<.35){changeFanMood(-2);out+=' E foi aos jornais queixar-se de que o clube não o deixa sair.';}
    n.answered=out;return commit();
  }
  return prev(id,key);
})(newsAnswer);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.92 ===== */
.mk-budget{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 12px}
.mk-budget>div{display:flex;flex-direction:column;gap:2px;padding:10px 14px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff12}
.mk-budget small{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.68rem;font-weight:800}
.mk-budget b{font-size:1.2rem}.mk-budget b.r{color:#ff8f8f}
.mk-budget span{color:var(--muted);font-size:.78rem}
.sc-body{padding:12px 16px}
.sc-rec{display:flex;align-items:center;gap:14px;margin-bottom:8px}
.sc-rec div{display:flex;flex-direction:column;gap:2px}
.sc-rec span{color:var(--muted)}
.sc-l{display:inline-grid;place-items:center;width:40px;height:40px;border-radius:10px;font-size:1.3rem;font-weight:900;background:#ffffff10}
.sc-l.sc-mini{width:24px;height:24px;font-size:.8rem;border-radius:6px}
.sc-A{color:#1a1206;background:#7be0a0}.sc-B{color:#1a1206;background:#ffd56e}.sc-C{color:#fff;background:#5b6b8a}.sc-D{color:#fff;background:#8a4b4b}
@media(max-width:900px){.mk-budget{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
