"""V4.10 · Correções encontradas na revisão das versões anteriores:
- o «voto de confiança» / «último aviso» da direção já não passa de uma época para a outra
  (uma nova época começa sempre com a direção a zero); gravações com um aviso antigo pendurado são limpas;
- a direção verifica o voto de confiança todos os dias (antes podia contar com um jogo de atraso)."""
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
// ===== V4.10 · Escada da direção por época =====
advanceSeason=(prev=>function(...a){const y=state?.year;const r=prev(...a);try{if(state&&state.year!==y)state.bdLadder={stage:0,year:state.year};}catch(e){console.error(e);}return r;})(advanceSeason);
function bdStale(){
  const L=state?.bdLadder;if(!L||!L.stage)return false;
  if(L.year!=null)return L.year!==state.year;
  return nwOfficial().length<(L.base??0)||nwOfficial().length===0;
}
for(const fn of ['bdMonthly','bdCheck']){
  const f=window[fn];if(typeof f!=='function')continue;
  window[fn]=function(...a){
    if(bdStale())state.bdLadder={stage:0,year:state.year};
    const r=f.apply(this,a);
    const L=state?.bdLadder;if(L&&L.stage&&L.year==null)L.year=state.year;
    return r;
  };
}
// a escada é verificada também todos os dias (antes só depois de alguns jogos, com um jogo de atraso)
moodDay=(prev=>function(day){prev(day);try{if(!unemp?.())bdCheck();}catch(e){console.error(e);}})(moodDay);
renderView=(prev=>function(){try{if(state&&bdStale())state.bdLadder={stage:0,year:state.year};}catch{}prev();})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
