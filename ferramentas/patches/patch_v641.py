"""V6.41 · O «Avançar dia» pára sempre que o empresário fala e sempre que chega uma proposta (pedido do utilizador:
«quero que o jogo pare sempre que o empresário fale e sempre que há uma proposta»). Contado pelo número da notícia
mais recente desse tipo (não pelo total, que encolhe quando as notícias antigas saem da caixa): mensagens do
empresário (kind 'agent'), convites para entrevista e propostas de contrato (iv32*, nt21inv), propostas pelos teus
jogadores (kind 'offer' do teu clube) e convites de clubes (state.coachJobOffers, unemp().offers)."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.41 · Parar com o empresário e com propostas =====
function x641Is(n){
  if(!n)return false;
  if(n.kind==='agent')return true;
  if(n.nt21inv||n.kind==='offer'&&n.mine)return true;
  for(const k in n)if(k.startsWith('iv32'))return true;
  return false;
}
function x641Top(){let m=0;for(const n of state?.dailyNews??[])if(Number.isFinite(n?.id)&&n.id>m&&x641Is(n))m=n.id;return m;}
ixWatch=(prev=>function(){const w=prev();try{w.p41=x641Top();w.cj41=(state.coachJobOffers?.length??0)+(unemp()?.offers?.length??0);}catch{w.p41=0;w.cj41=0;}return w;})(ixWatch);
ixShouldStop=(prev=>function(before){
  try{if(state&&!state.match&&!state.matchSummary&&!titleOpen){const now=ixWatch();
    if(now.p41>(before?.p41??Infinity)||now.cj41>(before?.cj41??Infinity))return true;}}catch{}
  return prev(before);
})(ixShouldStop);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
open(OUT, "w", encoding="utf-8").write(html)
print("V6.41 · pára com o empresário e com propostas")
