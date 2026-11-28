import pathlib, sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# Novas abas
once("'Recuperação','Treino','Ficha do clube'];",
     "'Recuperação','Treino','Ficha do clube','Objetivos da direção','Imprensa e adeptos'];", "tabs")
once("recoveryPage,trainingPage,clubPage][tabs.indexOf(tab)]",
     "recoveryPage,trainingPage,clubPage,boardPage,pressPage][tabs.indexOf(tab)]", "views")
once("[center,plantel,", "[center,squadPage,", "plantel")
once("const navGroups=[['Equipa',['Gabinete','Calendário','Plantel','Treino']]",
     "const navGroups=[['Equipa',['Gabinete','Plantel','Calendário','Treino']]", "nav-order")
once("['Clube',['Finanças','Mercado']]",
     "['Clube',['Objetivos da direção','Imprensa e adeptos','Finanças','Mercado']]", "nav-club")

# Gabinete: só próximo jogo, tarefas e dia a dia
once("    pendingActions(finished)+'</div>'+dailyFeed()+officeNumbers()+officeMediaPanel()+confidenceAlerts()+medicalAlerts()+\n"
     "    (finished?seasonReview():foldPanel('office-objectives','Objetivos da direção',boardPanel())+\n"
     "      foldPanel('office-training','Treino semanal',trainingPanel()))+\n"
     "    (!pause&&next?nextMatchLinks(calendar,next):'')+\n",
     "    pendingActions(finished)+'</div>'+dailyFeed()+\n", "office")
once("      '<p><strong>'+esc(name)+'</strong> retirou-se e saiu da base de dados ativa do jogo.</p>').join('')+'</section>':'')+\n"
     "    '<section class=\"panel open-panel\"><h2>Histórico da carreira</h2>'+(history||'<p>As épocas concluídas aparecem aqui.</p>')+'</section>';\n}",
     "      '<p><strong>'+esc(name)+'</strong> retirou-se e saiu da base de dados ativa do jogo.</p>').join('')+'</section>':'');\n}", "office-tail")

# Treino semanal como tarefa
once("  if(finished)rows.push(['Rever o fecho da época','season-review']);",
     "  if(!finished&&!nationalPause(state)&&!trainingLocked()){\n"
     "    const left=daysToEvent();\n"
     "    rows.push([left<=1?'Último dia para validar o treino semanal!':'Validar o treino semanal · '+left+' dias até ao jogo','Treino']);\n"
     "  }\n"
     "  if(finished)rows.push(['Rever o fecho da época','season-review']);", "task")
once("    '<div class=\"fixture bar\"><span>'+esc(name)+'</span><button data-act=\"open-pending\"",
     "    '<div class=\"fixture bar'+(name.startsWith('Último')?' task-urgent':'')+'\"><span>'+esc(name)+'</span><button data-act=\"open-pending\"", "task-row")
once("      if(target==='Treinador'){tab='Treinador';render();}",
     "      if(target==='Treinador'||target==='Treino'){tab=target;render();scrollTo(0,0);}\n"
     "      else if(target==='season-review'){tab='Objetivos da direção';render();scrollTo(0,0);}\n"
     "      else if(target==='confidence'){tab='Plantel';render();$('confidence')?.scrollIntoView?.({block:'start'});}", "pending-open")
# Lembrete no dia a dia
once("  const left=Math.round((healthDay()-day)/calendarDay),fixture=managedFixtures()[0];\n",
     "  const left=Math.round((healthDay()-day)/calendarDay),fixture=managedFixtures()[0];\n"
     "  if(fixture&&!nationalPause(state)&&left===1&&!trainingLocked())pushNews({kind:'training',mine:true,team:state.team,text:'Lembrete: hoje é o último dia para validar o treino semanal antes do jogo.'});\n", "reminder")

JS = r"""
// ===== V3.45 · Abas da direção e da imprensa =====
function squadPage(){return confidenceAlerts()+medicalAlerts()+plantel();}
function boardPage(){
  const finished=state.round===seasonLength;
  const history=state.history.map(h=>'<div class="fixture"><strong>'+h.year+'/'+(h.year+1)+' · '+esc(club(h.team??state.coach.appointments[0].team))+' · '+h.place+
    '.º lugar · '+esc(h.competition??'')+(h.movement===1?' · Subida':h.movement===-1?' · Descida':'')+'</strong><br><small>'+
    [...h.champions,...(h.regionalChampions??[])].map((id,i)=>clubs[id]?([...cups,...regionalLabels][i])+' — '+esc(club(id)):'').filter(Boolean).join('<br>')+'</small></div>').join('');
  return officeNumbers()+(finished?seasonReview():'<section class="panel open-panel board-page"><h2>Objetivos da direção</h2>'+boardPanel()+'</section>')+
    '<section class="panel open-panel"><h2>Histórico da carreira</h2>'+(history||'<p>As épocas concluídas aparecem aqui.</p>')+'</section>';
}
function pressPage(){return officeMediaPanel();}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.45 · Tarefa urgente ===== */
.fixture.task-urgent{border:1px solid #ffd56e;background:rgb(255 213 110 / .14);border-radius:10px;padding:8px 10px}
.fixture.task-urgent span{font-weight:800;color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.44", "Versão 3.45")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
