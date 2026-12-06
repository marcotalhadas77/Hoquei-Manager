"""México (Liga Mexicana em 4 domingos + Nacional Mexicano): Cuervos entra na liga e acertos aos jogadores reais da seleção.
Fontes: rinkhockeypro.com/mexico (resultados da Liga Mexicana e do Nacional Mexicano 2026), resumo do Campeonato Nacional 2026
(convocatória da seleção para os World Skate Games de Assunção) e diariohuarpe.com (jovens do México no Mundial B).
Prévia aprovada: `versoes/previa_mexico.html` («Sim, opção A»; Cuervos joga a liga: «Joga a liga»).

Grava base/mexico/mexico.json. Uso: python ferramentas/mexico_dados.py

- Cuervos (Cidade do México) entra no grupo 20 (Liga Mexicana): 8 clubes. Plantel com Ethan Meneses Zárate (seleção) e jogadores
  inventados com nível perto do Black Dragons (ganhou-lhe 8–6 no Nacional 2026).
- Andrik González de Rosas (16 anos, Mundial B) entra no Pee Wees.
- Eliel Méndez Vázquez e Diego González Vázquez passam a ter 16 anos (artigo do Mundial B); os 9 da seleção que já estão na base
  ficam com nacionalidade México (a base não a tinha).
"""
import json, pathlib, hashlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
MX = ROOT / 'base' / 'mexico'
TODAY = date(2026, 9, 1)
CUERVOS = dict(nome='Cuervos', grupo=20, cidade='Cidade do México', lat=19.48, lng=-99.11, pavilhao=None, lotacao=200,
               orcamento=3000, pontos_ranking=1180, clube_mae=None)
# seleção mexicana (World Skate Games Assunção 2026) que já está na base: nacionalidade México
SELECAO = ['París González De Rosas', 'Bogdan González De Rosas', 'Eliel Méndez Vázquez', 'Francisco Méndez Vázquez',
           'Rogelio Telésforo Tovar', 'Charbel Salmón', 'Diego González Vázquez', 'Leonardo Leyva Camizao', 'Ángel Trejo Padilla']
# acertos de idade (artigo do Mundial B: 16 anos) — o nível atual fica, o potencial sobe
IDADE = {'Eliel Méndez Vázquez': (16, 11.5), 'Diego González Vázquez': (16, 11.0)}
# nível novo do Pee Wees (o potencial fica pelo menos igual)
NIVEL = {'Charbel Salmón': 11.0, 'Francisco Méndez Vázquez': 10.6, 'París González De Rosas': 10.6, 'Leonardo Leyva Camizao': 10.8,
         'Bogdan González De Rosas': 9.2, 'Eliel Méndez Vázquez': 8.4, 'Ángel Pérez': 6.0, 'Ángel Morales': 6.2,
         'Emiliano Morales': 5.8, 'Santiago Gómez': 5.0}
# jogadores reais novos: clube, nome, posição, idade, nível, potencial
NOVOS = [('Pee Wees', 'Andrik González de Rosas', 'Avançado', 16, 7.2, 12.0),
         ('Cuervos', 'Ethan Meneses Zárate', 'Avançado', 22, 6.4, 8.0)]
SURN = ['Hernández', 'García', 'Martínez', 'López', 'González', 'Pérez', 'Rodríguez', 'Sánchez', 'Ramírez', 'Cruz', 'Flores',
        'Gómez', 'Morales', 'Vázquez', 'Reyes', 'Jiménez', 'Torres', 'Díaz', 'Gutiérrez', 'Ruiz', 'Mendoza', 'Aguilar', 'Ortiz', 'Castillo']
GIVEN = ['Santiago', 'Mateo', 'Sebastián', 'Leonardo', 'Emiliano', 'Diego', 'Daniel', 'Alejandro', 'Iker', 'Rodrigo', 'Ángel',
         'Emilio', 'Fernando', 'Javier', 'Ricardo', 'Luis', 'Jorge', 'Óscar', 'Arturo', 'Héctor']
