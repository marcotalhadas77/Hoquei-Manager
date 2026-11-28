import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# ---- 1. Só jogadores da base: sem "sem ficha" nem formação inicial ----
once("while(keeperCount<2){", "while(false&&keeperCount<2){", "nofillGK")
once("while(roster.length<10){", "while(false&&roster.length<10){", "nofill")
once("const rosterSize=c=>Math.max(10,c.roster.length+Math.max(0,2-c.roster.filter(p=>p[1]==='GR').length));",
     "const rosterSize=c=>c.roster.length;", "rostersize")
once("  promoteAcademy(s,3);\n", "", "noacademy")
once("  promoteAcademy(state,4);\n", "  promoteAcademy(state,5);\n", "youth")
once("contractEnd:s.year+1,lastMove:null});", "contractEnd:s.year+1,lastMove:null,wage:youthWage(team),prep:45,morale:70});", "youthwage")

once("if(p.real&&duplicateRosterEntry(p,c))p=replaceDuplicatePlayer(p,slot);", "", "nodup")
once("function ensureToday(){", "function ensureToday(){\n  if(state&&state.condYear!==state.year)setTimeout(()=>{updateCondition();},0);", "condinit")
# ---- 2. Todos os atributos no motor ----
once("const score=({p,skills},keys)=>average(keys.map(key=>skills[key]))*5*(.65+.0035*p.fitness)*(1+((p.confidence??70)-70)*.0018+playerForm(p)*.006);",
     "const teamMult=teamSpirit(five);\n  const score=({p,skills},keys)=>average(keys.map(key=>skills[key]))*5*(.65+.0035*p.fitness)*playerMult(p)*teamMult;", "score")
once("*(.65+.0035*keeper.fitness)*(1+playerForm(keeper)*.006);", "*(.65+.0035*keeper.fitness)*playerMult(keeper)*teamMult;", "keeping")
once("p.fitness=Math.max(12,p.fitness-load*keeperFactor*minutes/matchLength);",
     "p.fitness=Math.max(12,p.fitness-load*keeperFactor*staminaFactor(p)*minutes/matchLength);", "stamina")
once("return .00045+(100-p.fitness)*.000010+(returningOn(p,day)?.00085:0);",
     "return (.00045+(100-p.fitness)*.000010+(returningOn(p,day)?.00085:0))*injuryProneness(p);", "injury")
once("  const draw=Math.random();\n  if(draw<.075)addCard(live,side,'blue');", "  const draw=Math.random()*sideDiscipline(live,side);\n  if(draw<.075)addCard(live,side,'blue');", "foul")
once("const player=state.players[onRink[pick(1,onRink.length-1)]];", "const player=state.players[disciplinePick(onRink.slice(1))];", "cardpick")
once("const p=eligible[pick(0,eligible.length-1)];", "const p=state.players[disciplinePick(eligible.map(q=>q.id))];", "simcard")
once("function payMonthlyWages(){\n", "function payMonthlyWages(){\n  updateCondition();\n", "condhook")

# ---- 3. Preparação física no lugar da energia nos ecrãs do plantel ----
once("(p?'<span class=\"cu-energy\">'+energyBar(p.fitness)+'<b>'+Math.round(p.fitness)+'%</b></span>'",
     "(p?'<span class=\"cu-energy\" title=\"Preparação física\">'+energyBar(prepOf(p))+'<b>'+prepOf(p)+'%</b></span>'", "callup")
once("'<td>'+esc(p.name)+medicalBadge(p)", "'<td>'+playerLink(p)+medicalBadge(p)", "cols")
once("(withEnergy?'<td>'+Math.round(p.fitness)+'%</td>':'')", "(withEnergy?'<td>'+prepOf(p)+'%</td>':'')", "colsE")
once("<thead><tr><th>Jogador</th><th>Energia</th><th>Nacionalidade</th>", "<thead><tr><th>Jogador</th><th>Prep. física</th><th>Nacionalidade</th>", "th")

# ---- 4. Página do jogador ----
once("'<div class=\"app-content\">'+[center,", "'<div class=\"app-content\">'+(playerPageOpen()?playerPage(state.players[playerPageId]):[center,", "page1")
once("[tabs.indexOf(tab)]()+'</div></div>';", "[tabs.indexOf(tab)]())+'</div></div>';", "page2")

