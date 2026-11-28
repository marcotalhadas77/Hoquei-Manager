"""V3.86 · Mercado › Todas as transferências: visual do jogo, emblemas, jogadores e clubes clicáveis, filtros
(Tudo · Portugal · A minha liga · O meu clube), época e tipo (compras/livres), resumo no topo."""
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
// ===== V3.86 · Todas as transferências =====
let trScope='all',trYear=null,trType='all',trLimit=150;
function trClub(id){
  if(id===freeAgent||!clubs[id])return '<span class="muted">Sem clube</span>';
  return '<button type="button" class="plink tr-club" data-act="club" data-id="'+id+'">'+crestBadge(id,20)+' '+esc(club(id))+'</button>';
}
function trPlayer(t){
  const p=state.players[t.player];
  if(p&&!p.retired)return playerLink(p);
  return esc(typeof t.playerName==='string'?t.playerName:p?.name??'—');
}
function allTransfers(){
  const all=state.transfers??[];
  const years=[...new Set(all.map(t=>t.year))].sort((a,b)=>b-a);
  if(trYear==null||!years.includes(trYear))trYear=years[0]??state.year;
  let myLeague=-1;try{myLeague=membership(state.groups,state.team);}catch{}
  const mine=id=>id!==freeAgent&&clubs[id]&&owningClub(id)===owningClub(state.team);
  const inPt=id=>id!==freeAgent&&clubs[id]?.country===0;
  const inLeague=id=>{try{return id!==freeAgent&&membership(state.groups,id)===myLeague;}catch{return false;}};
  const scopeOk=t=>trScope==='all'||(trScope==='pt'&&(inPt(t.seller)||inPt(t.buyer)))||(trScope==='liga'&&(inLeague(t.seller)||inLeague(t.buyer)))||(trScope==='meu'&&(mine(t.seller)||mine(t.buyer)));
  const typeOk=t=>trType==='all'||(trType==='buy'&&t.seller!==freeAgent&&t.fee>0)||(trType==='free'&&(t.seller===freeAgent||!t.fee));
  const list=all.filter(t=>t.year===trYear&&scopeOk(t)&&typeOk(t)).slice().reverse().sort((a,b)=>b.round-a.round);
  const spent=list.reduce((s,t)=>s+(t.fee||0),0),top=list.reduce((m,t)=>!m||(t.fee||0)>(m.fee||0)?t:m,null);
  const chip=(attr,val,cur,label)=>'<button type="button" data-'+attr+'="'+val+'"'+(cur===val?' class="on" aria-pressed="true"':'')+'>'+label+'</button>';
  const filters='<div class="tr-filters"><div class="fx-switch">'+chip('tr-scope','all',trScope,'Tudo')+chip('tr-scope','pt',trScope,'Portugal')+chip('tr-scope','liga',trScope,'A minha liga')+chip('tr-scope','meu',trScope,'O meu clube')+'</div>'+
    '<div class="fx-switch">'+chip('tr-type','all',trType,'Todas')+chip('tr-type','buy',trType,'Compras')+chip('tr-type','free',trType,'Livres')+'</div>'+
    '<label class="tr-year">Época <select data-tr-year>'+years.map(y=>'<option value="'+y+'"'+(y===trYear?' selected':'')+'>'+y+'/'+String(y+1).slice(-2)+'</option>').join('')+'</select></label></div>';
  const tiles='<div class="fx-tiles tr-tiles"><div class="fx-tile"><b>'+list.length+'</b><small>Transferências</small></div><div class="fx-tile"><b>'+cash(spent)+'</b><small>Valor total</small></div>'+
    '<div class="fx-tile"><b>'+(top&&top.fee?cash(top.fee):'—')+'</b><small>'+(top&&top.fee?'Maior: '+esc(typeof top.playerName==='string'?top.playerName:state.players[top.player]?.name??''):'Maior transferência')+'</small></div></div>';
  const shown=list.slice(0,trLimit);
  const rows=shown.map(t=>{const m=mine(t.seller)||mine(t.buyer);
    return '<tr'+(m?' class="mine"':'')+'><td>'+roundDate(t.round+1,t.year)+'</td><td>'+trPlayer(t)+'</td><td>'+trClub(t.seller)+'</td><td class="tr-arrow">→</td><td>'+trClub(t.buyer)+'</td><td class="tr-fee">'+(t.seller===freeAgent||!t.fee?'<span class="tr-free">Livre</span>':cash(t.fee))+'</td><td>'+t.years+(t.years===1?' época':' épocas')+'</td></tr>';}).join('');
  return '<section class="fx-month tr-sec"><header><span>Todas as transferências</span><small>Todos os clubes do jogo · clica num jogador ou num clube para abrir a ficha</small></header>'+filters+tiles+
    (list.length?'<div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Data</th><th>Jogador</th><th>Origem</th><th></th><th>Destino</th><th>Valor</th><th>Contrato</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
      (list.length>trLimit?'<div class="tr-more"><button type="button" data-tr-more>Mostrar mais ('+(list.length-trLimit)+')</button></div>':''):
      '<p class="fx-empty">Sem transferências com estes filtros.</p>')+'</section>';
}
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-tr-scope],[data-tr-type],[data-tr-more]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.trScope){trScope=t.dataset.trScope;trLimit=150;}
  if(t.dataset.trType){trType=t.dataset.trType;trLimit=150;}
  if(t.hasAttribute('data-tr-more'))trLimit+=150;
  render();
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.matches?.('[data-tr-year]'))return;
  trYear=Number(el.value);trLimit=150;render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.86 · transferências ===== */
.tr-filters{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:12px 16px 4px}
.tr-year{display:flex;align-items:center;gap:8px;margin-left:auto;font-size:.85rem;color:var(--muted)}
.tr-year select{padding:5px 10px;border-radius:8px}
.tr-tiles{padding:8px 16px}
.tr-club{display:inline-flex;align-items:center;gap:6px;font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-align:left}
.tr-club:hover{color:#ffd56e}
.tr-arrow{color:#ffd56e;text-align:center;width:24px}
.tr-fee{font-weight:700;white-space:nowrap}
.tr-free{color:#7be0a0;font-weight:700}
.tr-table tr.mine td{background:#ffd56e10}
.tr-more{display:flex;justify-content:center;padding:12px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
