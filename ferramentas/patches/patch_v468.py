"""V4.68 · O mesmo limite de plantel para todos (pedido do utilizador): 19 jogadores na equipa A (a equipa B não conta).
- O teu clube: comprar até 19 (antes 22); pedir emprestado já era 19.
- Clubes com projeto: até 19 (antes 18); cheio → dispensam o mais fraco da mesma posição para abrir lugar.
- Outros clubes: com 19 não fazem propostas nem contratam (`clubWants`); continuam a ir ao mercado sobretudo quando estão
  curtos (menos de 14) ou precisam de uma posição.
- Os 5 jovens da formação que sobem em cada época não contam para este limite (é uma contratação que fica bloqueada)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("if(squad().length>=22)return message('O plantel está completo.');",
     "if(squad().filter(q=>!q.retired).length>=SQUAD_MAX)return message('O plantel está completo: a equipa A já tem '+SQUAD_MAX+' jogadores. Dispensa, vende ou empresta alguém para abrir lugar.');", "user-buy")
once("(buy?squad().length>=22:squad().length<=6)", "(buy?squad().length>=SQUAD_MAX:squad().length<=6)", "user-deal")
once("{const sq=squad(id).filter(p=>!p.retired);if(sq.length>=18){", "{const sq=squad(id).filter(p=>!p.retired);if(sq.length>=SQUAD_MAX){", "project")

JS = r"""
// ===== V4.68 · Limite de plantel igual para todos: 19 na equipa A =====
var SQUAD_MAX=19;
clubWants=(prev=>function(cid,p,fee){
  try{if(squad(cid).filter(q=>!q.retired).length>=SQUAD_MAX)return null;}catch{}
  return prev(cid,p,fee);
})(clubWants);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
