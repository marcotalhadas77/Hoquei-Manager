"""V5.48 · Portal sem a faixa «Próximo jogo» por cima da caixa de correio (pedido do utilizador: repetia o que já está no
Calendário, no Adversário, na antevisão da jornada e no botão JOGO). A caixa de correio sobe até ao topo."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

once("""  return '<div class="office-top"><section class="panel hero office-next">'+officeNextBody(next,pause,finished,venue,pauseLabel)+
    (state.coach.offers.length?' <button data-act="tab" data-id="'+tabs.indexOf('Treinador')+'">Convites de clubes ('+state.coach.offers.length+')</button>':'')+'</section>'+
    '</div>'+dailyFeed()+""",
"""  return (state.coach.offers.length?'<p><button data-act="tab" data-id="'+tabs.indexOf('Treinador')+'">Convites de clubes ('+state.coach.offers.length+')</button></p>':'')+dailyFeed()+""",
     "portal-sem-proximo-jogo")
# sem a faixa, a lista e a mensagem ganham a altura que ela ocupava
once("</style>\n</head>", ".ib-wrap .ib-list,.ib-wrap .ib-read{max-height:calc(100vh - 300px)!important}\n</style>\n</head>", "portal-altura")
OUT.write_text(html, encoding="utf-8")
