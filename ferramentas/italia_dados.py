"""Itália (Serie A1, Serie A2 e Serie B): junta os dados reais da FISR e estima o que o site não tem.

Lê   base/italia/fisr_plantel_2026-27.txt    (equipas e jogadores das ligas, com estatísticas e equipa técnica)
     base/italia/fisr_tacas_2026-27.txt      (planteis e fichas das taças: Coppa Italia A2, Coppa Italia B, Trophy)
     base/italia/fisr_calendario_2026-27.txt (calendários, classificações, equipas das taças, árbitros)
     base/italia/fisr_fichas_2026-27.txt     (números, guarda-redes, capitães e pavilhões tirados das fichas de jogo)
     base/hoquei_2026-27_v9.json             (os 14 clubes italianos que já estão no jogo)
Grava base/italia/italia.json

Regras:
- cada jogador fica na equipa do clube onde jogou mais (liga + taças); em caso de empate, na equipa de nível mais alto;
- Serie A1: quem já está na base v9 fica com os dados da base (nível, atributos); os novos são estimados;
- nível estimado (0-20) = base da divisão + força do clube (pontos por jogo) + lugar no plantel + idade
  (A1 ≈ base v9, A2 ≈ entre a 2.ª e a 3.ª Divisão portuguesas, Serie B ≈ abaixo da 3.ª Divisão);
- guarda-redes = jogou como GR em alguma ficha; número = o que usou mais vezes.
"""
import json, pathlib, hashlib, re, sys, unicodedata, collections
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
IT = ROOT / 'base' / 'italia'
TODAY = date(2026, 9, 1)

