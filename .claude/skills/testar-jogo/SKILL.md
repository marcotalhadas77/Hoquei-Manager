---
name: testar-jogo
description: Testa o Hoquei Manager no browser incorporado — carreira nova, simulação de jogos e dias (incluindo prolongamentos e penáltis), validação da gravação e erros da consola. Usar depois de cada construção, antes de entregar uma versão.
---

# Testar o jogo

1. Constrói primeiro (`python ferramentas/construir.py --sem-exe`) para `jogo/Hoquei_Manager.html` estar atualizado.
2. Abre o servidor: `preview_start` com o nome **hoquei** (`.claude/launch.json` serve a pasta `jogo/` na porta 8765).
   Navega para `http://localhost:8765/Hoquei_Manager.html` e põe a janela a 1900x960 (`resize_window`).
   Confirma que a página mostra a versão acabada de construir (texto "Versão 3.xx"). Se mostrar uma antiga, o servidor
   está noutra pasta: corre `python -m http.server 8766 --bind 127.0.0.1 --directory "<pasta do projeto>/jogo"` em
   segundo plano e usa a porta 8766.
   No dia de jogo, «JOGO» abre primeiro a página da convocatória; o autoplay carrega em «Começar o jogo» (`#pmStart`).
3. **Carreira nova**: `find` "Novo jogo" → clicar; `find` "Começar carreira" → clicar.
   (Se aparecer "Continuar", isso é a gravação de um teste anterior: usa "Novo jogo".)
4. Cola o conteúdo de `ferramentas/autoplay.js` no `javascript_tool` e depois corre, por exemplo:
   - `teste(900)` → avança até ~dezembro;
   - repete `teste(1200)` até `epoca` mudar, para testar a mudança de época.
   O resultado deve ter `errs: []`, `gravacao: 'válida'` e sem `stuck`.
5. `read_console_messages` com `onlyErrors: true` → tem de dar "No console logs".
6. Verifica visualmente o que mudou (screenshot da página alterada; nomes de jogadores abrem o perfil).
7. No fim, `resize_window` preset desktop.

Comunica ao utilizador o que foi testado e o que não foi (ex.: "testei até dezembro, não testei a época seguinte").
