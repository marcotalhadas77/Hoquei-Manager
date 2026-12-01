"""V4.39 · Sai «O meu plantel no mercado» do Mercado (o estado, o preço e as regras de cada jogador estão no perfil ›
Transferência). Os empréstimos (emprestados a outros clubes, emprestados ao teu clube, histórico e cláusulas)
passam para Plantel › Empréstimos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once('<button data-squad-sub="promessas">Promessas</button></div>', '<button data-squad-sub="promessas">Promessas</button><button data-squad-sub="emprestimos">Empréstimos</button></div>', "sq-sub")
once("['capitaes','Capitães'],['promessas','Promessas']].map(", "['capitaes','Capitães'],['promessas','Promessas'],['emprestimos','Empréstimos']].map(", "sq-sw")
once("(squadSub==='promessas'?'Plantel · Promessas':", "(squadSub==='emprestimos'?'Plantel · Empréstimos':squadSub==='promessas'?'Plantel · Promessas':", "sq-kicker")
once("(squadSub==='capitaes'?captainsPage():squadSub==='promessas'?promisesPage():", "(squadSub==='emprestimos'?loansSquadPage():squadSub==='capitaes'?captainsPage():squadSub==='promessas'?promisesPage():", "sq-route")

JS = r"""
// ===== V4.39 · Sem «O meu plantel no mercado»; empréstimos no Plantel =====
{const i=MK_VIEWS.findIndex(([k])=>k==='squad');if(i>=0)MK_VIEWS.splice(i,1);}
function loansSquadPage(){
  let h='';try{h=lnSquadSecs();}catch(e){console.error(e);}
  return (h||'<section class="fx-month"><header><span>Empréstimos</span></header><p class="fx-empty">Não tens jogadores emprestados nem por empréstimo.</p></section>')+
    '<p class="tr-how">Para emprestar um jogador ou pô-lo na lista de empréstimo: perfil dele › Transferência › Empréstimo. Os pedidos dos clubes chegam a Mercado › Propostas.</p>';
}
// quem ainda tiver o Mercado aberto em «O meu plantel no mercado» vai para Plantel › Empréstimos
renderView=(prev=>function(){
  try{if(state&&tab==='Mercado'&&marketView==='squad'){tab='Plantel';squadSub='emprestimos';playerPageId=null;}}catch{}
  prev();
})(renderView);
"""
# «Pôr à venda» e «Gerir» abrem o perfil › Transferência (onde está o painel Mercado)
once("playerPageId=p.id;playerPageTab='contract';prematchOpen=false;render();", "playerPageId=p.id;playerPageTab='transfer';mkPTab='tr';prematchOpen=false;render();", "sell-tab")
once("if(b.dataset.mkManage){playerPageId=Number(b.dataset.mkManage);playerPageTab='contract';", "if(b.dataset.mkManage){playerPageId=Number(b.dataset.mkManage);playerPageTab='transfer';", "manage-tab")
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
