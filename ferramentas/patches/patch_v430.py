"""V4.30 · Mais transferências (modelo CM4):
2. O teu interesse mexe com o jogador: quando fazes uma proposta, a imprensa fala disso e o jogador pode ficar
   a pensar no futuro (mais ainda se o teu clube for maior). Se o clube dele recusar, pode pedir para sair:
   o clube põe-no na lista e baixa o preço; ele também pede um pouco menos para vir.
3. Empréstimo com opção de compra e cláusula de regresso:
   - ao pedir um jogador emprestado podes incluir uma opção de compra (valor fixo) e exercê-la no perfil dele;
   - ao emprestar, podes dar opção de compra ao outro clube (no fim da época compra-o se ele jogou bem e houver
     dinheiro) e incluir uma cláusula de regresso (chamá-lo de volta numa janela de mercado);
   - alguns pedidos de empréstimo da IA trazem opção de compra.
4. Direito de preferência: ao vender um jogador até 23 anos podes ficar com o direito de igualar qualquer venda
   futura dele (o clube paga 5% menos). Quando outro clube o quiser comprar, recebes uma mensagem com 5 dias
   para igualar."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# 3 · campos na janela de empréstimo (pedir / emprestar)
once("'<div class=\"tn-grid\"><label>Salário que pagas'+sel('lnShare',[[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??(n.share??50))+'</label></div>'+",
     "'<div class=\"tn-grid\"><label>Salário que pagas'+sel('lnShare',[[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??(n.share??50))+'</label>'+\n      '<label>Opção de compra'+sel('lnOpt',[[0,'Sem opção de compra'],[1,'Com opção de compra · '+cash(lnOptPrice(p))]],a.opt??0)+'</label></div>'+",
     "ln-ask-opt")
once("'<label>Salário pago por eles'+sel('lnShare',[[0,'0%'],[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??50)+'</label></div>'+",
     "'<label>Salário pago por eles'+sel('lnShare',[[0,'0%'],[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??50)+'</label>'+\n      '<label>Opção de compra para eles'+sel('lnOpt',[[0,'Sem opção de compra'],[1,'Com opção de compra · '+cash(lnOptPrice(p))]],a.opt??0)+'</label>'+\n      '<label class=\"tn-chk\"><input id=\"lnRecall\" type=\"checkbox\"'+(a.recall?' checked':'')+'> Cláusula de regresso (podes chamá-lo de volta numa janela de mercado)</label></div>'+",
     "ln-lend-opt")
# a janela de empréstimo pára o clique antes de outros avisos: chama o registo das cláusulas logo no início
once("const b=e.target.closest?.('[data-ln-m]');if(!b||!lnAsk)return;", "const b=e.target.closest?.('[data-ln-m]');if(!b||!lnAsk)return;lnOptHook(e);", "ln-hook")
JS = r"""
// ===== V4.30 · Mais transferências =====
function lnOptPrice(p){return trRound(Math.max(price(p)*1.1,2000));}
// ---------- 2 · o teu interesse mexe com o jogador ----------
function unsettledBy(p){const u=p?.unsettled;return u&&u.by===owningClub(state.team)&&state.today<=u.until?u:null;}
trClubRespond=(prev=>function(n){
  const p=state.players[n.pid],seller=p?.team,first=!n.leak;
  const r=prev(n);
  try{
    if(p&&seller!==freeAgent&&clubs[seller]&&owningClub(seller)!==owningClub(state.team)){
      if(first){
        n.leak=true;
        const diff=trRep(state.team)-trRep(seller),ch=diff>=3?.7:diff>=-3?.4:.15;
        const unset=Math.random()<ch;
        if(unset)p.unsettled={by:owningClub(state.team),until:state.today+60*DAY,asked:false};
        let outlet='Imprensa';try{outlet=newsRandom(outletsFor(seller));}catch{}
        pushNews({kind:'rumour',mine:true,team:seller,pid:p.id,text:outlet+': o '+club(state.team)+' fez uma proposta por '+p.name+' ('+club(seller)+'). '+(unset?'O jogador estará a pensar no futuro.':'O jogador diz estar focado no '+club(seller)+'.')});
      }
      const u=unsettledBy(p);
      if(u&&!u.asked&&r.kind==='no'&&Math.random()<.5){
        u.asked=true;u.until=state.today+90*DAY;
        pushNews({kind:'rumour',mine:true,team:seller,pid:p.id,text:p.name+' pediu para sair do '+club(seller)+' depois de o clube recusar a proposta do '+club(state.team)+'. Deve ficar mais fácil (e mais barato) contratá-lo.'});
      }
    }
  }catch(e){console.error(e);}
  return r;
})(trClubRespond);
trAiListing=(prev=>function(p,sameIn){const u=unsettledBy(p);if(u?.asked&&p&&!p.retired&&p.team!==state.team&&p.preAgreed==null&&p.lastMove!==state.year)return {kind:'lista',why:'Pediu para sair'};return prev(p,sameIn);})(trAiListing);
trSellerAsk=(prev=>function(p){const a=prev(p),u=unsettledBy(p);return u?trRound(a*(u.asked?.92:.95)):a;})(trSellerAsk);
trSetupTerms=(prev=>function(n){prev(n);try{const p=state.players[n.pid];if(unsettledBy(p)){n.demand=Math.round(n.demand*.95/50)*50;if(n.block&&n.block.breakAt<9)n.block=null;n.hint=(n.hint??'')+' '+p.name+' quer muito vir: está inquieto no clube atual.';}}catch{}})(trSetupTerms);
// ---------- 3 · opção de compra e cláusula de regresso nos empréstimos ----------
function curLoan(pid){return (state.loans??[]).find(l=>l.player===pid&&l.minutes===null);}
function lnOptHook(e){
  const b=e.target.closest?.('[data-ln-m="ask"],[data-ln-m="lend"]');if(!b||!state||!lnAsk)return;
  const p=state.players[lnAsk.pid];if(!p)return;
  const opt=Number(document.getElementById('lnOpt')?.value)||0,recall=Boolean(document.getElementById('lnRecall')?.checked);
  lnAsk.opt=opt;lnAsk.recall=recall;
  const before=(state.loans??[]).length;
  setTimeout(()=>{
    const l=(state.loans??[]).at(-1);if(!l||(state.loans??[]).length===before||l.player!==p.id)return;
    if(b.dataset.lnM==='ask'&&opt){
      // o clube dono às vezes recusa dar opção de compra por um jovem com muito potencial
      if((p.age??30)<=21&&(p.potential??0)>=78&&trHash(p.id,61)<.5){lnAsk.msg=(lnAsk.msg??'')+' O '+club(l.parent)+' não aceitou incluir opção de compra.';render();return;}
      l.option=lnOptPrice(p);l.optionFor=l.borrower;lnAsk.msg=(lnAsk.msg??'')+' Com opção de compra por '+cash(l.option)+' (no perfil dele, separador Contrato).';render();
    }
    if(b.dataset.lnM==='lend'){if(opt){l.option=lnOptPrice(p);l.optionFor=l.borrower;}if(recall)l.recall=true;
      if(opt||recall){lnAsk.msg=(lnAsk.msg??'')+(opt?' O '+club(l.borrower)+' fica com opção de compra por '+cash(l.option)+'.':'')+(recall?' Podes chamá-lo de volta numa janela de mercado.':'');render();}}
  },0);
}
// pedidos de empréstimo da IA: alguns trazem opção de compra
const lnOfferPush=()=>{try{for(const o of lnOffers())if(o.status==='open'&&o.option===undefined){o.option=(state.players[o.pid]&&trHash(o.id*5+o.pid,63)<.35)?lnOptPrice(state.players[o.pid]):0;}}catch{}};
renderView=(prev=>function(){lnOfferPush();prev();})(renderView);
lnRequestsSec=(prev=>function(){
  lnOfferPush();
  return prev().replace(/(<button class="mk-mini primary" data-ln-accept="(\d+)">)/g,(m,btn,id)=>{const o=lnOffers().find(x=>x.id===Number(id));return o?.option?'<small class="ln-opt">Opção de compra: '+cash(o.option)+'</small> '+btn:btn;});
})(lnRequestsSec);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ln-accept]');if(!b||!state)return;
  const o=lnOffers().find(x=>x.id===Number(b.dataset.lnAccept));if(!o||o.status!=='open'||!o.option)return;
  const n0=(state.loans??[]).length;
  setTimeout(()=>{if(o.status==='accepted'){const l=(state.loans??[]).slice(n0).find(x=>x.player===o.pid)??curLoan(o.pid);if(l){l.option=o.option;l.optionFor=l.borrower;}}},0);
},true);
// exercer a opção (tu) · chamar de volta (cláusula de regresso)
function endLoanNow(l){const p=state.players[l.player];l.minutes=Math.max(0,(p.minutes??0)-(l.openingMinutes??0));p.team=l.parent;state.lineup=(state.lineup??[]).filter(i=>i!==p.id);state.bench=(state.bench??[]).filter(i=>i!==p.id);}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-opt-buy],[data-ln-recall]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(!windowOpen())return message('O mercado está fechado: só numa janela de transferências.');
  if(t.dataset.optBuy){
    const p=state.players[Number(t.dataset.optBuy)],l=curLoan(p?.id);if(!l||!l.option||l.borrower!==state.team)return;
    let left=Infinity;try{left=trBudgetLeft();}catch{}
    if(l.option>left||l.option>trBal(state.team))return message('Não tens verba para exercer a opção ('+cash(l.option)+').');
    const parent=l.parent,price=l.option;endLoanNow(l);completeTransfer(p,state.team,price,2);
    pushNews({kind:'transfer',mine:true,team:parent,pid:p.id,text:'Oficial: exerceste a opção de compra. '+p.name+' fica no '+club(state.team)+' por '+cash(price)+' pagos ao '+club(parent)+'.'});
    return commit(p.name+' é agora jogador do clube (opção de compra).');
  }
  const p=state.players[Number(t.dataset.lnRecall)],l=curLoan(p?.id);if(!l||!l.recall||l.parent!==state.team)return;
  const was=l.borrower;endLoanNow(l);
  try{const f=lnFit(p,was);if(f?.starter)moodShift(p,{unrest:6,confidence:-2});}catch{}
  pushNews({kind:'transfer',mine:true,team:was,pid:p.id,text:'Chamaste '+p.name+' de volta do empréstimo ao '+club(was)+' (cláusula de regresso).'});
  commit(p.name+' voltou do empréstimo.');
},true);
ppContractPage=(prev=>function(p){
  let h=prev(p);
  try{const l=curLoan(p.id);
    if(l&&l.option&&l.borrower===state.team&&l.optionFor===state.team)h='<section class="fx-month bb-box"><header><span>Opção de compra</span><small>Até ao fim do empréstimo</small></header><div class="rn-row"><p>Podes comprar '+esc(p.name)+' ao '+esc(club(l.parent))+' por '+cash(l.option)+' (valor fixado no empréstimo).</p><button class="primary" data-opt-buy="'+p.id+'">Exercer opção de compra</button></div></section>'+h;
    if(l&&l.recall&&l.parent===state.team)h='<section class="fx-month bb-box"><header><span>Cláusula de regresso</span><small>Emprestado ao '+esc(club(l.borrower))+'</small></header><div class="rn-row"><p>Podes chamar '+esc(p.name)+' de volta numa janela de mercado.</p><button data-ln-recall="'+p.id+'">Chamar de volta</button></div></section>'+h;
  }catch(e){console.error(e);}
  return h;
})(ppContractPage);
// O meu plantel no mercado: botões nas cláusulas dos empréstimos
lnSquadSecs=(prev=>function(){
  const h=prev();
  const rows=(state.loans??[]).filter(l=>l.minutes===null&&((l.parent===state.team&&(l.recall||l.option))||(l.borrower===state.team&&l.option&&l.optionFor===state.team)));
  if(!rows.length)return h;
  return h+lnSec('Cláusulas dos empréstimos',rows.length+' em vigor',lnTbl(['Jogador','Empréstimo','Cláusula',''],rows.map(l=>{const p=state.players[l.player];
    const mine=l.borrower===state.team;
    return '<tr><td>'+playerLink(p)+'</td><td>'+(mine?'Do '+esc(club(l.parent)):'Ao '+esc(club(l.borrower)))+'</td><td>'+[l.option?(mine?'Podes comprá-lo por ':'Eles podem comprá-lo por ')+cash(l.option):'',l.recall&&!mine?'Podes chamá-lo de volta':''].filter(Boolean).join(' · ')+'</td><td>'+
      (mine&&l.option?'<button class="mk-mini primary" data-opt-buy="'+p.id+'">Exercer opção</button>':'')+(l.recall&&!mine?'<button class="mk-mini" data-ln-recall="'+p.id+'">Chamar de volta</button>':'')+'</td></tr>';}).join('')));
})(lnSquadSecs);
// fim da época: a IA decide se exerce a opção de compra
returnLoans=(prev=>function(){
  try{for(const l of state.loans??[]){
    if(l.minutes!==null||!l.option||l.optionFor!==l.borrower||owningClub(l.borrower)===owningClub(state.team))continue;
    const p=state.players[l.player];if(!p||p.retired)continue;
    const mins=Math.max(0,(p.minutes??0)-(l.openingMinutes??0));
    if(mins>=300&&trBal(l.borrower)>=l.option){
      l.minutes=mins;p.team=l.parent;completeTransfer(p,l.borrower,l.option,2);l.bought=true;
      if(owningClub(l.parent)===owningClub(state.team))pushNews({kind:'transfer',mine:true,team:l.borrower,pid:p.id,text:'O '+club(l.borrower)+' exerceu a opção de compra: '+p.name+' fica lá em definitivo. Recebeste '+cash(l.option)+'.'});
    }
  }}catch(e){console.error(e);}
  return prev();
})(returnLoans);
// ---------- 4 · direito de preferência ----------
function foActive(p){const f=p?.firstOption;return Boolean(f&&f.club===owningClub(state.team)&&owningClub(p.team)===f.team&&state.year<=f.until&&!p.retired);}
let inAiDeal=false,prefHeld=null;
trAiOneDeal=(prev=>function(...a){inAiDeal=true;prefHeld=null;try{return prev(...a);}finally{inAiDeal=false;prefHeld=null;}})(trAiOneDeal);
completeTransfer=(prev=>function(p,buyer,fee,years){
  if(inAiDeal&&foActive(p)&&owningClub(buyer)!==owningClub(state.team)&&fee>0){
    (state.prefPending??=[]).push({pid:p.id,buyer,seller:p.team,fee,years,day:state.today,expires:state.today+5*DAY});
    prefHeld=p.id;
    pushNews({kind:'transfer',mine:true,team:buyer,pid:p.id,pref:true,text:'Direito de preferência: o '+club(buyer)+' chegou a acordo com o '+club(p.team)+' para comprar '+p.name+' por '+cash(fee)+'. Podes igualar e ficar com ele (até '+shortDate(state.today+5*DAY)+').'});
    return;
  }
  return prev(p,buyer,fee,years);
})(completeTransfer);
routeProdigy=(prev=>function(p,team){if(p&&prefHeld===p.id)return false;return prev(p,team);})(routeProdigy);
function prefOf(n){return (state.prefPending??[]).find(x=>x.pid===n.pid&&x.day===n.day&&x.buyer===n.team);}
newsButtons=(prev=>function(n){
  if(n?.pref){const x=prefOf(n);if(!x)return n.answered?'<p class="news-answer">↳ '+esc(n.answered)+'</p>':'';
    return '<div class="news-actions"><button class="primary" data-pref="match" data-pid="'+x.pid+'">Igualar ('+cash(x.fee)+')</button><button data-pref="pass" data-pid="'+x.pid+'">Deixar ir</button></div>';}
  return prev(n);
})(newsButtons);
function prefResolve(x,match,expired){
  const p=state.players[x.pid];state.prefPending=(state.prefPending??[]).filter(y=>y!==x);
  const n=[...(state.dailyNews??[])].reverse().find(m=>m.pref&&m.pid===x.pid&&m.day===x.day);
  if(!p||p.retired||p.team!==x.seller){if(n)n.answered='O negócio já não está disponível.';return 'O negócio já não está disponível.';}
  if(match){
    let left=Infinity;try{left=trBudgetLeft();}catch{}
    if(x.fee>left||x.fee>trBal(state.team))return null;
    p.firstOption=null;completeTransfer(p,state.team,x.fee,2);
    if(n)n.answered='Igualaste a proposta: '+p.name+' volta ao clube por '+cash(x.fee)+'.';
    pushNews({kind:'transfer',mine:true,team:x.seller,pid:p.id,text:'Oficial: usaste o direito de preferência. '+p.name+' regressa ao '+club(state.team)+' por '+cash(x.fee)+'.'});
    return p.name+' regressa ao clube (direito de preferência).';
  }
  p.firstOption=null;inAiDeal=false;completeTransfer(p,x.buyer,x.fee,x.years);try{routeProdigy(p,x.buyer);}catch{}
  if(n)n.answered=expired?'Não respondeste a tempo: '+p.name+' seguiu para o '+club(x.buyer)+'.':'Deixaste '+p.name+' seguir para o '+club(x.buyer)+'.';
  return p.name+' segue para o '+club(x.buyer)+'.';
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-pref]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const x=(state.prefPending??[]).find(y=>y.pid===Number(t.dataset.pid));if(!x)return render();
  if(t.dataset.pref==='match'&&!windowOpen())return message('O mercado está fechado.');
  const r=prefResolve(x,t.dataset.pref==='match');
  if(r===null)return message('Não tens verba para igualar ('+cash(x.fee)+').');
  commit(r);
},true);
moodDay=(prev=>function(day){prev(day);try{for(const x of [...(state.prefPending??[])])if(day>x.expires)prefResolve(x,false,true);}catch(e){console.error(e);}})(moodDay);
// venda: caixa «Direito de preferência» (jogadores até 23 anos)
marketOffers=(prev=>function(){
  return prev().replace(/<div class="of-act"><button class="primary" data-of="accept" data-id="(\d+)">/g,(m,id)=>{
    const o=ofIn().find(x=>x.id===Number(id)),p=o&&state.players[o.pid];if(!o||!p||(p.age??30)>23)return m;
    return '<label class="of-bb"><input type="checkbox" id="ofFO'+o.id+'"> Ficar com direito de preferência (podes igualar qualquer venda futura dele · o clube paga 5% menos)</label>'+m;
  });
})(marketOffers);
ofAccept=(prev=>function(o){
  const fo=document.getElementById('ofFO'+o.id)?.checked,orig=o.fee,p=state.players[o.pid];
  if(fo)o.fee=trRound(orig*.95);
  const r=prev(o);
  if(o.status==='accepted'&&fo&&p){p.firstOption={club:owningClub(state.team),team:owningClub(p.team),until:state.year+2};o.log.push('Com direito de preferência');return (r??'')+' Ficas com direito de preferência sobre ele até 30/06/'+(state.year+3)+'.';}
  if(o.status!=='accepted')o.fee=orig;
  return r;
})(ofAccept);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.30 ===== */
.ln-opt{display:block;color:#ffd56e;font-size:.75rem;margin-bottom:4px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
