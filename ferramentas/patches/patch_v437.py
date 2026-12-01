"""V4.37 · Painel Mercado do perfil com dois separadores, como no FM:
- «Situação de transferência»: Sem estado / Intransferível / Disponível / Na lista de transferências / Dispensável,
  Propostas e preço pedido;
- «Empréstimo»: Sem estatuto definido / Lista de empréstimo (com ✓), pedidos de empréstimo em aberto e o botão
  Emprestar. Pôr na lista de empréstimo tira-o da lista de transferências (um estado de cada vez)."""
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
// ===== V4.37 · Mercado com separadores Transferência / Empréstimo =====
let mkPTab='tr';
trMarketPanel=function(p){
  if(p.team!==state.team)return '';
  const st=trStatus(p),rule=p.offerRule||'none',loanListed=st==='emprest';
  const sw='<div class="fx-switch mkp-sw"><button data-mk-ptab="tr"'+(mkPTab==='tr'?' class="on" aria-pressed="true"':'')+'>Situação de transferência</button><button data-mk-ptab="ln"'+(mkPTab==='ln'?' class="on" aria-pressed="true"':'')+'>Empréstimo</button></div>';
  let body;
  if(mkPTab==='ln'){
    const reqs=(typeof lnOffers==='function'?lnOffers():[]).filter(o=>o.pid===p.id&&o.status==='open');
    const loan=activeLoan(p);
    body=ddHtml('Empréstimo',loanListed?'Lista de empréstimo':'Sem estatuto definido',[
        ['data-tr-status="'+(loanListed?'none':'none')+'" data-pid="'+p.id+'"','Sem estatuto definido',!loanListed],
        ['data-tr-status="emprest" data-pid="'+p.id+'"','Lista de empréstimo',loanListed]])+
      '<p class="tr-how">'+(loan?'Está emprestado ao '+esc(club(loan.borrower))+' até ao fim da época.':loanListed?'Os clubes interessados vão pedir o empréstimo: os pedidos chegam a Mercado › Propostas.':'Na lista de empréstimo, os clubes que precisam da posição dele pedem-no emprestado. (Sai da lista de transferências.)')+'</p>'+
      (reqs.length?'<p class="tr-how"><b>'+reqs.length+' pedido'+(reqs.length===1?'':'s')+' em aberto</b> em Mercado › Propostas.</p>':'')+
      (!loan&&typeof canLoan==='function'&&canLoan(p)?'<button data-act="loan-open" data-id="'+p.id+'">Emprestar a um clube</button>':'');
  }else{
    const trSt=loanListed?'none':st;
    const opts=Object.entries(TR_STATUS).filter(([k])=>k!=='emprest');
    body=ddHtml('Situação de transferência',TR_STATUS[trSt]??'Sem estado',opts.map(([k,l])=>['data-tr-status="'+k+'" data-pid="'+p.id+'"',l,trSt===k]))+
      ddHtml('Propostas',TR_RULES[rule]??TR_RULES.none,Object.entries(TR_RULES).map(([k,l])=>['data-tr-rule="'+k+'" data-pid="'+p.id+'"',l,rule===k]))+
      '<select id="trRule" hidden>'+Object.keys(TR_RULES).map(k=>'<option value="'+k+'"'+(rule===k?' selected':'')+'></option>').join('')+'</select>'+
      '<div class="dd-price"><label>Preço pedido (€)<input id="trAsk" type="number" min="0" step="250" value="'+(p.askPrice??'')+'" placeholder="'+trRound(price(p)*1.1)+'"></label><button data-tr-save="'+p.id+'">Guardar</button></div>'+
      '<p class="tr-how">Valor de mercado: '+cash(price(p))+'. Na lista e dispensáveis recebem mais propostas (mais baixas); intransferíveis quase nenhuma (muito altas).</p>';
  }
  return '<section class="fx-month tr-mk"><header><span>Mercado</span><small>Como o clube trata '+esc(p.name)+'</small></header><div class="tr-mk-body">'+sw+body+'</div></section>';
};
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-mk-ptab]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();mkPTab=t.dataset.mkPtab;render();
},true);
"""
# o botão «Emprestar» passa para o separador Empréstimo do painel Mercado
once("""side+=trMarketPanel(p)+(typeof canLoan==='function'&&canLoan(p)&&!loan?'<section class="fx-month ppx-agent"><header><span>Empréstimo</span></header><p>Emprestar '+esc(p.name)+' a outro clube até ao fim da época.</p><button data-act="loan-open" data-id="'+p.id+'">Emprestar</button></section>':'');""",
     "side+=trMarketPanel(p);", "loan-box")
# a situação de transferência não mostra a lista de empréstimo (tem linha própria)
once("if(own)sit=TR_STATUS[trStatus(p)]??'Sem estatuto definido';", "if(own)sit=trStatus(p)==='emprest'?'Sem estado':(TR_STATUS[trStatus(p)]??'Sem estatuto definido');", "sit-tile")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V4.37 ===== */
.mkp-sw{display:flex;margin-bottom:12px}
.mkp-sw button{flex:1;font-size:.78rem;padding:7px 8px}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
