"""V6.72 — lotação do Pavilhão Dr. José Mário Cerejo (Vilafranquense) = 844 lugares (pedido do utilizador «Pôr 844 lugares»).
A base v9 não tem a lotação deste pavilhão (campo vazio) e o jogo estimava-a pela reputação do clube
(`gameEconomics`/`prjArenaCap`: máx(340, reputação × 16 − 360), ≈ 350 lugares). Fica com os 844 lugares da bancada
feita pelas fotos do utilizador na prévia 3D do pavilhão (`versoes/3d_trabalho/pav/pav7.js`).
Vale logo para as carreiras já começadas (o jogo lê a lotação do pavilhão em cada jogo); obras no pavilhão
(`state.arenaCap`, V4.65/V6.64) continuam a contar por cima.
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
// ===== V6.72 · Lotação do pavilhão do Vilafranquense (844 lugares, da bancada da prévia 3D) =====
{const LT72={'Vilafranquense':844};
 for(const [nm,cap] of Object.entries(LT72)){const c=clubs.find(k=>k.name===nm);if(!c)continue;
  const a=Map.prototype.get.call(clubArenas,c.id);
  Map.prototype.set.call(clubArenas,c.id,{...(a??{name:null,source:null}),capacity:cap});}}
"""
once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