# Nome no jogo, equipa principal (se for equipa B/C) e cidade. A1 = nomes que já estão na base v9.
NAMES = {
 # Serie A1
 5210:('Hockey Bassano',None,'Bassano del Grappa'),5222:('HC Castiglione',None,'Castiglione della Pescaia'),
 5214:('CGC Viareggio',None,'Viareggio'),5219:('HC Forte dei Marmi',None,'Forte dei Marmi'),
 5212:('Follonica Hockey',None,'Follonica'),5220:('Amatori Lodi',None,'Lodi'),5218:('Roller Matera',None,'Matera'),
 5221:('HRC Monza',None,'Monza'),5209:('Azzurra Novara',None,'Novara'),5217:('Pumas Viareggio',None,'Viareggio'),
 5211:('Hockey Sarzana',None,'Sarzana'),5213:('Hockey Trissino',None,'Trissino'),5215:('HC Valdagno',None,'Valdagno'),
 # Serie A2
 5565:('Hockey Breganze',None,'Breganze'),5167:('Rotellistica Camaiore',None,'Camaiore'),
 5154:('Correggio Hockey',None,'Correggio'),5163:('Cresh Eboli',None,'Eboli'),
 5171:('HC Forte dei Marmi B','HC Forte dei Marmi','Forte dei Marmi'),5164:('Follonica Hockey B','Follonica Hockey','Follonica'),
 5156:('Hockey Bassano B','Hockey Bassano','Bassano del Grappa'),5155:('RH Scandiano',None,'Scandiano'),
 5170:('Hockey Montebello',None,'Montebello Vicentino'),5161:('Montecchio Precalcino',None,'Montecchio Precalcino'),
 5165:('Roller Bassano',None,'Bassano del Grappa'),5162:('Rotellistica Scandianese',None,'Scandiano'),
 5158:('Hockey Recoaro',None,'Recoaro Terme'),5160:('Hockey Sandrigo',None,'Sandrigo'),
 5157:('Hockey Sarzana B','Hockey Sarzana','Sarzana'),5168:('Seregno Hockey',None,'Seregno'),
 5169:('Hockey Thiene',None,'Thiene'),5159:('Hockey Trissino B','Hockey Trissino','Trissino'),
 5173:('Amatori Vercelli',None,'Vercelli'),5172:('Viareggio Hockey',None,'Viareggio'),
 # Serie B
 5204:('Amatori Lodi B','Amatori Lodi','Lodi'),5191:('AFP Giovinazzo',None,'Giovinazzo'),
 5188:('Hockey Agrate',None,'Agrate Brianza'),5193:('Hockey Breganze B','Hockey Breganze','Breganze'),
 5195:('Rotellistica Camaiore B','Rotellistica Camaiore','Camaiore'),5208:('Rotellistica Camaiore C','Rotellistica Camaiore','Camaiore'),
 5176:('HC Castiglione B','HC Castiglione','Castiglione della Pescaia'),5189:('CGC Viareggio B','CGC Viareggio','Viareggio'),
 5174:('Correggio Hockey B','Correggio Hockey','Correggio'),5185:('Cremona Hockey',None,'Cremona'),
 5203:('Cresh Eboli B','Cresh Eboli','Eboli'),5366:('Follonica Hockey C','Follonica Hockey','Follonica'),
 5179:('CP Grosseto',None,'Grosseto'),5178:('Hockey Bassano C','Hockey Bassano','Bassano del Grappa'),
 5192:('Hockey Scandiano',None,'Scandiano'),5198:('Roller Matera B','Roller Matera','Matera'),
 5330:('Hockey Pico Mirandola',None,'Mirandola'),5206:('HRC Monza B','HRC Monza','Monza'),
 5202:('Amatori Modena',None,'Modena'),5200:('Hockey Montebello B','Hockey Montebello','Montebello Vicentino'),
 5201:('Hockey Montebello C','Hockey Montebello','Montebello Vicentino'),5186:('Montecchio Precalcino B','Montecchio Precalcino','Montecchio Precalcino'),
 5175:('Azzurra Novara B','Azzurra Novara','Novara'),5320:('Amatori Pesaro',None,'Pesaro'),
 5184:('Hockey Pordenone',None,'Pordenone'),5181:('Hockey Prato',None,'Prato'),
 5196:('Pumas Viareggio B','Pumas Viareggio','Viareggio'),5194:('Roller Bassano B','Roller Bassano','Bassano del Grappa'),
 5177:('Roller Lodi',None,'Lodi'),5187:('Rotellistica Scandianese B','Rotellistica Scandianese','Scandiano'),
 5180:('Hockey Recoaro B','Hockey Recoaro','Recoaro Terme'),5183:('Hockey Sandrigo B','Hockey Sandrigo','Sandrigo'),
 5197:('Seregno Hockey B','Seregno Hockey','Seregno'),5199:('Hockey Thiene B','Hockey Thiene','Thiene'),
 5182:('Hockey Trissino C','Hockey Trissino','Trissino'),5190:('HC Valdagno B','HC Valdagno','Valdagno'),
 5207:('Amatori Vercelli B','Amatori Vercelli','Vercelli'),5205:('Viareggio Hockey B','Viareggio Hockey','Viareggio'),
}
SKIP = {5574, 5566}          # aparecem na lista da Serie B mas não estão em nenhum grupo (sem jogos nem jogadores)
LEVEL = {'A1': 0, 'A2': 1, 'B': 2}
DIV = {'A1': dict(base=11.3, lo=4.0, hi=17.0), 'A2': dict(base=8.6, lo=3.0, hi=14.0), 'B': dict(base=6.6, lo=2.0, hi=12.0)}
# nomes da base v9 escritos de outra maneira no site
ALIAS = {'Alvarinho': 'ALVARO ANTONIO PEREIRA MORAIS', 'Xavi Rubio': 'XAVIER RUBIO CIVIT', 'Romeo D´Anna': "ROMEO D'ANNA"}
NAT = {'ITALIANA': 'Itália', 'ARGENTINA': 'Argentina', 'ESPAÑOLA': 'Espanha', 'PORTUGUESA': 'Portugal', 'FRANCESA': 'França',
       'CHILENA': 'Chile', 'BRASILEÑA': 'Brasil', 'SUIZA': 'Suíça', 'ALEMANA': 'Alemanha', 'COLOMBIANA': 'Colômbia'}
PART = {'DE', 'DEL', 'DI', 'DA', 'LA', 'LO', 'DELLA', 'DEGLI', 'DAL', 'DALLA', 'DELL', 'VAN'}


def h(*k):
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def tok(s):
    s = s.replace('´', "'").replace("'", ' ').replace('-', ' ')
    return set(unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper().split())


def title(s):
    out = []
    for w in s.replace('´', "'").split():
        lw = w.lower()
        if w.upper() in PART and out: out.append(lw); continue
        out.append("'".join('-'.join(x[:1].upper() + x[1:] for x in y.split('-')) for y in lw.split("'")))
    return ' '.join(out)


def age_of(born):
    if not born: return None
    d, m, y = map(int, born.split('/'))
    return TODAY.year - y - (1 if (m, d) > (TODAY.month, TODAY.day) else 0)


