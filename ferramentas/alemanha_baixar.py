"""Alemanha: descarrega da plataforma da federação (DRIV, spielplan.rollhockey.de → service.liga.rollhockey.de/xml)
os calendários e as fichas dos jogos acabados de 2026/27 e 2025/26 e grava base/alemanha/driv_jogos.json.

Uso: python ferramentas/alemanha_baixar.py
Cada jogo: liga, n.º, data, casa, fora, resultado, prolongamento/penáltis, local, fase; nas fichas: jogadores (licença,
número, nome, GR, capitão), equipa técnica, árbitros, público, golos (quem, minuto), cartões.
"""
import json, pathlib, sys, time, urllib.request, xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'base' / 'alemanha' / 'driv_jogos.json'
SVC = 'https://service.liga.rollhockey.de/xml/'
# saison 30 = 2026/27, 29 = 2025/26 (ids das provas na página «Spielpläne» de cada época)
LIGAS = {30: {643: '1BL', 599: '2BL', 667: '1BL PO', 668: '1BL Platz', 665: '2BL F4', 663: 'Supercup', 664: 'Pokal', 657: 'RL West',
              619: 'RL West F4', 625: 'Friends League'},
         29: {407: '1BL', 384: '2BL', 431: '1BL PO', 429: '2BL F4', 427: 'Supercup', 428: 'Pokal', 421: 'RL West', 404: 'RL West F4'}}


def get(url):
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            return urllib.request.urlopen(req, timeout=40).read().decode('utf-8-sig')
        except Exception:
            if k == 2: raise
            time.sleep(2)


def t(e, k):
    return (e.findtext(k) or '').strip()


def people(node, gk=False):
    out = []
    for s in (node.findall('spieler') if node is not None else []):
        out.append(dict(lic=t(s, 'AufstellungSpielerLizenznummer'), num=t(s, 'AufstellungNr'), nome=t(s, 'aufstellungSpieler'),
                        apelido=t(s, 'aufstellungSpielerNachname'), proprio=t(s, 'aufstellungSpielerVorname'),
                        gr=gk, cap=t(s, 'aufstellungSpielerRole') == 'C'))
    return out


def sheet(saison, nr):
    r = ET.fromstring(get(f'{SVC}matchblatt.aspx?spielnr={nr}&saisonid={saison}')).find('matchprotokoll')
    if r is None: return None
    side = {}
    for k in ('heim', 'gast'):
        a = r.find('aufstellung' + k)
        side[k] = dict(jogadores=people(a.find('aufstellungTorhueter') if a is not None else None, True) +
                       people(a.find('aufstellungSpieler') if a is not None else None),
                       staff=[[p['apelido'], p['proprio']] for p in people(a.find('aufstellungCoach') if a is not None else None) +
                              people(a.find('aufstellungFunktionaere') if a is not None else None)])
    goals = [dict(casa=t(g, 'torheim') == '1', min=t(g, 'torzeit'), quem=t(g, 'torspieler'), ass=t(g, 'torassist1'))
             for g in r.findall('tore/tor')]
    cards = [dict(casa=t(g, 'strafeheim') == '1', min=t(g, 'strafezeit'), quem=t(g, 'strafespieler'), tipo=t(g, 'strafencode'))
             for g in r.findall('strafen/strafe')]
    return dict(publico=t(r, 'zuschauer'), arbitros=[x for x in (t(r, 'schiedsrichter1'), t(r, 'schiedsrichter2')) if x],
                casa=side['heim'], fora=side['gast'], golos=goals, cartoes=cards)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    have = {(g['epoca'], g['nr']): g for g in old.get('jogos', []) if g.get('ficha') and old.get('v') == 2}
    games = []
    for saison, ligas in LIGAS.items():
        for lid, name in ligas.items():
            root = ET.fromstring(get(f'{SVC}spielplan.aspx?id={lid}&typ=liga&list=all'))
            n = 0
            for s in root.findall('Spiel'):
                g = dict(epoca=saison, liga=name, liga_id=lid, nr=t(s, 'spielnr'), data=t(s, 'datum'), casa=t(s, 'heim'), fora=t(s, 'gast'),
                         casa_id=t(s, 'heimid'), fora_id=t(s, 'gastid'), resultado=t(s, 'resultat'), prol=t(s, 'nachVerlaengerung') == '1',
                         pen=t(s, 'nachPenalty') == '1', local=t(s, 'spielort'), jogado=t(s, 'gespielt') == '1', forfait=t(s, 'forfait') == '1')
                if g['jogado'] and not g['forfait']:
                    prev = have.get((saison, g['nr']))
                    if prev: g['ficha'] = prev['ficha']
                    else:
                        try: g['ficha'] = sheet(saison, g['nr']); time.sleep(.3)
                        except Exception as e: print('  ficha falhou', saison, g['nr'], e)
                games.append(g); n += 1
            print(saison, lid, name, n, 'jogos')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(v=2, fonte='DRIV spielplan.rollhockey.de (service.liga.rollhockey.de/xml), recolhido 05/12/2026', jogos=games),
                              ensure_ascii=False, indent=0), encoding='utf-8')
    print('gravado', OUT, len(games), 'jogos,', sum(1 for g in games if g.get('ficha')), 'fichas')


if __name__ == '__main__':
    main()
