"""V4.02 · Mercado › Empréstimos refeito (modelo CM4):
- tabelas no estilo do Mercado: pedidos de empréstimo, os teus emprestados, emprestados ao teu clube,
  jogadores que podes emprestar e histórico;
- «Procurar clube» põe o jogador na lista de empréstimo e os clubes mais pequenos do teu país pedem-no
  (salário que pagam, minutos que prometem, prazo de 7 dias, Aceitar / Recusar);
- «Escolher clube» continua a existir, agora com os clubes ordenados por nível e a competição."""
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
// ===== V4.02 · Empréstimos =====
function lnOffers(){return state.loanOffers??=[];}
function lnOpen(){return lnOffers().filter(o=>o.status==='open'&&state.players[o.pid]?.team===state.team);}
function lnFit(p,borrower){
  const roster=squad(borrower);
  const best=sortPlayers(roster.filter(q=>(q.role==='GR')===(p.role==='GR')));
  const ref=best[p.role==='GR'?0:4];
  return {ok:roster.length<19&&!(ref&&p.rating+12<ref.rating),starter:!ref||p.rating>=ref.rating};
}
function lnEligible(p){return isTransferable(p)&&p.team===state.team&&p.age<=23&&!activeLoan(p)&&!p.retired;}
function lnDo(p,borrower,share){
  (state.loans??=[]).push({player:p.id,parent:p.team,borrower,share,year:state.year,openingMinutes:p.minutes,minutes:null});
  state.lineup=state.lineup.filter(id=>id!==p.id);state.bench=state.bench.filter(id=>id!==p.id);
  p.team=borrower;if(p.tStatus==='emprest')p.tStatus='none';
  for(const o of lnOffers())if(o.pid===p.id&&o.status==='open')o.status='expired';
}
function lnDay(day){
  if(!state?.players||unemp?.())return;
  for(const o of lnOffers())if(o.status==='open'&&day>o.expires){o.status='expired';const p=state.players[o.pid];
    if(p?.team===state.team)pushNews({kind:'offer',mine:true,team:o.borrower,pid:o.pid,text:'O pedido de empréstimo do '+club(o.borrower)+' por '+p.name+' expirou sem resposta.'});}
  state.loanOffers=lnOffers().filter(o=>o.status==='open'||day-o.day<90*DAY).slice(-40);
  if(!windowOpen())return;
  const mine=clubBase(clubs[state.team]);
  for(const p of squad().filter(q=>lnEligible(q)&&canLoan(q))){
    if(lnOffers().some(o=>o.pid===p.id&&o.status==='open'))continue;
    const chance=p.tStatus==='emprest'?.2:(p.age<=21&&(p.gamesPlayed??0)<3?.01:0);
    if(Math.random()>=chance)continue;
    const cand=clubs.filter(c=>c.country===clubs[state.team].country&&!parentOf.has(c.id)&&owningClub(c.id)!==owningClub(state.team)&&clubBase(c)<mine&&
      (state.finances?.[c.id]?.balance??0)>=12000&&!lnOffers().some(o=>o.pid===p.id&&o.borrower===c.id&&day-o.day<60*DAY)).map(c=>({c,f:lnFit(p,c.id)})).filter(x=>x.f.ok);
    if(!cand.length)continue;
    const pick=cand.sort((a,b)=>(b.f.starter-a.f.starter)||(Math.random()-.5))[Math.floor(Math.random()*Math.min(3,cand.length))];
    const share=pick.f.starter?[50,75,100][Math.floor(Math.random()*3)]:[25,50][Math.floor(Math.random()*2)];
    state.lnSeq=(state.lnSeq??0)+1;
    lnOffers().push({id:state.lnSeq,pid:p.id,borrower:pick.c.id,share,starter:pick.f.starter,day,expires:day+7*DAY,status:'open'});
    pushNews({kind:'offer',mine:true,team:pick.c.id,pid:p.id,lnLink:true,text:'Pedido de empréstimo: o '+club(pick.c.id)+' quer '+p.name+' até ao fim da época, paga '+share+'% do salário e '+(pick.f.starter?'promete minutos de titular':'quer-o para rodar')+'. Responde em Mercado › Empréstimos.'});
  }
}
moodDay=(prev=>function(day){prev(day);try{lnDay(day);}catch(e){console.error(e);}})(moodDay);
newsButtons=(prev=>function(n){
  if(n.lnLink)return '<div class="news-actions"><button data-mk="loans">Ver empréstimos</button></div>';
  return prev(n);
})(newsButtons);
// formulário «Escolher clube» no estilo do Mercado
loanProposal=function(){
  const p=state.players[loanCandidate??-1];
  if(!p||!canLoan(p))return '';
  const incoming=p.team!==state.team;
  const destinations=incoming?[clubs[state.team]]:clubs.filter(c=>owningClub(c.id)!==owningClub(state.team)&&!parentOf.has(c.id)&&c.country===clubs[state.team].country)
    .sort((a,b)=>clubBase(b)-clubBase(a)||a.name.localeCompare(b.name,'pt'));
  return '<section class="fx-month ln-form"><header><span>'+(incoming?'Pedir emprestado':'Emprestar')+' · '+esc(p.name)+'</span><small>Até ao fim da época; o jogador regressa ao clube de origem no fecho</small></header><div class="ln-form-body">'+
    '<label>'+(incoming?'Para':'Clube de destino')+' <select id="loanDestination">'+destinations.map(c=>'<option value="'+c.id+'">'+esc(c.name)+' · '+esc(leagues[c.group]??'')+'</option>').join('')+'</select></label>'+
    '<label>Salário pago pelo clube de destino <select id="loanSalary">'+[0,25,50,75,100].map(v=>option(v,v+'%',50)).join('')+'</select></label>'+
    '<button data-act="loan-confirm" class="primary">Enviar proposta</button><button data-act="loan-close">Cancelar</button></div>'+
    (incoming?'':'<p class="tr-how">O clube só aceita se o jogador tiver lugar no plantel (no máximo 19 jogadores) e não for muito pior do que os titulares dele. Mais fácil: «Procurar clube» e esperar pelos pedidos.</p>')+'</section>';
};
loanView=function(){
  const day=state.today,open=windowOpen();
  const ret='30/06/'+(state.year+1);
  const mins=l=>{const p=state.players[l.player];return l.minutes??Math.max(0,(p.minutes??0)-(l.openingMinutes??0));};
  const offers=lnOpen();
  const out=(state.loans??[]).filter(l=>l.parent===state.team&&l.minutes===null);
  const inn=(state.loans??[]).filter(l=>l.borrower===state.team&&l.minutes===null);
  const past=(state.loans??[]).filter(l=>(l.parent===state.team||l.borrower===state.team)&&l.minutes!==null).slice().reverse().slice(0,20);
  const avail=squad().filter(lnEligible).sort((a,b)=>(b.tStatus==='emprest')-(a.tStatus==='emprest')||a.age-b.age||b.rating-a.rating);
  const clubCell=t=>crestBadge(t,18)+' '+esc(club(t))+' <small class="muted">'+esc(leagues[clubs[t].group]??'')+'</small>';
  const sec=(title,sub,body)=>'<section class="fx-month mk-sec ln-sec"><header><span>'+title+'</span><small>'+sub+'</small></header>'+body+'</section>';
  const tbl=(head,rows)=>'<div class="scroll"><table class="fx-table mk-table"><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table></div>';
  let html='';
  if(offers.length)html+=sec('Pedidos de empréstimo',offers.length+' à espera de resposta · prazo de 7 dias',tbl(['Jogador','Clube','Salário pago por eles','Papel prometido','Responde até',''],
    offers.map(o=>{const p=state.players[o.pid];return '<tr><td>'+playerLink(p)+'</td><td>'+clubCell(o.borrower)+'</td><td>'+o.share+'%</td><td>'+(o.starter?'<span class="mk-st mk-livre">Titular</span>':'<span class="mk-st mk-emprest">Rodar</span>')+'</td><td>'+shortDate(o.expires)+'</td>'+
      '<td><button class="mk-mini primary" data-ln-accept="'+o.id+'">Aceitar</button> <button class="mk-mini" data-ln-refuse="'+o.id+'">Recusar</button></td></tr>';}).join('')));
  html+=sec('Os teus jogadores emprestados',out.length+' fora · regressam a '+ret,out.length?tbl(['Jogador','Posição','Idade','Clube','Salário pago por eles','Minutos lá','Regressa'],
    out.map(l=>{const p=state.players[l.player];return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+clubCell(l.borrower)+'</td><td>'+l.share+'%</td><td>'+mins(l)+'</td><td>'+ret+'</td></tr>';}).join('')):'<p class="fx-empty">Nenhum jogador teu está emprestado.</p>');
  if(inn.length)html+=sec('Emprestados ao teu clube',inn.length+' jogadores · voltam aos clubes no fecho da época',tbl(['Jogador','Posição','Idade','Clube de origem','Salário que pagas','Minutos cá'],
    inn.map(l=>{const p=state.players[l.player];return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+clubCell(l.parent)+'</td><td>'+l.share+'%</td><td>'+mins(l)+'</td></tr>';}).join('')));
  html+=sec('Jogadores que podes emprestar','Até 23 anos · '+(open?'mercado aberto':'mercado fechado: só na próxima janela'),avail.length?tbl(['Jogador','Posição','Idade','Nível','Potencial','Jogos','Estado',''],
    avail.map(p=>{const seek=p.tStatus==='emprest',can=canLoan(p),req=lnOffers().filter(o=>o.pid===p.id&&o.status==='open').length;
      return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+starRow(starsFromRating(p.rating))+'</td><td>'+potentialStars(p)+'</td><td>'+(p.gamesPlayed??0)+'</td>'+
        '<td>'+(req?'<span class="mk-st mk-lista">'+req+' pedido'+(req>1?'s':'')+'</span>':seek?'<span class="mk-st mk-emprest">À procura de clube</span>':'<span class="muted">—</span>')+'</td>'+
        '<td><button class="mk-mini" data-ln-seek="'+p.id+'">'+(seek?'Parar de procurar':'Procurar clube')+'</button> <button class="mk-mini" data-act="loan-open" data-id="'+p.id+'"'+(can?'':' disabled')+'>Escolher clube</button></td></tr>';}).join('')):'<p class="fx-empty">Não tens jogadores com idade para emprestar (até 23 anos).</p>')+
    '';
  if(past.length)html+=sec('Histórico de empréstimos','Últimos '+past.length,tbl(['Época','Jogador','De','Para','Salário','Minutos'],
    past.map(l=>{const p=state.players[l.player];return '<tr><td>'+l.year+'/'+String(l.year+1).slice(-2)+'</td><td>'+playerLink(p)+'</td><td>'+clubCell(l.parent)+'</td><td>'+clubCell(l.borrower)+'</td><td>'+l.share+'%</td><td>'+l.minutes+'</td></tr>';}).join('')));
  html+='<p class="tr-how ln-how">«Procurar clube» põe o jogador na lista de empréstimo: nos dias seguintes, clubes mais pequenos do teu país pedem-no e dizem quanto do salário pagam e se ele vai jogar. Jovens que jogam ganham confiança e evoluem; parados no banco, perdem. Para pedir emprestado um jogador de outro clube, abre o perfil dele ou usa Procurar jogadores › Para empréstimo.</p>';
  return html;
};
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ln-accept],[data-ln-refuse],[data-ln-seek]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.lnSeek){const p=state.players[Number(b.dataset.lnSeek)];if(!p||p.team!==state.team)return;
    if(p.tStatus==='emprest'){p.tStatus='none';return commit(p.name+' deixou de procurar clube.');}
    p.tStatus='emprest';return commit(p.name+' está à procura de clube para ir emprestado.'+(windowOpen()?' Os pedidos chegam nos próximos dias.':' Os pedidos chegam quando o mercado abrir.'));}
  const o=lnOffers().find(x=>x.id===Number(b.dataset.lnAccept??b.dataset.lnRefuse));if(!o||o.status!=='open')return;
  const p=state.players[o.pid];
  if(b.dataset.lnRefuse){o.status='refused';return commit('Recusaste emprestar '+(p?.name??'o jogador')+' ao '+club(o.borrower)+'.');}
  if(!p||p.team!==state.team)return;
  if(!canLoan(p))return message(windowOpen()?'Não podes emprestar agora: o plantel ficaria curto nesta posição.':'O mercado está fechado: o empréstimo só pode ser feito na próxima janela.');
  lnDo(p,o.borrower,o.share);o.status='accepted';
  if(o.starter)moodShift(p,{unrest:-10,confidence:3});
  pushNews({kind:'transfer',mine:true,team:o.borrower,pid:p.id,text:'Oficial: '+p.name+' vai emprestado ao '+club(o.borrower)+' até ao fim da época ('+o.share+'% do salário pago por eles).'});
  commit(p.name+' foi emprestado ao '+club(o.borrower)+'.');
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.02 · empréstimos ===== */
.ln-sec{margin-bottom:14px}
.ln-form{margin-bottom:14px}
.ln-form-body{display:flex;flex-wrap:wrap;gap:12px;align-items:end;padding:12px 16px}
.ln-form-body label{display:flex;flex-direction:column;gap:4px;font-size:.8rem;color:var(--muted)}
.ln-form-body select{min-width:240px}
.ln-how{margin-top:4px}
.mk-mini.primary{background:#ffd56e;color:#1a1a1a;border-color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
