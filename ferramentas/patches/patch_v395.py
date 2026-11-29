"""V3.95 · Ligar o resto do jogo ao novo mercado:
- «Fazer proposta» no perfil abre a negociação por cima do perfil (não salta para o Mercado);
- pedido de empréstimo volta a aparecer no Mercado;
- «Propor venda» passa a «Pôr à venda» e abre o separador Contrato do jogador (estado, preço e regra);
- renovar contrato respeita pré-contratos e sobe o salário (5%);
- rumores: «Não está à venda» dá 30 dias sem propostas; «Ouvir propostas» marca o jogador como Disponível;
- etiquetas Na lista / Intransferível / Quer sair / Acordo junto aos nomes nas tabelas (Plantel, fichas dos clubes);
- Finanças › Resumo mostra os orçamentos da época."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

n = html.count(">Propor venda<")
if n < 2:
    raise SystemExit(f"[venda] esperava pelo menos 2, encontrei {n}")
html = html.replace(">Propor venda<", ">Pôr à venda<")
html = html.replace(">Propor venda'+'<", ">Pôr à venda'+'<")
once("return '<div class=\"fx-page fin-page\">'+hero+body+'</div>';",
     "return '<div class=\"fx-page fin-page\">'+hero+(finView==='resumo'?trBudgetBox():'')+body+'</div>';", "finbudget")

JS = r"""
// ===== V3.95 · Ligações ao novo mercado =====
window.addEventListener('click',e=>{
  if(!state||state.match)return;
  const b=e.target.closest?.('[data-act="buy"],[data-act="sell"]');if(!b)return;
  const p=state.players[Number(b.dataset.id)];if(!p)return;
  if(b.dataset.act==='buy'){e.preventDefault();e.stopImmediatePropagation();if(b.disabled)return;trStart(p);return;}
  if(b.dataset.act==='sell'&&p.team===state.team){e.preventDefault();e.stopImmediatePropagation();
    playerPageId=p.id;playerPageTab='contract';prematchOpen=false;render();
    setTimeout(()=>{document.querySelector('.tr-mk')?.scrollIntoView({block:'start',behavior:'smooth'});},60);
    message('Escolhe o estado de '+p.name+' (por exemplo «Na lista de transferências») e o preço pedido. As propostas chegam a Mercado › Propostas.');}
},true);
// pedido de empréstimo visível em qualquer separador do Mercado
market=(prev=>function(){
  let html=prev();
  if(loanCandidate!=null&&mkView()!=='loans'){const lp=loanProposal();if(lp)html=html.replace('<nav class="mk-nav"',lp+'<nav class="mk-nav"');}
  return html;
})(market);
// renovação: pré-contratos e salário
renewContract=(prev=>function(id,years){
  const p=state.players[id];
  if(p&&p.preAgreed!=null&&owningClub(p.preAgreed)!==owningClub(state.team))return message(p.name+' já assinou pré-contrato com o '+club(p.preAgreed)+'. Não é possível renovar.');
  const before=p?.contractEnd;prev(id,years);
  if(p&&p.contractEnd!==before&&p.wage){const old=p.wage;p.wage=Math.round(p.wage*1.05/50)*50;(p.dealLog??=[]).push({day:state.today,text:'Renovou até '+(p.contractEnd+1)+' · salário '+old.toLocaleString('pt-PT')+' → '+p.wage.toLocaleString('pt-PT')+' €'});}
})(renewContract);
newsAnswer=(prev=>function(id,key){
  const n=(state.dailyNews??[]).find(x=>x.id===id),p=state.players[n?.pid];
  if(n&&p&&key==='renew'&&!n.answered&&p.preAgreed!=null&&owningClub(p.preAgreed)!==owningClub(state.team)){n.answered=p.name+' já assinou pré-contrato com o '+club(p.preAgreed)+'.';return commit();}
  const wage=p?.wage,end=p?.contractEnd;
  prev(id,key);
  if(!p||p.team!==state.team)return;
  if(key==='renew'&&p.contractEnd!==end&&wage){p.wage=Math.round(wage*1.05/50)*50;(p.dealLog??=[]).push({day:state.today,text:'Renovou até '+(p.contractEnd+1)+' · salário '+wage.toLocaleString('pt-PT')+' → '+p.wage.toLocaleString('pt-PT')+' €'});}
  if(key==='keep'){p.handsOff=Math.max(p.handsOff??0,state.today+30*DAY);}
  if(key==='listen'&&!p.tStatus){p.tStatus='disp';}
})(newsAnswer);
// etiquetas nas tabelas (Plantel, fichas de clubes, listas)
function mkTagFor(p,listMap){
  if(!p)return '';
  if(p.team===state.team){
    const m=state.playerMood?.[p.id];
    const t=[];
    if(p.tStatus&&p.tStatus!=='none'&&p.tStatus!=='disp')t.push(['mk-'+(p.tStatus==='intrans'?'livre':p.tStatus==='emprest'?'emprest':'lista'),{lista:'Na lista',emprest:'Empréstimo',dispensavel:'Dispensável',intrans:'Intransferível'}[p.tStatus]]);
    if(m?.wantsOut)t.push(['mk-out','Quer sair']);
    if(p.preAgreed!=null)t.push(['mk-fim','Sai no fim da época']);
    return t.map(([c,l])=>'<span class="mk-st mk-tag '+c+'">'+l+'</span>').join('');
  }
  const l=listMap.get(p.id);
  return l?'<span class="mk-st mk-tag '+(l.kind==='lista'?'mk-lista':'mk-emprest')+'" title="'+esc(l.why)+'">'+(l.kind==='lista'?'Na lista':'Empréstimo')+'</span>':'';
}
renderView=(prev=>function(){
  prev();
  try{
    if(!state||state.match||titleOpen)return;
    const app=document.getElementById('app');if(!app||app.querySelector('.mk-page'))return;
    const links=[...app.querySelectorAll('table [data-player], .pc-grid [data-player]')];if(!links.length)return;
    const listMap=new Map(trAiListedAll().map(x=>[x.p.id,x]));
    for(const a of links){if(a.nextElementSibling?.classList?.contains('mk-tag'))continue;const t=mkTagFor(state.players[Number(a.dataset.player)],listMap);if(t)a.insertAdjacentHTML('afterend',' '+t);}
  }catch(e){console.error(e);}
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.95 ===== */
.mk-tag{font-size:.66rem;padding:1px 7px;margin-left:4px;vertical-align:middle}
.fin-page .mk-budget{margin:0}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
