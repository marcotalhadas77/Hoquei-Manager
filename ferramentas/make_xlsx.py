import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
src, ids_path, out = sys.argv[1:4]
d = json.load(open(src, encoding='utf-8'))
ids = json.load(open(ids_path))
J = d['jogadores']; C = {c['id']: c for c in d['clubes']}
rows = []
for k in ids:
    j = J[k]; c = C[j['clube']]
    rows.append([j['id'], j['nome'], c['nome'], c['liga'], c['pais'], j['posicao'], j['idade'], j['nascimento'] or '', j['numero'], None])
order = {'Campeonato Placard':0}
rows.sort(key=lambda r: (r[4], r[3], r[2], r[1]))
print(len(rows), len(set(r[0] for r in rows)))
wb = Workbook(); ws = wb.active; ws.title = 'Sem nacionalidade'
F = 'Arial'; thin = Side(style='thin', color='D0D0D0')
ws['A1'] = 'Jogadores sem nacionalidade na base de dados v9 (' + str(len(rows)) + ')'
ws['A1'].font = Font(name=F, bold=True, size=14)
ws['A2'] = 'Preenche apenas a coluna J (amarela) com o país, escrito como no jogo (ex.: Portugal, Espanha, Argentina). Não alteres o ID.'
ws['A2'].font = Font(name=F, italic=True, size=10, color='555555')
hdr = ['ID base', 'Nome', 'Clube', 'Liga', 'País do clube', 'Posição', 'Idade', 'Nascimento', 'Nº', 'Nacionalidade (preencher)']
for i, h in enumerate(hdr, 1):
    cell = ws.cell(row=4, column=i, value=h)
    cell.font = Font(name=F, bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='1F2A44')
    cell.alignment = Alignment(horizontal='center', vertical='center'); cell.border = Border(bottom=thin)
yellow = PatternFill('solid', fgColor='FFFF00')
for r, row in enumerate(rows, 5):
    for i, v in enumerate(row, 1):
        cell = ws.cell(row=r, column=i, value=v)
        cell.font = Font(name=F, size=10); cell.border = Border(bottom=thin)
        if i in (7, 9): cell.alignment = Alignment(horizontal='center')
    ws.cell(row=r, column=10).fill = yellow
countries = ['Portugal','Espanha','Argentina','França','Itália','Suíça','Alemanha','Inglaterra','Chile','Brasil','Angola','Colômbia','México','Estados Unidos','Japão','Áustria','Países Baixos','Moçambique','Ucrânia','Andorra','Bélgica','Uruguai','Venezuela','Austrália','Nova Zelândia']
lst = wb.create_sheet('Países'); lst['A1'] = 'Países já usados no jogo'; lst['A1'].font = Font(name=F, bold=True)
for i, c in enumerate(countries, 2): lst.cell(row=i, column=1, value=c).font = Font(name=F)
lst.column_dimensions['A'].width = 22
dv = DataValidation(type='list', formula1="='Países'!$A$2:$A$" + str(len(countries) + 1), allow_blank=True, showErrorMessage=False)
dv.prompt = 'Escolhe da lista ou escreve outro país'; dv.showInputMessage = True
ws.add_data_validation(dv); dv.add('J5:J' + str(4 + len(rows)))
widths = [10, 30, 24, 28, 16, 14, 7, 12, 6, 26]
for i, w in enumerate(widths, 1): ws.column_dimensions[chr(64 + i)].width = w
ws.freeze_panes = 'A5'; ws.auto_filter.ref = 'A4:J' + str(4 + len(rows))
wb.save(out); print('saved', out)
