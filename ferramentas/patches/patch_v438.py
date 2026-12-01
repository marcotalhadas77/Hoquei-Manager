"""V4.38 · Situação de transferência e situação de empréstimo separadas (como no FM):
- cada jogador teu tem dois estados: o de transferência (Sem estado, Intransferível, Disponível, Na lista,
  Dispensável) e o de empréstimo (Sem estatuto / Lista de empréstimo); pode estar nas duas listas;
- pedidos de empréstimo da IA, «Procurar clube», interesse do jogador, etiquetas e o perfil usam o estado de
  empréstimo; as propostas de compra continuam a seguir o estado de transferência;
- gravações antigas: quem estava na «Lista de empréstimo» passa para o estado de empréstimo novo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("p.team=borrower;if(p.tStatus==='emprest')p.tStatus='none';", "p.team=borrower;p.loanSt=undefined;if(p.tStatus==='emprest')p.tStatus=undefined;", "lnDo")
once("const chance=p.tStatus==='emprest'?.2:", "const chance=p.loanSt==='emprest'?.2:", "lnDay")
once("(b.tStatus==='emprest')-(a.tStatus==='emprest')", "(b.loanSt==='emprest')-(a.loanSt==='emprest')", "mk-sort")
once("const seek=p.tStatus==='emprest'", "const seek=p.loanSt==='emprest'", "mk-seek")
once("if(p.tStatus==='emprest'){p.tStatus='none';return commit(", "if(p.loanSt==='emprest'){p.loanSt=undefined;return commit(", "mk-unseek")
once("p.tStatus='emprest';return commit(p.name+' está à procura", "p.loanSt='emprest';return commit(p.name+' está à procura", "mk-doseek")
once("if(p.tStatus==='emprest')add(12,'Pediu para procurar clube", "if(p.loanSt==='emprest')add(12,'Pediu para procurar clube", "lnInterest")
once("(own&&trStatus(p)==='emprest'?", "(own&&p.loanSt==='emprest'?", "pp-emp")
once("if(own)sit=trStatus(p)==='emprest'?'Sem estado':", "if(own)sit=", "pp-sit")
once("loanListed=st==='emprest'", "loanListed=p.loanSt==='emprest'", "panel-ln")
once("['data-tr-status=\"'+(loanListed?'none':'none')+'\" data-pid=\"'+p.id+'\"','Sem estatuto definido',!loanListed]",
     "['data-ln-st=\"none\" data-pid=\"'+p.id+'\"','Sem estatuto definido',!loanListed]", "panel-none")
once("['data-tr-status=\"emprest\" data-pid=\"'+p.id+'\"','Lista de empréstimo',loanListed]",
     "['data-ln-st=\"emprest\" data-pid=\"'+p.id+'\"','Lista de empréstimo',loanListed]", "panel-emp")
once("const trSt=loanListed?'none':st;", "const trSt=st==='emprest'?'none':st;", "panel-trst")
once("'Na lista de empréstimo, os clubes que precisam da posição dele pedem-no emprestado. (Sai da lista de transferências.)'",
     "'Na lista de empréstimo, os clubes que precisam da posição dele pedem-no emprestado. Pode estar também na lista de transferências.'", "panel-txt")

JS = r"""
// ===== V4.38 · Estado de empréstimo separado =====
// qualquer pedido antigo para pôr «Lista de empréstimo» no estado de transferência vai para o estado de empréstimo
trSetStatus=(prev=>function(p,st){if(st==='emprest'){p.loanSt='emprest';return;}return prev(p,st);})(trSetStatus);
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-ln-st]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  const p=state.players[Number(t.dataset.pid)];if(!p||p.team!==state.team)return;
  const on=t.dataset.lnSt==='emprest';p.loanSt=on?'emprest':undefined;
  commit(on?p.name+' está na lista de empréstimo.'+(windowOpen()?' Os pedidos chegam nos próximos dias.':' Os pedidos chegam quando o mercado abrir.'):p.name+' saiu da lista de empréstimo.');
},true);
// etiqueta «Empréstimo» nas tabelas
mkTagFor=(prev=>function(p,listMap){const h=prev(p,listMap);if(p&&p.team===state.team&&p.loanSt==='emprest'&&!/mk-emprest/.test(h))return h+'<span class="mk-st mk-tag mk-emprest">Empréstimo</span>';return h;})(mkTagFor);
// gravações antigas
renderView=(prev=>function(){
  try{if(state?.players&&!state.loanFix438){state.loanFix438=true;for(const p of state.players)if(p&&p.tStatus==='emprest'){p.tStatus=undefined;p.loanSt='emprest';}}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
