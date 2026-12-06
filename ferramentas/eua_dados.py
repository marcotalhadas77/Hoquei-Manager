"""Estados Unidos (Colorado Cup, Tom Osborne Invitational e Nacional USARS): Bedford Bandits entra, jogadores reais da lista pública
da federação e níveis certos do Crusaders e do Boyertown Phantoms.
Fontes: rinkhockeypro.com/usa (Colorado Cup e Tom Osborne Invitational 2026), skatecitysports.com (regulamento da Colorado Cup),
usarollersports.org (calendário do Nacional 2026; lista pública de atletas inscritos, com clube e modalidade, usarollersports.sport80.com)
e Wikipédia (campeões nacionais 1961–2025). Prévia aprovada: `versoes/previa_eua.html` («B, 13–16/07»).

Grava base/eua/eua.json. Uso: python ferramentas/eua_dados.py

- Bedford Bandits (Bedford, Pensilvânia; inscrito na federação como «Bedford Bandits Roller Hockey - PA031H») entra no grupo 21:
  Treven James (U18) + 9 inventados, nível perto do Lubbock Phoenix.
- Jogadores reais da lista da federação: Mark Reed (Colorado Stallions, adulto), James Felts (Lubbock Phoenix, adulto),
  Jack Callahan (Lubbock Phoenix, menos de 18). Posição e idade estimadas.
- Crusaders e Boyertown Phantoms: plantéis inventados passam a ter adultos e nível alto (o Crusaders ganhou a Colorado Cup 2026 sem
  perder, 29–2; o Boyertown foi 2.º); só mudam idade e nível, os nomes ficam.
"""
import json, pathlib, hashlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'base' / 'eua'
TODAY = date(2026, 9, 1)
BEDFORD = dict(nome='Bedford Bandits', grupo=21, cidade='Bedford', lat=40.019, lng=-78.504, pavilhao=None, lotacao=250,
               orcamento=3000, pontos_ranking=1300, clube_mae=None)
# cidades dos clubes que já estão no jogo (Crusaders: estado de Washington, cidade não publicada → Olympia, estimada)
CIDADES = {'Boyertown Phantoms': ('Boyertown', 40.333, -75.637), 'Colorado Stallions': ('Colorado Springs', 38.834, -104.821),
           'Crusaders': ('Olympia', 47.037, -122.900), 'Lubbock Phoenix': ('Lubbock', 33.578, -101.855)}
# nível e idade novos (nome do jogador inventado: (idade, nível)); o potencial fica pelo menos igual ao nível
NIVEL = {
    'Crusaders': {'Lucas Taylor': (29, 10.2), 'Noah White': (24, 6.6), 'Aiden Taylor': (31, 10.8), 'Lucas Brown': (27, 10.4),
                  'Carter Martin': (25, 9.4), 'Mason Thompson': (19, 6.4), 'Noah Taylor': (28, 11.2), 'Ethan Johnson': (23, 10.6),
                  'Aiden Garcia': (33, 9.2), 'Liam Taylor': (18, 5.8)},
    'Boyertown Phantoms': {'Jackson White': (30, 8.6), 'Liam Garcia': (19, 5.2), 'Jackson Taylor': (27, 9.2), 'Lucas Moore': (32, 8.0),
                           'Mason Davis': (24, 7.2), 'Wyatt Martin': (20, 6.0), 'Lucas Williams': (29, 9.0), 'Logan Martin': (22, 8.4),
                           'Logan Moore': (17, 5.6), 'Liam Davis': (18, 4.4)},
}
# jogadores reais novos: clube, nome, posição, idade, nível, potencial (posição e idade estimadas)
NOVOS = [('Colorado Stallions', 'Mark Reed', 'Defesa/Médio', 30, 6.8, 7.0),
         ('Lubbock Phoenix', 'James Felts', 'Avançado', 26, 5.6, 6.0),
         ('Lubbock Phoenix', 'Jack Callahan', 'Avançado', 16, 3.6, 9.5),
         ('Bedford Bandits', 'Treven James', 'Avançado', 16, 3.8, 10.0)]
