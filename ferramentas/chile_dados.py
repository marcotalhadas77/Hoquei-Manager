"""Chile (Liga de Honor e Liga Regular): clubes novos da Liga Regular e emblemas do site da federação (mashockey.cl).

Grava base/chile/chile.json e os emblemas em base/emblemas/.
Uso: python ferramentas/chile_dados.py

- Liga de Honor: os 8 clubes da base v9 (ficam como estão, com os plantéis da base).
- Liga Regular (2.ª no jogo): Palestino, Kellun, La Cisterna e Rhinos PAC + as equipas B de León Prado, Red Star e Thomas Bata
  (as equipas «A»/«B» da Liga Regular real que pertencem a clubes da Liga de Honor).
- O site não publica plantéis nem goleadores: jogadores inventados (nomes chilenos), 10 por equipa com 2 guarda-redes;
  nível pela força da equipa no Clausura 2026 da Liga Regular (pontos por jogo, tabela recolhida a 05/12/2026).
"""
import json, pathlib, hashlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
CL = ROOT / 'base' / 'chile'
TODAY = date(2026, 9, 1)
# nome no jogo, principal, cidade, lat, lng, pontos/jogos no Clausura 2026 da Liga Regular, emblema no site
TEAMS = [
    ('Palestino', None, 'La Cisterna', -33.53, -70.66, (38, 16), 'palestino'),
    ('Kellun', None, 'Concón', -32.92, -71.52, (37, 15), 'kellun'),
    ('HC San Jorge', None, 'La Cisterna', -33.53, -70.66, (26, 10), 'sanjorge'),
    ('Rhinos PAC', None, 'Pedro Aguirre Cerda', -33.49, -70.67, (14, 16), 'rhinos'),
    ('León Prado B', 'León Prado', 'Santiago', -33.45, -70.65, (25, 16), 'leon'),
    ('Red Star B', 'Red Star', 'Santiago', -33.45, -70.65, (8, 15), 'redstar'),
    ('Thomas Bata B', 'Thomas Bata', 'Peñaflor', -33.61, -70.88, (26, 16), 'bata'),
]
# jogadores da seleção do Chile (Mundial 2026, worldskate.org + zerozero.pt) que não estavam no jogo; os outros 8 já lá estão
# (Á. Osorio e E. García no Thomas Bata, F. Márquez no Independiente, D. Rojas, J. Fernández, V. Soto, M. Drago, C. Paneque)
REAL = [
    dict(clube='Thomas Bata', nome='Diego García', posicao='Guarda-redes', nascimento='2002-05-20', ca=11.5, pa=13.5),
    dict(clube='Independiente La Florida', nome='Benjamín Osorio', posicao='Defesa/Médio', nascimento='2005-06-16', ca=9.0, pa=13.0),
    dict(clube='HC San Jorge', nome='Alfredo Barbano', posicao='Guarda-redes', nascimento='2005-10-26', ca=9.0, pa=13.0),
    dict(clube='HC San Jorge', nome='Raimundo Campos', posicao='Defesa/Médio', nascimento='2004-03-17', ca=9.5, pa=12.5),
]
# emblemas dos 8 clubes que já estão no jogo
OLD = {'León Prado': 'leon', 'Thomas Bata': 'bata', 'Red Star': 'redstar', 'Marruecos HP': 'marruecos',
       'Estudiantil San Miguel': 'estudiantil', 'Independiente La Florida': 'idf', 'Sagu-Peñalolén': 'sagu', 'Patín Vilanova': 'vilanova'}
FIRST = ['Matías', 'Benjamín', 'Vicente', 'Martín', 'Joaquín', 'Agustín', 'Tomás', 'Cristóbal', 'Sebastián', 'Diego', 'Felipe',
         'Ignacio', 'Nicolás', 'Maximiliano', 'Lucas', 'Gaspar', 'Bastián', 'Francisco', 'Javier', 'Rodrigo', 'Camilo', 'Pablo']
