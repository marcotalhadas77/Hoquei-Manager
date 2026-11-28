---
name: importar-base
description: Importa para o Hoquei Manager uma base de dados nova (JSON/Excel do utilizador) ou o Excel das nacionalidades preenchido, e gera a versão nova do jogo. Usar quando o utilizador mandar ficheiros da base de dados.
---

# Importar base de dados

## Excel das nacionalidades preenchido
1. Copia o ficheiro para `base/Jogadores_sem_nacionalidade.xlsx` (lê-o antes: confirma folha "Sem nacionalidade", ID na coluna A, país na J).
2. `python ferramentas/importar_nacionalidades.py base/Jogadores_sem_nacionalidade.xlsx`
   (faz cópia de segurança `*.antes-nacionalidades.json` e atualiza `base/hoquei_2026-27_v9.json`).
3. Se o script listar "Países ainda sem bandeira", acrescenta-os a `FLAG_DEF` num patch novo (SVG 18x12 simples).
4. Segue a skill `nova-versao`.

## Base nova completa (JSON)
1. Guarda em `base/` (ex.: `hoquei_2026-27_v10.json`) e compara com a atual: número de clubes, ligas, campos dos
   jogadores (`id, clube, nome, posicao, nascimento, idade, nacionalidade, ca, pa, numero, mao, contrato_ate,
   salario, valor, atributos, clube_b`) e dos clubes (`id, liga, pais, nome, clube_mae, cidade, pavilhao, lotacao,
   fundacao, pontos_ranking, orcamento`).
2. Se houver clubes novos ou com outro nome, `ferramentas/build_db.py` pára com "clube sem correspondência":
   acrescenta-os a `ALIAS`/`REPLACE` ou trata-os como `AFP Giovinazzo` (clube extra no fim).
3. Constrói com `python ferramentas/construir.py --base base/<ficheiro>.json --sem-exe`, testa (`testar-jogo`) e
   depois atualiza a constante `BASE` em `construir.py` para o ficheiro novo.

## Regras dos dados (o utilizador pediu)
- Só jogadores da base: nada de jogadores inventados no início da carreira (5 jovens da formação por clube por época, a partir da 2.ª).
- Nível reescalado: ca 19,8 → 17/20. Atributos com média ~15 nos melhores; quase nenhum 19–20.
- Nacionalidade em falta fica "—" (nunca inventar pelo país do clube).
