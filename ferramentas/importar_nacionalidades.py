"""Importa as nacionalidades preenchidas no Excel para a base de dados JSON.

  python ferramentas/importar_nacionalidades.py base/Jogadores_sem_nacionalidade.xlsx
  python ferramentas/importar_nacionalidades.py <excel> <base.json>

Lê a folha "Sem nacionalidade": ID na coluna A, nacionalidade na coluna J (a partir da linha 5).
Guarda uma cópia de segurança da base antes de escrever.
"""
import json, pathlib, shutil, sys
from openpyxl import load_workbook

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CONHECIDOS = {'Portugal','Espanha','Argentina','França','Itália','Suíça','Alemanha','Inglaterra','Chile','Brasil','Angola',
  'Colômbia','México','Estados Unidos','Japão','Áustria','Países Baixos','Moçambique','Ucrânia','Andorra','Bélgica',
  'Uruguai','Venezuela','Austrália','Nova Zelândia'}


def main():
    xlsx = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "base" / "Jogadores_sem_nacionalidade.xlsx")
    base = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else RAIZ / "base" / "hoquei_2026-27_v9.json")
    wb = load_workbook(xlsx, data_only=True)
    ws = wb["Sem nacionalidade"] if "Sem nacionalidade" in wb.sheetnames else wb.active
    novos = {}
    for row in ws.iter_rows(min_row=5, values_only=True):
        if not row or not row[0]:
            continue
        nat = (row[9] or "").strip() if len(row) > 9 and isinstance(row[9], str) else ""
        if nat:
            novos[str(row[0]).strip()] = nat
    if not novos:
        sys.exit("Não encontrei nenhuma nacionalidade preenchida na coluna J.")
    d = json.loads(base.read_text(encoding="utf-8"))
    por_id = {j["id"]: j for j in d["jogadores"]}
    desconhecidos = [i for i in novos if i not in por_id]
    alterados = 0
    for i, nat in novos.items():
        j = por_id.get(i)
        if j and j.get("nacionalidade") != nat:
            j["nacionalidade"] = nat
            alterados += 1
    copia = base.with_name(base.stem + ".antes-nacionalidades.json")
    if not copia.exists():
        shutil.copyfile(base, copia)
    base.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    sem_bandeira = sorted({n for n in novos.values() if n not in CONHECIDOS})
    print(f"Nacionalidades preenchidas no Excel: {len(novos)}")
    print(f"Jogadores atualizados na base: {alterados}")
    print(f"Cópia de segurança: {copia.name}")
    if desconhecidos:
        print(f"IDs que não existem na base ({len(desconhecidos)}): {', '.join(desconhecidos[:20])}")
    if sem_bandeira:
        print(f"Países ainda sem bandeira no jogo (acrescentar em FLAG_DEF): {', '.join(sem_bandeira)}")


if __name__ == "__main__":
    main()