LAST = ['González', 'Muñoz', 'Rojas', 'Díaz', 'Pérez', 'Soto', 'Contreras', 'Silva', 'Martínez', 'Sepúlveda', 'Morales', 'Rodríguez',
        'López', 'Fuentes', 'Hernández', 'Torres', 'Araya', 'Flores', 'Espinoza', 'Valenzuela', 'Castillo', 'Tapia', 'Reyes', 'Gutiérrez']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    ch = {c['id']: c['nome'] for c in v9['clubes'] if c.get('pais') == 'Chile'}
    cas = {}
    for p in v9['jogadores']:
        if p['clube'] in ch: cas.setdefault(ch[p['clube']], []).append(p['ca'])
    honor = sum(sum(v) / len(v) for v in cas.values()) / len(cas)   # nível médio da Liga de Honor
    clubs, players, used = [], [], set()
    for r in REAL:
        age = TODAY.year - int(r['nascimento'][:4]) - (r['nascimento'][5:] > TODAY.isoformat()[5:])
        k_sal = 2.6 if r['clube'] in [t[0] for t in TEAMS] else 3.4
        players.append(dict(r, idade=age, nacionalidade='Chile', salario=int(round(k_sal * r['ca'] ** 2 / 10) * 10),
                            valor=int(round(30 * ((r['ca'] + r['pa']) / 2) ** 2.4 / 500) * 500), numero='', contrato_ate='2028-06-30',
                            gerado=False, selecao=True))
        used.add(r['nome'])
    for name, parent, city, lat, lng, (pts, gp), _ in TEAMS:
        st = pts / (3 * gp)
        base = honor - 3.0 + (st - .5) * 3 - (1.0 if parent else 0)
        if parent: base = min(base, sum(cas[parent]) / len(cas[parent]) - 2)
        mine = [r for r in REAL if r['clube'] == name]
        gk0 = sum(r['posicao'] == 'Guarda-redes' for r in mine)
        for k in range(10 - len(mine)):
            pos = 'Guarda-redes' if k < 2 - gk0 else ('Avançado' if k % 2 else 'Defesa/Médio')
            age = (16 if parent else 18) + int(h(name, k, 'age') * (8 if parent else 15))
            r = 1 - k / 9
            ca = base + (r - .5) * 2.5 + (h(name, k, 'ca') - .5) * 1.2 - (1 if age < 18 else 0)
            ca = round(max(3.0, min(13.0, ca)), 1)
            grow = 5 if age <= 16 else 4 if age <= 18 else 3 if age <= 20 else 2 if age <= 22 else 1 if age <= 24 else 0
            pa = round(min(18.0, ca + grow + (h(name, k, 'pa') - .3) * 1.2) if grow else ca, 1)
            for t in range(50):
                nm = FIRST[int(h(name, k, t, 'f') * len(FIRST))] + ' ' + LAST[int(h(name, k, t, 'l') * len(LAST))]
                if nm not in used: break
            used.add(nm)
            players.append(dict(clube=name, nome=nm, posicao=pos,
                                nascimento=f"{TODAY.year - age - 1}-{1 + int(h(name, k, 'm') * 12):02d}-{1 + int(h(name, k, 'd') * 28):02d}",
                                idade=age, nacionalidade='Chile', ca=ca, pa=pa,
                                salario=int(round(2.6 * ca * ca * (.6 if parent else 1) / 10) * 10),
                                valor=int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500), numero='',
                                contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", gerado=True))
        clubs.append(dict(nome=name, clube_mae=parent, cidade=city, pavilhao=None, lat=lat, lng=lng, divisao='LR', pais='Chile',
                          lotacao=int(150 + round(st * 200, -1)), orcamento=int(round((6000 + st * 9000) * (.6 if parent else 1), -3)),
                          pontos_ranking=int(round(1450 + st * 250)), pts=pts, jogos=gp))
        print(f"  {name:16} força {st:.2f} nível médio {sum(p['ca'] for p in players if p['clube'] == name) / 10:.1f} (reais {len(mine)})")
    CL.mkdir(parents=True, exist_ok=True)
    (CL / 'chile.json').write_text(json.dumps(dict(fonte='mashockey.cl (Federación Deportiva Nacional de Hockey y Patinaje), recolhido 05/12/2026',
                                                   nivel_honor=round(honor, 2), clubes=clubs, jogadores=players), ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(clubs), 'clubes novos,', len(players), 'jogadores (', len(REAL), 'da seleção); nível médio da Honor', round(honor, 2))


def emblems():
    import io, urllib.request
    from PIL import Image
    em = ROOT / 'base' / 'emblemas'; ld = CL / 'logos'; ld.mkdir(parents=True, exist_ok=True)
    made = 0
    for name, src in list(OLD.items()) + [(t[0], t[6]) for t in TEAMS]:
        f = ld / (src + '.img')
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(urllib.request.Request('https://mashockey.cl/logos/' + src + '.png',
                                                                        headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
        dst = em / (name + '.png')
        if dst.exists(): continue
        im = Image.open(io.BytesIO(f.read_bytes())); im.load(); im = im.convert('RGBA')
        im = Image.frombytes('RGBA', im.size, im.tobytes())   # sem perfis de cor nem textos escondidos
        bb = im.getbbox()
        if bb: im = im.crop(bb)
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(dst, optimize=True); made += 1
    print(made, 'emblemas novos')


if __name__ == '__main__':
    main()
    emblems()
