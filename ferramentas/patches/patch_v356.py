import pathlib, sys, json

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); DB = pathlib.Path(sys.argv[3])
html = SRC.read_text(encoding="utf-8")
db = DB.read_text(encoding="utf-8")
dbj = json.loads(db)
for old, new in dbj["literal"].items():
    for q in ('"', "'"):
        html = html.replace(q + old + q, q + new + q)

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# 1. Base de dados real: plantéis, nomes novos, clube novo, ranking
CLUBS_LINE = ".concat(additions,internationalClubs,japanClubs).map((entry,id)=>({...entry,id}));"
once(CLUBS_LINE, CLUBS_LINE + "\n// ===== V3.55 · Base de dados 2026-27 v9 =====\nconst realDb=" + db.replace("</", "<\\/") + ";\n"
     "for(const [id,name] of Object.entries(realDb.renames))clubs[id].name=name;\n"
     "for(const e of realDb.extra)clubs.push({...e,id:clubs.length});\n"
     "for(const c of clubs)c.roster=realDb.rosters[c.id]??[];\n"
     "for(const [name,points] of Object.entries(realDb.ranking))worldRanking[name]=[0,points];\n"
     "Object.entries(worldRanking).sort((a,b)=>b[1][1]-a[1][1]).forEach(([,row],i)=>{row[0]=i+1;});", "clubs")

once("const birthDates={", "const birthDates={}||{", "births")
once("const roster=c.roster.map(([name,role])=>({name,role,real:true}));",
     "const roster=c.roster.map(([name,role,db])=>({name,role,real:true,db}));", "roster")
once("return {...p,team:c.id,rating:reviewedRating(c,p,slot),age:null,fitness:100,goals:0};",
     "return applyRealData({...p,team:c.id,rating:reviewedRating(c,p,slot),age:null,fitness:100,goals:0});", "apply")
once("nationality:p.real?playerNationality({...p,id}):null}));",
     "nationality:p.nationality??(p.real?playerNationality({...p,id}):null)}));", "nat")
# validações: potencial para todos os jogadores reais e contratos até 3 épocas
once("(p.academy?Number.isInteger(p.potential)&&p.potential>=p.rating&&p.potential<=96:p.potential===null)",
     "(p.potential===null||Number.isInteger(p.potential)&&p.potential>=0&&p.potential<=100)", "pot")
once("p.contractEnd>=s.year&&p.contractEnd<=s.year+1)", "p.contractEnd>=s.year&&p.contractEnd<=s.year+6)", "contract")
once("Math.max(36,Math.min(ceiling,p.rating+change))", "Math.max(Math.min(36,p.rating),Math.min(ceiling,p.rating+change))", "floor")
# pavilhões e lotações da base nova para os clubes sem dados
once("  ids.map(id=>[id,{name,capacity,source}])));",
     "  ids.map(id=>[id,{name,capacity,source}])));\n"
     "for(const [id,info] of Object.entries(realDb.info))if(info[1])clubArenas.set(Number(id),{name:info[1],capacity:info[2]||null,source:null});", "arenas")
once("  return parent?[[c.id,parent.id]]:[];\n}));", "  return parent?[[c.id,parent.id]]:[];\n}));\nparentOf.clear();for(const [id,parent] of Object.entries(realDb.parents))parentOf.set(Number(id),parent);", "parents")
# orçamento como capital inicial
once("const base=Math.round(([0,27000,20000,15000][clubTier(s,c.id)]+clubReputation(s,c.id)**2*17)/1000)*1000;", "const base=realDb.info[c.id]?.[5]??Math.round(([0,27000,20000,15000][clubTier(s,c.id)]+clubReputation(s,c.id)**2*17)/1000)*1000;", "budget")
# salários reais por jornada (mensal x 12 / jornadas da época)
once("const amount=Math.round((p.real?55+p.rating*2:100)*divisor);", "if(p.wage)continue;\n    const amount=Math.round((p.real?55+p.rating*2:100)*divisor);", "wages")
once("function payClubs(){\n", "function payClubs(){\n  payMonthlyWages();\n", "payhook")
once("\n  moodDay(state.today);\n", "\n  moodDay(state.today);\n  payMonthlyWages();\n", "dayhook")
once("'<div class=\"pc-contract\"><small>Contrato</small><b>'+contractLabel(p)+'</b></div>'", "'<div class=\"pc-contract\"><small>Contrato</small><b>'+contractLabel(p)+(p.wage?' · '+p.wage.toLocaleString('pt-PT')+' €/mês':'')+'</b></div>'+(p.bTeams?.some(t=>owningClub(t)===owningClub(p.team))?'<p class=\"pc-bteam\">Inscrito também na '+p.bTeams.filter(t=>owningClub(t)===owningClub(p.team)).map(t=>esc(club(t))).join(', ')+'</p>':'')", "wagecard")
once("'<h2>'+esc(club(state.team))+'</h2><div class=\"fx-switch\">'+[['all'", "'<h2>'+esc(club(state.team))+'</h2>'+clubFacts(state.team)+'<div class=\"fx-switch\">'+[['all'", "facts")
once("const locationGroups=[\n", "const locationGroups=[\n  [[227],\"Giovinazzo\",41.19,16.67,\"\"],\n", "loc")
# número e mão no cartão
once("'<p class=\"pc-sub\">'+esc(p.nationality??'Por confirmar')+' · '+p.age+' anos</p>'",
     "'<p class=\"pc-sub\">'+(p.shirt?'<b class=\"pc-num\">'+p.shirt+'</b> ':'')+esc(p.nationality??'Por confirmar')+' · '+p.age+' anos'+(p.hand?' · '+(p.hand==='Esquerda'?'Canhoto':'Destro'):'')+'</p>'", "card")

