"""V4.84 · Jogo ainda mais lento (pedido do utilizador): 1× = 8 s por minuto de jogo (antes 4 s), 2× = 4 s, 4× = 2 s;
Rápido igual (0,15 s). Uma parte de 25 minutos a 1× dura cerca de 3 minutos e meio, mais os lances desenhados."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("LV_DELAY[8]=150;LV_DELAY[1]=4000;LV_DELAY[2]=2000;LV_DELAY[4]=1000;",
     "LV_DELAY[8]=150;LV_DELAY[1]=8000;LV_DELAY[2]=4000;LV_DELAY[4]=2000;", "slower")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
