"""V5.25 · Respostas a sério nas conferências e reuniões (pedido do utilizador: «Trocar por sérias»).
- A 4.ª resposta de cada pergunta era sempre uma piada («Vejo-a com pipocas», «Tinham boas meias»…). Passa a ser uma
  resposta evasiva a sério, como as de um treinador de verdade («Isso fica entre mim e ele.», «Não comento
  arbitragens.», «Falamos disso no fim da época.»). O efeito escondido continua o mesmo (tom 4 = evasivo / deixar
  passar).
- As perguntas da imprensa e da direção estão em base/interacoes/*.txt (lidas pelo patch v377 em cada construção) e
  foram reescritas lá (549 respostas + 20 frases da palestra do fim do jogo). Este patch troca as das perguntas sobre o
  treinador adversário, séries, forma, ídolo, rumores… (patch v514, que estão no código).
- Erros de hóquei: «em campo» → «em pista» (2 perguntas); «dois sticks por jogador» saiu com a piada."""
import pathlib, sys, json

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

CW = {
    "cw_provoca": ["Respeito a opinião dele. Falo da minha equipa.",
                   "Cada um diz o que entende. Nós respondemos na pista.",
                   "Espero um jogo de hóquei. O resto é conversa."],
    "cw_post_arbitro": ["Não comento arbitragens, nem as dos outros.",
                        "Cada treinador vê o jogo à sua maneira."],
    "cw_post_sorte": ["Cada um vê o jogo à sua maneira. Ganhámos.",
                      "Compreendo que esteja desiludido. É normal."],
    "cw_post_gozo": [None,
                     "Assumo o que disse. Agora é pensar no próximo jogo."],
    "cw_serie_v": ["Nada de especial. Continuamos a trabalhar da mesma forma.",
                   "Ainda é cedo. Vamos jogo a jogo."],
    "cw_serie_d": ["Não penso nisso. Penso em ganhar o próximo jogo.", None],
    "cw_arbitro": ["Não falo de árbitros antes dos jogos."],
    "cw_lesao": [None],
    "cw_forma": ["Temos vários jogadores importantes. Não faço comparações.",
                 "O que lhe disse fica entre nós."],
    "cw_baixo": ["Conto com todos. As escolhas faço-as durante a semana.",
                 "Não falo de jogadores em particular."],
    "cw_sair": ["Isso fica entre o clube e o jogador."],
    "cw_rumor": ["Não comento rumores. Está concentrado no clube."],
    "cw_idolo": ["Ninguém é intocável. Joga quem está melhor."],
}

JS = r"""
// ===== V5.25 · Respostas a sério (sem piadas) nas perguntas do treinador adversário, séries e jogadores =====
(()=>{const R=__CW__;
  for(const c in R)R[c].forEach((a,i)=>{const row=IX_BANK[c]?.[i];if(a&&row&&row.length>=5)row[4]=a;});
})();
"""
JS = JS.replace("__CW__", json.dumps(CW, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
