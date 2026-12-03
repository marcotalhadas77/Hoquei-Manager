"""V5.34 · Camisolas dos clubes espanhóis (CE Noia, CP Voltregà, Igualada HC, Reus Deportiu) e cores escolhidas à mão.
- As camisolas entram pela pasta base/camisolas (patch v364) e as cores do clube saem delas (patch v365).
- Novo: base/camisolas/cores.json com cores escolhidas à mão («Nome do clube»: [R, G, B]) para quando a cor tirada da
  camisola não é a certa (ex.: Igualada HC, camisola metade vermelha metade azul → azul, para não ficar igual ao
  Noia e ao Reus). Muda `kitColors` antes de as cores serem usadas."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
RAIZ = pathlib.Path(__file__).resolve().parents[2]

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

fix = {}
f = RAIZ / "base" / "camisolas" / "cores.json"
if f.exists():
    for k, v in json.loads(f.read_text(encoding="utf-8")).items():
        if k.startswith("_"):
            continue
        if isinstance(v, list) and len(v) == 3 and all(isinstance(x, int) and 0 <= x <= 255 for x in v):
            fix[k] = v
        else:
            print("cor ignorada:", k, v)
print("cores escolhidas à mão:", fix)

JS = r"""
// ===== V5.34 · Cores dos clubes escolhidas à mão (base/camisolas/cores.json) =====
for(const [n,rgb] of Object.entries(@@FIX@@))kitColors[n]={...(kitColors[n]??{white:false}),rgb};
""".replace("@@FIX@@", json.dumps(fix, ensure_ascii=False))

once("\n// ===== V3.1 · Menu lateral", "\n" + JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
