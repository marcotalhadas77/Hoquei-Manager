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

once("'Recuperação','Treino'];", "'Recuperação','Treino','Ficha do clube'];", "tabs")
once("recoveryPage,trainingPage][tabs.indexOf(tab)]()", "recoveryPage,trainingPage,clubPage][tabs.indexOf(tab)]()", "views")
once("  renderView();\n",
     "  renderView();\n  if(state&&!titleOpen&&!careerMenuOpen&&!state.match&&!state.matchSummary)linkClubs($('app'));\n", "linkify")
once("    case 'scout-view':",
     "    case 'club':if(clubs[id]){if(tab!=='Ficha do clube')clubBackTab=tab;clubProfile=id;tab='Ficha do clube';render();scrollTo(0,0);}break;\n"
     "    case 'club-back':tab=tabs.includes(clubBackTab)&&clubBackTab!=='Ficha do clube'?clubBackTab:'Gabinete';render();scrollTo(0,0);break;\n"
     "    case 'scout-view':", "handlers")

CSS = r"""
/* ===== V3.13 · Ficha do clube ===== */
button.club-link,button.club-link:hover:not(:disabled){display:inline;background:none;border:0;padding:0;margin:0;font:inherit;color:inherit;cursor:pointer;
  text-decoration:underline;text-decoration-style:dotted;text-decoration-color:color-mix(in srgb,currentColor 45%,transparent);text-underline-offset:.2em;border-radius:3px;text-align:inherit}
button.club-link:hover:not(:disabled){color:var(--club-glow);text-decoration-style:solid}
button.club-link:focus-visible{outline:2px solid var(--club-glow);outline-offset:2px}
.club-hero{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:20px;align-items:center;
  background:linear-gradient(120deg,color-mix(in srgb,var(--team) 38%,rgb(16 23 33 / .92)) 0%,var(--card) 70%)}
.club-hero .crest-badge{filter:drop-shadow(0 10px 22px #000c)}
.club-name{font-size:clamp(1.9rem,3.6vw,2.9rem);line-height:1.05;margin:.2rem 0 .4rem;letter-spacing:-.02em}
.club-hero p{margin:.2rem 0}
.club-colors{display:flex;gap:6px;margin-top:8px}
.club-colors i{width:22px;height:22px;border-radius:6px;border:1px solid #ffffff40}
.club-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-items:start;margin-bottom:16px}
.club-grid>.panel{margin:0}
.star-card{display:grid;gap:6px}
.star-card .star-name{font-size:1.35rem;font-weight:800;line-height:1.15}
.star-rating{font-size:2.4rem;font-weight:800;line-height:1;color:var(--team)}
.trophy-list{display:grid;gap:6px;margin:0;padding:0;list-style:none}
.trophy-list li{display:flex;justify-content:space-between;gap:10px;padding:8px 10px;border-radius:10px;background:var(--bg);border:1px solid var(--line)}
.squad-roster td{vertical-align:middle}
.squad-roster .energy{width:90px;grid-column:auto}
.squad-roster tr.star td:first-child{font-weight:800}
@media(max-width:1000px){.club-grid{grid-template-columns:minmax(0,1fr)}.club-hero{grid-template-columns:minmax(0,1fr);justify-items:start}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")

JS = r"""
// ===== V3.13 · Nomes de clubes clicáveis e ficha do clube =====
let clubProfile=null,clubBackTab='Gabinete',clubNamePattern=null,clubByName=null;
function linkClubs(root){
  if(!clubNamePattern){
    clubByName=new Map();
    for(const c of clubs)if(!clubByName.has(c.name))clubByName.set(c.name,c.id);
    const names=[...clubByName.keys()].sort((a,b)=>b.length-a.length).map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));
    clubNamePattern=new RegExp('(?<![\\p{L}\\p{N}])('+names.join('|')+')(?![\\p{L}\\p{N}])','gu');
  }
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:node=>
    !node.nodeValue.trim()||node.parentElement?.closest('button,a,select,option,textarea,svg,label,script,style,.club-link,.side-nav,.club-hero,.match-banner .banner-team')?
      NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const nodes=[];
  while(walker.nextNode())nodes.push(walker.currentNode);
  for(const node of nodes){
    const text=node.nodeValue;
    clubNamePattern.lastIndex=0;
    if(!clubNamePattern.test(text))continue;
    clubNamePattern.lastIndex=0;
    const fragment=document.createDocumentFragment();
    let last=0;
    for(const match of text.matchAll(clubNamePattern)){
      fragment.append(text.slice(last,match.index));
      const link=document.createElement('button');
      link.type='button';link.className='club-link';link.dataset.act='club';link.dataset.id=clubByName.get(match[1]);
      link.textContent=match[1];link.title='Ver a ficha de '+match[1];
      fragment.append(link);
      last=match.index+match[1].length;
    }
    fragment.append(text.slice(last));
    node.replaceWith(fragment);
  }
}
function clubTitles(id){
  const titles=[];
  for(const h of state.history??[]){
    (h.champions??[]).forEach((winner,i)=>{if(winner===id&&cups[i])titles.push({year:h.year,label:cups[i]});});
    (h.regionalChampions??[]).forEach((winner,i)=>{if(winner===id&&regionalLabels[i])titles.push({year:h.year,label:regionalLabels[i]});});
  }
  for(const cup of allCupEditions())if(cup.champion===id)titles.push({year:state.year,label:cup.label});
  for(const t of state.coach?.seasons??[])if(state.coach.appointments?.some(a=>a.team===id&&a.year===t.year))
    for(const label of t.titles??[])if(!titles.some(x=>x.year===t.year&&x.label===label))titles.push({year:t.year,label});
  return titles.sort((a,b)=>b.year-a.year);
}
function clubPage(){
  const id=clubProfile;
  if(!clubs[id])return '<section class="panel open-panel"><h2>Ficha do clube</h2><p>Carrega no nome de um clube em qualquer página para veres a ficha dele.</p></section>';
  const c=clubs[id],tint=crestTint(id),mine=id===state.team;
  const group=membership(state.groups,id),rows=group>=0?table(group):[],row=rows.find(r=>r.id===id),place=rows.indexOf(row)+1;
  const arena=clubArenas.get(id),city=travelLocations.get(id)?.city,rank=worldRanking[c.name];
  const players=squad(id).filter(p=>!p.retired).sort((a,b)=>(a.role==='GR'?0:1)-(b.role==='GR'?0:1)||b.rating-a.rating);
  const ages=players.map(p=>p.age).filter(Number.isFinite);
  const avgAge=ages.length?(ages.reduce((s,v)=>s+v,0)/ages.length).toFixed(1).replace('.',','):'—';
  const star=[...players].sort((a,b)=>b.rating-a.rating||(b.goals??0)-(a.goals??0))[0];
  const scorer=[...players].sort((a,b)=>(b.goals??0)-(a.goals??0))[0];
  const recent=state.games.filter(g=>[g.home,g.away].includes(id)&&isPlayed(g)).slice(-5);
  const meetings=mine?[]:[...state.games,...teamCalendar()].filter((g,i,all)=>isPlayed(g)&&[g.home,g.away].includes(id)&&[g.home,g.away].includes(state.team)&&
    all.findIndex(x=>x.home===g.home&&x.away===g.away&&x.label===g.label&&x.round===g.round)===i);
  const h2h={v:0,e:0,d:0};
  for(const g of meetings)h2h[teamResult(g).r]++;
  const trip=mine?null:travelBudget(state.team,travelLocations.get(id));
  const titles=clubTitles(id);
  const profile=opponentProfile(id);
  const formChips=recent.length?'<ol>'+recent.map(g=>{
    const home=g.home===id,gf=home?g.a:g.b,ga=home?g.b:g.a,r=gf>ga?'v':gf<ga?'d':'e';
    return '<li class="form-'+r+'" title="'+esc(club(home?g.away:g.home))+' '+gf+'–'+ga+'">'+r.toUpperCase()+'</li>';
  }).join('')+'</ol>':'<small>Sem jogos na liga.</small>';
  return '<section class="panel club-hero" style="--team:'+tint.club+'">'+crestBadge(id,120)+
    '<div><div class="eyebrow">'+esc(countries[c.country]??'')+(group>=0?' · '+esc(leagues[group]):'')+'</div>'+
    '<h2 class="club-name">'+esc(c.name)+'</h2>'+
    '<p>'+(city?esc(city)+' · ':'')+(arena?esc(arena.name)+(arena.capacity?' · '+arena.capacity+' lugares':''):'Pavilhão por confirmar')+'</p>'+
    '<div class="club-colors" aria-label="Cores do emblema"><i style="background:'+tint.club+'"></i><i style="background:'+tint.soft+'"></i>'+
    (mine?'<span class="status-pill ready">A tua equipa</span>':'')+'</div></div>'+
    '<button data-act="club-back">Voltar</button></section>'+
    '<section class="panel office-numbers"><dl>'+
    '<div><dt>Posição na liga</dt><dd>'+(row&&row.j?place+'.º · '+row.p+' pts':'Por começar')+'</dd></div>'+
    '<div><dt>Ranking mundial de clubes</dt><dd>'+(rank?rank[0]+'.º':'—')+'</dd></div>'+
    '<div><dt>Nível do plantel</dt><dd>'+scale20(squadStrength(id))+'/20</dd></div>'+
    '<div><dt>Idade média</dt><dd>'+avgAge+'</dd></div>'+
    '<div><dt>Jogadores</dt><dd>'+players.length+'</dd></div></dl></section>'+
    '<div class="club-grid">'+
    (star?'<section class="panel open-panel star-card" style="--team:'+tint.club+'"><h2>Jogador-estrela</h2><span class="star-rating">'+scale20(star.rating)+'<small>/20</small></span>'+
      '<span class="star-name">'+esc(star.name)+'</span><small>'+roles[star.role]+(Number.isFinite(star.age)?' · '+star.age+' anos':'')+' · '+(star.goals??0)+' golos esta época</small>'+
      (scorer&&scorer!==star&&(scorer.goals??0)>0?'<p><small>Melhor marcador: <strong>'+esc(scorer.name)+'</strong> · '+scorer.goals+' golos</small></p>':'')+'</section>':'')+
    '<section class="panel open-panel"><h2>Estilo e forma</h2>'+
    (mine?'<p>É a tua equipa: o estilo é o que escolhes na tática.</p>':'<p><strong>'+esc(profile.label)+'</strong> · '+esc(profile.hint)+'</p>')+
    '<div class="office-form"><span>Últimos jogos</span>'+formChips+'</div>'+
    (row&&row.j?'<p><small>'+row.f+' golos marcados · '+row.a+' sofridos na liga</small></p>':'')+'</section>'+
    '<section class="panel open-panel"><h2>'+(mine?'Palmarés na carreira':'Contigo e com a tua equipa')+'</h2>'+
    (mine?'':'<div class="record"><div class="v"><b>'+h2h.v+'</b><small>Vitórias tuas</small></div><div><b>'+h2h.e+'</b><small>Empates</small></div><div class="d"><b>'+h2h.d+'</b><small>Derrotas</small></div></div>'+
      (trip?'<p><small>Viagem desde o teu pavilhão: <strong>'+trip.km+' km</strong> · '+esc(trip.mode)+(trip.nights?' · '+trip.nights+(trip.nights===1?' noite':' noites'):'')+'</small></p>':''))+
    (titles.length?'<ul class="trophy-list">'+titles.slice(0,6).map(t=>'<li><span>'+esc(t.label)+'</span><strong>'+t.year+'/'+String(t.year+1).slice(-2)+'</strong></li>').join('')+'</ul>':
      '<p><small>Sem títulos conquistados desde o início da tua carreira.</small></p>')+'</section></div>'+
    '<section class="panel open-panel"><h2>Plantel</h2><div class="scroll"><table class="squad-roster"><thead><tr><th>Jogador</th><th>Posição</th><th>Nacionalidade</th><th>Idade</th><th>Nível</th><th>Energia</th><th>Golos</th><th>Contrato até</th></tr></thead><tbody>'+
    players.map(p=>'<tr'+(p===star?' class="star"':'')+'><td>'+esc(p.name)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+esc(p.nationality??'—')+'</td><td>'+(Number.isFinite(p.age)?p.age:'—')+
      '</td><td>'+scale20(p.rating)+'/20</td><td>'+energyBar(p.fitness)+'</td><td>'+(p.goals??0)+'</td><td>'+(p.contractEnd?p.contractEnd+'/'+String(p.contractEnd+1).slice(-2):'—')+'</td></tr>').join('')+
    '</tbody></table></div></section>';
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
html = html.replace("Versão 3.12", "Versão 3.13")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
