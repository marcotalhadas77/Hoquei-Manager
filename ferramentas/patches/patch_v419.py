"""V4.19 · Valor dos jovens e propostas sem sentido:
- jogadores gerados pelo jogo (juniores da formação, sem valor na base de dados) valiam só pelo nível atual:
  um júnior de 17 anos com potencial enorme valia 250 €. Agora o potencial conta (mais quanto mais novo);
- a IA deixa de fazer propostas de transferência abaixo de 2 000 € (eram propostas de 250 € por juniores)."""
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
// ===== V4.19 · Valor dos jovens pelo potencial =====
price=(prev=>function(p){
  const v=prev(p);
  if(!p||p.dbValue||!p.potential||p.potential<=p.rating)return v;
  const age=p.age??25,f=age<=17?.30:age===18?.35:age===19?.40:age<=21?.45:age===22?.35:age===23?.2:0;
  if(!f)return v;
  const pv=Math.round((Math.max(0,p.potential-40))**2/10)*250*f;
  return Math.max(v,Math.round(pv/250)*250);
})(price);
trOfferNews=(prev=>function(p,suitor,fee){if(!(fee>=2000))return;return prev(p,suitor,fee);})(trOfferNews);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