JS = r"""
// ===== V3.57 · Atributos no motor, Moral, Preparação física e perfil do jogador =====
const attrOf=(p,name,fallback=null)=>{const a=realAttrs(p);return a&&a[name]!==undefined?a[name]:fallback??Math.max(1,Math.min(20,Math.round(p.rating/5)));};
function skillValues(p){
  const a=realAttrs(p);
  if(!a){
    const base=p.rating/5;
    const skills=Object.fromEntries(Object.entries(skillProfiles[p.role]).map(([key,bias],index)=>[
      key,Math.max(0,Math.min(20,Math.round(base+bias+((p.id*11+index*7)%5-2)*.55)))
    ]));
    return {...skills,direct:scale20(p.directFreeHit)};
  }
  const w=(...pairs)=>{let s=0;for(let i=0;i<pairs.length;i+=2)s+=a[pairs[i]]*pairs[i+1];return Math.max(0,Math.min(20,Math.round(s)));};
  if(p.role==='GR')return {
    reflexes:w('Reflexos',.6,'Jogo de joelheiras',.2,'Agilidade',.2),
    positioning:w('Colocação',.6,'Concentração',.2,'Comunicação',.2),
    oneOnOne:w('1 contra 1',.6,'Decisão',.2,'Patinagem',.2),
    distribution:w('Reposição',.7,'Decisão',.15,'Velocidade',.15),
    directStops:w('Defesa de livres/penáltis',.7,'Concentração',.15,'Jogo de joelheiras',.15),
    direct:scale20(p.directFreeHit)};
  return {
    marking:w('Marcação',.6,'Concentração',.2,'Força',.2),
    tackling:w('Desarme',.6,'Antecipação',.2,'Agilidade',.2),
    passing:w('Passe',.6,'Trabalho de equipa',.25,'Decisão',.15),
    vision:w('Visão de jogo',.6,'Decisão',.2,'Trabalho de equipa',.2),
    positioning:w('Posicionamento',.6,'Antecipação',.2,'Concentração',.2),
    speed:w('Velocidade',.4,'Aceleração',.3,'Patinagem',.3),
    finishing:w('Remate',.55,'Drible',.25,'Decisão',.2),
    shooting:w('Remate',.7,'Força',.15,'Livres diretos',.15),
    movement:w('Condução',.35,'Antecipação',.3,'Agilidade',.2,'Aceleração',.15),
    direct:scale20(p.directFreeHit)};
}
const prepOf=p=>Math.round(p?.prep??80);
const moraleOf=p=>Math.round(p?.morale??65);
function playerMult(p){
  return (1+((p.confidence??70)-70)*.0018+playerForm(p)*.006)*(1+(moraleOf(p)-65)*.0015)*(.84+.16*prepOf(p)/100);
}
function teamSpirit(five){
  const list=five.filter(Boolean);
  if(!list.length)return 1;
  const captainId=state?.leadership?.[list[0].team]?.captain;
  const lead=Math.max(...list.map(p=>attrOf(p,'Liderança',10)*(p.id===captainId?1.1:1)));
  const team=average(list.filter(p=>p.role!=='GR').map(p=>attrOf(p,'Trabalho de equipa',10)).concat([10]));
  return 1+(Math.min(20,lead)-10)*.002+(team-10)*.0025;
}
function staminaFactor(p){
  return Math.max(.6,1.3-attrOf(p,'Resistência',10)/33)*(1.25-.25*prepOf(p)/100);
}
function injuryProneness(p){
  return Math.max(.45,1.45-(attrOf(p,'Força',10)+attrOf(p,'Resistência',10))/44)*(1.3-.3*prepOf(p)/100);
}
function sideDiscipline(live,side){
  const team=side==='a'?live.home:live.away;
  const ids=activeFive(live,team);
  const avg=ids.length?average(ids.map(id=>attrOf(state.players[id],'Disciplina',10))):10;
  return .75+avg/40;
}
function disciplinePick(ids){
  const weights=ids.map(id=>Math.pow(22-attrOf(state.players[id],'Disciplina',10),1.3));
  let r=Math.random()*weights.reduce((s,x)=>s+x,0);
  for(let i=0;i<ids.length;i++){r-=weights[i];if(r<=0)return ids[i];}
  return ids.at(-1);
}
function youthWage(team){
  const budget=realDb.info[owningClub(team)]?.[5]??150000;
  return Math.max(250,Math.min(1500,Math.round(budget*.0006/50)*50));
}

// nascimento em falta na base: idade da base, data aproximada
const _applyRealData=applyRealData;
applyRealData=function(p){
  const r=p.db===undefined?null:realDb.players[p.db];
  p=_applyRealData(p);
  if(r&&!r[2]){p.birth=null;p.simulatedAge=true;if(r[11])p.birth=(2026-r[11])+'-01-01';}
  if(r&&!r[3])p.nationality=countries[clubs[p.team]?.country]??null;
  return p;
};
// --- Preparação física e moral (diárias) ---
function seasonPrep(p){
  const age=p.age??25,res=attrOf(p,'Resistência',10);
  return Math.round(Math.max(20,Math.min(42,30+(res-10)*.5-(age>=31?(age-30)*.8:0)+((p.id*7)%9-4))));
}
function updateCondition(){
  if(!state?.players||!state.today)return;
  if(state.condYear!==state.year){
    state.condYear=state.year;state.condDay=state.today;
    for(const p of state.players){p.prep=seasonPrep(p);p.prepMin=p.minutes??0;p.morale??=65;}
  }
  const steps=Math.min(400,Math.floor((state.today-(state.condDay??state.today))/calendarDay));
  if(steps<=0)return;
  const preseason=state.round===0;
  const own=new Set(squad().map(p=>p.id));
  const focus=state.training??'recovery';
  for(let s=0;s<steps;s++){
    const day=state.condDay+(s+1)*calendarDay;
    for(const p of state.players){
      if(p.retired||p.team<0)continue;
      p.prep??=60;
      const dm=(p.minutes??0)-(p.prepMin??p.minutes??0);
      p.prepMin=p.minutes??0;
      if(dm>0)p.prep+=dm/50*4;
      if(injuredOn(p,day)){p.prep-=.6;}
      else if(preseason){
        const train=own.has(p.id)?(focus==='physical'||focus==='fitness'?1.25:focus==='recovery'?.85:1):1;
        p.prep+=1.15*train*(.8+attrOf(p,'Resistência',10)/50);
      }else p.prep+=(78-p.prep)*.012;
      p.prep=Math.max(15,Math.min(100,p.prep));
    }
  }
  state.condDay+=steps*calendarDay;
  const week=Math.floor(state.condDay/calendarDay/7);
  if(state.moraleWeek!==week){state.moraleWeek=week;updateMorale();}
}
function teamFormPoints(){
  const out=new Map();
  for(let i=state.games.length-1;i>=0;i--){
    const g=state.games[i];
    for(const t of [g.home,g.away]){
      const list=out.get(t)??[];
      if(list.length>=5)continue;
      const gf=t===g.home?g.a:g.b,ga=t===g.home?g.b:g.a;
      list.push(g.winner!=null?(g.winner===t?3:0):gf>ga?3:gf<ga?0:1);
      out.set(t,list);
    }
  }
  return out;
}
function moraleFactors(p,ctx){
  const f=[];
  const form=ctx?.form??teamFormPoints(),mates=ctx?.mates?.get(p.team)??squad(p.team).filter(q=>!q.retired);
  const pts=form.get(p.team)??[];
  if(pts.length>=3){
    const avg=average(pts);
    if(avg>=2.2)f.push(['Boa série de resultados da equipa',8]);
    else if(avg<=.8)f.push(['Maus resultados da equipa',-10]);
  }
  if(state.round>=3&&mates.length>5){
    const ranked=[...mates].sort((a,b)=>b.rating-a.rating),rank=ranked.findIndex(q=>q.id===p.id);
    const max=Math.max(1,...mates.map(q=>q.minutes??0)),share=(p.minutes??0)/max;
    const expect=rank<5?.65:rank<8?.3:.08;
    if(share>=expect+.15)f.push(['Está a jogar mais do que esperava',6]);
    else if(share<expect-.3)f.push(['Pouco tempo de jogo',-14]);
    else if(share<expect-.15)f.push(['Quer jogar mais minutos',-6]);
  }
  const m=state.playerMood?.[p.id];
  if(m?.wantsOut)f.push(['Rumores de transferência — quer sair',-14]);
  else if((m?.unrest??0)>=40)f.push(['Afetado pelos rumores de transferência',-8]);
  else if(m?.rumourClub!=null)f.push(['Lisonjeado pelo interesse de outro clube',2]);
  if(m?.refuseRenew)f.push(['Contrato sem acordo de renovação',-6]);
  if((p.confidence??70)>=85)f.push(['Confiança em alta',4]);
  if(p.injury&&injuredOn(p,healthDay()))f.push(['Lesionado',-5]);
  if(p.lastMove===state.year&&state.round<=6)f.push(['Adaptação ao novo clube',3]);
  return f;
}
function updateMorale(){
  const form=teamFormPoints(),mates=new Map();
  for(const p of state.players)if(!p.retired&&p.team>=0){const l=mates.get(p.team)??[];l.push(p);mates.set(p.team,l);}
  const own=new Set(squad().map(p=>p.id));
  for(const p of state.players){
    if(p.retired||p.team<0)continue;
    const target=Math.max(5,Math.min(100,65+moraleFactors(p,{form,mates}).reduce((s,x)=>s+x[1],0)));
    p.morale=Math.round(((p.morale??65)*.7+target*.3)*10)/10;
    if(own.has(p.id)&&p.morale<30&&typeof moodShift==='function')moodShift(p,{unrest:3});
  }
}
const moraleLabel=v=>v>=80?'Muito feliz':v>=65?'Feliz':v>=50?'Satisfeito':v>=35?'Insatisfeito':'Muito insatisfeito';
const prepLabel=v=>v>=90?'Em plena forma física':v>=75?'Boa condição física':v>=55?'A ganhar ritmo':v>=40?'Precisa de mais treino':'Muito abaixo da forma';

// --- Nomes dos jovens da formação: mais variados e sem repetições ---
const academyExtraPools={
  pt:['Gonçalo Guilherme Francisco Santiago Simão Salvador Henrique Gabriel Leonardo Bernardo Dinis Lourenço Pedro Rúben Bruno Hugo Nuno Ricardo Filipe Gustavo Vicente Matias Diego Samuel Carlos',
      'Oliveira Gomes Carvalho Ribeiro Teixeira Moreira Marques Cardoso Mendes Nunes Soares Machado Gonçalves Fonseca Barbosa Ferreira Araújo Monteiro Cunha Magalhães Faria Lima Antunes Freitas Matos Coelho Tavares Pires Neves Barros Sá Azevedo Brito Morais Vaz'],
  es:['Javier Sergio Raúl Iván Jorge Alejandro Gonzalo Carlos Marc Pol Arnau Jordi Oriol Biel Eric Nil Àlex Joel Gerard Roger Unai Iker Aitor Íñigo Mario',
      'Fernández López Sánchez Pérez Gómez Díaz Muñoz Álvarez Jiménez Hernández Castro Rubio Ortiz Marín Sanz Núñez Domínguez Vázquez Ramírez Blanco Suárez Medina Cortés Garrido Font Puig Vila Soler Roca Ferrer'],
  fr:['Raphaël Adam Enzo Tom Noah Sacha Mathéo Baptiste Clément Antoine Quentin Romain','Girard Bonnet Dupont Lambert Fontaine Rousseau Vincent Muller Faure André Blanc Guerin Boyer Garnier Chevalier'],
  it:['Gabriele Riccardo Federico Edoardo Giacomo Filippo Samuele Daniele Emanuele Stefano Michele Giorgio','Esposito Russo Colombo Ricci Galli Costa Fontana Santoro Mariani Rinaldi Caruso Ferrara Martini Leone Longo'],
  de:['Ben Elias Luca Henry Jakob Matteo Niklas Fabian Jan Lennard Till Malte','Schulz Zimmermann Krüger Hartmann Lange Werner Lehmann Krause Meier Köhler Herrmann König Walter Peters Möller'],
  en:['William Henry Alfie Archie Freddie Joshua Daniel Samuel Max Lucas Theo Adam','Johnson Davies Robinson Wright Thompson White Hughes Edwards Green Hill Wood Harris Martin Cooper Ward'],
  jp:['Sora Hinata Yamato Asahi Kaito Takumi Shota Kenta Naoki Ryo Hiroki Daisuke','Inoue Kimura Hayashi Shimizu Yamazaki Ikeda Hashimoto Ishikawa Ogawa Fujita Okada Goto Hasegawa Murakami Kondo']
};
function academyName(team,names){
  const locale=academyLocale[clubs[team]?.country]??'pt';
  const base=academyNamePools[locale]??academyNamePools.pt,extra=academyExtraPools[locale]??['',''];
  const first=(base[0]+' '+extra[0]).split(' ').filter(Boolean),last=(base[1]+' '+extra[1]).split(' ').filter(Boolean).map(x=>x.replaceAll('_',' '));
  const r=list=>list[Math.floor(Math.random()*list.length)];
  const double=locale==='pt'||locale==='es';
  for(let i=0;i<300;i++){
    let f1=r(last),f2=r(last);
    const name=r(first)+' '+(double&&Math.random()<.55&&f1!==f2?f1+' '+f2:f1);
    if(!names.has(name))return name;
  }
  let n=2,name;do name=r(first)+' '+r(last)+' '+r(last)+' '+(n++);while(names.has(name));
  return name;
}
// --- Cartão e cabeçalho do plantel ---
function playerLink(p){return '<button class="plink" data-player="'+p.id+'">'+esc(p.name)+'</button>';}
function playerCard(p){
  const day=healthDay(),inj=injuredOn(p,day),m=state.playerMood?.[p.id],prep=prepOf(p),mor=moraleOf(p);
  const sellable=!(!isTransferable(p)||p.lastMove===state.year||!windowOpen()||squad().length<=6||!canRelease(p));
  const bar=(v,cls='')=>'<div class="pc-bar'+cls+'"><span style="width:'+Math.max(0,Math.min(100,v))+'%"></span></div>';
  const bt=(p.bTeams??[]).filter(t=>owningClub(t)===owningClub(p.team));
  return '<article class="pcard'+(inj?' out':'')+(p.squadRole==='starter'?' starter':'')+'">'+
    '<div class="pc-head"><div class="pc-rating"><b>'+scale20(p.rating)+'</b><small>/20</small>'+levelArrow(p.ratingChange)+'</div><span class="pc-role">'+roles[p.role]+'</span></div>'+
    '<h3>'+playerLink(p)+'</h3><div class="pc-badges">'+medicalBadge(p)+disciplineBadge(p)+(activeLoan(p)?' <small>Emprestado</small>':'')+
      (m&&m.form>=1.5?' <i class="mood-tag good">Em forma</i>':m&&m.form<=-1.5?' <i class="mood-tag bad">Fora de forma</i>':'')+(m?.wantsOut?' <i class="mood-tag bad">Quer sair</i>':'')+'</div>'+
    '<p class="pc-sub">'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+esc(p.nationality??'Por confirmar')+' · '+p.age+' anos'+(p.hand?' · '+(p.hand==='Esquerda'?'Canhoto':'Destro'):'')+'</p>'+
    '<div class="pc-meters"><div><small>Prep. física</small>'+bar(prep,prep<55?' low':'')+'<b>'+prep+'%</b></div>'+
      '<div><small>Moral</small>'+bar(mor,mor<45?' low':'')+'<b title="'+moraleLabel(mor)+'">'+Math.round(mor)+'</b></div></div>'+
    '<div class="pc-stats"><div><b>'+(p.gamesPlayed??0)+'</b><small>Jogos</small></div><div><b>'+p.goals+'</b><small>Golos</small></div><div><b>'+p.assists+'</b><small>Assist.</small></div><div><b>'+p.minutes+'</b><small>Min.</small></div></div>'+
    '<div class="pc-contract"><small>Contrato</small><b>'+contractLabel(p)+(p.wage?' · '+p.wage.toLocaleString('pt-PT')+' €/mês':'')+'</b></div>'+
    (bt.length?'<p class="pc-bteam">Inscrito também na '+bt.map(t=>esc(club(t))).join(', ')+'</p>':'')+
    '<div class="pc-actions"><button data-player="'+p.id+'">Perfil</button><button data-player="'+p.id+'" data-pp-tab="history">Histórico</button>'+
      (isTransferable(p)&&p.contractEnd===state.year?'<button data-act="renew" data-id="'+p.id+'">Renovar</button>':'')+
      '<button data-act="sell" data-id="'+p.id+'"'+(sellable?'':' disabled')+'>Propor venda</button></div></article>';
}
function plantelHero(){
  const players=squad().filter(p=>!p.retired),day=healthDay();
  const avg=f=>players.length?average(players.map(f)):0;
  const tint=crestTint(state.team).club;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const out=players.filter(p=>injuredOn(p,day)).length;
  return '<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Plantel · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span>'+
    '<h2>'+esc(club(state.team))+'</h2>'+clubFacts(state.team)+'<div class="fx-switch">'+[['all','Todos'],['GR','Guarda-redes'],['DefesaMedio','Defesas/Médios'],['Avancado','Avançados']].map(([k,v])=>
      '<button data-act="squad-filter" data-kind="'+k+'"'+(squadFilter===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div></div></div>'+
    '<div class="fx-tiles">'+tile(players.length,'Jogadores')+tile(avg(p=>p.age).toFixed(1),'Idade média')+tile(avg(p=>scale20(p.rating)).toFixed(1),'Nível médio')+
    tile(Math.round(avg(prepOf))+'%','Prep. física')+tile(Math.round(avg(moraleOf)),'Moral')+tile(out,'Lesionados',out?'d':'')+'</div></section>';
}

// --- Página de perfil (estilo do jogo) ---
let playerPageId=null,playerPageTab='overview';
const playerPageOpen=()=>playerPageId!==null&&!!state?.players?.[playerPageId]&&!state.match;
const ATTR_GROUPS={
  GR:[['Guarda-redes',['Reflexos','Colocação','Jogo de joelheiras','1 contra 1','Defesa de livres/penáltis','Reposição','Comunicação']],
      ['Mentais',['Decisão','Concentração','Disciplina','Liderança']],['Físicos',['Patinagem','Velocidade','Agilidade','Resistência','Força']]],
  F:[['Técnicos',['Condução','Drible','Passe','Remate','Livres diretos','Desarme','Marcação']],
     ['Mentais',['Antecipação','Visão de jogo','Posicionamento','Decisão','Concentração','Disciplina','Liderança','Trabalho de equipa']],
     ['Físicos',['Patinagem','Velocidade','Aceleração','Agilidade','Resistência','Força']]]
};
const KEY_ATTRS={GR:['Reflexos','Colocação','1 contra 1','Jogo de joelheiras','Defesa de livres/penáltis','Concentração'],
  DefesaMedio:['Marcação','Desarme','Posicionamento','Antecipação','Passe'],Avancado:['Remate','Drible','Condução','Aceleração','Livres diretos','Velocidade']};
const PREF_ATTRS={GR:['Agilidade','Comunicação','Decisão'],DefesaMedio:['Visão de jogo','Trabalho de equipa','Concentração','Força'],Avancado:['Agilidade','Patinagem','Antecipação','Decisão']};
function stars(v){
  const n=Math.max(0,Math.min(5,Math.round(v/20*10)/2));
  let s='';for(let i=1;i<=5;i++)s+='<i class="'+(n>=i?'on':n>=i-.5?'half':'')+'">★</i>';
  return '<span class="pp-stars" aria-label="'+n+' de 5">'+s+'</span>';
}
function displayAttrs(p){
  const a=realAttrs(p);
  if(a){if(a['Livres diretos']!==undefined)a['Livres diretos']=scale20(p.directFreeHit);return a;}
  const s=skillValues(p),r=Math.round(p.rating/5),out={};
  for(const [,list] of ATTR_GROUPS[p.role==='GR'?'GR':'F'])for(const k of list)out[k]=Math.max(1,Math.min(20,r+((p.id*13+k.length*7)%5-2)));
  if(p.role==='GR'){out['Reflexos']=s.reflexes;out['Colocação']=s.positioning;out['1 contra 1']=s.oneOnOne;}
  else{out['Marcação']=s.marking;out['Desarme']=s.tackling;out['Passe']=s.passing;out['Remate']=s.shooting;out['Livres diretos']=s.direct;}
  return out;
}
function personality(a){
  const d=a['Disciplina']??10,l=a['Liderança']??10,t=a['Trabalho de equipa']??a['Comunicação']??10,c=a['Concentração']??10;
  if(l>=15&&d>=13)return 'Líder nato';
  if(d<=6)return 'Temperamental';
  if(t>=15&&d>=12)return 'Profissional';
  if(c>=15)return 'Muito concentrado';
  if(l>=14)return 'Influente no balneário';
  if(d>=15)return 'Disciplinado';
  return 'Equilibrado';
}
function traits(p,a){
  const t=[],h=(k,v=15)=>(a[k]??0)>=v;
  if(p.role==='GR'){
    if(h('Reflexos'))t.push('Reflexos rápidos entre os postes');
    if(h('Jogo de joelheiras'))t.push('Domina o jogo de joelheiras');
    if(h('1 contra 1'))t.push('Forte no 1 contra 1');
    if(h('Defesa de livres/penáltis'))t.push('Especialista a defender livres diretos e penáltis');
    if(h('Reposição'))t.push('Lança contra-ataques com a reposição');
    if(h('Comunicação'))t.push('Organiza a defesa à frente dele');
  }else{
    if(h('Remate'))t.push('Remata com frequência e perigo');
    if(h('Drible'))t.push('Procura o 1 contra 1 com a bola');
    if(h('Condução'))t.push('Conduz a bola em velocidade');
    if(h('Passe')&&h('Visão de jogo',14))t.push('Organiza o jogo da equipa');
    if(h('Marcação'))t.push('Marcação apertada ao portador');
    if(h('Desarme'))t.push('Recupera muitas bolas');
    if(h('Antecipação'))t.push('Lê bem as linhas de passe');
    if(h('Velocidade'))t.push('Rápido nas transições');
    if(h('Livres diretos'))t.push('Especialista em livres diretos');
    if(h('Força'))t.push('Forte nos duelos junto à tabela');
  }
  return t.slice(0,5);
}
function rinkDiagram(role){
  const dots={GR:[[22,50]],DefesaMedio:[[70,50]],Avancado:[[120,38],[120,62]]}[role]??[];
  const all=[[22,50],[70,30],[70,70],[110,35],[110,65]];
  return '<svg class="pp-rink" viewBox="0 0 160 100" role="img" aria-label="Posição na pista"><rect x="2" y="2" width="156" height="96" rx="14"/>'+
    '<line x1="80" y1="2" x2="80" y2="98"/><circle cx="80" cy="50" r="12"/><rect x="2" y="36" width="10" height="28"/><rect x="148" y="36" width="10" height="28"/>'+
    all.map(([x,y])=>'<circle class="d" cx="'+x+'" cy="'+y+'" r="4"/>').join('')+dots.map(([x,y])=>'<circle class="on" cx="'+x+'" cy="'+y+'" r="6"/>').join('')+'</svg>';
}
function squadStatus(p){
  if(p.team<0)return 'Sem clube';
  const mates=squad(p.team).filter(q=>!q.retired).sort((a,b)=>b.rating-a.rating);
  const r=mates.findIndex(q=>q.id===p.id);
  if(p.age<=20&&r>=5)return 'Jovem promessa';
  return r<=1?'Jogador fundamental':r<5?'Titular regular':r<8?'Jogador de rotação':'Suplente';
}
function careerTotals(p){
  const rows=(state.playerSeasons??[]).filter(r=>r.id===p.id);
  const clubsSet=new Set(rows.flatMap(r=>r.clubs));if(p.team>=0)clubsSet.add(p.team);
  return {seasons:rows.length+1,clubs:clubsSet.size,games:rows.reduce((s,r)=>s+(r.gamesPlayed??0),0)+(p.gamesPlayed??0),
    goals:rows.reduce((s,r)=>s+(r.goals??0),0)+(p.goals??0),assists:rows.reduce((s,r)=>s+(r.assists??0),0)+(p.assists??0)};
}
function playerPage(p){
  const a=displayAttrs(p),key=KEY_ATTRS[p.role]??[],pref=PREF_ATTRS[p.role]??[];
  const tint=p.team>=0?crestTint(p.team).club:'#555';
  const parent=p.team>=0?owningClub(p.team):null,loan=activeLoan(p);
  const value=price(p),lo=Math.round(value*.85/1000),hi=Math.round(value*1.25/1000);
  const day=healthDay(),inj=injuredOn(p,day);
  const nav='<div class="pp-nav"><button data-pp="back">← Voltar</button>'+
    [['overview','Visão geral'],['history','Histórico']].map(([k,v])=>'<button data-pp-tab="'+k+'"'+(playerPageTab===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const hero='<section class="fx-hero pp-hero" style="--h:'+tint+'">'+
    '<div class="pp-id"><span class="pp-num">'+(p.shirt??'–')+'</span><div><span class="fx-kicker">'+roles[p.role]+(p.hand?' · '+(p.hand==='Esquerda'?'Canhoto':'Destro'):'')+'</span>'+
      '<h2>'+esc(p.name)+'</h2><p>'+esc(p.nationality??'Nacionalidade por confirmar')+' · '+p.age+' anos'+(p.birth&&!p.simulatedAge?' ('+p.birth.split('-').reverse().join('/')+')':'')+'</p></div></div>'+
    '<div class="pp-col">'+(p.team>=0?crestBadge(p.team,40)+'<div><small>'+(parent!==p.team?'Equipa B de '+esc(club(parent)):loan?'Por empréstimo':'Clube')+'</small><b>'+esc(club(p.team))+'</b><small>'+esc(leagues[clubs[p.team].group]??'')+'</small></div>':'<div><b>Sem clube</b></div>')+'</div>'+
    '<div class="pp-col"><div><small>Valor de mercado</small><b class="pp-gold">'+lo.toLocaleString('pt-PT')+' – '+hi.toLocaleString('pt-PT')+' mil €</b>'+
      '<small>'+(p.wage?p.wage.toLocaleString('pt-PT')+' €/mês · ':'')+'Contrato: '+contractLabel(p)+'</small><small>'+squadStatus(p)+'</small></div></div>'+
    '<div class="pp-col pp-stars-col"><div><small>Nível</small>'+stars(p.rating)+'<b>'+scale20(p.rating)+'/20</b></div><div><small>Potencial</small>'+stars(p.potential??p.rating)+'<b>'+scale20(p.potential??p.rating)+'/20</b></div></div>'+
  '</section>';
  if(playerPageTab==='history')return '<div class="fx-page pp-page">'+nav+hero+playerHistoryPage(p)+'</div>';
  const groups=ATTR_GROUPS[p.role==='GR'?'GR':'F'];
  const attrCols=groups.map(([title,list])=>'<section class="fx-month pp-attrs"><header><span>'+title+'</span></header>'+
    list.filter(k=>a[k]!==undefined).map(k=>{const v=a[k];return '<div class="pp-attr'+(key.includes(k)?' key':pref.includes(k)?' pref':'')+'"><span>'+esc(k)+'</span><b class="'+(v>=16?'hi':v>=12?'mid':v<=6?'lo':'')+'">'+v+'</b></div>';}).join('')+'</section>').join('');
  const bans=Object.entries(p.competitionBans??{}).filter(([,n])=>n>0);
  const info='<section class="fx-month pp-info"><header><span>Info</span></header><dl>'+
    '<div><dt>Mão</dt><dd>'+(p.hand?p.hand==='Esquerda'?'Esquerda (canhoto)':'Direita (destro)':'—')+'</dd></div>'+
    '<div><dt>Personalidade</dt><dd>'+personality(a)+'</dd></div>'+
    '<div><dt>Estatuto</dt><dd>'+squadStatus(p)+'</dd></div>'+
    (inj?'<div><dt>Lesão</dt><dd class="bad">'+esc(p.injury.kind)+' · até '+new Date(p.injury.until).toLocaleDateString('pt-PT')+'</dd></div>':'')+
    '</dl><h4>Características</h4><ul>'+(traits(p,a).map(t=>'<li>'+t+'</li>').join('')||'<li>N/D</li>')+'</ul>'+
    '<h4>Suspensões</h4>'+(bans.length?'<ul>'+bans.map(([c,n])=>'<li>'+esc(c)+' · '+n+' jogo'+(n>1?'s':'')+'</li>').join('')+'</ul>':'<p class="muted">Sem castigos.</p>')+'</section>';
  const left='<section class="fx-month pp-pos"><header><span>Posição</span></header>'+rinkDiagram(p.role)+'<p><b>'+roles[p.role]+'</b></p>'+
    '<div class="pp-legend"><span class="key">Chave</span><span class="pref">Preferível</span></div></section>';
  const mor=moraleOf(p),factors=p.team>=0?moraleFactors(p):[],prep=prepOf(p),conf=Math.round(p.confidence??70),m=state.playerMood?.[p.id];
  const card=(title,body)=>'<section class="fx-month pp-card"><header><span>'+title+'</span></header>'+body+'</section>';
  const meter=(v,low)=>'<div class="pc-bar'+(v<low?' low':'')+'"><span style="width:'+Math.max(0,Math.min(100,v))+'%"></span></div>';
  const formV=m?.form??0,filled=Math.max(1,Math.min(5,Math.round((formV+10)/4))),formBoxes=[0,1,2,3,4].map(i=>'<i class="'+(i<filled?(formV<=-1.5?'r':formV>=1.5?'g':'y'):'n')+'"></i>').join('');
  const c=careerTotals(p);
  const bottom='<div class="pp-bottom">'+
    card('Moral','<p class="pp-big">'+moraleLabel(mor)+'</p>'+meter(mor,45)+'<ul class="pp-factors">'+(factors.map(([t,v])=>'<li class="'+(v>0?'g':'r')+'">'+(v>0?'▲ ':'▼ ')+t+'</li>').join('')||'<li class="n">Sem motivos de destaque</li>')+'</ul>')+
    card('Preparação física','<p class="pp-big">'+prep+'%</p>'+meter(prep,55)+'<p class="muted">'+prepLabel(prep)+'</p><p class="muted">Energia para o próximo jogo · '+Math.round(p.fitness)+'%</p>')+
    card('Forma e confiança','<div class="pp-form">'+formBoxes+'</div><p class="muted">'+(formV>=1.5?'Em boa forma':formV<=-1.5?'Fora de forma':'Forma normal')+'</p><small>Confiança</small>'+meter(conf,50)+'<b>'+conf+'</b>')+
    card('Estatísticas · '+state.year+'/'+String(state.year+1).slice(-2),'<div class="pc-stats">'+
      [['Jogos',p.gamesPlayed??0],['Golos',p.goals],['Assist.',p.assists],['Min.',p.minutes]].concat(p.role==='GR'?[['Defesas',p.saves??0]]:[['Livres',(p.directGoals??0)+'/'+(p.directAttempts??0)]])
        .map(([l,v])=>'<div><b>'+v+'</b><small>'+l+'</small></div>').join('')+'</div>')+
    card('Dados da carreira','<div class="pc-stats"><div><b>'+c.seasons+'</b><small>Épocas</small></div><div><b>'+c.clubs+'</b><small>Clubes</small></div><div><b>'+c.games+'</b><small>Jogos</small></div><div><b>'+c.goals+'</b><small>Golos</small></div></div>'+
      '<button data-pp-tab="history">Ver histórico completo</button>')+
  '</div>';
  return '<div class="fx-page pp-page">'+nav+hero+'<div class="pp-grid">'+left+attrCols+info+'</div>'+bottom+'</div>';
}
function playerHistoryPage(p){
  const seasons=(state.playerSeasons??[]).filter(row=>row.id===p.id);
  if(!p.retired)seasons.push(playerSeasonRow(p));
  const rows=seasons.reverse().map(row=>'<tr><td>'+row.year+'/'+String(row.year+1).slice(-2)+'</td><td>'+row.clubs.map(id=>crestBadge(id,18)+' '+esc(club(id))).join(' → ')+'</td><td>'+row.age+'</td><td><b>'+scale20(row.rating)+'</b></td><td>'+
    (row.gamesPlayed??'—')+'</td><td>'+row.goals+'</td><td>'+row.assists+'</td><td>'+row.minutes+'</td></tr>').join('');
  const moves=(state.transfers??[]).filter(t=>t.player===p.id).reverse();
  const c=careerTotals(p);
  return '<div class="pp-hist">'+
    '<section class="fx-month"><header><span>Época a época</span><small>'+c.seasons+' épocas · '+c.games+' jogos · '+c.goals+' golos · '+c.assists+' assistências</small></header>'+
      '<div class="scroll"><table class="fx-table pp-table"><thead><tr><th>Época</th><th>Clube</th><th>Idade</th><th>Nível</th><th>Jogos</th><th>Golos</th><th>Assist.</th><th>Minutos</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>'+
    '<section class="fx-month"><header><span>Transferências</span></header>'+(moves.length?'<div class="scroll"><table class="fx-table pp-table"><thead><tr><th>Época</th><th>De</th><th>Para</th><th>Valor</th></tr></thead><tbody>'+
      moves.map(t=>'<tr><td>'+t.year+'/'+String(t.year+1).slice(-2)+'</td><td>'+esc(club(t.seller))+'</td><td>'+esc(club(t.buyer))+'</td><td>'+(t.fee?cash(t.fee):'Livre')+'</td></tr>').join('')+'</tbody></table></div>':
      '<p class="fx-empty">Sem transferências registadas desde o início da carreira.</p>')+'</section></div>';
}
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-player],[data-pp],[data-pp-tab],[data-act="tab"],[data-act="title"],[data-act="player-history"]');
  if(!t||!state)return;
  if(t.dataset.act==='tab'||t.dataset.act==='title'){playerPageId=null;return;}
  if(t.dataset.act==='player-history'){e.preventDefault();e.stopImmediatePropagation();playerPageId=Number(t.dataset.id);playerPageTab='history';render();window.scrollTo(0,0);return;}
  if(t.dataset.player!==undefined){e.preventDefault();e.stopImmediatePropagation();playerPageId=Number(t.dataset.player);playerPageTab=t.dataset.ppTab??'overview';render();window.scrollTo(0,0);return;}
  if(t.dataset.pp==='back'){e.preventDefault();e.stopImmediatePropagation();playerPageId=null;render();return;}
  if(t.dataset.ppTab){e.preventDefault();e.stopImmediatePropagation();playerPageTab=t.dataset.ppTab;render();}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.57 · Perfil do jogador ===== */
.plink{all:unset;cursor:pointer;font:inherit;color:inherit}
.plink:hover,.plink:focus-visible{color:#ffd56e;text-decoration:underline;outline:none}
.pp-nav{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.pp-nav button{border-radius:999px;padding:6px 14px;background:#ffffff0d;border:1px solid #ffffff1f;color:var(--ink);font-weight:700}
.pp-nav button.on{background:#ffd56e;color:#1a1300;border-color:#ffd56e}
.pp-hero{display:grid;grid-template-columns:minmax(260px,1.4fr) repeat(3,minmax(170px,1fr));gap:18px;align-items:center}
.pp-id{display:flex;gap:14px;align-items:center}
.pp-id h2{margin:2px 0;font-size:1.9rem;letter-spacing:.01em}
.pp-id p{margin:0;color:var(--muted)}
.pp-num{display:grid;place-items:center;min-width:3.2rem;height:3.2rem;border-radius:12px;background:#ffd56e;color:#1a1300;font-size:1.6rem;font-weight:900;font-variant-numeric:tabular-nums}
.pp-col{display:flex;gap:10px;align-items:center;border-left:1px solid #ffffff1a;padding-left:16px;min-height:64px}
.pp-col small{display:block;color:var(--muted);font-size:.72rem}
.pp-col b{display:block;font-size:1.02rem}
.pp-gold{color:#ffd56e}
.pp-stars-col{gap:18px}
.pp-stars i{font-style:normal;color:#ffffff30;font-size:1.05rem}
.pp-stars i.on{color:#ffd56e}
.pp-stars i.half{background:linear-gradient(90deg,#ffd56e 50%,#ffffff30 50%);-webkit-background-clip:text;background-clip:text;color:transparent}
.pp-grid{display:grid;grid-template-columns:minmax(190px,.8fr) repeat(3,minmax(200px,1fr)) minmax(220px,1fr);gap:12px;margin-top:12px;align-items:start}
.pp-attr{display:flex;justify-content:space-between;align-items:center;padding:7px 14px;border-top:1px solid #ffffff0a;border-left:3px solid transparent}
.pp-attr.key{border-left-color:#3ccf7a;background:#3ccf7a12}
.pp-attr.pref{border-left-color:#4b8cff;background:#4b8cff10}
.pp-attr b{font-variant-numeric:tabular-nums;font-weight:800;min-width:1.6em;text-align:right}
.pp-attr b.hi{color:#7be0a0}.pp-attr b.mid{color:#ffd56e}.pp-attr b.lo{color:#ff8f8f}
.pp-rink{width:100%;max-width:220px;display:block;margin:12px auto 4px}
.pp-rink rect,.pp-rink line,.pp-rink circle{fill:none;stroke:#ffffff40;stroke-width:1.2}
.pp-rink>rect:first-child{fill:#1d6b3a55}
.pp-rink circle.d{fill:#00000055;stroke:none}
.pp-rink circle.on{fill:#7be0a0;stroke:#fff;stroke-width:1.5}
.pp-pos p{text-align:center;margin:4px 0 10px}
.pp-legend{display:flex;gap:10px;justify-content:center;padding:0 0 12px;font-size:.74rem;color:var(--muted)}
.pp-legend span::before{content:'';display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:2px;vertical-align:-1px}
.pp-legend .key::before{background:#3ccf7a}.pp-legend .pref::before{background:#4b8cff}
.pp-info dl{margin:0;padding:6px 14px}
.pp-info dl div{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid #ffffff0a}
.pp-info dt{color:var(--muted)}.pp-info dd{margin:0;font-weight:700;text-align:right}
.pp-info dd.bad{color:#ff8f8f}
.pp-info h4{margin:10px 14px 4px;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:#ffd56e}
.pp-info ul{margin:0 14px 10px;padding-left:16px;font-size:.86rem}
.pp-info p.muted{margin:0 14px 12px}
.pp-bottom{display:grid;grid-template-columns:repeat(5,minmax(170px,1fr));gap:12px;margin-top:12px}
.pp-card{padding-bottom:12px}
.pp-card>*:not(header){margin-left:14px;margin-right:14px}
.pp-card .pc-stats{margin-top:10px}
.pp-card button{margin-top:10px}
.pp-big{font-size:1.35rem;font-weight:800;margin:10px 14px 6px}
.pp-factors{list-style:none;padding:0;margin-top:8px;font-size:.8rem}
.pp-factors li{padding:2px 0}.pp-factors .g{color:#7be0a0}.pp-factors .r{color:#ff8f8f}.pp-factors .n{color:var(--muted)}
.pp-form{display:flex;gap:5px;margin-top:12px}
.pp-form i{width:22px;height:30px;border-radius:4px;background:#ffffff1a}
.pp-form i.g{background:#7bb83a}.pp-form i.y{background:#c9b23d}.pp-form i.r{background:#c2453d}
.pp-card .muted,.muted{color:var(--muted);font-size:.8rem}
.pp-hist{display:grid;gap:12px;margin-top:12px}
.pp-table td,.pp-table th{padding:8px 12px}
@media (max-width:1300px){.pp-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.pp-bottom{grid-template-columns:repeat(2,minmax(0,1fr))}.pp-hero{grid-template-columns:1fr 1fr}}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
html = html.replace("Versão 3.56", "Versão 3.58")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
