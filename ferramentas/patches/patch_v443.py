"""V4.43 · Limpeza do treino antigo (não muda nada no que se vê no jogo):
- sai a validação semanal (tarefa «Validar o treino semanal», lembrete da véspera, botões «Validar treino»/escolha antiga,
  lista «trainingFocus», os dois embrulhos de validateTraining e as funções que só ela usava);
- sai a evolução mensal antiga por focos (FOCUS_ATTRS) e os textos antigos dos focos;
- as funções sempre-verdadeiras do patch v441 (trainingLocked/trainingValidated) deixam de ser precisas;
- no fim corre de novo ferramentas/limpeza.js (versões antigas de funções refeitas e funções nunca chamadas);
  relatório em ferramentas/historico/limpeza_v443.txt."""
import pathlib, re, shutil, subprocess, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")
raiz = pathlib.Path(__file__).resolve().parent.parent.parent

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

def block(start, end, label, keep=""):
    """apaga desde `start` até ao fim de `end` (primeiro `end` depois de `start`)."""
    global html
    n = html.count(start)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    i = html.index(start); j = html.index(end, i) + len(end)
    html = html[:i] + keep + html[j:]

# 1) tarefa e lembrete da validação semanal
block("  if(!finished&&!nationalPause(state)&&!trainingLocked()){\n    const d=trainingDue();", "target:'Treino'});\n  }\n", "task")
once("  if(fixture&&!nationalPause(state)&&left===1&&!trainingLocked())pushNews({kind:'training',mine:true,team:state.team,text:'Lembrete: hoje é o último dia para validar o treino semanal antes do jogo.'});\n", "", "reminder")
# 2) botões e lista do ecrã antigo
once("    case 'training-pick':if(Object.hasOwn(trainingPlans,button.dataset.key)&&!trainingLocked()){trainingDraft=button.dataset.key;render();}break;\n", "", "pick")
once("    case 'training-validate':validateTraining();break;\n", "", "validate-case")
block("  if(el.id==='trainingFocus'&&Object.hasOwn(trainingPlans,el.value)&&!state.match){", "    return;\n  }\n", "focus-select")
# 3) embrulhos da validação
block("validateTraining=(prev=>function(){\n  const was=trainingLocked();", "})(validateTraining);\n", "vt1")
block("validateTraining=(prev=>function(){\n  if(trainingLocked()){message('O treino desta semana já foi validado.');return;}\n  prev();", "})(validateTraining);\n", "vt2")
# 4) v441: já ninguém pergunta se o treino está validado
once("trainingLocked=function(){return true;};\ntrainingValidated=function(){return true;};\n", "", "v441-locks")
once("trainingDeadlineText=function(){return 'Os planos e a preparação do jogo ficam ativos até os mudares.';};\n", "", "v441-deadline")
once("    '<p class=\"ck-sub\">'+trainingDeadlineText()+'</p>'+sw+'</div></div></section>';\n  let body='';",
     "    '<p class=\"ck-sub\">Os planos e a preparação do jogo ficam ativos até os mudares.</p>'+sw+'</div></div></section>';\n  let body='';", "v441-hero")
# 5) focos antigos (evolução mensal por foco) e textos antigos
block("const FOCUS_ATTRS={", "};\n", "focus-attrs")
for k in ("recovery", "tactics", "finishing"):
    m = re.findall(r"Object\.assign\(trainingPlans\." + k + r",\{description:'[^']*'\}\);\n", html)
    if len(m) != 2:
        raise SystemExit(f"[desc-{k}] expected 2, found {len(m)}")
    once(m[0], "", "desc-" + k)
once("Object.assign(trainingPlans.direct,{label:'Bolas paradas',description:'+1 nos livres diretos do próximo jogo e trabalha livres diretos e, nos guarda-redes, a defesa de livres e penáltis.'});",
     "trainingPlans.direct.label='Bolas paradas';", "desc-direct")
once("let trainingDraft=null;\n", "", "draft")
# 6) a tarefa do treino abre os planos
once("try{trainView='semanal';}catch{}", "try{trainView='planos';}catch{}", "task-view")
once("let trainView='semanal';", "let trainView='planos';", "trainview")

tmp = OUT.with_suffix(".pre443.html")
tmp.write_text(html, encoding="utf-8")
node = shutil.which("node")
if not node:
    raise SystemExit("node não encontrado: a limpeza precisa do Node.js")
rel = raiz / "ferramentas" / "historico" / "limpeza_v443.txt"
r = subprocess.run([node, str(raiz / "ferramentas" / "limpeza.js"), str(tmp), str(OUT), str(rel)],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print((r.stdout + r.stderr).strip())
tmp.unlink(missing_ok=True)
if r.returncode:
    raise SystemExit("limpeza falhou")
