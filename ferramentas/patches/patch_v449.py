"""V4.49 · Treino: o separador «Equipa técnica» passa a «Equipa técnica e condições» (tem também as Condições de treino)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
old = "['equipa','Equipa técnica']"
if html.count(old) != 1:
    raise SystemExit("[tab] expected 1 match")
html = html.replace(old, "['equipa','Equipa técnica e condições']")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
