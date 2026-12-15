"""V6.71 — clubes com camisola preta com o tom neutro (pedido do utilizador «Sim, tom neutro»).
A cor do clube tirada de uma camisola preta (patch v365, rgb [46, 46, 50]) dava sempre azul-violeta nas páginas
(`tintFromRgb` força a saturação): AA Espinho, Académica, AD Sanjoanense, CD Boliqueime, CRPF Lavra,
HC Ponta Delgada, HC Turquel, HCP Grândola. Passam ao tom neutro, como o Santos e o Mogiana (V5.68).
Clubes de camisola preta com cor escolhida à mão em `base/camisolas/cores.json` (ex.: Hispano) ficam com essa cor.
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
// ===== V6.71 · Camisolas pretas com o tom neutro =====
const BK71=clubs.filter(c=>{const r=kitColors[c.name]?.rgb;return r&&r[0]===46&&r[1]===46&&r[2]===50;}).map(c=>c.id);
function bk71Tint(){ensureKitTints();for(const id of BK71)if(clubTints.get(id)!==neutralTint)clubTints.set(id,neutralTint);}
crestTint=(prev=>function(team){bk71Tint();return prev(team);})(crestTint);
applyClubTint=(prev=>function(team){bk71Tint();return prev(team);})(applyClubTint);
"""
once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
