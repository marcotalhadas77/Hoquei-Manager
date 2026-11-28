import pathlib, re, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---------- 1. Treino: só uma validação por semana ----------
once("const current=state.training??'recovery',draft=trainingDraft??current,plan=trainingPlans[draft];",
     "const locked=trainingLocked(),current=state.training??'recovery',draft=locked?current:trainingDraft??current,plan=trainingPlans[draft];", "t-draft")
once("const done=trainingValidated()&&draft===current;", "const done=locked;", "t-done")
once("""'<button class="train-card" data-act="training-pick" data-key="'+id+'" aria-pressed="'+(id===draft)+'">'""",
     """'<button class="train-card" data-act="training-pick" data-key="'+id+'" aria-pressed="'+(id===draft)+'"'+(locked?' disabled':'')+'>'""", "t-card")
once("""<button class="primary" data-act="training-validate"'+(state.match?' disabled':'')+'>'+(done?'Validar de novo':'Validar treino')+'</button>'""",
     """<button class="primary" data-act="training-validate"'+(state.match||locked?' disabled':'')+'>'+(locked?'Treino da semana validado':'Validar treino')+'</button>'""", "t-button")
once("""(done?'O plano está fechado para a próxima ronda.':'O treino só conta depois de validado e aplica-se à próxima ronda.')""",
     """(locked?'Só podes validar o treino uma vez por semana. Volta a escolher depois da próxima ronda.':'O treino só conta depois de validado. Só podes validar uma vez por semana.')""", "t-note")
once("(adviceKey!==draft?'<button data-act=\"training-pick\"", "(adviceKey!==draft&&!locked?'<button data-act=\"training-pick\"", "t-advice")
once("    case 'training-pick':if(Object.hasOwn(trainingPlans,button.dataset.key)){",
     "    case 'training-pick':if(Object.hasOwn(trainingPlans,button.dataset.key)&&!trainingLocked()){", "t-handler")
once("function validateTraining(){\n",
     "function trainingLocked(){\n  const c=state.trainingConfirmed;\n  return Boolean(c&&c.year===state.year&&c.round===state.round&&c.team===state.team);\n}\n"
     "function validateTraining(){\n  if(trainingLocked()){message('O treino desta semana já foi validado.');return;}\n", "t-validate")

# ---------- 2. Cabeçalho: Avançar dia e Gravar jogo ----------
once('<button id="newCareer" class="primary" hidden>Nova carreira</button><button id="reset">Carregar carreira</button>',
     '<button id="newCareer" class="primary" hidden>Nova carreira</button><button id="reset">Carregar carreira</button>'
     '<button id="advanceDay" class="primary" hidden>Avançar dia</button><button id="saveGame" hidden>Gravar jogo</button>', "header")
once("  document.body.classList.toggle('title-screen',titleOpen);\n",
     "  document.body.classList.toggle('title-screen',titleOpen);\n"
     "  $('advanceDay').hidden=!state||titleOpen||careerMenuOpen||Boolean(state.match||state.matchSummary);\n"
     "  $('saveGame').hidden=!state||titleOpen||careerMenuOpen;\n", "header-visibility")
once("$('reset').onclick=()=>{void openCareerMenu();};",
     "$('reset').onclick=()=>{void openCareerMenu();};\n"
     "$('advanceDay').onclick=()=>{if(!state||state.match||state.matchSummary||careerMenuOpen)return;manageRound();};\n"
     "$('saveGame').onclick=()=>{void saveNow();};\n"
     "async function saveNow(){\n"
     "  if(!state)return;\n"
     "  careerId??=careerIdNew();\n"
     "  try{\n"
     "    if(globalThis.indexedDB){\n"
     "      clearTimeout(saveTimer);saveTimer=null;savePending=false;\n"
     "      await storeCareer();\n"
     "      try{localStorage.setItem(key+':fallback',careerId);if(!protectLocalSave)localStorage.removeItem(key);}catch{}\n"
     "    }else if(!saveLocal())throw Error('Sem espaço');\n"
     "    message('Jogo gravado às '+new Date().toLocaleTimeString('pt-PT',{hour:'2-digit',minute:'2-digit'})+'.');\n"
     "  }catch{message('Não foi possível gravar. Usa «Exportar carreira» no fundo da página.');}\n"
     "}", "header-handlers")

