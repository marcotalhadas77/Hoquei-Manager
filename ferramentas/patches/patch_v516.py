"""V5.16 · Portal abria a página do dia de jogo (convocatória, conferência e palestra) logo no primeiro dia de uma
carreira nova (imagem do utilizador: 01/09 com o jogo da Elite Cup a 29/10).
Causa: o sinal «página do dia de jogo aberta» (`prematchOpen`) ficava ligado da carreira anterior (ou de antes de carregar
outra gravação) e o Portal mostrava essa página em vez da caixa de correio. Agora a página do dia de jogo só aparece
quando o botão diria «JOGO» (há jogo teu nesse dia ou um particular marcado para hoje); senão o sinal desliga-se sozinho."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("(prematchOpen&&!state.match&&!state.matchSummary?prematchPage():",
     "(prematchOpen&&!state.match&&!state.matchSummary&&pmValid()?prematchPage():", "render")

JS = r"""
// ===== V5.16 · Página do dia de jogo só no dia do jogo =====
function pmValid(){
  try{
    const ok=!!friendlyToday()||(state.today>=healthDay()&&!nationalPause(state)&&managedFixtures().length>0);
    if(!ok)prematchOpen=false;
    return ok;
  }catch(e){console.error(e);prematchOpen=false;return false;}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
