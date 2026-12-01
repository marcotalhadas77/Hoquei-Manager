"""V4.42 · Equipa técnica real na base de dados.
Lê base/Equipa_tecnica.xlsx (Clube · Função · Primeiro nome · Apelido · Nacionalidade · Ano de nascimento) e, se existir,
base/equipa_tecnica.json ({clube: {adj|pf|tgr: {first,last,nationality,birthYear}}}). Os nomes reais substituem os
fictícios (a qualidade continua a vir da reputação do clube); clubes sem dados ficam com nomes fictícios.
O ficheiro Excel cria-se/atualiza-se com: python ferramentas/equipa_tecnica_modelo.py"""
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

ROLE = {"adjunto": "adj", "treinador adjunto": "adj", "preparador físico": "pf", "preparador fisico": "pf",
        "treinador de guarda-redes": "tgr", "treinador de guarda redes": "tgr"}
staff = {}
j = RAIZ / "base" / "equipa_tecnica.json"
if j.exists():
    try:
        staff = {k: v for k, v in json.loads(j.read_text(encoding="utf-8")).items() if v}
    except Exception as e:
        print("aviso: equipa_tecnica.json inválido:", e)
x = RAIZ / "base" / "Equipa_tecnica.xlsx"
if x.exists():
    from openpyxl import load_workbook
    for r in load_workbook(x, data_only=True).active.iter_rows(min_row=2, values_only=True):
        if not r or not r[0] or not r[1]:
            continue
        clube, funcao, first, last, nat, ano = (list(r) + [None] * 7)[:6]
        role = ROLE.get(str(funcao).strip().lower())
        if not role or not (first or last):
            continue
        p = {"first": str(first or "").strip(), "last": str(last or "").strip()}
        if nat:
            p["nationality"] = str(nat).strip()
        try:
            if ano:
                p["birthYear"] = int(ano)
        except (TypeError, ValueError):
            pass
        staff.setdefault(str(clube).strip(), {})[role] = p
n = sum(len(v) for v in staff.values())
print("equipa técnica real:", n, "pessoas em", len(staff), "clubes")

once("\n// ===== V4.41 · Treino com base no CM4 =====",
     "\nwindow.__REAL_STAFF__=" + json.dumps(staff, ensure_ascii=False) + ";\n// ===== V4.41 · Treino com base no CM4 =====", "realstaff")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
