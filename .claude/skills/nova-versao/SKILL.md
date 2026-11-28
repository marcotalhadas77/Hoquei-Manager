---
name: nova-versao
description: Constrói e entrega uma versão nova do Hoquei Manager (base de dados, patches, verificação, exe e cópia para o Ambiente de Trabalho). Usar sempre que uma alteração ao jogo estiver pronta para o utilizador, ou quando ele pedir "nova versão", "compila", "manda o exe".
---

# Nova versão do Hoquei Manager

O jogo é construído do zero a partir de `origem/Hoquei_Manager_2026-27_V3.54.html`, aplicando por ordem
os scripts de `ferramentas/patches/` (patch_v356, patch_v357, patch_v359, …). Nunca edites
`jogo/Hoquei_Manager.html` à mão: as mudanças perdem-se na construção seguinte.

## Passos

1. **Alteração ao jogo** — cria um patch novo `ferramentas/patches/patch_vNNN.py` (NNN = número da versão sem ponto,
   ex.: 3.60 → `patch_v360.py`). Usa o mesmo formato dos outros:
   - `SRC, OUT = sys.argv[1], sys.argv[2]` (o 3.º argumento, a base convertida, é opcional);
   - função `once(old, new, label)` que exige exatamente 1 ocorrência;
   - JavaScript novo inserido antes de `"\n// ===== V3.1 · Menu lateral"`; CSS antes de `"</style>\n</head>"`;
   - funções novas com o mesmo nome substituem as antigas (a última declaração ganha).
   - Não mexas no texto "Versão 3.xx": o construtor trata disso.
2. **Construir**:
   ```
   python ferramentas/construir.py            # próxima versão (lê VERSAO)
   python ferramentas/construir.py --sem-exe  # só HTML, para testar primeiro
   ```
   Se um `once` falhar, o patch tem um texto que já não existe: corrige o patch.
3. **Testar** com a skill `testar-jogo` (carreira nova + simulação + gravação válida + consola sem erros).
4. **Entregar**: `construir.py` sem `--sem-exe` compila `jogo/Hoquei Manager.exe` e copia exe e HTML para o
   Ambiente de Trabalho. Envia o exe ao utilizador (SendUserFile, display attach).
5. **Git**: faz commit com uma mensagem curta em português ("V3.60: …") — o utilizador autorizou commits deste projeto.
6. Explica as mudanças ao utilizador em português de Portugal, sem jargão técnico.
