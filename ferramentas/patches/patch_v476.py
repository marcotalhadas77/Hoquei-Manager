"""V4.76 · No modo «Rápido» não dava para mudar a velocidade nem pôr em pausa (relato do utilizador).
Causa: o ecrã era redesenhado de 60 em 60 ms, mais depressa do que um clique (o botão era trocado entre carregar e largar).
- Os botões do jogo ao vivo (barra, separadores, pista) respondem logo ao carregar (`pointerdown`); o clique que vem a
  seguir é ignorado para não contar duas vezes.
- «Rápido» passa a 150 ms por minuto de jogo (um jogo em ≈ 8 s), mais fácil de controlar."""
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
// ===== V4.76 · Botões do jogo ao vivo respondem ao carregar (também no modo Rápido) =====
LV_DELAY[8]=150;
let lvPd=0;
window.addEventListener('pointerdown',e=>{
  if(e.button!==0||!state?.match)return;
  const b=e.target.closest?.('.lv2-bar button, .lv2-tabs button, .lv2 .p2d-bar button');if(!b||b.disabled)return;
  e.preventDefault();lvPd=performance.now();
  b.click();
},true);
window.addEventListener('click',e=>{
  if(!e.isTrusted||!lvPd||performance.now()-lvPd>900)return;
  if(e.target.closest?.('.lv2')||!e.target.closest?.('select, input, textarea')){e.preventDefault();e.stopImmediatePropagation();lvPd=0;}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
