"""Argentina (V5.69): 20 clubes novos de San Juan (Serie A1 e A2), Mendoza e Buenos Aires.

Grava base/argentina/argentina.json (lido pelo `ferramentas/build_db.py`).
Uso: python ferramentas/argentina_dados.py

- Os 20 clubes argentinos que já estavam no jogo (base v9) ficam com os seus plantéis reais.
- Clubes novos: nomes dos jogadores tirados das listas de goleadores e das crónicas de 2026 (sobrepatines.com.ar para a
  Serie A1/A2 de San Juan; Los Andes / Diario Uno / Mendoza Post para Mendoza), recolhidos a 05/12/2026. Os sites não
  publicam idades, números nem guarda-redes: idade estimada, os que faltam para 10 (sempre 2 guarda-redes) são inventados
  com nomes argentinos. Buenos Aires (Estudiantil Porteño, Vélez, San Lorenzo, Ciudad): sem listas públicas, todos inventados.
- Nível pela força real da equipa em 2026 (lugar na liga), à volta do nível médio dos clubes da mesma liga que já existem.
"""
import json, pathlib, hashlib, sys, unicodedata
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
AR = ROOT / 'base' / 'argentina'
TODAY = date(2026, 9, 1)

# nome no jogo, clube principal, liga (A1/A2/MZ/BA), cidade, lat, lng, nível médio alvo, lotação, orçamento,
# jogadores reais (nome, posição: A = avançado, D = defesa/médio), clube do jogador no site
TEAMS = [
    ('Atlético Argentino', None, 'A1', 'San Juan', -31.537, -68.536, 11.9, 900, 120000,
     [('Ignacio Prudkin', 'A'), ('Franco Lobos', 'A'), ('Ignacio Liñán', 'A'), ('Valentino Giuliani', 'D'), ('Lucas Semeraro', 'D'),
      ('Brian Maldonado', 'D'), ('Mateo Lorenzo', 'A'), ('Martín Montiveros', 'D')]),
    ('Aberastain', None, 'A1', 'Pocito', -31.661, -68.583, 11.3, 700, 95000,
     [('Ezequiel Chávez', 'A'), ('Cristian Chávez', 'A'), ('Valentino Garcés', 'D'), ('Gabriel Babick', 'D'), ('Emiliano Gentile', 'A'),
      ('Facundo Blanco', 'D'), ('Alex Silva', 'D')]),
    ('SEC', None, 'A1', 'San Juan', -31.531, -68.521, 10.9, 600, 85000,
     [('Franco Gómez', 'A'), ('Bautista Carrión', 'A'), ('Franco Giuliani', 'D'), ('Alexis Torres', 'D'), ('Thiago Moreira', 'A'),
      ('Santiago Díaz', 'D'), ('Diego Gómez', 'D'), ('Máximo Gómez', 'A')]),
    ('Estudiantil', None, 'A2', 'Santa Lucía', -31.540, -68.498, 10.3, 450, 60000,
     [('Emanuel Rodríguez', 'A'), ('Lucas Andrada', 'A'), ('Santiago Serafini', 'D'), ('Donato Martinazzo', 'D'), ('Zacarías Bridge', 'A'),
      ('Valentino Escudero', 'D'), ('Franco Becerra', 'D'), ('Fernando Albarracín', 'A')]),
    ('Colón', None, 'A2', 'San Juan', -31.545, -68.540, 9.9, 400, 52000,
     [('Nicolás Migani', 'A'), ('Ernesto Castro', 'A'), ('Facundo Massa', 'D'), ('Matías Salinas', 'D'), ('Matías Coria', 'A'),
      ('Cristian Figueroa', 'D'), ('Emiliano Sastre', 'D'), ('Jeremías Andrada', 'A')]),
    ('Caucetera', None, 'A2', 'Caucete', -31.652, -68.281, 9.7, 400, 48000,
     [('Ariel Ferré', 'A'), ('Ismael Mateo', 'A'), ('Gonzalo Sesé', 'D'), ('Guillermo Sosa', 'D'), ('Franco Sirerol', 'A'),
      ('Alex Sánchez', 'D')]),
    ('Unión', None, 'A2', 'Villa Krause', -31.580, -68.540, 9.7, 350, 46000,
     [('Daniel Albarracín', 'A'), ('Mariano Castro', 'A'), ('Matías Arias', 'D'), ('Isaías Agüero', 'D'), ('Matías Pérez', 'A'),
      ('Facundo Montigel', 'D'), ('Julián Castro', 'D'), ('Jeremías Quijano', 'A')]),
    ('Huarpes', None, 'A2', 'Chimbas', -31.498, -68.531, 9.4, 350, 42000,
     [('Luis Maldonado', 'A'), ('Angelo Degiorgis', 'A'), ('Martín Giménez', 'D'), ('Diego Olaya', 'D'), ('Franco Sánchez', 'A')]),
    ('Barrio Rivadavia', None, 'A2', 'Rivadavia', -31.531, -68.585, 9.4, 350, 42000,
     [('Raúl Tejada', 'A'), ('Gonzalo Aracena', 'A'), ('Fernando Reyes', 'D'), ('Gabriel Muñoz', 'D'), ('Ignacio García', 'A'),
      ('Uriel Méndez', 'D'), ('Joaquín Vila', 'D'), ('Mariano González', 'A')]),
    ('Sarmiento', None, 'A2', 'Albardón', -31.437, -68.526, 9.2, 300, 38000,
     [('Mathías Calivar', 'A'), ('Tobías Martín', 'A'), ('Gonzalo Calivar', 'D'), ('Agustín Navarro', 'D'), ('Pablo Mallea', 'A'),
      ('Santiago Martín', 'D')]),
    ('Angaco', None, 'A2', 'Villa del Salvador', -31.447, -68.401, 9.0, 300, 36000,
     [('Martín Villalba', 'A'), ('Darío Becerra', 'A'), ('Leonel Mine', 'D'), ('Enzo Domínguez', 'D'), ('Felipe D\'Anna', 'A'),
      ('Jerónimo Vargas', 'D'), ('Juan Giménez', 'D'), ('Gabriel Gómez', 'A'), ('Pablo Olivera', 'D')]),
    ('UVT Sub-23', 'UVT', 'A2', 'Trinidad', -31.548, -68.522, 9.6, 300, 30000, []),
    ('Palmira', None, 'MZ', 'Palmira', -33.050, -68.560, 10.6, 500, 70000,
     [('Valentino Croce', 'A'), ('Maximiliano Patti', 'D')]),
    ('Maipú-Giol', None, 'MZ', 'Maipú', -32.983, -68.787, 10.1, 450, 60000,
     [('Leo Quevedo', 'A'), ('Agustín Priori', 'A'), ('Ignacio Colussi', 'D'), ('Jesús Cali', 'D')]),
    ('Banco Mendoza', None, 'MZ', 'Mendoza', -32.889, -68.845, 9.7, 400, 52000,
     [('Paul Bonet', 'A')]),
    ('Petroleros', None, 'MZ', 'Godoy Cruz', -32.927, -68.846, 9.5, 400, 50000,
     [('Matías Baieli', 'A'), ('Nicolás Rojo', 'D'), ('Leonardo Huidobro', 'D')]),
    ('Estudiantil Porteño', None, 'BA', 'Ramos Mejía', -34.641, -58.565, 10.9, 700, 80000, []),
    ('Vélez Sarsfield', None, 'BA', 'Buenos Aires', -34.636, -58.521, 10.1, 600, 70000, []),
    ('San Lorenzo', None, 'BA', 'Buenos Aires', -34.652, -58.440, 9.9, 500, 65000, []),
    ('Ciudad', None, 'BA', 'Buenos Aires', -34.546, -58.461, 9.3, 400, 55000, []),
]
FIRST = ['Matías', 'Juan Cruz', 'Tomás', 'Santiago', 'Franco', 'Facundo', 'Nicolás', 'Lautaro', 'Agustín', 'Joaquín', 'Ignacio',
         'Bautista', 'Valentín', 'Lucas', 'Gonzalo', 'Federico', 'Maximiliano', 'Thiago', 'Benjamín', 'Emiliano', 'Rodrigo',
         'Ezequiel', 'Mauricio', 'Leandro', 'Gastón', 'Nahuel', 'Ramiro', 'Germán', 'Julián', 'Bruno']
