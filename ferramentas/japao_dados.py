"""Japão (Japan League, Liga do Oeste, Campeonato do Leste, Torneio do Oeste e Campeonato do Japão): clubes novos, jogadores
e histórico, a partir das páginas da federação (worldskatejapan.or.jp: registos de todas as provas, regulamento da 5.ª Japan
League, resultados da 3.ª e 4.ª, prémios individuais). Prévia aprovada: `versoes/previa_japao.html` («A», emblemas, Liga do Oeste).

Grava base/japao/japao.json e os emblemas de GF Club, Infinity, Oriental Classic, Rikkyo e Senshu (recortados da classificação
da Japan League 2024 publicada pela federação) em base/emblemas/.
Uso: python ferramentas/japao_dados.py

- A federação não publica plantéis: entram os nomes reais dos prémios (melhor jogador, guarda-redes, marcador, espírito de luta)
  e os outros ficam inventados (nomes japoneses), 10 por equipa com 2 guarda-redes, com a força de cada clube (os do Oeste
  mais fracos: nunca chegaram ao pódio do Campeonato do Japão).
- St. Paul (セントポール) ganhou o Campeonato do Leste de 2026: entra na Japan League. Nishikaze (西風), Hanna (阪奈), KFC e JACKS
  jogam o Oeste (Itami): entram na Liga do Oeste (proposta aprovada pelo utilizador, não existe na realidade).
"""
import json, pathlib, hashlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
JP = ROOT / 'base' / 'japao'
TODAY = date(2026, 9, 1)
ITAMI = ('Itami', 34.784, 135.400)
# nome, grupo (22 Japan League, 50 Liga do Oeste), cidade, lat, lng, pavilhão, lotação, orçamento, pontos de ranking, nível de base
TEAMS = [
    ('St. Paul', 22, 'Grande Tóquio', 35.68, 139.69, None, 200, 3000, 1150, 5.0),
    ('Nishikaze', 50, *ITAMI, 'Pavilhão de Patinagem de Itami', 400, 2000, 900, 3.4),
    ('Hanna', 50, *ITAMI, 'Pavilhão de Patinagem de Itami', 400, 2000, 820, 3.0),
    ('KFC', 50, *ITAMI, 'Pavilhão de Patinagem de Itami', 400, 2000, 790, 2.8),
    ('JACKS', 50, *ITAMI, 'Pavilhão de Patinagem de Itami', 400, 2000, 750, 2.6),
]
# jogadores reais dos prémios da federação (posições e idades aproximadas)
REAL = [
    dict(clube='St. Paul', nome='Nishijima Sohei', posicao='Avançado', idade=25, ca=8.3, pa=9.3),      # MVP Leste 2026
    dict(clube='St. Paul', nome='Shintani Naoya', posicao='Guarda-redes', idade=26, ca=7.3, pa=8.0),   # melhor GR Leste 2026
    dict(clube='Nishikaze', nome='Omasa Mitsuhiro', posicao='Avançado', idade=29, ca=6.0, pa=6.0),     # MVP e marcador Oeste 2026
    dict(clube='Nishikaze', nome='Miguel Martínez Carbajal', posicao='Guarda-redes', idade=31, ca=5.6, pa=5.6, nac=None),  # GR Oeste 2026
    dict(clube='Nishikaze', nome='Shimizu Eishin', posicao='Defesa/Médio', idade=27, ca=5.0, pa=5.4),
    dict(clube='Hanna', nome='Harumoto Tomoki', posicao='Avançado', idade=26, ca=4.8, pa=5.2),
    dict(clube='KFC', nome='Hamasaki Daiki', posicao='Avançado', idade=25, ca=4.6, pa=5.2),
]
# jogadores inventados da base v9 trocados pelos reais (mesmo clube, mesma vaga no plantel)
RENAME = [
    dict(clube='Oriental Classic', de='Ito Yuma', nome='Makita Shohei', posicao='Avançado', idade=26, ca=7.6, pa=8.2),     # MVP Japan League 2024
    dict(clube='Oriental Classic', de='Sasaki Sora', nome='Uchiyama Hikaru', posicao='Defesa/Médio', idade=23, ca=6.2, pa=7.6),
    dict(clube='Infinity', de='Yamamoto Riku', nome='Murofushi Keishi', posicao='Guarda-redes', idade=27, ca=7.4, pa=7.8),  # GR 2024 e 2025
    dict(clube='Infinity', de='Takahashi Yuma', nome='Okada Satoshi', posicao='Avançado', idade=25, ca=7.8, pa=8.6),        # MVP Leste 2025
    dict(clube='Senshu University', de='Arata Yukihiro', nome='Arata Kodai', posicao='Defesa/Médio', idade=21, ca=4.6, pa=7.4),
]
SURN = ['Sato', 'Suzuki', 'Takahashi', 'Tanaka', 'Watanabe', 'Ito', 'Yamamoto', 'Nakamura', 'Kobayashi', 'Kato', 'Yoshida', 'Yamada',
        'Sasaki', 'Yamaguchi', 'Matsumoto', 'Inoue', 'Kimura', 'Hayashi', 'Shimizu', 'Yamazaki', 'Mori', 'Abe', 'Ikeda', 'Hashimoto',
        'Ishikawa', 'Ogawa', 'Fujita', 'Okada', 'Goto', 'Hasegawa', 'Murakami', 'Kondo', 'Ishii', 'Sakamoto', 'Endo', 'Aoki', 'Fujii']
