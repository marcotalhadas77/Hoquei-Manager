"""Suíça (Harvest National League, play-off/play-out, Taça e NLB): clubes da NLB, jogadores reais das fichas dos jogos e histórico.
Fontes: rollhockey.ch (federação: fichas dos jogos 2026/27 → `base/suica/planteis_2026-27.txt`; calendário e resultados
→ `base/suica/calendario_2026-27.txt`; emblemas em `base/emblemas/`) e Wikipédia (Swiss LNA: campeões 1924/25–2024/25).
Prévia aprovada: `versoes/previa_suica.html` («Sim, A e emblemas»).

Grava base/suica/suica.json. Uso: python ferramentas/suica_dados.py

- NLB (grupo 51): RHC Dornbirn (Áustria), Genève RHC, RHC Vordemwald, RHC Gipf-Oberfrick, RCV White Sox, RHC Uri,
  HC Münsingen Wölfe e RHC Wolfurt B (equipa B do RHC Wolfurt; na federação «RHC Wolfurt NLB»).
- Jogadores da NLB: os das fichas (nome «apelido nome» da federação passado a «nome apelido»; # = estrangeiro).
  Idade inventada; nível pelo nível da equipa + golos por jogo + jogos (o Dornbirn e o Genève mais fortes).
  Quem aparece em duas equipas fica na que jogou mais; treinadores que jogaram uma vez não entram.
- Liga principal: os 108 jogadores da base já são os reais; só se acertam acentos e a cidade do Uttigen.
"""
import json, pathlib, hashlib, sys, re
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / 'base' / 'suica'
TODAY = date(2026, 9, 1)
NLB_G = 51
# clube na federação → (nome no jogo, cidade, lat, lng, pavilhão, lotação, orçamento, pontos de ranking, nível da equipa, clube principal)
CLUBES = {
    'RHC Dornbirn': ('RHC Dornbirn', 'Dornbirn', 47.413, 9.742, None, 400, 70000, 1760, 7.6, None),
    'Genève RHC': ('Genève RHC', 'Genebra', 46.204, 6.143, None, 400, 75000, 1770, 7.3, None),
    'RHC Vordemwald': ('RHC Vordemwald', 'Vordemwald', 47.276, 7.887, None, 300, 55000, 1690, 6.9, None),
    'RHC Uri': ('RHC Uri', 'Seedorf', 46.881, 8.617, None, 250, 40000, 1610, 6.2, None),
    'RHC Gipf-Oberfrick': ('RHC Gipf-Oberfrick', 'Gipf-Oberfrick', 47.499, 8.004, None, 250, 40000, 1610, 6.1, None),
    'RCV White Sox': ('RCV White Sox', 'Vordemwald', 47.276, 7.887, None, 200, 32000, 1570, 5.6, None),
    'HC Münsingen Wölfe': ('HC Münsingen Wölfe', 'Münsingen', 46.873, 7.561, None, 250, 32000, 1570, 5.5, None),
    'RHC Wolfurt NLB': ('RHC Wolfurt B', 'Wolfurt', 47.465, 9.749, None, 300, 15000, 1520, 5.6, 'RHC Wolfurt'),
}
AUSTRIA = {'RHC Dornbirn', 'RHC Wolfurt NLB'}
# quem não entra (jogou noutra equipa mais vezes, ou é treinador)
FORA = {('RHC Vordemwald', 'Lindt Robin'), ('RHC Vordemwald', 'Pfister Laurin'), ('RHC Vordemwald', 'Mühlheim Patrick'),
        ('RHC Wolfurt NLB', 'Prutsch Alexander'), ('RHC Wolfurt NLB', 'Gallego Gutiérrez Héctor'), ('RHC Wolfurt NLB', 'David Alvin')}
