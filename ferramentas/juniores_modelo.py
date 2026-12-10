"""Cria base/Juniores_reais.xlsx para o utilizador escrever os juniores (Sub-19) reais de cada clube.
Folha «Juniores»: uma linha por jogador (Clube · Nome · Posição · Data de nascimento · Nacionalidade · Número · Destaque · Fonte).
Folha «Clubes»: todos os clubes principais do jogo (as equipas B não têm Sub-19), para a lista da coluna Clube.
Folha «Como preencher»: as regras.
Não apaga o que já estiver preenchido.
  python -I ferramentas/juniores_modelo.py"""
import json, pathlib, subprocess, sys, tempfile
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = pathlib.Path(__file__).resolve().parent.parent
XLSX = RAIZ / "base" / "Juniores_reais.xlsx"
COLS = ["Clube", "Nome", "Posição", "Data de nascimento", "Nacionalidade", "Número (opcional)", "Destaque (opcional)", "Fonte (opcional)"]
POS = ["GR", "Defesa/Médio", "Avançado"]

# clubes do jogo: base de clubes + nomes mudados + clubes acrescentados pelo build_db.py
g = json.loads((RAIZ / "ferramentas" / "dados" / "gameclubs.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as t:
    db = pathlib.Path(t) / "db.json"
    subprocess.run([sys.executable, "-I", str(RAIZ / "ferramentas" / "build_db.py"), str(RAIZ / "base" / "hoquei_2026-27_v9.json"),
                    str(RAIZ / "ferramentas" / "dados" / "gameclubs.json"), str(db)], check=True, stdout=subprocess.DEVNULL)
    d = json.loads(db.read_text(encoding="utf-8"))
clubes = [{"name": c["name"], "country": c["country"]} for c in g["clubs"]]
for k, v in d.get("renames", {}).items():
    clubes[int(k)]["name"] = v
clubes += [{"name": e["name"], "country": e["country"]} for e in d["extra"]]
filhos = {int(k) for k in d.get("parents", {})}
paises = g["countries"]
principais = sorted(((paises[c["country"]], c["name"]) for i, c in enumerate(clubes) if i not in filhos and c["country"] < len(paises)),
                    key=lambda x: (paises.index(x[0]), x[1].lower()))

antigos = []
if XLSX.exists():
    ws = load_workbook(XLSX)["Juniores"]
    antigos = [list(r) for r in ws.iter_rows(min_row=2, values_only=True) if r and any(v not in (None, "") for v in r)]

wb = Workbook()
ws = wb.active; ws.title = "Juniores"
ws.append(COLS)
for c in ws[1]:
    c.font = Font(bold=True, color="1A1200"); c.fill = PatternFill("solid", fgColor="FFD56E"); c.alignment = Alignment(horizontal="center")
for r in antigos:
    ws.append(r[:len(COLS)])
for col, w in zip("ABCDEFGH", [26, 28, 15, 20, 16, 17, 19, 40]):
    ws.column_dimensions[col].width = w
for row in ws.iter_rows(min_row=2, max_row=ws.max_row + 2000, min_col=4, max_col=4):
    for c in row:
        c.number_format = "DD/MM/YYYY"
ws.freeze_panes = "A2"

wc = wb.create_sheet("Clubes")
wc.append(["Clube", "País"])
for c in wc[1]:
    c.font = Font(bold=True, color="1A1200"); c.fill = PatternFill("solid", fgColor="FFD56E")
for pais, nome in principais:
    wc.append([nome, pais])
wc.column_dimensions["A"].width = 30; wc.column_dimensions["B"].width = 16
wc.freeze_panes = "A2"

fim = ws.max_row + 2000
dv = DataValidation(type="list", formula1=f"=Clubes!$A$2:$A${len(principais) + 1}", allow_blank=True)
ws.add_data_validation(dv); dv.add(f"A2:A{fim}")
dp = DataValidation(type="list", formula1='"' + ",".join(POS) + '"', allow_blank=True)
ws.add_data_validation(dp); dp.add(f"C2:C{fim}")
dd = DataValidation(type="list", formula1='"Sim"', allow_blank=True)
ws.add_data_validation(dd); dd.add(f"G2:G{fim}")

wi = wb.create_sheet("Como preencher")
for linha in [
    "Juniores reais (Sub-19) — como preencher",
    "",
    "Uma linha por jogador na folha «Juniores». Podes preencher um clube de cada vez, ao teu ritmo.",
    "Clube: escolhe da lista (são os nomes dos clubes no jogo; as equipas B não têm Sub-19).",
    "Nome: como queres que apareça no jogo.",
    "Posição: GR, Defesa/Médio ou Avançado.",
    "Data de nascimento: dia/mês/ano (se só souberes o ano, escreve só o ano). Só entram jogadores com 18 anos ou menos na época 2026/27 (nascidos em 2008 ou depois).",
    "Nacionalidade: em português, como no jogo (Portugal, Espanha, Itália…). Em branco = país do clube.",
    "Número: opcional. Só é usado quando o júnior é chamado à equipa A e o número está livre.",
    "Destaque: escreve «Sim» nos jovens que sabes que são muito bons — o jogo dá-lhes mais potencial.",
    "Fonte: opcional, só para ti (onde viste a informação).",
    "",
    "O que o jogo faz: os clubes com jogadores aqui ficam com estes juniores; se tiverem poucos, o jogo junta jovens inventados até ter 2 guarda-redes e 11 jogadores.",
    "O nível e o potencial são calculados pelo jogo (idade e qualidade da formação do clube).",
    "Se um júnior já estiver no plantel principal da base (mesmo nome e mesmo ano de nascimento), fica na equipa A e não é repetido.",
    "Os juniores reais entram numa carreira nova. Nas carreiras já começadas entram na mudança de época seguinte.",
]:
    wi.append([linha])
wi["A1"].font = Font(bold=True, size=13)
wi.column_dimensions["A"].width = 150

wb.save(XLSX)
print("ok", XLSX, len(principais), "clubes,", len(antigos), "jogadores já preenchidos")