GIVEN = ['Haruto', 'Sota', 'Yuto', 'Riku', 'Ren', 'Kaito', 'Takumi', 'Hinata', 'Daiki', 'Kenta', 'Shota', 'Yuki', 'Kazuki', 'Ryota',
         'Takuya', 'Naoki', 'Shun', 'Kohei', 'Tatsuya', 'Yusuke', 'Hiroki', 'Masato', 'Kenji', 'Shinya', 'Tomoya', 'Ryo', 'Akira']
# histórico (federação, página de registos): [época, 1.º, 2.º, 3.º]
HIST = {
    'Japan League': [['2025/26', 'GF Club', 'Oriental Classic', 'Infinity'], ['2024/25', 'GF Club', 'Oriental Classic', 'Rikkyo University'],
                     ['2023/24', 'GF Club', 'Rikkyo University', 'Senshu University'], ['2022/23', 'GF Club', 'Infinity', 'Rikkyo University']],
    'Liga do Oeste': [['2025', 'Nishikaze', 'Hanna', 'KFC'], ['2024', 'Nishikaze', 'Hanna', 'JACKS'], ['2022', 'Nishikaze', 'Hanna', 'KFC']],
    'Campeonato do Leste do Japão': [['2025', 'Infinity', 'Rikkyo University', 'GF Club'], ['2024', 'GF Club', 'Infinity', 'Senshu University'],
                                     ['2023', 'GF Club', 'Infinity', 'Rikkyo University'], ['2022', 'GF Club', 'Infinity', None]],
    'Torneio do Oeste do Japão': [['2024', 'Nishikaze', 'JACKS', 'Hanna'], ['2022', 'Nishikaze', 'Phoenix Club', 'Hanna']],
}
# Campeonato do Japão (全日本リンクホッケー選手権): edição, ano, 1.º, 2.º, 3.º
AJ = [
    (67, 2026, 'GF Club', 'Infinity', 'Oriental Classic'), (66, 2025, 'GF Club', 'Infinity', 'Oriental Classic'),
    (65, 2024, 'Infinity', 'GF Club', 'Rikkyo University'), (64, 2023, 'GF Club', 'Infinity', 'Senshu University'),
    (63, 2022, 'GF Club', 'Rikkyo University', 'Infinity'), (62, 2022, 'GF Club', 'Infinity', 'Rikkyo University'),
    (60, 2019, 'GF Club', 'MJ Club', 'Infinity'), (59, 2018, 'Infinity', 'MJ Club', 'Nerima DK'),
    (58, 2017, 'MJ Club', 'Oriental Classic', 'Infinity'), (57, 2016, 'MJ Club', 'Oriental Classic', 'Nerima DK'),
    (56, 2015, 'GF Club', 'Oriental Classic', 'MJ Club'), (55, 2014, 'Nerima DK', 'GF Club', 'MJ Club'),
    (54, 2013, 'Oriental Classic', 'Nerima DK', 'MJ Club'), (53, 2012, 'MJ Club', 'Nerima DK', 'Oriental Classic'),
    (52, 2011, 'Nerima DK', 'GF Club', 'MJ Club'), (51, 2010, 'MJ Club', 'Infinity', 'Nerima DK'),
    (50, 2009, 'GF Club', 'Nerima DK', 'Triple X'), (49, 2008, 'MJ Club', 'Triple X', 'Oriental Classic'),
    (48, 2007, 'MJ Club', 'Triple X', 'Rikkyo University'), (47, 2006, 'Triple X', 'Toyo University', 'MJ Club'),
    (46, 2005, 'MJ Club', 'GF Club', 'Triple X'), (45, 2004, 'MJ Club', 'Triple X', 'GF Club'),
    (44, 2003, 'MJ Club', 'Triple X', 'GF Club'), (43, 2002, 'GF Club', 'Triple X', 'Senshu University'),
    (42, 2001, 'Triple X', 'Nerima NSF', 'Tokyo International University'), (41, 2000, 'MJ Club', 'Tokyo Dome Club', 'Triple X'),
    (40, 1999, 'GF Club', 'MJ Club', 'Tokyo Dome Club'), (39, 1998, 'MJ Club', 'Tokyo Dome Club', 'GF Club'),
    (38, 1997, 'GF Club', 'Tokyo Dome Club', 'MJ Club'), (37, 1996, 'MJ Club', 'Tokyo Dome Club', 'GF Club'),
    (36, 1995, 'GF Club', 'R.C. Griffin', 'Tokyo Dome Club'), (35, 1994, 'GF Club', 'Tokyo Dome Club', 'MJ Club'),
    (34, 1993, 'Tokyo Dome Club', 'GF Club', 'Hakusan Club'), (33, 1992, 'Tokyo Dome Club', 'GF Club', 'Zetts Club'),
    (32, 1991, 'Tokyo Dome Club', 'GF Club', 'Rikkyo University'), (31, 1990, 'Hakusan Club', 'GF Club', 'Rikkyo University'),
    (30, 1989, 'GF Club', 'Hakusan Club', 'Toyo University'), (29, 1988, 'Korakuen Club', 'Hakusan Club', 'Tokushima Club'),
    (28, 1987, 'Hakusan Club', 'Korakuen Club', 'Zetts Club'), (27, 1986, 'Hakusan Club', 'Shinsei Club', 'Korakuen RF Club'),
    (26, 1985, 'Hakusan Club', 'Korakuen RF Club', 'Shinsei Club'), (25, 1984, 'Hakusan Club', 'Rikkyo University', 'Senshu University'),
    (24, 1983, 'Hakusan Club', 'Tokushima Club', 'Rikkyo University'), (23, 1982, 'Hakusan Club', 'Tokushima Club', 'Kofu Club'),
    (22, 1981, 'Korakuen BC Club', 'Yomiuriland Club', 'Seiyu Store Club'), (21, 1980, 'Korakuen BC Club', 'Seiyu Store Club', 'Shinsei Club'),
    (20, 1979, 'Korakuen BC Club', 'Shizuoka Zetts Club', 'Seiyu Store Club'), (19, 1978, 'Korakuen BC Club', 'Shinsei Club', 'Hakusan Club'),
    (18, 1977, 'Hakusan Club', 'Korakuen BC Club', 'Shinsei Club'), (17, 1976, 'Hakusan Club', 'Korakuen BC Club', 'Shinsei Club'),
    (16, 1975, 'Yomiuriland Club', 'Hakusan Club', 'Albatross Club'), (15, 1974, 'Hakusan Club', 'St. Paul Club', 'Yomiuriland Club'),
    (14, 1973, 'Korakuen Club', 'Hakusan Club', 'Albatross Club'), (13, 1972, 'Dax Club', 'Korakuen Club', 'Hakusan Club'),
    (12, 1971, 'Dax Club', 'Hakusan Club', 'Korakuen Club'), (11, 1970, 'Korakuen Club', 'Hakusan Club', 'Dax Club'),
    (10, 1969, 'Hakusan Club', 'Seibu Club', 'Ranger Club'), (9, 1968, 'Seibu Club', 'Hakusan Club', 'Tokyo Club'),
    (8, 1967, 'Seibu Club', 'Hakusan Club', 'Ranger Club'), (7, 1966, 'Seibu Club', 'Ranger Club', 'Tokushima Club'),
    (6, 1965, 'Seibu Club', 'Tokushima Club', 'Ranger Club'), (5, 1964, 'Ranger Club', 'Seibu Club', 'Tokushima Club'),
    (4, 1963, 'Seibu Club', 'Ranger Club', 'Tokyo Club'), (3, 1962, 'Tokyo Club', 'Seibu Club', 'Ranger Club'),
    (2, 1961, 'Ranger Club', 'Tokyo Club', 'Korakuen Club'), (1, 1960, 'Ranger Club', 'Tokyo Club', 'Korakuen Club'),
]
# ordens reais 2025/26 (para os cabeças de série da 1.ª época)
ORD = {'jl': ['GF Club', 'Oriental Classic', 'Infinity', 'Rikkyo University', 'Senshu University', 'Toyo University', 'St. Paul'],
       'oeste': ['Nishikaze', 'Hanna', 'KFC', 'JACKS']}


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def money(ca, pa):
    return int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500)