# nomes que a regra («apelido nome» → «nome apelido») não dá bem
NOMES = {
    'Gomes Da Silva L Abraao': 'Abraão da Silva', 'Levay-Theurer Jean Carlos': 'Jean Carlos Levay-Theurer',
    'Gorgojo Pelayo Ramos': 'Pelayo Gorgojo', 'Martinez Bosch Alex': 'Alex Martínez', 'Morgado Salvador Luca': 'Luca Morgado',
    'De Oliveira Arias Emerson': 'Emerson de Oliveira', 'Molet Izquierdo Pau': 'Pau Molet',
    'Teixeira de Almeida # Manuel Antonio': 'Manuel Almeida', 'Pires Costa # Diogo Alexandre': 'Diogo Costa',
    'Da Silva Monteiro # Gabriel': 'Gabriel Monteiro', 'Silva Monteiro # Josue': 'Josué Monteiro', 'Baia # Tomas': 'Tomás Baia',
    'Perpinyà Picazo # Biel': 'Biel Perpinyà', 'Miñarro Camarero # Jon': 'Jon Miñarro', 'Palacin # Joel': 'Joel Palacín',
    'Jimenez Gaël': 'Gaël Jimenez',
}
NAC = {'Manuel Almeida': 'Portugal', 'Diogo Costa': 'Portugal', 'Gabriel Monteiro': 'Portugal', 'Josué Monteiro': 'Portugal',
       'Tomás Baia': 'Portugal', 'Biel Perpinyà': 'Espanha', 'Jon Miñarro': 'Espanha', 'Joel Palacín': 'Espanha',
       'Carles Casabella': 'Espanha', 'Titouan Brenas': 'França', 'Dario Tedesco': 'Itália'}
# acertos na liga principal (nomes da base sem acentos)
RENOMEAR = {('RHC Wimmis', 'Jonathan Pfahler'): 'Jonathan Pfähler', ('RHC Wimmis', 'Loris Thonen'): 'Loris Thönen',
            ('RHC Wimmis', 'Dario Buhler'): 'Dario Bühler', ('SC Thunerstern', 'Jonas Schadeli'): 'Jonas Schädeli'}
CIDADES = {'RSC Uttigen': 'Uttigen'}
# campeões suíços (Wikipédia «Swiss LNA»; ano = fim da época; 2020 e 2021 sem campeão) + 2026 da federação
WIKI = """1925-1941 Montreux|1942 Zürcher RSC|1943-1961 Montreux|1962 Genève|1963-1966 Montreux|1967-1968 RS Zürich|1969 Montreux|
1970-1974 RS Zürich|1975-1976 Montreux|1977-1978 RS Zürich|1979 RC Zürich|1980 Thunerstern|1981 Vevey|1982-1984 Montreux|1985 Basel|
1986-1987 Montreux|1988-1991 Thunerstern|1992-1993 Genève|1994 Thunerstern|1995-1998 Genève|1999-2000 Uttigen|2001 Thunerstern|
2002-2004 Uttigen|2005 Thunerstern|2006 Genève|2007 Wimmis|2008 Genève|2009 Weil|2010-2011 Genève|2012 Friedlingen|2013 Diessbach|
2014 Genève|2015 Basel|2016 Diessbach|2017-2018 Montreux|2019 Biasca|2022 Genève|2023-2025 Diessbach|2026 Biasca"""
NOME_JOGO = {'Montreux': 'Montreux HC', 'Genève': 'Genève RHC', 'Thunerstern': 'SC Thunerstern', 'Uttigen': 'RSC Uttigen',
             'Diessbach': 'RHC Diessbach', 'Wimmis': 'RHC Wimmis', 'Biasca': 'RC Biasca'}
# Taça (federação): ano, vencedor, finalista, pavilhão da Final Four
TACA = [[2026, 'RC Biasca', 'RHC Wimmis', 'Biel'], [2025, 'RHC Diessbach', 'RHC Dornbirn', 'Genebra']]
# 2025/26: classificação final da fase regular (para a ordem da 1.ª época e o «antes do jogo»)
ORD_2026 = ['RHC Diessbach', 'RSC Uttigen', 'RC Biasca', 'RHC Wimmis', 'SC Thunerstern', 'Pully RHC', 'RHC Wolfurt', 'Genève RHC']
# nomes inventados para completar plantéis curtos (mínimo 12)
GIVEN = ['Luca', 'Noah', 'Levin', 'Jan', 'Nico', 'Lars', 'Silvan', 'Fabio', 'Dominik', 'Severin', 'Joel', 'Matteo', 'Cédric', 'Yannis']
SURN = ['Steiner', 'Huber', 'Keller', 'Brunner', 'Baumgartner', 'Hofer', 'Graber', 'Zbinden', 'Kunz', 'Lüthi', 'Bühlmann', 'Studer']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def money(ca, pa):
    return int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500)


