"""V4.32 · Perfil do jogador com «Contrato» e «Transferência» separados (como no FM):
- Contrato: renovação (teus jogadores), contrato (salário, expira, % dos salários do clube), prémios e cláusulas
  lado a lado; acordos e alterações por baixo;
- Transferência (separador novo): valor estimado, situação de transferência e empréstimo; clubes interessados
  (Propostas · Interesse ativo · Interesse falado, com tipo, valor e razão); à direita o «feedback do empresário»,
  o estado/preço/regra das propostas (teus jogadores) ou os botões para fazer proposta/pedir emprestado e o olheiro
  (outros clubes), e as cláusulas que se podem usar (recompra, opção de compra, regresso)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("[['overview','Visão geral'],['contract','Contrato'],['history','Histórico']]",
     "[['overview','Visão geral'],['contract','Contrato'],['transfer','Transferência'],['history','Histórico']]", "pp-tabs")
once("  if(playerPageTab==='contract')return '<div class=\"fx-page pp-page\">'+nav+hero+ppContractPage(p)+'</div>';",
     "  if(playerPageTab==='transfer')return '<div class=\"fx-page pp-page\">'+nav+hero+ppTransferPage(p)+'</div>';\n  if(playerPageTab==='contract')return '<div class=\"fx-page pp-page\">'+nav+hero+ppContractPage(p)+'</div>';", "pp-route")

JS = r"""
// ===== V4.32 · Perfil: Contrato e Transferência =====
function ppKV(rows){return '<div class="ppx-kv">'+rows.map(([a,b])=>'<div><span>'+a+'</span><b>'+b+'</b></div>').join('')+'</div>';}
function ppRenewBox(p){
  if(typeof rnOwned!=='function'||!rnOwned(p))return '';
  const why=rnCheck(p),end=p.contractEnd??state.year,left=end-state.year+1;
  return '<section class="fx-month rn-box"><header><span>Renovação</span><small>'+(left<=1?'Último ano de contrato':'Faltam '+left+' épocas')+'</small></header><div class="rn-row"><p>'+
    (why?esc(why):'Podes propor um contrato novo a qualquer altura: o empresário diz o que pede e respondes com salário, duração, prémio e estatuto.')+'</p>'+
    '<button class="primary" data-rn-open="'+p.id+'"'+(why?' disabled':'')+'>Renovar contrato</button></div></section>';
}
ppContractPage=function(p){
  const free=p.team===freeAgent,own=p.team===state.team,loan=activeLoan(p);
  const end=p.contractEnd??state.year,left=Math.max(0,end-state.year+1);
  const payTeam=loan?loan.parent:p.team;
  let total=0;try{total=squad(payTeam).filter(q=>!q.retired).reduce((s,q)=>s+(q.wage??0),0);}catch{}
  const pct=total&&p.wage?Math.round(p.wage/total*1000)/10:0;
  const roleTxt=p.ctRole&&TR_ROLE?.[p.ctRole]?TR_ROLE[p.ctRole]:null;
  const ct='<div class="ppx-col"><h4>Contrato</h4>'+(free?'<p class="fx-empty">Sem clube: pode assinar por quem quiser.</p>':
    '<div class="ppx-club">'+crestBadge(payTeam,26)+'<b>'+esc(club(payTeam))+'</b></div><small class="muted">Contrato profissional'+(loan?' · emprestado ao '+esc(club(loan.borrower)):'')+'</small>'+
    '<p class="ppx-wage">'+(p.wage?p.wage.toLocaleString('pt-PT')+' € por mês':'—')+'</p><small class="muted">'+(p.wage?(p.wage*12).toLocaleString('pt-PT')+' € por ano':'')+'</small>'+
    ppKV([['Expira','30/06/'+(end+1)],['Épocas restantes',String(left)],['Estatuto no plantel',esc(roleTxt??(typeof squadStatus==='function'?squadStatus(p):'—'))]])+
    '<div class="ppx-bar"><span style="width:'+Math.min(100,pct*3)+'%"></span></div><small class="muted">'+pct.toLocaleString('pt-PT')+'% do total de salários do clube</small>')+'</div>';
  const prem=[];
  if(p.goalBonus)prem.push([p.role==='GR'?'Jogo sem sofrer golos':'Por golo',cash(p.goalBonus)]);
  const deals=(p.dealLog??[]);const sign=deals.slice().reverse().find(d=>/prémio de assinatura/.test(d.text));
  if(sign){const m=sign.text.match(/prémio de assinatura ([^·]+)/);if(m)prem.push(['Prémio de assinatura (pago)',esc(m[1].trim())]);}
  const premios='<div class="ppx-col"><h4>Prémios</h4>'+(prem.length?ppKV(prem):'<p class="fx-empty">Sem prémios no contrato.</p>')+'</div>';
  const cl=[];
  if(p.releaseClause)cl.push(['Cláusula de rescisão',cash(p.releaseClause)]);
  if(p.sellOn?.pct)cl.push(['% da próxima venda',p.sellOn.pct+'% para o '+esc(club(p.sellOn.club))]);
  if(p.buyBack)cl.push(['Cláusula de recompra',esc(club(p.buyBack.club))+' · '+cash(p.buyBack.price)+' até 30/06/'+(p.buyBack.until+1)]);
  if(p.firstOption)cl.push(['Direito de preferência',esc(club(p.firstOption.club))+' · até 30/06/'+(p.firstOption.until+1)]);
  if(loan?.option)cl.push(['Opção de compra',esc(club(loan.optionFor??loan.borrower))+' · '+cash(loan.option)]);
  if(loan?.recall)cl.push(['Cláusula de regresso','O '+esc(club(loan.parent))+' pode chamá-lo de volta']);
  if(p.promise?.type==='renew')cl.push(['Renovação prometida','Até ao fim da época']);
  if(p.noRenew)cl.push(['Renovação','Disseste-lhe que não vai ter contrato novo']);
  const clausulas='<div class="ppx-col"><h4>Cláusulas</h4>'+(cl.length?ppKV(cl):'<p class="fx-empty">Sem cláusulas especiais.</p>')+'</div>';
  const dl=deals.slice().reverse();
  return ppRenewBox(p)+'<section class="fx-month ppx-sec"><header><span>Contrato</span><small>'+(own?'Jogador do teu plantel':'Informação pública')+'</small></header><div class="ppx-3">'+ct+premios+clausulas+'</div></section>'+
    '<section class="fx-month"><header><span>Acordos e alterações</span><small>O que mudou no contrato</small></header>'+
    (dl.length?'<ul class="pp-deals">'+dl.map(d=>'<li><small>'+shortDate(d.day)+'</small> '+esc(d.text)+'</li>').join('')+'</ul>':'<p class="fx-empty">Sem alterações ao contrato.</p>')+'</section>';
};
function ppClubCells(id){const c=clubs[id];return '<td>'+crestBadge(id,18)+' '+esc(club(id))+'</td><td>'+esc(leagues[c?.group]??'')+'</td><td>'+(c?flagIcon(countries[c.country])+' '+esc(countries[c.country]??''):'')+'</td>';}
function ppAgentFeedback(p){
  const own=p.team===state.team,m=state.playerMood?.[p.id]??{};
  let h='';try{h=hapOf(p).tone;}catch{}
  if(own){
    if(p.promise?.type==='sell')return 'Prometeste vendê-lo no fim da época: espera que aceites uma proposta até ao fecho do mercado.';
    if(m.wantsOut)return p.name+' quer sair. Aceita propostas de clubes do mesmo nível ou maiores.';
    if(trStatus(p)==='lista'||trStatus(p)==='dispensavel')return 'Sabe que está à venda. Ouve propostas, sobretudo de clubes onde vá jogar.';
    if(h==='r')return 'Anda descontente: ouviria propostas de um clube onde jogasse mais.';
    if((p.age??25)>=31)return 'Está numa fase em que prefere estabilidade: só sairia por um bom contrato.';
    return 'Está bem no clube. Só um clube maior o faria pensar em sair.';
  }
  const u=typeof unsettledBy==='function'?unsettledBy(p):null;
  if(u?.asked)return p.name+' pediu para sair do '+club(p.team)+'. Está aberto a mudar para o teu clube.';
  if(u)return 'Desde a tua proposta, '+p.name+' anda a pensar no futuro.';
  const ls=trAiListing(p);if(ls)return 'O '+club(p.team)+' tem-no '+(ls.kind==='emprest'?'disponível para empréstimo':'na lista')+' ('+ls.why.toLowerCase()+').';
  return 'De momento não há informação sobre o interesse dele em mudar de clube.';
}
function ppTransferPage(p){
  const own=p.team===state.team,v=price(p),loan=activeLoan(p),free=p.team===freeAgent;
  const lo=Math.round(v*.85/1000),hi=Math.round(v*1.25/1000);
  let sit='Sem estatuto definido';
  if(own)sit=TR_STATUS[trStatus(p)]??'Sem estatuto definido';else if(free)sit='Sem clube';else{const ls=trAiListing(p);if(ls)sit=ls.kind==='emprest'?'Disponível para empréstimo':'Na lista · '+ls.why;}
  const emp=loan?(loan.borrower===p.team?'Por empréstimo do '+esc(club(loan.parent)):'Emprestado ao '+esc(club(loan.borrower))):(own&&trStatus(p)==='emprest'?'Na lista de empréstimo':'Indefinido');
  const head='<section class="fx-month ppx-sec"><header><span>Informação da transferência</span><small>'+(free?'Sem clube':'Vinculado ao '+esc(club(loan?loan.parent:p.team)))+'</small></header><div class="ppx-tiles">'+
    '<div><small>Valor estimado</small><b class="pp-gold">'+lo.toLocaleString('pt-PT')+' – '+hi.toLocaleString('pt-PT')+' mil €</b></div><div><small>Situação de transferência</small><b>'+esc(sit)+'</b></div><div><small>Empréstimo</small><b>'+emp+'</b></div></div></section>';
  // clubes interessados
  const props=[];
  if(own){
    for(const o of ofIn().filter(o=>o.pid===p.id&&(o.status==='open'||o.status==='final')))props.push('<tr>'+ppClubCells(o.suitor)+'<td>Transferência</td><td>'+cash(o.fee)+(o.pay&&o.pay!=='now'?' · '+TR_PAY[o.pay].toLowerCase():'')+'</td><td>'+shortDate(o.day)+'</td></tr>');
    for(const o of lnOffers().filter(o=>o.pid===p.id&&o.status==='open'))props.push('<tr>'+ppClubCells(o.borrower)+'<td>Empréstimo</td><td>'+o.share+'% do salário</td><td>'+shortDate(o.day)+'</td></tr>');
  }else for(const o of (typeof ofOut==='function'?ofOut():[]).filter(o=>o.pid===p.id&&o.open))props.push('<tr>'+ppClubCells(state.team)+'<td>Transferência (tua)</td><td>'+cash(o.fee??0)+'</td><td>'+shortDate(o.day)+'</td></tr>');
  const seen=new Set();
  const act=[];
  for(const it of (state.interest??[]).filter(i=>i.pid===p.id&&!['closed','offer'].includes(i.stage))){seen.add(it.suitor);act.push('<tr>'+ppClubCells(it.suitor)+'<td>Transferência</td><td>'+(it.stage==='listen'?'Vai fazer proposta: disseste que ouves propostas':'Pediu informações ao clube')+'</td></tr>');}
  for(const o of ofIn().filter(o=>o.pid===p.id&&(o.status==='open'||o.status==='final')))seen.add(o.suitor);
  const talk=[];
  let list=[];try{list=interestedClubs(p,v);}catch{}
  for(const x of list){if(talk.length>=5)break;if(seen.has(x.c.id))continue;seen.add(x.c.id);talk.push('<tr>'+ppClubCells(x.c.id)+'<td>Transferência</td><td>'+esc(x.w.why)+'</td></tr>');}
  const tbl=(head,rows,empty)=>rows.length?'<div class="scroll"><table class="fx-table ppx-tbl"><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>':'<p class="fx-empty">'+empty+'</p>';
  const interest='<section class="fx-month ppx-sec"><header><span>Clubes interessados</span><small>Quem anda atrás dele e porquê</small></header>'+
    '<h5 class="ppx-h">Propostas</h5>'+tbl(['Clube','Liga','País','Tipo','Valor','Data'],props,'Nenhuma.')+
    '<h5 class="ppx-h">Interesse ativo</h5>'+tbl(['Clube','Liga','País','Tipo','Situação'],act,'—')+
    '<h5 class="ppx-h">Interesse falado'+(talk.length?' ('+talk.length+')':'')+'</h5>'+tbl(['Clube','Liga','País','Tipo','Razão'],talk,'Nenhum clube anda a observá-lo de momento.')+'</section>';
  // coluna da direita
  let side='<section class="fx-month ppx-agent"><header><span>Feedback do empresário</span></header><p>'+esc(ppAgentFeedback(p))+'</p></section>';
  const extra=[];
  try{
    if(typeof bbActive==='function'&&bbActive(p))extra.push('<section class="fx-month bb-box"><header><span>Cláusula de recompra</span><small>Até 30/06/'+(p.buyBack.until+1)+'</small></header><div class="rn-row"><p>Podes recomprá-lo ao '+esc(club(p.team))+' por '+cash(p.buyBack.price)+'.</p><button class="primary" data-bb-buy="'+p.id+'">Ativar recompra</button></div></section>');
    const l=typeof curLoan==='function'?curLoan(p.id):null;
    if(l&&l.option&&l.borrower===state.team&&l.optionFor===state.team)extra.push('<section class="fx-month bb-box"><header><span>Opção de compra</span></header><div class="rn-row"><p>Podes comprá-lo ao '+esc(club(l.parent))+' por '+cash(l.option)+'.</p><button class="primary" data-opt-buy="'+p.id+'">Exercer opção</button></div></section>');
    if(l&&l.recall&&l.parent===state.team)extra.push('<section class="fx-month bb-box"><header><span>Cláusula de regresso</span></header><div class="rn-row"><p>Emprestado ao '+esc(club(l.borrower))+'.</p><button data-ln-recall="'+p.id+'">Chamar de volta</button></div></section>');
  }catch{}
  if(own){
    side+=trMarketPanel(p)+(typeof canLoan==='function'&&canLoan(p)&&!loan?'<section class="fx-month ppx-agent"><header><span>Empréstimo</span></header><p>Emprestar '+esc(p.name)+' a outro clube até ao fim da época.</p><button data-act="loan-open" data-id="'+p.id+'">Emprestar</button></section>':'');
  }else if(!free&&p.team>=0){
    // «Fazer proposta», «Pedir empréstimo» e «Guardar como alvo» já estão no topo da página
    try{side+=trScoutPanel(p)??'';}catch{}
  }else if(free){side+='<section class="fx-month ppx-agent"><header><span>Ações</span></header><button class="primary" data-act="buy" data-id="'+p.id+'">Contratar</button></section>';}
  return '<div class="ppx-wrap"><div class="ppx-main">'+head+interest+'</div><aside class="ppx-side">'+extra.join('')+side+'</aside></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.32 · Perfil: Contrato e Transferência ===== */
.ppx-3{display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:0}
.ppx-col{padding:6px 16px;border-left:1px solid #ffffff12}.ppx-col:first-child{border-left:none;padding-left:4px}
.ppx-col h4{margin:0 0 8px;color:#ffd56e;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase}
.ppx-club{display:flex;align-items:center;gap:8px;font-size:1.05rem}
.ppx-wage{margin:10px 0 0;font-size:1.25rem;font-weight:800}
.ppx-kv{display:flex;flex-direction:column;gap:6px;margin-top:10px}
.ppx-kv div{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #ffffff0d;padding-bottom:4px}
.ppx-kv span{color:#aab3c5;font-size:.85rem}.ppx-kv b{font-size:.88rem;text-align:right}
.ppx-bar{height:6px;border-radius:4px;background:#ffffff14;margin:12px 0 4px;overflow:hidden}.ppx-bar span{display:block;height:100%;background:#ffd56e}
.ppx-wrap{display:grid;grid-template-columns:1fr 360px;gap:14px;align-items:start}
.ppx-side{display:flex;flex-direction:column;gap:12px}
.ppx-main,.ppx-side{min-width:0}
.ppx-side .tn-grid{grid-template-columns:1fr!important}
.ppx-side .fx-switch{flex-wrap:wrap}
.ppx-side .tr-mk-body,.ppx-side section{overflow:hidden}
.ppx-side input,.ppx-side select{max-width:100%;box-sizing:border-box}
.ppx-tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.ppx-tiles div{display:flex;flex-direction:column;gap:4px}.ppx-tiles small{color:#aab3c5;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase}
.ppx-tbl td{white-space:normal;vertical-align:middle}.ppx-tbl td:first-child{white-space:nowrap}
.ppx-h{margin:14px 0 6px;color:#e9edf5;font-size:.82rem;letter-spacing:.06em;text-transform:uppercase}
.ppx-agent p{margin:0 0 10px;color:#d6dbe6}
.ppx-acts{display:flex;gap:8px;flex-wrap:wrap}
@media (max-width:1100px){.ppx-3{grid-template-columns:1fr}.ppx-col{border-left:none;padding-left:4px}.ppx-wrap{grid-template-columns:1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
