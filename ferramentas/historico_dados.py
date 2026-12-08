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
    # França
    'SCRA Saint-Omer': 'SCRA Saint-Omer', 'HC Quévert': 'Dinan Quévert HC', 'LV La Roche-sur-Yon': 'La Vendéenne',
    'LV La Roche sur Yon': 'La Vendéenne', 'US Coutras': 'US Coutras', 'SA Mérignac': 'SA Mérignac', 'Nantes ARH': 'Nantes ARH',
    'SPRS Ploufragan': 'SPRS Ploufragan', 'RAC Saint-Brieuc': 'RAC Saint-Brieuc', 'RAC St-Brieuc': 'RAC Saint-Brieuc',
    'ROC Vaulx en Velin': 'ROC Vaulx-en-Velin', 'ROC Vaulx-en-Velin': 'ROC Vaulx-en-Velin', 'SA Gazinet-Cestas': 'SA Gazinet-Cestas',
    'SA Gazinet': 'SA Gazinet-Cestas', 'RS Gujan-Mestras': 'RS Gujan-Mestras', 'CS Noisy-le-Grand': 'CS Noisy Le Grand',
    'RHC Lyon': 'RHC Lyon', 'Biarritz OL': 'Biarritz Olympique',
    'HC Orléans': '~HC Orléans', 'HC Fresnoy': '~HC Fresnoy', 'Paris HC': '~Paris HC', 'Rink Burdigalien': '~Rink Burdigalien',
    'Stade Bordeaux UC': '~Stade Bordeaux UC', 'Wattrelos HC': '~Wattrelos HC', 'FC Lyon': '~FC Lyon',
    'Girondins ASP Bordeaux': '~Girondins ASP Bordeaux', 'ASPTT Bordeaux': '~ASPTT Bordeaux', 'Burdigala HC': '~Burdigala HC',
    'Burdigala Bordeaux': '~Burdigala HC', 'AC Bretons de la Loire': '~AC Bretons de la Loire',
    'Metallo Sport Chantenay': '~Metallo Sport Chantenay',
    # Alemanha
    'RESG Walsum': 'RESG Walsum', 'RSC Cronenberg': 'RSC Cronenberg', 'SK Germania Herringen': 'Germania Herringen',
    'ERG Iserlohn': 'ERG Iserlohn', 'IG Remscheid': 'IGR Remscheid', 'IGR Remscheid': 'IGR Remscheid', 'RSC Darmstadt': 'RSC Darmstadt',
    'TuS Düsseldorf-Nord': 'Dusseldorf-Nord', 'RSV Weil': '~RSV Weil', 'GRSC Mönchengladbach': '~GRSC Mönchengladbach',
    'TV Dortmund-Mengede': '~TV Dortmund-Mengede', 'TV Friesen Wuppertal': '~TV Friesen Wuppertal', 'RSC Berlin': '~RSC Berlin',
    'RSK Breslau': '~RSK Breslau', 'RSV Stuttgart': '~RSV Stuttgart', 'SVR Berlin': '~SVR Berlin', 'RSC Hannover': '~RSC Hannover',
    'REC Nürnberg': '~REC Nürnberg', 'RSEV Stuttgart': '~RSEV Stuttgart', 'Stuttgarter SRC': '~Stuttgarter SRC',
    '1. FC Nürnberg': '~1. FC Nürnberg', 'Post SV Nürnberg': '~Post SV Nürnberg', 'TuS Eintracht Dortmund': '~TuS Eintracht Dortmund',
    'SpVgg Herten': '~SpVgg Herten', 'Stuttgarter ERC': '~Stuttgarter ERC', 'TSG Darmstadt': '~TSG Darmstadt', 'VfL Hüls': '~VfL Hüls',
    'TGS Ober-Ramstadt': '~TGS Ober-Ramstadt',
    # Suíça
    'Montreux HC': 'Montreux HC', 'Genève RHC': 'Genève RHC', 'SC Thunerstern': 'SC Thunerstern', 'RHC Wimmis': 'RHC Wimmis',
    'RSC Uttigen': 'RSC Uttigen', 'RHC Diessbach': 'RHC Diessbach', 'RC Biasca': 'RC Biasca', 'RHC Gipf-Oberfrick': 'RHC Gipf-Oberfrick',
    'RHC Dornbirn (A)': 'RHC Dornbirn', 'RSV Weil am Rhein (D)': '~RSV Weil am Rhein (Alemanha)', 'RC Zürich': '~RC Zürich',
    'RS Zürich': '~RS Zürich', 'Lausanne HC': '~Lausanne HC', 'Lausanne Roller Club': '~Lausanne Roller Club', 'RS Basel': '~RS Basel',
    'Vevey HC': '~Vevey HC', 'Villeneuve HC': '~Villeneuve HC',
    # Argentina (liga nacional = Superliga Argentina no jogo)
    'Richet-Zapata': 'Richet Zapata', 'Centro Valenciano': 'Valenciano', 'Olimpia Patin Club Trinidad': 'Olimpia',
    'Olímpia Patín Club Trinidad': 'Olimpia', 'Olímpia': 'Olimpia', 'Lomas de Rivadavia': 'Lomas', 'Leonardo Murialdo': 'Murialdo',
    'Concepción Patín Club': 'CPC', 'U.V.T': 'UVT', 'U.V.T.': 'UVT', 'Banco Hispano': 'Hispano', 'SEC': 'SEC',
    'Banco Mendoza': 'Banco Mendoza', 'Petroleros-YPF': 'Petroleros', 'Andes Talleres': 'A. Talleres',
    'Club Deportivo Unión Estudiantil': 'Estudiantil', 'Rivadavia': '~Rivadavia', 'Club Atlético Unión': 'Unión',
    'Club Unión Deportiva Bancaria': 'Bancaria', 'Social': 'Social', 'Palmira': 'Palmira',
}
# Itália: nome da predefinição «Hockey su pista X» da Wikipédia italiana → clube do jogo
NOMES_IT = {
    'Novara': '~Hockey Novara', 'Triestina': '~Triestina', 'Trissino': 'Hockey Trissino', 'Forte dei Marmi': 'HC Forte dei Marmi',
    'Monza': 'HRC Monza', 'Follonica': 'Follonica Hockey', 'Amatori Lodi': 'Amatori Lodi', 'Valdagno': 'HC Valdagno',
    'Roller Monza': '~Roller Monza', 'Breganze': 'Hockey Breganze', 'Bassano': 'Hockey Bassano', 'CGC Viareggio': 'CGC Viareggio',
    'Amatori Vercelli': 'Amatori Vercelli', 'Prato': 'Hockey Prato', 'Sarzana': 'Hockey Sarzana', 'Amatori Modena': 'Amatori Modena',
    'Sempione Milano': '~Sempione Milano', 'Reggiana': '~Reggiana', 'Pordenone': 'Hockey Pordenone', 'Seregno': 'Seregno Hockey',
    'Salerno': '~Salerno', 'Pola': '~Pola', 'Milan': '~Milan', 'Lodi': '~HC Lodi', 'Grosseto': 'CP Grosseto',
    'Giovinazzo': 'AFP Giovinazzo', 'AFP Giovinazzo': 'AFP Giovinazzo', 'Edera': '~Edera Trieste', 'DLF Trieste': '~DLF Trieste',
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
    'Genf': 'Genebra', 'Zürich': 'Zurique', 'Basel': 'Basileia', 'Luzern': 'Lucerna', 'Bern': 'Berna',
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
    if (raw or '').strip() == 'n/a':
        return []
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


def nome_it(key):
    key = key.strip()
    if key not in NOMES_IT:
        FALTA.add('IT:' + key)
        return key
    return NOMES_IT[key]


def serie_a1():
    """Predefinição «Albo d'oro»: uma linha por campeonato (só o campeão)."""
    rows = []
    for ln in (WIKI / 'it_Template_Albo_d_oro_Campionato_italiano_di_hockey_su_pista.txt').read_text(encoding='utf-8').split('\n'):
        if ln.startswith('* Dal 1943'):
            rows.append({'y': '1943 e 1944', 'nota': 'Não se disputou (guerra)'})
            continue
        m = re.match(r"\* \[\[[^|\]]*\|([^\]]+)\]\]:\s*(.*)$", ln)
        if not m:
            continue
        y = m.group(1).strip()
        y = f"{y[:4]}/{y[-2:]}" if '-' in y else y
        k = re.search(r"\{\{Hockey su pista ([^|}]+)", m.group(2))
        if not k:
            rows.append({'y': y, 'nota': 'Título não atribuído (pandemia)'})
            continue
        rows.append({'y': y, 'a': [nome_it(k.group(1))]})
    return rows[::-1]


def por_equipa_it(fname):
    """Tabelas «Squadra · Vittorie · Finale · Anni Vittorie · Anni Finale» → {ano: [vencedor, finalista]}."""
    t = tables((WIKI / fname).read_text(encoding='utf-8'))[0]
    anos = {}
    for r in t['rows']:
        r = list(r)
        if '}}' not in r[0]:
            r = [r[0] + '|' + r[1]] + r[2:]
        k = re.search(r"Hockey su pista ([^|}]+)", r[0]).group(1)
        for col, pos in ((3, 0), (4, 1)):
            for y in re.findall(r"\d{4}", r[col] if len(r) > col else ''):
                anos.setdefault(int(y), [None, None])[pos] = nome_it(k)
    return anos


def coppa_italia():
    anos = por_equipa_it('it_Coppa_Italia__hockey_su_pista_.txt')
    return [{'y': epoca(y - 1), 'a': [w] if w else [], 'b': [f] if f else []} for y, (w, f) in sorted(anos.items(), reverse=True) if w]


def supercoppa_it():
    anos = por_equipa_it('it_Supercoppa_italiana__hockey_su_pista_.txt')
    return [{'y': epoca(y), 'a': [w] if w else [], 'b': [f] if f else []} for y, (w, f) in sorted(anos.items(), reverse=True) if w and y < 2026]


def n1_elite():
    ts = tables((WIKI / 'fr_Championnat_de_France_de_rink_hockey.txt').read_text(encoding='utf-8'))
    rows = []
    for t in ts[:4]:
        for r in t['rows']:
            s = r[0]
            y = f"{s[:4]}/{s[-2:]}" if '-' in s else s
            a = re.sub(r"\s*\{\{Article.*$", "", r[1]).strip()
            if a in ('Non joué', 'Non attribué'):
                rows.append({'y': y, 'nota': 'Não se disputou' if a == 'Non joué' else 'Título não atribuído (pandemia)'})
                continue
            row = {'y': y}
            if ' ou ' in a:
                row['a'] = [nome(x) for x in a.split(' ou ')]
                row['j'] = {'a': 'ou'}
            else:
                row['a'] = [nome(x) for x in a.split(' + ')]
            if len(t['head']) > 2:
                row['b'] = nomes(r[2])
                row['c'] = nomes(r[3])
            rows.append(row)
    return rows[::-1]


def coupe_france():
    t = table_with('fr_Coupe_de_France_masculine_de_rink_hockey.txt', 'Finaliste')
    rows = []
    for r in t['rows']:
        y = ep_wiki(r[1].replace('texte=', ''))
        if r[2].startswith('Titre non attribué'):
            rows.append({'y': y, 'nota': 'Não se realizou (pandemia)'})
            continue
        rows.append({'y': y, 'a': nomes(r[2]), 'b': nomes(r[3])})
    return rows[::-1]


def supercoupe_france():
    t = table_with('fr_Supercoupe_de_France_de_rink_hockey.txt', 'Second')
    rows = []
    for r in t['rows']:
        y = int(r[0])
        if r[1].startswith('Non disputé'):
            rows.append({'y': epoca(y), 'nota': 'Não se realizou (pandemia)'})
            continue
        rows.append({'y': epoca(y), 'a': nomes(r[1]), 'b': nomes(r[2])})
    return rows[::-1]


def ep_de(s):
    """«1986» fica; «1991/92» e «1999/2000» → «1999/00»."""
    m = re.match(r"(\d{4})/(\d{2,4})", s)
    return f"{m.group(1)}/{m.group(2)[-2:]}" if m else s


def bundesliga():
    rows = []
    txt = (WIKI / 'de_Deutscher_Meister__Rollhockey_.txt').read_text(encoding='utf-8')
    for ln in txt.split('\n'):
        if ln.startswith('==') and rows:
            break
        m = re.match(r"\* (\d{4}(?:/\d{2})?): (.*)$", ln)
        if not m or int(m.group(1)[:4]) < 1910:   # 1905–1909: campeonatos não oficiais
            continue
        a = clean(m.group(2))
        if a in ('-', '–', ''):
            rows.append({'y': m.group(1), 'nota': 'Não se disputou' if int(m.group(1)[:4]) < 2000 else 'Não se disputou (pandemia)'})
            continue
        rows.append({'y': m.group(1), 'a': nomes(a)})
    return rows[::-1]


def driv_pokal():
    t = table_with('de_Deutscher_Rollhockey_Pokal.txt', 'Pokalsieger')
    rows = []
    for r in t['rows']:
        if not re.fullmatch(r"\d{4}(/\d{2,4})?", r[0] or ''):
            continue
        y = ep_de(r[0])
        if r[1] == 'kein Sieger':
            rows.append({'y': y, 'nota': 'Não se realizou' + (' (pandemia)' if y >= '2019' else '')})
            continue
        par = [x.strip() for x in r[3].split('–')] if '–' in (r[3] if len(r) > 3 else '') else []
        fin = [x for x in par if x != r[1]]
        rows.append({'y': y, 'a': nomes(r[1]), 'b': nomes(fin[0]) if fin else []})
    return rows[::-1]


def taca_suica():
    t = table_with('de_Schweizer_Cup__Rollhockey_.txt', 'Cupsieger')
    rows = []
    for r in t['rows']:
        y = int(r[0])
        if r[1].startswith(('nicht ausgetragen', 'abgesagt')):
            rows.append({'y': epoca(y - 1), 'nota': 'Não se realizou' + (' (pandemia)' if 'COVID' in r[1] else '')})
            continue
        s = 'Duas mãos' if ' / ' in r[3] else sede(r[4])
        rows.append({'y': epoca(y - 1), 'a': nomes(r[1]), 'b': nomes(r[2]), 's': s})
    return rows[::-1]


def superliga_ar():
    ts = tables((WIKI / 'es_Liga_Argentina_de_Hockey_sobre_Patines___Serie_A1.txt').read_text(encoding='utf-8'))
    t = [t for t in ts if t['rows'] and re.fullmatch(r'\d{4}', t['rows'][0][0] if t['rows'][0] else '') and len(t['rows']) > 20][0]
    return [{'y': r[0], 'a': nomes(r[1]), 'b': nomes(r[2])} for r in t['rows'] if r and re.fullmatch(r'\d{4}', r[0])]


# V6.02 · nomes das divisões abaixo (feitos à mão; «~» = só texto)
NOMES.update({
    # Portugal
    'A Juventude de Viana': 'Juventude de Viana', 'AC Sismaria': '~AC Sismaria', 'ACR Santa Cita': 'ACR Santa Cita',
    'AD "Os Limianos"': '~AD Os Limianos', 'AD Pasteleira': '~AD Pasteleira', 'AD Valongo "B"': 'AD Valongo B', 'AD Valongo B': 'AD Valongo B',
    'ADJ Vila-Praia': 'ADJ Vila Praia', 'AE Fisica de Torres Vedras': 'AE Física', 'AE Física D': '~AE Física D',
    'AHC Santa Cruz': '~AHC Santa Cruz', 'APDG Penafiel': '~APDG Penafiel', 'Alcobacense': 'Alcobacense', 'Associação Alcobacense CD': 'Alcobacense',
    'Associação Académica da Amadora': '~AA Amadora', 'Associação Académica de Coimbra': 'Académica', 'Associação Académica de Espinho': 'AA Espinho',
    'Bibioteca Instrucao e Recreio': 'Biblioteca IR', 'Biblioteca Instrucão e Recreio': 'Biblioteca IR', 'Biblioteca IR': 'Biblioteca IR',
    'C Infante Sagres': 'Infante Sagres', 'CA Campo Ourique': '~CA Campo de Ourique', 'CA Campo de Ourique': '~CA Campo de Ourique', 'CA Feira': 'CA Feira',
    'CART/Superinertes': '~CART/Superinertes', 'CD Boliqueime': 'CD Boliqueime', 'CD Ferpinta': '~CD Ferpinta', 'CD Nortecoope': '~CD Nortecoope',
    'CD Póvoa': 'CD Póvoa', 'Clube Desportivo da Póvoa': 'CD Póvoa', 'CD São Roque': '~CD São Roque', 'CD Torres Novas': '~CD Torres Novas',
    'CF "Os Belenenses"': '~CF Os Belenenses', 'CF Estremoz': '~CF Estremoz', 'CH Carvalhos': 'CH Carvalhos', 'CP Sobreira': 'CP Sobreira',
    'CPRF Lavra': 'CRPF Lavra', 'CRPF Lavra': 'CRPF Lavra', 'Escola Livre Azeméis': 'Escola Livre', 'Escola Livre de Azeméis': 'Escola Livre',
    'FC Alverca': '~FC Alverca', 'FC Bom Sucesso': '~FC Bom Sucesso', 'FC Porto "B"': 'FC Porto B', 'Famalicense AC': 'Famalicense',
    'GD CRIAR-T': 'CRIAR-T', 'GD Lisgas': '~GD Lisgas', 'GD Mundet': '~GD Mundet', 'GD Sesimbra': 'GD Sesimbra', 'GRF Murches': 'GRF Murches',
    'HC "Os Tigres"': 'HC Tigres', 'Hoquei Clube "Os Tigres"': 'HC Tigres', 'HC Lourinhã': '~HC Lourinhã', 'HC Maia': 'HC Maia',
    'HC Mealhada': 'HC Mealhada', 'HCP Grândola': 'HCP Grândola', 'Hóquei Académico de Cambra': 'HA Cambra',
    'Juventude Ouriense': 'Juventude Ouriense', 'Juventude Pacense': 'Juventude Pacense', 'LRM Algés': '~LRM Algés', 'Marítimo SC': '~Marítimo SC',
    'OC Barcelos "B"': 'OC Barcelos B', 'OH Sports': 'AD OH Sports', 'Parede FC': 'Parede FC',
    "Riba D'Ave HC": 'Riba d´Ave', "Riba d'Ave": 'Riba d´Ave', "Riba d'Ave HC": 'Riba d´Ave', 'Sporting C. Tomar': 'SC Tomar',
    'S Alenquer B': 'Alenquer e Benfica B', 'Sport Alenquer e Benfica': 'Alenquer e Benfica', 'SC Marinhense': 'SC Marinhense',
    'SL Benfica "B"': 'Benfica B', 'Santos Venda Nova': '~Santos Venda Nova', 'Seixal FC': '~Seixal FC', 'Sporting CP "B"': 'Sporting B',
    'Termas OC': 'Termas OC', 'UDC Nafarros': '~UDC Nafarros', 'UF Entroncamento': 'UF Entroncamento', 'VSC Barcelinhos': '~VSC Barcelinhos',
    'Valença HC': 'Valença HC',
    # Espanha (OK Liga Plata e Bronce)
    'A.C. Ordes': 'Acordes', 'Alameda de Osuna': 'CD Alameda de Osuna', 'C.D. Alameda de Osuna': 'CD Alameda de Osuna',
    'Asturhockey Club Patín': '~Asturhockey CP', 'Blanes H.C.F.': '~Blanes HCF', 'C. Hoquei Cerdanyola': 'Cerdanyola CH', 'C.H. Cerdanyola': 'Cerdanyola CH',
    'C.A. Montemar': '~CA Montemar', 'C.A.A. Dominicos': 'Dominicos HC', 'C.D. Femsa': '~CD Femsa', 'C.E. Arenys de Munt': '~CE Arenys de Munt',
    'C.E. Molins de Rei': '~CE Molins de Rei', 'C.E. Noia': 'CE Noia', 'C.E. Noia B': 'CE Noia B', 'C.E. Sabadell': '~CE Sabadell',
    'C.E. Vendrell': 'CE Vendrell', "Club d'Esports Vendrell": 'CE Vendrell', 'C.H. Caldes': 'CH Caldes', 'Club Hoquei Caldes': 'CH Caldes',
    'C.H. Lloret': 'CH Lloret', 'Club Hoquei Lloret': 'CH Lloret', 'C.H. Mataró': 'CH Mataró', 'Club Hoquei Mataró': 'CH Mataró',
    'C.H. Ripollet': '~CH Ripollet', 'C.H. Sant Feliu': '~CH Sant Feliu', 'C.H. Vila-Seca': 'CH Vila-seca', 'C.N. Reus Ploms': '~CN Reus Ploms',
    'C.P. Alcobendas': 'CP Alcobendas', 'C.P. Alcorcón': 'CP Alcorcón', 'C.P. Alhambra': 'CP Alhambra Cájar', 'C.P. Areces': '~CP Areces',
    'C.P. Calafell': 'CP Calafell', 'C.P. Calafell l': 'CP Calafell', 'Club Patí Calafell': 'CP Calafell', 'C.P. Cibeles': '~CP Cibeles',
    'C.P. Claret': '~CP Claret', 'C.P. Claret B': '~CP Claret B', 'C.P. Jonquerenc': '~CP Jonquerenc', 'C.P. Las Rozas': 'CP Las Rozas',
    'C.P. Macarena': '~CP Macarena', 'C.P. Manlleu': 'CP Manlleu', 'Club Patí Manlleu': 'CP Manlleu', 'C.P. Mieres': 'CP Mieres',
    'C.P. Monjos': '~CP Monjos', 'C.P. Santo Domingo': '~CP Santo Domingo', 'C.P. Sitges': '~CP Sitges', 'C.P. Tenerife': '~CP Tenerife',
    'C.P. Vic': 'CP Vic', 'Club Patí Vic': 'CP Vic', 'C.P. Vilafranca': 'CP Vilafranca', 'C.P. Vilanova': 'CP Vilanova', 'C.P.P. Raspeig': 'CPP Raspeig',
    'Club Hoquei Palafrugell': 'CH Palafrugell', 'Club Patí Flix': '~CP Flix', 'Club Patí Taradell': '~CP Taradell', 'Club Patí Tordera': 'CP Tordera',
    'Club Patí Voltregà': 'CP Voltregà', 'Club Patín Cerceda': '~CP Cerceda', 'Coma Cros Salt': '~Coma Cros Salt', 'Compañía de María': '~Compañía de María',
    'Escola Lubians': 'Lubiáns', 'F.C. Barcelona B': 'FC Barcelona B', 'GEIEG': 'GEIEG', 'Girona Club de Hoquei': '~Girona CH',
    'H.C. Alpicat': '~HC Alpicat', 'Hoquei Club Alpicat': '~HC Alpicat', 'H.C. Liceo': 'HC Liceo', 'H.C. Piera': '~HC Piera', 'H.C. Ripoll': '~HC Ripoll',
    'Hockey C. Sentmenat': '~HC Sentmenat', 'Igualada H.C.': 'Igualada HC', 'Igualada H.C. B': 'Igualada HC B', 'Liceo La Paz': '~Liceo La Paz',
    'Lleida Llista Blava': 'CE Lleida', 'Mollet H.C.': '~Mollet HC', 'P.H.C. Sant Cugat': 'PHC Sant Cugat', 'PAS Alcoy': 'PAS Alcoi',
    'R.C. Jolaseta': 'RC Jolaseta', 'Rivas Las Lagunas': 'Rivas Las Lagunas', 'Rivas Las Lagunas B': 'Rivas Las Lagunas B', 'Roller Oviedo': 'Oviedo Roller',
    'SHUM Maçanet': 'SHUM Maçanet', 'SHUM Maçanet B': '~SHUM Maçanet B', 'Sferic Terrassa': '~Sferic Terrassa', 'Sporting Alcoy': 'Sporting Alcoi',
    'U.D. Horta': '~UD Horta', 'U.D.C. Rochapea': '~UDC Rochapea', 'Vigo Stick H.C.': '~Vigo Stick HC',
})
NOMES_IT.update({
    'Amatori Reggio Emilia': '~Amatori Reggio Emilia', 'Arengo': '~Arengo', 'Azzurra Novara': 'Azzurra Novara',
    'Bassano (B)': 'Hockey Bassano B', 'Breganze (B)': 'Hockey Breganze B', 'CGC Viareggio (B)': 'CGC Viareggio B', 'CRDA Monfalcone': '~CRDA Monfalcone',
    'Castiglione': 'HC Castiglione', 'Castiglione (B)': 'HC Castiglione B', 'Centrosport Valdagno': '~Centrosport Valdagno',
    'Correggio': 'Correggio Hockey', 'Correggio (B)': 'Correggio Hockey B', 'DLF Trieste (B)': '~DLF Trieste B', 'Enal Pinsport Treviso': '~Enal Pinsport Treviso',
    'F.G.C. "Sandro Italico Mussolini"': '~FGC Sandro Italico Mussolini', 'F.G.C. Bologna': '~FGC Bologna', 'Follonica (B)': 'Follonica Hockey B',
    'Frogs Seregno': '~Frogs Seregno', 'Goriziana': '~Goriziana', 'Grosseto (B)': '~Grosseto B', 'HRC Monza': 'HRC Monza', 'Lazio': '~Lazio',
    'Maliseti Prato': '~Maliseti Prato', 'Mirabello': '~Mirabello', 'Molfetta': '~Molfetta', 'Montebello': 'Hockey Montebello',
    'N.Magnani Bologna': '~N. Magnani Bologna', 'Paglieri Alessandria': '~Paglieri Alessandria', 'Pico Mirandola': 'Hockey Pico Mirandola',
    'Pieve 010': '~Pieve 010', 'Pirelli': '~Pirelli', 'Roller Bassano': 'Roller Bassano', 'Roller Bassano (B)': 'Roller Bassano B',
    'Roller Matera': 'Roller Matera', 'Roller Novara': '~Roller Novara', 'Roller Recoaro': 'Hockey Recoaro', 'Rotellistica 93': '~Rotellistica 93',
    'SC Follonica': '~SC Follonica', 'SPV Viareggio': '~SPV Viareggio', 'Sandrigo': 'Hockey Sandrigo', 'Scandiano': '~Scandiano',
    'Sporting 93': '~Sporting 93', 'Sporting Viareggio': '~Sporting Viareggio', 'Thiene': 'Hockey Thiene', 'UVP Mirandola': '~UVP Mirandola',
    'Urbe Roma': '~Urbe Roma', 'Valdagno (B)': 'HC Valdagno B', 'Valdagno 1938': '~Valdagno 1938', 'Vercelli': 'Amatori Vercelli',
    "Villa d'Oro Modena": "~Villa d'Oro Modena",
})

# ===== V6.02 · divisões abaixo =====
def pt_ii():
    """Campeões nacionais da 2.ª Divisão (final entre os vencedores das zonas)."""
    t = table_with('pt_Campeonato_Nacional_da_II_Divisão_de_Hóquei_em_Patins.txt', 'Vencedor')
    rows = []
    for r in t['rows']:
        y = ep_wiki(r[0]) or (r[0].strip() if re.fullmatch(r"\d{4}", r[0].strip()) else None)
        if not y or len(r) < 2:
            continue
        a = r[1].strip().replace(' and ', ' e ')
        if a.startswith('Sem campeão'):
            rows.append({'y': y, 'nota': 'Sem campeão (pandemia)'})
            continue
        if not a or re.search(r"realiz|disput", a, re.I):
            rows.append({'y': y, 'nota': 'Não se disputou'})
            continue
        rows.append({'y': y, 'a': nomes(a), 'b': nomes(r[3]) if len(r) > 3 and r[3].strip() else []})
    return rows


def pt_iii():
    t = table_with('pt_Campeonato_Nacional_da_III_Divisão_de_Hóquei_em_Patins.txt', 'Campeão')
    rows = []
    for r in t['rows']:
        y = ep_wiki(r[0])
        if not y or len(r) < 2:
            continue
        a = r[1].strip()
        if a.startswith('Sem campeão'):
            rows.append({'y': y, 'nota': 'Sem campeão (pandemia)'})
            continue
        if not a or re.search(r"realiz|disput", a, re.I):
            rows.append({'y': y, 'nota': 'Não se disputou'})
            continue
        rows.append({'y': y, 'a': nomes(a), 'b': nomes(r[2]) if len(r) > 2 else [], 'c': nomes(r[3]) if len(r) > 3 else []})
    return rows


def nome_es(s):
    s = re.sub(r"\s*\d+px\s*$", "", s or '').strip()
    s = re.sub(r"\s*\d+px\s*$", "", s).strip()
    if not s or set(s) <= set('-– '):
        return []
    return [nome(s)]


def plata():
    t = table_with('es_OK_Liga_Plata.txt', 'Primero')
    rows = []
    for r in t['rows']:
        if len(r) < 7 or not re.fullmatch(r"\d{4}", r[1].strip()):
            continue
        a = nome_es(r[4])
        if not a:
            continue
        rows.append({'y': epoca(int(r[1]) - 1), 'a': a, 'b': nome_es(r[5]), 'c': nome_es(r[6])})
    return rows[::-1]


def bronce():
    """Dois grupos: o 1.º é o Norte (Galiza, Astúrias, País Basco, Navarra), o 2.º o Sul."""
    t = table_with('es_OK_Liga_Bronce.txt', 'Primero')
    nor, sul = [], []
    for r in t['rows']:
        if len(r) < 8 or not re.fullmatch(r"\d{4}", r[1].strip()):
            continue
        y = epoca(int(r[1]) - 1)
        if 'no concluida' in r[3]:
            nor.append({'y': y, 'nota': 'Competição não concluída (pandemia)'})
            sul.append({'y': y, 'nota': 'Competição não concluída (pandemia)'})
            continue
        a = nome_es(r[3])
        if not a:
            continue
        nor.append({'y': y, 'a': a, 'b': nome_es(r[4])})
        sul.append({'y': y, 'a': nome_es(r[6]), 'b': nome_es(r[7])})
    return nor[::-1], sul[::-1]


def it_win(cell):
    """Vencedores de uma célula: partes a negrito; «X (B)» = equipa B."""
    parts = re.findall(r"'''(.*?)'''", cell) or [cell]
    out = []
    for b in parts:
        k = re.search(r"\{\{Hockey su pista ([^|}]+)", b)
        key = k.group(1).strip() if k else clean(b)
        if not key or key == '?':
            continue
        m = re.search(r"\((B|C)\)", b)
        if m:
            key += ' (' + m.group(1) + ')'
        out.append(nome_it(key))
    return out


def it_table(fname, nums):
    text = (WIKI / fname).read_text(encoding='utf-8')
    blocks = re.findall(r"\{\|.*?\n\|\}", text, flags=re.S)
    rows = []
    for i in nums:
        for raw in re.split(r"\n\|-+[^\n]*", blocks[i])[1:]:
            cells = [ln[1:] for ln in raw.split('\n') if ln.startswith('|') and not ln.startswith('|}')]
            if len(cells) < 2:
                continue
            m = re.search(r"\|(\d{4})(?:-(\d{4}))?\]\]|^[^\[]*?(\d{4})", cells[0])
            if not m:
                continue
            y = f"{m.group(1)}/{m.group(2)[-2:]}" if m.group(2) else (m.group(1) or m.group(3))
            if re.search(r"Non disputato", cells[1], re.I):
                rows.append({'y': y, 'nota': 'Não se disputou'})
                continue
            if re.search(r"non assegnato", cells[1], re.I):
                rows.append({'y': y, 'nota': 'Título não atribuído'})
                continue
            a = it_win(cells[1])
            rows.append({'y': y, 'a': a} if a else {'y': y, 'nota': 'Vencedor desconhecido'})
    return rows[::-1]


def serie_a2():
    return it_table('it_Serie_A2__hockey_su_pista_.txt', [0, 1, 2])


def serie_b():
    return it_table('it_Serie_B__hockey_su_pista_.txt', [0])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    de_ch_ar = {
        '1. Bundesliga': {'src': 'Wikipédia · Deutscher Meister im Rollhockey (desde 1910; só o campeão)', 'rows': bundesliga()},
        'DRIV-Pokal': {'src': 'Wikipédia · Deutscher Rollhockey-Pokal (desde 1986)', 'rows': driv_pokal()},
        'Taça da Suíça': {'src': 'Wikipédia · Schweizer Cup (desde 1958)', 'rows': taca_suica()},
        'Superliga Argentina': {'src': 'Wikipédia · Liga Argentina de Hockey sobre Patines (liga nacional, desde 1994)', 'yh': 'Torneio', 'rows': superliga_ar()},
    }
    it_fr = {
        'Serie A1': {'src': 'Wikipédia · Albo d\'oro do campeonato italiano (desde 1922; só o campeão)', 'rows': serie_a1()},
        'Coppa Italia': {'src': 'Wikipédia · Coppa Italia di hockey su pista (desde 1966)', 'rows': coppa_italia()},
        'Supercoppa Italiana': {'src': 'Wikipédia · Supercoppa italiana di hockey su pista (desde 2005)', 'rows': supercoppa_it()},
        'Nationale 1 Élite': {'src': 'Wikipédia · Championnat de France de rink hockey (desde 1911; 2.º e 3.º desde 1989/90)', 'rows': n1_elite()},
        'Coupe de France': {'src': 'Wikipédia · Coupe de France de rink hockey (desde 2001/02)', 'rows': coupe_france()},
        'Supercoupe de France': {'src': 'Wikipédia · Supercoupe de France de rink hockey (desde 2018)', 'rows': supercoupe_france()},
    }
    nor, sul = bronce()
    baixo = {
        '2.ª Divisão': {'src': 'Wikipédia · Campeonato Nacional da II Divisão (vencedor e finalista da final entre zonas)', 'rows': pt_ii()},
        '3.ª Divisão': {'src': 'Wikipédia · Campeonato Nacional da III Divisão', 'rows': pt_iii()},
        'OK Liga Plata': {'src': 'Wikipédia · OK Liga Plata (2.º escalão de Espanha, desde 1969/70)', 'rows': plata()},
        'OK Liga Bronce · Norte': {'src': 'Wikipédia · OK Liga Bronce (desde 2018/19; 1.º e 2.º do grupo norte)', 'rows': nor},
        'OK Liga Bronce · Sul': {'src': 'Wikipédia · OK Liga Bronce (desde 2018/19; 1.º e 2.º do grupo sul)', 'rows': sul},
        'Serie A2': {'src': 'Wikipédia · Serie A2 / antiga Serie B (2.º escalão de Itália, desde 1934; vencedores)', 'rows': serie_a2()},
        'Serie B': {'src': 'Wikipédia · Serie B (3.º escalão de Itália, desde 2000/01; vencedores)', 'rows': serie_b()},
    }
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
    (OUT.parent / 'italia_franca.json').write_text(json.dumps(it_fr, ensure_ascii=False, indent=1), encoding='utf-8')
    (OUT.parent / 'alemanha_suica_argentina.json').write_text(json.dumps(de_ch_ar, ensure_ascii=False, indent=1), encoding='utf-8')
    (OUT.parent / 'divisoes_abaixo.json').write_text(json.dumps(baixo, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, v in {**data, **it_fr, **de_ch_ar, **baixo}.items():
        print(f"{k}: {len(v['rows'])} linhas, {v['rows'][-1]['y']} → {v['rows'][0]['y']}")


if __name__ == '__main__':
    main()
