"""Colômbia (Temporada Nacional Interclubes por paradas): 2 clubes novos e jogadores reais, a partir das estatísticas oficiais
da federação (fedepatin.org.co: Excel das paradas de 2025 — goleadores e vallas menos vencidas da Abierta Varones).
Prévia aprovada: `versoes/previa_colombia.html` («Sim avança - B 10 clubes»).

Grava base/colombia/colombia.json. Uso: python ferramentas/colombia_dados.py

- Huracanes (Valle del Cauca) e Manizales Hockey Club (Caldas) entram no grupo 19 (Nacional Interclubes): 10 clubes.
- A federação não dá idades nem posições: os marcadores reais trocam jogadores inventados da base v9 (mesma vaga e posição
  no plantel); idade estimada (os que também jogaram os cadetes ficam com 16–17 anos) e nível pela equipa e pelos golos.
"""
import json, pathlib, hashlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
CO = ROOT / 'base' / 'colombia'
TODAY = date(2026, 9, 1)
# nome, cidade, lat, lng, orçamento, pontos de ranking, nível de base (o 1.º marcador)
TEAMS = [
    ('Huracanes', 'Cali', 3.45, -76.53, 3000, 1240, 4.6),
    ('Manizales HC', 'Manizales', 5.07, -75.51, 6000, 1450, 6.2),
]
# cidades dos 8 clubes que já estão na base (a base não as tem): departamento das estatísticas da federação
CITY = {'Súper Patín': ('Medellín', 6.25, -75.57), 'Kayros': ('Armenia', 4.53, -75.68), 'FCM Rolling': ('Manizales', 5.07, -75.51),
        'Pumas Valle': ('Cali', 3.45, -76.53), 'Real HC': ('Medellín', 6.25, -75.57), 'Sabaneta': ('Sabaneta', 6.15, -75.62),
        'Corazonista Vulcano': ('Bogotá', 4.66, -74.09), 'Élite Cundinamarca': ('Bogotá', 4.66, -74.09)}
# nível de base dos marcadores reais de cada clube (o melhor; os seguintes descem)
BASE = {'Súper Patín': 8.0, 'Kayros': 8.0, 'FCM Rolling': 7.2, 'Élite Cundinamarca': 7.4, 'Corazonista Vulcano': 6.4,
        'Sabaneta': 5.2, 'Pumas Valle': 4.4}
