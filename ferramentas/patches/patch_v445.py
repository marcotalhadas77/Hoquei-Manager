"""V4.45 · Logótipo: a época por extenso no bloco vermelho («2026/2027» em vez de «26/27»); o bloco fica mais largo
e a faixa dourada do MANAGER mais curta."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("  g.fillStyle=GOLD;g.fillRect(L,276,w-210,110);\n  fit('MANAGER',L+34,362,96,w-210-68,NAVY);\n  g.fillStyle=RED;g.fillRect(R-196,276,196,110);",
     "  g.fillStyle=GOLD;g.fillRect(L,276,w-330,110);\n  fit('MANAGER',L+30,362,96,w-330-60,NAVY);\n  g.fillStyle=RED;g.fillRect(R-316,276,316,110);", "logo-band")
once("g.fillStyle=WHITE;g.font='800 56px Archivo';g.textAlign='center';g.fillText(String(y).slice(-2)+'/'+String(y+1).slice(-2),R-98,352);",
     "g.fillStyle=WHITE;g.font='800 52px Archivo';g.textAlign='center';g.fillText(y+'/'+(y+1),R-158,350);", "logo-year")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
