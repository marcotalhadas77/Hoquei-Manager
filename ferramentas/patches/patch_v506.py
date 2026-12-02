"""V5.06 · Renovações e contratações: dar o que o empresário pede chega sempre (pedido do utilizador: «tou a dar o que o
empresário pede e não aceita»).
O empresário dizia «pede à volta de X», mas o valor dito podia ficar até 5% abaixo do que ele exigia por dentro (e nas
renovações nunca abaixo do salário atual, mesmo quando a exigência era mais alta). Agora o valor dito é o que conta:
dar esse salário, com o estatuto e os anos que ele pediu, é aceite. Pedir menos estatuto ou menos anos continua a
encarecer, e os bloqueios (quer sair, clube instável, rival…) continuam iguais."""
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
// ===== V5.06 · O salário que o empresário diz é o que conta =====
trSetupTerms=(prev=>function(n){prev(n);try{if(n.terms?.wage>0)n.ask=n.terms.wage;}catch{}})(trSetupTerms);
rnStart=(prev=>function(p,...a){prev(p,...a);try{const n=rnOpen;if(n&&n.pid===p?.id&&n.ask==null&&n.terms?.wage>0)n.ask=n.terms.wage;}catch{}})(rnStart);
trTermsRespond=(prev=>function(n,...a){
  try{if(n&&n.ask>0&&n.demand>n.ask)n.demand=n.ask;}catch{}
  return prev(n,...a);
})(trTermsRespond);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
