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

once("  if(el.id==='calComp'){", "  if(el.id==='cupCountry'&&[0,1,3].includes(Number(el.value))){nationalCupCountry=Number(el.value);cupPick=null;render();}\n"
     "  if(el.id==='cupPick'){cupPick=el.value;render();}\n  if(el.id==='calComp'){", "change")

JS = r"""
// ===== V3.52 · Taças no estilo das ligas, por país =====
let cupPick=null;
function countryCups(country){
  const list=openingCupRules.filter(rule=>rule.country===country).map(rule=>{
    const cup=state.openingCups?.find(c=>c.label===rule.label);
    let intro='';
    if(cup){const venue=openingVenue(cup);intro='<p>Sede · '+esc(venue.name??venue.city)+'</p><p>Participantes · '+cup.entrants.map(id=>esc(club(id))).join(' · ')+'</p>';}
    return {rule,cup,intro};
  });
  const national={0:[portugueseCup,state.portugueseCup],1:[spanishCup,state.spanishCup],3:[frenchCup,state.frenchCup]}[country];
  if(national){
    const [rule,cup]=national;
    let intro='',r=rule;
    if(cup&&country===1){intro=cup.entrants.length?'<p>Apurados · '+cup.entrants.map(id=>esc(club(id))).join(', ')+'</p>':'<p>O sorteio é realizado após a primeira volta da OK Liga.</p>';
      r={...rule,title:rule.title+' Sede simulada · '+esc(club(cup.host))+'. O anfitrião ocupa a oitava vaga se estiver fora dos oito primeiros.'};}
    if(cup&&country===3)intro='<p>Entrada direta nos quartos · '+cup.byes.map(id=>esc(club(id))).join(', ')+'</p>';
    list.push({rule:r,cup,intro});
  }
  return list;
}
function cupEntries(cup,rule){
  return [...new Set(cup.schedule.map(g=>g.slot))].sort((a,b)=>a-b).map(slot=>{
    const fixtures=cup.schedule.filter(g=>g.slot===slot);
    const stages=fixtures.map(g=>g.stage);
    const first=stages[0];
    const label=first.startsWith('Grupo ')?first.split(' · ')[1]:
      first.startsWith('Fase regional')?'Regional · '+first.split(' · ').at(-1):
      new Set(stages).size>1?'Jogos de classificação e '+(stages.includes('Final')?'final':'meias-finais'):first;
    return {label,played:cup.games.some(g=>g.slot===slot),games:fixtures.map(g=>{const r=cup.games.find(x=>compareCupGame(g,x));return r?{...g,...r,label:rule.label}:{...g,label:rule.label};})};
  });
}
function cupBracket(cup,rule){
  const stages=[];
  for(const g of [...cup.schedule].sort((a,b)=>a.slot-b.slot)){
    if(g.stage.startsWith('Grupo'))continue;
    let s=stages.find(x=>x.name===g.stage);
    if(!s)stages.push(s={name:g.stage,games:[]});
    const r=cup.games.find(x=>compareCupGame(g,x));
    s.games.push(r?{...g,...r}:g);
  }
  if(!stages.length)return '';
  return stages.map(s=>'<div class="fx-dayhead">'+esc(s.name)+'</div>'+s.games.map(g=>{
    const done=isPlayed(g),w=g.winner??(done?(g.a>g.b?g.home:g.b>g.a?g.away:null):null);
    const side=id=>'<span class="ko-team'+(w===id?' win':'')+(id===state.team?' mine':'')+'">'+crestBadge(id,22)+'<b>'+esc(club(id))+'</b></span>';
    return '<div class="ko-tie">'+side(g.home)+'<span class="ko-score">'+(done?g.a+'–'+g.b+(g.penaltyScore?'<small>pen. '+g.penaltyScore.join('–')+'</small>':''):'vs')+'</span>'+side(g.away)+'</div>';
  }).join('')).join('');
}
function nationalCups(){
  const country=nationalCupCountry,list=countryCups(country);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=(list.find(x=>x.cup&&[...x.cup.schedule].some(g=>[g.home,g.away].includes(state.team)))??list[0]).rule.label;
  const pick=list.find(x=>x.rule.label===cupPick),{rule,cup,intro}=pick;
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3].map(id=>option(id,countries[id],country)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · '+countries[country]+' · Época '+state.year+'/'+String(state.year+1).slice(-2);
  if(!cup)return compHero(rule.label,season,controls)+'<section class="fx-month"><header><span>'+esc(rule.label)+'</span></header><p class="fx-empty">Esta competição entra no calendário no início da próxima época.</p></section>';
  const champ=cup.champion===null?'':'<div class="comp-champ">'+crestBadge(cup.champion,26)+'<span>Campeão · <strong>'+esc(club(cup.champion))+'</strong></span></div>';
  const groups=cup.groups.map((group,i)=>'<div class="fx-dayhead">Grupo '+String.fromCharCode(65+i)+'</div>'+
    fxTable(competitionTable(group,cup.games.filter(g=>g.stage.startsWith('Grupo'))),{full:false,zones:r=>r<2?'z-top':''})).join('');
  const bracket=cupBracket(cup,rule);
  const left='<section class="fx-month"><header><span>'+(groups?'Grupos e eliminatórias':'Quadro da taça')+'</span><small>'+(cup.champion===null?'Em disputa':'Concluída')+'</small></header>'+
    (groups+bracket||'<p class="fx-empty">O quadro é definido mais tarde.</p>')+
    '<div class="comp-text"><p>'+rule.title+'</p>'+intro+'</div></section>';
  return compHero(rule.label,season,controls,champ)+
    '<div class="comp-grid">'+left+'<section class="fx-month"><header><span>Jogos e resultados</span><small>Dia, hora e resultados</small></header>'+resultTabs(rule.label,cupEntries(cup,rule))+'</section></div>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.52 · Quadro das taças ===== */
.ko-tie{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:10px;padding:8px 16px;border-top:1px solid #ffffff0a}
.ko-team{display:flex;align-items:center;gap:8px;min-width:0;color:var(--muted)}
.ko-team:last-child{flex-direction:row-reverse;text-align:right}
.ko-team b{font-weight:600;overflow-wrap:anywhere}
.ko-team.win{color:var(--ink)}
.ko-team.win b{font-weight:800}
.ko-team.mine b{color:#ffd56e}
.ko-score{display:grid;justify-items:center;min-width:3.6rem;padding:3px 10px;border-radius:9px;background:#00000080;border:1px solid #ffffff1a;font-weight:800;font-variant-numeric:tabular-nums}
.ko-score small{font-size:.62rem;font-weight:600;color:var(--muted)}
.comp-grid .comp-text{border-top:1px solid #ffffff14}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.51", "Versão 3.52")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
