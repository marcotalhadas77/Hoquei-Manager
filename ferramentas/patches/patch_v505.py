"""V5.05 · Treino: «Jogadores e planos» passa a ser um separador próprio, logo a seguir a «Planos de treino»
(pedido do utilizador, com imagem do Treino). «Planos de treino» mostra só os planos; o novo separador mostra a lista
dos jogadores com o plano de cada um, a satisfação com o treino e a evolução do mês."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

once("const TP_VIEWS=[['planos','Planos de treino'],",
     "const TP_VIEWS=[['planos','Planos de treino'],['jogadores','Jogadores e planos'],", "views")
once("""  return ''+
    '<div class="tp-plans">'+cards+'</div>'+(plans.length<8?'<p class="tp-new"><button data-tp-new="1">+ Criar plano de treino</button></p>':'')+
    '<section class="fx-month"><header><span>Jogadores e planos</span>""",
     """  if(trainView!=='jogadores')return '<div class="tp-plans">'+cards+'</div>'+(plans.length<8?'<p class="tp-new"><button data-tp-new="1">+ Criar plano de treino</button></p>':'');
  return ''+
    '<section class="fx-month"><header><span>Jogadores e planos</span>""", "split")
once("Vê o plano dele em Treino › Planos de treino.'", "Vê o plano dele em Treino › Jogadores e planos.'", "news")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
