"""V6.14 · Final do Nacional USARS no dia certo (4.ª análise ao jogo todo, «Sim, corrige»).
A final (`usf`) só é criada no próprio dia 16/07, depois da última jornada; a regra `t<d` tratava esse dia como
«atrasado» e empurrava a final uma semana (23/07) todos os anos. Agora `t<=d`: criada até ao dia da final, fica no dia."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


once("    o.sh=t<d?0:Math.ceil((t+DAY52-d)/(7*DAY52))*7*DAY52;return it59Put(k,o);",
     "    o.sh=t<=d?0:Math.ceil((t+DAY52-d)/(7*DAY52))*7*DAY52;return it59Put(k,o);", 'usf')
OUT.write_text(html, encoding="utf-8")
print("V6.14 aplicado: final do Nacional USARS a 16/07")