# trocas: clube, jogador inventado da base v9 → jogador real (por ordem de golos em 2025); idade só quando se sabe que é jovem
TROCAS = [
    ('Súper Patín', 'Samuel Vargas', 'Daniel Hurtado Yepes', None), ('Súper Patín', 'Samuel González', 'Mateo Saleme Cardona', None),
    ('Kayros', 'Daniel Zapata', 'Juan Diego Escobar', None), ('Kayros', 'Sebastián Castro', 'Julián David Tobón Varela', None),
    ('Kayros', 'Jerónimo López', 'Juan José Tabares Puentes', None), ('Kayros', 'Daniel Castro', 'Esteban Campo Arango', None),
    ('Kayros', 'Miguel Ángel Vargas', 'Daniel Mejía Jaramillo', None),
    ('FCM Rolling', 'Matías Gómez', 'Juan Felipe Díaz', None), ('FCM Rolling', 'Samuel Martínez', 'Julián Gil Mayorquín', None),
    ('FCM Rolling', 'Matías Restrepo', 'Lucas Rodríguez Echeverry', None), ('FCM Rolling', 'Daniel Gómez', 'Tomás Salazar López', None),
    ('Pumas Valle', 'Emmanuel Gómez', 'Andrés Mauricio Espitia Silva', None), ('Pumas Valle', 'Matías Sánchez', 'Andrés Felipe Zapata Gómez', None),
    ('Pumas Valle', 'Juan José García', 'Tomás Zapata Gutiérrez', None), ('Pumas Valle', 'Miguel Ángel Restrepo', 'Alejandro Erazo Arcila', None),
    ('Pumas Valle', 'Emmanuel Castro', 'Jaime Felipe Herrera Olivares', None), ('Pumas Valle', 'Santiago López', 'Tomás Salazar Gutiérrez', None),
    ('Pumas Valle', 'Jerónimo Vargas', 'Tomás Jaramillo Salazar', None),
    ('Sabaneta', 'Emmanuel Sánchez', 'Gabriel Mejía Martínez', None), ('Sabaneta', 'Matías Martínez', 'Jerónimo Restrepo Sepúlveda', None),
    ('Sabaneta', 'Alejandro Hernández', 'Mateo Ramírez Moncada', None), ('Sabaneta', 'Alejandro Zapata', 'David Herrera Arcila', None),
    ('Sabaneta', 'Nicolás Vargas', 'Jerónimo Gallón Salazar', None),
    ('Élite Cundinamarca', 'Miguel Ángel Hernández', 'Luis Fernando Castillo Calderón', None),   # melhor marcador da 4.ª parada de 2025
    ('Élite Cundinamarca', 'Santiago Sánchez', 'Juan Pablo Becerra Lugo', None),
    ('Élite Cundinamarca', 'Miguel Ángel Castro', 'Juan Pablo Patarroyo Duque', None),
    ('Élite Cundinamarca', 'Samuel García', 'Juan José Viracachá', None),                       # guarda-redes do Corazonista Rojo
    ('Corazonista Vulcano', 'Jerónimo Ospina', 'Nicolás Joya Hernández', 18),
    ('Corazonista Vulcano', 'Juan José López', 'José Gabriel López Castro', 19),
]
# jogadores reais novos (plantel com mais gente): clube, nome, posição, idade (None = estimada)
NOVOS = [
    ('Súper Patín', 'José David López Montoya', 'Avançado', None),
    ('FCM Rolling', 'Sergio Andrés Giraldo Arango', 'Avançado', None), ('FCM Rolling', 'Jhonatan Giraldo Orozco', 'Defesa/Médio', None),
    ('FCM Rolling', 'Camilo Gaviria Rodríguez', 'Defesa/Médio', None), ('FCM Rolling', 'Tomás Cataño Betancur', 'Avançado', None),
    ('Élite Cundinamarca', 'Alejandro Vásquez Martín', 'Avançado', None),
    # Huracanes (Berrío e Azcárate também marcaram nos cadetes)
    ('Huracanes', 'Juan José Berrío Arturo', 'Avançado', 17), ('Huracanes', 'Daniel Lozano Uribe', 'Avançado', None),
    ('Huracanes', 'Juan Manuel Azcárate Rodríguez', 'Defesa/Médio', 16), ('Huracanes', 'Miguel Ángel Cardona Escobar', 'Defesa/Médio', None),
    ('Huracanes', 'Mateo Pérez Vásquez', 'Avançado', 16), ('Huracanes', 'Jerónimo Piedrahita Azcárate', 'Defesa/Médio', 16),
    # Manizales Hockey Club (2.º na 4.ª parada de 2025)
    ('Manizales HC', 'David Ocampo Salazar', 'Avançado', None), ('Manizales HC', 'Camilo Buitrago Castaño', 'Avançado', None),
    ('Manizales HC', 'Miguel Ángel López Cardona', 'Defesa/Médio', None), ('Manizales HC', 'Miguel Andrés Martínez Cardona', 'Defesa/Médio', None),
    ('Manizales HC', 'Daniel Andrés Salazar Giraldo', 'Avançado', None), ('Manizales HC', 'Santiago Ammar Quintero', 'Defesa/Médio', None),
    ('Manizales HC', 'Mateo Vallejo Cardona', 'Defesa/Médio', None),
]
SURN = ['Gómez', 'Rodríguez', 'Martínez', 'López', 'García', 'Hernández', 'Ramírez', 'Restrepo', 'Ospina', 'Cardona', 'Giraldo',
        'Zuluaga', 'Osorio', 'Arango', 'Valencia', 'Muñoz', 'Rojas', 'Castaño', 'Quintero', 'Henao', 'Mejía', 'Correa', 'Ríos', 'Marín']
GIVEN = ['Santiago', 'Sebastián', 'Mateo', 'Nicolás', 'Samuel', 'Alejandro', 'Daniel', 'Tomás', 'Martín', 'Emiliano', 'Jacobo',
         'Juan Esteban', 'Juan Pablo', 'Simón', 'Felipe', 'Andrés', 'Esteban', 'Julián', 'Manuel', 'Pablo']
# campeões das paradas da Abierta Varones (federação): ano, parada, cidade, vencedor
PARADAS = [[2026, 1, 'Buga', 'Súper Patín'], [2025, 4, 'Manizales', 'Élite Cundinamarca'], [2025, 1, 'Buga', 'Kayros']]
# ordem real de 2026 (ranking, para os grupos da 1.ª parada de 2026/27)
ORD = ['Súper Patín', 'Kayros', 'Élite Cundinamarca', 'FCM Rolling', 'Manizales HC', 'Corazonista Vulcano', 'Sabaneta', 'Huracanes',
       'Pumas Valle', 'Real HC']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def money(ca, pa):
    return int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500)


