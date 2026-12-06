"""V5.83 · Equilíbrio dos favoritos (prévia `versoes/previa_favoritos.html`; utilizador: «Sim, opção C»).

A qualidade das equipas pesava pouco nas oportunidades: o ritmo de perigo de cada equipa era a força antiga
elevada a 0,2 (`PLK.rateExp`), por isso uma equipa com o dobro da qualidade criava só ~15% mais perigo.
Comparado com as classificações reais (Placard, OK Liga e Serie A1 de 2023/24 e 2024/25: campeão com 87% dos
pontos possíveis, último com 10%), o jogo dava campeão com 75% e último com 22%.

Opção C: expoente 1 (o perigo acompanha a diferença de força, ainda limitado a 0,5–1,6 pelo `plRate`) e
finalização dos jogos simulados um pouco mais baixa (`PL_GOAL` .61 → .585) para os golos por jogo não subirem.
Medido (30 épocas simuladas): campeão 87%, média dos 4 primeiros 76%, último 16%, FC Barcelona campeão em 8 de 10
OK Ligas, ~7,4 golos por jogo. Vale para os jogos simulados e para os jogos ao vivo; não precisa de carreira nova.
"""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

JS = r"""
// ===== V5.83 · Equilíbrio dos favoritos: a qualidade das equipas pesa nas oportunidades como na realidade =====
PLK.rateExp=1;
PL_GOAL=.585;
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.83 aplicado: equilíbrio dos favoritos (opção C)")
