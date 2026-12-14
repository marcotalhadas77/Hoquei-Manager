"""V6.60 · Onde se formaram os jogadores (zerozero.pt, hóquei em patins).

Percorre devagar (≈ 1 página a cada 2 s) as competições seniores de cada país no zerozero, as equipas e as fichas
dos jogadores, e guarda só o que interessa (nada de páginas inteiras) em `base/formacao/zerozero_formacao.json`:
  equipas  {id: [nome, país]}
  plantel  {id equipa: [[id jogador, nome, idade, nacionalidade]]}
  jogadores {id: {n: nome, b: nascimento, nat, nt: naturalidade, h: [[época, id equipa, equipa, escalão, J, G]]}}
Pode ser interrompido e recomeçado: o que já foi lido fica no ficheiro.

Uso:  python -I ferramentas/formacao_baixar.py [fase]      fase = equipas | plantel | jogadores | tudo (omissão)
      python -I ferramentas/formacao_baixar.py jogador <id>  (só uma ficha, para testar)"""
import html
import json
import pathlib
import random
import re
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'base' / 'formacao' / 'zerozero_formacao.json'
BASE = 'https://www.zerozero.pt'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
ESPERA = (1.6, 2.4)

# país no zerozero (escalao.php?mod=8&pais=N) → país no jogo
PAISES = {1: 'Portugal', 12: 'Espanha', 18: 'Itália', 14: 'França', 212: 'Suíça', 2: 'Alemanha', 16: 'Inglaterra',
          6: 'Brasil', 135: 'Angola', 129: 'Chile', 21: 'México'}
JOVENS = re.compile(r'sub-?\d|juniores|juvenis|iniciados|infantis|benjamins|escolares|feminin|veteran|master|minis|'
                    r'bambis|u-?1\d|u-?2\d|women|femen|female|pre-escolar|futsal|ladies|damen|donne', re.I)