SURN = ['Smith', 'Johnson', 'Miller', 'Brown', 'Wilson', 'Clark', 'Hall', 'Young', 'King', 'Wright', 'Hill', 'Baker', 'Nelson',
        'Carter', 'Mitchell', 'Roberts', 'Turner', 'Phillips', 'Campbell', 'Parker', 'Evans', 'Stewart', 'Morris', 'Reed']
GIVEN = ['Ethan', 'Ryan', 'Tyler', 'Kyle', 'Cody', 'Dylan', 'Austin', 'Brandon', 'Justin', 'Connor', 'Hunter', 'Evan', 'Nathan',
         'Jacob', 'Zach', 'Owen', 'Caleb', 'Gavin', 'Colton', 'Blake']
# campeões nacionais antes do jogo (Wikipédia, USA Rink Hockey National Championship; 2020 sem prova)
CAMPEOES = {2025: 'Olympia Warriors', 2024: 'Washington Crusaders', 2023: 'Boyertown Phantoms', 2022: 'Lubbock Phoenix',
            2021: 'Washington Crusaders', 2019: 'Bremerton Hurricanes', 2018: 'Bedford Bandits', 2017: 'Boyertown Phantoms',
            2016: 'Olympia Warriors', 2015: 'Burlington Spartans', 2014: 'Olympia Warriors', 2013: 'Burlington Spartans',
            2012: 'Olympia Warriors', 2011: 'Olympia Warriors', 2010: 'Olympia Warriors', 2009: 'Olympia Warriors',
            2008: 'Olympia Warriors', 2007: 'Merced Knights', 2006: 'Cumberland Raiders', 2005: 'Cumberland Raiders',
            2004: 'Olympia Warriors', 2003: 'Boyertown Phantoms', 2002: 'Olympia Warriors', 2001: 'Olympia Warriors',
            2000: 'Olympia Warriors', 1999: 'Olympia Warriors', 1998: 'Olympia Warriors', 1997: 'Cumberland Raiders',
            1996: 'Bremerton Hurricanes', 1995: 'Bremerton Hurricanes', 1994: 'Boyertown Phantoms', 1993: 'Port Neches',
            1992: 'Port Neches', 1991: 'Port Neches', 1990: 'Port Neches', 1989: 'Port Neches', 1988: 'Glendora Hustlers',
            1987: 'Port Neches', 1986: 'Glendora Hustlers', 1985: 'Sacramento', 1984: 'Cumberland Raiders',
            1983: 'Cumberland Raiders', 1982: 'Cumberland Raiders', 1981: 'Lubbock Ghosts', 1980: 'Cumberland Raiders',
            1979: 'Lubbock Ghosts', 1978: 'Boyertown Phantoms', 1977: 'Lubbock Ghosts', 1976: 'Lubbock Ghosts',
            1975: 'Cumberland Raiders', 1974: 'Glendora Hustlers', 1973: 'Cumberland Raiders', 1972: 'Lubbock Ghosts',
            1971: 'Lubbock Ghosts', 1970: 'Lubbock Ghosts', 1969: 'Port Neches', 1968: 'Port Neches', 1967: 'Port Neches',
            1966: 'Port Neches', 1965: 'Angels', 1964: 'Lubbock Ghosts', 1963: 'Lubbock Ghosts', 1962: 'Lubbock Ghosts',
            1961: 'Lubbock Ghosts'}
# torneios de 2026 (rinkhockeypro.com): ano, vencedor, finalista
HIST = dict(colorado=[[2026, 'Crusaders', 'Boyertown Phantoms']], osborne=[[2026, 'Colorado Stallions', 'Súper Patín']])
# ordem do Nacional 2026 (sem resultado publicado) e da Colorado Cup 2026, usada para os grupos da 1.ª época
ORD = ['Crusaders', 'Boyertown Phantoms', 'Colorado Stallions', 'Lubbock Phoenix', 'Bedford Bandits']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def money(ca, pa):
    return int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500)


