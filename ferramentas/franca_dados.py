"""França (N1 Élite, N2 e N3): junta os dados reais da FFRS (Rolskanet) e estima o que o site não tem.

Lê   base/franca/rolskanet_jogos_2026-27.json   (todos os jogos de 2026/27: equipas, datas, pavilhões, logótipos)
     base/franca/rolskanet_fichas_2026-27.json  (fichas dos jogos acabados: jogadores, números, GR, capitães, treinadores, golos)
     base/hoquei_2026-27_v9.json                (os 12 clubes da N1 Élite que já estão no jogo e todos os jogadores da base)
Grava base/franca/franca.json e os emblemas em base/emblemas/<clube>.png (logótipos do Rolskanet; não substitui os que existem).

Regras:
- cada jogador fica na equipa do clube onde jogou mais (equipa de nível mais alto se tiver pelo menos 35% dos jogos ou 2 jogos);
- N1 Élite: os jogadores da base v9 ficam com os dados da base (nível, atributos); quem aparece nas fichas e não está
  na base entra com nível estimado; os da base que não aparecem em nenhuma ficha ficam (lista «sem jogos» só informativa);
- nacionalidade: a da base v9 se o jogador lá estiver (em qualquer clube); senão França (o Rolskanet não a mostra);
- idade: data de nascimento das fichas quando o jogador marcou golo; senão estimada (marcada como estimada);
- nível estimado (0-20) = base da divisão + força da equipa (pontos por jogo) + lugar no plantel + idade
  (N2 ≈ entre a 2.ª e a 3.ª Divisão portuguesas, N3 ≈ abaixo da 3.ª Divisão; equipas B/C mais abaixo);
- guarda-redes = jogou como GR (posição «GA») em alguma ficha; número = o que usou mais vezes.
"""
import json, pathlib, hashlib, re, sys, unicodedata, collections, urllib.request, difflib
from datetime import date, datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
FR = ROOT / 'base' / 'franca'
TODAY = date(2026, 9, 1)

