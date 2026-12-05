"""Descarrega da England Roller Hockey (erhms-api, a mesma fonte do site englandrollerhockey.org)
as provas séniores masculinas de 2025/26 e 2026/27: clubes, emblemas, pavilhões dos jogos
e estatísticas dos jogadores por clube (jogos, golos, cartões).

Uso: python ferramentas/inglaterra_baixar.py
Grava base/inglaterra/erh_dados.json e os emblemas originais em base/inglaterra/emblemas_site/.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

A = 'https://erhms-api.azurewebsites.net/api/'
SEASONS = {'2026-27': '71c5964a-ada7-41e5-672c-08de835a6d13',
           '2025-26': '6ea7cc82-7d71-4cce-dc72-08dda9f985e7'}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'base', 'inglaterra')
LOGOS = os.path.join(OUT, 'emblemas_site')


def get(path, raw=False):
    url = path if path.startswith('http') else A + path
    url = urllib.parse.quote(url, safe=':/?=&%')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (HoqueiManager)'})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as f:
                data = f.read()
            return data if raw else json.loads(data.decode('utf-8'))
        except Exception as e:  # rede instável: tenta outra vez
            if tentativa == 2:
                raise
            time.sleep(2)


def main():
    os.makedirs(LOGOS, exist_ok=True)
    dados = {'fonte': 'englandrollerhockey.org (erhms-api)', 'lido': time.strftime('%d/%m/%Y'),
             'provas': [], 'clubes': {}, 'jogadores': []}
    for sn, sid in SEASONS.items():
        for c in get('competition/season/' + sid):
            if c.get('grade') != 'SNR' or c.get('femaleOnly') or 'Female' in c['name']:
                continue
            full = get('competition/' + c['id'])
            clubs = [x['club'] for x in full.get('competitionClubs') or []]
            prova = {'epoca': sn, 'id': c['id'], 'nome': c['name'], 'curto': c.get('shortName'),
                     'organizador': c.get('organiser'), 'tipo': c.get('competitionType'),
                     'divisao': c.get('division'), 'clubes': [k['name'] for k in clubs], 'jogos': []}
            try:
                for f in get('competition/%s/fixtures' % c['id']):
                    if f.get('isBye'):
                        continue
                    m = f.get('match') or {}
                    v = f.get('venue') or {}
                    jogo = [(f.get('homeClub') or {}).get('name'), (f.get('awayClub') or {}).get('name'),
                            m.get('homeTeamScore'), m.get('awayTeamScore'), v.get('name'), v.get('city')]
                    prova['jogos'].append(jogo)
                    # ficha do jogo: número, guarda-redes, escalão e género de cada jogador (só jogos com ficha)
                    if f.get('matchId'):
                        try:
                            md = get('match/' + f['matchId'])
                        except Exception:
                            md = None
                        fichas = []
                        for side in ('homeTeam', 'awayTeam'):
                            t = (md or {}).get(side) or {}
                            for x in t.get('players') or []:
                                p = x.get('player') or {}
                                fichas.append([t.get('name'), p.get('name'), x.get('number'), x.get('role'),
                                               p.get('registeredGrade'), p.get('gender'), bool(p.get('optOutPublicDisplay')), p.get('id')])
                        if fichas:
                            jogo.append(fichas)
            except Exception as e:
                print('  sem jogos:', c['name'], e)
            dados['provas'].append(prova)
            print(sn, c['name'], len(clubs), 'clubes', len(prova['jogos']), 'jogos')
            for k in clubs:
                info = dados['clubes'].setdefault(k['name'], {'id': k['id'], 'emblema': k.get('logo')})
                if k.get('logo'):
                    info['emblema'] = k['logo']
                try:
                    stats = get('competition/%s/clubs/%s/player-stats' % (c['id'], k['id']))
                except Exception as e:
                    print('  sem jogadores:', k['name'], e)
                    continue
                for p in stats:
                    dados['jogadores'].append({'epoca': sn, 'prova': c.get('shortName') or c['name'], 'clube': k['name'],
                                               'nome': p.get('displayName'), 'id': p.get('id'),
                                               'jogos': p.get('gamesPlayed'), 'golos': p.get('goals'),
                                               'amarelos': p.get('warnings'), 'azuis': p.get('blueCards'),
                                               'vermelhos': p.get('redCards')})
    for nome, info in dados['clubes'].items():
        url = info.get('emblema')
        if not url:
            continue
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or '.png'
        fich = re.sub(r'[\\/:*?"<>|]', '', nome) + ext.lower()
        try:
            with open(os.path.join(LOGOS, fich), 'wb') as f:
                f.write(get(url, raw=True))
            info['ficheiro'] = fich
        except Exception as e:
            print('  emblema falhou:', nome, e)
    with open(os.path.join(OUT, 'erh_dados.json'), 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    print('OK ·', len(dados['provas']), 'provas ·', len(dados['clubes']), 'clubes ·', len(dados['jogadores']), 'linhas de jogadores')


if __name__ == '__main__':
    sys.exit(main())