def wage(ca):
    return int(max(0, round((ca - 4) * 25, -1)))


def birth(name, age):
    return f"{TODAY.year - age - 1}-{1 + int(h(name, 'm') * 12):02d}-{1 + int(h(name, 'd') * 28):02d}"


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    us = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'Estados Unidos'}
    used = {p['nome'] for p in v9['jogadores']}
    acertos = []
    for club, tab in NIVEL.items():
        sq = {p['nome']: p for p in v9['jogadores'] if us.get(p['clube']) == club}
        if len(tab) != len(sq): raise SystemExit('plantel diferente do esperado: ' + club)
        for n, (age, ca) in tab.items():
            p = sq.get(n)
            if not p: raise SystemExit('jogador não encontrado: ' + n)
            pa = round(max(p['pa'], ca + (2.5 if age <= 19 else 1.2 if age <= 23 else 0.4)), 1)
            acertos.append(dict(nome=n, clube=club, idade=age, nascimento=birth(n, age), ca=ca, pa=pa,
                                salario=max(p['salario'], wage(ca)), valor=money(ca, pa)))
    players = []
    for club, nome, pos, age, ca, pa in NOVOS:
        if nome in used: raise SystemExit('já existe: ' + nome)
        used.add(nome)
        players.append(dict(clube=club, nome=nome, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(nome, age),
                            nacionalidade='Estados Unidos', salario=wage(ca), valor=money(ca, pa), contrato_ate='2028-06-30', gerado=False))
    # resto do Bedford: 2 GR + 7 de campo (alguns adultos e muitos jovens, como o Lubbock)
    name = BEDFORD['nome']
    for k in range(9):
        pos = 'Guarda-redes' if k < 2 else ('Defesa/Médio' if k % 2 else 'Avançado')
        adult = k in (0, 2, 3, 5)
        age = (21 + int(h(name, k, 'age') * 14)) if adult else (15 + int(h(name, k, 'age') * 4))
        ca = round(max(1.5, (4.6 if adult else 2.4) + (h(name, k, 'ca') - .5) * 1.6), 1)
        grow = 6.0 if age <= 17 else 4.5 if age <= 19 else 0.8
        pa = round(ca + grow * (.6 + .7 * h(name, k, 'pa')), 1)
        for t in range(80):
            nm = GIVEN[int(h(name, k, t, 'g') * len(GIVEN))] + ' ' + SURN[int(h(name, k, t, 's') * len(SURN))]
            if nm not in used: break
        used.add(nm)
        players.append(dict(clube=name, nome=nm, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(name + str(k), age),
                            nacionalidade='Estados Unidos', salario=wage(ca), valor=money(ca, pa),
                            contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", gerado=True))
    sq = [p for p in players if p['clube'] == name]
    print(f"  Bedford Bandits: {len(sq)} jogadores, nível médio {sum(p['ca'] for p in sq) / len(sq):.1f}")
    for club in NIVEL:
        print(f"  {club}: nível médio {sum(ca for _, ca in NIVEL[club].values()) / len(NIVEL[club]):.1f}")
    OUT.mkdir(parents=True, exist_ok=True)
    out = dict(fonte='rinkhockeypro.com/usa, skatecitysports.com, usarollersports.org (calendário e lista pública de atletas) e Wikipédia, recolhido 06/12/2026',
               clubes=[BEDFORD], cidades=CIDADES, jogadores=players, acertos=acertos, ordem_2026=ORD,
               campeoes=sorted(([y, c] for y, c in CAMPEOES.items()), reverse=True), historico=HIST)
    (OUT / 'eua.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(1, 'clube novo,', len(players), 'jogadores novos,', len(acertos), 'acertos')


if __name__ == '__main__':
    main()
