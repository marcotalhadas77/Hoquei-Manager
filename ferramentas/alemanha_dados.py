"""Alemanha (1. Bundesliga, 2. Bundesliga e Regionalliga West): junta os dados reais da federação (DRIV) e estima o que falta.

Lê   base/alemanha/driv_jogos.json      (feito por ferramentas/alemanha_baixar.py: jogos e fichas de 2026/27 e 2025/26)
     base/hoquei_2026-27_v9.json        (os 6 clubes da 1. Bundesliga que já estão no jogo e todos os jogadores da base)
Grava base/alemanha/alemanha.json.

Regras (como em França):
- jogadores = quem aparece nas fichas de 2026/27 (e, se a equipa tiver menos de 10, os de 2025/26 que não mudaram de clube);
- cada jogador fica na equipa de nível mais alto onde jogou pelo menos 35% dos jogos (ou 2 jogos);
- 1. Bundesliga: ficam os jogadores da base v9 (nível, atributos); quem está nas fichas e não na base entra com nível estimado;
- nacionalidade: a da base v9 se o jogador lá estiver; senão Alemanha (a federação não a publica); idade estimada;
- nível estimado (0-20) = base da divisão + força da equipa (pontos por jogo) + lugar no plantel + idade;
- guarda-redes = jogou na baliza («Torhüter») em alguma ficha; número = o que usou mais vezes; treinador = 1.º da equipa
  técnica mais vezes na ficha.
"""
import json, pathlib, hashlib, sys, unicodedata, collections, difflib
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
DE = ROOT / 'base' / 'alemanha'
TODAY = date(2026, 9, 1)
MIN_SQUAD, MAX_SQUAD = 10, 16

# nome no site (todas as maneiras) → (nome no jogo, equipa principal, cidade, divisão, pavilhão, lat, lng)
TEAMS = [
    (('RSC Cronenberg',), 'RSC Cronenberg', None, 'Wuppertal', '1BL', None, 51.21, 7.13),
    (('SK Germania Herringen',), 'Germania Herringen', None, 'Hamm', '1BL', None, 51.65, 7.75),
    (('RESG Walsum', 'RESG Walsum I'), 'RESG Walsum', None, 'Duisburg', '1BL', None, 51.53, 6.75),
    (('TuS-Düsseldorf Nord', 'TuS Düsseldorf-Nord', 'TuS-Düsseldorf Nord I'), 'Dusseldorf-Nord', None, 'Dusseldorf', '1BL', None, 51.27, 6.79),
    (('IGR Remscheid',), 'IGR Remscheid', None, 'Remscheid', '1BL', None, 51.18, 7.19),
    (('RHC Recklinghausen',), 'RHC Recklinghausen', None, 'Recklinghausen', '1BL', None, 51.61, 7.20),
    (('RSC Darmstadt',), 'RSC Darmstadt', None, 'Darmstadt', '2BL', None, 49.87, 8.65),
    (('RSC Gera Blue Lions', 'RSC Gera'), 'RSC Gera', None, 'Gera', '2BL', 'Panndorfhalle', 50.88, 12.08),
    (('SG Sächsische Löwen',), 'SG Sächsische Löwen', None, 'Chemnitz', '2BL', None, 50.83, 12.92),
    (('ERSC Schwerte',), 'ERSC Schwerte', None, 'Schwerte', '2BL', None, 51.44, 7.57),
    (('ERG Iserlohn',), 'ERG Iserlohn', None, 'Iserlohn', 'RL', None, 51.38, 7.70),
    (('HSV Krefeld I', 'HSV Krefeld'), 'HSV Krefeld', None, 'Krefeld', 'RL', None, 51.38, 6.51),
    (('SC Moskitos Wuppertal', 'SC Moskitos Wuppertal e.V.'), 'SC Moskitos Wuppertal', None, 'Wuppertal', 'RL', None, 51.26, 7.15),
    (('SG Lichtstad/Calenberg',), 'SG Lichtstad/Calenberg', None, 'Eindhoven', 'RL', None, 51.44, 5.48),
    (('HSV Krefeld II',), 'HSV Krefeld B', 'HSV Krefeld', 'Krefeld', 'RL', None, 51.38, 6.51),
    (('RHC Recklinghausen II',), 'RHC Recklinghausen B', 'RHC Recklinghausen', 'Recklinghausen', 'RL', None, 51.61, 7.20),
    (('TuS-Düsseldorf Nord II',), 'Dusseldorf-Nord B', 'Dusseldorf-Nord', 'Dusseldorf', 'RL', None, 51.27, 6.79),
    (('RSC Cronenberg II',), 'RSC Cronenberg B', 'RSC Cronenberg', 'Wuppertal', 'RL', None, 51.21, 7.13),
    (('IGR Remscheid II',), 'IGR Remscheid B', 'IGR Remscheid', 'Remscheid', 'RL', None, 51.18, 7.19),
    (('RESG Walsum II',), 'RESG Walsum B', 'RESG Walsum', 'Duisburg', 'RL', None, 51.53, 6.75),
    (('SK Germania Herringen II',), 'Germania Herringen B', 'Germania Herringen', 'Hamm', 'RL', None, 51.65, 7.75),
]
LEVEL = {'1BL': 0, '2BL': 1, 'RL': 2}
DIV = {'1BL': dict(base=10.0, lo=3.5, hi=17.0), '2BL': dict(base=6.5, lo=2.5, hi=10.5), 'RL': dict(base=5.5, lo=2.0, hi=9.5)}
FIRST = ['Lukas', 'Jonas', 'Leon', 'Finn', 'Niklas', 'Tim', 'Paul', 'Felix', 'Moritz', 'Jan', 'Tom', 'Luca', 'Max', 'Julian', 'Nils',
         'David', 'Philipp', 'Simon', 'Marvin', 'Kevin', 'Florian', 'Tobias', 'Fabian', 'Dennis', 'Marcel', 'Robin', 'Erik', 'Jannik']