LAST = ['Fernández', 'Rodríguez', 'Gómez', 'López', 'Martínez', 'Díaz', 'Pérez', 'Romero', 'Sosa', 'Álvarez', 'Torres', 'Ruiz',
        'Ramírez', 'Flores', 'Acosta', 'Benítez', 'Medina', 'Herrera', 'Suárez', 'Aguirre', 'Ojeda', 'Quiroga', 'Ferrari',
        'Moyano', 'Paredes', 'Lucero', 'Videla', 'Coronel', 'Peralta', 'Olivares', 'Bustos', 'Ponce', 'Navarro', 'Funes']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def plain(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')


def salary(ca, f=1.0):
    return int(round(2.8 * ca ** 2.19 * f / 10) * 10)


def value(ca, pa):
    return int(round(0.094 * ((ca + pa) / 2) ** 4.8 / 500) * 500)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    have = {plain(p['nome']) for p in v9['jogadores']}
    clubs, players, used, skipped = [], [], set(have), []
    for name, parent, lg, city, lat, lng, lvl, cap, budget, real in TEAMS:
        youth = parent is not None
        roster = []
        for nm, pos in real:
            if plain(nm) in have: skipped.append(nm + ' (' + name + ')'); continue
            roster.append((nm, 'Avançado' if pos == 'A' else 'Defesa/Médio', True))
            used.add(plain(nm))
        nreal = len(roster)
        # 2 guarda-redes inventados e jogadores de campo até 10
        fill = ['Guarda-redes', 'Guarda-redes'] + [('Avançado' if k % 2 else 'Defesa/Médio') for k in range(max(0, 8 - nreal))]
        for k, pos in enumerate(fill):
            for t in range(80):
                nm = FIRST[int(h(name, k, t, 'f') * len(FIRST))] + ' ' + LAST[int(h(name, k, t, 'l') * len(LAST))]
                if plain(nm) not in used: break
            used.add(plain(nm))
            roster.append((nm, pos, False))
        n = len(roster)
        # ordem de força: os reais primeiro (são os goleadores), depois o 1.º GR, os inventados e o 2.º GR
        order = sorted(range(n), key=lambda i: (not roster[i][2], roster[i][1] == 'Guarda-redes' and i != nreal, i))
        for rank, i in enumerate(order):
            nm, pos, is_real = roster[i]
            if youth: age = 17 + int(h(name, nm, 'age') * 7)
            else: age = 19 + int(h(name, nm, 'age') * 14)
            r = 1 - rank / max(1, n - 1)
            ca = lvl + (r - .5) * 3.0 + (h(name, nm, 'ca') - .5) * 1.4 - (1.2 if age < 19 else 0)
            ca = round(max(4.0, min(15.0, ca)), 1)
            grow = 5 if age <= 17 else 4 if age <= 19 else 3 if age <= 21 else 2 if age <= 23 else 1 if age <= 25 else 0
            pa = round(min(18.5, ca + grow + (h(name, nm, 'pa') - .3) * 1.4) if grow else ca, 1)
            players.append(dict(clube=name, nome=nm, posicao=pos, real=is_real,
                                nascimento=f"{TODAY.year - age - 1}-{1 + int(h(name, nm, 'm') * 12):02d}-{1 + int(h(name, nm, 'd') * 28):02d}",
                                idade=age, nacionalidade='Argentina', ca=ca, pa=pa, salario=salary(ca, .55 if youth else 1),
                                valor=value(ca, pa), numero='', contrato_ate=f"{2027 + (h(name, nm, 'ct') > .45)}-06-30"))
        mine = [p for p in players if p['clube'] == name]
        clubs.append(dict(nome=name, clube_mae=parent, liga=lg, cidade=city, pavilhao=None, lat=lat, lng=lng, pais='Argentina',
                          lotacao=cap, orcamento=budget, pontos_ranking=int(round(1500 + (lvl - 8) * 160))))
        print(f"  {name:24} {lg} nível {sum(p['ca'] for p in mine) / len(mine):.1f}  reais {nreal}")
    AR.mkdir(parents=True, exist_ok=True)
    (AR / 'argentina.json').write_text(json.dumps(dict(
        fonte='sobrepatines.com.ar (Serie A1/A2 de San Juan 2026), Los Andes, Diario Uno e Mendoza Post (Mendoza 2026); recolhido a 05/12/2026',
        clubes=clubs, jogadores=players), ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(clubs), 'clubes,', len(players), 'jogadores (', sum(p['real'] for p in players), 'com nome real)')
    if skipped: print('já no jogo (não repetidos):', ', '.join(skipped))


# Emblemas (autorizado pelo utilizador): San Juan = imagens da app da Federación Sanjuanina de Patín (fspatin.com/app21,
# assets/logos/clubes/<n>.png); Buenos Aires, Andes Talleres e Atlético Palmira = Wikimedia Commons (logótipo da Wikipédia em espanhol).
# O Ciudad não tem emblema na Wikipédia (só uma foto da sede). Os outros clubes de Mendoza (Casa de Italia, Impsa, Murialdo, San Martín, B. Rivadavia, Maipú-Giol, Banco Mendoza, Petroleros) não
# têm emblema público: ficam com o emblema desenhado pelo jogo.
FSP = {'Social': 1, 'CPC': 2, 'Estudiantil': 3, 'Olimpia': 4, 'UVT': 5, 'UVT Sub-23': 5, 'Lomas': 6, 'Huarpes': 7, 'Aberastain': 8,
       'Unión': 9, 'Barrio Rivadavia': 10, 'Bancaria': 11, 'Valenciano': 13, 'Caucetera': 16, 'Hispano': 17, 'Richet Zapata': 19,
       'Colón': 27, 'SEC': 28, 'Sarmiento': 29, 'Angaco': 62, 'Atlético Argentino': 63, 'Altos': 67}
WIKI = {'A. Talleres': 'Andes Talleres Sport Club', 'Arg. Juniors': 'Asociación Atlética Argentinos Juniors',
        'Estudiantil Porteño': 'Club Atlético Estudiantil Porteño', 'Huracan': 'Club Atlético Huracán',
        'River Plate': 'Club Atlético River Plate', 'San Lorenzo': 'Club Atlético San Lorenzo de Almagro',
        'Vélez Sarsfield': 'Club Atlético Vélez Sarsfield',
        'Geba Bs As': 'Gimnasia y Esgrima de Buenos Aires', 'Palmira': 'Club Atlético Palmira'}

KEEP_WHITE = {'Estudiantil Porteño'}   # o branco do escudo toca nos cantos: não tirar o fundo


def emblems():
    import io, urllib.request, urllib.parse, urllib.error
    from PIL import Image
    UA = {'User-Agent': 'HoqueiManager/1.0 (jogo pessoal)'}
    def get(u):
        import time
        for k in range(6):
            try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            except urllib.error.HTTPError as e:
                if e.code != 429 or k == 5: raise
                time.sleep(8 * (k + 1))
    em = ROOT / 'base' / 'emblemas'; ld = AR / 'logos'; ld.mkdir(parents=True, exist_ok=True)
    src = {n: ('fsp' + str(i), 'https://www.fspatin.com/app21/assets/logos/clubes/' + str(i) + '.png') for n, i in FSP.items()}
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'pageimages', 'piprop': 'thumbnail', 'pithumbsize': 500,
                                'titles': '|'.join(WIKI.values()), 'format': 'json', 'redirects': 1})
    r = json.loads(get('https://es.wikipedia.org/w/api.php?' + q))
    alias = {x['from']: x['to'] for x in r['query'].get('redirects', [])}
    thumb = {p['title']: p.get('thumbnail', {}).get('source') for p in r['query']['pages'].values()}
    for n, t in WIKI.items():
        u = thumb.get(alias.get(t, t))
        if u: src[n] = ('wiki_' + hashlib.md5(t.encode()).hexdigest()[:8], u)
        else: print('sem imagem na Wikipédia:', n)
    made = 0
    for name, (key, url) in src.items():
        f = ld / (key + '.img')
        if not f.exists(): f.write_bytes(get(url))
        dst = em / (name + '.png')
        if dst.exists(): continue
        im = Image.open(io.BytesIO(f.read_bytes())); im.load(); im = im.convert('RGBA')
        im = Image.frombytes('RGBA', im.size, im.tobytes())   # sem perfis de cor nem textos escondidos
        px = im.load(); w, hh = im.size
        # fundo branco opaco (imagens sem transparência) → transparente a partir dos cantos
        if name not in KEEP_WHITE and all(px[x, y][3] == 255 and min(px[x, y][:3]) > 235 for x, y in [(0, 0), (w - 1, 0), (0, hh - 1), (w - 1, hh - 1)]):
            from collections import deque
            seen = set(); dq = deque([(0, 0), (w - 1, 0), (0, hh - 1), (w - 1, hh - 1)])
            while dq:
                x, y = dq.popleft()
                if (x, y) in seen or not (0 <= x < w and 0 <= y < hh): continue
                seen.add((x, y)); c = px[x, y]
                if c[3] and min(c[:3]) > 235:
                    px[x, y] = (255, 255, 255, 0); dq.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
        bb = im.getbbox()
        if bb: im = im.crop(bb)
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(dst, optimize=True); made += 1
    print(made, 'emblemas novos')


if __name__ == '__main__':
    main()
    emblems()
