"""V6.04 · Internacionalizações reais (jogos e golos pela seleção A) dos jogadores do jogo.

Fonte: zerozero.pt, página «Jogadores» de cada seleção masculina de hóquei em patins (todas as competições),
recolhida a 08/12/2026 → `base/selecoes/zerozero_internacionalizacoes.txt` (só jogadores vivos até 42 anos).

Uso:  python -I ferramentas/internacionalizacoes_dados.py <db.json convertido pelo build_db.py>
Escreve `base/selecoes/internacionalizacoes.json` = lista [seleção, nome no jogo, nascimento, jogos, golos, tipo]
(tipo 'db' = jogador da base; 'nt92' = jogador livre das seleções acrescentado na V5.92, `NT92_P`).

Ligação: nome igual (sem acentos), nacionalidade do jogo igual ou vazia e idade com no máximo 4 anos de diferença
(ou sem data de nascimento na base). Casos com nome diferente ligados à mão em MAO; recusados em NAO.
Jogadores com outra nacionalidade no jogo ficam de fora (não se mistura a seleção)."""
import datetime
import json
import pathlib
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / 'base' / 'selecoes' / 'zerozero_internacionalizacoes.txt'
OUT = ROOT / 'base' / 'selecoes' / 'internacionalizacoes.json'
V592 = ROOT / 'ferramentas' / 'patches' / 'patch_v592.py'

# nome no zerozero | seleção → nome no jogo (mesma pessoa, nome escrito de outra maneira)
MAO = {
    'Sergi Miras|Espanha': 'Sergio Miras',
    'Anderson Neri|Angola': 'Anderson Nery',
    'Yannick Dysli|Suíça': 'Yanic Dysli',
    'Alexander Ober|Alemanha': 'Alex Ober',
    'João Vitor|Brasil': 'João Victor',
    'Sebastian Canizales|Colômbia': 'Juan Sebastián Canizales Bedoya',
    'Esteban Gallego|Colômbia': 'Esteban Gallego Zuluaga',
    'Samuel Correa|Colômbia': 'Samuel Correa Gómez',
    'Juan José Aristizábal|Colômbia': 'Juan José Aristizábal Montoya',
    'Felipe Agudelo|Colômbia': 'Felipe Agudelo Posada',
    'Miguel Pino Vasquez|Colômbia': 'Miguel Ángel Pino Vásquez',
    'Esteban Ruiz|Colômbia': 'Esteban Sáenz Ruiz',
    'Max Erath|Áustria': 'Maximilian Erath',
    'Victor Wally|Áustria': 'Victor-Manuel Wally',
    'Francisco Mendez|México': 'Francisco Méndez Vázquez',
    'Eliel Vásquez|México': 'Eliel Méndez Vázquez',
    'Bogdan González|México': 'Bogdan González De Rosas',
    'Ethan Meneses|México': 'Ethan Meneses Zárate',
    'Jorge Miranda-Pinto|Austrália': 'Jorge Miranda Pinto',
    'James Cook|Austrália': 'Jay Cook',
    'Exequiel Tamborindegui|Argentina': 'Exequiel Matias Tamborindegui',
    'Santiago Costa|Argentina': 'Santiago Nicolas Costa',
    'Gonzalo Acosta|Argentina': 'Gonzalo Eugenio Acosta Arancibia',
    'Matías Aciar|Argentina': 'Roberto Matias Aciar Medina',
    'Valentino Rossignoli|Argentina': 'Valentino Nicolas Rossignoli',
    'Ignacio de la Torre|Argentina': 'Ignacio Sebastian DE LA Torre Zapata',
    'Facundo Peralta|Argentina': 'Facundo Peralta Alonzo',
    'Gonzalo Aguirre|Argentina': 'Gonzalo Alejo Aguirre',  # GR de 38 anos (o Gonzalo Aguirre de 23 é outro)
    'Oscar Dias|Brasil': 'Oscar Dias Júnior',
    'Esteban Campo|Colômbia': 'Esteban Campo Arango',
    'Oscar Pataquiva|Colômbia': 'Oscar Giovanny Pataquiva Amaya',
    'Manuel Esteban|Colômbia': 'Manuel Esteban Bautista Forero',
    'Samuel Villa|Colômbia': 'Samuel Villa Giraldo',
    'David Ocampo|Colômbia': 'David Ocampo Salazar',
    'Julian Gil|Colômbia': 'Julián Gil Mayorquín',
    'Paris González|México': 'París González De Rosas',
    'Diego González|México': 'Diego González Vázquez',  # GR de 16 anos (o Diego González de 19 é outro)
    'Jack Thomas|Inglaterra': 'Jack Thomas',  # GR da Premier League (V5.66); idade da base inventada
}
# mesmo nome mas outra pessoa (idade e posição diferentes)
NAO = {'Mattia Cocco|Itália', 'Tobias Wahlen|Alemanha', 'Ryan Barnes|Inglaterra', 
       'Patrick Moor|Suíça', 'Kilian Hagspiel|Áustria', 'Tobias Winsauer|Áustria', 'Sebastian Mostogl|Áustria',
       'Stefan Sahler|Áustria', 'Jaime Herrera|Colômbia'}
