"""Inglaterra (V5.66): ligas regionais como 2.ª divisão e plantéis acertados com a federação.

Entrada: base/inglaterra/erh_dados.json (feito por `ferramentas/inglaterra_baixar.py`, England Roller Hockey 2025/26 e 2026/27)
         + base/hoquei_2026-27_v9.json (plantéis da Premier League que o jogo já tem).
Saída:   base/inglaterra/inglaterra.json → `ferramentas/build_db.py` (bloco V5.66).

- Premier League: ficam os jogadores da base v9; entram os que jogaram a Premier League 2026/27 e faltam no jogo.
  Posições acertadas pelas fichas dos jogos (quem joga como guarda-redes); a base v9 tinha 8 GR no ECU e 6 no Herne Bay United.
- Ligas regionais (2.ª divisão do jogo): Northern Counties, Eastern Counties e South Eastern Counties, com os 8 clubes que o jogo
  não tinha e as equipas B dos clubes da Premier League. Jogadores reais das fichas dos jogos; quem aparece só com iniciais
  (o site esconde o nome) recebe um nome inventado; equipas com menos de 2 guarda-redes recebem um guarda-redes jovem inventado.
- Só jogadores masculinos (o jogo não tem hóquei feminino).
- Idade pelo escalão de inscrição (VET, SNR, U19, U17, U15); nível pela força da equipa e pelos jogos/golos do jogador.
- Seleção da Grã-Bretanha (World Skate, `base/inglaterra/worldskate_gb.txt`): Martin Walker no ECU, data do Alex Mount e nível do
  Benjamin Oldroyd.
"""
import json, pathlib, hashlib, sys, re
from collections import defaultdict, Counter
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
EN = ROOT / 'base' / 'inglaterra'
TODAY = date(2026, 9, 1)

# nome na federação → (nome no jogo, família = clube principal no jogo)
PL = {'ECU': 'Ely & Chesterton', "King's Lynn RHC": 'King´s Lynn RHC', 'Herne Bay United RH&SC': 'Herne Bay United',
      'Farnham RHC': 'Farnham RHC', 'Herne Bay RHC': 'Herne Bay RHC', 'Letchworth RHC': 'Letchworth RHC',
      'Manchester RHC': 'Manchester RHC', 'Middlesbrough RHC': 'Middlesbrough RHC', 'RHC Invicta': 'RHC Invicta', 'Soham RHC': 'Soham RHC'}
# equipas secundárias da federação → família
SECOND = {'ECU B': 'Ely & Chesterton', 'ECU G': 'Ely & Chesterton', "King's Lynn B": 'King´s Lynn RHC', "King's Lynn R": 'King´s Lynn RHC',
          'Letchworth B': 'Letchworth RHC', 'Letchworth W': 'Letchworth RHC', 'Soham LB': 'Soham RHC', 'Soham DB': 'Soham RHC',
          'Farnham RHC 2': 'Farnham RHC', 'Herne Bay RHC 2': 'Herne Bay RHC', 'RHC Invicta 2': 'RHC Invicta'}
# clubes novos: nome no jogo (= federação), região, cidade, lat, lng
NEW = {'Grimsby RHC': ('N', 'Grimsby', 53.57, -0.08), 'Plymouth RHC': ('N', 'Plymouth', 50.37, -4.14),
       'Sheffield Wildcats RHC': ('N', 'Sheffield', 53.38, -1.47), 'Skaters RHC': ('E', 'Walpole Highway', 52.70, 0.21),
       'Norwich City RHC': ('E', 'Norwich', 52.63, 1.30), 'Cambridge & Cottenham RHC': ('E', 'Cottenham', 52.29, 0.13),
       'Colchester RHC': ('E', 'Colchester', 51.89, 0.90), 'Maidstone RHC': ('SE', 'Maidstone', 51.27, 0.52)}
