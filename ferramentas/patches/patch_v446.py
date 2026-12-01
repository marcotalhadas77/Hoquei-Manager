"""V4.46 · Treino › Planos de treino sem o texto explicativo («Como no CM4: …») por cima dos planos."""
import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

pat = re.compile(r"return '<p class=\"tr-how\">Como no CM4: [^<]*</p>'\+")
if len(pat.findall(html)) != 1:
    raise SystemExit("[plans-how] expected 1 match")
html = pat.sub("return ''+", html)  # «return» sozinho no fim da linha devolvia nada
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
