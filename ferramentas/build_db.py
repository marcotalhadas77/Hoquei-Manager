"""Converte hoquei_2026-27_v9.json para o formato compacto usado pelo jogo (V3.55)."""
import json, sys, pathlib

SRC = pathlib.Path(sys.argv[1]); GAME = pathlib.Path(sys.argv[2]); OUT = pathlib.Path(sys.argv[3])
d = json.loads(SRC.read_text(encoding="utf-8"))
g = json.loads(GAME.read_text(encoding="utf-8"))
gclubs = g["clubs"]; leagues = g["leagues"]
byname = {c["name"]: c for c in gclubs}

ALIAS = {
 'Sporting':'Sporting CP','Riba d´Ave':'Riba d’Ave HC','Candelária':'Candelária SC',
 'CE Lleida':'Club Esportiu Lleida Llista Blava','CE Noia':'Club Esportiu Noia','CH Caldes':'Club Hoquei Caldes',
 'CH Lloret':'Club Hoquei Lloret','CP Calafell':'Club Patí Calafell','CP Vilafranca':'Club Patí Vilafranca',
 'CP Voltregà':'Club Patí Voltregà','HC Liceo':'Hockey Club Liceo','Igualada HC':'Igualada Hoquei Club',
 'PAS Alcoi':'Patín Alcodiam Salesiano','Rivas Las Lagunas':'Club Patines Rivas Las Lagunas',
 'SHUM Maçanet':'Secció Hoquei Unió Maçanetenca',
 'CS Noisy Le Grand':'Noisy-le-Grand','Dinan Quévert HC':'Dinan Quévert','Poiré Roller':'Le Poiré Roller',
 'SPRS Ploufragan':'Stade Ploufragan','HC Forte dei Marmi':'Hockey Forte','Dusseldorf-Nord':'TuS Düsseldorf-Nord',
 'Ely & Chesterton':'Ely & Chesterton United','King´s Lynn RHC':'King’s Lynn RHC','Famalicense':'Famalicense AC',
 'Sporting B':'Sporting CP B','Riba d´Ave B':'Riba d’Ave HC B','Vilafranquense':'UD Vilafranquense',
 'Clube Português':'Clube Português do Recife','Portuguesa':'Portuguesa de Desportos','Santos':'Santos FC',
 'Sport':'Sport Recife','Teresópolis HC':'Casa de Portugal de Teresópolis','Moçâmedes e Benfica':'Benfica de Moçâmedes',
 'A. Talleres':'Andes Talleres','Arg. Juniors':'Argentinos Juniors','Geba Bs As':'GEBA','Huracan':'CA Huracán',
 'Impsa':'IMPSA','Olimpia':'Olimpia PC','Valenciano':'Centro Valenciano','CPC':'Concepción PC',
}
# Clubes argentinos novos ocupam o lugar dos que não existem na base nova (os do jogo não tinham jogadores).
REPLACE = {'Altos':'Estudiantil Porteño','B. Rivadavia':'Palmira','Bancaria':'Club Prado','Lomas':'Glaciar Patín Club',
           'Murialdo':'Club Fénix','San Martín':'Recreativo BC','Social':'Huracán de Tres Arroyos'}
NEW_ID = len(gclubs)  # AFP Giovinazzo entra no fim
ROLE = {'Guarda-redes':'GR','Defesa/Médio':'DefesaMedio','Avançado':'Avancado'}
GK_KEYS = ['Patinagem','Velocidade','Agilidade','Resistência','Força','Decisão','Concentração','Disciplina','Liderança',
           'Reflexos','Colocação','Jogo de joelheiras','1 contra 1','Defesa de livres/penáltis','Reposição','Comunicação']
FP_KEYS = ['Patinagem','Velocidade','Aceleração','Agilidade','Resistência','Força','Condução','Drible','Passe','Remate',
           'Livres diretos','Desarme','Marcação','Antecipação','Visão de jogo','Posicionamento','Decisão','Concentração',
           'Disciplina','Liderança','Trabalho de equipa']

idmap = {}; renames = {}; extra = []
for c in d["clubes"]:
    n = c["nome"]
    if n in byname: gid = byname[n]["id"]
    elif n in ALIAS: gid = byname[ALIAS[n]]["id"]
    elif n in REPLACE: gid = byname[REPLACE[n]]["id"]; renames[gid] = n
    elif n == 'AFP Giovinazzo':
        gid = NEW_ID; extra.append({"name": n, "country": 4, "group": leagues.index('Serie A1'), "seed": 13, "geo": 5, "roster": []})
    else: raise SystemExit("clube sem correspondência: " + n)
    lg = c["liga"].replace('Superliga Argentina', 'Campeonato Argentino')
    gl = leagues[gclubs[gid]["group"]] if gid < len(gclubs) else 'Serie A1'
    if lg != gl: raise SystemExit(f"liga diferente {n}: {lg} vs {gl}")
    if gid in idmap.values(): raise SystemExit("duplicado " + n)
    idmap[c["id"]] = gid

# --- Redistribuição dos atributos (V3.57) ---
# Os atributos originais são quase planos (desvio ~1,8) e os melhores jogadores têm quase tudo a 20.
# Cada atributo passa a ser: média alvo pelo nível + perfil da posição + perfil próprio do jogador + variação.
import hashlib
TEMPLATE = {
 'Guarda-redes': {'Reflexos':3,'Colocação':2.5,'1 contra 1':2,'Jogo de joelheiras':2,'Defesa de livres/penáltis':1.5,
   'Concentração':1.5,'Agilidade':1,'Comunicação':.5,'Decisão':.5,'Reposição':0,'Força':0,'Disciplina':0,
   'Resistência':-.5,'Liderança':-.5,'Patinagem':-1,'Velocidade':-2},
 'Defesa/Médio': {'Marcação':3,'Desarme':3,'Posicionamento':2.5,'Antecipação':1.5,'Passe':1.5,'Visão de jogo':1,
   'Trabalho de equipa':1,'Concentração':1,'Força':1,'Resistência':.5,'Patinagem':.5,'Decisão':.5,'Velocidade':0,
   'Agilidade':0,'Disciplina':0,'Liderança':0,'Aceleração':-.5,'Condução':-.5,'Drible':-1.5,'Remate':-2,'Livres diretos':-2},
 'Avançado': {'Remate':3,'Drible':2.5,'Condução':2,'Aceleração':2,'Livres diretos':1.5,'Velocidade':1.5,'Agilidade':1,
   'Patinagem':1,'Antecipação':.5,'Decisão':.5,'Passe':0,'Visão de jogo':0,'Resistência':0,'Trabalho de equipa':0,
   'Força':-.5,'Concentração':-.5,'Disciplina':-.5,'Liderança':-.5,'Posicionamento':-1.5,'Desarme':-2.5,'Marcação':-3},
}
def hnoise(*parts):
    h = hashlib.md5('|'.join(map(str, parts)).encode()).digest()
    return (h[0] / 255 + h[1] / 255) - 1  # -1..1, centrada
