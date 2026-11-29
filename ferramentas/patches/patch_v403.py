"""V4.03 · Pedir empréstimos sem limite de idade:
- empréstimos (para emprestar e para pedir) deixam de ter limite de idade;
- os clubes da IA também põem para empréstimo jogadores mais velhos que jogam pouco;
- Mercado › Empréstimos ganha «Pedir emprestado» (jogadores que outros clubes emprestam, filtro por posição,
  botão Pedir); Procurar jogadores › Para empréstimo também tem o botão Pedir;
- o clube dono responde conforme a importância do jogador: titulares não saem, quem roda só com 100% do salário pago,
  quem está para empréstimo basta 25%; o plantel não pode passar dos 19."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("p.age<=23&&p.lastMove!==state.year&&", "p.lastMove!==state.year&&", "canLoan")
once("p.team===state.team&&p.age<=23&&!activeLoan(p)", "p.team===state.team&&!activeLoan(p)", "lnEligible")
once("'Até 23 anos · '", "'Todo o plantel · '", "sub")
once("Não tens jogadores com idade para emprestar (até 23 anos).", "Não tens jogadores que possas emprestar.", "empty")

JS = r"""
// ===== V4.03 · Pedir emprestado =====
// a IA também empresta jogadores mais velhos que jogam pouco
trAiListing=(prev=>function(p,sameIn){
  const l=prev(p,sameIn);if(l)return l;
  if(!p||!isTransferable(p)||p.team===freeAgent||!clubs[p.team]||owningClub(p.team)===owningClub(state.team)||p.preAgreed!=null||p.lastMove===state.year||p.age<=21)return null;
  const same=sameIn??squad(p.team).filter(q=>!q.retired&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating);
  const rank=same.indexOf(p);
  if(rank>=(p.role==='GR'?2:7)&&trHash(p.id,state.year%97+23)<.35)return {kind:'emprest',why:'Joga pouco no clube'};
  return null;
})(trAiListing);
function lnRank(p){const same=squad(p.team).filter(q=>!q.retired&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating);return same.indexOf(p);}
function lnNeed(p){
  const listed=trAiListing(p)?.kind==='emprest',rank=lnRank(p),gr=p.role==='GR';
  if(!listed&&rank>=0&&rank<(gr?1:4))return {no:'é titular no '+club(p.team)+' e não sai'};
  return {share:listed?25:rank<(gr?2:6)?100:50};
}
confirmLoan=(prev=>function(){
  const p=state.players[loanCandidate??-1];
  if(!p||p.team===state.team||state.match||!canLoan(p))return prev();
  const share=Number(document.getElementById('loanSalary')?.value),parent=p.team;
  if(![0,25,50,75,100].includes(share))return;
  if(squad(state.team).length>=19)return message('O teu plantel já tem 19 jogadores: não há lugar para mais um.');
  const n=lnNeed(p);
  if(n.no)return message('O '+club(parent)+' recusou: '+p.name+' '+n.no+'.');
  if(share<n.share)return message('O '+club(parent)+' recusou: quer que pagues pelo menos '+n.share+'% do salário de '+p.name+'.');
  (state.loans??=[]).push({player:p.id,parent,borrower:state.team,share,year:state.year,openingMinutes:p.minutes,minutes:null});
  p.team=state.team;loanCandidate=null;
  pushNews({kind:'transfer',mine:true,team:parent,pid:p.id,text:'Oficial: '+p.name+' chega por empréstimo do '+club(parent)+' até ao fim da época (pagas '+share+'% do salário).'});
  commit(p.name+' chega por empréstimo do '+club(parent)+'.');
})(confirmLoan);
let lnPos='all';
function lnAskList(){
  return trAiListedAll().filter(x=>x.kind==='emprest'&&x.p.team!==state.team&&owningClub(x.p.team)!==owningClub(state.team)&&(lnPos==='all'||x.p.role===lnPos))
    .sort((a,b)=>b.p.rating-a.p.rating).slice(0,60);
}
loanView=(prev=>function(){
  const html=prev(),open=windowOpen();
  const list=lnAskList();
  const chip=(k,l)=>'<button data-ln-pos="'+k+'"'+(lnPos===k?' class="on"':'')+'>'+l+'</button>';
  const rows=list.map(({p,why})=>{const n=lnNeed(p),can=canLoan(p)&&!n.no;
    return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??'')+'</td><td>'+p.age+'</td><td>'+crestBadge(p.team,18)+' '+esc(club(p.team))+'</td><td>'+starRow(starsFromRating(p.rating))+'</td><td>'+potentialStars(p)+'</td><td>'+(p.gamesPlayed??0)+'</td>'+
      '<td><span class="mk-st mk-emprest">'+esc(why)+'</span></td><td>'+(p.wage?p.wage.toLocaleString('pt-PT')+' €':'—')+'</td><td>'+(n.share?'≥ '+n.share+'%':'—')+'</td>'+
      '<td><button class="mk-mini" data-act="loan-open" data-id="'+p.id+'"'+(can?'':' disabled')+'>Pedir</button></td></tr>';}).join('');
  const sec='<section class="fx-month mk-sec ln-sec"><header><span>Pedir emprestado</span><small>'+list.length+' jogadores que outros clubes emprestam · '+(open?'mercado aberto':'mercado fechado: só na próxima janela')+'</small></header>'+
    '<div class="tr-filters"><div class="fx-switch">'+chip('all','Todos')+chip('GR','GR')+chip('DefesaMedio','Defesa/Médio')+chip('Avancado','Avançado')+'</div></div>'+
    (list.length?'<div class="scroll"><table class="fx-table mk-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Potencial</th><th>Jogos</th><th>Motivo</th><th>Salário</th><th>Pagas</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>':'<p class="fx-empty">Nenhum jogador para empréstimo nesta posição.</p>')+
    '<p class="tr-how">Também podes pedir qualquer outro jogador pelo perfil dele (botão «Pedir empréstimo»). O clube dono decide: titulares não saem; quem roda só sai se pagares o salário todo; quem está para empréstimo basta 25%. O teu plantel não pode passar dos 19 jogadores.</p></section>';
  return html.replace('<p class="tr-how ln-how">',sec+'<p class="tr-how ln-how">');
})(loanView);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ln-pos]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();lnPos=b.dataset.lnPos;render();
},true);
// Procurar jogadores › Para empréstimo: botão Pedir em cada linha
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||tab!=='Mercado'||marketView!=='search'||mkF?.st!=='emprest')return;
    for(const tr of document.querySelectorAll('.mk-page table tbody tr')){
      const a=tr.querySelector('[data-player]');if(!a||tr.querySelector('.ln-ask'))continue;
      const p=state.players[Number(a.dataset.player)];if(!p||p.team===state.team)continue;
      const td=tr.lastElementChild;if(!td)continue;
      const can=canLoan(p)&&!lnNeed(p).no;
      td.insertAdjacentHTML('afterbegin','<button class="mk-mini ln-ask" data-act="loan-open" data-id="'+p.id+'"'+(can?'':' disabled')+'>Pedir</button> ');
    }
  }catch(err){console.error(err);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
