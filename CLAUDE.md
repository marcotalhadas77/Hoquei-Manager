# Hoquei Manager 2026/27 — By Marco Talhadas

Jogo de gestão de hóquei em patins: um único ficheiro HTML (JavaScript puro, sem frameworks), empacotado num exe Windows.

## Utilizador
- Português de Portugal, não técnico. Responder sempre em PT-PT, sem jargão; explicar o que mudou no jogo, não no código.
- Pede mudanças por mensagens curtas e screenshots. Quando algo "está feio", quer uniformidade com o resto do jogo.

## Estrutura
- `origem/Hoquei_Manager_2026-27_V3.54.html` — ponto de partida da construção (não editar).
- `ferramentas/patches/patch_v3NN.py` — cada versão é um patch aplicado por ordem numérica.
- `ferramentas/construir.py` — constrói tudo (base → patches → versão → verificação → exe → Ambiente de Trabalho).
- `ferramentas/build_db.py` — converte `base/hoquei_2026-27_v9.json` (base do utilizador) para o formato do jogo.
- `ferramentas/verificar.py` — verificação de sintaxe (também corre sozinho como hook depois de cada edição).
- `ferramentas/autoplay.js` — simulação automática para testes no browser.
- `jogo/Hoquei_Manager.html` + `jogo/Hoquei Manager.exe` — versão atual (gerados; não editar à mão).
- `versoes/` — cópia de cada versão (fora do Git). `VERSAO` — número da última versão entregue.
- `exe/HoqueiManager.cs` — invólucro WinForms do exe (o HTML vai como recurso `jogo.html`).
- `base/emblemas/<nome do clube>.png` — emblemas enviados pelo utilizador; o nome do ficheiro tem de ser igual ao nome do clube no jogo (ex.: `Sporting.png`, `HC Braga.png`). O patch v363 converte-os e põe-nos no jogo em cada construção.
- `base/camisolas/<nome do clube>.webp|png` — camisolas mostradas em Clube › Informação do clube (patch v364); clubes sem imagem mostram uma camisola desenhada com as cores do emblema. As cores do clube (tom das páginas) são tiradas da camisola quando existe (patch v365).

- `base/treinadores.json` — treinadores reais (Placard, OK Liga, Serie A1, N1 Élite; fonte zerozero/hoqueipatins). Os outros clubes têm treinadores fictícios com a reputação do clube (patch v370).

## Comandos do projeto
- `/nova-versao` — alterar, construir, testar e entregar uma versão.
- `/testar-jogo` — carreira nova + simulação no browser + gravação válida.
- `/importar-base` — importar base nova ou o Excel das nacionalidades.

