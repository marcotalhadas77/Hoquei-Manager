"""V4.47 · Sai a «Preparação do jogo» do Treino (resto do treino semanal antigo, sem equivalente no CM4):
- sai o separador, os cartões (desenhos e etiquetas) e o clique que escolhia o foco;
- deixam de existir os bónus fixos no jogo seguinte (+12 de energia, +4 a defender, +4 a atacar, +1 nos livres) —
  só a equipa do utilizador os tinha; o motor de jogo novo decidirá como se prepara um jogo;
- a pré-época deixa de depender do foco (a preparação física vem do plano de treino, área Físico);
- o quadro do Gabinete mostra só os planos de treino ativos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

def block(start, end, label, keep=""):
    global html
    n = html.count(start)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    i = html.index(start); j = html.index(end, i) + len(end)
    html = html[:i] + keep + html[j:]

# bónus no jogo seguinte → nenhum
once("""function activeTraining(team){
  const training=state?.preparedTraining;
  return training?.team===team&&training.year===state.year&&training.round===state.round?
    trainingPlans[training.focus]:neutralTraining;
}""", "function activeTraining(){return neutralTraining;}", "active")
once("  const focus=state.training??'recovery';\n", "  const focus='';\n", "preseason-focus")
once("+(state.training==='physical'?.04:0)", "", "tpday-physical")
# cartões antigos (desenhos e etiquetas)
block("const trainingArt={", "\n};\n", "art")
once("const trainingChips={recovery:'+12 de energia',tactics:'+4 a defender',finishing:'+4 a atacar',direct:'+1 nos livres diretos'};\n", "", "chips")
block("trainingArt.physical='", "';\n", "art-physical")
once("trainingChips.physical='+ preparação física';\n", "", "chips-physical")
block("// textos da preparação do jogo: os atributos agora treinam-se nos planos\n", "Object.assign(trainingPlans.physical,{description:'Sobe um pouco a preparação física da equipa durante a semana.'});\n", "descs")
# separador, página e clique
once("['jogo','Preparação do jogo'],", "", "view")
once("    else if(trainView==='jogo')body=tpMatchPage();\n", "", "route")
block("function tpMatchPage(){", "\n}\n", "page")
once("  if(t.dataset.tgFocus){if(state.match)return;state.training=t.dataset.tgFocus;commit('Preparação do jogo: '+trainingPlans[state.training].label+'.');return;}\n", "", "click")
once("[data-tg-focus],", "", "click-sel")
# Gabinete: só os planos
block("trainingPanel=function(){\n  const plan=trainingPlans[state.training??'recovery'];", "\n};\n", "panel",
      "trainingPanel=function(){\n  return '<section class=\"panel\"><h2>Treino</h2><div class=\"bar\"><span>'+tpPlans().length+' planos de treino ativos</span></div>'+\n    '<p><button data-act=\"tab\" data-id=\"'+tabs.indexOf('Treino')+'\">Abrir o treino</button></p></section>';\n};\n")
once("// ---- sem validação às segundas: o plano e a preparação do jogo ficam ativos até os mudares ----", "// ---- treino sem validação: os planos ficam ativos até os mudares ----", "comment")
once("Os planos e a preparação do jogo ficam ativos até os mudares.", "Os planos de treino ficam ativos até os mudares.", "hero")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
