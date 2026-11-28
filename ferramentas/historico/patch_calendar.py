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

# Nova página «Calendário»
once("const tabs=['Gabinete','Plantel','Finanças','Ligas','Taças','Seleções','World','Europa-WSE','América-CPRS','Mercado','Treinador','Ranking Clubes'];",
     "const tabs=['Gabinete','Plantel','Finanças','Ligas','Taças','Seleções','World','Europa-WSE','América-CPRS','Mercado','Treinador','Ranking Clubes','Calendário'];",
     "tabs")
once("const navGroups=[['Equipa',['Gabinete','Plantel']],",
     "const navGroups=[['Equipa',['Gabinete','Calendário','Plantel']],", "nav")
once("[center,plantel,finances,standings,nationalCups,international,world,europa,america,market,coachView,clubRankingPanel][tabs.indexOf(tab)]()",
     "[center,plantel,finances,standings,nationalCups,international,world,europa,america,market,coachView,clubRankingPanel,calendarPage][tabs.indexOf(tab)]()",
     "views")

# Gabinete: o calendário completo e os resumos saem daqui e dão lugar a um atalho
once("""    foldPanel('office-calendar','Calendário completo da equipa',
      '<p>As eliminatórias entram no calendário assim que os adversários são definidos.</p>'+
      '<div class="scroll"><table><thead><tr><th>Data</th><th>Competição</th><th>Jogo / Resultado</th></tr></thead><tbody>'+schedule+
      '</tbody></table></div>')+
    (archive.length?foldPanel('office-archive','Resumos dos jogos',resultTabs('gabinete-'+state.team,archive)):'')+""",
     """    calendarShortcut(calendar)+""", "office")

JS = r"""
// ===== V3.7 · Página do calendário com resumos dos jogos =====
let calendarGame=null;
function calendarKey(g){return [g.label,g.round,g.home,g.away].join('|');}
function isPlayed(g){return Number.isInteger(g.a)&&Number.isInteger(g.b);}
function calendarPage(){
  const calendar=teamCalendar();
  const selected=calendarGame?calendar.find(g=>calendarKey(g)===calendarGame&&isPlayed(g)&&Array.isArray(g.events)):null;
  const played=calendar.filter(isPlayed).length;
  const rows=calendar.map(g=>{
    const done=isPlayed(g),open=selected===g;
    return '<tr'+(open?' class="mine"':'')+'><td>'+matchDate(g)+'</td><td>'+esc(g.label)+(g.stage?' · '+esc(g.stage):'')+'</td><td>'+
      (done?result(g):esc(club(g.home))+' × '+esc(club(g.away)))+'</td><td>'+
      (done&&Array.isArray(g.events)?'<button data-act="calendar-game" data-key="'+esc(calendarKey(g))+'"'+(open?' aria-pressed="true"':'')+'>Ver resumo</button>':
        done?'<small>Sem resumo</small>':'<small>Por jogar</small>')+'</td></tr>';
  }).join('');
  return (selected?calendarSummary(selected):'')+
    '<section class="panel open-panel"><div class="bar"><h2>Calendário da equipa</h2><span>'+played+' de '+calendar.length+' jogos disputados</span></div>'+
    '<p>As eliminatórias entram no calendário assim que os adversários são definidos. Nos jogos já disputados, carrega em «Ver resumo».</p>'+
    '<div class="scroll"><table><thead><tr><th>Data</th><th>Competição</th><th>Jogo / Resultado</th><th>Resumo</th></tr></thead><tbody>'+rows+
    '</tbody></table></div></section>';
}
function calendarSummary(g){
  const goals=g.events.filter(e=>e.type==='goal');
  return '<section class="panel open-panel" id="calendarSummary"><div class="bar"><h2>Resumo do jogo</h2><button data-act="calendar-close">Fechar resumo</button></div>'+
    '<div class="eyebrow">'+esc(g.label)+(g.stage?' · '+esc(g.stage):'')+' · '+matchDate(g)+'</div><div class="score">'+result(g)+'</div>'+
    (g.fouls?'<p>'+faultSummary(g)+'</p>':'')+
    '<h3>Marcha do marcador</h3>'+(goals.length?goals.map(e=>matchEvents(g,[e])).join(''):'<p>Sem golos.</p>')+
    '<h3>Todos os acontecimentos</h3>'+matchEvents(g)+'</section>';
}
function calendarShortcut(calendar){
  const next=calendar.filter(g=>!isPlayed(g)).slice(0,3),played=calendar.filter(isPlayed).length;
  return '<section class="panel open-panel"><div class="bar"><h2>Calendário da equipa</h2><button data-act="tab" data-id="'+tabs.indexOf('Calendário')+'">Abrir calendário</button></div>'+
    (next.length?'<h3>Próximos jogos</h3>'+next.map(g=>'<div class="fixture">'+matchDate(g)+' · '+esc(g.label)+(g.stage?' · '+esc(g.stage):'')+' · '+
      esc(club(g.home))+' × '+esc(club(g.away))+'</div>').join(''):'<p>Sem jogos marcados.</p>')+
    '<p><small>'+played+(played===1?' jogo disputado':' jogos disputados')+'. Os resumos estão no calendário.</small></p></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

once("    case 'press':answerPress(id);break;",
     "    case 'press':answerPress(id);break;\n"
     "    case 'calendar-game':calendarGame=button.dataset.key;render();$('calendarSummary')?.scrollIntoView({block:'start'});break;\n"
     "    case 'calendar-close':calendarGame=null;render();break;", "handlers")

OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
