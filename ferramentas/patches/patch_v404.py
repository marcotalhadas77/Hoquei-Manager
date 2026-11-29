"""V4.04 · Empréstimos sem separador próprio:
- «Pedir» / «Pedir empréstimo» / «Emprestar» abrem uma janela por cima do ecrã (como a proposta de compra):
  pedir emprestado (o clube responde logo, com o motivo) ou emprestar a um clube escolhido;
- sai o separador Mercado › Empréstimos:
  pedidos dos clubes pelos teus jogadores → Mercado › Propostas;
  os teus emprestados, os que tens emprestados e o histórico → Mercado › O meu plantel no mercado
  (estado «Lista de empréstimo» = os clubes pedem-no; botão «Emprestar» em cada linha);
  jogadores para empréstimo noutros clubes → Procurar jogadores › Para empréstimo (botão «Pedir»)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("""if(n.lnLink)return '<div class="news-actions"><button data-mk="loans">Ver empréstimos</button></div>';""",
     """if(n.lnLink)return '<div class="news-actions"><button data-mk="offers">Ver pedidos</button></div>';""", "newsbtn")

JS = r"""
// ===== V4.04 · Empréstimos sem separador próprio =====
{const i=MK_VIEWS.findIndex(([k])=>k==='loans');if(i>=0)MK_VIEWS.splice(i,1);}
mkView=(prev=>function(){if(marketView==='loans')marketView='offers';return prev();})(mkView);
mkNav=(prev=>function(){
  const h=prev(),ln=lnOpen().length;if(!ln)return h;
  const tot=ofOpenIn().length+ln;
  return h.replace(/(data-mk="offers"[^>]*>Propostas)( <span class="of-n">\d+<\/span>)?/,'$1 <span class="of-n">'+tot+'</span>');
})(mkNav);
function lnCell(t){return crestBadge(t,18)+' '+esc(club(t))+' <small class="muted">'+esc(leagues[clubs[t].group]??'')+'</small>';}
function lnTbl(head,rows){return '<div class="scroll"><table class="fx-table mk-table"><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table></div>';}
function lnSec(title,sub,body){return '<section class="fx-month mk-sec ln-sec"><header><span>'+title+'</span><small>'+sub+'</small></header>'+body+'</section>';}
function lnMins(l){const p=state.players[l.player];return l.minutes??Math.max(0,(p.minutes??0)-(l.openingMinutes??0));}
// Propostas: pedidos de empréstimo dos clubes
function lnRequestsSec(){
  const offers=lnOpen();if(!offers.length)return '';
  return lnSec('Pedidos de empréstimo',offers.length+' à espera de resposta · prazo de 7 dias · o jogador volta no fim da época',lnTbl(['Jogador','Clube','Salário pago por eles','Papel prometido','Responde até',''],
    offers.map(o=>{const p=state.players[o.pid];return '<tr><td>'+playerLink(p)+'</td><td>'+lnCell(o.borrower)+'</td><td>'+o.share+'%</td><td>'+(o.starter?'<span class="mk-st mk-livre">Titular</span>':'<span class="mk-st mk-emprest">Rodar</span>')+'</td><td>'+shortDate(o.expires)+'</td>'+
      '<td><button class="mk-mini primary" data-ln-accept="'+o.id+'">Aceitar</button> <button class="mk-mini" data-ln-refuse="'+o.id+'">Recusar</button></td></tr>';}).join('')));
}
marketOffers=(prev=>function(){return lnRequestsSec()+prev();})(marketOffers);
// O meu plantel no mercado: empréstimos em curso e histórico
function lnSquadSecs(){
  const ret='30/06/'+(state.year+1);
  const out=(state.loans??[]).filter(l=>l.parent===state.team&&l.minutes===null);
  const inn=(state.loans??[]).filter(l=>l.borrower===state.team&&l.minutes===null);
  const past=(state.loans??[]).filter(l=>(l.parent===state.team||l.borrower===state.team)&&l.minutes!==null).slice().reverse().slice(0,20);
  let h='';
  if(out.length)h+=lnSec('Emprestados a outros clubes',out.length+' fora · regressam a '+ret,lnTbl(['Jogador','Posição','Idade','Clube','Salário pago por eles','Minutos lá'],
    out.map(l=>{const p=state.players[l.player];return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+lnCell(l.borrower)+'</td><td>'+l.share+'%</td><td>'+lnMins(l)+'</td></tr>';}).join('')));
  if(inn.length)h+=lnSec('Emprestados ao teu clube',inn.length+' jogadores · voltam aos clubes a '+ret,lnTbl(['Jogador','Posição','Idade','Clube de origem','Salário que pagas','Minutos cá'],
    inn.map(l=>{const p=state.players[l.player];return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+lnCell(l.parent)+'</td><td>'+l.share+'%</td><td>'+lnMins(l)+'</td></tr>';}).join('')));
  if(past.length)h+=lnSec('Histórico de empréstimos','Últimos '+past.length,lnTbl(['Época','Jogador','De','Para','Salário','Minutos'],
    past.map(l=>{const p=state.players[l.player];return '<tr><td>'+l.year+'/'+String(l.year+1).slice(-2)+'</td><td>'+playerLink(p)+'</td><td>'+lnCell(l.parent)+'</td><td>'+lnCell(l.borrower)+'</td><td>'+l.share+'%</td><td>'+l.minutes+'</td></tr>';}).join('')));
  return h;
}
mkSquad=(prev=>function(){
  let h=prev();
  h=h.replace('Na lista e dispensáveis recebem mais propostas','Na «Lista de empréstimo» os clubes mais pequenos do teu país pedem o jogador (os pedidos aparecem em Propostas); «Emprestar» escolhes tu o clube. Na lista e dispensáveis recebem mais propostas');
  return h+lnSquadSecs();
})(mkSquad);
// botão «Emprestar» nas linhas de O meu plantel no mercado
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||tab!=='Mercado'||marketView!=='squad')return;
    for(const b of document.querySelectorAll('.mk-page [data-mk-manage]')){
      const p=state.players[Number(b.dataset.mkManage)];if(!p||b.parentElement.querySelector('.ln-out'))continue;
      b.insertAdjacentHTML('beforebegin','<button class="mk-mini ln-out" data-act="loan-open" data-id="'+p.id+'"'+(canLoan(p)?'':' disabled title="Mercado fechado ou plantel curto nesta posição"')+'>Emprestar</button> ');
    }
  }catch(err){console.error(err);}
})(renderView);
// janela de empréstimo
let lnAsk=null;
function lnRoleText(p){
  const listed=trAiListing(p)?.kind==='emprest',rank=lnRank(p),gr=p.role==='GR';
  if(listed)return 'Está para empréstimo ('+esc(trAiListing(p).why.toLowerCase())+')';
  if(rank>=0&&rank<(gr?1:4))return 'Titular no clube';
  if(rank>=0&&rank<(gr?2:6))return 'Roda na equipa';
  return 'Joga pouco no clube';
}
function lnModal(){
  const a=lnAsk,p=state.players[a?.pid];if(!p)return '';
  const incoming=p.team!==state.team;
  const sel=(id,opts,cur)=>'<select id="'+id+'">'+opts.map(([k,l])=>'<option value="'+k+'"'+(String(cur)===String(k)?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select>';
  const head='<header>'+crestBadge(p.team,34)+'<div><small>'+(incoming?'Pedido de empréstimo':'Emprestar jogador')+'</small><b>'+playerLink(p)+'</b><span class="tn-sub">'+esc(club(p.team))+' · '+esc(roles[p.role]??'')+' · '+(p.age??'—')+' anos · salário '+(p.wage?p.wage.toLocaleString('pt-PT')+' €/mês':'—')+'</span></div><button class="tk-x" data-ln-m="close" aria-label="Fechar">×</button></header>';
  const msg=a.msg?'<p class="tn-msg '+(a.kind||'')+'">'+esc(a.msg)+'</p>':'';
  if(a.done)return '<div class="tk-overlay tn-overlay ln-overlay" role="dialog" aria-modal="true"><div class="tk-box tn-box">'+head+msg+'<div class="tk-actions"><button class="primary" data-ln-m="close">Fechar</button></div></div></div>';
  let body;
  if(incoming){
    const n=lnNeed(p);
    body='<div class="ln-facts"><div><small>No '+esc(club(p.team))+'</small><b>'+lnRoleText(p)+'</b></div><div><small>O clube exige</small><b>'+(n.no?'Não empresta':'Pagares pelo menos '+n.share+'% do salário')+'</b></div><div><small>Duração</small><b>Até 30/06/'+(state.year+1)+'</b></div></div>'+
      '<div class="tn-grid"><label>Salário que pagas'+sel('lnShare',[[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??(n.share??50))+'</label></div>'+
      '<div class="tk-actions"><button class="primary" data-ln-m="ask">Pedir empréstimo</button></div>';
  }else{
    const dest=clubs.filter(c=>owningClub(c.id)!==owningClub(state.team)&&!parentOf.has(c.id)&&c.country===clubs[state.team].country).sort((x,y)=>clubBase(y)-clubBase(x)||x.name.localeCompare(y.name,'pt'));
    body='<div class="tn-grid"><label>Clube'+sel('lnDest',dest.map(c=>[c.id,c.name+' · '+(leagues[c.group]??'')]),a.dest??dest[0]?.id)+'</label>'+
      '<label>Salário pago por eles'+sel('lnShare',[[0,'0%'],[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],a.share??50)+'</label></div>'+
      '<p class="tr-how">O clube só aceita se o jogador tiver lugar no plantel e for bom o suficiente para jogar lá. Também podes pôr o estado «Lista de empréstimo» e esperar que os clubes o peçam.</p>'+
      '<div class="tk-actions"><button class="primary" data-ln-m="lend">Propor empréstimo</button></div>';
  }
  return '<div class="tk-overlay tn-overlay ln-overlay" role="dialog" aria-modal="true"><div class="tk-box tn-box">'+head+msg+body+'</div></div>';
}
renderView=(prev=>function(){prev();document.body.querySelector('.ln-overlay')?.remove();if(state&&lnAsk&&!state.match){const d=document.createElement('div');d.innerHTML=lnModal();if(d.firstChild)document.body.append(d.firstChild);}})(renderView);
window.addEventListener('click',e=>{
  if(!state)return;
  const o=e.target.closest?.('[data-act="loan-open"]');
  if(o){e.preventDefault();e.stopImmediatePropagation();if(state.match||o.disabled)return;
    const p=state.players[Number(o.dataset.id)];if(!p)return;
    if(!windowOpen())return message('O mercado está fechado: empréstimos só na próxima janela.');
    if(!canLoan(p))return message(p.team===state.team?'Não podes emprestar '+p.name+' agora (plantel curto nesta posição).':'O '+club(p.team)+' não pode dispensar '+p.name+' agora.');
    lnAsk={pid:p.id};tnOpen=null;render();return;}
  const b=e.target.closest?.('[data-ln-m]');if(!b||!lnAsk)return;
  e.preventDefault();e.stopImmediatePropagation();
  const act=b.dataset.lnM,p=state.players[lnAsk.pid];
  if(act==='close'||!p){lnAsk=null;render();return;}
  const share=Number(document.getElementById('lnShare')?.value);
  lnAsk.share=share;
  if(!canLoan(p)){lnAsk.msg='O empréstimo já não é possível (mercado fechado ou plantel curto).';lnAsk.kind='bad';render();return;}
  if(act==='ask'){
    if(squad(state.team).length>=19){lnAsk.msg='O teu plantel já tem 19 jogadores: não há lugar para mais um.';lnAsk.kind='bad';render();return;}
    const n=lnNeed(p),parent=p.team;
    if(n.no){lnAsk.msg='O '+club(parent)+' recusou: '+p.name+' '+n.no+'.';lnAsk.kind='bad';lnAsk.done=true;render();return;}
    if(share<n.share){lnAsk.msg='O '+club(parent)+' recusou: quer que pagues pelo menos '+n.share+'% do salário.';lnAsk.kind='bad';render();return;}
    (state.loans??=[]).push({player:p.id,parent,borrower:state.team,share,year:state.year,openingMinutes:p.minutes,minutes:null});
    p.team=state.team;
    pushNews({kind:'transfer',mine:true,team:parent,pid:p.id,text:'Oficial: '+p.name+' chega por empréstimo do '+club(parent)+' até ao fim da época (pagas '+share+'% do salário).'});
    lnAsk.msg='Aceite! '+p.name+' chega por empréstimo do '+club(parent)+' até 30/06/'+(state.year+1)+'. Pagas '+share+'% do salário.';lnAsk.kind='ok';lnAsk.done=true;
    commit();return;
  }
  if(act==='lend'){
    const dest=Number(document.getElementById('lnDest')?.value);lnAsk.dest=dest;
    if(!clubs[dest])return;
    const f=lnFit(p,dest);
    let why=null;
    if(squad(dest).length>=19)why='já tem o plantel completo';
    else if(!f.ok)why='acha que '+p.name+' não teria lugar na equipa';
    else if(share>50&&(state.finances?.[dest]?.balance??0)<12000)why='não tem dinheiro para pagar '+share+'% do salário';
    else if(share>=75&&!f.starter)why='não paga tanto por um jogador que vai rodar';
    if(why){lnAsk.msg='O '+club(dest)+' recusou: '+why+'.';lnAsk.kind='bad';render();return;}
    lnDo(p,dest,share);
    pushNews({kind:'transfer',mine:true,team:dest,pid:p.id,text:'Oficial: '+p.name+' vai emprestado ao '+club(dest)+' até ao fim da época ('+share+'% do salário pago por eles).'});
    lnAsk.msg='Aceite! '+p.name+' vai emprestado ao '+club(dest)+' até 30/06/'+(state.year+1)+' e '+(f.starter?'deve ser titular lá':'vai rodar lá')+'.';lnAsk.kind='ok';lnAsk.done=true;
    commit();return;
  }
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.04 · janela de empréstimo ===== */
.ln-facts{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:10px 0}
.ln-facts div{background:#ffffff08;border:1px solid #ffffff14;border-radius:10px;padding:8px 10px;display:flex;flex-direction:column;gap:2px}
.ln-facts small{color:var(--muted);font-size:.72rem}
.tn-msg.ok{color:#7be0a0}.tn-msg.bad{color:#ff8f8f}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