# id da equipa no Rolskanet → (nome no jogo, equipa principal se for B/C, cidade, divisão, grupo)
TEAMS = {
 # N1 Élite (já no jogo)
 8421: ('CP Roubaix', None, 'Roubaix', 'N1', '-'), 8241: ('SA Mérignac', None, 'Mérignac', 'N1', '-'),
 8080: ('Dinan Quévert HC', None, 'Quévert', 'N1', '-'), 8055: ('Nantes ARH', None, 'Nantes', 'N1', '-'),
 8383: ('SCRA Saint-Omer', None, 'Saint-Omer', 'N1', '-'), 8315: ('SPRS Ploufragan', None, 'Ploufragan', 'N1', '-'),
 8059: ('La Vendéenne', None, 'La Roche-sur-Yon', 'N1', '-'), 8099: ('CS Noisy Le Grand', None, 'Noisy-le-Grand', 'N1', '-'),
 8056: ('US Coutras', None, 'Coutras', 'N1', '-'), 8467: ('Poiré Roller', None, 'Le Poiré-sur-Vie', 'N1', '-'),
 8067: ('PA Créhen', None, 'Créhen', 'N1', '-'), 8526: ('US Villejuif', None, 'Villejuif', 'N1', '-'),
 # N2
 8177: ('AL Saint-Sébastien', None, 'Saint-Sébastien-sur-Loire', 'N2', '-'), 8470: ('RH Gleizé', None, 'Gleizé', 'N2', '-'),
 8482: ('RHPB Plonéour', None, 'Plonéour-Lanvern', 'N2', '-'), 8484: ('RHC Lyon', None, 'Lyon', 'N2', '-'),
 8462: ('Quintin RC', None, 'Quintin', 'N2', '-'), 8499: ('HC Linas-Montlhéry', None, 'Linas', 'N2', '-'),
 8474: ('HR Aix-les-Bains', None, 'Aix-les-Bains', 'N2', '-'), 8472: ('ALC Bouguenais', None, 'Bouguenais', 'N2', '-'),
 8086: ('CO Pacé', None, 'Pacé', 'N2', '-'), 8389: ('RS Gujan-Mestras', None, 'Gujan-Mestras', 'N2', '-'),
 8523: ('RSC Wasquehal', None, 'Wasquehal', 'N2', '-'), 8505: ('SA Gazinet-Cestas', None, 'Cestas', 'N2', '-'),
 # N3 · Pays de la Loire
 8178: ('AL Saint-Sébastien B', 'AL Saint-Sébastien', 'Saint-Sébastien-sur-Loire', 'N3', 'PDL'),
 8522: ('LGRH La Garnache', None, 'La Garnache', 'N3', 'PDL'), 8492: ('ASTA Nantes', None, 'Nantes', 'N3', 'PDL'),
 8060: ('La Vendéenne B', 'La Vendéenne', 'La Roche-sur-Yon', 'N3', 'PDL'), 8401: ('La Vendéenne C', 'La Vendéenne', 'La Roche-sur-Yon', 'N3', 'PDL'),
 8660: ('CPR Mouilleron', None, 'Mouilleron-le-Captif', 'N3', 'PDL'),
 8396: ('Nantes ARH B', 'Nantes ARH', 'Nantes', 'N3', 'PDL'), 8479: ('Nantes ARH C', 'Nantes ARH', 'Nantes', 'N3', 'PDL'),
 8468: ('Poiré Roller B', 'Poiré Roller', 'Le Poiré-sur-Vie', 'N3', 'PDL'),
 84721: ('ALC Bouguenais B', 'ALC Bouguenais', 'Bouguenais', 'N3', 'PDL'),   # o site usa o mesmo número da equipa da N2
 # N3 · Bretagne
 8397: ('PA Créhen B', 'PA Créhen', 'Créhen', 'N3', 'BRE'), 8461: ('RAC Saint-Brieuc', None, 'Plérin', 'N3', 'BRE'),
 8521: ('PC Lesneven', None, 'Lesneven', 'N3', 'BRE'), 8316: ('SPRS Ploufragan B', 'SPRS Ploufragan', 'Ploufragan', 'N3', 'BRE'),
 8441: ('US Châteaugiron', None, 'Châteaugiron', 'N3', 'BRE'), 8391: ('Dinan Quévert HC B', 'Dinan Quévert HC', 'Quévert', 'N3', 'BRE'),
 8438: ('CO Pacé B', 'CO Pacé', 'Pacé', 'N3', 'BRE'),
 # N3 · Sud-Est (Auvergne-Rhône-Alpes)
 8497: ('HR Aix-les-Bains B', 'HR Aix-les-Bains', 'Aix-les-Bains', 'N3', 'SE'),
 8464: ('ROC Vaulx-en-Velin', None, 'Vaulx-en-Velin', 'N3', 'SE'), 8465: ('ROC Vaulx-en-Velin B', 'ROC Vaulx-en-Velin', 'Vaulx-en-Velin', 'N3', 'SE'),
 8471: ('RH Gleizé B', 'RH Gleizé', 'Gleizé', 'N3', 'SE'), 8111: ('HC Voiron', None, 'Voiron', 'N3', 'SE'),
 8485: ('RHC Lyon B', 'RHC Lyon', 'Lyon', 'N3', 'SE'), 8455: ('HC Chambéry', None, 'Chambéry', 'N3', 'SE'),
 # N3 · Nouvelle-Aquitaine
 8504: ('SA Gazinet-Cestas B', 'SA Gazinet-Cestas', 'Cestas', 'N3', 'NAO'),
 8473: ('SA Mérignac B', 'SA Mérignac', 'Mérignac', 'N3', 'NAO'), 9021: ('SA Mérignac C', 'SA Mérignac', 'Mérignac', 'N3', 'NAO'),
 8513: ('US Coutras B', 'US Coutras', 'Coutras', 'N3', 'NAO'),
 8514: ('Biarritz Olympique', None, 'Biarritz', 'N3', 'NAO'), 8515: ('Biarritz Olympique B', 'Biarritz Olympique', 'Biarritz', 'N3', 'NAO'),
 # N3 · Hauts-de-France (Groupe 1 do Rolskanet)
 8449: ('Tourcoing RH', None, 'Tourcoing', 'N3', 'HDF'), 8450: ('Tourcoing RH B', 'Tourcoing RH', 'Tourcoing', 'N3', 'HDF'),
 8384: ('SCRA Saint-Omer B', 'SCRA Saint-Omer', 'Saint-Omer', 'N3', 'HDF'), 8422: ('CP Roubaix B', 'CP Roubaix', 'Roubaix', 'N3', 'HDF'),
 8524: ('RSC Wasquehal B', 'RSC Wasquehal', 'Wasquehal', 'N3', 'HDF'),
 # N3 · Île-de-France (Groupes 2 e 3 do Rolskanet)
 8392: ('CS Noisy Le Grand B', 'CS Noisy Le Grand', 'Noisy-le-Grand', 'N3', 'HDF'), 8393: ('CS Noisy Le Grand C', 'CS Noisy Le Grand', 'Noisy-le-Grand', 'N3', 'HDF'),
 8516: ('SHC Fontenay', None, 'Fontenay-sous-Bois', 'N3', 'HDF'), 8054: ('US Avon', None, 'Avon', 'N3', 'HDF'),
 8527: ('US Villejuif B', 'US Villejuif', 'Villejuif', 'N3', 'HDF'), 8519: ('USRO Ris-Orangis', None, 'Ris-Orangis', 'N3', 'HDF'),
 8382: ('SC Briard', None, 'Brie-Comte-Robert', 'N3', 'HDF'), 8480: ('RC Sevran', None, 'Sevran', 'N3', 'HDF'),
 8501: ('HC Linas-Montlhéry B', 'HC Linas-Montlhéry', 'Linas', 'N3', 'HDF'),
}
TEAMS = {k: v for k, v in TEAMS.items() if v}
IDF_IDS = {8392, 8393, 8516, 8054, 8527, 8519, 8382, 8480, 8501}
MIN_SQUAD, MAX_SQUAD = 10, 18
FIRST = ['Lucas', 'Hugo', 'Louis', 'Nathan', 'Théo', 'Enzo', 'Mathis', 'Tom', 'Noah', 'Clément', 'Maxime', 'Antoine', 'Baptiste', 'Romain',
         'Quentin', 'Julien', 'Thomas', 'Alexandre', 'Valentin', 'Paul', 'Arthur', 'Raphaël', 'Gabriel', 'Jules', 'Adrien', 'Kylian']