def birth(name, age):
    return f"{TODAY.year - age - 1}-{1 + int(h(name, 'm') * 12):02d}-{1 + int(h(name, 'd') * 28):02d}"


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    used = {p['nome'] for p in v9['jogadores']}
    clubs, players, renames = [], [], []
    for r in RENAME:
        renames.append(dict(r, nascimento=birth(r['nome'], r['idade']), nacionalidade='Japão', valor=money(r['ca'], r['pa']),
                            salario=int(round(r['ca'] * 6, -1))))
        used.add(r['nome'])
    for r in REAL:
        players.append(dict(clube=r['clube'], nome=r['nome'], posicao=r['posicao'], idade=r['idade'], ca=r['ca'], pa=r['pa'],
                            nascimento=birth(r['nome'], r['idade']), nacionalidade=r.get('nac', 'Japão'), salario=int(round(r['ca'] * 5, -1)),
                            valor=money(r['ca'], r['pa']), contrato_ate='2028-06-30', gerado=False))
        used.add(r['nome'])
    for name, grp, city, lat, lng, arena, cap, budget, pts, base in TEAMS:
        mine = [r for r in REAL if r['clube'] == name]
        gk0 = sum(r['posicao'] == 'Guarda-redes' for r in mine)
        for k in range(10 - len(mine)):
            pos = 'Guarda-redes' if k < 2 - gk0 else ('Avançado' if k % 2 else 'Defesa/Médio')
            age = 20 + int(h(name, k, 'age') * 16)
            ca = base + (1 - k / 9 - .5) * 2.4 + (h(name, k, 'ca') - .5) * 1.2
            ca = round(max(1.5, min(9.0, ca)), 1)
            grow = 2 if age <= 22 else 1 if age <= 24 else 0
            pa = round(ca + grow + max(0, (h(name, k, 'pa') - .4)) if grow else ca, 1)
            for t in range(80):
                nm = SURN[int(h(name, k, t, 's') * len(SURN))] + ' ' + GIVEN[int(h(name, k, t, 'g') * len(GIVEN))]
                if nm not in used: break
            used.add(nm)
            players.append(dict(clube=name, nome=nm, posicao=pos, idade=age, ca=ca, pa=pa, nascimento=birth(name + str(k), age),
                                nacionalidade='Japão', salario=int(round(ca * 3, -1)), valor=money(ca, pa),
                                contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", gerado=True))
        clubs.append(dict(nome=name, grupo=grp, cidade=city, lat=lat, lng=lng, pavilhao=arena, lotacao=cap, orcamento=budget,
                          pontos_ranking=pts, clube_mae=None))
        print(f"  {name:10} grupo {grp} nível médio {sum(p['ca'] for p in players if p['clube'] == name) / 10:.1f} (reais {len(mine)})")
    JP.mkdir(parents=True, exist_ok=True)
    out = dict(fonte='worldskatejapan.or.jp (World Skate Japan), recolhido 06/12/2026', clubes=clubs, jogadores=players,
               trocas=renames, historico=HIST, campeonato_japao=AJ, ordem_2025_26=ORD)
    (JP / 'japao.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(clubs), 'clubes novos,', len(players), 'jogadores novos,', len(renames), 'trocas')


def emblems():
    """Recorta os emblemas da classificação «Japan League 2024 · Men's standings» (federação) e grava-os em base/emblemas/."""
    import urllib.request
    from collections import deque
    from PIL import Image
    f = JP / 'logos' / 'standing.png'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(
            'https://worldskatejapan.or.jp/wp-content/uploads/2024/12/%E7%94%B7%E5%AD%90%E3%82%B9%E3%82%BF%E3%83%B3%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0.png',
            headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
    im = Image.open(f).convert('RGBA')
    rows = {'GF Club': 367, 'Oriental Classic': 422, 'Rikkyo University': 477, 'Infinity': 531, 'Senshu University': 585}
    for n, y in rows.items():
        dst = ROOT / 'base' / 'emblemas' / (n + '.png')
        if dst.exists(): continue
        c = im.crop((120, y - 26, 166, y + 26)); px = c.load(); W, H = c.size; bg = px[1, 1]
        seen = set(); q = deque([(x, 0) for x in range(W)] + [(x, H - 1) for x in range(W)] + [(0, j) for j in range(H)] + [(W - 1, j) for j in range(H)])
        while q:   # fundo da linha da tabela → transparente
            x, j = q.popleft()
            if (x, j) in seen or not (0 <= x < W and 0 <= j < H): continue
            seen.add((x, j)); p = px[x, j]
            if sum(abs(p[i] - bg[i]) for i in range(3)) > 60: continue
            px[x, j] = (0, 0, 0, 0); q.extend([(x + 1, j), (x - 1, j), (x, j + 1), (x, j - 1)])
        c = c.crop(c.getbbox()); c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
        c.save(dst)


if __name__ == '__main__':
    main()
    emblems()
