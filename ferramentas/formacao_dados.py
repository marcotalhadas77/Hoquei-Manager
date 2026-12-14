"""V6.60 · Liga as fichas do zerozero (`base/formacao/zerozero_formacao.json`, feitas por formacao_baixar.py) aos
jogadores do jogo e decide o clube do coração de cada um.

Uso:  python -I ferramentas/formacao_dados.py <db.json convertido pelo build_db.py>
Escreve `base/formacao/formacao.json`:
  c   nomes dos clubes (índices usados em f e s)
  j   [clube no jogo, nome no jogo, nascimento, coração (id do clube principal ou -1), motivo ('f' formação,
       't' terra natal, ''), épocas seguidas no clube atual até 2026/27, nome completo, naturalidade,
       formação [[clube, 1.ª época, última época, id no jogo ou -1]],
       épocas antes de 2026/27 [[ano, clube, jogos, golos, id no jogo ou -1]]]
Ligação: equipas do zerozero → clubes do jogo pelos jogadores em comum; jogadores pelo nome (ou nome completo) e ano
de nascimento (±1); quem não estiver num plantel lido é procurado pelo nome e data de nascimento iguais.
Clube de formação = clube com mais épocas nos escalões jovens (empate: o primeiro); tem de existir no jogo.
Sem formação: clube da terra natal se houver um só clube principal nessa terra."""
import collections
import json
import pathlib
import re
import sys
import unicodedata

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[1]
ZZ = ROOT / 'base' / 'formacao' / 'zerozero_formacao.json'
CL = ROOT / 'base' / 'formacao' / 'clubes_jogo.json'
OUT = ROOT / 'base' / 'formacao' / 'formacao.json'
ANO0 = 1870          # epoca_id do zerozero + 1870 = ano em que a época começa (156 → 2026/27)
JOGO0 = 2026