LAST = ['Martin', 'Bernard', 'Dubois', 'Durand', 'Lefebvre', 'Moreau', 'Laurent', 'Simon', 'Michel', 'Leroy', 'Roux', 'David', 'Bertrand',
        'Morel', 'Fournier', 'Girard', 'Bonnet', 'Dupont', 'Lambert', 'Fontaine', 'Rousseau', 'Vincent', 'Muller', 'Lefèvre', 'Faure',
        'André', 'Mercier', 'Blanc', 'Guérin', 'Boyer', 'Garnier', 'Chevalier', 'Gautier', 'Perrin', 'Robin', 'Clément', 'Morin']
GROUPS = {'PDL': 'Pays de la Loire', 'BRE': 'Bretagne', 'SE': 'Sud-Est', 'NAO': 'Nouvelle-Aquitaine', 'HDF': 'HDF/Île-de-France'}
REGION = {}   # região dentro da poule interregional HDF/IDF (o 1.º de cada região vai ao torneio final)
# fase do Rolskanet → (divisão, grupo); as fases da N3 HDF/IDF juntam-se por região
PHASE = {'N1': ('N1', '-'), 'N2': ('N2', '-'), 'N3 PDL': ('N3', 'PDL'), 'N3 Bretagne': ('N3', 'BRE'), 'N3 Sud Est': ('N3', 'SE'),
         'N3 NAO': ('N3', 'NAO')}
