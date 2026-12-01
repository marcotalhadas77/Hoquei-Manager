"""V4.78 · Os separadores do jogo (Resumo, Estatísticas, Notas, Relato, Outros jogos) não respondiam ao clique, nem o
«Próximo penálti» (relato do utilizador). Causa: o tratamento dos botões da barra (`[data-lv]`, v470) parava todos os
cliques `data-lv` antes de chegarem aos tratamentos dos separadores (v471) e do passo seguinte (v472).
Agora os separadores e o passo seguinte são tratados antes, ao nível da janela (`window`, captura)."""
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
// ===== V4.78 · Separadores do jogo e «Próximo penálti» respondem ao clique =====
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-lv="tab"],[data-lv="step"]');if(!b||!state?.match)return;
  e.preventDefault();e.stopImmediatePropagation();
  try{if(b.dataset.lv==='tab'){LV.tab=b.dataset.t;render();}else lvStep(state.match);}catch(err){console.error(err);}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