def redistribute(j, keys):
    raw = [j["atributos"][k] for k in keys]
    mean = sum(raw) / len(raw)
    ca = j["ca"]; age = j["idade"] or 25
    R = ca * .83 + .6                            # nível reescalado (19,8 -> 17,0)
    target = 1.2 + R * .82                      # 19,8 -> 16,3 ; 10 -> 9,0 ; 2 -> 3,1
    tpl = TEMPLATE[j["posicao"]]
    vals = []
    for k, r in zip(keys, raw):
        v = tpl.get(k, 0) + (r - mean) * 1.25 + hnoise(j["id"], k) * 1.6
        if k == 'Liderança': v += max(-2, min(2.5, (age - 25) * .25))
        if k in ('Velocidade', 'Aceleração', 'Resistência') and age >= 31: v -= (age - 30) * .3
        vals.append(v)
    shift = target - sum(vals) / len(vals)
    out = []
    for v in vals:
        x = v + shift
        if x > 15: x = 15 + (x - 15) * .55          # teto suave: poucos 19/20
        out.append(max(1, min(20, round(x))))
    return out

rosters = {}; players = []
for j in d["jogadores"]:
    gid = idmap[j["clube"]]
    gk = j["posicao"] == 'Guarda-redes'
    keys = GK_KEYS if gk else FP_KEYS
    attrs = redistribute(j, keys)
    k = len(players)
    players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                    j["numero"], 1 if j["mao"] == 'Esquerda' else 0, j["valor"], j["salario"], attrs,
                    [idmap[b] for b in j.get("clube_b") or [] if b in idmap], j["idade"]])
    rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
for gid, r in rosters.items():  # GR primeiro, depois pela ordem do número
    r.sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))

clubinfo = {}
for c in d["clubes"]:
    gid = idmap[c["id"]]
    clubinfo[gid] = [c["cidade"], c["pavilhao"], c["lotacao"], c["fundacao"], c["pontos_ranking"], c["orcamento"]]

ranking = {}; literal = {}; parents = {}
allnew = {c["nome"] for c in d["clubes"]}
for c in d["clubes"]:
    gid = idmap[c["id"]]
    ranking[c["nome"]] = c["pontos_ranking"]
    if gid < len(gclubs) and gid not in renames and gclubs[gid]["name"] != c["nome"]:
        literal[gclubs[gid]["name"]] = c["nome"]
    if c["clube_mae"]: parents[gid] = idmap[c["clube_mae"]]
oldnames = {x["name"] for x in gclubs}
for old, new in literal.items():
    if new in oldnames and new not in literal: raise SystemExit("colisão " + new)