def wage(ca):
    return int(max(0, round((ca - 4) * 45, -1)))


def birth(name, age):
    return f"{TODAY.year - age - 1}-{1 + int(h(name, 'm') * 12):02d}-{1 + int(h(name, 'd') * 28):02d}"


def nome(fed):
    if fed in NOMES: return NOMES[fed]
    s = fed.replace('®', ' ').replace('##', '#')
    s = re.sub(r'\s+', ' ', s).strip()
    if s in NOMES: return NOMES[s]
    if '#' in s:
        sur, giv = [x.strip() for x in s.split('#', 1)]
        return giv.split()[0] + ' ' + sur.split()[0]
    t = s.split()
    return t[1] + ' ' + t[0]


def ler_planteis():
    out, cur = {}, None
    for ln in (DIR / 'planteis_2026-27.txt').read_text(encoding='utf-8').splitlines():
        if ln.startswith('## '):
            m = re.match(r'## (.+?) (HNL|NLB) \| treinador: ?(.*)', ln)
            cur = m.group(1) if m.group(2) == 'NLB' else m.group(1) + ' HNL'
            if m.group(2) == 'NLB' and m.group(1) == 'RHC Wolfurt': cur = 'RHC Wolfurt NLB'
            out[cur] = dict(treinador=m.group(3).strip(), jog=[])
            continue
        if not ln or ln.startswith('#') or cur is None: continue
        num, fed, gr, jogos, golos = ln.split('\t')
        out[cur]['jog'].append(dict(num=int(num), fed=fed.strip(), gr=gr == 'GR', jogos=int(jogos), golos=int(golos),
                                    estrangeiro='#' in fed))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    used = {p['nome'] for p in v9['jogadores']}
    sw = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'Suíça'}
    for (club, old) in RENOMEAR:
        if not any(p['nome'] == old and sw.get(p['clube']) == club for p in v9['jogadores']): raise SystemExit('não encontrado: ' + old)
    pl = ler_planteis()
    clubes, jogadores = [], []
    for fed, (nm, cid, lat, lng, pav, lot, orc, pts, base, mae) in CLUBES.items():
        clubes.append(dict(nome=nm, grupo=NLB_G, cidade=cid, lat=lat, lng=lng, pavilhao=pav, lotacao=lot, orcamento=orc,
                           pontos_ranking=pts, clube_mae=mae, pais_real='Áustria' if fed in AUSTRIA else 'Suíça',
                           treinador=pl[fed]['treinador'].replace('#', '').replace('®', '').strip() or None))
        sq = [j for j in pl[fed]['jog'] if (fed, j['fed']) not in FORA]
        gmax = max(j['jogos'] for j in sq)
        campo = sorted((j for j in sq if not j['gr']), key=lambda j: (-j['golos'] / max(1, j['jogos']), -j['jogos']))
        avs = {(fed, j['fed']) for j in campo[:(len(campo) + 1) // 2]}   # metade que marca mais = avançados
        nums = {}
        for j in sorted(sq, key=lambda j: -j['jogos']):   # número repetido → fica com quem jogou mais
            j['n'] = j['num'] if j['num'] not in nums and (j['num'] != 1 or j['gr']) else 0
            nums[j['num']] = 1
        for j in sq:
            n = nome(j['fed'])
            if n in used: raise SystemExit('nome repetido: ' + n)
            used.add(n)
            gk = j['gr']
            k = fed + n
            mainly = j['jogos'] / gmax
            if gk:
                age = 18 + int(h(k, 'age') * 17) if mainly > .5 else 16 + int(h(k, 'age') * 8)
                ca = base + (mainly - .5) * 2.0 + (h(k, 'ca') - .5) * 1.2
            else:
                gpj = min(1.5, j['golos'] / max(1, j['jogos']))
                age = 17 + int(h(k, 'age') * 16) if mainly > .4 else 15 + int(h(k, 'age') * 6)
                ca = base + gpj * 1.6 + (mainly - .6) * 1.4 + (h(k, 'ca') - .5) * 1.0 - .3
            if j['estrangeiro']: ca += .8
            if age <= 17: ca -= 1.0
            ca = round(min(11.5, max(2.5, ca)), 1)
            grow = 4.5 if age <= 18 else 3.0 if age <= 21 else 1.2 if age <= 24 else 0.3
            pa = round(ca + grow * (.6 + .7 * h(k, 'pa')), 1)
            pos = 'Guarda-redes' if gk else ('Avançado' if (fed, j['fed']) in avs else 'Defesa/Médio')
            nac = NAC.get(n) or ('Áustria' if fed in AUSTRIA else 'Suíça')
            if j['estrangeiro'] and n not in NAC: raise SystemExit('estrangeiro sem nacionalidade: ' + n)
            jogadores.append(dict(clube=nm, nome=n, fed=j['fed'], posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(k, age),
                                  nacionalidade=nac, numero=j['n'], salario=wage(ca), valor=money(ca, pa),
                                  contrato_ate=f"{2027 + (h(k, 'ct') > .45)}-06-30", jogos=j['jogos'], golos=j['golos'], gerado=False))
        # completar até 12 (2 GR no mínimo)
        sq2 = [p for p in jogadores if p['clube'] == nm]
        t = 0
        while len(sq2) < 12 or sum(p['posicao'] == 'Guarda-redes' for p in sq2) < 2:
            gk = sum(p['posicao'] == 'Guarda-redes' for p in sq2) < 2
            for r in range(80):
                n = GIVEN[int(h(nm, t, r, 'g') * len(GIVEN))] + ' ' + SURN[int(h(nm, t, r, 's') * len(SURN))]
                if n not in used: break
            used.add(n)
            age = 16 + int(h(nm, t, 'age') * 4)
            ca = round(max(2.5, base - 2.2 + (h(nm, t, 'ca') - .5)), 1)
            pa = round(ca + 4 * (.6 + .7 * h(nm, t, 'pa')), 1)
            p = dict(clube=nm, nome=n, fed=None, posicao='Guarda-redes' if gk else 'Defesa/Médio', idade=age, ca=ca, pa=pa,
                     nascimento=birth(nm + str(t), age), nacionalidade='Áustria' if fed in AUSTRIA else 'Suíça', numero=0,
                     salario=wage(ca), valor=money(ca, pa), contrato_ate='2027-06-30', jogos=0, golos=0, gerado=True)
            jogadores.append(p); sq2.append(p); t += 1
        print(f"  {nm}: {len(sq2)} jogadores ({sum(p['gerado'] for p in sq2)} inventados), nível médio "
              f"{sum(p['ca'] for p in sq2) / len(sq2):.1f}, melhor {max(p['ca'] for p in sq2)}")
    # conferir a liga principal: jogadores das fichas que não estão na base (só aviso)
    for fed, d in pl.items():
        if not fed.endswith(' HNL'): continue
        club = fed[:-4]
        names = [p['nome'] for p in v9['jogadores'] if sw.get(p['clube']) == club]
        for j in d['jog']:
            toks = [t for t in re.split(r'[\s#®]+', j['fed']) if t]
            if not any(sum(t.lower() in nm_.lower() for t in toks) >= 2 or (toks[0].lower() in nm_.lower() and len(toks) == 2) for nm_ in names):
                print('  aviso: não está na base:', club, j['fed'])
    campeoes = []
    for part in WIKI.replace('\n', '').split('|'):
        yrs, club = part.split(' ', 1)
        a, b = (yrs.split('-') + [yrs])[:2]
        for y in range(int(a), int(b) + 1): campeoes.append([y, NOME_JOGO.get(club, club)])
    campeoes.sort(reverse=True)
    out = dict(fonte='rollhockey.ch (fichas dos jogos, calendário, resultados e emblemas) e Wikipédia (Swiss LNA), recolhido 06/12/2026',
               clubes=clubes, jogadores=jogadores, renomear=[[c, o, n] for (c, o), n in RENOMEAR.items()], cidades=CIDADES,
               campeoes=campeoes, taca=TACA, ordem_2026=ORD_2026)
    (DIR / 'suica.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(clubes), 'clubes novos,', len(jogadores), 'jogadores novos,', len(campeoes), 'campeões')


if __name__ == '__main__':
    main()
