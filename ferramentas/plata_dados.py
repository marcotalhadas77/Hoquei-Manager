"""OK Liga Plata e OK Liga Bronce (Espanha): junta os dados reais da RFEP e estima o que o site não tem.

Lê   base/plata/rfep_plata_2026-27.txt e base/plata/rfep_bronce_2026-27.txt (recolhidos do site da federação)
     base/hoquei_2026-27_v9.json (para tirar das equipas B quem já está na equipa A)
Grava base/plata/plata_bronce.json (clubes + jogadores no formato da base v9, com nível estimado)

Estimativas (o site só tem nome, nascimento, nacionalidade, jogos, golos, assistências e guarda-redes):
- força do clube = pontos por jogo na classificação de 04/12/2026 (0 a 1);
- nível (0-20) = base da divisão + força do clube + lugar do jogador no plantel (jogos, golos, assistências) + idade;
  base da divisão igual às divisões portuguesas parecidas (Plata ≈ 2.ª Divisão, Bronce ≈ 3.ª Divisão);
- potencial pela idade; salário, valor, orçamento, lotação e ranking pela mesma escala das divisões portuguesas.
"""
import json, pathlib, hashlib, re, sys, unicodedata
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
PL = ROOT / 'base' / 'plata'

# Classificação a 04/12/2026 (pontos, jogos) — site da RFEP
STAND = {
 # Plata Norte
 3712:(24,8),3689:(21,8),3733:(16,9),3669:(14,9),3718:(14,9),3698:(12,9),3729:(12,9),3703:(11,8),3715:(11,9),
 3674:(10,9),3676:(9,9),3713:(9,8),3672:(6,9),3682:(5,9),
 # Plata Sul
 3746:(19,9),3759:(18,9),3725:(18,9),3730:(17,9),3699:(15,9),3721:(14,9),3727:(14,9),3685:(13,9),3678:(13,9),
 3768:(12,9),3697:(11,9),3683:(10,9),3734:(7,9),3706:(0,9),
 # Bronce Norte
 3744:(20,9),3770:(18,9),3755:(18,9),3742:(17,8),3714:(14,8),3679:(12,8),3748:(12,8),3719:(11,9),3731:(10,8),
 3723:(8,8),3691:(6,8),3673:(5,8),3695:(0,8),
 # Bronce Sul
 3694:(19,8),3750:(17,9),3705:(16,7),3764:(13,8),3749:(13,9),3700:(12,8),3757:(12,8),3724:(11,7),3717:(8,7),
 3763:(8,8),3735:(8,8),3739:(8,8),3767:(0,9),
}
# Nome no jogo, equipa A (se for equipa B) e cidade
NAMES = {
 3669:('GEIEG',None,'Girona'),3672:('RC Jolaseta',None,'Getxo'),3674:('Acordes',None,'Ordes'),
 3676:('Oviedo Roller',None,'Oviedo'),3682:('Lubiáns',None,'Ferrol'),3689:('FC Barcelona B','FC Barcelona','Barcelona'),
 3698:('Dominicos HC',None,'A Coruña'),3703:('CP Tordera',None,'Tordera'),3712:('Reus Deportiu B','Reus Deportiu','Reus'),
 3713:('CDM Hockey Patines',None,'A Coruña'),3715:('CP Congrés',None,'Barcelona'),3718:('CH Olot',None,'Olot'),
 3729:('CH Vila-seca',None,'Vila-seca'),3733:('PHC Sant Cugat',None,'Sant Cugat del Vallès'),
 3678:('CH Palafrugell',None,'Palafrugell'),3683:('Sporting Alcoi',None,'Alcoi'),3685:('CE Noia B','CE Noia',"Sant Sadurní d'Anoia"),
 3697:('Igualada HC B','Igualada HC','Igualada'),3699:('RCD Espanyol',None,'Barcelona'),3706:('CP Vilanova',None,'Vilanova i la Geltrú'),
 3721:('CH Mollerussa',None,'Mollerussa'),3725:('CH Mataró',None,'Mataró'),3727:('CP Vic',None,'Vic'),
 3730:('HC Sant Just',None,'Sant Just Desvern'),3734:('CP Alcobendas',None,'Alcobendas'),3746:('Cerdanyola CH',None,'Cerdanyola del Vallès'),
 3759:('CP Manlleu',None,'Manlleu'),3768:('CE Vendrell',None,'El Vendrell'),
 3744:('HC Liceo B','HC Liceo','A Coruña'),3770:('Iruña HP',None,'Pamplona'),3755:('CP Mieres',None,'Mieres'),
 3742:('CH Oleiros',None,'Oleiros'),3714:('CDM Hockey Patines B','CDM Hockey Patines','A Coruña'),3679:('Traviesas HC',None,'Vigo'),
 3748:('CD Urdaneta',None,''),3719:('Telecable HC',None,'Gijón'),3731:('Patinalón',None,''),
 3723:('Oviedo Booling',None,'Oviedo'),3691:('CH Compostela',None,'Santiago de Compostela'),3673:('Acordes B','Acordes','Ordes'),
 3695:('HC Borbolla',None,'A Coruña'),
 3694:('CP Las Rozas',None,'Las Rozas'),3750:('CP Alcorcón',None,'Alcorcón'),3705:('CP Alhambra Cájar',None,'Cájar'),
 3764:('CD Alameda de Osuna',None,'Madrid'),3749:('CHP Aluche',None,'Madrid'),3700:('CPP Raspeig',None,'Sant Vicent del Raspeig'),
 3757:('Coslada RH',None,'Coslada'),3724:('CD Santa María del Pilar',None,'Madrid'),3717:('PAS Alcoi B','PAS Alcoi','Alcoi'),
 3763:('CPI Sevilla',None,'Sevilla'),3735:('CP Alcobendas B','CP Alcobendas','Alcobendas'),
 3739:('Rivas Las Lagunas B','Rivas Las Lagunas','Rivas-Vaciamadrid'),3767:('HC Cocentaina',None,'Cocentaina'),
}
# Pavilhões já na base v9 (mesma lotação que a equipa A)
SHARED = {'RIAZOR':5000,'PALAU D\'ESPORTS DE REUS':2500,'ATENEU':2500,'LES COMES':1500,'FRANCISCO LAPORTA':1000}
# Nome curto (nome + 1.º apelido) quando a regra automática falha (tirado do perfil do site)
SHORT = {4954:'ALBERT QUEROL',7837:'POL FERRER',7963:'JAIME CASALS',13616:'IGNACIO RODRIGO',13774:'IGNACIO SAENZ',
 15974:'PABLO TERRÓN',18614:'HODEI ZUÑIGA',18829:'IÑIGO GULLON',18832:'ALVARO GULLON',19076:'MARCOS VIEITES',
 19840:'MAURO RABITI',20106:'DANIEL ARQUERO',21289:'DAVID ARQUERO',22257:'OIHAN SAENZ',23130:'EMILIO SÁNCHEZ',
 24123:'DIEGO MARTINEZ',27469:'MAURICIO LUCERO',27516:'VITOR FERNANDES',30176:'JAIME LÓPEZ',35259:'TIMOTHE PITEL',
 35286:'SEBASTIAN PASCUAL',35324:'PABLO GRASSI',35329:'MATIAS MACCARRONE',35338:'MATTIA TAITI',35611:'OSCAR LEON',
 35827:'MARTI SORIA'}