def get(path):
    time.sleep(random.uniform(*ESPERA))
    for tent in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={'User-Agent': UA, 'Accept-Language': 'pt-PT,pt;q=0.9'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:  # noqa: BLE001
            print('  erro', path, e, flush=True)
            time.sleep(15 * (tent + 1))
    return ''


def txt(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def load():
    if OUT.exists():
        return json.loads(OUT.read_text(encoding='utf-8'))
    return {'edicoes': {}, 'equipas': {}, 'plantel': {}, 'jogadores': {}}


def save(S):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(S, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    tmp.replace(OUT)


# ---------- fase 1: competições e equipas ----------
def fase_equipas(S):
    for pz, pais in PAISES.items():
        if str(pz) in S['edicoes']:
            continue
        h = get(f'/escalao.php?mod=8&pais={pz}')
        eds = []
        for m in re.finditer(r'href="(/edicao/([a-z0-9\-]+)/(\d+))"', h):
            if JOVENS.search(m.group(2)):
                continue
            if m.group(1) not in eds:
                eds.append(m.group(1))
        print(pais, len(eds), 'edições', flush=True)
        for e in eds:
            p = get(e + '/equipas')
            n = 0
            for m in re.finditer(r'aria-label="([^"]*)" href="/equipa/[a-z0-9\-]+/(\d+)"', p):
                if m.group(2) not in S['equipas']:
                    S['equipas'][m.group(2)] = [html.unescape(m.group(1)).strip(), pais]
                    n += 1
            for m in re.finditer(r'href="/equipa/[a-z0-9\-]+/(\d+)">\s*<div class="names">\s*<span class="first_name"[^>]*>([^<]*)<', p):
                if m.group(1) not in S['equipas']:
                    S['equipas'][m.group(1)] = [html.unescape(m.group(2)).strip(), pais]
                    n += 1
            print('  ', e, '+', n, flush=True)
        S['edicoes'][str(pz)] = eds
        save(S)


FUTEBOL = {'2', '3', '5', '13', '17', '19', '35'}   # menu de futebol que aparece em todas as páginas


def fase_extra(S):
    """Páginas principais das edições (há países cuja página «equipas» não lista nada)."""
    for pz, pais in PAISES.items():
        if pais in ('Portugal', 'Espanha', 'Itália'):
            continue
        for e in S['edicoes'].get(str(pz), []):
            p = get(e)
            n = 0
            for m in re.finditer(r'href="/equipa/[a-z0-9\-]+/(\d+)', p):
                t = m.group(1)
                if t in FUTEBOL or t in S['equipas']:
                    continue
                S['equipas'][t] = ['', pais]
                n += 1
            print(pais, e, '+', n, flush=True)
        save(S)


# ---------- fase 2: plantéis ----------
def plantel(h):
    i = h.find('id="team_squad"')
    if i < 0:
        return []
    seg = h[i:i + 80000]
    k = seg.find('card-data__footer')
    if k > 0:
        seg = seg[:k]
    out = []
    for b in seg.split('<div class="staff">')[1:]:
        m = re.search(r'href="/jogador/[a-z0-9\-]+/(\d+)[^"]*">([^<]*)</a>', b)
        if not m:
            continue
        nat = re.search(r'<a title="([^"]*)" href="/pais/', b)
        age = re.search(r'<span>(\d+) anos</span>', b)
        out.append([m.group(1), html.unescape(m.group(2)).strip(), int(age.group(1)) if age else None,
                    html.unescape(nat.group(1)) if nat else ''])
    return out


def fase_plantel(S, so=None):
    ids = so or list(S['equipas'])
    for n, tid in enumerate(ids):
        if tid in S['plantel']:
            continue
        h = get(f'/equipa/x/{tid}')
        t = re.search(r'<title>(.*?)</title>', h, re.S)
        if t:
            S['equipas'].setdefault(tid, ['', ''])
            S['equipas'][tid].append(txt(t.group(1)).split(' - ')[0])
        S['plantel'][tid] = plantel(h)
        print(f'{n + 1}/{len(ids)}', tid, S['equipas'][tid][0], len(S['plantel'][tid]), flush=True)
        if n % 10 == 9:
            save(S)
    save(S)


# ---------- fase 3: fichas dos jogadores ----------
def ficha(h):
    d = {}
    m = re.search(r'Nome</span>\s*<span class="card-data__value">([^<]*)<', h)
    if m:
        d['nc'] = txt(m.group(1))
    m = re.search(r'Data de Nascimento</span>\s*<span class="card-data__value">(\d{4}-\d{2}-\d{2})', h)
    if m:
        d['b'] = m.group(1)
    m = re.search(r'Nacionalidade</span>.*?<div class="text">([^<]*)</div>', h, re.S)
    if m:
        d['nat'] = txt(m.group(1))
    m = re.search(r'\(Naturalidade\)</span>.*?<div class="text">([^<]*)</div>', h, re.S)
    if m:
        d['nt'] = txt(m.group(1))
    m = re.search(r'Posi\w+o</span>\s*<span class="card-data__values">\s*<span class="card-data__value">([^<]*)<', h)
    if m:
        d['pos'] = txt(m.group(1))
    hist = []
    for m in re.finditer(r"<tr onclick=\"document\.location='/jogador/[^']*tpstats=club&epoca_id=(\d+)&equipa_id=(\d+)';\">(.*?)</tr>", h, re.S):
        row = m.group(3)
        a = re.search(r'<a href="/equipa/[^"]*"[^>]*>([^<]*)</a>', row)
        sub = re.search(r'<span>\s*\[([^\]]*)\]</span>', row)
        tds = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        nums = [txt(x) for x in tds[-2:]] if len(tds) >= 2 else ['', '']
        num = [int(x) if x.isdigit() else None for x in nums]
        hist.append([int(m.group(1)), int(m.group(2)), html.unescape(a.group(1)).strip() if a else '',
                     sub.group(1) if sub else '', num[0], num[1]])
    d['h'] = hist
    return d


def fase_jogadores(S, so=None):
    ids = so
    if ids is None:
        ids = []
        for pl in S['plantel'].values():
            for p in pl:
                if p[0] not in ids:
                    ids.append(p[0])
        # internacionais de todas as seleções (Argentina, Colômbia, Japão, EUA… não têm plantéis de clubes no zerozero)
        intl = ROOT / 'base' / 'selecoes' / 'zerozero_internacionalizacoes.txt'
        for ln in intl.read_text(encoding='utf-8').splitlines():
            m = re.match(r'(\d+)\|', ln)
            if m and m.group(1) not in ids:
                ids.append(m.group(1))
    falta = [i for i in ids if i not in S['jogadores']]
    print(len(ids), 'jogadores,', len(falta), 'por ler', flush=True)
    for n, pid in enumerate(falta):
        h = get(f'/jogador/x/{pid}')
        if not h:
            continue
        d = ficha(h)
        S['jogadores'][pid] = d
        print(f'{n + 1}/{len(falta)}', pid, d.get('nc', '?'), len(d.get('h', [])), flush=True)
        if n % 20 == 19:
            save(S)
    save(S)


if __name__ == '__main__':
    S = load()
    fase = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
    if fase == 'jogador':
        print(json.dumps(ficha(get('/jogador/x/' + sys.argv[2])), ensure_ascii=False))
        sys.exit()
    if fase in ('equipas', 'tudo'):
        fase_equipas(S)
    if fase == 'extra':
        fase_extra(S)
        fase_plantel(S)
        fase_jogadores(S)
    if fase in ('plantel', 'tudo'):
        fase_plantel(S)
    if fase in ('jogadores', 'tudo'):
        fase_jogadores(S)
    print('fim', len(S['equipas']), 'equipas', len(S['plantel']), 'plantéis', len(S['jogadores']), 'jogadores')