LEVEL = {'N1': 0, 'N2': 1, 'N3': 2}
DIV = {'N1': dict(base=11.2, lo=4.0, hi=17.0), 'N2': dict(base=8.2, lo=3.0, hi=13.5), 'N3': dict(base=6.4, lo=2.0, hi=11.5)}
PART = {'DE', 'DEL', 'DI', 'DA', 'LA', 'LE', 'DU', 'DES', 'VAN', 'DOS', 'DAS', 'DO'}


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def norm(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper()


def tok(s):
    s = s.replace('´', "'").replace("'", ' ').replace('-', ' ')
    return set(norm(s).split())


def title(s):
    out = []
    for w in s.replace('´', "'").split():
        lw = w.lower()
        if w.upper() in PART and out: out.append(lw); continue
        out.append("'".join('-'.join(x[:1].upper() + x[1:] for x in y.split('-')) for y in lw.split("'")))
    return ' '.join(out)


def site_name(full):
    """«MURA CORREA Federico» → «Federico Mura Correa» (apelidos em maiúsculas primeiro no Rolskanet)."""
    w = full.split()
    sur = [x for x in w if x.isupper() and len(x) > 1 or x.upper() in PART and x.isupper()]
    first = [x for x in w if x not in sur]
    return title(' '.join(first + sur)) if first else title(full)


def close(a, b):
    """Mesmo jogador escrito de outra maneira (só dentro do mesmo clube): «Yvan Burgos» = «Iván Burgos», «Manuel Mir Reale» = «Manu Mir»."""
    r = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()
    strong = [(x, y) for x in a for y in b if len(x) >= 3 and len(y) >= 3 and r(x, y) >= .78]
    weak = [(x, y) for x in a for y in b if min(len(x), len(y)) >= 5 and .6 <= r(x, y) < .78]
    if len(strong) >= 2: return True
    if strong and any(min(len(x), len(y)) >= 5 for x, y in strong) and (len(a) <= 2 or len(b) <= 2): return True
    return bool(strong and weak)


def age_of(born):
    if not born: return None
    d, m, y = map(int, born.split('/'))
    return TODAY.year - y - (1 if (m, d) > (TODAY.month, TODAY.day) else 0)


def team_of_phase(m, side):
    return m[side]['id']


def main():
    M = json.loads((FR / 'rolskanet_jogos_2026-27.json').read_text(encoding='utf-8'))
    # a equipa da N3 do ALC Bouguenais aparece no site com o mesmo número da equipa da N2: separa-se pela fase
    for m in M:
        if m['fase'] == 'N3 PDL':
            for side in ('casa', 'fora'):
                if m[side]['id'] == 8472: m[side] = dict(m[side], id=84721)
    pdl = {str(m['id']) for m in M if m['fase'] == 'N3 PDL'}
    S = json.loads((FR / 'rolskanet_fichas_2026-27.json').read_text(encoding='utf-8'))
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    frc = {c['id']: c for c in v9['clubes'] if c.get('pais') == 'França'}
    frn = {c['nome']: c for c in frc.values()}
    v9p = collections.defaultdict(list)
    for p in v9['jogadores']:
        if p['clube'] in frc: v9p[frc[p['clube']]['nome']].append(p)
    alltok = collections.defaultdict(list)           # todos os jogadores da base (nacionalidade de quem veio de outro país)
    for p in v9['jogadores']: alltok[frozenset(tok(p['nome']))].append(p)

    # classificação de cada equipa (jogos acabados da liga) e datas das jornadas
    stand = collections.defaultdict(lambda: [0, 0, 0, 0])
    rounds = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    venues = collections.defaultdict(collections.Counter)
    for m in M:
        f = m['fase']
        key = PHASE.get(f)
        if f == 'N3 HDF IDF': key = ('N3', 'HDF')
        if key and m['data']:
            d = datetime.strptime(m['data'][:10], '%d/%m/%Y').date()
            rounds[key][int(m['jornada'])][d] += 1
        if m['casa']['id'] in TEAMS and m['pavilhao']:
            venues[m['casa']['id']][(m['pavilhao'], m['lat'], m['lng'])] += 1
        if key and m['estado'] == 'T' and None not in m['golos']:
            a, b = m['golos']
            for t, gf, ga in ((m['casa']['id'], a, b), (m['fora']['id'], b, a)):
                s = stand[t]; s[0] += 3 if gf > ga else 1 if gf == ga else 0; s[1] += 1; s[2] += gf; s[3] += ga

    # fichas: jogos, golos, GR, capitão, números por jogador e por equipa
    P = {}
    apps = collections.defaultdict(collections.Counter)
    goals = collections.Counter()
    sheet = collections.defaultdict(lambda: dict(nums=collections.Counter(), gk=0, cap=0))
    coach = collections.defaultdict(collections.Counter)
    births = {}
    gsheets = collections.Counter()
    for mid, f in S.items():
        if mid in pdl:
            for j in f['jogadores'] + f['staff']:
                if j['eq'] == 8472: j['eq'] = 84721
        for k, v in f['nasc'].items(): births[int(k)] = v
        teams_here = set()
        for j in f['jogadores']:
            if j['eq'] not in TEAMS or not j['id']: continue
            teams_here.add(j['eq'])
            P.setdefault(j['id'], dict(full=j['nome']))
            apps[j['id']][j['eq']] += 1
            s = sheet[j['id']]
            if j['num']: s['nums'][str(j['num'])] += 1
            s['gk'] += j['pos'] == 'GA'; s['cap'] += 'Capitaine' in j['attr']
        for t in teams_here: gsheets[t] += 1
        for g in f['golos']:
            if g['quem']: goals[(g['quem'], next((t for t in apps.get(g['quem'], {}) if t in teams_here), None))] += 1
        for st in f['staff']:
            if st['eq'] in TEAMS and 'Entraineur' in st['func']: coach[st['eq']][st['nome']] += 1

    # equipa de cada jogador: a de nível mais alto com pelo menos 35% dos jogos (ou 2); os da base v9 ficam no clube da base
    v9tok_all = {tid: [tok(p['nome']) for p in v9p.get(TEAMS[tid][0], [])] for tid in TEAMS}
    home = {}
    for pid, c in apps.items():
        total = sum(c.values()); tp = tok(P[pid]['full'])
        for t in sorted(c, key=lambda t: (LEVEL[TEAMS[t][3]], -c[t])):
            if any(tv <= tp or tp <= tv for tv in v9tok_all.get(t, [])) or c[t] >= max(2, .35 * total):
                home[pid] = t; break
        else:
            home[pid] = max(c, key=lambda t: (c[t], -LEVEL[TEAMS[t][3]]))
    roster = collections.defaultdict(list)
    for pid, t in home.items(): roster[t].append(pid)

    def nat_of(full):
        tp = tok(full)
        for k, ps in alltok.items():
            if len(k) >= 2 and (k <= tp or tp <= k): return ps[0].get('nacionalidade') or 'França'
        return 'França'

    out_clubs, out_players, n1 = [], [], []
    for tid, (name, parent, city, lg, grp) in sorted(TEAMS.items(), key=lambda x: (LEVEL[x[1][3]], x[1][4], x[1][0])):
        d = DIV[lg]
        pts, gp, gf, ga = stand.get(tid, (0, 0, 0, 0))
        st = pts / (3 * gp) if gp else .45
        ids = roster.get(tid, [])
        tg = lambda pid: goals[(pid, tid)]
        def score(pid):
            part = apps[pid][tid] / max([apps[x][tid] for x in ids] + [1])
            return part if sheet[pid]['gk'] else .55 * part + .45 * min(1, tg(pid) / max(apps[pid][tid], 1) / 1.5)
        order = sorted(ids, key=lambda x: -score(x))
        field = [x for x in ids if not sheet[x]['gk']]
        fwd = set(sorted(field, key=lambda x: -(tg(x) / max(apps[x][tid], 1)))[:round(len(field) * .45)])
        v9list = v9p.get(name, []) if lg == 'N1' else []
        v9tok = [(p, tok(p['nome'])) for p in v9list]
        kept, new = [], []
        base = d['base'] - (1.2 if parent and ' C' not in name[-2:] else 0) - (2.0 if name.endswith(' C') else 0)
        if v9list:
            cas = sorted(p['ca'] for p in v9list); base = sum(cas) / len(cas)
        for i, pid in enumerate(order):
            pp = P[pid]; tp = tok(pp['full']); sh = sheet[pid]
            num = sh['nums'].most_common(1)[0][0] if sh['nums'] else ''
            m = next((p for p, tv in v9tok if tv <= tp or tp <= tv), None)
            if not m and v9list:
                used = {k['v9'] for k in kept}
                m = next((p for p, tv in v9tok if p['id'] not in used and close(tv, tp)), None)
            if m:
                kept.append(dict(v9=m['id'], rk=pid, nome=m['nome'], numero_site=num, jogos=apps[pid][tid], golos=tg(pid))); continue
            r = 1 - i / max(len(order) - 1, 1)
            b = births.get(pid, '')
            age = age_of(b)
            est = age is None or not 14 <= age <= 60
            if est:
                b = ''
                lo, hi = (16, 24) if parent else (18, 33)
                age = lo + int(h(pid, 'age') * (hi - lo + 1))
            ap = -2.5 if age < 16 else -1.5 if age < 18 else -.7 if age < 20 else -1.5 if age > 40 else -.5 if age > 34 else 0
            ca = base + (st - .5) * 4 + (r - .5) * 5 + ap + (h(pid, 'ca') - .5) * .8
            if v9list: ca = min(ca, base + 1)
            ca = round(max(d['lo'], min(d['hi'], ca)), 1)
            grow = 5 if age <= 16 else 4.5 if age <= 17 else 3.5 if age <= 19 else 2.5 if age <= 21 else 1.5 if age <= 23 else .5 if age <= 26 else 0
            pa = round(min(19, ca + grow + (h(pid, 'pa') - .3) * 1.4) if grow else ca, 1)
            div_k = {'N1': 4.5, 'N2': 1.4, 'N3': .4}[lg]
            sal = int(round(div_k * ca * ca * (.6 if parent else 1) / 10) * 10)
            val = int(round(35 * ((ca + pa) / 2) ** 2.4 / 500) * 500)
            born = f"{b[-4:]}-{b[3:5]}-{b[:2]}" if b else f"{TODAY.year - age - 1}-{1 + int(h(pid, 'm') * 12):02d}-{1 + int(h(pid, 'd') * 28):02d}"
            new.append(dict(rk=pid, clube=name, nome=site_name(pp['full']), posicao='Guarda-redes' if sh['gk'] else 'Avançado' if pid in fwd else 'Defesa/Médio',
                            nascimento=born, nascimento_estimado=est, idade=age, nacionalidade=nat_of(pp['full']),
                            ca=ca, pa=pa, salario=sal, valor=val, numero=num, capitao=sh['cap'] > 0,
                            contrato_ate=f"{2027 + (h(pid, 'ct') > .45)}-06-30", jogos=apps[pid][tid], golos=tg(pid)))
        have = len(v9list) if v9list else len(kept)
        if have + len(new) > MAX_SQUAD:
            new.sort(key=lambda x: (x['posicao'] != 'Guarda-redes' or sum(y['posicao'] == 'Guarda-redes' for y in new) > 2, -x['jogos'], -x['ca']))
            new = new[:MAX_SQUAD - have]
        gks = sum(1 for x in new if x['posicao'] == 'Guarda-redes') + sum(1 for p in v9list if p['posicao'] == 'Guarda-redes')
        k = 0
        while have + len(new) < MIN_SQUAD or gks < 2:
            pos = 'Guarda-redes' if gks < 2 else ('Avançado' if k % 2 else 'Defesa/Médio')
            gks += pos == 'Guarda-redes'
            age = (16 if parent else 18) + int(h(tid, k, 'ga') * (8 if parent else 14))
            ca = round(max(d['lo'], min(d['hi'], base + (st - .5) * 3 - 1.5 + (h(tid, k, 'gc') - .5) * 1.5 - (1 if age < 18 else 0))), 1)
            grow = 4.5 if age <= 17 else 3.5 if age <= 19 else 2.5 if age <= 21 else 1.5 if age <= 23 else .5 if age <= 26 else 0
            pa = round(min(19, ca + grow), 1)
            nome = FIRST[int(h(tid, k, 'f') * len(FIRST))] + ' ' + LAST[int(h(tid, k, 'l') * len(LAST))]
            new.append(dict(rk=None, clube=name, nome=nome, posicao=pos, nascimento=f"{TODAY.year - age - 1}-{1 + int(h(tid, k, 'm') * 12):02d}-{1 + int(h(tid, k, 'd') * 28):02d}",
                            nascimento_estimado=True, idade=age, nacionalidade='França', ca=ca, pa=pa,
                            salario=int(round({'N1': 4.5, 'N2': 1.4, 'N3': .4}[lg] * ca * ca * (.6 if parent else 1) / 10) * 10),
                            valor=int(round(35 * ((ca + pa) / 2) ** 2.4 / 500) * 500), numero='', capitao=False,
                            contrato_ate=f"{2027 + (h(tid, k, 'ct') > .45)}-06-30", jogos=0, golos=0, gerado=True))
            k += 1
        out_players += new
        ven = venues.get(tid)
        vv = ven.most_common(1)[0][0] if ven else None
        pav = vv[0].split(' - ', 2)[-1] if vv and re.match(r'^\d{5} - ', vv[0]) else (vv[0] if vv else '')
        pav = re.sub(r'\s*\(.*?\)|,.*$', '', pav).strip()
        if norm(pav).startswith(norm(city.split('-')[0]) + ' - ') or norm(pav).startswith(norm(city) + ' - '): pav = pav.split(' - ', 1)[1]
        pav = title(pav)
        ch = coach.get(tid)
        info = dict(rk=tid, nome=name, divisao=lg, grupo=grp, clube_mae=parent, cidade=city, pavilhao=pav,
                    lat=float(vv[1]) if vv and vv[1] else None, lng=float(vv[2]) if vv and vv[2] else None,
                    treinador=site_name(ch.most_common(1)[0][0]) if ch else '', logo=None, pts=pts, jogos=gp, forca=round(st, 2),
                    fichas=gsheets[tid], plantel=len(ids), novos=len(new), gerados=sum(1 for x in new if x.get('gerado')), da_base=len(kept),
                    gr=sum(1 for x in ids if sheet[x]['gk']), regiao=('IDF' if tid in IDF_IDS else 'HDF') if grp == 'HDF' else grp)
        for m in M:
            for side in ('casa', 'fora'):
                if m[side]['id'] == tid and m[side]['logo']: info['logo'] = m[side]['logo']
        if name in frn:
            gone = [p['nome'] for p, tv in v9tok if not any(k['v9'] == p['id'] for k in kept)]
            info.update(v9=frn[name]['id'], ficam=kept, sem_jogos=gone)
            n1.append(info)
        else:
            lot = {'N2': 250 + round(st * 400, -1), 'N3': 100 + round(st * 250, -1)}[lg]
            budget = {'N2': 25000 + st * 50000, 'N3': 6000 + st * 15000}[lg] * (.6 if parent else 1)
            rank = {'N2': 1450 + st * 400, 'N3': 1050 + st * 400}[lg]
            info.update(pais='França', lotacao=int(lot), orcamento=int(round(budget, -3)), pontos_ranking=int(round(rank)))
            out_clubs.append(info)

    # datas das jornadas: o dia com mais jogos de cada jornada (sempre a subir); HDF/IDF juntam-se por região
    dates = {}
    for key, rr in rounds.items():
        if key[1] == 'HDF': continue
        used = set()
        for j in sorted(rr):
            for d in sorted(rr[j], key=lambda x: (-rr[j][x], x.weekday() != 5, x)):
                if d not in used: used.add(d); break
            else:
                d = max(used) + timedelta(days=7)
                while d in used: d += timedelta(days=7)
                used.add(d)
        dates['N3 · ' + GROUPS[key[1]] if key[0] == 'N3' else key[0]] = [d.isoformat() for d in sorted(used)]
    # HDF/IDF: as 3 sub-poules do Rolskanet passam a uma poule de 14 (26 jornadas); sábados de 03/10 a 22/05 sem o Natal,
    # sem os dias da Supercoupe (21/11) e da Coupe de France (28/11) e sem 13/03, 24/04 e 01/05
    sat, d = [], date(2026, 10, 3)
    while d <= date(2027, 5, 22):
        if not date(2026, 12, 19) <= d <= date(2027, 1, 2) and d not in (date(2026, 11, 21), date(2026, 11, 28), date(2027, 3, 13), date(2027, 4, 24), date(2027, 5, 1)):
            sat.append(d.isoformat())
        d += timedelta(days=7)
    dates['N3 · ' + GROUPS['HDF']] = sat
    res = dict(fonte='FFRS rolskanet.fr, recolhido 05/12/2026', n1=n1, clubes=out_clubs, jogadores=out_players, datas=dates)
    (FR / 'franca.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')

    # emblemas (logótipo da equipa principal de cada clube)
    from PIL import Image
    import io
    em = ROOT / 'base' / 'emblemas'; lg_dir = FR / 'logos'; lg_dir.mkdir(exist_ok=True)
    made = 0
    for c in n1 + out_clubs:
        src = c['logo']
        if c['clube_mae']:
            par = next((x for x in n1 + out_clubs if x['nome'] == c['clube_mae']), None)
            src = par['logo'] if par and par['logo'] else src
        if not src: continue
        f = lg_dir / (str(c['rk']) + pathlib.Path(src).suffix.lower())
        if not f.exists():
            req = urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})
            f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        dst = em / f"{c['nome']}.png"
        if dst.exists(): continue
        im = Image.open(io.BytesIO(f.read_bytes())); im.load(); im = im.convert('RGBA')
        im = Image.frombytes('RGBA', im.size, im.tobytes())   # sem perfis de cor nem textos escondidos
        bb = im.getbbox()
        if bb: im = im.crop(bb)
        im.thumbnail((400, 400), Image.LANCZOS)
        im.save(dst, optimize=True); made += 1
    print(len(n1), 'clubes N1 já no jogo,', len(out_clubs), 'clubes novos,', len(out_players), 'jogadores novos,', made, 'emblemas novos')
    for c in n1 + out_clubs:
        print(f"  {c['divisao']} {c['grupo']:3} {c['nome']:24} fichas {c['fichas']:2} plantel {c['plantel']:2} (base {c['da_base']:2}, novos {c['novos']:2}, GR {c['gr']}) "
              f"gerados {c['gerados']:2} {c['treinador'] or 'sem treinador'} · {c['pavilhao'] or '—'}" + (f" · sem jogos: {', '.join(c['sem_jogos'])}" if c.get('sem_jogos') else ''))
    for k, v in dates.items(): print(k, len(v), v[0], '…', v[-1])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
