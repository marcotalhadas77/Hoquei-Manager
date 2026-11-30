"""V4.24 · Sem prazos que não contam: como o «Deve responder» obriga a responder antes de avançar o dia,
saem o «prazo de 7 dias» e o «Responde até … · faltam N dias» das propostas e dos pedidos de empréstimo
(mensagens, Mercado › Propostas). Os pedidos de empréstimo passam a mandar para Mercado › Propostas
(o antigo separador Empréstimos já não existe)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("Responde em Mercado › Propostas (prazo de 7 dias).", "Responde em Mercado › Propostas.", "of-news")
once("'. Responde em Mercado › Empréstimos.'", "'. Responde em Mercado › Propostas.'", "ln-news")
once("Propostas de outros clubes pelos teus jogadores · tens 7 dias para responder", "Propostas de outros clubes pelos teus jogadores · responde antes de avançar o dia", "of-head")
once("['Jogador','Clube','Salário pago por eles','Papel prometido','Interesse do jogador','Responde até','']",
     "['Jogador','Clube','Salário pago por eles','Papel prometido','Interesse do jogador','']", "ln-col")
once("lnInterestHtml(o)+'</td><td>'+shortDate(o.expires)+'</td>'", "lnInterestHtml(o)+'</td>'", "ln-cell")

JS = r"""
// ===== V4.24 · Sem prazos nas propostas e pedidos =====
ofDue=function(o){return o.status==='final'?'Proposta final':'Por responder';};
renderView=(prev=>function(){
  try{if(state?.dailyNews&&!state.dueFix424){state.dueFix424=true;
    for(const n of state.dailyNews)if(typeof n.text==='string')n.text=n.text.replace(' (prazo de 7 dias).','.').replace('Mercado › Empréstimos','Mercado › Propostas');}}catch{}
  prev();
})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
