"""V4.29 · Extras das transferências (modelo CM4):
1. «Clubes interessados» no perfil dos teus jogadores (separador Contrato): quem anda atrás dele e porquê
   (propostas abertas, rumores e clubes que precisam da posição);
2. cláusula de recompra: ao vender um jogador até 23 anos podes incluí-la (o clube paga 10% menos);
   fica no perfil dele e podes recomprá-lo pelo valor fixado até ao fim da época seguinte;
3. pagamentos por objetivos: nas tuas compras podes juntar um extra (10/20/30% do valor) pago depois de 20 jogos
   oficiais pelo teu clube; a IA também faz propostas com parte do valor «depois de 20 jogos»;
4. a IA sem verba para pagar de uma vez paga em 3 ou 6 prestações mensais; se nem isso, pede o jogador
   emprestado (jovens até 24 anos)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# 3 · campo «Extra por objetivos» na proposta ao clube (compras)
once("'<label>% da próxima venda'+sel('tnSell',[[0,'Nenhuma'],[10,'10%'],[20,'20%'],[30,'30%']],o.sellOn)+'</label>'+",
     "'<label>% da próxima venda'+sel('tnSell',[[0,'Nenhuma'],[10,'10%'],[20,'20%'],[30,'30%']],o.sellOn)+'</label>'+\n      '<label>Extra por objetivos'+sel('tnAdd',[[0,'Nenhum'],[10,'+10% após 20 jogos'],[20,'+20% após 20 jogos'],[30,'+30% após 20 jogos']],o.addon??0)+'</label>'+",
     "tn-add")
once("o.sellOn=Number($('tnSell').value)||0;", "o.sellOn=Number($('tnSell').value)||0;o.addon=Number($('tnAdd')?.value)||0;if(o.addon)(state.addonPending??={})[n.pid]={pct:o.addon,seller:state.players[n.pid]?.team};else if(state.addonPending)delete state.addonPending[n.pid];", "tn-add-read")
# 4 · IA sem verba: prestações ou empréstimo
once("const best=pickBest(list);if(!best)continue;", "const best=pickBest(list);if(!best){if(aiFallbackOffer(p,fee))return;continue;}", "fallback")

JS = r"""
// ===== V4.29 · Extras das transferências =====
let ofNoteNext=null;
pushNews=(prev=>function(item){if(ofNoteNext&&item?.ofLink){item={...item,text:item.text.replace(/\.?\s*$/,'.')+' '+ofNoteNext};}return prev(item);})(pushNews);
// --- 3 · extras por objetivos (registo e pagamento) ---
function addOnList(){return state.addOns??=[];}
function addOnRegister(p,from,to,amount,games){if(!(amount>0))return;addOnList().push({pid:p.id,from:owningClub(from),to:owningClub(to),team:p.team,amount:trRound(amount),games,count:0,seen:p.gamesPlayed??0,name:p.name});}
function addOnDay(){
  for(const a of addOnList()){
    if(a.done)continue;const p=state.players[a.pid];
    if(!p||p.retired||p.team!==a.team){a.done='cancel';continue;}
    const g=p.gamesPlayed??0;if(g<a.seen)a.seen=0;a.count+=g-a.seen;a.seen=g;
    if(a.count>=a.games){a.done='paid';
      postFinance(state,a.from,'buy',-a.amount,'Extra por objetivos · '+a.name);postFinance(state,a.to,'sell',a.amount,'Extra por objetivos · '+a.name);
      const me=owningClub(state.team);
      if(a.to===me)pushNews({kind:'transfer',mine:true,team:a.from,pid:p.id,text:p.name+' fez '+a.games+' jogos pelo '+club(a.from)+': recebeste '+cash(a.amount)+' do extra por objetivos.'});
      else if(a.from===me)pushNews({kind:'transfer',mine:true,team:a.to,pid:p.id,text:p.name+' chegou aos '+a.games+' jogos: pagaste '+cash(a.amount)+' ao '+club(a.to)+' (extra por objetivos).'});
    }
  }
  state.addOns=addOnList().filter(a=>!a.done).slice(-80);
}
moodDay=(prev=>function(day){prev(day);try{addOnDay();}catch(e){console.error(e);}})(moodDay);
trOfferValue=(prev=>function(o,p){return prev(o,p)+(o.addon?o.fee*o.addon/100*.6:0);})(trOfferValue);
trExecute=(prev=>function(x){
  const pend=state.addonPending?.[x.pid],p=state.players[x.pid],seller=p?.team;
  const r=prev(x);
  try{if(r&&x.pay&&x.pay!=='now'&&x.fee>0){const up=x.pay==='p6'?trRound(x.fee/6):x.pay==='p3'?trRound(x.fee/3):x.fee;if(up!==x.fee)fixDealFee(p,up,x.fee);}}catch{}
  try{if(r&&pend&&owningClub(x.buyer)===owningClub(state.team)&&pend.seller===seller&&x.fee>0){addOnRegister(p,x.buyer,seller,x.fee*pend.pct/100,20);}if(state.addonPending)delete state.addonPending[x.pid];}catch(e){console.error(e);}
  return r;
})(trExecute);
// propostas da IA: às vezes parte do valor fica para depois de 20 jogos
trOfferNews=(prev=>function(p,suitor,fee){
  let addon=0;
  if(p?.team===state.team&&!ofForceNow&&fee>=8000&&Math.random()<.25){addon=trRound(fee*.25);fee=trRound(fee*.85);ofNoteNext=(ofNoteNext?ofNoteNext+' ':'')+'Mais '+cash(addon)+' depois de 20 jogos pelo novo clube.';}
  const n0=ofIn().length;
  try{prev(p,suitor,fee);}finally{if(addon)ofNoteNext=null;}
  const o=ofIn()[ofIn().length-1];if(addon&&ofIn().length>n0&&o?.pid===p.id){o.addon={amount:addon,games:20};o.log[0]=(o.log[0]??'')+' · + '+cash(addon)+' após 20 jogos';}
})(trOfferNews);
let ofForceNow=false;
// --- 4 · IA sem verba ---
function aiFallbackOffer(p,fee){
  try{
    if(!windowOpen())return false;
    const cand=interestedClubs(p,0);
    for(const x of cand.slice(0,6)){
      const cap=trBal(x.c.id)*.4;
      if(cap>=fee/3||cap>=fee/6){
        const pay=cap>=fee/3?'p3':'p6';
        const n0=ofIn().length;ofWhyNext=x.w.why;ofNoteNext='Sem verba para pagar de uma vez: propõem '+TR_PAY[pay].toLowerCase()+'.';ofForceNow=true;
        try{trOfferNews(p,x.c.id,fee);}finally{ofWhyNext=null;ofNoteNext=null;ofForceNow=false;}
        const o=ofIn()[ofIn().length-1];if(ofIn().length>n0&&o?.pid===p.id){o.pay=pay;o.why=x.w.why;if(o.log?.[0])o.log[0]+=' · '+TR_PAY[pay].toLowerCase();return true;}
        return false;
      }
    }
    // nem em prestações: pedem emprestado (jovens)
    if((p.age??30)<=24&&typeof lnEligible==='function'&&lnEligible(p)&&trStatus(p)!=='intrans'&&!lnOffers().some(o=>o.pid===p.id&&o.status==='open')&&cand.length){
      const x=cand[0],starter=x.w.need.kind==='falta'||p.rating>=x.w.need.bar,share=starter?100:75;
      state.lnSeq=(state.lnSeq??0)+1;
      lnOffers().push({id:state.lnSeq,pid:p.id,borrower:x.c.id,share,starter,day:state.today,expires:state.today+7*DAY,status:'open'});
      pushNews({kind:'offer',mine:true,team:x.c.id,pid:p.id,lnLink:true,text:'Pedido de empréstimo: o '+club(x.c.id)+' quer '+p.name+' até ao fim da época, paga '+share+'% do salário e '+(starter?'promete minutos de titular':'quer-o para rodar')+'. Não tinham verba para o comprar. '+x.w.why});
      return true;
    }
  }catch(e){console.error(e);}
  return false;
}
// aceitar uma proposta em prestações ou com extra · cláusula de recompra
ofAccept=(prev=>function(o){
  const p=state.players[o.pid],full=o.fee,upfront=o.pay==='p6'?trRound(full/6):o.pay==='p3'?trRound(full/3):full;
  const bb=document.getElementById('ofBB'+o.id)?.checked&&p&&(p.age??30)<=23;
  const fee=bb?trRound(upfront*.9):upfront;
  o.fee=fee;let r;
  try{r=prev(o);}finally{o.fee=full;}
  if(o.status==='accepted'&&p){
    const totalPaid=bb?trRound(full*.9):full;
    if(o.pay&&o.pay!=='now'){const left=o.pay==='p6'?5:2,amt=bb?trRound(upfront*.9):upfront;(state.installments??=[]).push({from:owningClub(o.suitor),to:owningClub(state.team),left,amount:amt,name:p.name});}
    if(o.addon)addOnRegister(p,o.suitor,state.team,o.addon.amount,o.addon.games);
    if(totalPaid!==fee){fixDealFee(p,fee,totalPaid);r=String(r??'').split(cash(fee)).join(cash(totalPaid));}
    if(bb){p.buyBack={club:owningClub(state.team),price:trRound(full*1.75),until:state.year+1,team:owningClub(p.team)};o.log.push('Com cláusula de recompra: '+cash(p.buyBack.price));}
    o.fee=totalPaid;
    r=(r??'')+(o.pay&&o.pay!=='now'?' Recebes '+TR_PAY[o.pay].toLowerCase()+'.':'')+(o.addon?' Mais '+cash(o.addon.amount)+' se ele fizer 20 jogos.':'')+(bb?' Cláusula de recompra: podes recomprá-lo por '+cash(p.buyBack.price)+' até 30/06/'+(state.year+2)+'.':'');
  }
  return r;
})(ofAccept);
// cartões das propostas: prestações, extra e cláusula de recompra
marketOffers=(prev=>function(){
  return prev().replace(/<div class="of-act"><button class="primary" data-of="accept" data-id="(\d+)">/g,(m,id)=>{
    const o=ofIn().find(x=>x.id===Number(id)),p=o&&state.players[o.pid];if(!o||!p)return m;
    const bits=[];if(o.pay&&o.pay!=='now')bits.push('Pagamento: '+TR_PAY[o.pay].toLowerCase());if(o.addon)bits.push('Mais '+cash(o.addon.amount)+' depois de '+o.addon.games+' jogos pelo novo clube');
    const info=bits.length?'<p class="of-extra">'+bits.map(esc).join(' · ')+'</p>':'';
    const bb=(p.age??30)<=23?'<label class="of-bb"><input type="checkbox" id="ofBB'+o.id+'"> Incluir cláusula de recompra ('+cash(trRound(o.fee*1.75))+' até ao fim da próxima época · o clube paga 10% menos)</label>':'';
    return info+bb+m;
  });
})(marketOffers);
// --- 2 · recompra no perfil do jogador ---
function bbActive(p){const b=p?.buyBack;return Boolean(b&&b.club===owningClub(state.team)&&owningClub(p.team)===b.team&&state.year<=b.until&&!p.retired);}
// o registo e a notícia da transferência mostram o valor total (não só a 1.ª prestação)
function fixDealFee(p,shown,total){
  try{const t=[...(state.transfers??[])].reverse().find(x=>x.player===p.id);if(t&&t.fee===shown)t.fee=total;
    const n=[...(state.dailyNews??[])].reverse().find(x=>typeof x.text==='string'&&x.text.startsWith('Oficial: '+p.name));if(n)n.text=n.text.split(cash(shown)).join(cash(total));}catch{}
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-bb-buy]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const p=state.players[Number(t.dataset.bbBuy)];if(!bbActive(p))return;
  if(!windowOpen())return message('O mercado está fechado: a recompra só pode ser feita numa janela de transferências.');
  const price=p.buyBack.price;
  let left=Infinity;try{left=trBudgetLeft();}catch{}
  if(price>left||price>trBal(state.team))return message('Não tens verba para a recompra ('+cash(price)+').');
  const seller=p.team;completeTransfer(p,state.team,price,2);p.buyBack=null;
  pushNews({kind:'transfer',mine:true,team:seller,pid:p.id,text:'Oficial: '+p.name+' regressa ao '+club(state.team)+'. Ativaste a cláusula de recompra e pagaste '+cash(price)+' ao '+club(seller)+'.'});
  commit(p.name+' voltou ao clube (cláusula de recompra).');
},true);
// --- 1 · clubes interessados (perfil › Contrato) ---
function interestBox(p){
  const rows=[],seen=new Set();
  for(const o of ofIn().filter(o=>o.pid===p.id&&(o.status==='open'||o.status==='final'))){seen.add(o.suitor);rows.push([o.suitor,'Fez uma proposta: '+cash(o.fee),o.why??'']);}
  for(const it of (state.interest??[]).filter(i=>i.pid===p.id&&!['closed','offer'].includes(i.stage))){if(seen.has(it.suitor))continue;seen.add(it.suitor);rows.push([it.suitor,'Rumor: pediu informações','']);}
  let list=[];try{list=interestedClubs(p,price(p));}catch{}
  for(const x of list){if(rows.length>=6)break;if(seen.has(x.c.id))continue;seen.add(x.c.id);rows.push([x.c.id,'Está a observá-lo',x.w.why]);}
  const body=rows.length?'<div class="ci-list">'+rows.map(([id,st,why])=>'<div class="ci-row">'+crestBadge(id,26)+'<div><b>'+esc(club(id))+'</b><small>'+esc(leagues[clubs[id]?.group]??'')+'</small></div><span class="ci-st">'+esc(st)+'</span>'+(why?'<p>'+esc(why)+'</p>':'')+'</div>').join('')+'</div>':
    '<p class="fx-empty">Nenhum clube anda atrás dele de momento.</p>';
  return '<section class="fx-month ci-box"><header><span>Clubes interessados</span><small>Quem precisa da posição dele e o pode pagar</small></header>'+body+'</section>';
}
ppContractPage=(prev=>function(p){
  let h=prev(p);
  try{
    if(bbActive(p))h='<section class="fx-month bb-box"><header><span>Cláusula de recompra</span><small>Até 30/06/'+(p.buyBack.until+1)+'</small></header><div class="rn-row"><p>Podes recomprar '+esc(p.name)+' ao '+esc(club(p.team))+' por '+cash(p.buyBack.price)+'. O clube não pode recusar.</p><button class="primary" data-bb-buy="'+p.id+'">Ativar recompra</button></div></section>'+h;
    if(p.team===state.team&&isTransferable(p))h+=interestBox(p);
  }catch(e){console.error(e);}
  return h;
})(ppContractPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.29 ===== */
.of-extra{margin:8px 0 0;font-size:.82rem;color:#ffd56e}
.of-bb{display:flex;align-items:center;gap:8px;margin:8px 0 0;font-size:.82rem;color:#c3c9d6}
.ci-list{display:flex;flex-direction:column;gap:6px}
.ci-row{display:grid;grid-template-columns:auto 1fr auto;column-gap:10px;align-items:center;padding:8px 10px;border-radius:10px;background:#ffffff08;border:1px solid #ffffff12}
.ci-row div{display:flex;flex-direction:column}.ci-row small{color:#aab3c5;font-size:.75rem}
.ci-st{font-size:.78rem;font-weight:700;color:#ffd56e;white-space:nowrap}
.ci-row p{grid-column:2/4;margin:4px 0 0;font-size:.8rem;color:#c3c9d6}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