NAT = {'ES':'Espanha','ITALIANA':'Itália','ARGENTINA':'Argentina','ANDORRANA':'Andorra','FRANCESA':'França',
       'CHILENA':'Chile','PORTUGUESA':'Portugal','COLOMBIANA':'Colômbia'}
PART = {'DE','DEL','LA','LAS','LOS','Y','DA','DI','VAN','VON'}
DIV = {'P':dict(base=10.9,lo=3.0,hi=16.0,league='OK Liga Plata'),'B':dict(base=8.3,lo=2.0,hi=13.5,league='OK Liga Bronce')}
TODAY = date(2026, 9, 1)


def h(*k):  # número fixo entre 0 e 1 a partir de um texto (sempre o mesmo em cada construção)
    return int(hashlib.md5('|'.join(map(str, k)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def tok(s):
    return set(unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper().replace('-', ' ').split())


def title(s):
    out = []
    for w in s.split():
        lw = w.lower()
        out.append(lw if w in PART and out else '-'.join(x[:1].upper() + x[1:] for x in lw.split('-')))
    return ' '.join(out).replace("D´", "d'")


def short(pid, full):
    if pid in SHORT: return title(SHORT[pid])
    t = full.split()
    if len(t) <= 2: return title(full)
    i = len(t) - 2
    while i > 1 and t[i - 1] in PART: i -= 1
    sur = []
    for w in t[i:]:
        sur.append(w)
        if w not in PART: break
    return title(t[0] + ' ' + ' '.join(sur))


def load(path, div):
    clubs = []; cur = None; pav = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('# '): continue
        if line.startswith('@'):
            i, v = line[1:].split('|', 1); pav[int(i)] = v; continue
        if line.startswith('#'):
            f = line[1:].split('|')
            cur = dict(rid=int(f[0]), zone=f[1], site=f[2], coaches=[c for c in f[3].split(';') if c] if len(f) > 3 else [],
                       div=div, players=[]); clubs.append(cur); continue
        f = line.split('|')
        if any(p['rid'] == int(f[0]) for p in cur['players']): continue
        cur['players'].append(dict(rid=int(f[0]), full=f[1], nat=f[2], born=f[3], gp=int(f[4] or 0), g=int(f[5] or 0),
                                   a=int(f[6] or 0), gk=f[7] == 'GR'))
    for c in clubs: c['pavilion'] = re.sub(r'\s*\([^)]*\)\s*$', '', pav.get(c['rid'], '')).strip()
    return clubs


def main():
    clubs = load(PL / 'rfep_plata_2026-27.txt', 'P') + load(PL / 'rfep_bronce_2026-27.txt', 'B')
    v9 = json.loads((ROOT / 'base' / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
    v9name = {c['id']: c['nome'] for c in v9['clubes']}
    v9roster = {}
    for p in v9['jogadores']: v9roster.setdefault(v9name.get(p['clube']), []).append(tok(p['nome']))
    byname = {NAMES[c['rid']][0]: c for c in clubs}
    out_clubs, out_players, dropped = [], [], []
    for c in clubs:
        name, parent, city = NAMES[c['rid']]
        pts, gp = STAND[c['rid']]; t = pts / (3 * gp) if gp else 0
        d = DIV[c['div']]
        # quem já joga na equipa A fica na A
        if parent:
            a_roster = [tok(p['full']) for p in byname[parent]['players']] if parent in byname else v9roster.get(parent, [])
            keep = []
            for p in c['players']:
                pt = tok(p['full'])
                if any(s <= pt for s in a_roster): dropped.append(f"{p['full']} ({name} → fica no {parent})")
                else: keep.append(p)
            c['players'] = keep
        pav = c['pavilion']; lot = next((v for k, v in SHARED.items() if k in pav.upper()), None)
        if lot is None: lot = (500 + round(t * 700, -2)) if c['div'] == 'P' else (200 + round(t * 400, -2))
        budget = (45000 + t * 65000) if c['div'] == 'P' else (8000 + t * 22000)
        if parent: budget *= .7
        rank = (1850 + t * 350) if c['div'] == 'P' else (1350 + t * 450)
        out_clubs.append(dict(rfep=c['rid'], nome=name, site=c['site'], liga=d['league'] + (' · Norte' if c['zone'] == 'N' else ' · Sul'),
                              pais='Espanha', clube_mae=parent, cidade=city, pavilhao=title(pav), lotacao=int(lot), fundacao=None,
                              pontos_ranking=int(round(rank)), orcamento=int(round(budget, -3)), forca=round(t, 2),
                              treinadores=[title(x) for x in c['coaches']], pts=pts, jogos=gp))
        # lugar de cada jogador no plantel
        ps = c['players']; maxgp = max([p['gp'] for p in ps] + [1])
        field = [p for p in ps if not p['gk']]
        for p in ps:
            part = p['gp'] / maxgp
            p['score'] = part if p['gk'] else .55 * part + .45 * min(1, (p['g'] + .6 * p['a']) / max(p['gp'], 1) / 1.5)
        order = sorted(ps, key=lambda p: -p['score'])
        gpg = sorted(field, key=lambda p: -(p['g'] / max(p['gp'], 1)))
        fwd = {p['rid'] for p in gpg[:round(len(gpg) * .45)]}
        for i, p in enumerate(order):
            r = 1 - i / max(len(order) - 1, 1)
            if not p['gp']: r = 0
            by = int(p['born'][-4:]) if p['born'] else None
            age = (TODAY.year - by - (1 if (int(p['born'][3:5]), int(p['born'][:2])) > (TODAY.month, TODAY.day) else 0)) if by else 22
            ap = -1.5 if age < 18 else -.7 if age < 20 else -.5 if age > 34 else 0
            ca = d['base'] + (t - .5) * 4 + (r - .5) * 5 + ap + (h(p['rid'], 'ca') - .5) * .8 - (.5 if not p['gp'] else 0)
            ca = round(max(d['lo'], min(d['hi'], ca)), 1)
            grow = 4.5 if age <= 17 else 3.5 if age <= 19 else 2.5 if age <= 21 else 1.5 if age <= 23 else .5 if age <= 26 else 0
            pa = round(min(19, ca + grow + (h(p['rid'], 'pa') - .3) * 1.4 if grow else ca), 1)
            sal = (3.0 if c['div'] == 'P' else 1.2) * ca * ca * (.6 if parent else 1)
            sal = int(round(sal / 10) * 10)
            val = int(round(35 * ((ca + pa) / 2) ** 2.4 / 500) * 500)
            born = f"{p['born'][-4:]}-{p['born'][3:5]}-{p['born'][:2]}" if p['born'] else f"{TODAY.year - 22}-07-01"
            out_players.append(dict(rfep=p['rid'], clube=name, nome=short(p['rid'], p['full']), nome_completo=title(p['full']),
                                    posicao='Guarda-redes' if p['gk'] else 'Avançado' if p['rid'] in fwd else 'Defesa/Médio',
                                    nascimento=born, nascimento_estimado=not p['born'], idade=age,
                                    nacionalidade=NAT.get(p['nat'], p['nat'].title()), ca=ca, pa=pa, salario=sal, valor=val,
                                    contrato_ate=f"{2027 + (h(p['rid'], 'ct') > .45)}-06-30", jogos=p['gp'], golos=p['g'], assist=p['a']))
    res = dict(fonte='RFEP hockeypatines.fep.es, recolhido 04-05/12/2026', clubes=out_clubs, jogadores=out_players, ficam_na_A=dropped)
    (PL / 'plata_bronce.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(out_clubs), 'clubes,', len(out_players), 'jogadores;', len(dropped), 'ficam na equipa A')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