JS = r"""
// ===== V3.55 · Jogadores reais (nível, potencial, atributos, contratos) =====
function applyRealData(p){
  const r=p.db===undefined?null:realDb.players[p.db];
  if(!r){delete p.db;return p;}
  const [ca,pa,birth,nat,until,num,left,value,wage,attrs,bTeams]=r;
  p.rating=Math.max(5,Math.min(99,Math.round(ca*5)));
  p.baseRating=p.rating;
  p.potential=Math.max(p.rating,Math.min(100,Math.round(pa*5)));
  p.birth=birth;p.simulatedAge=false;p.nationality=nat;
  p.contractEnd=Math.max(2026,until-1);
  p.shirt=num;p.hand=left?'Esquerda':'Direita';p.dbValue=value;p.wage=wage;if(bTeams?.length)p.bTeams=bTeams;
  p.directFreeHit=p.role==='GR'?Math.max(15,Math.min(60,Math.round(ca*5)-30)):Math.max(15,Math.min(95,attrs[realDb.fp.indexOf('Livres diretos')]*5));
  return p;
}
function realAttrs(p){
  const r=p&&p.db!==undefined?realDb.players[p.db]:null;
  if(!r)return null;
  const keys=p.role==='GR'?realDb.gk:realDb.fp;
  if(r[9].length!==keys.length)return null;
  const shift=(p.rating-(p.baseRating??p.rating))/5;
  return Object.fromEntries(keys.map((k,i)=>[k,Math.max(1,Math.min(20,Math.round(r[9][i]+shift)))]));
}
function skillValues(p){
  const a=realAttrs(p);
  if(!a){
    const base=p.rating/5;
    const skills=Object.fromEntries(Object.entries(skillProfiles[p.role]).map(([key,bias],index)=>[
      key,Math.max(0,Math.min(20,Math.round(base+bias+((p.id*11+index*7)%5-2)*.55)))
    ]));
    return {...skills,direct:scale20(p.directFreeHit)};
  }
  const m=(...k)=>Math.round(k.reduce((s,x)=>s+a[x],0)/k.length);
  if(p.role==='GR')return {reflexes:a['Reflexos'],positioning:a['Colocação'],oneOnOne:a['1 contra 1'],distribution:a['Reposição'],
    directStops:a['Defesa de livres/penáltis'],direct:scale20(p.directFreeHit)};
  return {marking:a['Marcação'],tackling:a['Desarme'],passing:a['Passe'],vision:a['Visão de jogo'],positioning:a['Posicionamento'],
    speed:m('Velocidade','Aceleração'),finishing:m('Remate','Drible'),shooting:a['Remate'],movement:m('Antecipação','Condução'),direct:scale20(p.directFreeHit)};
}
function attributePanel(p){
  const a=realAttrs(p);
  if(!a)return '<details><summary>Ver atributos</summary><dl class="attributes">'+Object.entries(skillValues(p)).map(([skill,value])=>
    '<div><dt>'+skillNames[skill]+'</dt><dd>'+value+' / 20</dd></div>').join('')+'</dl></details>';
  a['Livres diretos']&&(a['Livres diretos']=scale20(p.directFreeHit));
  const pot=p.potential?'<div class="attr-pot"><dt>Potencial</dt><dd>'+scale20(p.potential)+' / 20</dd></div>':'';
  return '<details><summary>Ver atributos</summary><dl class="attributes">'+pot+Object.entries(a).map(([k,v])=>
    '<div class="'+(v>=16?'attr-hi':v<=8?'attr-lo':'')+'"><dt>'+esc(k)+'</dt><dd>'+v+' / 20</dd></div>').join('')+'</dl></details>';
}
function price(p){
  const formula=Math.max(250,Math.round((Math.max(0,p.rating-40))**2/10)*250);
  if(!p.dbValue)return formula;
  const k=Math.pow(1.07,p.rating-(p.baseRating??p.rating))*(p.age>=33?.8:1);
  return Math.max(250,Math.round(p.dbValue*k/250)*250);
}
function clubFacts(id){
  const i=realDb.info[id];
  if(!i)return '';
  const bits=[i[0],i[3]?'Fundado em '+i[3]:'',i[1]?i[1]+(i[2]?' · '+i[2].toLocaleString('pt-PT')+' lugares':''):'',i[5]?'Orçamento '+i[5].toLocaleString('pt-PT')+' €':''].filter(Boolean);
  return '<p class="club-facts">'+bits.map(esc).join(' · ')+'</p>';
}
// Salários mensais da base de dados (pagos no início de cada mês, de agosto a junho)
function payMonthlyWages(){
  if(!state?.today||!state.finances)return;
  const d=new Date(state.today),key=d.getUTCFullYear()*12+d.getUTCMonth();
  if(state.wageMonth===undefined){state.wageMonth=key;return;}
  if(key<=state.wageMonth)return;
  for(let m=state.wageMonth+1;m<=key;m++){
    if(m%12===6)continue; // julho: férias
    const wage=new Map();
    const loans=new Map((state.loans??[]).filter(l=>l.minutes===null).map(l=>[l.player,l]));
    for(const p of state.players){
      if(!p.wage||p.retired||p.team<0)continue;
      const loan=loans.get(p.id),payer=owningClub(p.team),share=loan?Math.round(p.wage*loan.share/100):p.wage;
      wage.set(payer,(wage.get(payer)??0)+share);
      if(loan){const parent=owningClub(loan.parent);wage.set(parent,(wage.get(parent)??0)+p.wage-share);}
    }
    const label=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'][m%12];
    for(const [team,amount] of wage)if(state.finances[team])postFinance(state,team,'payroll',-amount,'Salários de '+label);
  }
  state.wageMonth=key;
}
// Árbitros da base de dados: dupla do país da casa (ou de um país neutro nas provas internacionais)
function gameReferees(game){
  const list=realDb.referees;
  if(!list?.length)return null;
  const hc=clubs[game.home]?.country,ac=clubs[game.away]?.country;
  const home=countries[hc],away=countries[ac];
  let pool=hc===ac&&!game.neutral?list.filter(r=>r[0]===home):list.filter(r=>r[0]!==home&&r[0]!==away&&['Portugal','Espanha','Itália','França','Suíça','Alemanha','Argentina'].includes(r[0]));
  if(pool.length<2)pool=list.filter(r=>r[0]!==home&&r[0]!==away);
  if(pool.length<2)return null;
  const seed=[game.home,game.away,game.round??0,game.slot??0,state?.year??0,String(game.label??'').length].reduce((s,x)=>(s*31+Number(x)+7)%1000003,17);
  const a=seed%pool.length,b=(a+1+(seed>>3)%(pool.length-1))%pool.length;
  return [pool[a],pool[b]];
}
function bugVenue(game,final){
  try{
    const venue=gameVenue(game),e=final&&game.finance?game.finance:gameEconomics(game);
    const place=venue.name??(venue.city?'Pavilhão de '+venue.city:'Pavilhão por confirmar');
    const fill=e?.capacity?Math.round(100*e.attendance/e.capacity):null;
    const refs=gameReferees(game);
    return '<span class="bug-venue"><b>'+esc(place)+'</b>'+(e?'<em>'+(final?'':'≈ ')+e.attendance.toLocaleString('pt-PT')+' / '+e.capacity.toLocaleString('pt-PT')+' lugares'+(fill!==null?' · '+fill+'%':'')+'</em>':'')+
      (refs?'<em class="bug-refs">Árbitros · '+refs.map(r=>esc(r[1])).join(' e ')+(refs[0][0]!==countries[clubs[game.home]?.country]?' ('+esc(refs[0][0])+')':'')+'</em>':'')+'</span>';
  }catch{return '';}
}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.55 · Base de dados real ===== */
.pc-num{display:inline-grid;place-items:center;min-width:1.6em;padding:0 .3em;margin-right:2px;border-radius:6px;background:#ffd56e22;color:#ffd56e;font-weight:800;font-variant-numeric:tabular-nums}
.attributes .attr-hi dd{color:#7be0a0;font-weight:800}
.attributes .attr-lo dd{color:#ff8f8f}
.attributes .attr-pot dd{color:#ffd56e;font-weight:800}
.bug-refs{display:block;opacity:.85}
.pc-bteam{margin:4px 0 0;font-size:.72rem;color:#9fd3ff}
.club-facts{margin:2px 0 8px;font-size:.78rem;color:var(--muted)}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.54", "Versão 3.56")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
