"""V6.99 — mão dominante para quem não a tem (pergunta do utilizador «Não aparece a mão dominante?» e «Como funcionam as
mãos dominantes de quem não tem, e dos juniores que vão aparecendo?» → «Sim, faz isso»).

Os jogadores da base v9 têm a mão da base (36% canhotos) e os dos outros países a mão sorteada no build_db.py; os
juniores Sub-19, os jovens da formação de cada época e os outros jogadores criados pelo jogo não tinham mão (o perfil
mostrava «—»). Agora cada jogador sem mão recebe uma, fixa para sempre, com 1 canhoto em cada 3 (`h99Hand`, sorteio
pelo id `trHash`): ao abrir uma gravação (`validate`) e sempre que aparecem jogadores novos (`h99Sweep` no início de
cada `renderView`, só corre quando o número de jogadores muda). Quem já tem mão fica igual. Só aparece no perfil.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===== V6.99 · mão dominante para juniores e jogadores criados pelo jogo =====
function h99Hand(p){if(p&&!p.hand)p.hand=trHash(p.id,9901)<.36?'Esquerda':'Direita';}
function h99Sweep(s){
  s=s||(typeof state!=='undefined'?state:null);
  if(!s||!Array.isArray(s.players)||s.h99n===s.players.length)return;
  for(const p of s.players)h99Hand(p);
  s.h99n=s.players.length;
}
validate=(prev=>function(s,...a){const r=prev.call(this,s,...a);try{if(r){r.h99n=null;h99Sweep(r);}}catch(e){console.error(e);}return r;})(validate);
renderView=(prev=>function(...a){try{h99Sweep();}catch(e){console.error(e);}return prev.apply(this,a);})(renderView);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