def fix_born(born):  # datas impossíveis no site (menos de 14 anos ou mais de 60) contam como desconhecidas
    a = age_of(born)
    return born if a is not None and 14 <= a <= 60 else ''


def load():
    teams, rows, cur = {}, [], None
    for l in open(IT / 'fisr_plantel_2026-27.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('# ') or not l: continue
        if l.startswith('#'):
            f = l[1:].split('|'); cur = int(f[0])
            teams[cur] = dict(id=cur, lg=f[1], site=f[3], club=f[5], logo=f[6], staff=f[7] if len(f) > 7 else '')
            continue
        f = (l.split('|') + [''] * 12)[:12]
        if not f[0].isdigit(): continue
        rows.append(dict(pid=int(f[0]), team=cur, full=f[1], nat=f[2], born=f[3], gp=int(f[4] or 0), g=int(f[5] or 0),
                         a=int(f[6] or 0), blue=int(f[8] or 0), red=int(f[9] or 0), ld=f[10], pen=f[11]))
    # equipas das taças → equipa da liga do mesmo clube
    cup = {}
    sec = None
    gir, stand, refs = {}, {}, []
    for l in open(IT / 'fisr_calendario_2026-27.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('# Equipas'): sec = 'C'; continue
        if l.startswith('# Classif'): sec = 'S'; continue
        if l.startswith('# Árb'): sec = 'R'; continue
        if l.startswith('#'): sec = None; continue
        f = l.split('|')
        if sec == 'C': cup[int(f[0])] = dict(site=f[1], club=f[2], idc=int(f[3]))
        elif sec == 'S' and f[1] != 'G' or sec == 'S' and f[0] == '1896':
            gir[int(f[3])] = f[1] if f[0] != '1896' else '-'
            stand[int(f[3])] = (int(f[4]), int(f[5]), int(f[9]), int(f[10]))
        elif sec == 'R': refs.append((f[0], int(f[1] or 0)))
    lg_of_idc = {1910: 'A1', 1904: 'A2', 1909: 'B'}
    cupmap = {}
    for cid, c in cup.items():
        if c['idc'] not in lg_of_idc: continue
        lg = lg_of_idc[c['idc']]
        cands = [t for t in teams.values() if t['club'] == c['club'] and t['lg'] == lg and t['id'] not in SKIP]
        if len(cands) > 1:
            same = [t for t in cands if tok(t['site']) == tok(c['site'])] or [t for t in cands if tok(c['site']) <= tok(t['site']) or tok(t['site']) <= tok(c['site'])]
            cands = same or cands
        if cands: cupmap[cid] = cands[0]['id']
    # planteis e fichas das taças
    cuprows, cupsheet = [], []
    sec = None
    for l in open(IT / 'fisr_tacas_2026-27.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('# Plant'): sec = 'P'; continue
        if l.startswith('# Fichas'): sec = 'F'; continue
        f = l.split('|')
        if sec == 'P' and len(f) >= 15:
            cuprows.append(dict(pid=int(f[3]), cupteam=int(f[1]), name=f[4], sur=f[5], nat=f[6], born=f[7], gp=int(f[8] or 0),
                                g=int(f[9] or 0), a=int(f[10] or 0)))
        elif sec == 'F' and len(f) >= 8 and f[4].isdigit():
            cupsheet.append(dict(team=int(f[3]), pid=int(f[4]), num=f[5], gk=f[6] == 'P', cap=f[7] == '1'))
    sheet = collections.defaultdict(lambda: dict(nums=collections.Counter(), gk=0, cap=0))
    venues = collections.defaultdict(collections.Counter)
    sec = None
    for l in open(IT / 'fisr_fichas_2026-27.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('# Pav'): sec = 'V'; continue
        if l.startswith('#') or not l: continue
        f = l.split('|')
        if sec == 'V':
            venues[cupmap.get(int(f[0]), int(f[0]))][f[1]] += int(f[2])
        else:
            s = sheet[int(f[0])]
            if f[2]: s['nums'][f[2]] += int(f[5] or 1)
            s['gk'] += int(f[3] or 0); s['cap'] += int(f[4] or 0)
    for r in cupsheet:
        s = sheet[r['pid']]
        if r['num']: s['nums'][r['num']] += 1
        s['gk'] += r['gk']; s['cap'] += r['cap']
    return teams, rows, cupmap, cuprows, sheet, venues, gir, stand, refs


def main():
    teams, rows, cupmap, cuprows, sheet, venues, gir, stand, refs = load()
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    itc = {c['id']: c for c in v9['clubes'] if c.get('pais') == 'Itália'}
    itn = {c['nome']: c for c in itc.values()}
    v9p = collections.defaultdict(list)
    for p in v9['jogadores']:
        if p['clube'] in itc: v9p[itc[p['clube']]['nome']].append(p)

    # jogadores: dados pessoais + jogos por equipa (liga e taças)
    P = {}
    apps = collections.defaultdict(collections.Counter)
    stats = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        if r['team'] in SKIP: continue
        P.setdefault(r['pid'], dict(full=r['full'], nat=r['nat'], born=fix_born(r['born'])))
        apps[r['pid']][r['team']] += r['gp'] + .01
        for k in ('gp', 'g', 'a'): stats[(r['pid'], r['team'])][k] += r[k]
    for r in cuprows:
        t = cupmap.get(r['cupteam'])
        if t is None or t in SKIP: continue
        if r['pid'] not in P:
            P[r['pid']] = dict(full=(r['name'] + ' ' + r['sur']).strip().upper(), nat=r['nat'], born=fix_born(r['born']))
        apps[r['pid']][t] += r['gp'] + .005
        for k in ('gp', 'g', 'a'): stats[(r['pid'], t)][k] += r[k]
    # fica na equipa de nível mais alto onde fez pelo menos 35% dos jogos (ou 2 jogos); os da base v9 que jogaram
    # na A1 ficam na A1
    v9tok_all = {tid: [tok(ALIAS.get(p['nome'], p['nome'])) for p in v9p.get(NAMES[tid][0], [])] for tid in teams if tid not in SKIP}
    home = {}
    for pid, c in apps.items():
        total = sum(c.values()); tp = tok(P[pid]['full'])
        for t in sorted(c, key=lambda t: (LEVEL[teams[t]['lg']], -c[t])):
            if any(tv <= tp or tp <= tv for tv in v9tok_all.get(t, [])) or c[t] >= max(2, .35 * total):
                home[pid] = t; break
        else:
            home[pid] = max(c, key=lambda t: (c[t], -LEVEL[teams[t]['lg']]))

    roster = collections.defaultdict(list)
    for pid, t in home.items(): roster[t].append(pid)

    out_clubs, out_players, a1 = [], [], []
    for tid, t in sorted(teams.items()):
        if tid in SKIP: continue
        name, parent, city = NAMES[tid]
        lg = t['lg']; d = DIV[lg]
        pts, gp, gf, ga = stand.get(tid, (0, 0, 0, 0))
        st = pts / (3 * gp) if gp else .45
        # a federação lista os treinadores do clube pelo nível do curso (1.º = o mais alto): fica o primeiro do nível mais alto
        staff = [x.split(':') for x in t['staff'].split(';') if ':' in x]
        coaches = []
        for lvl in ('ALLENATORE DI 1', 'ALLENATORE DI 2'):
            for nm, role in staff:
                if lvl in role:
                    sur, _, first = nm.partition(',')
                    coaches.append(title((first + ' ' + sur).strip()))
            if coaches: break
        ven = venues.get(tid)
        pav = title(ven.most_common(1)[0][0].rstrip(' *')) if ven else ''
        ids = roster.get(tid, [])
        # lugar no plantel: jogos + golos/assistências
        def score(pid):
            s = stats[(pid, tid)]
            part = s['gp'] / max([stats[(x, tid)]['gp'] for x in ids] + [1])
            return part if sheet[pid]['gk'] else .55 * part + .45 * min(1, (s['g'] + .6 * s['a']) / max(s['gp'], 1) / 1.5)
        order = sorted(ids, key=lambda x: -score(x))
        field = [x for x in ids if not sheet[x]['gk']]
        fwd = set(sorted(field, key=lambda x: -(stats[(x, tid)]['g'] / max(stats[(x, tid)]['gp'], 1)))[:round(len(field) * .45)])
        v9list = v9p.get(name, []) if lg == 'A1' or name == 'AFP Giovinazzo' else []
        v9tok = [(p, tok(ALIAS.get(p['nome'], p['nome']))) for p in v9list]
        kept, new = [], []
        base = d['base']
        if v9list:
            cas = sorted(p['ca'] for p in v9list)
            base = sum(cas) / len(cas)
        for i, pid in enumerate(order):
            pp = P[pid]; tp = tok(pp['full'])
            m = next((p for p, tv in v9tok if tv <= tp or tp <= tv), None)
            s = stats[(pid, tid)]; sh = sheet[pid]
            num = sh['nums'].most_common(1)[0][0] if sh['nums'] else ''
            if m:
                kept.append(dict(v9=m['id'], fisr=pid, nome=m['nome'], numero_site=num, jogos=s['gp'], golos=s['g'])); continue
            r = 1 - i / max(len(order) - 1, 1)
            if not s['gp']: r = 0
            age = age_of(pp['born']) or 22
            ap = -2.5 if age < 16 else -1.5 if age < 18 else -.7 if age < 20 else -.5 if age > 34 else -1.5 if age > 40 else 0
            ca = base + (st - .5) * 4 + (r - .5) * 5 + ap + (h(pid, 'ca') - .5) * .8 - (.5 if not s['gp'] else 0)
            if v9list: ca = min(ca, base + 1)          # quem chega ao plantel A1 agora não passa à frente dos titulares
            ca = round(max(d['lo'], min(d['hi'], ca)), 1)
            grow = 5 if age <= 16 else 4.5 if age <= 17 else 3.5 if age <= 19 else 2.5 if age <= 21 else 1.5 if age <= 23 else .5 if age <= 26 else 0
            pa = round(min(19, ca + grow + (h(pid, 'pa') - .3) * 1.4) if grow else ca, 1)
            div_k = {'A1': 6.0, 'A2': 1.6, 'B': .45}[lg]
            sal = int(round(div_k * ca * ca * (.6 if parent else 1) / 10) * 10)
            val = int(round(35 * ((ca + pa) / 2) ** 2.4 / 500) * 500)
            b = pp['born']
            born = f"{b[-4:]}-{b[3:5]}-{b[:2]}" if b else f"{TODAY.year - 22}-07-01"
            new.append(dict(fisr=pid, clube=name, nome=title(pp['full']), posicao='Guarda-redes' if sh['gk'] else 'Avançado' if pid in fwd else 'Defesa/Médio',
                            nascimento=born, nascimento_estimado=not b, idade=age, nacionalidade=NAT.get(pp['nat'], title(pp['nat'] or 'ITALIANA')),
                            ca=ca, pa=pa, salario=sal, valor=val, numero=num, capitao=sh['cap'] > 0,
                            contrato_ate=f"{2027 + (h(pid, 'ct') > .45)}-06-30", jogos=s['gp'], golos=s['g'], assist=s['a']))
        out_players += new
        info = dict(fisr=tid, nome=name, site=t['site'], divisao=lg, grupo=gir.get(tid, '-'), clube_mae=parent, cidade=city,
                    pavilhao=pav, treinadores=coaches, logo=t['logo'], pts=pts, jogos=gp, forca=round(st, 2),
                    plantel=len(ids), novos=len(new), da_base=len(kept), gr=sum(1 for x in ids if sheet[x]['gk']))
        if name in itn:
            gone = [p['nome'] for p, tv in v9tok if not any(k['v9'] == p['id'] for k in kept)]
            info.update(v9=itn[name]['id'], ficam=kept, saem=gone)
            a1.append(info)
        else:
            lot = {'A2': 300 + round(st * 500, -1), 'B': 100 + round(st * 300, -1)}[lg]
            budget = {'A2': 30000 + st * 60000, 'B': 6000 + st * 18000}[lg] * (.6 if parent else 1)
            rank = {'A2': 1500 + st * 400, 'B': 1050 + st * 400}[lg]
            info.update(pais='Itália', lotacao=int(lot), orcamento=int(round(budget, -3)), pontos_ranking=int(round(rank)))
            out_clubs.append(info)
    res = dict(fonte='FISR hockeypista.fisr.it, recolhido 05/12/2026', a1=a1, clubes=out_clubs, jogadores=out_players,
               arbitros=[dict(nome=title(n), jogos=j) for n, j in refs])
    (IT / 'italia.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(a1), 'clubes A1 já no jogo,', len(out_clubs), 'clubes novos,', len(out_players), 'jogadores novos,', len(refs), 'árbitros')
    for c in a1 + out_clubs:
        print(f"  {c['divisao']} {c['grupo']} {c['nome']:28} plantel {c['plantel']:2} (base {c['da_base']:2}, novos {c['novos']:2}, GR {c['gr']}) "
              f"{'treinador ' + ', '.join(c['treinadores']) if c['treinadores'] else 'sem treinador'} · {c['pavilhao'] or '—'}"
              + (f" · saem: {', '.join(c['saem'])}" if c.get('saem') else ''))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