# --- V5.56 · OK Liga Plata e OK Liga Bronce (Espanha; RFEP 2026/27, `ferramentas/plata_dados.py`) ---
# Grupos 23–26 = 'OK Liga Plata · Norte/Sul', 'OK Liga Bronce · Norte/Sul' (acrescentados à lista `leagues` pelo patch v556).
PB_FILE = SRC.parent / 'plata' / 'plata_bronce.json'
if PB_FILE.exists():
    pb = json.loads(PB_FILE.read_text(encoding="utf-8"))
    PB_GROUP = {'OK Liga Plata · Norte': 23, 'OK Liga Plata · Sul': 24, 'OK Liga Bronce · Norte': 25, 'OK Liga Bronce · Sul': 26}
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    pb_gid = {}
    for c in pb["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube da Plata/Bronce já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 1, "group": PB_GROUP[c["liga"]], "seed": 0, "geo": 5, "roster": []})
        pb_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"] or None, c["pavilhao"] or None, c["lotacao"], c["fundacao"], c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for c in pb["clubes"]:
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[pb_gid[c["nome"]]] = gid_by_name[c["clube_mae"]]
    def pb_attrs(seed, pos):
        return {k: 10 for k in (GK_KEYS if pos == 'Guarda-redes' else FP_KEYS)}
    def pb_player(j, club):
        gid = pb_gid[club]; gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "PB" + str(j.get("rfep", j["nome"])), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": pb_attrs(j["nome"], j["posicao"])}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    for j in pb["jogadores"]: pb_player(j, j["clube"])
    # Equipas B com um só guarda-redes recebem um guarda-redes jovem gerado (decisão do utilizador, 05/12/2026).
    NOMES = ['Pau','Marc','Pol','Àlex','Hugo','Iker','Martín','Adrián','Unai','Mateo','Nil','Biel','Lucas','Daniel','Javier']
    APEL = ['García','Martínez','Fernández','López','Sánchez','Pérez','Gómez','Ruiz','Díaz','Moreno','Álvarez','Romero','Navarro','Torres','Vidal']
    for c in pb["clubes"]:
        gid = pb_gid[c["nome"]]; r = rosters.get(gid, [])
        if sum(1 for e in r if e[1] == 'GR') >= 2: continue
        cas = sorted(players[e[2]][0] for e in r) or [5.0]
        h = int(hashlib.md5(c["nome"].encode()).hexdigest(), 16)
        nome = NOMES[h % len(NOMES)] + ' ' + APEL[(h >> 8) % len(APEL)]
        ca = round(max(2.0, cas[len(cas) // 2] - 1.5), 1); pa = round(ca + 3.5, 1)
        pb_player({"rfep": 'G' + str(gid), "nome": nome, "posicao": 'Guarda-redes', "nascimento": '2008-03-15', "idade": 18,
                   "nacionalidade": 'Espanha', "ca": ca, "pa": pa, "contrato_ate": '2028-06-30',
                   "valor": int(35 * ((ca + pa) / 2) ** 2.4), "salario": max(10, int(min(players[e[2]][8] for e in r)) if r else 10)}, c["nome"])
    # números das camisolas: GR 1, 12, 13…; jogadores de pista 2–11, 14…
    for gid in pb_gid.values():
        r = rosters.get(gid, [])
        gks = iter([1, 12, 13, 30, 33, 99]); field = iter([n for n in range(2, 99) if n not in (12, 13, 30, 33)])
        for e in sorted(r, key=lambda e: (e[1] != 'GR', -players[e[2]][0])):
            players[e[2]][5] = next(gks) if e[1] == 'GR' else next(field)
        r.sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("plata/bronce:", len(pb_gid), "clubes,", sum(len(rosters.get(g, [])) for g in pb_gid.values()), "jogadores")

# --- V5.59 · Itália: Serie A1 acertada com a federação, Serie A2 e Serie B (FISR 2026/27, `ferramentas/italia_dados.py`) ---
# Grupos 27–34 = 'Serie A2 · Girone A/B', 'Serie B · Girone A…F' (acrescentados à lista `leagues` pelo patch v559).
IT_FILE = SRC.parent / 'italia' / 'italia.json'
if IT_FILE.exists():
    it = json.loads(IT_FILE.read_text(encoding="utf-8"))
    IT_GROUP = {('A2', 'A'): 27, ('A2', 'B'): 28, **{('B', g): 29 + i for i, g in enumerate('ABCDEF')}}
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    v9id = {j["id"]: k for k, j in enumerate(d["jogadores"])}       # id da base v9 → índice em `players`
    def it_tok(s):
        import unicodedata
        s = s.replace('´', "'").replace("'", ' ').replace('-', ' ')
        return set(unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper().split())
    # Giovinazzo sai da Serie A1 e passa à Serie B (Grupo F)
    gio = gid_by_name['AFP Giovinazzo']
    for e in extra:
        if e["name"] == 'AFP Giovinazzo': e["group"] = IT_GROUP[('B', 'F')]
    it_gid = {}
    for c in it["clubes"]:
        if c["nome"] == 'AFP Giovinazzo': it_gid[c["nome"]] = gio; continue
        if c["nome"] in gid_by_name: raise SystemExit("clube italiano já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 4, "group": IT_GROUP[(c["divisao"], c["grupo"])], "seed": 0, "geo": 5, "roster": []})
        it_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for c in it["clubes"]:
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[it_gid[c["nome"]]] = gid_by_name[c["clube_mae"]]
    # jogadores da base v9 que saem da A1: ficam disponíveis para a equipa B/C do mesmo clube (com os dados da base)
    family = lambda gid: parents.get(gid, gid)
    leaving = {}                                     # tokens → (índice, gid de origem)
    for a in it["a1"]:
        src = gid_by_name[a["nome"]]
        for n in a.get("saem", []):
            j = next((j for j in d["jogadores"] if j["nome"] == n and idmap[j["clube"]] == src), None)
            if j: leaving[v9id[j["id"]]] = (it_tok(j["nome"]), src, j.get("gerado", False))
    moved = set()
    def take(gid, e):
        rosters.setdefault(gid, []).append(e)
    def it_player(j, gid):
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "IT" + str(j.get("fisr", j["nome"])), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        num = int(j["numero"]) if str(j.get("numero", '')).isdigit() else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        num, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        take(gid, [j["nome"], ROLE[j["posicao"]], k])
    for j in it["jogadores"]:
        gid = gid_by_name[j["clube"]]
        tj = it_tok(j["nome"])
        hit = next((k for k, (tv, src, _) in leaving.items() if k not in moved and family(src) == family(gid) and (tv <= tj or tj <= tv)), None)
        if hit is not None:                           # jogador da base que passa à equipa B: leva os seus dados
            src = leaving[hit][1]
            e = next(e for e in rosters[src] if e[2] == hit)
            rosters[src].remove(e); take(gid, e); moved.add(hit)
            if j["posicao"] == 'Guarda-redes': e[1] = 'GR'
            continue
        it_player(j, gid)
    # Giovinazzo: saem os jogadores gerados da base que não estão na federação
    for k, (tv, src, gen) in leaving.items():
        if src == gio and gen and k not in moved:
            rosters[src] = [e for e in rosters[src] if e[2] != k]
    # equipas com poucos jogadores no site: jovens gerados até 10, com 2 guarda-redes
    NOMES = ['Matteo','Lorenzo','Andrea','Francesco','Alessandro','Leonardo','Riccardo','Tommaso','Gabriele','Edoardo','Pietro','Filippo','Nicolò','Samuele','Davide']
    APEL = ['Rossi','Bianchi','Ferrari','Colombo','Ricci','Marino','Greco','Bruno','Gallo','Conti','Costa','Mancini','Lombardi','Moretti','Barbieri','Fontana','Santoro','Rinaldi']
    for c in it["clubes"]:
        gid = it_gid[c["nome"]]; r = rosters.setdefault(gid, [])
        cas = sorted(players[e[2]][0] for e in r) or [5.0]
        names = {e[0] for e in r}
        i = 0
        while sum(1 for e in r if e[1] == 'GR') < 2 or len(r) < 10:
            needgk = sum(1 for e in r if e[1] == 'GR') < 2
            h = int(hashlib.md5((c["nome"] + str(i)).encode()).hexdigest(), 16); i += 1
            nome = NOMES[h % len(NOMES)] + ' ' + APEL[(h >> 8) % len(APEL)]
            if nome in names: continue
            names.add(nome)
            ca = round(max(2.0, cas[len(cas) // 2] - 1.5), 1); pa = round(ca + 3.5, 1)
            it_player({"fisr": 'G' + str(gid) + '_' + str(i), "nome": nome, "posicao": 'Guarda-redes' if needgk else ('Avançado' if i % 2 else 'Defesa/Médio'),
                       "nascimento": '2009-0' + str(1 + h % 9) + '-15', "idade": 17, "nacionalidade": 'Itália', "ca": ca, "pa": pa,
                       "contrato_ate": '2028-06-30', "valor": int(35 * ((ca + pa) / 2) ** 2.4), "salario": 20, "numero": ''}, gid)
    # números: únicos no clube inteiro (equipa principal + B + C); 1 só para GR; os da base mantêm-se
    fams = {}
    for c in it["a1"] + it["clubes"]:
        g = gid_by_name[c["nome"]]; fams.setdefault(family(g), []).append(g)
    for top, gids in fams.items():
        used = set()
        ents = [(g, e) for g in sorted(gids, key=lambda g: g != top) for e in rosters.get(g, [])]
        for g, e in ents:                              # primeiro os que já têm número válido
            n = players[e[2]][5]
            if n and 1 <= n <= 99 and n not in used and (n != 1 or e[1] == 'GR'): used.add(n)
            else: players[e[2]][5] = 0
        for g, e in ents:
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        for g in gids: rosters.get(g, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    # árbitros italianos: os reais da federação
    d["arbitros"] = [a for a in d["arbitros"] if a["pais"] != 'Itália'] + \
        [{"pais": 'Itália', "nome": (a["nome"].split(', ', 1)[1] + ' ' + a["nome"].split(', ', 1)[0]) if ', ' in a["nome"] else a["nome"]} for a in it["arbitros"]]
    print("itália:", len(it_gid), "clubes,", sum(len(rosters.get(g, [])) for g in it_gid.values()), "jogadores,", len(moved), "da base passam à equipa B/C,",
          len(it["arbitros"]), "árbitros")

# --- V5.61 · França: Nationale 2 e Nationale 3 (Rolskanet 2026/27, `ferramentas/franca_dados.py`) ---
# Grupos 35–40 = 'Nationale 2', 'Nationale 3 · Pays de la Loire/Bretagne/Sud-Est/Nouvelle-Aquitaine/HDF/Île-de-France'
# (acrescentados à lista `leagues` pelo patch v561). A N1 Élite fica com os plantéis da base v9 + 1 jogador novo das fichas.
FR_FILE = SRC.parent / 'franca' / 'franca.json'
if FR_FILE.exists():
    fr = json.loads(FR_FILE.read_text(encoding="utf-8"))
    FR_GROUP = {('N2', '-'): 35, ('N3', 'PDL'): 36, ('N3', 'BRE'): 37, ('N3', 'SE'): 38, ('N3', 'NAO'): 39, ('N3', 'HDF'): 40}
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    fr_gid = {}
    for c in fr["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube francês já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 3, "group": FR_GROUP[(c["divisao"], c["grupo"])], "seed": 0, "geo": 5, "roster": []})
        fr_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for c in fr["clubes"]:
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[fr_gid[c["nome"]]] = gid_by_name[c["clube_mae"]]
    family = lambda gid: parents.get(gid, gid)
    def fr_player(j, gid):
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "FR" + str(j.get("rk") or j["nome"]) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        num = int(j["numero"]) if str(j.get("numero") or '').isdigit() else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        num, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    novos_n1 = 0
    for j in fr["jogadores"]:
        if j["clube"] not in gid_by_name: raise SystemExit("clube do jogador desconhecido: " + j["clube"])
        gid = gid_by_name[j["clube"]]
        if gid not in fr_gid.values(): novos_n1 += 1
        fr_player(j, gid)
    # números: únicos no clube inteiro (principal + B + C); 1 só para GR; os da base v9 (N1) mantêm-se
    fams = {}
    for g in list(fr_gid.values()) + [gid_by_name[c["nome"]] for c in fr["n1"]]:
        fams.setdefault(family(g), set()).add(g)
    for top, gids in fams.items():
        gids.add(top); used = set()
        ents = [(g, e) for g in sorted(gids, key=lambda g: (g != top, g)) for e in rosters.get(g, [])]
        for g, e in ents:
            n = players[e[2]][5]
            if n and 1 <= n <= 99 and n not in used and (n != 1 or e[1] == 'GR'): used.add(n)
            else: players[e[2]][5] = 0
        for g, e in ents:
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        for g in gids: rosters.get(g, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("frança:", len(fr_gid), "clubes,", sum(len(rosters.get(g, [])) for g in fr_gid.values()), "jogadores,", novos_n1, "novos na N1")

# --- V5.62 · Alemanha: 2. Bundesliga e Regionalliga West (DRIV 2026/27, `ferramentas/alemanha_dados.py`) ---
# Grupos 41 = '2. Bundesliga', 42 = 'Regionalliga West' (acrescentados à lista `leagues` pelo patch v562).
# A 1. Bundesliga fica com os plantéis da base v9 + os jogadores das fichas que não estão na base.
DE_FILE = SRC.parent / 'alemanha' / 'alemanha.json'
if DE_FILE.exists():
    de = json.loads(DE_FILE.read_text(encoding="utf-8"))
    DE_GROUP = {'2BL': 41, 'RL': 42}
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    de_gid = {}
    for c in de["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube alemão já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 6, "group": DE_GROUP[c["divisao"]], "seed": 0, "geo": 5, "roster": []})
        de_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for c in de["clubes"]:
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[de_gid[c["nome"]]] = gid_by_name[c["clube_mae"]]
    family = lambda gid: parents.get(gid, gid)
    novos_1 = 0
    for j in de["jogadores"]:
        if j["clube"] not in gid_by_name: raise SystemExit("clube do jogador desconhecido: " + j["clube"])
        gid = gid_by_name[j["clube"]]
        if gid not in de_gid.values(): novos_1 += 1
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "DE" + str(j.get("lic") or j["nome"]) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        num = int(j["numero"]) if str(j.get("numero") or '').isdigit() else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        num, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # números: únicos no clube inteiro (principal + B); 1 só para GR; os da base v9 (1.ª) mantêm-se
    fams = {}
    for g in list(de_gid.values()) + [gid_by_name[c["nome"]] for c in de["bl1"]]:
        fams.setdefault(family(g), set()).add(g)
    for top, gids in fams.items():
        gids.add(top); used = set()
        ents = [(g, e) for g in sorted(gids, key=lambda g: (g != top, g)) for e in rosters.get(g, [])]
        for g, e in ents:
            n = players[e[2]][5]
            if n and 1 <= n <= 99 and n not in used and (n != 1 or e[1] == 'GR'): used.add(n)
            else: players[e[2]][5] = 0
        for g, e in ents:
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        for g in gids: rosters.get(g, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("alemanha:", len(de_gid), "clubes,", sum(len(rosters.get(g, [])) for g in de_gid.values()), "jogadores,", novos_1, "novos na 1.ª")

# --- V5.63 · Chile: Liga Regular (mashockey.cl, `ferramentas/chile_dados.py`) ---
# Grupo 43 = 'Liga Regular' (acrescentado à lista `leagues` pelo patch v563). A Liga de Honor fica com os plantéis da base v9.
CL_FILE = SRC.parent / 'chile' / 'chile.json'
if CL_FILE.exists():
    cl = json.loads(CL_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    cl_gid = {}
    for c in cl["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube chileno já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 8, "group": 43, "seed": 0, "geo": 5, "roster": []})
        cl_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[gid] = gid_by_name[c["clube_mae"]]
    touched = set(cl_gid.values())
    for n, j in enumerate(cl["jogadores"]):
        if j["clube"] not in gid_by_name: raise SystemExit("clube do jogador desconhecido: " + j["clube"])
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "CL" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # números: únicos no clube inteiro (principal + B); 1 só para GR; os da base v9 mantêm-se
    for gid in sorted(touched, key=lambda g: g in parents):
        top = parents.get(gid, gid)
        gids = [top] + [g for g, pp in parents.items() if pp == top]
        used = {players[e[2]][5] for g in gids for e in rosters.get(g, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("chile:", len(cl_gid), "clubes,", sum(len(rosters.get(g, [])) for g in cl_gid.values()), "jogadores")

# --- V5.64 · Angola (Comunicados da FAP; `base/angola/angola.json`, feito à mão) ---
# Posições corrigidas (o Sagrado Coração tinha 8 guarda-redes na base v9) e jogadores reais que faltavam.
AO_FILE = SRC.parent / 'angola' / 'angola.json'
if AO_FILE.exists():
    ao = json.loads(AO_FILE.read_text(encoding="utf-8"))
    ao_gid = {c["nome"]: idmap[c["id"]] for c in d["clubes"] if c["pais"] == 'Angola'}
    fixed = 0
    for cname, moves in ao["posicoes"].items():
        gid = ao_gid[cname]
        for nome, pos in moves.items():
            e = next((e for e in rosters.get(gid, []) if e[0] == nome), None)
            if e is None: raise SystemExit("angola: jogador não encontrado: " + nome)
            jj = {"id": "AO_" + nome, "ca": players[e[2]][0], "idade": players[e[2]][11] or 25, "posicao": pos,
                  "atributos": {k: 10 for k in FP_KEYS}}
            players[e[2]][9] = redistribute(jj, FP_KEYS)
            e[1] = ROLE[pos]; fixed += 1
    for n, j in enumerate(ao["jogadores"]):
        gid = ao_gid[j["clube"]]
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        jj = {"id": "AO" + str(n) + '_' + j["nome"], "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in FP_KEYS}}
        used = {players[e[2]][5] for e in rosters.get(gid, [])}
        num = next(x for x in range(2, 99) if x not in used and x not in (12, 13, 30, 33))
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        num, 0, j["valor"], j["salario"], redistribute(jj, FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # jogadores da seleção (Mundial 2026) que estavam sem nacionalidade na base; datas de nascimento corrigidas
    by_name = {}
    for gid, r in rosters.items():
        for e in r: by_name.setdefault(e[0], []).append(e[2])
    nat = 0
    for nome in ao.get("nacionalidade_angola", []):
        ks = by_name.get(nome, [])
        if len(ks) != 1: raise SystemExit("angola: nome ambíguo ou em falta: " + nome)
        if players[ks[0]][3] != 'Angola': players[ks[0]][3] = 'Angola'; nat += 1
    for nome, nasc in ao.get("nascimento", {}).items():
        ks = [k for k in by_name.get(nome, []) if players[k][3] == 'Angola']
        if len(ks) != 1: raise SystemExit("angola: nome ambíguo ou em falta: " + nome)
        players[ks[0]][2] = nasc
    for gid in ao_gid.values():
        rosters.get(gid, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("angola:", fixed, "posições corrigidas,", len(ao["jogadores"]), "jogador(es) novo(s),", nat, "nacionalidades")

# --- V5.66 · Inglaterra: ligas regionais (2.ª divisão) e plantéis acertados (England Roller Hockey; `ferramentas/inglaterra_dados.py`) ---
# Grupos 44–46 = Northern / Eastern / South Eastern Counties (acrescentados à lista `leagues` pelo patch v566).
EN_FILE = SRC.parent / 'inglaterra' / 'inglaterra.json'
if EN_FILE.exists():
    en = json.loads(EN_FILE.read_text(encoding="utf-8"))
    EN_G = {'N': 44, 'E': 45, 'SE': 46}
    gid_by_name = {x["name"]: x["id"] for x in gclubs}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    en_pl = {c["nome"]: idmap[c["id"]] for c in d["clubes"] if c["pais"] == 'Inglaterra'}
    en_gid = {}
    for c in en["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube inglês já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 7, "group": EN_G[c["regiao"]], "seed": 0, "geo": 5, "roster": []})
        en_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[gid] = gid_by_name[c["clube_mae"]]
            pi = clubinfo.get(parents[gid]) or [None] * 6
            clubinfo[gid] = [pi[0], pi[1], pi[2], None, c["pontos_ranking"], c["orcamento"]]
        else:
            clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    # posições acertadas pelas fichas dos jogos (atributos refeitos para a posição nova)
    fixed = 0
    for m in en["posicoes"]:
        gid = en_pl[m["clube"]]
        e = next((e for e in rosters.get(gid, []) if e[0] == m["nome"]), None)
        if e is None: raise SystemExit("inglaterra: jogador não encontrado: " + m["nome"])
        gk = m["posicao"] == 'Guarda-redes'
        jj = {"id": "EN_" + m["nome"], "ca": players[e[2]][0], "idade": players[e[2]][11] or 25, "posicao": m["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        players[e[2]][9] = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        e[1] = ROLE[m["posicao"]]; fixed += 1
    touched = set(en_gid.values())
    for n, j in enumerate(en["jogadores"]):
        if j["clube"] not in gid_by_name: raise SystemExit("clube do jogador desconhecido: " + j["clube"])
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "EN" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        attrs = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        num = j["numero"] if isinstance(j["numero"], int) and 1 <= j["numero"] <= 99 and (j["numero"] != 1 or gk) else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        num, left, j["valor"], j["salario"], attrs, [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # seleção da Grã-Bretanha: data de nascimento e nível (World Skate)
    by_name = {}
    for gid, r in rosters.items():
        for e in r: by_name.setdefault(e[0], []).append(e[2])
    for nome, nasc in en.get("nascimento", {}).items():
        ks = by_name.get(nome, [])
        if len(ks) != 1: raise SystemExit("inglaterra: nome ambíguo ou em falta: " + nome)
        players[ks[0]][2] = nasc
    for nome, ca in en.get("nivel", {}).items():
        ks = by_name.get(nome, [])
        if len(ks) != 1: raise SystemExit("inglaterra: nome ambíguo ou em falta: " + nome)
        p = players[ks[0]]
        p[0] = ca; p[1] = max(p[1], ca)
        gid = next(g for g, r in rosters.items() for e in r if e[2] == ks[0])
        e = next(e for e in rosters[gid] if e[2] == ks[0])
        gk = e[1] == 'GR'
        jj = {"id": "ENL_" + nome, "ca": ca, "idade": p[11] or 25, "posicao": 'Guarda-redes' if gk else 'Defesa/Médio',
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        p[9] = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        p[8] = max(p[8], int(round(.5 * ca * ca / 10) * 10)); p[7] = max(p[7], int(round(30 * ca ** 2.4 / 500) * 500))
    # números: únicos no clube inteiro (principal + B); 1 só para GR; repetidos passam a um número livre
    for top in sorted({parents.get(g, g) for g in touched | set(en_pl.values())}):
        gids = [top] + [g for g, pp in parents.items() if pp == top]
        used = set()
        for g in gids:
            for e in rosters.get(g, []):
                n = players[e[2]][5]
                if n and n not in used and (n != 1 or e[1] == 'GR'): used.add(n)
                else: players[e[2]][5] = 0
        for g in gids:
            for e in rosters.get(g, []):
                if players[e[2]][5]: continue
                pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
                n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
                players[e[2]][5] = n; used.add(n)
            rosters.get(g, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("inglaterra:", len(en_gid), "clubes novos,", len(en["jogadores"]), "jogadores novos,", fixed, "posições corrigidas")

# --- V5.67 · Brasil: plantéis acertados pelas súmulas do Brasileiro 2026 (CSB; `ferramentas/brasil_dados.py`) ---
BR_FILE = SRC.parent / 'brasil' / 'brasil.json'
if BR_FILE.exists():
    br = json.loads(BR_FILE.read_text(encoding="utf-8"))
    br_gid = {c["nome"]: idmap[c["id"]] for c in d["clubes"] if c["pais"] == 'Brasil'}
    fixed = 0
    for m in br["posicoes"]:
        gid = br_gid[m["clube"]]
        e = next((e for e in rosters.get(gid, []) if e[0] == m["nome"]), None)
        if e is None: raise SystemExit("brasil: jogador não encontrado: " + m["nome"])
        gk = m["posicao"] == 'Guarda-redes'
        jj = {"id": "BR_" + m["nome"], "ca": players[e[2]][0], "idade": players[e[2]][11] or 25, "posicao": m["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        players[e[2]][9] = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        e[1] = ROLE[m["posicao"]]; fixed += 1
    for cname, nums in br["numeros"].items():
        gid = br_gid[cname]
        for nome, n in nums.items():
            e = next((e for e in rosters.get(gid, []) if e[0] == nome), None)
            if e is None: raise SystemExit("brasil: jogador não encontrado: " + nome)
            players[e[2]][5] = n
    for n, j in enumerate(br["jogadores"]):
        gid = br_gid[j["clube"]]
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "BR" + str(n) + '_' + j["nome"], "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .5 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        j["numero"], left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # números únicos no clube: os reais das súmulas mandam; os jovens que chocam passam a um número livre
    real = {(br_gid[c], nm) for c, nums in br["numeros"].items() for nm in nums} | {(br_gid[j["clube"]], j["nome"]) for j in br["jogadores"] if j["numero"]}
    for gid in br_gid.values():
        r = rosters.get(gid, [])
        used = {players[e[2]][5] for e in r if (gid, e[0]) in real}
        for e in r:
            if (gid, e[0]) in real: continue
            n = players[e[2]][5]
            if n and n not in used and (n != 1 or e[1] == 'GR'): used.add(n); continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        r.sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("brasil:", fixed, "posições corrigidas,", len(br["jogadores"]), "jogadores novos")

# --- V5.69 · Argentina: Serie A1 e A2 de San Juan, Liga de Mendoza e Liga de Buenos Aires (`ferramentas/argentina_dados.py`) ---
# Grupos: 2 = 'Serie A1 de San Juan' (o antigo «Campeonato Argentino»), 47 = Serie A2 de San Juan, 48 = Liga de Mendoza,
# 49 = Liga de Buenos Aires (acrescentados pelo patch v569). Os 20 clubes da base v9 mudam de grupo por `regroup`
# (aplicado pelo jogo antes de fazer os grupos iniciais); os 20 novos entram no fim da lista.
regroup = {}
AR_FILE = SRC.parent / 'argentina' / 'argentina.json'
if AR_FILE.exists():
    ar = json.loads(AR_FILE.read_text(encoding="utf-8"))
    AR_G = {'A1': 2, 'A2': 47, 'MZ': 48, 'BA': 49}
    AR_OLD = {'Social': 'A2', 'A. Talleres': 'MZ', 'San Martín': 'MZ', 'Impsa': 'MZ', 'Casa de Italia': 'MZ', 'Murialdo': 'MZ',
              'B. Rivadavia': 'MZ', 'River Plate': 'BA', 'Geba Bs As': 'BA', 'Arg. Juniors': 'BA', 'Huracan': 'BA'}
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}   # «Palmira» era o nome antigo do B. Rivadavia
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    for c in d["clubes"]:
        if c["pais"] != 'Argentina': continue
        lg = AR_OLD.get(c["nome"], 'A1')
        if AR_G[lg] != 2: regroup[idmap[c["id"]]] = AR_G[lg]
    ar_gid = {}
    for c in ar["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube argentino já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 2, "group": AR_G[c["liga"]], "seed": 0, "geo": 5, "roster": []})
        ar_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
        if c["clube_mae"]:
            if c["clube_mae"] not in gid_by_name: raise SystemExit("clube principal desconhecido: " + c["clube_mae"])
            parents[gid] = gid_by_name[c["clube_mae"]]
    touched = set(ar_gid.values())
    for n, j in enumerate(ar["jogadores"]):
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "AR" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # números únicos no clube inteiro (UVT + UVT Sub-23); 1 só para GR
    for gid in sorted(touched, key=lambda g: g in parents):
        top = parents.get(gid, gid)
        gids = [top] + [g for g, pp in parents.items() if pp == top]
        used = {players[e[2]][5] for g in gids for e in rosters.get(g, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("argentina:", len(ar_gid), "clubes novos,", len(regroup), "mudam de grupo,", len(ar["jogadores"]), "jogadores")

# --- V5.70 · Japão: St. Paul (Japan League) e os 4 clubes do Oeste (grupo 50 'Liga do Oeste', acrescentado pelo patch v570);
# jogadores reais dos prémios da federação; 5 jogadores inventados da base v9 trocados pelos reais (`ferramentas/japao_dados.py`) ---
JP_FILE = SRC.parent / 'japao' / 'japao.json'
if JP_FILE.exists():
    jp = json.loads(JP_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    jp_gid = {}
    for c in jp["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube japonês já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 14, "group": c["grupo"], "seed": 0, "geo": 5, "roster": []})
        jp_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    touched = set(jp_gid.values())
    for t in jp["trocas"]:
        gid = gid_by_name[t["clube"]]; touched.add(gid)
        e = next((e for e in rosters.get(gid, []) if e[0] == t["de"]), None)
        if e is None: raise SystemExit("japão: jogador não encontrado: " + t["de"])
        gk = t["posicao"] == 'Guarda-redes'
        jj = {"id": "JPT_" + t["nome"], "ca": t["ca"], "idade": t["idade"], "posicao": t["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        p = players[e[2]]
        p[0], p[1], p[2], p[3], p[7], p[8], p[11] = t["ca"], t["pa"], t["nascimento"], t["nacionalidade"], t["valor"], t["salario"], t["idade"]
        p[9] = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        e[0] = t["nome"]; e[1] = ROLE[t["posicao"]]
    for n, j in enumerate(jp["jogadores"]):
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "JP" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    for gid in touched:
        used = {players[e[2]][5] for e in rosters.get(gid, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("japão:", len(jp_gid), "clubes novos,", len(jp["jogadores"]), "jogadores novos,", len(jp["trocas"]), "trocas")

# --- V5.71 · Colômbia: Huracanes e Manizales HC (grupo 19, Nacional Interclubes por paradas, patch v571); marcadores reais
# das estatísticas da federação (2025) no lugar de jogadores inventados e cidades dos 8 clubes da base (`ferramentas/colombia_dados.py`) ---
CO_FILE = SRC.parent / 'colombia' / 'colombia.json'
if CO_FILE.exists():
    co = json.loads(CO_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    co_gid = {}
    for c in co["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube colombiano já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 11, "group": c["grupo"], "seed": 0, "geo": 5, "roster": []})
        co_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for n, (city, _, _) in co["cidades"].items():
        gid = gid_by_name[n]
        if gid in clubinfo and not clubinfo[gid][0]: clubinfo[gid][0] = city
    touched = set(co_gid.values())
    for t in co["trocas"]:
        gid = gid_by_name[t["clube"]]; touched.add(gid)
        e = next((e for e in rosters.get(gid, []) if e[0] == t["de"]), None)
        if e is None: raise SystemExit("colômbia: jogador não encontrado: " + t["de"])
        gk = t["posicao"] == 'Guarda-redes'
        jj = {"id": "COT_" + t["nome"], "ca": t["ca"], "idade": t["idade"], "posicao": t["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        p = players[e[2]]
        p[0], p[1], p[2], p[3], p[7], p[8], p[11] = t["ca"], t["pa"], t["nascimento"], t["nacionalidade"], t["valor"], t["salario"], t["idade"]
        p[9] = redistribute(jj, GK_KEYS if gk else FP_KEYS)
        e[0] = t["nome"]; e[1] = ROLE[t["posicao"]]
    for n, j in enumerate(co["jogadores"]):
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "CO" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    for gid in touched:
        used = {players[e[2]][5] for e in rosters.get(gid, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("colômbia:", len(co_gid), "clubes novos,", len(co["jogadores"]), "jogadores novos,", len(co["trocas"]), "trocas")

# --- V5.72 · México: Cuervos entra na Liga Mexicana (grupo 20, 8 clubes, patch v572); Andrik González de Rosas no Pee Wees;
# idades e nacionalidade dos jogadores da seleção; nível mais alto do Pee Wees (`ferramentas/mexico_dados.py`) ---
MX_FILE = SRC.parent / 'mexico' / 'mexico.json'
if MX_FILE.exists():
    mx = json.loads(MX_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    mx_gid = {}
    for c in mx["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube mexicano já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 12, "group": c["grupo"], "seed": 0, "geo": 5, "roster": []})
        mx_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for a in mx["acertos"]:
        e = next((e for e in rosters.get(gid_by_name[a["clube"]], []) if e[0] == a["nome"]), None)
        if e is None: raise SystemExit("méxico: jogador não encontrado: " + a["nome"])
        p = players[e[2]]
        if "nacionalidade" in a: p[3] = a["nacionalidade"]
        if "idade" in a: p[2], p[11] = a["nascimento"], a["idade"]
        if "pa" in a: p[1], p[7] = a["pa"], a["valor"]
        if "ca" in a:   # nível novo: atributos refeitos a partir dos da base (mesmo perfil)
            j = next(j for j in d["jogadores"] if j["nome"] == a["nome"] and idmap[j["clube"]] == gid_by_name[a["clube"]])
            p[0], p[8] = a["ca"], a["salario"]
            p[9] = redistribute(dict(j, ca=a["ca"], idade=p[11]), GK_KEYS if e[1] == 'GR' else FP_KEYS)
    touched = set(mx_gid.values())
    for n, j in enumerate(mx["jogadores"]):
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "MX" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    for gid in touched:
        used = {players[e[2]][5] for e in rosters.get(gid, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("méxico:", len(mx_gid), "clube novo,", len(mx["jogadores"]), "jogadores novos,", len(mx["acertos"]), "acertos")

# --- V5.73 · Estados Unidos: Bedford Bandits entra no grupo 21 (Nacional USARS, patch v573); jogadores reais da lista pública
# da federação; idade e nível novos do Crusaders e do Boyertown Phantoms; cidades dos clubes (`ferramentas/eua_dados.py`) ---
US_FILE = SRC.parent / 'eua' / 'eua.json'
if US_FILE.exists():
    mx = json.loads(US_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    mx_gid = {}
    for c in mx["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube dos EUA já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 13, "group": c["grupo"], "seed": 0, "geo": 5, "roster": []})
        mx_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for nome, (cid, _lat, _lng) in mx["cidades"].items():
        gid = gid_by_name[nome]
        if gid in clubinfo: clubinfo[gid][0] = clubinfo[gid][0] or cid
        else: clubinfo[gid] = [cid, None, None, None, ranking.get(nome), None]
    for a in mx["acertos"]:
        e = next((e for e in rosters.get(gid_by_name[a["clube"]], []) if e[0] == a["nome"]), None)
        if e is None: raise SystemExit("eua: jogador não encontrado: " + a["nome"])
        p = players[e[2]]
        if "nacionalidade" in a: p[3] = a["nacionalidade"]
        if "idade" in a: p[2], p[11] = a["nascimento"], a["idade"]
        if "pa" in a: p[1], p[7] = a["pa"], a["valor"]
        if "ca" in a:   # nível novo: atributos refeitos a partir dos da base (mesmo perfil)
            j = next(j for j in d["jogadores"] if j["nome"] == a["nome"] and idmap[j["clube"]] == gid_by_name[a["clube"]])
            p[0], p[8] = a["ca"], a["salario"]
            p[9] = redistribute(dict(j, ca=a["ca"], idade=p[11]), GK_KEYS if e[1] == 'GR' else FP_KEYS)
    touched = set(mx_gid.values())
    for n, j in enumerate(mx["jogadores"]):
        gid = gid_by_name[j["clube"]]; touched.add(gid)
        if any(e[0] == j["nome"] for e in rosters.get(gid, [])): raise SystemExit("jogador repetido: " + j["nome"])
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "US" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        0, left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    for gid in touched:
        used = {players[e[2]][5] for e in rosters.get(gid, []) if players[e[2]][5]}
        for e in rosters.get(gid, []):
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        rosters[gid].sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("eua:", len(mx_gid), "clube novo,", len(mx["jogadores"]), "jogadores novos,", len(mx["acertos"]), "acertos")

# --- V5.74 · Suíça: NLB (grupo 51, patch v574) com os jogadores reais das fichas da federação; acentos e cidade
# acertados na liga principal (`ferramentas/suica_dados.py`) ---
SW_FILE = SRC.parent / 'suica' / 'suica.json'
if SW_FILE.exists():
    sw = json.loads(SW_FILE.read_text(encoding="utf-8"))
    gid_by_name = {x["name"]: x["id"] for x in gclubs if x["id"] not in renames and x["name"] not in literal}
    for c in d["clubes"]: gid_by_name[c["nome"]] = idmap[c["id"]]
    for i, e in enumerate(extra): gid_by_name[e["name"]] = len(gclubs) + i
    sw_gid = {}
    for c in sw["clubes"]:
        if c["nome"] in gid_by_name: raise SystemExit("clube suíço já existe: " + c["nome"])
        gid = len(gclubs) + len(extra)
        extra.append({"name": c["nome"], "country": 5, "group": c["grupo"], "seed": 0, "geo": 5, "roster": []})
        sw_gid[c["nome"]] = gid; gid_by_name[c["nome"]] = gid
        clubinfo[gid] = [c["cidade"], c["pavilhao"] or None, c["lotacao"], None, c["pontos_ranking"], c["orcamento"]]
        ranking[c["nome"]] = c["pontos_ranking"]
    for c in sw["clubes"]:
        if c["clube_mae"]: parents[sw_gid[c["nome"]]] = gid_by_name[c["clube_mae"]]
    for nome, cid in sw["cidades"].items():
        gid = gid_by_name[nome]
        if gid in clubinfo: clubinfo[gid][0] = cid
        else: clubinfo[gid] = [cid, None, None, None, ranking.get(nome), None]
    for club, old, new in sw["renomear"]:
        e = next((e for e in rosters.get(gid_by_name[club], []) if e[0] == old), None)
        if e is None: raise SystemExit("suíça: jogador não encontrado: " + old)
        e[0] = new
    for n, j in enumerate(sw["jogadores"]):
        gid = sw_gid[j["clube"]]
        gk = j["posicao"] == 'Guarda-redes'
        jj = {"id": "SW" + str(n) + '_' + str(gid), "ca": j["ca"], "idade": j["idade"], "posicao": j["posicao"],
              "atributos": {k: 10 for k in (GK_KEYS if gk else FP_KEYS)}}
        left = 1 if hnoise('mao', jj["id"]) > .45 else 0
        k = len(players)
        players.append([j["ca"], j["pa"], j["nascimento"], j["nacionalidade"], int(j["contrato_ate"][:4]),
                        j["numero"], left, j["valor"], j["salario"], redistribute(jj, GK_KEYS if gk else FP_KEYS), [], j["idade"]])
        rosters.setdefault(gid, []).append([j["nome"], ROLE[j["posicao"]], k])
    # números únicos no clube inteiro (Wolfurt + Wolfurt B); os da liga principal mantêm-se
    for gid in sw_gid.values():
        top = parents.get(gid, gid); gids = [top] + [g for g in sw_gid.values() if parents.get(g, g) == top and g != top]
        if gid != gids[-1]: continue
        used = set()
        ents = [(g, e) for g in gids for e in rosters.get(g, [])]
        for g, e in ents:
            n = players[e[2]][5]
            if n and 1 <= n <= 99 and n not in used and (n != 1 or e[1] == 'GR'): used.add(n)
            else: players[e[2]][5] = 0
        for g, e in ents:
            if players[e[2]][5]: continue
            pool = [1, 12, 13, 30, 33, 99] if e[1] == 'GR' else [n for n in range(2, 99) if n not in (12, 13, 30, 33)]
            n = next((n for n in pool if n not in used), next(n for n in range(2, 100) if n not in used))
            players[e[2]][5] = n; used.add(n)
        for g in gids: rosters.get(g, []).sort(key=lambda e: (e[1] != 'GR', players[e[2]][5]))
    print("suíça:", len(sw_gid), "clubes novos,", len(sw["jogadores"]), "jogadores novos,", len(sw["renomear"]), "nomes acertados")

missing = [c["name"] for c in gclubs if c["id"] not in rosters and c["id"] not in clubinfo]
data = {"gk": GK_KEYS, "fp": FP_KEYS, "players": players,
        "rosters": {str(k): v for k, v in rosters.items()}, "renames": {str(k): v for k, v in renames.items()},
        "extra": extra, "info": {str(k): v for k, v in clubinfo.items()}, "ranking": ranking, "literal": literal, "regroup": {str(k): v for k, v in regroup.items()}, "parents": {str(k): v for k, v in parents.items()},
        "referees": [[a["pais"], a["nome"]] for a in d["arbitros"]], "version": d["versao"]}
OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding="utf-8")
print("ok clubs", len(idmap), "players", len(players), "game clubs sem dados:", missing, "bytes", OUT.stat().st_size)