## Regras do jogo (decididas pelo utilizador)
- Uma só letra em todo o jogo (Archivo).
- Visual uniforme: fundo escuro, títulos em maiúsculas com ponto dourado (`fx-month`, `fx-hero`, `fx-tile`), dourado `#ffd56e`.
- A base v9 do utilizador é a referência: nomes curtos dos clubes, pavilhões, orçamentos (capital inicial), salários mensais.
- Só jogadores da base; 5 jovens da formação por clube e por época (a partir da 2.ª).
- Nível reescalado (19,8 → 17/20); atributos bem distribuídos, só os pontos fortes altos, quase nunca 19–20.
- Plantel em tabela: Jogador, Posição, Nacionalidade com bandeira, Idade, Potencial (estrelas até 5), Estatuto (Peça-chave…Dispensável, `p.ctRole` ↔ `p.squadRole`), Felicidade (verde/amarelo/vermelho com motivos, `hapOf`), Jogos, Golos, Contrato. A caixa «Confiança e papel» está em Plantel › Estatuto e felicidade; no perfil a caixa é «Felicidade» (patch v396).
- Todos os nomes de jogadores abrem o perfil (`playerLink(p)`), exceto durante o jogo ao vivo.
- Preparação física substitui a Energia nos ecrãs do plantel; Moral (resultados, minutos, rumores) afeta o rendimento.
- Prolongamento e penáltis são jogados, nunca gerados ao acaso. A época (pré-época) começa a 01/09; janelas de transferências por datas: 1/8–15/10 e 2/1–15/1, a IA negoceia num dia ao acaso dentro de cada janela (patch v388); o calendário oficial segue o hoqueipatins.pt 2026/27 (Elite Cup a 29/10, Supertaça no início de novembro, ligas a partir de novembro) — `seasonDate` (patch v368) desloca o antigo «1 de setembro» para 29/10.
- Jogos particulares: o utilizador marca-os no Calendário (até uma semana antes do 1.º jogo oficial, sem equipas da própria liga) e joga-os ao vivo; não contam para estatísticas oficiais. Os das outras equipas são simulados.
- Numeração 1–99 (o 1 só para GR): escolhe-se até à véspera do 1.º jogo oficial; depois fecha (IA também); quem chega depois recebe/escolhe número livre. Plantel › Numeração e capitães.
- Equipas B não contratam; prodígios (≤20 anos, potencial alto) comprados pela A vão rodar na B.
- Treinadores: o utilizador cria o perfil no início (nome, nascimento, nacionalidade); contrato de 1 época; salário pela reputação do clube; reputação começa em 0 e sobe devagar. Treinadores da IA podem ser despedidos se ficarem abaixo do objetivo.
- Transferências da IA: clubes fracos não compram jogadores muito acima do seu nível.
- Transferências (patch v390, modelo inspirado no CM4 — ver `docs/ideias_championship_manager.md` cap. 11): estado dos teus jogadores (Intransferível/Disponível/Lista/Empréstimo/Dispensável), preço pedido, regra de propostas e aviso «tirem as mãos» no separador Contrato; compra em 2 fases (clube: contraproposta, prestações, % venda futura, troca, mudança no fim da época, proposta final; empresário: salário, anos, prémio de assinatura, estatuto prometido → promessa, prémio por golo, paciência, motivos de recusa); IA negoceia todos os dias da janela (corridas, aviso de uma semana, último dia); propostas da IA pelos teus com «Pedir mais»; pré-contratos jan–mai e compensação de formação (<23); acordos executados antes da mudança de época (`state.futureTransfers`); validação aceita jornadas fora das antigas janelas e contratos até 4 épocas. Mercado › «Na lista (outros clubes)» (patch v391): jogadores que a IA põe à venda/empréstimo com motivo (excedentário, fim de contrato, sem dinheiro, pediu para sair, jovem para rodar); pedem 20% menos e negoceiam mesmo com clubes do mesmo nível. Qualquer clique pára os dias a correr.
- Mercado refeito (patch v394): cabeçalho (janela, dias até fechar, verba, salários, % reinvestida, propostas) e separadores próprios (`data-mk`, o antigo `market-tab` só aceitava 4 vistas): Procurar jogadores (filtros estado/onde/posição/idade/nível/valor/ordenar, colunas valor, pedem, estado, olheiro, ★ alvo) · Lista de alvos · O meu plantel no mercado (estado por jogador, preço, propostas, Gerir) · Propostas · Empréstimos · Treinadores livres · Transferências.
- Ligações ao mercado novo (patch v395): «Fazer proposta» abre a negociação por cima de qualquer ecrã; pedido de empréstimo aparece no topo do Mercado; «Pôr à venda» abre perfil › Contrato; renovar respeita pré-contratos e sobe salário 5%; rumores «Não está à venda» = 30 dias sem propostas, «Ouvir» = Disponível; etiquetas Na lista/Quer sair/Sai no fim da época junto aos nomes nas tabelas; orçamentos em Finanças › Resumo.
- Mercado › Propostas (patch v393): propostas da IA pelos teus jogadores entram num painel (`state.offersIn`), com prazo de 7 dias, aceitar / pedir um valor (a IA aceita até ao máximo escondido, ou faz proposta final, ou retira-se) / recusar, e histórico; no Portal só aviso «Ver propostas» e tarefa pendente. As tuas propostas ficam em «Enviadas» (`state.offersOut`).
- Orçamentos (patch v392): por época (`state.trBudget`) verba de transferências (30% do saldo, cortada se gastaste demais), limite salarial (+8% da massa atual) e % das vendas reinvestida (pela satisfação da direção); anunciados nas notícias e no topo do Mercado; propostas e salários acima do limite são bloqueados; pedido à direção «Mais verba para salários» (`direcao_salarios.txt`). Jogadores recusam clubes instáveis (saldo < 2 meses de salários). Relatórios de olheiro (3 dias, máx. 3) com recomendação A–D, potencial estimado (erro conforme a reputação do clube), personalidade e pedido salarial. Jogadores que querem sair pedem para ir para a lista; recusar = inquietação, relação pior e por vezes queixa nos jornais.
- Interações (patch v377): banco de perguntas em `base/interacoes/*.txt` (pergunta | 4 respostas por tom; sem repetidas — o patch falha se houver). Conferências antes/depois dos jogos (promessas lembradas), balneário, pedidos dos jogadores, reuniões com a direção (Visão do clube › Direção), palestras antes/fim do jogo, adeptos. Efeitos escondidos até responder; pedidos sem resposta 7 dias têm penalização. Um acontecimento de cada vez, ao acaso, mais frequente quando o ambiente está mau (adeptos zangados, direção insatisfeita, jogadores sem minutos) — patch v379. Adeptos: só temas de hóquei (pavilhões são fechados). Na pré-época (antes do 1.º jogo oficial) não saem perguntas sobre resultados, jogos ou minutos, nem protestos de adeptos (patch v389). Pedidos à direção têm custos nas Finanças (obras → mais lugares e bilheteira; formação → jovens com mais potencial). Pedidos dos jogadores mexem no contrato, salário, capitão e cláusulas de rescisão.
- «Avançar dia» vai para o Portal e os dias correm sozinhos até haver algo para fazer (patch v378). Nomes das competições são clicáveis. Mensagens por ler com fundo dourado («POR LER»); ao clicar numa (ou responder) fica lida e o ecrã passa para a próxima por ler; botão «Marcar … como lidas» (patch v382). As lidas saem do Portal e a seguinte sobe; «Mostrar as lidas» volta a mostrá-las; as que pedem resposta ficam sempre (patch v384). Perfil do jogador: Visão geral · Contrato · Promessas · Histórico (promessas registadas em `state.promiseLog`).
- Instalações de formação (patch v385): 0–100 por clube (`state.youthFac`, mostradas só por palavras: Péssimas…De topo) no separador Pavilhão principal; valor inicial pelo orçamento e reputação; definem o potencial dos jovens da formação; «Apostar na formação» (direção) sobe-as.
- Recintos neutros (patch v387): um pavilhão ao acaso por edição — competições portuguesas em pavilhão português, espanholas em espanhol, francesas em francês, europeias em europeu (`state.neutralVenues`).
- Equipas B usam as cores e a camisola da equipa A. Camisolas pretas ficam com tom escuro (patch v365).
- Conversas (patch v381): duas perguntas — a segunda (`jogador_seguimento_N.txt`) depende do tom da primeira resposta; cada jogador tem uma relação contigo (Boa/Normal/Tensa) que lembra o tom. Conferências só nos jogos importantes e ~30% dos outros. Plantel › Promessas mostra todas as promessas (jogadores e imprensa).
- Conversas com jogadores: perguntas e respostas com efeito escondido; promessas lembradas (cumprir/quebrar); pausa de 4 semanas entre pedidos. Palestras ao intervalo também com efeito escondido.
- Treino semanal validado até à segunda-feira de cada semana; tarefas do Portal aparecem nas notícias com prazo.

## Detalhes técnicos
- Gravações em IndexedDB; `validate()` é estrito (tipos, minutos 0..50) mas aceita propriedades extra.
- `render()` → `renderView()` reconstrói `#app`; cliques por `data-act`. Perfil do jogador: `playerPageId`, `data-player`.
- Uma carreira nova é sempre necessária para ver mudanças na base de dados.
