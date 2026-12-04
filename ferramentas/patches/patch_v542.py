"""V5.42 · Depois de responder no Portal, a caixa continua a leitura (pedido do utilizador).
Antes (V5.40), ao aceitar/recusar uma proposta, patrocínio ou conversa, a caixa saltava logo para a notícia nova com o
desfecho, mesmo havendo mensagens por ler mais abaixo. Agora abre a mensagem por ler mais antiga (leitura de baixo para
cima, como sempre); a notícia do desfecho aparece por ler e chega a vez dela depois."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("else if(tab===tabs[0]&&!playerPageId){ibSel='n'+R40.sel;ibUserPick=true;}}",
     "else if(tab===tabs[0]&&!playerPageId){ibSel=null;ibUserPick=false;}}",
     "r40-ler-por-ordem")
OUT.write_text(html, encoding="utf-8")
