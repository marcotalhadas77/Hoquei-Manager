"""Tira do Excel Mestre do utilizador as datas de cada jornada das ligas jogáveis e grava base/calendario_ligas.json.

Uso:  python ferramentas/calendario_ligas.py "<caminho do Excel Mestre>"

Para cada jornada fica o dia em que se joga a maior parte dos jogos (sempre depois da jornada anterior).
Ligas sem datas no Excel não aparecem: o jogo põe-nas ao sábado, de semana a semana, sem jogos no Natal.
O patch v552 lê este ficheiro em cada construção."""
import collections, datetime, json, pathlib, re, sys

import openpyxl

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'base' / 'calendario_ligas.json'
EPOCA = '2026_27'

# prova do Excel -> ligas do jogo (nomes iguais aos de `leagues` no jogo); total = jornadas da liga real
LIGAS = {
    'POR_D1': (['Campeonato Placard'], 26),
    'POR_D2': (['2.ª Divisão · Norte', '2.ª Divisão · Sul'], 26),
    'POR_D3': (['3.ª Divisão · Norte A', '3.ª Divisão · Norte B', '3.ª Divisão · Sul A', '3.ª Divisão · Sul B'], 26),
    'ESP_01': (['OK Liga'], 26),
    'FRA_01': (['Nationale 1 Élite'], 22),
    'ITA_01': (['Serie A1'], 30),
    'GER_01': (['1. Bundesliga'], 15),
    'ENG_01': (['Premier League'], 10),
}

# jornadas que o Excel não tem: datas estimadas, aprovadas pelo utilizador (V5.55)
ESTIMADAS = {
    'ESP_01': {16: '2027-02-06', 17: '2027-02-13', 18: '2027-02-17', 19: '2027-02-20'},
}


def jornada(texto):
    m = re.search(r'(\d+)\s*ª\s*Jornada|Jornada\s*(\d+)|Spieltag Nr\.\s*(\d+)', texto or '')
    return int(next(g for g in m.groups() if g)) if m else None


def iso(v):
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.strftime('%Y-%m-%d')
    return str(v or '').strip()[:10]


def linhas(wb, nome):
    ws = wb[nome]
    it = ws.iter_rows(values_only=True)
    cab = [str(c or '').strip() for c in next(it)]
    for r in it:
        yield dict(zip(cab, r))


def main(xlsx):
    sys.stdout.reconfigure(encoding="utf-8")
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    jogos = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # prova -> jornada -> dia -> nº
    datas = collections.defaultdict(list)  # Itália/Inglaterra: dias com jogos (jornadas contadas por fim de semana)
    for r in linhas(wb, 'Partidas'):
        comp = str(r.get('competition_id') or '')
        if comp not in LIGAS or EPOCA not in str(r.get('edition_id') or ''):
            continue
        dia = iso(r.get('data_local'))
        if not dia:
            continue
        if comp in ('ITA_01', 'ENG_01'):
            datas[comp].append(dia)
            continue
        j = jornada(str(r.get('ronda_fonte') or '')) or jornada(str(r.get('fase_fonte') or ''))
        if j:
            jogos[comp][j][dia] += 1
    for r in linhas(wb, 'Calendários'):
        comp = str(r.get('competition_id') or '')
        if comp not in ('ESP_01', 'FRA_01') or EPOCA not in str(r.get('edition_id') or '') or r.get('tipo_registo') != 'datas_base':
            continue
        fase = str(r.get('fase_ou_evento') or '')
        if '*' in fase:  # data alternativa (asterisco): fica a data normal da jornada
            continue
        j = jornada(fase)
        dia = iso(r.get('data_inicio'))
        if j and dia and not jogos[comp].get(j):
            jogos[comp][j][dia] += 1
    for comp, ds in datas.items():  # sábado e domingo do mesmo fim de semana = a mesma jornada
        n, ult = 0, None
        for dia in sorted(ds):
            d = datetime.date.fromisoformat(dia)
            if ult is None or (d - ult).days > 2:
                n += 1
            ult = d
            jogos[comp][n][dia] += 1
    for comp, extra in ESTIMADAS.items():
        for j, dia in extra.items():
            if not jogos[comp].get(j):
                jogos[comp][j][dia] += 1
    out = {'epoca': 2026, 'fonte': pathlib.Path(xlsx).name, 'ligas': {}}
    for comp, (nomes, total) in LIGAS.items():
        J = {}
        ant = ''
        for j in sorted(jogos[comp]):
            cont = jogos[comp][j]
            cands = sorted((d for d in cont if d > ant), key=lambda d: (-cont[d], d))
            if cands:
                J[str(j)] = ant = cands[0]
        if not J:
            continue
        total = max(total, max(map(int, J)))
        for nome in nomes:
            out['ligas'][nome] = {'jornadas': J, 'total': total}
        print(comp, len(J), 'de', total, 'jornadas ·', min(J.values()), '→', max(J.values()))
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('gravado', OUT)


if __name__ == '__main__':
    main(sys.argv[1])
