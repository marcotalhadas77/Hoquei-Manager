"""V5.49 · Caixa de correio do Portal sempre do mesmo tamanho (pedido do utilizador com imagem): a lista e a mensagem
aberta descem até ao fundo, à altura da barra lateral esquerda, com poucas ou muitas mensagens; os botões
«Anterior / Seguinte» ficam no fundo da mensagem. Com muitas mensagens desce-se dentro da caixa, como antes.
Prémios coletivos: a mensagem «Prémios coletivos a decidir» passa a chegar uma semana antes do primeiro jogo oficial."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

CSS = (".ib-wrap .ib-list,.ib-wrap .ib-read{height:calc(100vh - 275px)!important;max-height:none!important;min-height:300px}\n"
       ".ib-wrap .ib-read>.ib-body{flex:1 0 auto}\n"
       # o nome da prova nos prémios coletivos é uma ligação: sem o aspeto dos botões Fraco/Normal/Alto
       ".pb-row b .plink{padding:0;border:0;background:none;color:inherit;font-weight:800;cursor:pointer}\n")
once("</style>\n</head>", CSS + "</style>\n</head>", "portal-altura-fixa")
# prémios coletivos: a mensagem chega uma semana antes do primeiro jogo oficial (pedido do utilizador)
once("  const f=firstOfficialDay(),s=state.pb47={y:state.year",
     "  {const f0=firstOfficialDay();if(f0!=null&&day<f0-7*DAY)return;}\n  const f=firstOfficialDay(),s=state.pb47={y:state.year", "pb47-semana-antes")
OUT.write_text(html, encoding="utf-8")