LAST = ['Müller', 'Schmidt', 'Schneider', 'Fischer', 'Weber', 'Meyer', 'Wagner', 'Becker', 'Schulz', 'Hoffmann', 'Koch', 'Richter',
        'Klein', 'Wolf', 'Neumann', 'Schwarz', 'Braun', 'Hofmann', 'Zimmermann', 'Krüger', 'Hartmann', 'Lange', 'Werner', 'Krause']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def norm(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper()


def tok(s):
    return set(norm(s.replace('-', ' ').replace("'", ' ')).split())


ALIAS = {'Chumbinho': 'César Torres de Carvalho'}   # nome da base v9 → nome nas fichas


def close(a, b):
    """Mesmo jogador escrito de outra maneira: «Alex Ober» = «Alexander Leon Ober»."""
    if any(len(x) >= 4 and x in b for x in a) and any(x != y and min(len(x), len(y)) >= 3 and (x.startswith(y) or y.startswith(x)) for x in a for y in b):
        return True
    r = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()
    strong = [(x, y) for x in a for y in b if len(x) >= 3 and len(y) >= 3 and r(x, y) >= .8]
    return len(strong) >= 2 or (strong and (len(a) <= 2 or len(b) <= 2) and any(min(len(x), len(y)) >= 5 for x, y in strong))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    G = json.loads((DE / 'driv_jogos.json').read_text(encoding='utf-8'))['jogos']
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    dec = {c['id']: c for c in v9['clubes'] if c.get('pais') == 'Alemanha'}
    den = {c['nome']: c for c in dec.values()}
    v9p = collections.defaultdict(list)
    for p in v9['jogadores']:
        if p['clube'] in dec: v9p[dec[p['clube']]['nome']].append(p)
    alltok = [(tok(p['nome']), p) for p in v9['jogadores']]
    detok = [(tok(ALIAS.get(p['nome'], p['nome'])), p) for c in v9p for p in v9p[c]]
    site = {}
    for t in TEAMS:
        for s in t[0]: site[s] = t
    team = lambda s: site.get(s.strip())

    # classificação 2026/27 (pontos por jogo) — liga regular
    stand = collections.defaultdict(lambda: [0, 0])
    for g in G:
        if g['epoca'] != 30 or g['liga'] not in ('1BL', '2BL', 'RL West') or not g['jogado'] or ':' not in g['resultado']: continue
        import re
        a, b = map(int, re.findall(r'\d+', g['resultado'])[:2])
        ot = g['prol'] or g['pen'] or 'n.' in g['resultado']
        for s, gf, ga in ((g['casa'], a, b), (g['fora'], b, a)):
            t = team(s)
            if not t: continue
            st = stand[t[1]]; st[1] += 1
            st[0] += (2 if ot else 3) if gf > ga else (1 if ot or gf == ga else 0)

    # fichas: jogos por equipa, GR, números, capitães, golos, equipa técnica
    P = {}
    apps = collections.defaultdict(collections.Counter)
    old = collections.defaultdict(collections.Counter)
    sh = collections.defaultdict(lambda: dict(nums=collections.Counter(), gk=0, cap=0, goals=0))
    staff = collections.defaultdict(collections.Counter)
    for g in G:
        f = g.get('ficha')
        if not f: continue
        for side in ('casa', 'fora'):
            t = team(g[side])
            if not t: continue
            for p in f[side]['jogadores']:
                if not p['lic']: continue
                P.setdefault(p['lic'], dict(nome=(p['proprio'] + ' ' + p['apelido']).strip()))
                if g['epoca'] == 30:
                    apps[p['lic']][t[1]] += 1
                    s = sh[p['lic']]
                    if p['num'].isdigit() and 0 < int(p['num']) < 100: s['nums'][p['num']] += 1
                    s['gk'] += p['gr']; s['cap'] += p['cap']
                else:
                    old[p['lic']][t[1]] += 1
                    if p['gr']: sh[p['lic']]['gk'] += 1
                    if p['num'].isdigit() and 0 < int(p['num']) < 100: sh[p['lic']]['nums'][p['num']] += 0.01
            if g['epoca'] == 30:
                for i, st in enumerate(f[side]['staff'][:1]): staff[t[1]][(st[1] + ' ' + st[0]).strip()] += 1
            byname = {pl['nome']: pl['lic'] for pl in f[side]['jogadores']}
            for gl in f['golos']:
                if gl['casa'] == (side == 'casa') and gl['quem'] in byname and g['epoca'] == 30: sh[byname[gl['quem']]]['goals'] += 1

    # casa de cada jogador: 2026/27; quem só jogou em 2025/26 fica no clube de então se esse clube ainda tiver poucos
    home = {}
    for lic, c in apps.items():
        tot = sum(c.values())
        for t in sorted(c, key=lambda t: (LEVEL[site_t(t)[4]], -c[t])):
            if c[t] >= max(2, .35 * tot): home[lic] = t; break
        else: home[lic] = max(c, key=lambda t: (c[t], -LEVEL[site_t(t)[4]]))
    roster = collections.defaultdict(list)
    for lic, t in home.items(): roster[t].append(lic)
    for lic, c in old.items():
        if lic in home: continue
        t = max(c, key=lambda t: c[t])
        if len(roster[t]) < MIN_SQUAD + 2: roster[t].append(lic); home[lic] = t

    def nat_of(nome):
        tp = tok(nome)
        for tv, p in alltok:
            if len(tv) >= 2 and (tv <= tp or tp <= tv): return p.get('nacionalidade') or 'Alemanha'
        return 'Alemanha'

    out_clubs, out_players, first = [], [], []
    for names, name, parent, city, lg, pav, lat, lng in TEAMS:
        d = DIV[lg]
        pts, gp = stand.get(name, (0, 0))
        st = pts / (3 * gp) if gp else .45
        ids = roster.get(name, [])
        cur = lambda lic: apps[lic][name] + .3 * old[lic][name]
        def score(lic):
            part = cur(lic) / max([cur(x) for x in ids] + [1])
            return part if sh[lic]['gk'] else .55 * part + .45 * min(1, sh[lic]['goals'] / max(apps[lic][name], 1) / 1.2)
        order = sorted(ids, key=lambda x: -score(x))
        field = [x for x in ids if not sh[x]['gk']]
        fwd = set(sorted(field, key=lambda x: -(sh[x]['goals'] / max(apps[x][name], 1)))[:round(len(field) * .45)])
        v9list = v9p.get(name, []) if lg == '1BL' else []
        v9tok = [(p, tok(ALIAS.get(p['nome'], p['nome']))) for p in v9list]
        base = d['base'] - (1.0 if parent else 0)
        pbase = None
        ptok = [tok(ALIAS.get(p['nome'], p['nome'])) for p in v9p.get(parent, [])] if parent else []
        if parent:
            pc = sorted(p['ca'] for p in v9p.get(parent, []))
            pbase = sum(pc) / len(pc) - 1.0 if pc else None
        if v9list:
            cas = sorted(p['ca'] for p in v9list); base = sum(cas) / len(cas)
        kept, new = [], []
        for i, lic in enumerate(order):
            nm = P[lic]['nome']; tp = tok(nm); s = sh[lic]
            m = next((p for p, tv in v9tok if tv <= tp or tp <= tv), None)
            if not m and v9list:
                used = {k['v9'] for k in kept}
                m = next((p for p, tv in v9tok if p['id'] not in used and close(tv, tp)), None)
            if m: kept.append(dict(v9=m['id'], lic=lic, nome=m['nome'])); continue
            if parent and any(len(tv) >= 2 and (tv <= tp or tp <= tv) or close(tv, tp) for tv in ptok):
                continue   # jogador da base v9 (1.ª) que joga na equipa B: fica no plantel da base
            r = 1 - i / max(len(order) - 1, 1)
            lo, hi = (16, 24) if parent else (18, 33)
            age = lo + int(h(lic, 'age') * (hi - lo + 1))
            ap = -2.0 if age < 17 else -1.0 if age < 19 else -.5 if age < 21 else -.5 if age > 34 else 0
            ca = base + (st - .5) * 3 + (r - .5) * 5 + ap + (h(lic, 'ca') - .5) * .8
            if v9list: ca = min(ca, base + .5)
            if pbase: ca = min(ca, pbase + (r - .5) * 3)
            ca = round(max(d['lo'], min(d['hi'], ca)), 1)
            grow = 5 if age <= 16 else 4 if age <= 18 else 3 if age <= 20 else 2 if age <= 22 else 1 if age <= 24 else 0
            pa = round(min(18.5, ca + grow + (h(lic, 'pa') - .3) * 1.4) if grow else ca, 1)
            div_k = {'1BL': 1.6, '2BL': .7, 'RL': .35}[lg]
            num = s['nums'].most_common(1)[0][0] if s['nums'] else ''
            new.append(dict(lic=lic, clube=name, nome=nm, posicao='Guarda-redes' if s['gk'] else 'Avançado' if lic in fwd else 'Defesa/Médio',
                            nascimento=f"{TODAY.year - age - 1}-{1 + int(h(lic, 'm') * 12):02d}-{1 + int(h(lic, 'd') * 28):02d}",
                            idade=age, nacionalidade=nat_of(nm), ca=ca, pa=pa,
                            salario=int(round(div_k * ca * ca * (.6 if parent else 1) / 10) * 10),
                            valor=int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500), numero=num, capitao=s['cap'] > 0,
                            contrato_ate=f"{2027 + (h(lic, 'ct') > .45)}-06-30", jogos=apps[lic][name], golos=s['goals']))
        have = len(v9list) if v9list else 0
        if have + len(new) > MAX_SQUAD:
            new.sort(key=lambda x: (x['posicao'] != 'Guarda-redes', -x['jogos'], -x['ca']))
            gk = [x for x in new if x['posicao'] == 'Guarda-redes'][:3]
            rest = [x for x in new if x['posicao'] != 'Guarda-redes'][:MAX_SQUAD - have - len(gk)]
            new = gk + rest
        gks = sum(1 for x in new if x['posicao'] == 'Guarda-redes') + sum(1 for p in v9list if p['posicao'] == 'Guarda-redes')
        k = 0
        while have + len(new) < MIN_SQUAD or gks < 2:
            pos = 'Guarda-redes' if gks < 2 else ('Avançado' if k % 2 else 'Defesa/Médio')
            gks += pos == 'Guarda-redes'
            age = (16 if parent else 18) + int(h(name, k, 'ga') * (8 if parent else 14))
            ca = round(max(d['lo'], min(d['hi'], base + (st - .5) * 3 - 1.5 + (h(name, k, 'gc') - .5) * 1.5 - (1 if age < 18 else 0))), 1)
            grow = 4 if age <= 18 else 3 if age <= 20 else 2 if age <= 22 else 1 if age <= 24 else 0
            new.append(dict(lic=None, clube=name, nome=FIRST[int(h(name, k, 'f') * len(FIRST))] + ' ' + LAST[int(h(name, k, 'l') * len(LAST))],
                            posicao=pos, nascimento=f"{TODAY.year - age - 1}-{1 + int(h(name, k, 'm') * 12):02d}-{1 + int(h(name, k, 'd') * 28):02d}",
                            idade=age, nacionalidade='Alemanha', ca=ca, pa=round(min(18.5, ca + grow), 1),
                            salario=int(round({'1BL': 1.6, '2BL': .7, 'RL': .35}[lg] * ca * ca * (.6 if parent else 1) / 10) * 10),
                            valor=int(round(30 * ((ca + ca + grow) / 2) ** 2.4 / 500) * 500), numero='', capitao=False,
                            contrato_ate=f"{2027 + (h(name, k, 'ct') > .45)}-06-30", jogos=0, golos=0, gerado=True))
            k += 1
        out_players += new
        co = staff.get(name)
        info = dict(nome=name, divisao=lg, clube_mae=parent, cidade=city, pavilhao=pav, lat=lat, lng=lng, nomes_site=list(names),
                    treinador=co.most_common(1)[0][0] if co and not parent else '', pts=pts, jogos=gp, forca=round(st, 2),
                    plantel=len(ids), novos=len(new), gerados=sum(1 for x in new if x.get('gerado')), da_base=len(kept),
                    gr=sum(1 for x in ids if sh[x]['gk']))
        if name in den:
            info.update(v9=den[name]['id'], ficam=kept, sem_jogos=[p['nome'] for p, tv in v9tok if not any(k['v9'] == p['id'] for k in kept)])
            first.append(info)
        else:
            lot = {'2BL': 200 + round(st * 300, -1), 'RL': 100 + round(st * 200, -1)}[lg]
            budget = {'2BL': 18000 + st * 30000, 'RL': 8000 + st * 16000}[lg] * (.6 if parent else 1)
            rank = {'2BL': 1350 + st * 300, 'RL': 1150 + st * 300}[lg]
            info.update(pais='Alemanha', lotacao=int(lot), orcamento=int(round(budget, -3)), pontos_ranking=int(round(rank)))
            out_clubs.append(info)
    res = dict(fonte='DRIV spielplan.rollhockey.de, recolhido 05/12/2026', bl1=first, clubes=out_clubs, jogadores=out_players)
    (DE / 'alemanha.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    for c in first + out_clubs:
        print(f"  {c['divisao']:3} {c['nome']:24} plantel {c['plantel']:2} (base {c['da_base']:2}, novos {c['novos']:2}, gerados {c['gerados']}, GR {c['gr']}) "
              f"pts {c['pts']}/{c['jogos']} {c['treinador'] or '-'}" + (f" · sem jogos: {', '.join(c['sem_jogos'])}" if c.get('sem_jogos') else ''))
    print(len(first), 'clubes da 1.ª já no jogo,', len(out_clubs), 'clubes novos,', len(out_players), 'jogadores novos')

# emblemas dos sites dos clubes (as equipas B usam o da principal); sem emblema utilizável: Germania Herringen (site bloqueado),
# RHC Recklinghausen, ERSC Schwerte, SG Sächsische Löwen, SC Moskitos Wuppertal, SG Lichtstad/Calenberg
LOGOS = {
    'RSC Cronenberg': 'https://www.rsc-cronenberg.de/wp-content/uploads/2022/12/cropped-RSC_Logo-272x272.png',
    'RESG Walsum': 'https://www.resg-walsum.de/assets/images/logoneu-weiss.jpg',
    'Dusseldorf-Nord': 'https://tus-nord.de/wp-content/uploads/2017/09/cropped-Logo_TusNord_72-192x192.gif',
    'IGR Remscheid': 'http://www.igr-remscheid.de/assets/img/favicon.png',
    'RSC Darmstadt': 'https://www.rscdarmstadt.de/clubdesk/fileservlet?type=image&id=1000318&s=djEtM2cG3xG0IgSice3N-W3913wFf7fHAYcyTNePBs7yH24=&imageFormat=_512x512',
    'RSC Gera': 'https://image.jimcdn.com/app/cms/image/transf/dimension=1000x10000:format=png/path/sca823848c9635534/image/i5a1282b08effa452/version/1601226606/image.png',
    'ERG Iserlohn': 'https://erg-iserlohn.de/wp-content/themes/ergi/media/page/erg-iserlohn-ev-logo.png',
    'HSV Krefeld': 'https://www.huelser-sv.de/fileadmin/_resources/public/img/logo@2x.png',
}


def emblems():
    import io, urllib.request
    from PIL import Image
    em = ROOT / 'base' / 'emblemas'; ld = DE / 'logos'; ld.mkdir(exist_ok=True)
    made = 0
    for names, name, parent, *_ in TEAMS:
        src = LOGOS.get(parent or name)
        if not src: continue
        f = ld / ((parent or name).replace('/', '-') + '.img')
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
        dst = em / (name + '.png')
        if dst.exists(): continue
        im = Image.open(io.BytesIO(f.read_bytes())); im.load(); im = im.convert('RGBA')
        im = Image.frombytes('RGBA', im.size, im.tobytes())   # sem perfis de cor nem textos escondidos
        px = im.load()
        if im.getextrema()[3][0] == 255:                      # sem transparência: fundo branco à volta passa a transparente
            w, hh = im.size
            for y in range(hh):
                for x in range(w):
                    r, g, b, a = px[x, y]
                    if r > 245 and g > 245 and b > 245 and (x < 2 or y < 2 or x > w - 3 or y > hh - 3): px[x, y] = (r, g, b, 0)
        bb = im.getbbox()
        if bb: im = im.crop(bb)
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(dst, optimize=True); made += 1
    print(made, 'emblemas novos')


def site_t(name):
    return next(t for t in TEAMS if t[1] == name)


if __name__ == '__main__':
    main()
    emblems()