# nome no zerozero → nome no jogo (clubes com nome diferente; os iguais ligam sozinhos)
ALIAS = {
    'barcelona': 'FC Barcelona', 'liceo': 'HC Liceo', 'sporting cp': 'Sporting', 'igualada': 'Igualada HC',
    'reus': 'Reus Deportiu', 'noia': 'CE Noia', 'voltrega': 'CP Voltregà', 'calafell': 'CP Calafell',
    'lleida': 'CE Lleida', 'alcoi': 'PAS Alcoi', 'caldes': 'CH Caldes', 'lloret': 'CH Lloret',
    'vilafranca': 'CP Vilafranca', 'vic': 'CP Vic', 'olot': 'CH Olot', 'mataro': 'CH Mataró', 'manlleu': 'CP Manlleu',
    'tordera': 'CP Tordera', 'vilanova': 'CP Vilanova', 'palafrugell': 'CH Palafrugell', 'girona': 'GEIEG',
    'trissino': 'Hockey Trissino', 'bassano': 'Hockey Bassano', 'valdagno': 'HC Valdagno', 'monza': 'HRC Monza',
    'lodi': 'Amatori Lodi', 'follonica': 'Follonica Hockey', 'novara': 'Azzurra Novara', 'sarzana': 'Hockey Sarzana',
    'forte dei marmi': 'HC Forte dei Marmi', 'viareggio': 'CGC Viareggio', 'breganze': 'Hockey Breganze',
    'saint omer': 'SCRA Saint-Omer', 'quevert': 'Dinan Quévert HC', 'merignac': 'SA Mérignac',
    'juventude viana': 'Juventude de Viana', 'jv viana': 'Juventude de Viana', 'riba d ave': 'Riba d´Ave',
    'paco de arcos': 'CD Paço de Arcos', 'oliveirense': 'UD Oliveirense', 'sanjoanense': 'AD Sanjoanense',
    'valongo': 'AD Valongo', 'barcelos': 'OC Barcelos', 'braga': 'HC Braga', 'tomar': 'SC Tomar',
    'candelaria': 'Candelária', 'oeiras': 'AD Oeiras', 'povoa': 'CD Póvoa', 'carvalhos': 'CH Carvalhos',
    'espinho': 'AA Espinho', 'academica oaf': 'Académica', 'juv pacense': 'Juventude Pacense',
    'pacense': 'Juventude Pacense', 'turquel': 'HC Turquel', 'fisica': 'AE Física', 'murches': 'GRF Murches',
    'marinhense': 'SC Marinhense', 'tojal': 'APAC Tojal', 'grandola': 'HCP Grândola', 'salesiana': 'Juventude Salesiana',
    'cambra': 'HA Cambra', 'termas': 'Termas OC', 'mealhada': 'HC Mealhada', 'lavra': 'CRPF Lavra',
    'parede': 'Parede FC', 'alenquer benfica': 'Alenquer e Benfica', 'vila praia': 'ADJ Vila Praia',
    'riba de ave': 'Riba d´Ave', 'sintra': 'HC Sintra', 'penafiel': 'HC Penafiel', 'maia': 'HC Maia',
    'paredes': 'USC Paredes', 'fanzeres': 'GDC Fânzeres', 'taipense': 'CAR Taipense', 'fao': 'HC Fão',
    'academico': 'Académico FC', 'valenca': 'Valença HC', 'campo': 'ADB Campo', 'vizela': 'VizelaSkating',
    'infante sagres': 'Infante Sagres', 'sobreira': 'CP Sobreira', 'gulpilhares': 'ACD Gulpilhares',
    'feira': 'CA Feira', 'cucujaes': 'CD Cucujães', 'tigres': 'HC Tigres', 'entroncamento': 'UF Entroncamento',
    'santa cita': 'ACR Santa Cita', 'estreito': 'GD Estreito', 'madeira': 'HC Madeira', 'ouriense': 'Juventude Ouriense',
    'sesimbra': 'GD Sesimbra', 'massama': 'Stuart Massamá', 'ponta delgada': 'HC Ponta Delgada',
    'santiago': 'HC Santiago', 'cascais': 'GDS Cascais', 'vasco da gama': 'HC Vasco da Gama',
    'boliqueime': 'CD Boliqueime', 'azeitonense': 'Juventude Azeitonense', 'corujas': 'Os Corujas',
    'petro luanda': 'Petro de Luanda', 'petro atletico': 'Petro de Luanda',
    # vistos na recolha (formação em clubes que o jogo tem com outro nome)
    'concepcion pc': 'CPC', 'social san juan': 'Social', 'centro valenciano': 'Valenciano', 'olimpia pc': 'Olimpia',
    'andes talleres': 'A. Talleres', 'leonardo murialdo': 'Murialdo', 'sp tomar': 'SC Tomar', 'banco hispano': 'Hispano',
    'lomas de rivadavia': 'Lomas', 'acr gulpilhares': 'ACD Gulpilhares', 'miguel leon prado': 'León Prado',
    'san martin de san juan': 'San Martín', 'hc quevertois': 'Dinan Quévert HC', 'ca union': 'Unión',
}
JOVEM = re.compile(r'sub-?\s*(\d+)|junior|juvenil|iniciad|infanti|benjamin|escolar|u-?(\d+)', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\(h[oó]quei\)|\bhoquei\b', ' ', s)
    s = re.sub(r"[´'`’.]", '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


SIGLAS = {'hc', 'cp', 'ch', 'rhc', 'ad', 'ud', 'sc', 'cd', 'fc', 'club', 'clube', 'hockey', 'roller', 'rh', 'hp',
          'cf', 'cs', 'us', 'ac', 'oc', 'sa', 'gd', 'gds', 'acd', 'asd', 'rsc', 'ce', 'pas', 'ae', 'aa', 'cdm', 'hrc',
          'cgc', 'patin', 'patines', 'rink', 'sg', 'de', 'do', 'da', 'del', 'e', 'y', 'i', 'skating', 'ss', 'sd'}


def core(s):
    return ' '.join(t for t in norm(s).split() if t not in SIGLAS)


def jovem(tag, ano, nasc):
    if tag:
        m = JOVEM.search(tag)
        if m:
            n = m.group(1) or m.group(2)
            return not n or int(n) <= 20
        return False
    return bool(nasc) and ano - nasc <= 17


def main():
    db = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    Z = json.loads(ZZ.read_text(encoding='utf-8'))
    CLUBS = json.loads(CL.read_text(encoding='utf-8'))
    name_of = {c[0]: c[1] for c in CLUBS}
    parent = {c[0]: (c[4] if c[4] is not None else c[0]) for c in CLUBS}
    country = {c[0]: c[2] for c in CLUBS}
    mains = [c for c in CLUBS if c[4] is None]

    # ---- nomes de clubes → id no jogo ----
    by_norm = {norm(c[1]): c[0] for c in CLUBS}
    by_core = collections.defaultdict(set)
    for c in CLUBS:
        by_core[core(c[1])].add(c[0])
    alias = {k: next(c[0] for c in CLUBS if c[1] == v) for k, v in ALIAS.items()}
    team_game = {}          # id de equipa do zerozero → id no jogo (pelos plantéis)

    def club_id(zname, tid=None):
        if tid is not None and str(tid) in team_game:
            return team_game[str(tid)]
        n = norm(re.sub(r'\b(sub-?\d+|b|c|u\d+)$', '', norm(zname)))
        if n in by_norm:
            return by_norm[n]
        if n in alias:
            return alias[n]
        k = core(zname)
        if k in alias:
            return alias[k]
        if k and len(by_core.get(k, ())) == 1:
            return next(iter(by_core[k]))
        return None

    # ---- jogadores do jogo ----
    P = db['players']
    roster = {}             # id do clube → [(nome normalizado, índice)]
    where = {}              # índice → clube
    for cid, lst in db['rosters'].items():
        cid = int(cid)
        roster[cid] = [(norm(e[0]), e[2], e[0]) for e in lst]
        for e in lst:
            where.setdefault(e[2], cid)

    def byear(i):
        b = P[i][2] if i < len(P) else None
        return int(b[:4]) if isinstance(b, str) and b[:4].isdigit() else None

    # ---- equipas do zerozero → clubes do jogo (jogadores em comum) ----
    for tid, pl in Z['plantel'].items():
        names = {norm(p[1]) for p in pl}
        if len(names) < 3:
            continue
        best, bn = None, 0
        for cid, r in roster.items():
            n = sum(1 for x in r if x[0] in names)
            if n > bn:
                best, bn = cid, n
        if best is not None and bn >= max(2, 0.3 * min(len(names), len(roster[best]))):
            team_game[tid] = best

    # nomes curtos do zerozero (plantéis e lista dos internacionais)
    zname_pre = {}
    for pl in Z['plantel'].values():
        for p in pl:
            zname_pre.setdefault(p[0], p[1])
    for ln in (ROOT / 'base' / 'selecoes' / 'zerozero_internacionalizacoes.txt').read_text(encoding='utf-8').splitlines():
        m = re.match(r'(\d+)\|([^|]*)\|', ln)
        if m:
            zname_pre.setdefault(m.group(1), m.group(2))

    # ---- jogadores do zerozero → jogadores do jogo ----
    link = {}               # índice no jogo → id do zerozero
    for tid, pl in Z['plantel'].items():
        cid = team_game.get(tid)
        if cid is None:
            continue
        fam = [c for c in roster if parent[c] == parent[cid]]
        for zid, zn, age, nat in pl:
            d = Z['jogadores'].get(zid)
            if not d:
                continue
            zb = int(d['b'][:4]) if d.get('b') else None
            n1, nc = norm(zn), set(norm(d.get('nc', '')).split())
            for c in fam:
                for nn, idx, _ in roster[c]:
                    if idx in link:
                        continue
                    ok = nn == n1 or (len(nn.split()) >= 2 and set(nn.split()) <= nc)
                    gb = byear(idx)
                    if ok and (zb is None or gb is None or abs(zb - gb) <= 1):
                        link[idx] = zid
    # internacionais sem plantel no zerozero (ex.: Argentina): pelo clube das últimas épocas e o nome
    # (o jogo tem muitos sem data de nascimento e com o nome completo)
    used0 = set(link.values())
    for zid, d in Z['jogadores'].items():
        if zid in used0 or not d.get('h'):
            continue
        zb = int(d['b'][:4]) if d.get('b') and d['b'][:4].isdigit() else None
        zn = norm(zname_pre.get(zid, ''))
        toks = set((zn or '').split()) | set(norm(d.get('nc', '')).split())
        short = set((zn or '').split())
        cids = []
        for r in d['h']:
            if r[0] < 154:
                break
            c = club_id(r[2], r[1])
            if c is not None and parent[c] not in [parent[x] for x in cids]:
                cids.append(c)
        hits = set()
        for c in cids:
            for c2 in roster:
                if parent[c2] != parent[c]:
                    continue
                for nn, idx, _ in roster[c2]:
                    if idx in link:
                        continue
                    t = set(nn.split())
                    ok = (nn == zn) or (len(t) >= 2 and t <= toks) or (len(short) >= 2 and short <= t)
                    gb = byear(idx)
                    if ok and (zb is None or gb is None or abs(zb - gb) <= 1):
                        hits.add(idx)
        if len(hits) == 1:
            link[hits.pop()] = zid
    # quem falta: nome e data de nascimento iguais em qualquer ficha lida
    zfull = collections.defaultdict(list)
    zname = zname_pre
    for zid, d in Z['jogadores'].items():
        if d.get('b'):
            zfull[(norm(zname.get(zid, '')), d['b'])].append(zid)
            if d.get('nc'):
                zfull[(norm(d['nc']), d['b'])].append(zid)
    used = set(link.values())
    for idx, cid in where.items():
        if idx in link or idx >= len(P):
            continue
        b = P[idx][2]
        if not isinstance(b, str):
            continue
        for nn, i2, _ in roster[cid]:
            if i2 == idx:
                hits = [z for z in zfull.get((nn, b), []) if z not in used]
                if len(set(hits)) == 1:
                    link[idx] = hits[0]
                    used.add(hits[0])
                break

    # ---- clube do coração ----
    names, nidx = [], {}

    def ni(s):
        if s not in nidx:
            nidx[s] = len(names)
            names.append(s)
        return nidx[s]

    town = collections.defaultdict(set)
    for c in mains:
        if c[3]:
            town[norm(re.sub(r'\s*\(.*\)$', '', c[3]).split(',')[0])].add(c[0])
    out, stats, miss = [], collections.Counter(), collections.Counter()
    for idx, zid in link.items():
        d = Z['jogadores'][zid]
        cid = where[idx]
        nasc = int(d['b'][:4]) if d.get('b') else byear(idx)
        rows = sorted(d.get('h', []), key=lambda r: (r[0], r[3] == ''))
        youth = [r for r in rows if jovem(r[3], r[0] + ANO0, nasc)]
        yk = []
        for r in youth:
            g = club_id(r[2], r[1])
            yk.append((r, parent[g] if g is not None else 'n:' + norm(r[2]), g))
        cnt, seen, label, y1, y2 = collections.Counter(), set(), {}, {}, {}
        for r, key, g in yk:
            label.setdefault(key, (r[2], g))
            y1[key] = min(y1.get(key, 9999), r[0])
            y2[key] = max(y2.get(key, 0), r[0])
            if (key, r[0]) not in seen:
                seen.add((key, r[0]))
                cnt[key] += 1
        form = []
        for key in sorted(cnt, key=lambda k: y1[k]):
            nm, g = label[key]
            form.append([ni(name_of[parent[g]] if g is not None else nm), y1[key] + ANO0, y2[key] + ANO0,
                         parent[g] if g is not None else -1])
        heart, why = -1, ''
        cand = [k for k in cnt if isinstance(k, int)]
        if cand:
            heart = max(cand, key=lambda k: (cnt[k], -y1[k]))
            why = 'f'
        elif cnt:
            for k in cnt:
                miss[label[k][0]] += 1
        nt = d.get('nt', '')
        mt = re.search(r'\((.*)\)', nt)
        if heart < 0 and mt:
            t = town.get(norm(mt.group(1)))
            if t and len(t) == 1:
                heart, why = next(iter(t)), 't'
        # épocas seguidas no clube atual até 2026/27
        sen = [r for r in rows if r not in youth]
        k, y = 0, JOGO0 - ANO0
        seasons = collections.defaultdict(set)
        for r in sen:
            g = club_id(r[2], r[1])
            if g is not None:
                seasons[r[0]].add(parent[g])
        while parent[cid] in seasons.get(y, ()) or (y == JOGO0 - ANO0 and not seasons.get(y)):
            k += 1
            y -= 1
            if y < 100:
                break
        # épocas reais antes de 2026/27 (escalão sénior), da mais recente para a mais antiga
        epocas = []
        for r in sorted(sen, key=lambda r: -r[0]):
            if r[0] + ANO0 >= JOGO0:
                continue
            g = club_id(r[2], r[1])
            epocas.append([r[0] + ANO0, ni(name_of[g] if g is not None else r[2]), r[4], r[5],
                           g if g is not None else -1])
        gname = next(x[2] for x in roster[cid] if x[1] == idx)
        out.append([cid, gname, P[idx][2] if isinstance(P[idx][2], str) else '', heart, why, k, d.get('nc', ''),
                    mt.group(1) if mt else (nt or ''), form, epocas])
        stats[why or '-'] += 1
    OUT.write_text(json.dumps({'c': names, 'j': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    reais = sum(1 for i in where if i < len(P))
    print(f'{len(team_game)} equipas ligadas, {len(link)} jogadores ligados de {reais} no jogo')
    print('coração:', dict(stats))
    print('formação em clubes que não existem no jogo (mais frequentes):', miss.most_common(40))
    porpais = collections.Counter(country[where[i]] for i in link)
    print('por país (ligados):', sorted(porpais.items()))


if __name__ == '__main__':
    main()
