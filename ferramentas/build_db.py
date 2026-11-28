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

missing = [c["name"] for c in gclubs if c["id"] not in rosters and c["id"] not in clubinfo]
data = {"gk": GK_KEYS, "fp": FP_KEYS, "players": players,
        "rosters": {str(k): v for k, v in rosters.items()}, "renames": {str(k): v for k, v in renames.items()},
        "extra": extra, "info": {str(k): v for k, v in clubinfo.items()}, "ranking": ranking, "literal": literal, "parents": {str(k): v for k, v in parents.items()},
        "referees": [[a["pais"], a["nome"]] for a in d["arbitros"]], "version": d["versao"]}
OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding="utf-8")
print("ok clubs", len(idmap), "players", len(players), "game clubs sem dados:", missing, "bytes", OUT.stat().st_size)
