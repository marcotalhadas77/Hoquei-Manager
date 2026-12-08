"""V6.12 · Ranking WSE em dois separadores e «Ranking Clubes» fora do menu lateral (pedido do utilizador com imagem:
«este ranking meter em duas abas em cima e abrir uma a uma» + «apagas o ranking que está na aba lateral»).
- Europa › Ranking WSE: por baixo do cabeçalho, separadores Países · Clubes (`W612.t`, botões `data-w612`, o mesmo
  desenho `fx-switch` da Competição/Histórico); mostra só a tabela escolhida. Abre em Países; lembra o último.
- Menu lateral › Carreira fica só com «Treinador»: o «Ranking Clubes» continua no menu de cima (Mundo › Clube)."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


once("  return compHero('Ranking WSE','Europa · Época '+state.year+'/'+String(state.year+1).slice(-2))+t1+t2;",
     "  const sw='<div class=\"fx-switch comp-switch w612\">'+[['p','Países'],['c','Clubes']].map(([k,v])=>'<button data-w612=\"'+k+'\"'+(W612.t===k?' class=\"on\" aria-pressed=\"true\"':'')+'>'+v+'</button>').join('')+'</div>';\n"
     "  return compHero('Ranking WSE','Europa · Época '+state.year+'/'+String(state.year+1).slice(-2))+sw+(W612.t==='c'?t2:t1);", 'ranking')
once("  ['Carreira',['Treinador','Ranking Clubes']]);};", "  ['Carreira',['Treinador']]);};", 'menu')
JS = r"""
// ===== V6.12 · Ranking WSE em separadores (Países · Clubes) =====
const W612={t:'p'};
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-w612]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  W612.t=b.dataset.w612==='c'?'c':'p';render();
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V6.12 aplicado: Ranking WSE em separadores; Ranking Clubes fora do menu lateral")
