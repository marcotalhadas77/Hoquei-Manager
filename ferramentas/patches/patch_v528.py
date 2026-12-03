"""V5.28 · Gravações feitas durante o prolongamento ou os penáltis abrem outra vez.
O jogo grava sozinho a meio do jogo ao vivo; no prolongamento e nos penáltis o relógio do jogo fica nos 50 minutos e a
verificação ao abrir (`validate`) dizia «Jogo inválido.» (um jogo nos 50 minutos sem lance por decidir já devia ter
acabado), por isso a carreira não abria. Agora o minuto 50 é aceite quando há prolongamento (`live.et`) ou penáltis
(`live.so`) a decorrer."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("(live.minute===50&&!live.pendingDirect&&!live.pendingChance&&!live.actionQueue?.length)",
     "(live.minute===50&&!live.et&&!live.so&&!live.pendingDirect&&!live.pendingChance&&!live.actionQueue?.length)",
     "validate-et")
OUT.write_text(html, encoding="utf-8")
