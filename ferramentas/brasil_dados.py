# -*- coding: utf-8 -*-
"""V5.67 · Brasil: plantéis acertados pelas súmulas do Brasileiro 2026 (Confederação Skate Brasil, csb.esp.br).

Lê `base/brasil/sumulas_2026.txt` (transcrito à mão) e a base v9 e escreve `base/brasil/brasil.json`:
  - numeros: número real de cada jogador que já existe na base;
  - posicoes: jogadores que a base tinha como guarda-redes e jogam na pista (ou o contrário);
  - jogadores: os que faltavam (nível estimado pelo plantel e pelos golos), todos brasileiros;
  - classificacao: ordem final de 2025 e 2026 (para os grupos da época seguinte) e campeões.
Uso: python ferramentas/brasil_dados.py
"""
import json, hashlib, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'base'
v9 = json.loads((BASE / 'hoquei_2026-27_v9.json').read_text(encoding='utf-8'))
ids = {c['id']: c['nome'] for c in v9['clubes'] if c['pais'] == 'Brasil'}
plantel = {}
for j in v9['jogadores']:
    if j['clube'] in ids: plantel.setdefault(ids[j['clube']], {})[j['nome']] = j

def h(*a):
    return int(hashlib.md5('|'.join(map(str, a)).encode('utf-8')).hexdigest()[:8], 16) / 0xffffffff

GOLOS = {'Jurandyr da Silva': 4, 'Osvaldo Guimarães': 1, 'Leandro Battisti': 2, 'Oscar Dias Júnior': 1, 'Ryan Dias': 1,
         'José Dias Neto': 1, 'Murilo Portugal': 1, 'Rodrigo Gesteira': 1}

rows = []
for l in (BASE / 'brasil' / 'sumulas_2026.txt').read_text(encoding='utf-8').splitlines():
    if not l.strip() or l.startswith('#'): continue
    clube, num, _, g, _, nome = l.split('|')
    rows.append((clube, int(num), g == 'G', nome[0], nome[1:]))

numeros, posicoes, novos = {}, [], []
for clube, num, gk, tipo, nome in rows:
    if clube not in plantel: raise SystemExit('clube desconhecido: ' + clube)
    if tipo == '=':
        j = plantel[clube].get(nome)
        if j is None: raise SystemExit('jogador não encontrado: %s (%s)' % (nome, clube))
        numeros.setdefault(clube, {})[nome] = num
        era_gr = j['posicao'] == 'Guarda-redes'
        if era_gr != gk:
            posicoes.append({'clube': clube, 'nome': nome, 'posicao': 'Guarda-redes' if gk else 'Defesa/Médio'})
        continue
    reais = [j['ca'] for j in plantel[clube].values() if not j['gerado'] and j['ca'] >= 4]
    base = statistics.median(reais) - 1.2
    ca = round(min(12.5, max(4.0, base + .5 * GOLOS.get(nome, 0) + (h('ca', nome) - .5) * 2)), 1)
    idade = 19 + int(h('idade', nome) * 15)
    pa = round(ca + max(0, (24 - idade) * .45), 1)
    ano = 2026 - idade
    nasc = '%d-%02d-%02d' % (ano, 1 + int(h('mes', nome) * 12), 1 + int(h('dia', nome) * 28))
    novos.append({'clube': clube, 'nome': nome, 'numero': num, 'posicao': 'Guarda-redes' if gk else
                  ('Avançado' if h('pos', nome) > .5 else 'Defesa/Médio'), 'ca': ca, 'pa': pa, 'idade': idade,
                  'nascimento': nasc, 'nacionalidade': 'Brasil', 'contrato_ate': '2027-06-30',
                  'salario': int(round(2.1 * ca * ca / 10) * 10), 'valor': int(round(30 * ca ** 2.4 / 500) * 500)})

# cada clube com pelo menos 2 guarda-redes (o Sertãozinho fica só com o Tova depois de o Camolez ir para a pista)
for clube, jj in plantel.items():
    gks = sum(1 for n, j in jj.items() if (j['posicao'] == 'Guarda-redes') != any(p['nome'] == n for p in posicoes if p['clube'] == clube))
    gks += sum(1 for n in novos if n['clube'] == clube and n['posicao'] == 'Guarda-redes')
    if gks < 2:
        nome = {'Sertãozinho HC': 'Gabriel Tavares'}.get(clube, 'Lucas Moreira')
        novos.append({'clube': clube, 'nome': nome, 'numero': 0, 'posicao': 'Guarda-redes', 'ca': 5.2, 'pa': 11.5,
                      'idade': 18, 'nascimento': '2008-03-14', 'nacionalidade': 'Brasil', 'contrato_ate': '2028-06-30',
                      'salario': 60, 'valor': 3000})

out = {
    'fonte': 'Confederação Skate Brasil (csb.esp.br): súmulas e quadro do Brasileiro Sênior Masculino 2026 (Santos); notícia do Brasileiro 2025 (Recife)',
    'numeros': numeros, 'posicoes': posicoes, 'jogadores': novos,
    # ordem final real (2025 só tinha 6 equipas: Teresópolis, Santos e Portuguesa não foram; ficam pela ordem de 2026)
    'classificacao': {
        '2025': ['Sport', 'Mogiana HC', 'Clube Português', 'Internacional de Regatas', 'Sertãozinho HC', 'Santos', 'Portuguesa', 'Teresópolis HC'],
        '2026': ['Sertãozinho HC', 'Clube Português', 'Internacional de Regatas', 'Sport', 'Santos', 'Portuguesa', 'Teresópolis HC', 'Mogiana HC']},
    'sedes': {'2025': 'Recife', '2026': 'Santos'},
}
(BASE / 'brasil' / 'brasil.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(numeros), 'clubes com números,', len(posicoes), 'posições,', len(novos), 'jogadores novos')
for n in novos: print(' ', n['clube'], n['numero'], n['nome'], n['posicao'], n['ca'], n['idade'])
for p in posicoes: print(' pos', p)
