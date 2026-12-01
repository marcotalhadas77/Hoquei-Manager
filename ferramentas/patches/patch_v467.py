"""V4.67 · Investidores pelo peso de cada país no hóquei (indicação do utilizador): Portugal, Espanha e Itália são as
maiores potências, logo a seguir a Argentina, e o resto distribui-se gradualmente (`PRJ_W`, percentagem aproximada de
projetos; o teu país já não tem 40% fixos). Sorteia-se o país pelos pesos (só países com clubes candidatos) e depois o clube."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("    let cand=pool;const same=pool.filter(c=>c.country===clubs[me]?.country);\n"
     "    if(same.length&&Math.random()<.4)cand=same;\n"
     "    else{const by=new Map();for(const c of pool)if(c.country!==clubs[me]?.country){if(!by.has(c.country))by.set(c.country,[]);by.get(c.country).push(c);}\n"
     "      const ks=[...by.keys()];if(ks.length){const w=ks.map(k=>Math.sqrt(by.get(k).length)),tot=w.reduce((a,b)=>a+b,0);let r=Math.random()*tot,i=0;while(i<ks.length-1&&(r-=w[i])>0)i++;cand=by.get(ks[i]);}}",
     "    let cand=pool;\n"
     "    {const by=new Map();for(const c of pool){if(!by.has(c.country))by.set(c.country,[]);by.get(c.country).push(c);}\n"
     "      const ks=[...by.keys()];if(ks.length){const w=ks.map(k=>PRJ_W[countries[k]]??.5),tot=w.reduce((a,b)=>a+b,0);let r=Math.random()*tot,i=0;while(i<ks.length-1&&(r-=w[i])>0)i++;cand=by.get(ks[i]);}}",
     "weights")

JS = r"""
// ===== V4.67 · Peso de cada país nos investidores (≈ % dos projetos) =====
const PRJ_W={'Portugal':25,'Espanha':20,'Itália':18,'Argentina':12,'França':6,'Suíça':4,'Alemanha':3,'Brasil':3,'Chile':2.5,
  'Angola':2,'Inglaterra':1.5,'Colômbia':1.5,'Estados Unidos':.7,'México':.5,'Japão':.3};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
