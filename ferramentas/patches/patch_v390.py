"""V3.90 · Novo modelo de transferências (ideias do CM4, adaptadas ao hóquei).
A: estado e preço pedido dos teus jogadores, regra para propostas, aviso «tirem as mãos».
B: negociação em duas fases (clube e empresário) com contraproposta, prestações, % de venda futura, troca,
   mudança no fim da época, salário, anos, prémio de assinatura, estatuto prometido e prémio por golo.
C: a IA negoceia durante toda a janela, corridas, último dia, propostas pelos teus jogadores com «Pedir mais».
D: pré-contratos a partir de janeiro e compensação de formação; IA também faz pré-contratos aos teus jogadores.
E: efeitos no balneário (venda de estrela, rival na posição, lista de transferências, promessas de estatuto)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# validação das gravações: janelas por datas (v388) e contratos até 4 épocas
once("Number.isInteger(t.round)&&(t.round>=0&&t.round<=3||t.round>=7&&t.round<=9)&&(t.year<s.year||t.round<=s.round)&&",
     "Number.isInteger(t.round)&&t.round>=0&&(t.year<s.year||t.round<=s.round+1)&&", "valround")
once("Number.isSafeInteger(t.fee)&&t.fee>=0&&(t.seller!==freeAgent||t.fee===0)&&[1,2].includes(t.years)))",
     "Number.isSafeInteger(t.fee)&&t.fee>=0&&(t.seller!==freeAgent||t.fee===0)&&[1,2,3,4].includes(t.years)))", "valyears")

JS = r"""
// ===== V3.90 · Transferências (modelo novo) =====
const TR_STATUS={none:'Sem estado',intrans:'Intransferível',disp:'Disponível',lista:'Na lista de transferências',emprest:'Lista de empréstimo',dispensavel:'Dispensável'};
const TR_ROLE={chave:'Peça-chave',titular:'Titular',rotacao:'Rotação',suplente:'Suplente',promessa:'Promessa'};
const TR_ROLE_ORDER=['suplente','promessa','rotacao','titular','chave'];
const TR_PAY={now:'Tudo agora',p3:'3 prestações mensais',p6:'6 prestações mensais'};
let tnOpen=null;
function trHash(id,salt){let h=Math.imul((id+1)*2654435761,salt*40503+7)>>>0;h=(h^(h>>>15))>>>0;return (h%1000)/1000;}
function trRound(v){return Math.max(0,Math.round(v/250)*250);}
function trRep(team){return team===freeAgent||!clubs[team]?55:clubBase(clubs[owningClub(team)]);}
function trBal(team){return state.finances?.[owningClub(team)]?.balance??0;}
function trLeague(team){try{return membership(state.groups,team);}catch{return -1;}}
function trTier(team){try{return clubs[team]?.country===0?clubTier(state,team):1;}catch{return 1;}}
function trSquadRank(p,team){const r=squad(team).filter(q=>!q.retired&&q.id!==p.id&&(q.role==='GR')===(p.role==='GR')).map(q=>q.rating).sort((a,b)=>b-a);let i=0;while(i<r.length&&r[i]>p.rating)i++;return i;}
function trExpectedRole(p,team){const k=trSquadRank(p,team),gr=p.role==='GR';
  if(p.age<=20&&k>=(gr?1:3))return 'promessa';
  if(gr)return k===0?'chave':k===1?'rotacao':'suplente';
  return k<=1?'chave':k<=3?'titular':k<=6?'rotacao':'suplente';}
