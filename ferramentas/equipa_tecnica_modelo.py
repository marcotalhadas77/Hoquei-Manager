"""Cria base/Equipa_tecnica.xlsx: uma linha por clube e função (adjunto, preparador físico, treinador de guarda-redes),
para o utilizador preencher com os nomes reais. Não apaga o que já estiver preenchido.
  python ferramentas/equipa_tecnica_modelo.py"""
import json, pathlib
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = pathlib.Path(__file__).resolve().parent.parent
XLSX = RAIZ / "base" / "Equipa_tecnica.xlsx"
FUNCOES = ["Adjunto", "Preparador físico", "Treinador de guarda-redes"]
COLS = ["Clube", "Função", "Primeiro nome", "Apelido", "Nacionalidade", "Ano de nascimento", "Fonte (opcional)"]

clubes = list(json.loads((RAIZ / "base" / "treinadores.json").read_text(encoding="utf-8")).keys())
antigos = {}
if XLSX.exists():
    ws = load_workbook(XLSX).active
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r and r[0] and r[1]:
            antigos[(r[0], r[1])] = list(r)
wb = Workbook(); ws = wb.active; ws.title = "Equipa técnica"
ws.append(COLS)
for c in ws[1]:
    c.font = Font(bold=True, color="1A1200"); c.fill = PatternFill("solid", fgColor="FFD56E"); c.alignment = Alignment(horizontal="center")
for clube in clubes:
    for f in FUNCOES:
        ws.append(antigos.get((clube, f), [clube, f, None, None, None, None, None]))
for k, v in antigos.items():
    if k[0] not in clubes:
        ws.append(v)
for col, w in zip("ABCDEFG", [24, 26, 18, 22, 16, 18, 40]):
    ws.column_dimensions[col].width = w
dv = DataValidation(type="list", formula1='"' + ",".join(FUNCOES) + '"', allow_blank=False)
ws.add_data_validation(dv); dv.add(f"B2:B{ws.max_row + 200}")
ws.freeze_panes = "A2"
wb.save(XLSX)
print("ok", XLSX, ws.max_row - 1, "linhas")