# equipas B (decisão do utilizador: ligas regionais = 2.ª divisão) e a sua região
BTEAMS = {'Manchester RHC': 'N', 'Middlesbrough RHC': 'N', 'King´s Lynn RHC': 'E', 'Letchworth RHC': 'E', 'Soham RHC': 'E',
          'Ely & Chesterton': 'E', 'RHC Invicta': 'SE', 'Herne Bay United': 'SE', 'Herne Bay RHC': 'SE', 'Farnham RHC': 'SE'}
REGIONAL = {'NC-Elites', 'NCC-Elites', 'EC-Sen', 'EC-Sen1', 'EC-Sen2', 'EC-Sen 2', 'EC-Sen3', 'SECRHA Snr', 'SECRHA', 'SEC-SEN1', 'SEC-SEN2', 'SECRHA Cup Sen'}
AGE = {'VET': (36, 12), 'SNR': (19, 15), 'U19': (17, 2), 'U17': (16, 1), 'U15': (15, 1), 'U13': (15, 1)}
FIRST = ['Oliver', 'Harry', 'George', 'Jack', 'Charlie', 'Thomas', 'James', 'William', 'Joshua', 'Alfie', 'Henry', 'Freddie', 'Archie',
         'Leo', 'Oscar', 'Max', 'Toby', 'Samuel', 'Daniel', 'Ethan', 'Lewis', 'Callum', 'Ryan', 'Luke', 'Adam', 'Ben', 'Sam', 'Reece']
LAST = ['Smith', 'Jones', 'Taylor', 'Brown', 'Wilson', 'Evans', 'Johnson', 'Walker', 'Wright', 'Robinson', 'Thompson', 'White',
        'Hughes', 'Edwards', 'Green', 'Hall', 'Wood', 'Harris', 'Clarke', 'Jackson', 'Turner', 'Hill', 'Moore', 'Cooper', 'Ward',
        'Morris', 'King', 'Baker', 'Harrison', 'Morgan', 'Patel', 'Young', 'Allen', 'Mitchell', 'Bell', 'Kelly', 'Parker']


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def fam_of(club):
    if club in PL: return PL[club]
    if club in SECOND: return SECOND[club]
    if club in NEW: return club
    return None


