"""V3.60 · Estrelas dos clubes, convocatória antes do jogo, treino com atributos mensais, equipas B em separador,
histórico das competições, troféus do jogador, barra de cima com países/ligas/taças e vários acertos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- estrelas dos clubes (ecrã inicial, ficha do clube, jogador-estrela) ---
once("""'<div><dt>Nível do clube</dt><dd class="setup-stars" aria-label="'+level+' em 5">'+'★'.repeat(level)+'<span>'+'★'.repeat(5-level)+'</span></dd></div>""",
     """'<div><dt>Nível do clube</dt><dd class="setup-stars">'+clubStars(sel.id)+'</dd></div>""", "setupstars")
once("""'<div><dt>Nível do plantel</dt><dd>'+scale20(squadStrength(id))+'/20</dd></div>'""",
     """'<div><dt>Nível do plantel</dt><dd>'+clubStars(id)+'</dd></div>'""", "clubstars")
once("""<h2>Jogador-estrela</h2><span class="star-rating">'+scale20(star.rating)+'<small>/20</small></span>'""",
     """<h2>Jogador-estrela</h2><span class="star-rating">'+stars(star.rating)+'</span>'""", "starcard")
once("'Contigo e com a tua equipa'", "'Histórico de Confrontos'", "h2h")
once("""'</p>'+(arena?'<p><a href="'+esc(arena.source)+'" target="_blank" rel="noopener noreferrer">Consultar a fonte do recinto</a></p>':'')+'</section>'""",
     """'</p></section>'""", "arenasource")

# --- perfil: Nível Atual, sem números ---
once("""'<div class="pp-col pp-stars-col"><div><small>Nível</small>'+stars(p.rating)+'<b>'+scale20(p.rating)+'/20</b></div><div><small>Potencial</small>'+stars(p.potential??p.rating)+'<b>'+scale20(p.potential??p.rating)+'/20</b></div></div>'""",
     """'<div class="pp-col pp-stars-col"><div><small>Nível Atual</small>'+stars(p.rating)+'</div><div><small>Potencial</small>'+stars(p.potential??p.rating)+'</div></div>'""", "ppstars")
once("""card('Dados da carreira',""", """card('Treino',trainingCard(p))+card('Dados da carreira',""", "pptrain")

# --- plantel: sem convocatória, sem cartões, sem filtros; equipas B em separador; confiança ilustrada ---
once("return callupTv()+transferProposal()+playerHistory()+(hasPatients?medicalPanel():'')+(squadView==='cards'?squadViewSwitch()+squadCards():squadTableBlock())+reserveOverview()+",
     "return transferProposal()+(hasPatients?medicalPanel():'')+squadTableBlock()+", "plantel")
once("(linked?foldPanel('linked-squads','Equipas A e B',linked):'')+squadConfidence()", "confidenceRoles()", "linked")
once("""'<section class="panel open-panel"><h2>Plantel</h2>'+squadTable(players,{star})+'</section>'""",
     """'<section class="panel open-panel"><h2>Plantel</h2>'+clubSquadTabs(id,players,star)+'</section>'""", "clubsquad")

# --- sem "17/20": estrelas em todo o lado ---
once("candidates.map(x=>option(x.id,x.name+' · '+scale20(x.rating)+'/20',id))", "candidates.map(x=>option(x.id,x.name+' · '+starText(x.rating),id))", "cu20")
once("<strong>'+playerLink(p)+'</strong><span>'+scale20(p.rating)+'/20</span>", "<strong>'+playerLink(p)+'</strong><span>'+stars(p.rating)+'</span>", "key20")
once("'<span class=\"lvl-pill\" title=\"Nível\">'+scale20(p.rating)+'/20</span>", "'<span class=\"lvl-pill\" title=\"Nível\">'+starText(p.rating)+'</span>", "pill20")
once("'</td><td><b>'+scale20(row.rating)+'</b></td><td>'", "'</td><td>'+stars(row.rating)+'</td><td>'", "hist20")
html = html.replace("'+scale20(p.rating)+levelArrow(", "'+stars(p.rating)+levelArrow(")
html = html.replace("(p.rating!=null?' · Nível '+scale20(p.rating):'')", "(p.rating!=null?' · '+starText(p.rating):'')")
once("catalog.map(b=>'<tr><td>'+esc(b.name)+'</td><td>'+", "catalog.map(b=>'<tr><td class=\"sp-cell\">'+sponsorBadge(b)+' '+esc(b.name)+'</td><td>'+", "spcat")
# --- Gabinete: próximo jogo simples ---
s = html.index("""return '<div class="office-top"><section class="panel hero office-next">""")
e = html.index("officeForm()+countdownLine(next,pause,finished)+", s) + len("officeForm()+countdownLine(next,pause,finished)+")
html = html[:s] + """return '<div class="office-top"><section class="panel hero office-next">'+officeNextBody(next,pause,finished,venue,pauseLabel)+""" + html[e:]

# --- menu lateral: sem Recuperação (passa para o Treino) ---
once("['Adversário','Bilheteira e viagem','Recuperação']]", "['Adversário','Bilheteira e viagem']]", "nav")

# --- página antes do jogo ---
once("""'<div class="app-content">'+(playerPageOpen()?""", """'<div class="app-content">'+(prematchOpen&&!state.match&&!state.matchSummary?prematchPage():playerPageOpen()?""", "prematch")