function trBaseWage(p){return Math.max(300,p.wage??Math.round(price(p)/40));}
function trFavClub(p){
  if(p.favClub!==undefined)return p.favClub;
  const nat=countries.indexOf(p.nationality),pool=clubs.filter(c=>!parentOf.has(c.id)&&c.country===(nat>=0?nat:clubs[p.team]?.country??0)).sort((a,b)=>clubBase(b)-clubBase(a)).slice(0,6);
  p.favClub=pool.length?pool[Math.floor(trHash(p.id,9)*pool.length)].id:null;return p.favClub;
}
function trCooling(pid){const c=state.trCool?.[pid];return c&&state.today<c;}
function trPreSeason(){const m=new Date(state.today).getUTCMonth();return m>=0&&m<=4;}
// ---------- valor pedido pelo clube vendedor ----------
function trSellerAsk(p){
  if(p.team===freeAgent)return 0;
  let a=minimumFee(p);
  const sq=squad(p.team).filter(q=>!q.retired).sort((x,y)=>y.rating-x.rating),i=sq.indexOf(p);
  if(i>=0&&i<3)a*=1.35;
  if(p.contractEnd===state.year)a*=.75;
  if(trBal(p.team)<0)a*=.8;
  const lg=trLeague(p.team);if(lg>=0&&lg===trLeague(state.team))a*=1.15;
  return trRound(a);
}
function trOfferValue(o,p){
  let v=o.fee*(o.pay==='p6'?.9:o.pay==='p3'?.95:1);
  v+=price(p)*(o.sellOn/100)*.5;
  const x=state.players[o.xpid];if(x&&o.xok)v+=price(x)*.85;
  if(o.date==='fim')v*=.97;
  return v;
}
function trClubRespond(n){
  const p=state.players[n.pid],seller=p.team,o=n.offer,ask=n.ask;
  const x=state.players[o.xpid];o.xok=Boolean(x&&x.rating>=trRep(seller)*.83-14);
  const v=trOfferValue(o,p);
  if(refusesComparableClub(seller,state.team)&&v<ask*2)return {kind:'no',end:true,text:'O '+club(seller)+' não vende jogadores a clubes do mesmo nível. Só uma proposta irrecusável os faria mudar de ideias.'};
  n.round++;
  const xt=x&&!o.xok?' Não estão interessados em '+x.name+' como parte do negócio.':'';
  if(v>=ask)return {kind:'yes',text:'O '+club(seller)+' aceita a proposta.'+xt+' Agora tens de chegar a acordo com o empresário de '+p.name+'.'};
  if(o.final)return {kind:'no',end:true,text:'Proposta final recusada pelo '+club(seller)+'.'+xt};
  if(n.round>=4)return {kind:'no',end:true,text:'O '+club(seller)+' deu as negociações por terminadas.'};
  if(v>=ask*.75){n.counter=trRound(ask*(1+Math.random()*.08)+(o.xok?0:0));return {kind:'counter',text:'O '+club(seller)+' faz uma contraproposta: '+cash(n.counter)+', pago de uma vez.'+xt};}
  return {kind:'no',text:'O '+club(seller)+' recusa: a proposta está muito abaixo do que pretende.'+xt};
}
// ---------- exigências do jogador / empresário ----------
function trSetupTerms(n){
  const p=state.players[n.pid],buyer=state.team,seller=p.team;
  const up=trRep(buyer)-trRep(seller);
  let w=trBaseWage(p)*1.15;
  if(up>3)w*=.95;if(up<-3)w*=1.2;
  if(trFavClub(p)===owningClub(buyer)){w*=.85;n.fav=true;}
  n.demand=Math.round(w/50)*50;n.expRole=trExpectedRole(p,buyer);n.expYears=p.age>=31?1:p.rating>=70?3:2;n.patience=4;
  n.block=null;
  const myTier=trTier(buyer),hisTier=seller===freeAgent?9:trTier(seller);
  if(seller!==freeAgent&&up<-8&&p.rating>=70)n.block={reason:'não quer ir para um clube mais fraco',breakAt:1.6};
  else if(seller!==freeAgent&&clubs[buyer].country===0&&clubs[seller]?.country===0&&myTier>hisTier&&p.rating>=60)n.block={reason:'não quer descer de divisão',breakAt:1.4};
  else if(p.nationality&&countries[clubs[buyer].country]!==p.nationality&&clubs[seller]?.country!==clubs[buyer].country&&p.age>=29&&trHash(p.id,3)<.35)n.block={reason:'não quer mudar de país nesta fase da carreira',breakAt:99};
  else{const lg=trLeague(seller);if(lg>=0&&lg===trLeague(buyer)&&trHash(p.id,5)<.3){try{const t=table(lg).slice(0,4).map(r=>r.id);if(t.includes(seller)&&t.includes(buyer))n.block={reason:'não quer ir para um rival direto',breakAt:1.8};}catch{}}}
  const hint=Math.round(n.demand*(.95+Math.random()*.12)/50)*50;
  n.hint='O empresário de '+p.name+' pede à volta de '+hint.toLocaleString('pt-PT')+' €/mês, '+n.expYears+(n.expYears===1?' época':' épocas')+' de contrato e o estatuto de '+TR_ROLE[n.expRole]+'.'+(n.fav?' O '+club(owningClub(buyer))+' é o clube do coração dele.':'')+(n.block?' Atenção: o jogador '+n.block.reason+'.':'');
  n.terms={wage:hint,years:n.expYears,sign:0,role:n.expRole,gb:0};
}
function trTermsRespond(n){
  const p=state.players[n.pid],t=n.terms;
  let val=t.wage+t.sign/(12*t.years)+t.gb*1.2,need=n.demand;
  const ri=TR_ROLE_ORDER.indexOf(t.role),ei=TR_ROLE_ORDER.indexOf(n.expRole);
  if(ri<ei)need*=1+(ei-ri)*.08;if(ri>ei)need*=.94;
  if(t.years<n.expYears)need*=1.06;if(t.years>n.expYears&&p.age<30)need*=.97;
  if(n.block&&val<n.demand*n.block.breakAt){n.patience-=2;return n.patience<=0?{kind:'no',end:true,text:p.name+' '+n.block.reason+' e encerra as conversas.'}:{kind:'no',text:'O empresário insiste: '+p.name+' '+n.block.reason+'.'+(n.block.breakAt<9?' Só uma proposta muito acima do normal o faria mudar de ideias.':'')};}
  if(val>=need)return {kind:'yes',text:p.name+' aceita as condições!'};
  n.patience--;
  if(n.patience<=0)return {kind:'no',end:true,text:p.name+' perdeu a paciência e recusou continuar as negociações.'};
  if(val>=need*.9)return {kind:'close',text:'O empresário diz que estão perto: basta melhorar um pouco a proposta.'};
  if(val>=need*.75)return {kind:'far',text:'O empresário diz que é preciso uma proposta bem melhor para haver acordo.'};
  n.patience--;
  return {kind:'insult',text:'O empresário considera a proposta insultuosa.'};
}
// ---------- concluir ----------
function trExecute(x){
  const p=state.players[x.pid];if(!p||p.retired)return false;
  const seller=p.team,buyer=x.buyer,ex=state.players[x.xpid];
  const upfront=x.pay==='p6'?trRound(x.fee/6):x.pay==='p3'?trRound(x.fee/3):x.fee;
  completeTransfer(p,buyer,upfront,x.years);
  if(x.pay&&x.pay!=='now'&&x.fee>upfront)(state.installments??=[]).push({from:owningClub(buyer),to:owningClub(seller),left:x.pay==='p6'?5:2,amount:upfront,name:p.name});
  if(x.comp&&seller!==freeAgent){postFinance(state,owningClub(buyer),'buy',-x.comp,'Compensação de formação · '+p.name);postFinance(state,owningClub(seller),'sell',x.comp,'Compensação de formação · '+p.name);}
  if(x.sellOn)p.sellOn={club:owningClub(seller),pct:x.sellOn};
  if(ex&&x.xok&&ex.team===state.team){completeTransfer(ex,seller,0,2);state.lineup=state.lineup.filter(i=>i!==ex.id);state.bench=state.bench.filter(i=>i!==ex.id);}
  if(x.wage)p.wage=x.wage;
  if(owningClub(buyer)===owningClub(state.team)){
    p.ctRole=x.role||null;p.goalBonus=x.gb||0;
    if(x.sign)postFinance(state,owningClub(buyer),'playerDeal',-x.sign,'Prémio de assinatura · '+p.name);
    if(x.role==='chave'||x.role==='titular')p.promise={type:'start',left:x.role==='chave'?3:4};
    else if(x.role==='rotacao')p.promise={type:'play',left:4};
    trNewRival(p);
  }else{try{routeProdigy(p,buyer);}catch{}}
  return true;
}
function trFinalize(n){
  const p=state.players[n.pid],o=n.offer??{fee:0,pay:'now',sellOn:0,date:'ja'},t=n.terms;
  const x={pid:p.id,buyer:state.team,seller:p.team,fee:n.pre?0:o.fee,pay:n.pre?'now':o.pay,sellOn:n.pre?0:o.sellOn,xpid:o.xpid,xok:o.xok,years:t.years,wage:t.wage,role:t.role,gb:t.gb,sign:t.sign,
    comp:n.pre&&p.age<23?trRound(price(p)*.25):0};
  if(n.pre||o.date==='fim'){
    x.year=state.year;(state.futureTransfers??=[]).push(x);p.preAgreed=state.team;
    if(!n.pre&&o.fee){const up=o.pay==='p6'?trRound(o.fee/6):o.pay==='p3'?trRound(o.fee/3):o.fee;x.paidNow=up;}
    pushNews({kind:'transfer',mine:true,team:state.team,pid:p.id,text:(n.pre?'Pré-contrato assinado: ':'Acordo fechado: ')+p.name+' chega do '+club(p.team)+' no fim da época'+(x.fee?' por '+cash(x.fee):'')+(x.comp?' (compensação de formação de '+cash(x.comp)+')':'')+'.'});
    return 'Acordo fechado. '+p.name+' muda-se no fim da época.';
  }
  trExecute(x);
  pushNews({kind:'transfer',mine:true,team:state.team,pid:p.id,text:'Oficial: '+p.name+' é reforço do '+club(state.team)+(o.fee?' por '+cash(o.fee):'')+' · contrato de '+t.years+(t.years===1?' época':' épocas')+' como '+TR_ROLE[t.role]+'.'});
  state.newsCursor=(state.transfers??[]).length;
  return p.name+' é o mais recente reforço!';
}
// ---------- abrir negociação (substitui a proposta antiga ao comprar) ----------
function trStart(p){
  if(!p||state.match)return;
  if(p.preAgreed!=null)return message(p.name+' já tem acordo com outro clube.');
  if(trCooling(p.id))return message('O '+club(p.team)+' e o jogador não querem voltar a negociar tão cedo.');
  if(trBal(state.team)<0)return message('O clube está proibido de contratar: as contas estão no vermelho.');
  if(squad().length>=22)return message('O plantel está completo.');
  if(p.lastMove===state.year)return message('O jogador já mudou de clube nesta época.');
  const pre=p.team!==freeAgent&&p.contractEnd===state.year&&trPreSeason();
  if(!windowOpen()&&!pre)return message('O mercado está fechado.');
  if(p.team!==freeAgent&&!canRelease(p)&&!pre)return message('O '+club(p.team)+' não pode dispensar o jogador agora.');
  const n={pid:p.id,round:0,ask:trSellerAsk(p),msg:'',stage:p.team===freeAgent?'terms':'club',preOption:pre,pre:false,
    offer:{fee:trRound(price(p)*.85),pay:'now',sellOn:0,xpid:null,date:'ja',final:false}};
  if(n.stage==='terms')trSetupTerms(n);
  tnOpen=n;render();
}
beginNegotiation=(prev=>function(id,buy){if(buy){trStart(state.players[id]);return;}return prev(id,buy);})(beginNegotiation);
function trModal(){
  const n=tnOpen,p=state.players[n?.pid];if(!p)return '';
  const v=price(p),lo=Math.round(v*.85/1000),hi=Math.round(v*1.25/1000);
  const sel=(id,opts,cur)=>'<select id="'+id+'">'+opts.map(([k,l])=>'<option value="'+k+'"'+(String(cur)===String(k)?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select>';
  const head='<header>'+(p.team!==freeAgent?crestBadge(p.team,34):'')+'<div><small>'+(n.stage==='club'?'Proposta ao clube':n.stage==='terms'?'Conversa com o empresário':'Negociação')+'</small><b>'+playerLink(p)+'</b><span class="tn-sub">'+esc(p.team===freeAgent?'Sem clube':club(p.team))+' · valor '+lo+'–'+hi+' mil € · '+(p.age??'—')+' anos</span></div><button class="tk-x" data-tn="close" aria-label="Fechar">×</button></header>';
  const msg=n.msg?'<p class="tn-msg '+(n.msgKind||'')+'">'+esc(n.msg)+'</p>':'';
  let body='';
  if(n.stage==='club'){
    const o=n.offer,mine=ixSquad().filter(q=>isTransferable(q)&&q.lastMove!==state.year&&canRelease(q));
    body=(n.preOption?'<div class="tn-pre"><b>Pré-contrato possível.</b> O contrato de '+esc(p.name)+' acaba no fim da época: podes acordar já com ele, sem pagar ao clube'+(p.age<23?' (só uma compensação de formação)':'')+'. Chega no verão.<button data-tn="pre">Negociar pré-contrato</button></div>':'')+
      (windowOpen()?'<div class="tn-grid">'+
      '<label>Valor<input id="tnFee" type="number" min="0" step="250" value="'+o.fee+'"></label>'+
      '<label>Pagamento'+sel('tnPay',Object.entries(TR_PAY),o.pay)+'</label>'+
      '<label>% da próxima venda'+sel('tnSell',[[0,'Nenhuma'],[10,'10%'],[20,'20%'],[30,'30%']],o.sellOn)+'</label>'+
      '<label>Jogador em troca'+sel('tnX',[['','Nenhum']].concat(mine.map(q=>[q.id,q.name+' ('+roles[q.role]+')'])),o.xpid??'')+'</label>'+
      '<label>Mudança'+sel('tnDate',[['ja','Já'],['fim','No fim da época (fica lá até lá)']],o.date)+'</label>'+
      '<label class="tn-chk"><input id="tnFinal" type="checkbox"'+(o.final?' checked':'')+'> Proposta final (só uma hipótese)</label></div>'+
      '<div class="tk-actions">'+(n.counter?'<button data-tn="accept-counter">Aceitar contraproposta · '+cash(n.counter)+'</button>':'')+'<button class="primary" data-tn="send-club">Enviar proposta</button></div>':'<p class="muted">Mercado fechado: só é possível um pré-contrato.</p>');
  }else if(n.stage==='terms'){
    const t=n.terms;
    body='<p class="tn-hint">'+esc(n.hint)+'</p><div class="tn-grid">'+
      '<label>Salário mensal (€)<input id="tnWage" type="number" min="0" step="50" value="'+t.wage+'"></label>'+
      '<label>Contrato'+sel('tnYears',[[1,'1 época'],[2,'2 épocas'],[3,'3 épocas']],t.years)+'</label>'+
      '<label>Prémio de assinatura (€)<input id="tnSign" type="number" min="0" step="250" value="'+t.sign+'"></label>'+
      '<label>Estatuto prometido'+sel('tnRole',Object.entries(TR_ROLE),t.role)+'</label>'+
      '<label>Prémio por golo'+sel('tnGb',[[0,'Nenhum'],[100,'100 €'],[250,'250 €'],[500,'500 €']],t.gb)+'</label>'+
      '<label class="tn-pat">Paciência do jogador<span>'+'●'.repeat(Math.max(0,n.patience))+'○'.repeat(Math.max(0,4-n.patience))+'</span></label></div>'+
      '<p class="tr-how">O estatuto prometido fica como promessa: se não o cumprires, o jogador sente-se enganado.</p>'+
      '<div class="tk-actions"><button class="primary" data-tn="send-terms">Fazer proposta ao jogador</button></div>';
  }else body='<div class="tk-actions"><button class="primary" data-tn="close">Fechar</button></div>';
  return '<div class="tk-overlay tn-overlay" role="dialog" aria-modal="true"><div class="tk-box tn-box">'+head+msg+body+'</div></div>';
}
renderView=(prev=>function(){prev();document.body.querySelector('.tn-overlay')?.remove();if(state&&tnOpen&&!state.match){const d=document.createElement('div');d.innerHTML=trModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-tn]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const n=tnOpen,a=b.dataset.tn;if(!n)return;
  const p=state.players[n.pid];
  const end=()=>{(state.trCool??={})[n.pid]=state.today+14*DAY;n.stage='done';};
  if(a==='close'){tnOpen=null;render();return;}
  if(a==='pre'){n.pre=true;n.stage='terms';trSetupTerms(n);n.msg='Pré-contrato: falas diretamente com o jogador. O clube atual não recebe nada'+(p.age<23?' além da compensação de formação.':'.');n.msgKind='';render();return;}
  if(a==='accept-counter'){n.offer.fee=n.counter;n.offer.pay='now';n.counter=null;n.stage='terms';trSetupTerms(n);n.msg='Aceitaste a contraproposta. Agora fala com o empresário.';n.msgKind='ok';render();return;}
  if(a==='send-club'){
    const o=n.offer;o.fee=Math.max(0,Math.round(Number($('tnFee').value)||0));o.pay=$('tnPay').value;o.sellOn=Number($('tnSell').value)||0;o.xpid=$('tnX').value?Number($('tnX').value):null;o.date=$('tnDate').value;o.final=$('tnFinal').checked;
    const up=o.pay==='p6'?o.fee/6:o.pay==='p3'?o.fee/3:o.fee;
    if(o.date==='ja'&&up>trBal(state.team)){n.msg='Saldo insuficiente para pagar a primeira parte ('+cash(trRound(up))+').';n.msgKind='bad';render();return;}
    const r=trClubRespond(n);n.msg=r.text;n.msgKind=r.kind==='yes'?'ok':r.kind==='counter'?'mid':'bad';n.counter=r.kind==='counter'?n.counter:null;
    if(r.kind==='yes'){n.stage='terms';trSetupTerms(n);}
    if(r.end)end();
    render();return;
  }
  if(a==='send-terms'){
    const t=n.terms;t.wage=Math.max(0,Math.round(Number($('tnWage').value)||0));t.years=Number($('tnYears').value);t.sign=Math.max(0,Math.round(Number($('tnSign').value)||0));t.role=$('tnRole').value;t.gb=Number($('tnGb').value)||0;
    if(p.team===freeAgent&&!n.pre){try{const avg=squad().reduce((s,q)=>s+(q.wage??0),0)/Math.max(1,squad().length);if(t.wage>avg*2.2&&boardSatisfaction()<45){n.msg='A direção vetou a contratação: salário demasiado alto para um jogador livre neste momento.';n.msgKind='bad';end();render();return;}}catch{}}
    const r=trTermsRespond(n);n.msg=r.text;n.msgKind=r.kind==='yes'?'ok':r.kind==='close'?'mid':'bad';
    if(r.kind==='yes'){n.msg=trFinalize(n);n.stage='done';commit();return;}
    if(r.end)end();
    render();return;
  }
},true);
// ---------- percentagem de venda futura, prestações, estrela vendida ----------
completeTransfer=(prev=>function(p,buyer,fee,years){
  const so=p.sellOn,seller=p.team;
  const wasStar=seller===state.team&&owningClub(buyer)!==owningClub(state.team)&&(()=>{const sq=squad().filter(q=>!q.retired).sort((a,b)=>b.rating-a.rating);return sq.indexOf(p)>=0&&sq.indexOf(p)<3;})();
  prev(p,buyer,fee,years);
  if(so&&fee>0&&so.club!==owningClub(buyer)&&so.club!==owningClub(seller)){
    const x=trRound(fee*so.pct/100);
    if(x>0){postFinance(state,owningClub(seller),'sell',-x,'Percentagem de venda · '+p.name);postFinance(state,so.club,'sell',x,'Percentagem de venda · '+p.name);
      if(so.club===owningClub(state.team))pushNews({kind:'transfer',mine:true,team:state.team,text:'Percentagem de venda: o clube recebe '+cash(x)+' pela transferência de '+p.name+' para o '+club(buyer)+'.'});}
  }
  if(owningClub(seller)!==owningClub(buyer)){p.sellOn=null;p.tStatus=undefined;p.askPrice=undefined;p.offerRule=undefined;p.handsOff=undefined;p.preAgreed=undefined;if(owningClub(buyer)!==owningClub(state.team)){p.ctRole=undefined;p.goalBonus=undefined;}}
  if(wasStar){ixTeamConf(-3);changeFanMood(-4);pushNews({kind:'unrest',mine:true,team:state.team,text:'A venda de '+p.name+' abalou o balneário e os adeptos: era uma das estrelas da equipa.'});}
})(completeTransfer);
function trNewRival(p){
  const rivals=ixSquad().filter(q=>q.id!==p.id&&(q.role==='GR')===(p.role==='GR')&&q.rating<=p.rating+2&&q.rating>=p.rating-6);
  let pref=[];try{pref=naturalStarters();}catch{}
  const hit=rivals.filter(q=>pref.includes(q.id)).sort((a,b)=>b.rating-a.rating)[0];
  if(!hit)return;
  moodShift(hit,{unrest:8,confidence:-3});
  pushNews({kind:'unrest',mine:true,team:state.team,pid:hit.id,text:hit.name+' está preocupado com a chegada de '+p.name+': vai lutar pelo mesmo lugar.'});
}
function trMonthly(day){
  const d=new Date(day),key=d.getUTCFullYear()*12+d.getUTCMonth();
  if(state.trMonth===key)return;const first=state.trMonth==null;state.trMonth=key;if(first)return;
  for(const i of state.installments??[]){
    if(i.left<=0)continue;i.left--;
    postFinance(state,i.from,'buy',-i.amount,'Prestação · '+i.name);postFinance(state,i.to,'sell',i.amount,'Prestação · '+i.name);
  }
  state.installments=(state.installments??[]).filter(i=>i.left>0);
}
// ---------- propostas da IA pelos teus jogadores (com «Pedir mais») ----------
newsActions.counter='Pedir mais';newsActions.list='Pôr na lista';
function trOfferNews(p,suitor,fee){
  const open=(state.dailyNews??[]).filter(n=>n.kind==='offer'&&n.pid===p.id&&!n.answered&&state.today-n.day<=7*DAY);
  const race=open.length&&!open.some(n=>n.suitor===suitor);
  pushNews({kind:'offer',mine:true,team:suitor,pid:p.id,suitor,fee,maxPay:trRound(fee*(1.08+Math.random()*.35)),actions:['sell','counter','refuse'],
    text:(race?'Corrida por '+p.name+'! ':'')+'O '+club(suitor)+' oferece '+cash(fee)+' por '+p.name+'.'+(p.askPrice?' (Preço pedido: '+cash(p.askPrice)+')':'')});
}
offerNews=function(p,suitor){
  if(parentOf.has(suitor))suitor=owningClub(suitor);
  if(suitor===owningClub(state.team))return;
  trOfferNews(p,suitor,trRound(minimumFee(p)*(1.05+Math.random()*.3)));
};
function trSellAuto(p,suitor,fee){
  completeTransfer(p,suitor,fee,2);state.lineup=state.lineup.filter(i=>i!==p.id);state.bench=state.bench.filter(i=>i!==p.id);
  pushNews({kind:'transfer',mine:true,team:suitor,text:'Venda automática (preço pedido atingido): '+p.name+' troca o '+club(state.team)+' pelo '+club(suitor)+' por '+cash(fee)+'.'});
  state.newsCursor=(state.transfers??[]).length;
}
function trAiOfferForUser(){
  const pool=ixSquad().filter(p=>isTransferable(p)&&p.lastMove!==state.year&&p.preAgreed==null&&!(p.handsOff&&state.today<p.handsOff)&&canRelease(p)&&!activeLoan(p));
  const w=p=>({lista:4,dispensavel:4,disp:1.5,none:1,emprest:.4,intrans:.15}[trStatus(p)]??1)*(.5+p.rating/100);
  const tot=pool.reduce((s,p)=>s+w(p),0);if(!tot)return;
  let r=Math.random()*tot,p=pool[0];for(const q of pool){r-=w(q);if(r<=0){p=q;break;}}
  const mult={lista:.85,dispensavel:.7,intrans:1.8,disp:1,none:1.05,emprest:1}[trStatus(p)]??1;
  const fee=trRound(price(p)*mult*(.95+Math.random()*.25));
  const suitors=clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&trBal(c.id)>=fee&&clubBase(c)>=p.rating-10&&!refusesComparableClub(state.team,c.id));
  if(!suitors.length)return;
  const s=suitors[Math.floor(Math.random()*suitors.length)];
  if(p.offerRule==='rejeitar'){pushNews({kind:'offer',mine:true,team:s.id,pid:p.id,text:'O '+club(s.id)+' ofereceu '+cash(fee)+' por '+p.name+'. Proposta recusada automaticamente (regra: rejeitar todas).'});return;}
  if(p.offerRule==='acima'&&p.askPrice&&fee>=p.askPrice){trSellAuto(p,s.id,fee);return;}
  trOfferNews(p,s.id,fee);
}
function trStatus(p){return p.tStatus??'none';}
newsAnswer=(prev=>function(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(n&&p&&!n.answered&&n.actions?.includes(key)&&key==='counter'){
    if(p.team!==state.team){n.answered='Já não está no clube.';return commit();}
    const target=Math.max(p.askPrice??0,trRound(n.fee*1.2));
    if(target<=(n.maxPay??0)){n.fee=target;n.actions=['sell','refuse'];n.text+=' Pediste mais: o '+club(n.suitor)+' sobe para '+cash(target)+'.';commit();}
    else{n.answered='O '+club(n.suitor)+' não quis pagar '+cash(target)+' e retirou a proposta.';commit();}
    return;
  }
  if(n&&p&&!n.answered&&n.actions?.includes(key)&&key==='list'){
    p.tStatus='lista';moodShift(p,{unrest:-25,confidence:2});n.answered=p.name+' foi posto na lista de transferências e agradece.';return commit();
  }
  if(n&&p&&key==='refuse'&&mood(p).wantsOut){const m=mood(p);m.rel=Math.max(-10,(m.rel??0)-2);}
  return prev(id,key);
})(newsAnswer);
wantsOutNews=(prev=>function(p){
  const before=state.newsSeq;prev(p);
  const n=(state.dailyNews??[]).find(x=>x.id>before&&x.pid===p.id&&x.actions);
  if(n&&!n.actions.includes('list'))n.actions.push('list');
})(wantsOutNews);
// ---------- a IA ativa durante toda a janela ----------
function trAiOneDeal(deadline){
  const buyers=clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&trBal(c.id)>0);
  if(!buyers.length)return;
  const buyer=buyers[Math.floor(Math.random()*buyers.length)],roster=squad(buyer.id).filter(p=>!p.retired);
  if(roster.length>=14)return;
  const budget=Math.max(0,Math.floor(trBal(buyer.id)*.3)),keepers=roster.filter(p=>p.role==='GR').length;
  let str=60;try{str=clubStrength(buyer.id)*5;}catch{}
  const targets=state.players.filter(p=>isTransferable(p)&&p.team!==buyer.id&&p.team!==state.team&&owningClub(p.team)!==owningClub(state.team)&&p.lastMove!==state.year&&p.preAgreed==null&&!activeLoan(p)&&
    !refusesComparableClub(p.team,buyer.id)&&minimumFee(p)<=budget&&(p.team===freeAgent||canRelease(p))&&(p.role!=='GR'||keepers<2)&&p.rating>=clubBase(buyer)*.83-12&&p.rating<=str+12);
  if(!targets.length)return;
  const short=targets.map(p=>({p,s:p.rating+(clubs[p.team]?.country===buyer.country?4:0)+Math.random()*8})).sort((a,b)=>b.s-a.s).slice(0,5);
  const sel=short[Math.floor(Math.random()*short.length)].p,seller=sel.team;
  let fee=sel.team===freeAgent?0:minimumFee(sel);
  if(seller!==freeAgent&&sel.rating>=70&&Math.random()<.3){
    const rival=buyers.find(c=>c.id!==buyer.id&&clubBase(c)>=clubBase(buyer)-4&&trBal(c.id)>fee*1.2);
    if(rival){fee=trRound(fee*1.15);if(clubs[seller].country===0||buyer.country===0)pushNews({kind:'transfer',mine:false,team:buyer.id,text:'Corrida por '+sel.name+': '+club(buyer.id)+' e '+club(rival.id)+' disputaram o jogador. Ganhou o '+club(buyer.id)+' ('+cash(fee)+').'});}
  }
  const years=sel.rating>=75?2:1+Math.round(Math.random());
  completeTransfer(sel,buyer.id,fee,years);try{routeProdigy(sel,buyer.id);}catch{}
}
function aiMarketDay(day){
  if(!state?.players)return;
  const w=marketWindowOn(day);if(!w)return;
  const d=new Date(day),m=d.getUTCMonth(),dd=d.getUTCDate();
  const s=state.trWin??={};const key=state.year+'-'+w;
  if(!s[key]){s[key]=1;pushNews({kind:'transfer',mine:false,team:state.team,text:w===1?'Mercado aberto: os clubes começam a preparar a época. Vê tudo em Mercado › Todas as transferências.':'Abriu a janela de inverno: os clubes podem fazer ajustes até 15 de janeiro.'});}
  const last=(m===9||m===0)&&dd===15,week=(m===9||m===0)&&dd===8;
  if(week)pushNews({kind:'transfer',mine:true,team:state.team,text:'Falta uma semana para o fecho do mercado ('+(m===9?'15/10':'15/01')+').'});
  if(last)pushNews({kind:'transfer',mine:true,team:state.team,text:'Último dia do mercado! Os clubes fazem os negócios de última hora.'});
  const n=last?7:(w===1?(Math.random()<.6?1:0)+(Math.random()<.25?1:0):(Math.random()<.5?1:0)+(Math.random()<.3?1:0));
  for(let i=0;i<n;i++){try{trAiOneDeal(last);}catch(e){console.error(e);}}
  if(Math.random()<(last?.35:.07)){try{trAiOfferForUser();}catch(e){console.error(e);}}
}
// ---------- pré-contratos da IA aos teus jogadores em fim de contrato ----------
function trAiPreContracts(day){
  if(!trPreSeason())return;
  for(const p of ixSquad()){
    if(p.contractEnd!==state.year||p.preAgreed!=null||!isTransferable(p)||p.rating<58||Math.random()>.004)continue;
    const suitors=clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&clubBase(c)>=p.rating-8);
    if(!suitors.length)continue;
    const s=suitors[Math.floor(Math.random()*suitors.length)],comp=p.age<23?trRound(price(p)*.25):0;
    (state.futureTransfers??=[]).push({pid:p.id,buyer:s.id,seller:state.team,fee:0,pay:'now',years:2,comp,year:state.year,wage:Math.round(trBaseWage(p)*1.1/50)*50});
    p.preAgreed=s.id;
    pushNews({kind:'transfer',mine:true,team:s.id,pid:p.id,text:p.name+' assinou pré-contrato com o '+club(s.id)+' e sai no fim da época'+(comp?' (o clube recebe '+cash(comp)+' de compensação de formação)':'')+'. Devias ter renovado a tempo!'});
    break;
  }
}
// executar os acordos para o fim da época antes da mudança de época
advanceSeason=(prev=>function(...a){
  try{
    const list=(state.futureTransfers??[]).filter(x=>x.year===state.year);
    for(const x of list){
      const p=state.players[x.pid];if(!p||p.retired||p.preAgreed!==x.buyer){if(p)p.preAgreed=undefined;continue;}
      if(x.seller===state.team&&(p.contractEnd??state.year)>state.year&&!x.fee){p.preAgreed=undefined;pushNews({kind:'transfer',mine:true,team:state.team,pid:p.id,text:p.name+' rasgou o pré-contrato e fica no clube.'});continue;}
      const fee=x.fee?(x.paidNow??x.fee):0;
      trExecute({...x,fee:x.fee,pay:x.pay,years:x.years+1});
      p.preAgreed=undefined;
      if(owningClub(x.buyer)===owningClub(state.team)||x.seller===state.team)pushNews({kind:'transfer',mine:true,team:x.buyer,pid:p.id,text:p.name+' muda-se oficialmente para o '+club(x.buyer)+'.'});
    }
    state.futureTransfers=(state.futureTransfers??[]).filter(x=>x.year>state.year);
  }catch(e){console.error(e);}
  return prev(...a);
})(advanceSeason);
moodDay=(prev=>function(day){prev(day);try{trMonthly(day);trAiPreContracts(day);trStatusEffects();}catch(e){console.error(e);}})(moodDay);
// ---------- A: estado, preço pedido e regra (separador Contrato) ----------
function trStatusEffects(){
  for(const p of ixSquad()){
    if(p.askPrice&&mood(p).wantsOut&&p.askPrice>price(p)*1.6&&!p.askWarned){p.askWarned=true;moodShift(p,{unrest:8});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' sente-se preso: o preço pedido pelo clube ('+cash(p.askPrice)+') afasta os interessados.'});}
  }
}
function trSetStatus(p,st){
  const old=trStatus(p);if(old===st)return;
  p.tStatus=st==='none'?undefined:st;
  let pref=[];try{pref=naturalStarters();}catch{}
  const m=mood(p);
  if((st==='lista'||st==='dispensavel')&&!m.wantsOut&&pref.includes(p.id)){moodShift(p,{unrest:15,confidence:-6});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' não gostou de ser posto '+(st==='lista'?'na lista de transferências':'como dispensável')+'. É titular e sente-se desvalorizado.'});}
  else if((st==='lista'||st==='dispensavel')&&m.wantsOut){moodShift(p,{unrest:-25,confidence:2});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' agradece: queria sair e foi posto na lista de transferências.'});}
  else if(st==='intrans'&&!m.wantsOut)moodShift(p,{confidence:4});
  else if(st==='intrans'&&m.wantsOut){moodShift(p,{unrest:10});}
}
function trMarketPanel(p){
  if(p.team!==state.team)return '';
  const st=trStatus(p),ho=p.handsOff&&state.today<p.handsOff;
  return '<section class="fx-month tr-mk"><header><span>Mercado</span><small>Como o clube trata as propostas por '+esc(p.name)+'</small></header><div class="tr-mk-body">'+
    '<div class="fx-switch tr-st">'+Object.entries(TR_STATUS).map(([k,l])=>'<button data-tr-status="'+k+'" data-pid="'+p.id+'"'+(st===k?' class="on" aria-pressed="true"':'')+'>'+l+'</button>').join('')+'</div>'+
    '<div class="tn-grid"><label>Preço pedido (€)<input id="trAsk" type="number" min="0" step="250" value="'+(p.askPrice??'')+'" placeholder="'+trRound(price(p)*1.1)+'"></label>'+
    '<label>Propostas<select id="trRule"><option value="none"'+(!p.offerRule||p.offerRule==='none'?' selected':'')+'>Avaliar uma a uma</option><option value="acima"'+(p.offerRule==='acima'?' selected':'')+'>Aceitar as que chegarem ao preço pedido</option><option value="rejeitar"'+(p.offerRule==='rejeitar'?' selected':'')+'>Rejeitar todas</option></select></label>'+
    '<label>&nbsp;<button data-tr-save="'+p.id+'">Guardar</button></label></div>'+
    '<p class="tr-how">Valor de mercado: '+cash(price(p))+'. Na lista e dispensáveis recebem mais propostas (mais baixas); intransferíveis quase nenhuma (muito altas).</p>'+
    '<div class="tk-actions">'+(ho?'<span class="muted">Aviso «tirem as mãos» ativo até '+shortDate(p.handsOff)+'.</span>':'<button data-tr-handsoff="'+p.id+'">Aviso «tirem as mãos» (2 meses sem propostas)</button>')+'</div></div></section>';
}
ppContractPage=(prev=>function(p){return prev(p)+trMarketPanel(p);})(ppContractPage);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-tr-status],[data-tr-save],[data-tr-handsoff]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const p=state.players[Number(b.dataset.pid??b.dataset.trSave??b.dataset.trHandsoff)];if(!p||p.team!==state.team)return;
  if(b.dataset.trStatus){trSetStatus(p,b.dataset.trStatus);commit();return;}
  if(b.dataset.trSave){const v=Math.round(Number($('trAsk').value)||0);p.askPrice=v>0?trRound(v):undefined;p.askWarned=false;p.offerRule=$('trRule').value==='none'?undefined:$('trRule').value;commit('Preço e regra guardados.');return;}
  if(b.dataset.trHandsoff){p.handsOff=state.today+60*DAY;const m=mood(p);
    if(m.wantsOut){moodShift(p,{unrest:10});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' ficou irritado com o aviso «tirem as mãos»: queria ouvir propostas.'});}
    else{moodShift(p,{confidence:4});pushNews({kind:'club',mine:true,team:state.team,pid:p.id,text:'O clube avisou que '+p.name+' não está à venda. O jogador sente-se valorizado.'});}
    commit();return;}
},true);
// estado visível no perfil e nos botões
playerPage=(prev=>function(p){
  let html=prev(p);
  html=html.replace(/Fazer proposta · [^<]*/,'Fazer proposta');
  if(p&&p.team===state.team&&p.tStatus)html=html.replace('</h2>',' <span class="tr-tag">'+esc(TR_STATUS[p.tStatus])+'</span></h2>');
  if(p&&p.preAgreed!=null)html=html.replace('</h2>',' <span class="tr-tag">Acordo com '+esc(club(p.preAgreed))+'</span></h2>');
  return html;
})(playerPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.90 · transferências ===== */
.tn-box{width:min(760px,94vw);max-height:90vh;overflow:auto}
.tn-sub{color:var(--muted);font-size:.8rem}
.tn-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px;margin:10px 0}
.tn-grid label{display:flex;flex-direction:column;gap:4px;font-size:.8rem;color:var(--muted);font-weight:700}
.tn-grid input,.tn-grid select{padding:8px 10px;border-radius:8px;font-size:.92rem}
.tn-chk{flex-direction:row!important;align-items:center;gap:8px!important}
.tn-pat span{color:#ffd56e;font-size:1.1rem;letter-spacing:3px}
.tn-msg{padding:10px 12px;border-radius:10px;background:#ffffff0a;border-left:3px solid #8a93a6}
.tn-msg.ok{border-left-color:#7be0a0}.tn-msg.mid{border-left-color:#ffd56e}.tn-msg.bad{border-left-color:#ff8f8f}
.tn-hint{padding:10px 12px;border-radius:10px;background:#ffd56e12;border-left:3px solid #ffd56e}
.tn-pre{display:flex;flex-direction:column;gap:8px;padding:10px 12px;border-radius:10px;background:#7be0a014;border-left:3px solid #7be0a0;margin-bottom:8px}
.tn-pre button{align-self:flex-start}
.tr-mk-body{padding:12px 16px}
.tr-st{flex-wrap:wrap}
.tr-tag{display:inline-block;margin-left:10px;font-size:.72rem;padding:3px 10px;border-radius:999px;background:#ffd56e22;color:#ffd56e;vertical-align:middle;letter-spacing:.02em}
@media(max-width:800px){.tn-grid{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