def initials(n):
    return bool(re.fullmatch(r'([A-Z]\.\s?)+', (n or '').strip()))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    erh = json.loads((EN / 'erh_dados.json').read_text(encoding='utf-8'))
    en_ids = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'Inglaterra'}
    game_names = {j['nome'].lower() for j in v9['jogadores']}
    v9_by_club = defaultdict(list)
    for j in v9['jogadores']:
        if j['clube'] in en_ids: v9_by_club[en_ids[j['clube']]].append(j)

    # --- recolha por jogador (id da federação) ---
    P = {}
    def rec(pid, name):
        return P.setdefault(pid, dict(id=pid, nome=name, gk=0, rink=0, grades=Counter(), male=None, opt=False, nums=Counter(),
                                       teams=Counter(), pl26=0, pl25=0, reg26=0, reg25=0, goals=0, games=0))
    comp_of, canon = {}, {}
    for pr in erh['provas']:
        cur = pr['curto']
        for j in pr['jogos']:
            if len(j) < 7: continue
            for team, name, num, role, grade, gender, opt, pid in j[6]:
                if not pid: continue
                # a federação dá um id novo por inscrição/época: o mesmo jogador junta-se pelo nome (iniciais: nome + clube)
                ck = name.lower() if name and not initials(name) else (name or '') + '|' + (fam_of(team) or team or '')
                pid = canon.setdefault(ck, pid)
                p = rec(pid, name)
                if role == 'Goalkeeper': p['gk'] += 1
                else: p['rink'] += 1
                if grade: p['grades'][grade] += 1
                p['male'] = gender == 'Male' if gender else p['male']
                p['opt'] = p['opt'] or opt or initials(name)
                if num: p['nums'][num] += 1
    # as estatísticas usam um id por prova: liga-se ao jogador das fichas pelo nome (iniciais: nome + clube)
    by_nm = {}
    for p in P.values():
        if p['nome'] and not initials(p['nome']): by_nm.setdefault(p['nome'].lower(), p)
    for x in erh['jogadores']:
        p = P.get(x['id'])
        if p is None and x['nome'] and not initials(x['nome']): p = by_nm.get(x['nome'].lower())
        if p is None:
            key = 'n:' + (x['nome'] or x['id']) + ('|' + (fam_of(x['clube']) or x['clube']) if initials(x['nome']) else '')
            p = P.get(key) or rec(key, x['nome'])
            if x['nome'] and not initials(x['nome']): by_nm[x['nome'].lower()] = p
        if not p['nome'] or initials(p['nome']): p['nome'] = x['nome'] or p['nome']
        fam = fam_of(x['clube'])
        if fam is None: continue
        w = (3 if x['epoca'] == '2026-27' else 1) * (x['jogos'] or 0)
        p['teams'][fam] += w
        main = x['clube'] in PL
        if x['prova'] == 'PL':
            p['pl26' if x['epoca'] == '2026-27' else 'pl25'] += x['jogos'] or 0
        elif x['prova'] in REGIONAL or x['prova'] in ('NCS',):
            if x['prova'] != 'NCS':
                p['reg26' if x['epoca'] == '2026-27' else 'reg25'] += x['jogos'] or 0
        p['goals'] += x['golos'] or 0
        p['games'] += x['jogos'] or 0
        if x['prova'] in REGIONAL and (x['clube'] in SECOND or (x['clube'] in PL and fam in BTEAMS)):
            p.setdefault('btag', Counter())[fam] += x['jogos'] or 0

    # --- força das equipas nas ligas regionais 2026/27 (pontos por jogo) ---
    pts = defaultdict(lambda: [0, 0])
    for pr in erh['provas']:
        if pr['epoca'] != '2026-27' or pr['curto'] not in REGIONAL: continue
        for j in pr['jogos']:
            a, b, ga, gb = j[0], j[1], j[2], j[3]
            if ga is None or gb is None or (ga == 0 and gb == 0 and len(j) < 7): continue
            for t, f, c in ((a, ga, gb), (b, gb, ga)):
                pts[t][0] += 3 if f > c else 1 if f == c else 0; pts[t][1] += 1
    ppg = {t: v[0] / v[1] for t, v in pts.items() if v[1]}

    pl_ca = [j['ca'] for js in v9_by_club.values() for j in js]
    pl_mean = sum(pl_ca) / len(pl_ca)
    used = set(game_names)
    out_players, fixes, clubs = [], [], []

    def age_of(p):
        g = p['grades'].most_common(1)[0][0] if p['grades'] else 'SNR'
        lo, span = AGE.get(g, AGE['SNR'])
        return lo + int(h(p['id'], 'age') * span)

    def mk(nome, club, pos, age, ca, real, num=None, sel=False):
        grow = 5 if age <= 16 else 4 if age <= 18 else 3 if age <= 20 else 2 if age <= 22 else 1 if age <= 24 else 0
        ca = round(max(1.5, min(12.5, ca)), 1)
        pa = round(min(16.0, ca + grow + (h(nome, club, 'pa') - .3) * 1.2) if grow else ca, 1)
        y = TODAY.year - age - 1
        return dict(clube=club, nome=nome, posicao=pos, idade=age, nacionalidade='Inglaterra', ca=ca, pa=pa,
                    nascimento=f"{y}-{1 + int(h(nome, 'm') * 12):02d}-{1 + int(h(nome, 'd') * 28):02d}",
                    salario=int(round(.5 * ca * ca / 10) * 10), valor=int(round(30 * ((ca + pa) / 2) ** 2.4 / 500) * 500),
                    numero=num or '', contrato_ate=f"{2027 + (h(nome, club, 'ct') > .5)}-06-30", gerado=not real, real=real)

    def invent(club, k):
        for t in range(80):
            nm = FIRST[int(h(club, k, t, 'f') * len(FIRST))] + ' ' + LAST[int(h(club, k, t, 'l') * len(LAST))]
            if nm.lower() not in used: used.add(nm.lower()); return nm
        raise SystemExit('sem nome para ' + club)

    def pos_of(p, gks_needed):
        if p['gk'] > p['rink']: return 'Guarda-redes'
        return 'Avançado' if p['goals'] / max(1, p['games']) >= .6 or h(p['id'], 'pos') > .6 else 'Defesa/Médio'

    # --- 1. Premier League: posições pelas fichas e jogadores em falta ---
    byname = defaultdict(list)
    for p in P.values():
        if p['nome']: byname[p['nome'].lower()].append(p)
    taken = set()
    for club, js in v9_by_club.items():
        for j in js:
            ps = [p for p in byname.get(j['nome'].lower(), []) if p['teams'].get(club)]
            for p in ps: taken.add(p['id'])
            if not ps: continue
            p = max(ps, key=lambda p: p['teams'][club])
            want = 'Guarda-redes' if p['gk'] > p['rink'] else None
            if want is None and j['posicao'] == 'Guarda-redes' and p['rink'] >= 2: want = 'Defesa/Médio'
            if want and want != j['posicao']: fixes.append(dict(clube=club, nome=j['nome'], posicao=want))
    for club, js in v9_by_club.items():
        cas = sorted(j['ca'] for j in js); med = cas[len(cas) // 2]
        add = [p for p in P.values() if p['id'] not in taken and p['male'] and p['pl26'] > 0 and p['teams'] and
               max(p['teams'], key=p['teams'].get) == club]
        add.sort(key=lambda p: -p['pl26'])
        room = max(0, 16 - len(js))
        for p in add[:room]:
            taken.add(p['id'])
            nome = invent(club, p['id']) if p['opt'] else p['nome']
            if not p['opt']:
                if nome.lower() in used: continue
                used.add(nome.lower())
            gpg = p['goals'] / max(1, p['games'])
            ca = med - 1.2 + min(2.5, gpg * 1.6) + (p['pl26'] / 10) - 0.6 + (h(p['id'], 'ca') - .5)
            ca = max(cas[0], min(cas[-1] + .3, ca))
            out_players.append(mk(nome, club, pos_of(p, 0), age_of(p), ca, not p['opt'],
                                  p['nums'].most_common(1)[0][0] if p['nums'] else None))

    # --- 2. clubes novos e equipas B ---
    team_plan = [(n, None, r) for n, (r, *_rest) in NEW.items()] + [(fam + ' B', fam, r) for fam, r in BTEAMS.items()]
    lat_of = {n: (c, la, lo) for n, (r, c, la, lo) in NEW.items()}
    for name, parent, region in team_plan:
        fed_names = [name] if parent is None else [k for k, v in SECOND.items() if v == parent] + [k for k, v in PL.items() if v == parent]
        cand = []
        for p in P.values():
            if p['id'] in taken or p['male'] is False: continue
            if parent is None:
                if not p['teams'] or max(p['teams'], key=p['teams'].get) != name: continue
            else:
                if not p.get('btag') or max(p['btag'], key=p['btag'].get) != parent: continue
                if p['pl26'] > 0: continue
                if p['teams'] and max(p['teams'], key=p['teams'].get) != parent: continue
            if p['reg26'] + p['reg25'] + p['pl25'] <= 0 and p['games'] <= 0: continue
            cand.append(p)
        cand.sort(key=lambda p: (-(p['reg26'] * 3 + p['reg25'] + p['pl25']), p['nome'] or ''))
        cand = cand[:14]
        fedteam = name if parent is None else parent
        strength = ppg.get(name if parent is None else {v: k for k, v in PL.items()}[parent], 1.4)
        if parent is not None:
            sec = [ppg[k] for k, v in SECOND.items() if v == parent and k in ppg]
            if sec: strength = sum(sec) / len(sec)
        base = pl_mean - 2.6 + (strength / 3 - .45) * 2.2 - (.6 if parent else 0)
        if parent:
            pc = sorted(j['ca'] for j in v9_by_club[parent]); base = min(base, pc[len(pc) // 2] - 1.5)
        roster = []
        for i, p in enumerate(cand):
            taken.add(p['id'])
            nome = invent(name, p['id']) if p['opt'] or not p['nome'] or p['nome'].lower() in used else p['nome']
            if not p['opt'] and p['nome'] and nome == p['nome']: used.add(nome.lower())
            gpg = p['goals'] / max(1, p['games'])
            reg = 1 - i / max(1, len(cand) - 1)
            ca = base + (reg - .5) * 2.2 + min(1.8, gpg * .9) + (h(p['id'], 'ca') - .5) * .8
            age = age_of(p)
            if age >= 40: ca -= (age - 39) * .15
            roster.append(mk(nome, name, pos_of(p, 0), age, ca, not (p['opt'] or nome != p['nome']),
                             p['nums'].most_common(1)[0][0] if p['nums'] else None))
        k = 0
        while sum(r['posicao'] == 'Guarda-redes' for r in roster) < 2 or len(roster) < 10:
            gk = sum(r['posicao'] == 'Guarda-redes' for r in roster) < 2
            age = 16 + int(h(name, k, 'age') * 5) if gk or parent else 18 + int(h(name, k, 'age') * 14)
            roster.append(mk(invent(name, 'g' + str(k)), name, 'Guarda-redes' if gk else ('Avançado' if k % 2 else 'Defesa/Médio'),
                             age, base - 1.2 + (h(name, k, 'ca') - .5), False))
            k += 1
        out_players += roster
        if parent is None:
            city, la, lo = lat_of[name]
            venue = Counter(j[4] for pr in erh['provas'] for j in pr['jogos'] if j[0] == name and j[4]).most_common(1)
            clubs.append(dict(nome=name, clube_mae=None, regiao=region, cidade=city, lat=la, lng=lo, pavilhao=venue[0][0] if venue else None,
                              lotacao=150, orcamento=int(round((1500 + strength * 800), -2)), pontos_ranking=int(round(950 + strength * 60))))
        else:
            clubs.append(dict(nome=name, clube_mae=parent, regiao=region, cidade=None, lat=None, lng=None, pavilhao=None,
                              lotacao=None, orcamento=1000, pontos_ranking=900))
        print(f"  {name:26} {region:2} força {strength:.2f} base {base:.1f} reais {sum(r['real'] for r in roster):2} / {len(roster)}")

    # --- 3. seleção da Grã-Bretanha (World Skate) ---
    gb = dict(nascimento={'Alex Mount': '1998-06-22'}, nivel={'Benjamin Oldroyd': 7.5, 'Jack Thomas': 6.0})
    if not any(r['nome'] == 'Martin Walker' for r in out_players) and 'martin walker' not in game_names:
        out_players.append(dict(mk('Martin Walker', 'Ely & Chesterton', 'Defesa/Médio', 36, 6.5, True), nascimento='1990-06-15', idade=36, selecao=True))
    for r in out_players: r.pop('real', None)
    EN.mkdir(parents=True, exist_ok=True)
    (EN / 'inglaterra.json').write_text(json.dumps(dict(
        fonte='England Roller Hockey (englandrollerhockey.org), fichas dos jogos 2025/26 e 2026/27; World Skate (seleção da Grã-Bretanha)',
        clubes=clubs, jogadores=out_players, posicoes=fixes, **gb), ensure_ascii=False, indent=1), encoding='utf-8')
    novos = Counter(r['clube'] for r in out_players)
    print(len(clubs), 'clubes novos;', len(out_players), 'jogadores novos;', len(fixes), 'posições corrigidas')
    for c in v9_by_club: print('  PL', c, '+', novos.get(c, 0))


if __name__ == '__main__':
    main()
