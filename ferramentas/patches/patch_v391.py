"""V3.91 · Mercado › «Na lista (outros clubes)»: jogadores que os outros clubes põem à venda ou para empréstimo,
com motivo (excedentário, fim de contrato, clube sem dinheiro, pedido do jogador, jovem para rodar), filtros e proposta.
Jogadores listados ficam mais baratos e os clubes aceitam negociar. Qualquer clique pára os dias a correr sozinhos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# jogador listado: o clube vendedor pede menos e aceita negociar mesmo com clubes do mesmo nível
once("  if(p.contractEnd===state.year)a*=.75;\n  if(trBal(p.team)<0)a*=.8;",
     "  if(p.contractEnd===state.year)a*=.75;\n  if(trBal(p.team)<0)a*=.8;\n  {const ls=trAiListing(p);if(ls?.kind==='lista')a*=.8;}", "askListed")
once("if(refusesComparableClub(seller,state.team)&&v<ask*2)",
     "if(refusesComparableClub(seller,state.team)&&trAiListing(p)?.kind!=='lista'&&v<ask*2)", "listedComparable")

JS = r"""
// ===== V3.91 · Jogadores na lista dos outros clubes =====
let trListCache=null,trListKey='';
function trAiListing(p,sameIn){
  if(!p||!isTransferable(p)||p.team===freeAgent||!clubs[p.team]||owningClub(p.team)===owningClub(state.team)||p.preAgreed!=null||p.lastMove===state.year)return null;
  const team=p.team,same=sameIn??squad(team).filter(q=>!q.retired&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating);
  const rank=same.indexOf(p),gr=p.role==='GR';
  const r=trHash(p.id,state.year%97+11);
  if(trBal(team)<0&&rank>=0&&rank<3&&r<.5)return {kind:'lista',why:'O clube precisa de dinheiro'};
  if(p.age<=21&&rank>=(gr?2:7)&&p.rating>=45&&r<.45)return {kind:'emprest',why:'Jovem disponível para empréstimo'};
  if(p.age>=22&&rank>=(gr?2:8)&&same.length>=(gr?3:10))return {kind:'lista',why:'Excedentário no plantel'};
  if(p.contractEnd===state.year&&p.age>=30&&rank>=3&&r<.6)return {kind:'lista',why:'Último ano de contrato'};
  if(r<.035&&rank>=1)return {kind:'lista',why:'Pediu para sair'};
  return null;
}
function trAiListedAll(){
  const key=state.today+'|'+(state.transfers??[]).length;
  if(trListCache&&trListKey===key)return trListCache;
  const out=[],groups=new Map();
  for(const q of state.players){if(q.retired||q.team===freeAgent)continue;const k=q.team+(q.role==='GR'?'g':'s');if(!groups.has(k))groups.set(k,[]);groups.get(k).push(q);}
  for(const g of groups.values())g.sort((a,b)=>b.rating-a.rating);
  for(const p of state.players){if(p.retired||p.team===freeAgent)continue;const l=trAiListing(p,groups.get(p.team+(p.role==='GR'?'g':'s')));if(l)out.push({p,...l});}
  trListCache=out;trListKey=key;return out;
}
let trlScope='pt',trlPos='all',trlKind='lista',trlLimit=120;
function marketListed(){
  let rows=trAiListedAll();
  const me=trLeague(state.team);
  rows=rows.filter(x=>x.kind===trlKind);
  if(trlScope==='pt')rows=rows.filter(x=>clubs[x.p.team]?.country===0);
  if(trlScope==='liga')rows=rows.filter(x=>trLeague(x.p.team)===me);
  if(trlPos!=='all')rows=rows.filter(x=>trlPos==='GR'?x.p.role==='GR':trlPos==='DM'?x.p.role==='DefesaMedio':x.p.role==='Avancado');
  rows.sort((a,b)=>b.p.rating-a.p.rating);
  const chip=(attr,val,cur,label)=>'<button type="button" data-'+attr+'="'+val+'"'+(cur===val?' class="on" aria-pressed="true"':'')+'>'+label+'</button>';
  const canBuy=windowOpen()&&squad().length<22;
  const list=rows.slice(0,trlLimit).map(({p,why})=>{
    const ask=trSellerAsk(p);
    return '<tr><td>'+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td>'+(p.age??'—')+'</td><td>'+crestBadge(p.team,18)+' '+esc(club(p.team))+'</td><td>'+starRow(starsFromRating(p.rating))+'</td>'+
      '<td>'+cash(price(p))+'</td><td class="trl-ask">'+cash(ask)+'</td><td><span class="trl-why">'+esc(why)+'</span></td><td>'+contractLabel(p)+'</td>'+
      '<td><button data-act="buy" data-id="'+p.id+'"'+(canBuy?'':' disabled')+'>'+(trlKind==='emprest'?'Ver':'Fazer proposta')+'</button></td></tr>';
  }).join('');
  return '<section class="fx-month trl-sec"><header><span>Jogadores na lista de outros clubes</span><small>'+rows.length+' jogadores · os clubes aceitam negociar e pedem menos do que o normal</small></header>'+
    '<div class="tr-filters"><div class="fx-switch">'+chip('trl-kind','lista',trlKind,'À venda')+chip('trl-kind','emprest',trlKind,'Para empréstimo')+'</div>'+
    '<div class="fx-switch">'+chip('trl-scope','pt',trlScope,'Portugal')+chip('trl-scope','liga',trlScope,'A minha liga')+chip('trl-scope','all',trlScope,'Todos os países')+'</div>'+
    '<div class="fx-switch">'+chip('trl-pos','all',trlPos,'Todas as posições')+chip('trl-pos','GR',trlPos,'GR')+chip('trl-pos','DM',trlPos,'Defesas/Médios')+chip('trl-pos','AV',trlPos,'Avançados')+'</div></div>'+
    (list?'<div class="scroll"><table class="fx-table trl-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Idade</th><th>Clube</th><th>Nível</th><th>Valor</th><th>Pedem</th><th>Motivo</th><th>Contrato</th><th></th></tr></thead><tbody>'+list+'</tbody></table></div>'+
      (rows.length>trlLimit?'<div class="tr-more"><button data-trl-more>Mostrar mais ('+(rows.length-trlLimit)+')</button></div>':''):'<p class="fx-empty">Nenhum jogador com estes filtros.</p>')+
    (trlKind==='emprest'?'<p class="tr-how">Para pedir um jogador emprestado, abre o perfil dele e usa o botão de empréstimo.</p>':'')+'</section>';
}
// separador novo no Mercado
const trMarketNav=html=>html.replace(/(<button type="button" data-act="market-tab" data-view="free")/,'<button type="button" data-act="market-tab" data-view="listed" aria-current="'+(marketView==='listed')+'">Na lista (outros clubes)</button>$1');
market=(prev=>function(){
  const listed=marketView==='listed';
  if(listed)marketView='targets';
  let html=prev();
  if(listed){marketView='listed';html=html.replace(/<p class="tr-how">Para contratar[\s\S]*$/,'')+marketListed();
    html=html.replace(/aria-current="true"/g,'aria-current="false"');}
  return trMarketNav(html);
})(market);
document.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-trl-kind],[data-trl-scope],[data-trl-pos],[data-trl-more]');if(!b||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(b.dataset.trlKind){trlKind=b.dataset.trlKind;trlLimit=120;}
  if(b.dataset.trlScope){trlScope=b.dataset.trlScope;trlLimit=120;}
  if(b.dataset.trlPos){trlPos=b.dataset.trlPos;trlLimit=120;}
  if(b.hasAttribute('data-trl-more'))trlLimit+=120;
  render();
},true);
// no perfil de jogadores de outros clubes: etiqueta «Na lista» com o motivo
playerPage=(prev=>function(p){
  let html=prev(p);
  const l=p&&trAiListing(p);
  if(l)html=html.replace('</h2>',' <span class="tr-tag">'+(l.kind==='lista'?'Na lista do clube':'Para empréstimo')+' · '+esc(l.why)+'</span></h2>');
  return html;
})(playerPage);
// qualquer clique (fora do «Avançar dia») pára os dias a correr sozinhos
window.addEventListener('click',e=>{
  if(!ixRun)return;
  if(e.target.closest?.('#advanceDay'))return;
  clearTimeout(ixRun.timer);ixRun=null;try{ixRunLabel(false);}catch{}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.91 ===== */
.trl-why{font-size:.78rem;padding:2px 9px;border-radius:999px;background:#ffffff0d;color:#ffd56e;white-space:nowrap}
.trl-ask{font-weight:700;color:#7be0a0}
.trl-table td{vertical-align:middle}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
