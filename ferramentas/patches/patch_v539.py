"""V5.39 · Propostas respondidas na própria mensagem; sai o separador «Propostas» do Mercado (pedido do utilizador).
- Mensagem de proposta por um jogador teu (`ofLink`, aberta): mostra o cartão da proposta (clube, valor, interesse do
  jogador, prestações/extras, cláusula de recompra e direito de preferência) com «Aceitar a venda», «Pedir mais…» e
  «Recusar». «Pedir mais…» abre uma janela por cima (`#of39Ov`) com o valor a pedir (usa `ofCounter` como antes).
- Pedido de empréstimo (`lnLink`, aberto): condições, interesse do jogador e «Aceitar o empréstimo» / «Recusar».
- Mercado: sai o separador «Propostas» (`MK_VIEWS`); as tuas propostas a outros clubes («Enviadas») passam para o fim da
  «Lista de alvos» (`mkTargets`). Botões antigos que abriam Mercado › Propostas (tarefa «N propostas…», «Ver propostas»,
  «Ver pedidos») abrem agora a mensagem da proposta."""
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
// ===== V5.39 · Propostas respondidas na própria mensagem =====
{const i=MK_VIEWS.findIndex(([k])=>k==='offers');if(i>=0)MK_VIEWS.splice(i,1);}
mkView=(prev=>function(){if(marketView==='offers'||marketView==='loans')marketView='targets';return prev();})(mkView);
let OF39=null;
// cartão da proposta (o mesmo do antigo Mercado › Propostas), sem o «Pedir» escrito: vai para a janela
function of39Card(o){
  const sv=ofView;ofView='in';let h='';
  try{h=marketOffers();}finally{ofView=sv;}
  const tpl=document.createElement('template');tpl.innerHTML=h;
  const card=tpl.content.querySelector('[data-of="accept"][data-id="'+o.id+'"]')?.closest('.of-card');
  if(!card)return '';
  card.querySelector('#ofT'+o.id)?.closest('label')?.remove();
  const c=card.querySelector('[data-of="counter"]');
  if(c){const b=document.createElement('button');b.type='button';b.dataset.of39Ask=String(o.id);b.textContent=o.status==='final'?'Pedir mais… (arriscado)':'Pedir mais…';c.replaceWith(b);}
  card.querySelector('[data-of="refuse"]')?.setAttribute('type','button');
  return '<div class="of39">'+card.outerHTML+'</div>';
}
function ln39Box(o){
  const p=state.players[o.pid];if(!p)return '';
  return '<div class="of39 ln39"><p class="ln39-c"><span>Salário pago por eles: <b>'+o.share+'%</b></span><span>Papel prometido: <b>'+(o.starter?'Titular':'Rodar')+'</b></span>'+(o.option?'<span>Opção de compra: <b>'+cash(o.option)+'</b></span>':'')+'<span>Regressa a 30/06/'+(state.year+1)+'</span></p>'+
    '<div class="ln39-i">'+lnInterestHtml(o)+'</div>'+
    '<div class="news-actions"><button type="button" class="primary" data-ln-accept="'+o.id+'">Aceitar o empréstimo</button><button type="button" data-ln-refuse="'+o.id+'">Recusar</button></div></div>';
}
newsButtons=(prev=>function(n){
  try{
    if(n?.ofLink){const o=ofFor(n);if(o&&(o.status==='open'||o.status==='final')&&state.players[o.pid]?.team===state.team){const h=of39Card(o);if(h)return h;}}
    if(n?.lnLink){const o=lnFor(n);if(o&&o.status==='open'&&state.players[o.pid]?.team===state.team)return ln39Box(o);}
  }catch(e){console.error(e);}
  return prev(n);
})(newsButtons);
// janela «Pedir mais»
function of39Modal(){
  const o=OF39!=null?ofIn().find(x=>x.id===OF39):null,p=o&&state.players[o.pid];
  if(!o||!p||!(o.status==='open'||o.status==='final')){OF39=null;return '';}
  const target=Math.max(p.askPrice??0,trRound(o.fee*1.2));
  return '<div id="of39Ov" role="dialog" aria-modal="true" aria-label="Pedir mais"><div class="of39-box">'+
    '<header>'+crestBadge(o.suitor,34)+'<div><small>Proposta do '+esc(club(o.suitor))+'</small><h3>Pedir mais por '+esc(p.name)+'</h3></div><button type="button" class="of39-x" data-of39-x aria-label="Fechar">×</button></header>'+
    '<div class="of39-rows"><div><small>Proposta atual</small><b>'+cash(o.fee)+'</b></div><div><small>Valor de mercado</small><b>'+cash(price(p))+'</b></div>'+(p.askPrice?'<div><small>Preço que pedes</small><b>'+cash(p.askPrice)+'</b></div>':'')+'</div>'+
    '<label class="of39-in">Valor a pedir <input type="number" step="250" min="0" id="ofT'+o.id+'" value="'+target+'"></label>'+
    '<p class="of39-help">'+(o.status==='final'?'É uma proposta final: se pedires mais, o clube retira-se.':'Se o clube puder pagar, aceita. Se pedires demais, pode fazer uma proposta final mais baixa ou desistir.')+'</p>'+
    '<div class="of39-act"><button type="button" class="primary" data-of="counter" data-id="'+o.id+'">Pedir</button><button type="button" data-of39-x>Cancelar</button></div></div></div>';
}
renderView=(prev=>function(){
  prev();
  try{document.getElementById('of39Ov')?.remove();if(OF39!=null&&state&&!state.match){const h=of39Modal();if(h)document.body.insertAdjacentHTML('beforeend',h);}}catch(e){console.error(e);}
})(renderView);
// abrir a mensagem de uma proposta (em vez do antigo Mercado › Propostas)
function of39GoInbox(){
  let n=null;
  try{for(const o of ofOpenIn()){n=ibOfferNews(o);if(n)break;}}catch{}
  if(!n)try{n=[...(state.dailyNews??[])].reverse().find(x=>x.lnLink&&lnFor(x)?.status==='open')??null;}catch{}
  tab=tabs[0];playerPageId=null;newsFilter='all';
  if(n){ibSel='n'+n.id;ibUserPick=true;}else{ibSel=null;ibUserPick=false;}
  render();scrollTo(0,0);
}
window.addEventListener('click',e=>{
  if(typeof state==='undefined'||!state)return;
  const t=e.target;
  const ask=t.closest?.('[data-of39-ask]');
  if(ask){e.preventDefault();e.stopImmediatePropagation();OF39=Number(ask.dataset.of39Ask);render();return;}
  if(t.closest?.('[data-of39-x]')||t.id==='of39Ov'){e.preventDefault();e.stopImmediatePropagation();OF39=null;render();return;}
  if(t.closest?.('#of39Ov [data-of="counter"]')){OF39=null;return;} // o pedido segue para o tratamento de sempre
  if(t.closest?.('[data-open-offers],[data-act="open-pending"][data-view="offers"],[data-mk="offers"],[data-mk="loans"]')){e.preventDefault();e.stopImmediatePropagation();of39GoInbox();}
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&OF39!=null){OF39=null;render();}});
portalTasks=(prev=>function(){
  const rows=prev();
  try{for(const r of rows)if(r.target==='offers')r.due='Responde na mensagem da proposta';}catch{}
  return rows;
})(portalTasks);
// Lista de alvos: as tuas propostas a outros clubes (antes «Propostas › Enviadas»)
mkTargets=(prev=>function(){
  let h=prev();
  try{
    const outList=ofOut().slice().reverse().slice(0,25);
    h+='<section class="fx-month of-sec"><header><span>As tuas propostas</span><small>Propostas que fizeste a outros clubes</small></header>'+
      (outList.length?'<div class="of-list">'+outList.map(o=>{const p=state.players[o.pid];return p?'<div class="of-card"><div class="of-top">'+crestBadge(o.seller,30)+'<div><b>'+esc(club(o.seller))+'</b><small>por '+playerLink(p)+' · '+shortDate(o.day)+'</small></div><div class="of-fee"><b>'+cash(o.fee??0)+'</b></div><span class="of-st">'+esc(o.status)+'</span></div><p class="of-log">'+o.log.map(esc).join(' → ')+'</p>'+
        (o.open?'<div class="of-act"><button data-act="buy" data-id="'+p.id+'">Continuar a negociar</button></div>':'')+'</div>':'';}).join('')+'</div>':'<p class="fx-empty">Ainda não fizeste propostas.</p>')+'</section>';
  }catch(e){console.error(e);}
  return h;
})(mkTargets);
"""

CSS = r"""
/* ===== V5.39 · Propostas na mensagem ===== */
.of39{margin-top:12px}
.of39 .of-card{margin:0}
.ln39{padding:12px 14px;border-radius:10px;background:rgba(0,0,0,.22);border:1px solid rgba(255,255,255,.08)}
.ln39-c{display:flex;flex-wrap:wrap;gap:6px 18px;margin:0 0 8px;color:#c5ccd8}
.ln39-c b{color:#fff}
.ln39-i{margin-bottom:6px}
#of39Ov{position:fixed;inset:0;z-index:95;display:grid;place-items:center;background:rgba(3,6,12,.72)}
.of39-box{width:min(520px,92vw);padding:18px 20px;border-radius:14px;background:#111827;border:1px solid rgba(255,213,110,.35);box-shadow:0 24px 70px rgba(0,0,0,.6)}
.of39-box header{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.of39-box header small{color:#ffd56e;text-transform:uppercase;letter-spacing:.08em;font-size:.7rem;font-weight:800}
.of39-box h3{margin:2px 0 0;font-size:1.15rem}
.of39-x{margin-left:auto;width:34px;height:34px;border-radius:50%;border:1px solid rgba(255,255,255,.2);background:transparent;color:#e8ecf3;font-size:1.2rem;cursor:pointer}
.of39-rows{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px}
.of39-rows div{padding:8px 10px;border-radius:8px;background:rgba(255,255,255,.05)}
.of39-rows small{display:block;color:#9aa4b2;font-size:.72rem}
.of39-rows b{font-size:1.05rem}
.of39-in{display:flex;align-items:center;gap:10px;font-weight:700}
.of39-in input{flex:1;padding:8px 10px;font-size:1.05rem}
.of39-help{margin:10px 0 14px;color:#c5ccd8;font-size:.85rem}
.of39-act{display:flex;gap:8px;justify-content:flex-end}
"""

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
