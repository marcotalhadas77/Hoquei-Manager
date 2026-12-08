"""Histórico real das provas (V5.99: Portugal e Espanha).

Lê o texto bruto das páginas da Wikipédia guardadas em `base/historico/wiki/` e grava
`base/historico/portugal_espanha.json` com os campeões/vencedores de antes do jogo, já com os nomes dos clubes do jogo.

Nomes ligados à mão (`NOMES`): um nome real passa ao nome do clube no jogo; com «~» à frente fica só texto
(clube que não existe no jogo, ou outro clube com nome parecido — ex.: «Clube Futebol Benfica» não é o Benfica).
Um nome que não esteja na tabela pára a ferramenta: tem de ser decidido à mão.

Uso: python -I ferramentas/historico_dados.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
WIKI = ROOT / 'base' / 'historico' / 'wiki'
OUT = ROOT / 'base' / 'historico' / 'portugal_espanha.json'

NOMES = {
    # Portugal
    'SL Benfica': 'Benfica', 'Benfica': 'Benfica', 'Sporting CP': 'Sporting', 'Sporting': 'Sporting', 'FC Porto': 'FC Porto',
    'OC Barcelos': 'OC Barcelos', 'Oliveirense': 'UD Oliveirense', 'UD Oliveirense': 'UD Oliveirense', 'AD Valongo': 'AD Valongo',
    'AJ Viana': 'Juventude de Viana', 'Juventude de Viana': 'Juventude de Viana', 'Candelária SC': 'Candelária',
    'CD Paço de Arcos': 'CD Paço de Arcos', "CD Paço d'Arcos": 'CD Paço de Arcos', 'Clube Infante Sagres': 'Infante Sagres',
    'ACR Gulpilhares': 'ACD Gulpilhares', 'HC Turquel': 'HC Turquel', 'AD Sanjoanense': 'AD Sanjoanense', 'GDS Cascais': 'GDS Cascais',
    'Sesimbra': 'GD Sesimbra', 'AD Oeiras': 'AD Oeiras', 'AJ Salesiana': 'Juventude Salesiana', 'HC Sintra': 'HC Sintra',
    'Académico FC': 'Académico FC', 'Física Torres Vedras': 'AE Física', 'HC Braga': 'HC Braga', 'HA Cambra': 'HA Cambra',
    'Alenquer e Benfica': 'Alenquer e Benfica', 'SC Tomar': 'SC Tomar', 'Académica Coimbra': 'Académica',
    'Barcelinhos': '~Barcelinhos', 'GD CUF': '~GD CUF', 'Clube Atlético de Campo de Ourique': '~Campo de Ourique',
    'Campo de Ourique': '~Campo de Ourique', 'Clube Futebol Benfica': '~Clube Futebol Benfica', 'Estrela e Vigorosa': '~Estrela e Vigorosa',
    'GD Lourenço Marques (MOÇ)': '~GD Lourenço Marques (Moçambique)', 'Ferroviário de Lourenço Marques (MOÇ)': '~Ferroviário de Lourenço Marques (Moçambique)',
    'GD Banco Comercial Angola (ANG)': '~GD Banco Comercial de Angola (Angola)', 'S. Luanda e Benfica (ANG)': '~Sport Luanda e Benfica (Angola)',
    'AA Moçambique (MOÇ)': '~AA Moçambique (Moçambique)', 'AC Moçâmedes (ANG)': '~AC Moçâmedes (Angola)',
    'CD Malhangalene (MOÇ)': '~CD Malhangalene (Moçambique)', 'CD Malhangalene (Moçambique)': '~CD Malhangalene (Moçambique)',
    'SNECI Lourenço Marques (MOÇ)': '~SNECI Lourenço Marques (Moçambique)',
    # Espanha
    'FC Barcelona': 'FC Barcelona', 'Reus Deportiu': 'Reus Deportiu', 'Alnimar Reus Deportiu': 'Reus Deportiu',
    'Tecnol Reus Deportiu': 'Reus Deportiu', 'Reus Deportiu Miró': 'Reus Deportiu', 'Reus Deportiu Virginias': 'Reus Deportiu',
    'CE Noia': 'CE Noia', 'Noia Freixenet': 'CE Noia', 'CP Voltregà': 'CP Voltregà', 'Voltregá': 'CP Voltregà',
    'Igualada HC': 'Igualada HC', 'ONCE Igualada': 'Igualada HC', 'HC Liceo': 'HC Liceo', 'Liceo': 'HC Liceo',
    'Deportivo Liceo': 'HC Liceo', 'Liceo Caixa Galicia': 'HC Liceo', 'CP Vic': 'CP Vic', 'Roncato Patí Vic': 'CP Vic',
    'CP Tordera': 'CP Tordera', 'CP Vilanova': 'CP Vilanova', 'CP Vilafranca': 'CP Vilafranca', 'CE Vendrell': 'CE Vendrell',
    'CH Caldes': 'CH Caldes', 'CP Calafell': 'CP Calafell', 'CH Mataró': 'CH Mataró', 'CH Cerdanyola': 'Cerdanyola CH',
    'RCD Español': 'RCD Espanyol', 'CAA Dominicos': 'Dominicos HC', 'AA Dominicos': 'Dominicos HC', 'GEiEG Girona': 'GEIEG',
    'Hoquei Club Sant Just': 'HC Sant Just', 'Club Esportiu Lleida Llista Blava': 'CE Lleida',
    'HC Sentmenat': '~HC Sentmenat', 'CE Arenys de Munt': '~CE Arenys de Munt', 'CP Cibeles': '~CP Cibeles', 'HC Piera': '~HC Piera',
    'CP Flix': '~CP Flix', 'CN Reus Ploms': '~CN Reus Ploms', 'Arrahona de Sabadell': '~Arrahona de Sabadell',
    'Unión Barcelona': '~Unión Barcelona', 'Club Patí': '~Club Patí', 'Girona CH': '~Girona CH', 'CA Montemar': '~CA Montemar',
    'Blanes HCF': '~Blanes HCF',
}
SEDES = {  # sedes em português de Portugal / nome local
    'La Coruña': 'Corunha', 'Gerona': 'Girona', 'Lérida': 'Lleida', 'Vich': 'Vic', 'San Sadurní de Noya': "Sant Sadurní d'Anoia",
    'Sardañola del Vallés': 'Cerdanyola del Vallès', 'San Hipólito de Voltregá': 'Sant Hipòlit de Voltregà',
    'Villanueva y Geltrú': 'Vilanova i la Geltrú', 'Palma de Mallorca': 'Palma de Maiorca', 'Alcoy': 'Alcoi', 'Sevilla': 'Sevilha',
    'San Carlos de la Rápita': 'Sant Carles de la Ràpita', 'Puentes de García Rodríguez': 'As Pontes', 'Valencia': 'Valência',
    'Murcia': 'Múrcia', 'Vendrell': 'El Vendrell', 'Ida y vuelta': 'Duas mãos', 'duas mãos': 'Duas mãos',
    'Oliv. Azeméis': 'Oliveira de Azeméis', 'V. Franca Xira': 'Vila Franca de Xira', 'S. J. Madeira': 'São João da Madeira',
    'Oliv. Hospital': 'Oliveira do Hospital', 'Angra Heroísmo': 'Angra do Heroísmo', 'Figueira Foz': 'Figueira da Foz',
    'Carregal Sal': 'Carregal do Sal', 'Madalena Pico': 'Madalena do Pico',
}


def clean(s):
    s = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\{\{(?:flagicon|bandeira|band|flag|bandeirola|PORb)[^}]*\}\}", "", s, flags=re.I)
    s = re.sub(r"\{\{[^{}]*?\|([^{}|]*)\}\}", r"\1", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", s, flags=re.I)
    s = re.sub(r"'''?|<br\s*/?>|<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def cells_of(line):
    line = line[1:] if line[:1] in '|!' else line
    out = []
    for p in re.split(r"\|\||!!", line):
        m = re.match(r'^\s*((?:[a-z-]+\s*=\s*("[^"]*"|\S+)\s*)+)\|(?!\|)(.*)$', p, flags=re.I | re.S)
        span = 1
        if m:
            am = re.search(r'colspan\s*=\s*"?(\d+)', m.group(1), re.I)
            if am:
                span = int(am.group(1))
            p = m.group(3)
        out.append((clean(p), span))
    return out


def tables(text):
    res, cur, row = [], None, None
    for ln in text.split('\n'):
        s = ln.strip()
        if s.startswith('{|'):
            cur, row = {'head': [], 'rows': []}, None
            continue
        if cur is None:
            continue
        if s.startswith('|}'):
            if row:
                cur['rows'].append(row)
            res.append(cur)
            cur = None
            continue
        if s.startswith('|-'):
            if row:
                cur['rows'].append(row)
            row = []
            continue
        if s.startswith('!'):
            cur['head'] += [c for c, _ in cells_of(s)]
            continue
        if s.startswith('|+'):
            continue
        if s.startswith('|'):
            if row is None:
                row = []
            for c, sp in cells_of(s):
                row += [c] + [''] * (sp - 1)
        elif row and s:
            row[-1] = (row[-1] + ' ' + clean(s)).strip()
    return res


def table_with(fname, word):
    ts = tables((WIKI / fname).read_text(encoding='utf-8'))
    return [t for t in ts if any(word in h for h in t['head'])][0]


FALTA = set()


def nome(raw):
    t = re.sub(r"^\|\s*", "", raw or '').strip()
    t = re.sub(r"\]\]", "", t)
    t = re.sub(r"\s*\(\d+\)$", "", t).strip()   # «SL Benfica (25)» = n.º do título
    if not t:
        return None
    if t not in NOMES:
        FALTA.add(t)
        return t
    return NOMES[t]


def nomes(raw):
    """«FC Porto e OC Barcelos» (meias-finais) → duas equipas; «Alenquer e Benfica» é um só clube."""
    t = re.sub(r"\s*\(\d+\)$", "", (raw or '').strip())
    if not t:
        return []
    if t in NOMES or ' e ' not in t:
        return [nome(t)]
    return [nome(x) for x in t.split(' e ')]


def epoca(y):
    """2025 → '2025/26' (época que começa nesse ano)."""
    return f"{y}/{str(y + 1)[-2:]}"


def ep_wiki(s):
    m = re.match(r"(\d{4})\s*[–-]\s*(\d{2,4})", s)
    return epoca(int(m.group(1))) if m else None


def sede(s):
    s = clean(s or '').strip()
    return SEDES.get(s, s) or None


def placard():
    t = table_with('pt_Campeonato_Português_de_Hóquei_em_Patins.txt', 'Campeão')
    rows = []
    for r in t['rows']:
        ep = ep_wiki(r[0])
        if not ep:
            continue
        a = r[1] if len(r) > 1 else ''
        if not a or a.startswith('Campeonato não disputado'):
            rows.append({'y': ep, 'nota': 'Não se disputou: jogou-se a Taça de Portugal em formato de liga'})
            continue
        if a.startswith('Campeonato cancelado'):
            rows.append({'y': ep, 'nota': 'Campeonato cancelado (pandemia)'})
            continue
        rows.append({'y': ep, 'a': nomes(a), 'b': nomes(r[2]), 'c': nomes(r[3])})
    return rows


def okliga():
    t = table_with('es_OK_Liga.txt', 'Primero')
    return [{'y': epoca(int(r[1]) - 1), 'a': nomes(r[4]), 'b': nomes(r[5]), 'c': nomes(r[6])} for r in t['rows']]


def taca_portugal():
    t = table_with('pt_Taça_de_Portugal_de_Hóquei_em_Patins.txt', 'Vencedor')
    rows = []
    for r in t['rows']:
        y = r[0]
        if y.startswith('1965'):
            rows.append({'y': '1964/65 a 1974/75', 'nota': 'Não se realizou'})
            continue
        ep = ep_wiki(y) or (epoca(int(y) - 1) if re.fullmatch(r'\d{4}', y) else None)
        if not ep:
            continue
        if r[1].startswith('Anulada'):
            rows.append({'y': ep, 'nota': 'Anulada (pandemia)'})
            continue
        res = r[2] if len(r) > 2 else ''
        loc = r[4] if len(r) > 4 else ''
        s = 'Duas mãos' if ' / ' in res else ('Porto e Lisboa (liga)' if res == 'Poule' else sede(loc))
        rows.append({'y': ep, 'a': nomes(r[1]), 'b': nomes(r[3]), 's': s})
    return rows


def supertaca_pt():
    t = table_with('pt_Supertaça_António_Livramento.txt', 'Vencedor')
    rows = []
    for r in t['rows']:
        y = int(r[0])
        if r[1].startswith('Não realizada'):
            rows.append({'y': epoca(y), 'nota': 'Não se realizou'})
            continue
        rows.append({'y': epoca(y), 'a': nomes(r[1]), 'b': nomes(r[2])})
    return rows


def elite_cup():
    t = table_with('pt_Elite_Cup_de_Hóquei_em_Patins.txt', 'Vencedor')
    rows = []
    for r in t['rows']:
        y = int(r[0])
        if y >= 2026:   # a de 2026 já é jogada na carreira
            continue
        if r[1].startswith('Edição não realizada'):
            rows.append({'y': epoca(y), 'nota': 'Não se realizou (pandemia)'})
            continue
        rows.append({'y': epoca(y), 'a': nomes(r[1]), 'b': nomes(r[3]), 's': sede(r[4])})
    return rows


def copa_del_rey():
    t = table_with('es_Copa_del_Rey_de_hockey_patines.txt', 'Campeón')
    rows = []
    for r in t['rows']:
        y = int(r[1])
        if y >= 2027:
            continue
        rows.append({'y': epoca(y - 1), 'a': nomes(r[3]), 'b': nomes(r[4]), 's': sede(r[2].replace(' / ', ' e '))})
    return rows


def supertaca_es():
    t = table_with('es_Supercopa_de_España_de_hockey_patines.txt', 'Campeón')
    rows = []
    for r in t['rows']:
        if not re.fullmatch(r'\d{4}', r[1] or ''):
            continue
        y = int(r[1])
        if y >= 2026:   # a de 2026 já é jogada na carreira
            continue
        rows.append({'y': epoca(y), 'a': nomes(r[2]), 'b': nomes(r[4]), 's': sede(r[5])})
    return rows


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    data = {
        'Campeonato Placard': {'src': 'Wikipédia · Campeonato Português de Hóquei em Patins (desde 1938/39)', 'rows': placard()},
        'OK Liga': {'src': 'Wikipédia · OK Liga (desde 1969/70)', 'rows': okliga()},
        'Taça de Portugal': {'src': 'Wikipédia · Taça de Portugal de Hóquei em Patins (desde 1962/63)', 'rows': taca_portugal()},
        'Supertaça António Livramento': {'src': 'Wikipédia · Supertaça António Livramento (desde 1982)', 'rows': supertaca_pt()},
        'Elite Cup': {'src': 'Wikipédia · Elite Cup (desde 2016)', 'rows': elite_cup()},
        'Copa del Rey': {'src': 'Wikipédia · Copa del Rey de hockey patines (desde 1944)', 'rows': copa_del_rey()},
        'Supertaça de Espanha': {'src': 'Wikipédia · Supercopa de España de hockey patines (desde 1984)', 'rows': supertaca_es()},
    }
    if FALTA:
        print('Nomes por decidir (acrescentar a NOMES):')
        for t in sorted(FALTA):
            print('  ', repr(t))
        sys.exit(1)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, v in data.items():
        print(f"{k}: {len(v['rows'])} linhas, {v['rows'][-1]['y']} → {v['rows'][0]['y']}")


if __name__ == '__main__':
    main()