PAIS = {'Egipto': 'Egito'}  # nome da seleção no jogo


def norm(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().replace('-', ' ')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z ]', '', s)).strip()


def age(b):
    y, m, d = map(int, b.split('-'))
    t = datetime.date(2026, 12, 8)
    return t.year - y - ((t.month, t.day) < (m, d))


def main():
    db = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    P = db['players']
    name = {}
    for r in db['rosters'].values():
        for n, role, k in r:
            name[k] = n
    idx = {}
    for k, n in name.items():
        idx.setdefault(norm(n), []).append(k)
    # jogadores livres das seleções (V5.92)
    txt = V592.read_text(encoding='utf-8')
    nt92 = {}
    for c, body in re.findall(r"'([^']+)':(\[\[.*?\]\])", txt.split('const NT92_P={', 1)[1].split('};', 1)[0], re.S):
        for n in re.findall(r"\['([^']+)','(?:GR|Avancado|DefesaMedio)'", body):
            nt92[(c, norm(n))] = n
    zz, c = [], None
    for line in SRC.read_text(encoding='utf-8').splitlines():
        if line.startswith('#'):
            if '|' not in line and len(line) > 1 and line[1] != ' ':
                c = line[1:]
            continue
        if '|' in line:
            z, n, pos, a, j, g = line.split('|')
            zz.append((c, n, int(a), int(j), int(g)))
    out, fora, used = [], [], set()
    for c, n, a, j, g in zz:
        key = n + '|' + c
        cg = PAIS.get(c, c)
        if key in NAO:
            fora.append((c, n, 'outra pessoa'))
            continue
        alvo = norm(MAO.get(key, n))
        if not idx.get(alvo) and (cg, alvo) not in nt92 and len(alvo.split()) == 2:  # apelido primeiro (Japão, Áustria…)
            inv = ' '.join(alvo.split()[::-1])
            if idx.get(inv):
                alvo = inv
        if (cg, alvo) in nt92:
            out.append([cg, nt92[(cg, alvo)], None, j, g, 'nt92'])
            continue
        ks = [k for k in idx.get(alvo, []) if k not in used and P[k][3] in (cg, None)
              and (key in MAO or not P[k][2] or abs(age(P[k][2]) - a) <= 4)]
        if len(ks) > 1:  # vários com o mesmo nome: o da idade mais perto
            ks.sort(key=lambda k: abs(age(P[k][2]) - a) if P[k][2] else 9)
            if P[ks[0]][2] and P[ks[1]][2] and abs(age(P[ks[0]][2]) - a) == abs(age(P[ks[1]][2]) - a):
                fora.append((c, n, 'ambíguo'))
                continue
        if not ks:
            if idx.get(alvo):
                fora.append((c, n, 'mesmo nome com outra nacionalidade/idade: ' +
                             ', '.join(f'{P[k][3]} {age(P[k][2]) if P[k][2] else "?"}' for k in idx[alvo])))
            continue
        k = ks[0]
        used.add(k)
        out.append([cg, name[k], P[k][2], j, g, 'db'])
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    por = {}
    for x in out:
        por[x[0]] = por.get(x[0], 0) + 1
    print(f'{len(out)} jogadores ligados de {len(zz)} do zerozero')
    print(', '.join(f'{k} {v}' for k, v in sorted(por.items(), key=lambda x: -x[1])))
    for x in fora:
        print('fora:', *x)


if __name__ == '__main__':
    main()