def wage(ca):
    return int(max(0, round((ca - 4) * 25, -1)))


def birth(name, age):
    return f"{TODAY.year - age - 1}-{1 + int(h(name, 'm') * 12):02d}-{1 + int(h(name, 'd') * 28):02d}"


def level(name, base, k, age):
    ca = round(max(2.5, min(11.5, base - .45 * k + (h(name, 'ca') - .5) * .8 - (1.0 if age <= 17 else .5 if age <= 19 else 0))), 1)
    grow = 3.5 if age <= 17 else 2.5 if age <= 20 else 1.2 if age <= 23 else 0
    return ca, round(ca + grow * (.7 + .6 * h(name, 'pa')), 1)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    ids = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'Colômbia'}
    roster = {}
    for p in v9['jogadores']:
        if p['clube'] in ids: roster.setdefault(ids[p['clube']], {})[p['nome']] = p
    used = {p['nome'] for p in v9['jogadores']}
    order = {}
    renames, players, clubs = [], [], []
    for club, de, nome, age in TROCAS:
        p = roster[club].get(de)
        if not p or not p['gerado']: raise SystemExit(f'troca inválida: {club} · {de}')
        if nome in used: raise SystemExit('já existe: ' + nome)
        used.add(nome); k = order[club] = order.get(club, -1) + 1
        gk = p['posicao'] == 'Guarda-redes'
        age = age or (19 + int(h(nome, 'age') * 9))
        ca, pa = level(nome, BASE[club] - (1.5 if gk else 0), 0 if gk else k, age)
        renames.append(dict(clube=club, de=de, nome=nome, posicao=p['posicao'], idade=age, ca=ca, pa=pa, nascimento=birth(nome, age),
                            nacionalidade='Colômbia', valor=money(ca, pa), salario=wage(ca)))
    base = dict(BASE, **{t[0]: t[6] for t in TEAMS})
    for club, nome, pos, age in NOVOS:
        if nome in used: raise SystemExit('já existe: ' + nome)
        used.add(nome); k = order[club] = order.get(club, -1) + 1
        age = age or (19 + int(h(nome, 'age') * 9))
        ca, pa = level(nome, base[club], k, age)
        players.append(dict(clube=club, nome=nome, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(nome, age),
                            nacionalidade='Colômbia', salario=wage(ca), valor=money(ca, pa), contrato_ate='2028-06-30', gerado=False))
    for name, city, lat, lng, budget, pts, b in TEAMS:
        mine = [p for p in players if p['clube'] == name]
        for k in range(10 - len(mine)):
            pos = 'Guarda-redes' if k < 2 else ('Avançado' if k % 2 else 'Defesa/Médio')
            age = 17 + int(h(name, k, 'age') * 14)
            ca, pa = level(name + str(k), b - 1.0 - (.5 if k == 1 else 0) - .25 * max(0, k - 2), 0, age)
            for t in range(80):
                nm = GIVEN[int(h(name, k, t, 'g') * len(GIVEN))] + ' ' + SURN[int(h(name, k, t, 's') * len(SURN))]
                if nm not in used: break
            used.add(nm)
            players.append(dict(clube=name, nome=nm, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(name + str(k), age),
                                nacionalidade='Colômbia', salario=wage(ca), valor=money(ca, pa),
                                contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", gerado=True))
        clubs.append(dict(nome=name, grupo=19, cidade=city, lat=lat, lng=lng, pavilhao=None, lotacao=300, orcamento=budget,
                          pontos_ranking=pts, clube_mae=None))
    for c in clubs + [dict(nome=n) for n in CITY]:
        n = c['nome']
        sq = [p for p in players if p['clube'] == n] + [r for r in renames if r['clube'] == n]
        print(f"  {n:20} reais novos {len([p for p in sq if not p.get('gerado')]):2}  nível médio {sum(p['ca'] for p in sq) / max(1, len(sq)):.1f}")
    out = dict(fonte='fedepatin.org.co (Federación Colombiana de Patinaje), estatísticas das paradas de 2025, recolhido 06/12/2026',
               clubes=clubs, cidades={k: list(v) for k, v in CITY.items()}, jogadores=players, trocas=renames, paradas=PARADAS, ordem_2026=ORD)
    (CO / 'colombia.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(clubs), 'clubes novos,', len(players), 'jogadores novos,', len(renames), 'trocas')


if __name__ == '__main__':
    main()