# ---------- 3. Imprensa e adeptos: só a notícia do último jogo ----------
once("const fans=fansState(),feed=fans.feed.slice(-3).reverse();", "const fans=fansState(),feed=fans.feed.slice(-1);", "media")
once("(feed.length?'<div class=\"press-feed\">'+feed.map(f=>'<div><small>'+esc(f.outlet)+' · '+esc(f.label)+'</small><strong>'+esc(f.headline)+'</strong></div>').join('')+'</div>':",
     "(feed.length?'<div class=\"press-feed\">'+feed.map(f=>'<div><small>Último jogo · '+esc(f.outlet)+' · '+esc(f.label)+'</small><strong>'+esc(f.headline)+'</strong></div>').join('')+'</div>':",
     "media-label")

# ---------- 4. Objetivos da direção arrumados ----------
m = re.search(r"  const goalBar=\(label,value,fill,ok\)=>.*?competitionGoals\(\)\+\n", html, re.S)
if not m: raise SystemExit("board block")
html = html[:m.start()] + """  return '<section class="panel"><h2>Objetivos da direção</h2><div class="obj-head"><span>Competição</span><span>Objetivo</span><span>Situação</span></div>'+
    objGroup('Campeonato',objRow(esc(leagues[teamGroup()]),target,status,leagueFill,progress.place===null?'':progress.league?'ok':''))+
    competitionGoals()+
    objGroup('Clube',objRow('Formação','Dar 10% dos minutos a jogadores até 21 anos',progress.youth===null?'Sem minutos registados':progress.youth+'% dos minutos',youthFill,progress.youth>=10?'ok':'')+
      objRow('Época','Completar o calendário',state.round+' de '+seasonLength+' rondas',Math.round(100*state.round/seasonLength),''))+
""" + html[m.end():]

m = re.search(r"    const fill=champion\?100:Math\.min\(100,Math\.round\(100\*reached/target\)\);\n    return '<div class=\"goal-bar\">.*?\n  \}\);\n  return bars\.length\?'<div class=\"goal-group\">Taças e competições</div>'\+bars\.join\(''\):'';\n\}", html, re.S)
if not m: raise SystemExit("cup rows")
html = html[:m.start()] + """    const fill=champion?100:Math.min(100,Math.round(100*reached/target));
    return objRow(esc(label),stageGoalLabels[target],esc(status),fill,ok?'ok':out?'fail':'');
  });
  return objGroup('Taças',bars.join(''));
}
function objRow(comp,goal,status,fill,cls){
  return '<div class="obj-row"><strong>'+comp+'</strong><span>'+goal+'</span><span class="obj-state '+cls+'">'+status+'</span>'+
    '<div class="fan-mood-bar goal-track '+cls+'" role="img" aria-label="'+comp+': '+fill+'%"><span style="width:'+fill+'%"></span></div></div>';
}
function objGroup(title,rows){return rows?'<h3 class="obj-title">'+title+'</h3>'+rows:'';}""" + html[m.end():]

# ---------- 5. Calendário sai do Gabinete ----------
once("    calendarShortcut(calendar)+\n", "", "calendar")

CSS = r"""
/* ===== V3.12 · Cabeçalho, objetivos e treino ===== */
#newCareer,#reset{display:none!important}
.game-header #advanceDay{background:var(--club);border-color:var(--club);color:var(--club-ink);font-weight:800}
.game-header #advanceDay:hover:not(:disabled){filter:brightness(1.1)}
.obj-head,.obj-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) minmax(0,1fr);gap:6px 16px;align-items:center}
.obj-head{font-size:.75rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);padding-bottom:6px;border-bottom:1px solid var(--line-strong)}
.obj-title{margin:18px 0 2px;font-size:.95rem;color:var(--club-glow)}
.obj-row{padding:10px 0;border-bottom:1px solid var(--line)}
.obj-row .goal-track{grid-column:1/-1;height:7px}
.obj-state{text-align:right;font-weight:700}
.obj-state.ok{color:#82dcb0}.obj-state.fail{color:#ff9caa}
.train-card:disabled{opacity:.45}
.train-card[aria-pressed=true]:disabled{opacity:1}
@media(max-width:700px){.obj-head{display:none}.obj-row{grid-template-columns:minmax(0,1fr)}.obj-state{text-align:left}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.11", "Versão 3.12")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