# classificação real da Liga Mexicana 2026 (grupos do Nacional da 1.ª época); o Cuervos não jogou a liga masculina
ORD = ['Pee Wees', 'Pee Wees B', 'RH Pájaros', 'Club Metro', 'RH Guadiana', 'Black Dragons', 'Pee Wees C', 'Cuervos']
# campeões antes do jogo (rinkhockeypro): ano, Liga Mexicana (1.º da tabela), Nacional Mexicano (vencedor, finalista)
HIST = [[2026, 'Pee Wees', 'Colorado Stallions', 'Pee Wees']]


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
    mx = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'México'}
    base = {p['nome']: p for p in v9['jogadores'] if p['clube'] in mx}
    used = {p['nome'] for p in v9['jogadores']}
    acertos = []
    pw = {p['nome']: p for p in v9['jogadores'] if mx.get(p['clube']) == 'Pee Wees'}
    for n in dict.fromkeys(SELECAO + list(NIVEL)):
        p = base.get(n) if n in SELECAO else pw.get(n)
        if not p or (n in SELECAO and p['gerado']): raise SystemExit('jogador não encontrado: ' + n)
        a = dict(nome=n, clube=mx[p['clube']])
        if n in SELECAO: a['nacionalidade'] = 'México'
        ca, pa = p['ca'], p['pa']
        if n in IDADE:
            age, pa = IDADE[n]
            a.update(idade=age, nascimento=birth(n, age))
        if n in NIVEL:
            ca = NIVEL[n]; pa = max(pa, ca)
            a.update(ca=ca, salario=max(p['salario'], wage(ca)))
        if n in IDADE or n in NIVEL: a.update(pa=pa, valor=money(ca, pa))
        acertos.append(a)
    players = []
    for club, nome, pos, age, ca, pa in NOVOS:
        if nome in used: raise SystemExit('já existe: ' + nome)
        used.add(nome)
        players.append(dict(clube=club, nome=nome, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(nome, age),
                            nacionalidade='México', salario=wage(ca), valor=money(ca, pa), contrato_ate='2028-06-30', gerado=False))
    # resto do Cuervos: 2 GR + 7 de campo (como o Black Dragons: alguns adultos e muitos jovens)
    name = CUERVOS['nome']
    for k in range(9):
        pos = 'Guarda-redes' if k < 2 else ('Defesa/Médio' if k % 2 else 'Avançado')
        age = (24 + int(h(name, k, 'age') * 10)) if k in (0, 2, 3) else (15 + int(h(name, k, 'age') * 5))
        ca = round(max(1.5, (6.0 if k in (0, 2, 3) else 2.4) + (h(name, k, 'ca') - .5) * 2.0 - (1.0 if k == 1 else 0)), 1)
        grow = 6.0 if age <= 17 else 4.5 if age <= 19 else 0.8
        pa = round(ca + grow * (.6 + .7 * h(name, k, 'pa')), 1)
        for t in range(80):
            nm = GIVEN[int(h(name, k, t, 'g') * len(GIVEN))] + ' ' + SURN[int(h(name, k, t, 's') * len(SURN))]
            if nm not in used: break
        used.add(nm)
        players.append(dict(clube=name, nome=nm, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(name + str(k), age),
                            nacionalidade='México', salario=wage(ca), valor=money(ca, pa),
                            contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", gerado=True))
    sq = [p for p in players if p['clube'] == name]
    print(f"  Cuervos: {len(sq)} jogadores, nível médio {sum(p['ca'] for p in sq) / len(sq):.1f}")
    MX.mkdir(parents=True, exist_ok=True)
    out = dict(fonte='rinkhockeypro.com (Liga Mexicana e Nacional Mexicano 2026) e diariohuarpe.com, recolhido 06/12/2026',
               clubes=[CUERVOS], jogadores=players, acertos=acertos, ordem_2026=ORD, historico=HIST)
    (MX / 'mexico.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(1, 'clube novo,', len(players), 'jogadores novos,', len(acertos), 'acertos')


if __name__ == '__main__':
    main()