JS = r"""
// ===== V3.60 =====
// --- estrelas dos clubes: força dos 8 melhores jogadores ---
function clubStrength(id){
  let rs;
  if(state?.players)rs=state.players.filter(p=>p.team===id&&!p.retired).map(p=>p.rating/5);
  else rs=(clubs[id]?.roster??[]).map(e=>{const r=realDb.players[e[2]];return r?r[0]*.83+.6:0;});
  rs.sort((a,b)=>b-a);
  const top=rs.slice(0,8);
  return top.length?average(top):0;
}
function clubStarValue(id){
  const s=clubStrength(id);
  for(const [min,v] of [[15.5,5],[14.5,4.5],[13.5,4],[12.5,3.5],[11.5,3],[10.5,2.5],[9.5,2],[8.5,1.5]])if(s>=min)return v;
  return 1;
}
function starRow(v){let s='';for(let i=1;i<=5;i++)s+='<i class="'+(v>=i?'on':v>=i-.5?'half':'')+'">★</i>';return '<span class="pp-stars" aria-label="'+String(v).replace('.',',')+' de 5">'+s+'</span>';}
function clubStars(id){return starRow(clubStarValue(id));}

function starText(v){const n=Math.max(.5,Math.min(5,Math.round(v/5/3.4*2)/2));return '★'.repeat(Math.floor(n))+(n%1?'½':'')+'☆'.repeat(5-Math.ceil(n));}
// --- patrocinadores: emblema próprio quando a marca não tem logótipo (ou ele não carrega) ---
function sponsorWordmark(brand){
  const words=String(brand.name).replace(/[^\p{L}\p{N} ]/gu,' ').split(/\s+/).filter(Boolean);
  const ini=(words.length>1?words[0][0]+words[1][0]:String(brand.name).slice(0,2)).toUpperCase();
  let h=0;for(const ch of String(brand.name))h=(h*31+ch.charCodeAt(0))%360;
  return '<span class="sponsor-logo sp-word" style="--sp:'+h+'" title="'+esc(brand.name)+'"><b>'+esc(ini)+'</b></span>';
}
function sponsorBadge(brand){
  if(!brand.logo)return sponsorWordmark(brand);
  return '<span class="sponsor-logo sp-img" data-fb="'+esc(sponsorWordmark(brand))+'"><img src="'+esc(brand.logo)+'" alt="Logótipo de '+esc(brand.name)+'" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentElement.outerHTML=this.parentElement.dataset.fb"></span>';
}
// --- perfil: só as 3 características mais fortes ---
const TRAIT_LIST={
  GR:[['Reflexos','Reflexos rápidos entre os postes'],['Jogo de joelheiras','Domina o jogo de joelheiras'],['1 contra 1','Forte no 1 contra 1'],
      ['Defesa de livres/penáltis','Especialista a defender livres e penáltis'],['Reposição','Lança contra-ataques com a reposição'],['Comunicação','Organiza a defesa à frente dele'],
      ['Colocação','Muito bem colocado na baliza'],['Concentração','Nunca desliga do jogo']],
  F:[['Remate','Remata com frequência e perigo'],['Drible','Procura o 1 contra 1 com a bola'],['Condução','Conduz a bola em velocidade'],['Passe','Organiza o jogo da equipa'],
     ['Marcação','Marcação apertada ao portador'],['Desarme','Recupera muitas bolas'],['Antecipação','Lê bem as linhas de passe'],['Velocidade','Rápido nas transições'],
     ['Livres diretos','Especialista em livres diretos'],['Força','Forte nos duelos junto à tabela'],['Visão de jogo','Vê passes que mais ninguém vê'],['Resistência','Aguenta o ritmo o jogo todo']]
};
function traits(p,a){
  return TRAIT_LIST[p.role==='GR'?'GR':'F'].filter(([k])=>(a[k]??0)>=12).sort((x,y)=>(a[y[0]]??0)-(a[x[0]]??0)).slice(0,3).map(x=>x[1]);
}

// --- treino: atributos sobem/descem uma vez por mês ---
trainingPlans.physical={label:'Físico',description:'Sobe a preparação física e trabalha velocidade, aceleração, resistência, força, patinagem e agilidade.',energy:0,tactics:0,finishing:0,direct:0};
trainingArt.physical='<svg viewBox="0 0 120 70" aria-hidden="true"><rect x="8" y="30" width="16" height="10" rx="3" fill="currentColor" opacity=".35"/><rect x="96" y="30" width="16" height="10" rx="3" fill="currentColor" opacity=".35"/><rect x="24" y="22" width="8" height="26" rx="2" fill="currentColor"/><rect x="88" y="22" width="8" height="26" rx="2" fill="currentColor"/><rect x="32" y="32" width="56" height="6" rx="3" fill="currentColor" opacity=".7"/></svg>';
trainingChips.physical='+ preparação física';
Object.assign(trainingPlans.recovery,{description:'Recupera até 12 pontos de energia. Os atributos evoluem pouco, mas protege quem está cansado ou a voltar de lesão.'});
Object.assign(trainingPlans.tactics,{description:'+4 a defender no próximo jogo e trabalha os atributos mentais: posicionamento, antecipação, visão de jogo, decisão e concentração.'});
Object.assign(trainingPlans.finishing,{description:'+4 a atacar no próximo jogo e trabalha a técnica: remate, drible, condução e passe (nos guarda-redes: reflexos e 1 contra 1).'});
Object.assign(trainingPlans.direct,{label:'Bolas paradas',description:'+1 nos livres diretos do próximo jogo e trabalha livres diretos e, nos guarda-redes, a defesa de livres e penáltis.'});
const FOCUS_ATTRS={
  recovery:[],
  tactics:['Posicionamento','Antecipação','Visão de jogo','Decisão','Concentração','Trabalho de equipa','Marcação','Colocação','Comunicação'],
  finishing:['Remate','Drible','Condução','Passe','Desarme','Reflexos','1 contra 1','Jogo de joelheiras','Reposição'],
  direct:['Livres diretos','Remate','Defesa de livres/penáltis','Concentração'],
  physical:['Velocidade','Aceleração','Resistência','Força','Patinagem','Agilidade']
};
const PHYSICAL_ATTRS=['Velocidade','Aceleração','Resistência','Agilidade','Patinagem','Força'];
const monthKeyOf=ms=>{const d=new Date(ms);return d.getUTCFullYear()*12+d.getUTCMonth();};
const monthNames=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
function realAttrs(p){
  const r=p&&p.db!==undefined?realDb.players[p.db]:null;
  if(!r)return null;
  const keys=p.role==='GR'?realDb.gk:realDb.fp;
  if(r[9].length!==keys.length)return null;
  const d=p.attrDelta;
  const shift=d?0:Math.round(((p.rating-(p.baseRating??p.rating))/5));
  return Object.fromEntries(keys.map((k,i)=>[k,Math.max(1,Math.min(20,r[9][i]+(d?(d[k]??0):shift)))]));
}
function ensureDelta(p){
  if(p.attrDelta)return p.attrDelta;
  const r=realDb.players[p.db],keys=p.role==='GR'?realDb.gk:realDb.fp;
  const shift=Math.round(((p.rating-(p.baseRating??p.rating))/5));
  p.attrDelta=Object.fromEntries(keys.map(k=>[k,shift]));
  return p.attrDelta;
}
function weightedPick(list,weight){
  const w=list.map(weight),t=w.reduce((s,x)=>s+x,0);
  if(t<=0)return list[Math.floor(Math.random()*list.length)];
  let r=Math.random()*t;for(let i=0;i<list.length;i++){r-=w[i];if(r<=0)return list[i];}
  return list.at(-1);
}
function monthlyDevelopment(pm){
  if(pm%12===6)return; // julho: férias
  const owner=owningClub(state.team);
  const log=state.trainLog??{};
  const foci=Object.keys(trainingPlans).map(k=>[k,log[pm+':'+k]||0]);
  const validated=foci.reduce((s,x)=>s+x[1],0);
  const y=Math.floor(pm/12),mo=pm%12,start=Date.UTC(y,mo,1),end=Date.UTC(y,mo+1,1);
  const report=[];
  for(const p of state.players){
    if(p.retired||p.team<0)continue;
    const own=owningClub(p.team)===owner;
    const age=p.age??25;
    const injured=p.injury&&p.injury.until>start+10*calendarDay&&p.injury.from<end;
    let q=age<=20?.9:age<=23?.6:age<=26?.3:age<=29?.1:age<=31?-.2:age<=33?-.5:-.9;
    q+=((p.morale??65)-60)/50+((p.prep??75)-70)/100+(attrOf(p,'Disciplina',10)-10)/25;
    if(own)q+=validated?.25:-.35;
    let grade=injured?null:Math.round(Math.max(1,Math.min(10,6+q*2+(Math.random()*2-1)))*10)/10;
    const room=(p.potential??100)-p.rating;
    let ups=0,downs=0;
    if(grade===null){downs=Math.random()<.7?1:0;if(p.injury.until-p.injury.from>30*calendarDay)downs++;}
    else{
      ups=grade>=8?2:grade>=6.8?1:0;
      downs=grade<=3.5?2:grade<=4.8?1:0;
      if(age<=21&&room>=10&&Math.random()<.5)ups++;
      if(age>=31&&Math.random()<(age>=34?.6:.35))downs++;
    }
    if(room<=0)ups=0;
    const changes=[];
    const a=realAttrs(p);
    if(a){
      const d=ensureDelta(p),keys=Object.keys(a);
      const pool=own?keys.filter(k=>foci.some(([f,n])=>n&&FOCUS_ATTRS[f]?.includes(k))):[];
      for(let i=0;i<ups;i++){
        const list=(pool.length&&Math.random()<.75?pool:keys).filter(k=>a[k]+(changes.filter(c=>c[0]===k).reduce((s,c)=>s+c[1],0))<20);
        if(!list.length)break;
        const k=weightedPick(list,k=>own?1+foci.reduce((s,[f,n])=>s+(FOCUS_ATTRS[f]?.includes(k)?n:0),0):1);
        d[k]=(d[k]??0)+1;changes.push([k,1]);
      }
      for(let i=0;i<downs;i++){
        const phys=keys.filter(k=>PHYSICAL_ATTRS.includes(k));
        const list=((injured||age>=31)&&phys.length?phys:keys).filter(k=>a[k]+(changes.filter(c=>c[0]===k).reduce((s,c)=>s+c[1],0))>1);
        if(!list.length)break;
        const k=list[Math.floor(Math.random()*list.length)];
        d[k]=(d[k]??0)-1;changes.push([k,-1]);
      }
      const vals=Object.values(d),mean=vals.length?vals.reduce((s,x)=>s+x,0)/vals.length:0;
      p.rating=Math.max(5,Math.min(100,(p.baseRating??p.rating)+Math.round(mean*5)));
      if(p.role!=='GR'&&d['Livres diretos']!==undefined){
        const base=realDb.players[p.db][9][realDb.fp.indexOf('Livres diretos')];
        p.directFreeHit=Math.max(15,Math.min(100,(base+d['Livres diretos'])*5));
      }
    }else{
      const delta=ups-downs;
      if(delta){p.rating=Math.max(5,Math.min(p.potential??100,p.rating+delta));changes.push(['Evolução geral',delta]);}
    }
    p.trainGrade=grade;
    if(own){
      p.trainHist=(p.trainHist??[]).concat([{m:pm,g:grade,c:changes}]).slice(-6);
      if(changes.length)report.push([p,changes]);
    }
  }
  if(report.length){
    const up=report.filter(([,c])=>c.some(x=>x[1]>0)).length,down=report.filter(([,c])=>c.some(x=>x[1]<0)).length;
    pushNews({kind:'training',mine:true,team:state.team,text:'Avaliação do treino de '+monthNames[mo]+': '+up+' jogador'+(up===1?'':'es')+' evoluíram e '+down+' perderam qualidade. Vê os detalhes no Treino.'});
  }
}
payMonthlyWages=(prev=>function(){
  const before=state?.wageMonth;
  prev();
  const after=state?.wageMonth;
  if(before!==undefined&&after!==undefined)for(let m=before+1;m<=after;m++)monthlyDevelopment(m-1);
})(payMonthlyWages);
validateTraining=(prev=>function(){
  const was=trainingLocked();
  prev();
  if(!was&&trainingLocked()&&state){
    const k=monthKeyOf(state.today)+':'+(state.training??'recovery');
    (state.trainLog??={})[k]=(state.trainLog[k]||0)+1;
    if(state.training==='physical')for(const p of squad())p.prep=Math.min(100,(p.prep??70)+3);
  }
})(validateTraining);
developPlayer=(prev=>function(p){
  if(!isTransferable(p))return;
  const start=p.seasonStartRating??p.baseRating??p.rating;
  p.ratingChange=p.rating-start;p.directChange=0;p.seasonStartRating=p.rating;
})(developPlayer);
function trainingCard(p){
  const h=p.trainHist??[],last=h.at(-1);
  const g=p.trainGrade;
  const big=g==null?(p.injury&&injuredOn(p,healthDay())?'Lesionado':'Sem nota'):String(g).replace('.',',');
  const ch=(last?.c??[]).map(([k,v])=>'<li class="'+(v>0?'g':'r')+'">'+(v>0?'▲ +':'▼ ')+v+' '+esc(k)+'</li>').join('');
  return '<p class="pp-big">'+big+(g!=null?'<small> / 10</small>':'')+'</p><p class="muted">Nota do último mês de treino</p><ul class="pp-factors">'+(ch||'<li class="n">Sem mudanças nos atributos</li>')+'</ul>';
}
function trainingDevelopmentPanel(){
  const now=new Date(state.today),next=Date.UTC(now.getUTCFullYear(),now.getUTCMonth()+1,1);
  const left=Math.max(0,Math.round((next-state.today)/calendarDay));
  const players=[...squad()].filter(p=>!p.retired).sort((a,b)=>(b.trainGrade??-1)-(a.trainGrade??-1));
  const gcls=g=>g==null?'n':g>=7?'g':g>=5?'y':'r';
  const rows=players.map(p=>{
    const h=p.trainHist??[],last=h.at(-1),trend=h.slice(-3).flatMap(x=>x.c).reduce((s,c)=>s+c[1],0);
    const inj=p.injury&&injuredOn(p,healthDay());
    return '<tr><td>'+playerLink(p)+'</td><td>'+p.age+'</td><td><span class="tg '+gcls(p.trainGrade)+'">'+(p.trainGrade==null?'—':String(p.trainGrade).replace('.',','))+'</span></td><td class="tr-ch">'+
      ((last?.c??[]).map(([k,v])=>'<span class="'+(v>0?'g':'r')+'">'+(v>0?'+':'')+v+' '+esc(k)+'</span>').join(' ')||'<span class="muted">—</span>')+'</td><td>'+
      (trend>0?'<span class="g">▲ '+trend+'</span>':trend<0?'<span class="r">▼ '+(-trend)+'</span>':'<span class="muted">=</span>')+'</td><td>'+
      (inj?'<span class="r">Lesionado</span>':(p.morale??65)<45?'<span class="r">Moral baixa</span>':prepOf(p)<55?'<span class="y">Pouca preparação</span>':'<span class="g">Normal</span>')+'</td></tr>';
  }).join('');
  return '<section class="fx-month tr-dev"><header><span>Evolução mensal dos atributos</span><small>Próxima avaliação a 1 de '+monthNames[new Date(next).getUTCMonth()]+' · '+(left<=1?'amanhã':'daqui a '+left+' dias')+'</small></header>'+
    '<p class="tr-how">No início de cada mês cada jogador recebe uma nota de treino (1 a 10). Quem treina bem sobe atributos nas áreas que mais treinaste nesse mês; quem treina mal, tem moral baixa, pouca preparação ou está lesionado perde atributos. Os jovens evoluem mais depressa e os mais velhos perdem físico.</p>'+
    '<div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Jogador</th><th>Idade</th><th>Nota</th><th>Último mês</th><th>3 meses</th><th>Estado</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>';
}
function conditionPanel(){
  const players=[...squad()].filter(p=>!p.retired).sort((a,b)=>prepOf(a)-prepOf(b));
  const bar=(v,low)=>'<div class="pc-bar'+(v<low?' low':'')+'"><span style="width:'+Math.max(0,Math.min(100,v))+'%"></span></div>';
  return '<section class="fx-month tr-cond"><header><span>Condição física e recuperação</span><small>Preparação física, energia para o próximo jogo e lesões</small></header>'+
    '<div class="scroll"><table class="fx-table tr-table"><thead><tr><th>Jogador</th><th>Preparação física</th><th>Energia</th><th>Lesão</th></tr></thead><tbody>'+
    players.map(p=>{const inj=p.injury&&injuredOn(p,healthDay());return '<tr><td>'+playerLink(p)+'</td><td><div class="tr-bar">'+bar(prepOf(p),55)+'<b>'+prepOf(p)+'%</b></div></td><td><div class="tr-bar">'+bar(p.fitness,65)+'<b>'+Math.round(p.fitness)+'%</b></div></td><td>'+
      (inj?'<span class="r">'+esc(injuryTypes[p.injury.kind]?.label??'Lesionado')+' · até '+new Date(p.injury.until).toLocaleDateString('pt-PT')+'</span>':'<span class="muted">—</span>')+'</td></tr>';}).join('')+
    '</tbody></table></div></section>';
}
trainingPage=(prev=>function(){return prev()+trainingDevelopmentPanel()+conditionPanel();})(trainingPage);

// --- Gabinete: só o próximo jogo, recinto e dias que faltam ---
function officeNextBody(next,pause,finished,venue,pauseLabel){
  if(pause)return '<div class="eyebrow">Pausa internacional</div><div class="score">'+esc(pauseLabel??'Seleções')+'</div>';
  if(finished||!next)return '<div class="eyebrow">'+(finished?'Época concluída':'Sem jogos marcados')+'</div><div class="score">'+esc(club(state.team))+'</div>';
  const left=Math.max(0,Math.round((fixtureDay(next)-state.today)/calendarDay));
  const when=left===0?'Hoje':left===1?'Amanhã':'Daqui a '+left+' dias';
  const place=venue?(next.neutral?(venue.name??venue.city)+' · recinto neutro':(venue.name??('Pavilhão de '+venue.city))):'Pavilhão por confirmar';
  return '<div class="eyebrow">Próximo jogo</div><div class="on-match">'+crestBadge(next.home,58)+'<div class="score">'+esc(club(next.home))+' <span class="on-x">×</span> '+esc(club(next.away))+'</div>'+crestBadge(next.away,58)+'</div>'+
    '<p class="on-venue">'+esc(place)+'</p><p class="countdown"><span class="countdown-pill'+(left===0?' now':'')+'">'+when+'</span></p>';
}

// --- plantel: separador das equipas A/B, sem filtros ---
let squadTeamView=null;
function squadTable(list,{star=null,action=null}={}){
  const order={GR:0,DefesaMedio:1,Avancado:2};
  const rows=[...list].filter(p=>!p.retired).sort((a,b)=>order[a.role]-order[b.role]||b.rating-a.rating||a.name.localeCompare(b.name,'pt'));
  return '<div class="scroll"><table class="squad-roster sq-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Nacionalidade</th><th>Idade</th><th>Potencial</th><th>Jogos</th><th>Golos</th><th>Contrato até</th>'+(action?'<th></th>':'')+'</tr></thead><tbody>'+
    rows.map(p=>'<tr'+(p===star?' class="star"':'')+'><td>'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+playerLink(p)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+natCell(p.nationality)+'</td><td>'+
      (Number.isFinite(p.age)?p.age:'—')+'</td><td>'+potentialStars(p)+'</td><td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+
      (p.team===freeAgent?'Livre':p.contractEnd?p.contractEnd+'/'+String(p.contractEnd+1).slice(-2):'—')+'</td>'+(action?'<td>'+action(p)+'</td>':'')+'</tr>').join('')+
    '</tbody></table></div>';
}
function reserveTeams(id){const owner=owningClub(id);return [owner,...[...parentOf].filter(([,p])=>p===owner).map(([t])=>t)];}
function squadTableBlock(){
  const teams=reserveTeams(state.team),owner=teams[0];
  if(!teams.includes(squadTeamView))squadTeamView=state.team;
  const team=squadTeamView,list=squad(team).filter(p=>!p.retired);
  const sw=teams.length>1?'<div class="fx-switch sq-switch">'+teams.map(t=>'<button data-squad-team="'+t+'"'+(t===team?' class="on" aria-pressed="true"':'')+'>'+esc(club(t))+'</button>').join('')+'</div>':'';
  const action=teams.length>1?p=>(team===owner?teams.slice(1):[owner]).map(dest=>'<button class="sq-move" data-act="internal-squad-move" data-id="'+p.id+'" data-destination="'+dest+'"'+(internalSquadMoveAllowed(p,dest)?'':' disabled')+'>'+(dest===owner?'Subir à equipa A':'Enviar para a '+esc(club(dest)))+'</button>').join(' '):null;
  return '<section class="fx-month" id="squad-list"><header><span>Plantel · '+esc(club(team))+'</span><small>'+list.length+' jogadores · clica no nome para abrir o perfil</small></header>'+sw+squadTable(list,{action})+'</section>';
}
const clubSquadView=new Map();
function clubSquadTabs(id,players,star){
  const teams=reserveTeams(id);
  if(teams.length<2)return squadTable(players,{star});
  const sel=teams.includes(clubSquadView.get(teams[0]))?clubSquadView.get(teams[0]):id;
  const list=sel===id?players:squad(sel).filter(p=>!p.retired);
  return '<div class="fx-switch sq-switch">'+teams.map(t=>'<button data-club-squad="'+t+'" data-owner="'+teams[0]+'"'+(t===sel?' class="on" aria-pressed="true"':'')+'>'+esc(club(t))+'</button>').join('')+'</div>'+squadTable(list,{star:sel===id?star:null});
}
function plantelHero(){
  const players=squad().filter(p=>!p.retired),day=healthDay();
  const avg=f=>players.length?average(players.map(f)):0;
  const tint=crestTint(state.team).club;
  const tile=(v,l,c='')=>'<div class="fx-tile'+(c?' '+c:'')+'"><b>'+v+'</b><small>'+l+'</small></div>';
  const out=players.filter(p=>injuredOn(p,day)).length;
  squadFilter='all';
  return '<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Plantel · Época '+state.year+'/'+String(state.year+1).slice(-2)+'</span>'+
    '<h2>'+esc(club(state.team))+'</h2>'+clubFacts(state.team)+'<div class="hero-stars">'+clubStars(state.team)+'</div></div></div>'+
    '<div class="fx-tiles">'+tile(players.length,'Jogadores')+tile(avg(p=>p.age).toFixed(1),'Idade média')+
    tile(Math.round(avg(prepOf))+'%','Prep. física')+tile(Math.round(avg(moraleOf)),'Moral')+tile(out,'Lesionados',out?'d':'')+'</div></section>';
}
let confView='ilustracao';
function confidenceRoles(){
  const preferred=naturalStarters();
  const players=squad().filter(isTransferable);
  const sw='<div class="fx-switch sq-switch"><button data-conf-view="ilustracao"'+(confView==='ilustracao'?' class="on"':'')+'>Ilustração</button><button data-conf-view="tabela"'+(confView==='tabela'?' class="on"':'')+'>Tabela</button></div>';
  let body;
  if(confView==='tabela'){
    body='<div class="scroll"><table class="fx-table"><thead><tr><th>Jogador</th><th>Papel</th><th>Confiança</th><th>Moral</th><th>Conversa</th></tr></thead><tbody>'+
      players.sort((a,b)=>(a.confidence??70)-(b.confidence??70)).map(p=>{const role=expectedSquadRole(p,preferred);return '<tr><td>'+playerLink(p)+'</td><td><select data-squad-role="'+p.id+'" aria-label="Papel de '+esc(p.name)+'">'+
        Object.entries(squadRoles).map(([key,name])=>option(key,name,role)).join('')+'</select></td><td>'+(p.confidence??70)+'%</td><td>'+moraleLabel(moraleOf(p))+'</td><td>'+
        (role==='starter'&&(p.benchStreak??0)>=3?'<button data-act="talk-player" data-id="'+p.id+'">Pede uma conversa</button>':'—')+'</td></tr>';}).join('')+'</tbody></table></div>';
  }else{
    const cols=Object.entries(squadRoles).map(([key,name])=>{
      const list=players.filter(p=>expectedSquadRole(p,preferred)===key).sort((a,b)=>b.rating-a.rating);
      return '<div class="cr-col"><h4>'+esc(name)+' <small>'+list.length+'</small></h4>'+(list.map(p=>{
        const c=p.confidence??70,m=moraleOf(p),talk=key==='starter'&&(p.benchStreak??0)>=3;
        return '<div class="cr-token'+(c<50?' low':'')+'"><span class="cr-ring" style="--v:'+c+'"><b>'+c+'</b></span><span class="cr-name">'+playerLink(p)+'<small>'+roles[p.role]+' · '+moraleLabel(m)+'</small></span>'+
          (talk?'<button data-act="talk-player" data-id="'+p.id+'">Conversar</button>':'')+'</div>';}).join('')||'<p class="muted">Ninguém neste papel.</p>')+'</div>';
    }).join('');
    body='<div class="cr-grid">'+cols+'</div><p class="tr-how">O anel mostra a confiança de cada jogador (0–100). Para mudar o papel de alguém usa o separador «Tabela».</p>';
  }
  return '<section class="fx-month conf-sec"><header><span>Confiança e papel no plantel</span><small>Quem joga com regularidade ganha confiança; titulares no banco perdem-na</small></header>'+sw+body+'</section>';
}

// --- página antes do jogo: convocatória ---
let prematchOpen=false,prematchGo=false;
function prematchPage(){
  const next=managedFixtures()[0];
  if(!next){prematchOpen=false;return center();}
  const venue=gameVenue(next),refs=typeof gameReferees==='function'?gameReferees(next):null;
  const opp=next.home===state.team?next.away:next.home;
  const oppStar=state.players.filter(p=>p.team===opp&&!p.retired).sort((a,b)=>b.rating-a.rating)[0];
  let ko='';try{ko=kickoff(next)??'';}catch{}
  const side=id=>'<div class="pm-team">'+crestBadge(id,96)+'<h3>'+esc(club(id))+'</h3><div>'+clubStars(id)+'</div></div>';
  const tint=crestTint(state.team).club;
  return '<div class="fx-page pm-page"><section class="fx-hero pm-hero" style="--h:'+tint+'">'+
    '<div class="pm-kicker"><span class="fx-kicker">Dia de jogo · '+esc(next.label)+(next.stage?' · '+esc(next.stage):'')+'</span></div>'+
    '<div class="pm-vs">'+side(next.home)+'<div class="pm-mid"><b>VS</b><span>'+esc(matchDate(next))+(ko?' · '+esc(ko):'')+'</span></div>'+side(next.away)+'</div>'+
    '<div class="pm-facts"><span>🏟 '+esc(venue?.name??('Pavilhão de '+(venue?.city??'—')))+'</span>'+(refs?'<span>Árbitros · '+refs.map(r=>esc(r[1])).join(' e ')+'</span>':'')+
      (oppStar?'<span>A vigiar · '+playerLink(oppStar)+'</span>':'')+'</div></section>'+
    callupTv()+
    '<div class="pm-actions"><button data-act="tab" data-id="'+tabs.indexOf('Tática')+'">Ajustar a tática</button><button id="pmStart" class="primary pm-start">Começar o jogo ▶</button></div></div>';
}

// --- histórico das competições ---
function recordCompetitionHistory(){
  if(!state)return;
  const out=state.compHistory??=[],y=state.year;
  if(out.some(h=>h.year===y))return;
  leagues.forEach((name,i)=>{try{const rows=table(i);if(rows.length&&rows.some(r=>r.j>0))out.push({year:y,kind:'league',label:name,podium:rows.slice(0,3).map(r=>r.id)});}catch{}});
  for(const cup of allCupEditions()){
    if(cup?.champion==null)continue;
    const fin=[...(cup.games??[])].reverse().find(g=>g.stage==='Final');
    const runner=fin?(fin.home===cup.champion?fin.away:fin.home):null;
    if(!out.some(h=>h.year===y&&h.label===cup.label))out.push({year:y,kind:'cup',label:cup.label,podium:[cup.champion,runner].filter(x=>x!=null)});
  }
}
advanceSeason=(prev=>function(...a){recordCompetitionHistory();return prev(...a);})(advanceSeason);
let compView='comp';
function compSwitch(){return '<div class="fx-switch comp-switch"><button data-comp-view="comp"'+(compView==='comp'?' class="on"':'')+'>Competição</button><button data-comp-view="hist"'+(compView==='hist'?' class="on"':'')+'>Histórico</button></div>';}
function compHistoryView(label,kind){
  const rows=(state.compHistory??[]).filter(h=>h.label===label).sort((a,b)=>b.year-a.year);
  const cell=id=>id==null?'<td>—</td>':'<td>'+crestBadge(id,22)+' '+esc(club(id))+'</td>';
  const head=kind==='league'?'<th>Época</th><th>🥇 1.º</th><th>🥈 2.º</th><th>🥉 3.º</th>':'<th>Época</th><th>🏆 Vencedor</th><th>Finalista vencido</th>';
  return '<section class="fx-month"><header><span>Histórico · '+esc(label)+'</span><small>'+rows.length+(rows.length===1?' época registada':' épocas registadas')+'</small></header>'+
    (rows.length?'<div class="scroll"><table class="fx-table ch-table"><thead><tr>'+head+'</tr></thead><tbody>'+rows.map(h=>'<tr><td>'+h.year+'/'+String(h.year+1).slice(-2)+'</td>'+
      (kind==='league'?[0,1,2]:[0,1]).map(i=>cell(h.podium[i])).join('')+'</tr>').join('')+'</tbody></table></div>':
      '<p class="fx-empty">Ainda sem histórico. O primeiro registo entra no fim desta época.</p>')+'</section>';
}
standings=(prev=>function(){
  if(compView!=='hist')return compSwitch()+prev();
  const country=standingCountry(league);
  const divisions=leagues.flatMap((name,i)=>standingCountry(i)===country?[option(i,name,league)]:[]);
  const controls='<select id="standingCountry" aria-label="País">'+countries.map((name,i)=>option(i,name,country)).join('')+'</select><select id="league" aria-label="Divisão ou zona">'+divisions.join('')+'</select>';
  return compSwitch()+compHero(leagues[league],'Ligas · '+countries[country]+' · Histórico',controls)+compHistoryView(leagues[league],'league');
})(standings);
nationalCups=(prev=>function(){
  if(compView!=='hist')return compSwitch()+prev();
  const list=countryCups(nationalCupCountry);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0]?.rule.label;
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3].map(id=>option(id,countries[id],nationalCupCountry)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  return compSwitch()+compHero(cupPick,'Taças · '+countries[nationalCupCountry]+' · Histórico',controls)+compHistoryView(cupPick,'cup');
})(nationalCups);
europa=(prev=>function(){
  if(compView!=='hist')return compSwitch()+prev();
  const label=cups[europeanCupSelection];
  const sel='<section class="fx-round-bar"><span class="fx-kicker">Europa-WSE</span><div class="fx-switch">'+cups.map((name,id)=>'<button data-act="euro-cup" data-id="'+id+'"'+(id===europeanCupSelection?' class="on" aria-pressed="true"':'')+'>'+esc(name)+'</button>').join('')+'</div></section>';
  return compSwitch()+sel+compHistoryView(label,'cup');
})(europa);
america=(prev=>function(){return compSwitch()+(compView==='hist'?compHistoryView(clubCupRules[2].label,'cup'):prev());})(america);
world=(prev=>function(){return compSwitch()+(compView==='hist'?compHistoryView(clubCupRules[3].label,'cup'):prev());})(world);

// --- troféus no histórico do jogador ---
function titlesFor(team,year){
  const out=clubTitles(team).filter(t=>t.year===year).map(t=>t.label);
  for(const h of state.compHistory??[])if(h.year===year&&h.podium[0]===team&&!out.includes(h.label))out.push(h.label);
  return out;
}
function playerTrophies(p){
  const seasons=(state.playerSeasons??[]).filter(r=>r.id===p.id).map(r=>({year:r.year,clubs:r.clubs}));
  if(!p.retired&&p.team>=0)seasons.push({year:state.year,clubs:[p.team]});
  const list=[];
  for(const s of seasons)for(const t of new Set(s.clubs))for(const label of titlesFor(t,s.year))list.push({year:s.year,team:t,label});
  return list.sort((a,b)=>b.year-a.year);
}
playerHistoryPage=(prev=>function(p){
  const tr=playerTrophies(p);
  const sec='<section class="fx-month"><header><span>Troféus</span><small>'+tr.length+(tr.length===1?' conquista':' conquistas')+'</small></header>'+
    (tr.length?'<div class="pp-trophies">'+tr.map(t=>'<div class="pp-trophy"><span class="pp-cup">🏆</span><div><b>'+esc(t.label)+'</b><small>'+t.year+'/'+String(t.year+1).slice(-2)+' · '+esc(club(t.team))+'</small></div></div>').join('')+'</div>':
      '<p class="fx-empty">Ainda sem troféus desde o início da carreira.</p>')+'</section>';
  const html=prev(p);
  return html.replace('<div class="pp-hist">','<div class="pp-hist">'+sec);
})(playerHistoryPage);

// --- jogadores das notícias clicáveis ---
let playerNameIndex=null,playerNameKey='';
function linkPlayersIn(nodes){
  if(!state?.players||!nodes.length)return;
  const key=state.players.length+':'+state.year;
  if(key!==playerNameKey){
    playerNameKey=key;const counts=new Map(),ids=new Map();
    for(const p of state.players){if(p.retired||!p.name||p.name.length<5)continue;counts.set(p.name,(counts.get(p.name)??0)+1);ids.set(p.name,p.id);}
    for(const p of squad())ids.set(p.name,p.id);
    const names=[...ids.keys()].filter(n=>counts.get(n)===1||squad().some(p=>p.name===n)).sort((a,b)=>b.length-a.length);
    playerNameIndex={ids,re:names.length?new RegExp('(?<![\\p{L}\\p{N}])('+names.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\p{L}\\p{N}])','gu'):null};
  }
  if(!playerNameIndex.re)return;
  for(const root of nodes){
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>!n.nodeValue.trim()||n.parentElement?.closest('button,a,select,option,svg')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
    const list=[];while(walker.nextNode())list.push(walker.currentNode);
    for(const node of list){
      const text=node.nodeValue,re=playerNameIndex.re;re.lastIndex=0;
      if(!re.test(text))continue;re.lastIndex=0;
      const frag=document.createDocumentFragment();let last=0;
      for(const m of text.matchAll(re)){
        frag.append(text.slice(last,m.index));
        const b=document.createElement('button');b.type='button';b.className='plink';b.dataset.player=playerNameIndex.ids.get(m[1]);b.textContent=m[1];
        frag.append(b);last=m.index+m[1].length;
      }
      frag.append(text.slice(last));node.replaceWith(frag);
    }
  }
}

// --- barra de cima: menu ao lado do logo, países com ligas e taças, Europa, América, Internacional ---
function headerNavHtml(){
  const items=countries.map((name,i)=>{
    const ls=leagues.map((l,j)=>[l,j]).filter(([,j])=>standingCountry(j)===i);
    const cs=[0,1,3].includes(i)?countryCups(i).map(x=>x.rule.label):[];
    if(!ls.length&&!cs.length)return '';
    return '<details class="cn-item"><summary title="'+esc(name)+'">'+flagIcon(name)+'</summary><div class="cn-menu"><h5>'+flagIcon(name)+' '+esc(name)+'</h5>'+
      (ls.length?'<span class="cn-sub">Ligas</span>'+ls.map(([l,j])=>'<button data-nav-league="'+j+'">'+esc(l)+'</button>').join(''):'')+
      (cs.length?'<span class="cn-sub">Taças</span>'+cs.map(l=>'<button data-nav-cup="'+esc(l)+'" data-country="'+i+'">'+esc(l)+'</button>').join(''):'')+'</div></details>';
  }).join('');
  const europe='<details class="cn-item cn-text"><summary>Europa</summary><div class="cn-menu"><h5>Europa</h5>'+cups.map((n,i)=>'<button data-nav-euro="'+i+'">'+esc(n)+'</button>').join('')+'</div></details>';
  const am='<button class="cn-text cn-btn" data-nav-tab="América-CPRS">América</button>';
  const wo='<button class="cn-text cn-btn" data-nav-tab="World">Internacional</button>';
  return items+europe+am+wo;
}
function updateHeaderChrome(){
  const brand=document.querySelector('.game-brand'),menu=$('toMenu');
  if(brand&&menu&&menu.parentElement!==brand)brand.append(menu);
  let nav=$('compNav');
  if(!nav){nav=document.createElement('nav');nav.id='compNav';nav.className='comp-nav';nav.setAttribute('aria-label','Competições');$('todayChip').after(nav);}
  const show=Boolean(state&&!titleOpen&&!careerMenuOpen&&!state.match&&!state.matchSummary);
  nav.hidden=!show;
  if(show)nav.innerHTML=headerNavHtml();
  for(const b of document.querySelectorAll('.side-nav button'))if(b.textContent.trim()==='World')b.textContent='Internacional';
  if(show)linkPlayersIn([...document.querySelectorAll('.news-day')]);
}
renderView=(prev=>function(){prev();try{updateHeaderChrome();}catch(e){console.error(e);}})(renderView);

// --- cliques novos ---
document.addEventListener('toggle',e=>{const d=e.target;if(d.classList?.contains('cn-item')&&d.open)for(const o of document.querySelectorAll('.cn-item[open]'))if(o!==d)o.open=false;},true);
document.addEventListener('click',e=>{
  if(!e.target.closest?.('.cn-item'))for(const o of document.querySelectorAll('.cn-item[open]'))o.open=false;
  const t=e.target.closest?.('#advanceDay,#pmStart,[data-act="tab"],[data-act="title"],[data-squad-team],[data-club-squad],[data-conf-view],[data-comp-view],[data-nav-league],[data-nav-cup],[data-nav-euro],[data-nav-tab]');
  if(!t||!state)return;
  const stop=()=>{e.preventDefault();e.stopImmediatePropagation();};
  const go=name=>{tab=name;playerPageId=null;prematchOpen=false;render();window.scrollTo(0,0);};
  if(t.id==='advanceDay'){
    if(prematchGo||state.match||state.matchSummary)return;
    if(t.textContent.trim()==='JOGO'&&!nationalPause(state)&&managedFixtures().length&&!prematchOpen){stop();prematchOpen=true;playerPageId=null;render();window.scrollTo(0,0);}
    else prematchOpen=false;
    return;
  }
  if(t.id==='pmStart'){stop();prematchOpen=false;prematchGo=true;try{$('advanceDay').click();}finally{prematchGo=false;}return;}
  if(t.dataset.act==='tab'||t.dataset.act==='title'){prematchOpen=false;compView='comp';return;}
  if(t.dataset.squadTeam!==undefined){stop();squadTeamView=Number(t.dataset.squadTeam);render();return;}
  if(t.dataset.clubSquad!==undefined){stop();clubSquadView.set(Number(t.dataset.owner),Number(t.dataset.clubSquad));render();return;}
  if(t.dataset.confView){stop();confView=t.dataset.confView;render();return;}
  if(t.dataset.compView){stop();compView=t.dataset.compView;render();return;}
  if(t.dataset.navLeague!==undefined){stop();league=Number(t.dataset.navLeague);compView='comp';go('Ligas');return;}
  if(t.dataset.navCup!==undefined){stop();nationalCupCountry=Number(t.dataset.country);cupPick=t.dataset.navCup;compView='comp';go('Taças');return;}
  if(t.dataset.navEuro!==undefined){stop();europeanCupSelection=Number(t.dataset.navEuro);compView='comp';go('Europa-WSE');return;}
  if(t.dataset.navTab){stop();compView='comp';go(t.dataset.navTab);}
},true);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.60 ===== */
.setup-stars .pp-stars i,.hero-stars .pp-stars i{font-size:1.15rem}
.hero-stars{margin-top:2px}
.star-card .star-rating .pp-stars i{font-size:1.6rem}
.on-match{display:flex;align-items:center;gap:16px;margin:8px 0 4px}
.on-match .score{margin:0}
.on-x{opacity:.5;margin:0 4px}
.on-venue{margin:6px 0 2px;color:var(--muted);font-weight:600}
.sq-switch{margin:10px 14px 6px;flex-wrap:wrap}
.sq-move{padding:4px 10px;font-size:.78rem}
.cr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;padding:6px 14px 4px}
.cr-col{background:#ffffff08;border:1px solid #ffffff12;border-radius:12px;padding:10px}
.cr-col h4{margin:0 0 8px;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:#ffd56e;display:flex;justify-content:space-between}
.cr-col h4 small{color:var(--muted)}
.cr-token{display:flex;align-items:center;gap:10px;padding:6px;border-radius:10px;margin-bottom:6px;background:#00000033}
.cr-token.low{box-shadow:inset 3px 0 0 #ff8f8f}
.cr-ring{--v:70;display:grid;place-items:center;width:42px;height:42px;border-radius:50%;flex:none;background:conic-gradient(#7be0a0 calc(var(--v)*1%),#ffffff1a 0)}
.cr-token.low .cr-ring{background:conic-gradient(#ff8f8f calc(var(--v)*1%),#ffffff1a 0)}
.cr-ring b{display:grid;place-items:center;width:32px;height:32px;border-radius:50%;background:#141a26;font-size:.78rem}
.cr-name{display:flex;flex-direction:column;min-width:0;flex:1}
.cr-name small{color:var(--muted);font-size:.72rem}
.cr-token button{padding:3px 8px;font-size:.72rem}
.tr-how{margin:8px 14px 10px;color:var(--muted);font-size:.84rem}
.tr-table td,.tr-table th{padding:7px 12px}
.tg{display:inline-grid;place-items:center;min-width:2.6em;padding:2px 6px;border-radius:7px;font-weight:800;background:#ffffff14}
.tg.g{background:#3ccf7a33;color:#7be0a0}.tg.y{background:#c9b23d33;color:#ffd56e}.tg.r{background:#ff6b6b26;color:#ff8f8f}
.tr-table .g{color:#7be0a0}.tr-table .r{color:#ff8f8f}.tr-table .y{color:#ffd56e}
.tr-ch span{margin-right:8px;white-space:nowrap;font-size:.82rem}
.tr-bar{display:flex;align-items:center;gap:8px}.tr-bar .pc-bar{width:120px}
.tr-dev,.tr-cond{margin-top:14px}
.pp-bottom{grid-template-columns:repeat(6,minmax(150px,1fr))}
.pp-big small{font-size:.8rem;color:var(--muted)}
.pp-trophies{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;padding:10px 14px 14px}
.pp-trophy{display:flex;gap:10px;align-items:center;padding:10px;border-radius:12px;background:linear-gradient(135deg,#ffd56e22,#ffffff08);border:1px solid #ffd56e44}
.pp-cup{font-size:1.6rem}.pp-trophy small{display:block;color:var(--muted)}
.comp-switch{margin:0 0 10px}
.ch-table td{padding:8px 12px}
.pm-hero{display:block;text-align:center}
.pm-kicker{margin-bottom:8px}
.pm-vs{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:20px}
.pm-team{display:flex;flex-direction:column;align-items:center;gap:6px}
.pm-team h3{margin:4px 0 0;font-size:1.5rem;letter-spacing:.02em}
.pm-mid{display:flex;flex-direction:column;align-items:center;gap:6px}
.pm-mid b{font-size:2.6rem;font-weight:900;color:#ffd56e;letter-spacing:.06em}
.pm-mid span{color:var(--muted);font-weight:600}
.pm-facts{display:flex;justify-content:center;flex-wrap:wrap;gap:10px 22px;margin-top:14px;color:var(--muted);font-size:.9rem}
.pm-page .cu-panel{margin-top:14px}
.pm-actions{display:flex;justify-content:flex-end;gap:12px;margin:16px 0 8px}
.pm-start{font-size:1.1rem;padding:12px 28px;letter-spacing:.04em}
.game-brand{display:flex;align-items:center;gap:14px}
.game-brand #toMenu{flex:none}
.comp-nav{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.comp-nav[hidden]{display:none!important}
.cn-item{position:relative}
.cn-item>summary{list-style:none;cursor:pointer;display:grid;place-items:center;height:30px;min-width:34px;padding:0 6px;border-radius:8px;background:#ffffff0d;border:1px solid #ffffff1a}
.cn-item>summary::-webkit-details-marker{display:none}
.cn-item[open]>summary,.cn-item>summary:hover,.cn-btn:hover{background:#ffd56e33;border-color:#ffd56e88}
.cn-item .flag{width:22px;height:14px}
.cn-text>summary,.cn-btn{font-weight:700;font-size:.8rem;padding:0 10px;height:30px;border-radius:8px;background:#ffffff0d;border:1px solid #ffffff1a;color:var(--ink)}
.cn-menu{position:absolute;top:36px;left:0;z-index:50;min-width:230px;padding:10px;border-radius:12px;background:#121826;border:1px solid #ffffff22;box-shadow:0 18px 40px #000a;display:flex;flex-direction:column;gap:2px}
.cn-menu h5{margin:0 0 6px;font-size:.85rem;display:flex;align-items:center;gap:6px}
.cn-sub{font-size:.66rem;text-transform:uppercase;letter-spacing:.1em;color:#ffd56e;margin:6px 0 2px}
.cn-menu button{all:unset;cursor:pointer;padding:6px 8px;border-radius:7px;font-size:.86rem}
.cn-menu button:hover,.cn-menu button:focus-visible{background:#ffd56e22;color:#ffd56e}
.news-day .plink{font-weight:700}
.sp-word{display:inline-grid;place-items:center;width:46px;height:46px;border-radius:12px;flex:none;background:linear-gradient(135deg,hsl(var(--sp) 62% 46%),hsl(calc(var(--sp) + 40) 58% 28%));color:#fff;font-weight:900;letter-spacing:.05em;box-shadow:inset 0 0 0 1px #ffffff33}
.sp-cell .sp-word{width:28px;height:28px;border-radius:7px;font-size:.7rem;vertical-align:middle;margin-right:6px}
.sp-img{display:inline-grid;place-items:center;width:64px;height:46px;border-radius:10px;background:#fff;padding:4px;flex:none}
.sp-img img{max-width:100%;max-height:100%;object-fit:contain}
.sp-cell .sp-img{width:34px;height:28px;margin-right:6px;vertical-align:middle}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
