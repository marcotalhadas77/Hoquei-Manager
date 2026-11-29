"""V3.96 · Estatuto e felicidade (inspirado no Squad Status e no painel Happiness do CM4):
- tabela do Plantel com colunas Estatuto (escolhe-se ali) e Felicidade (verde/amarelo/vermelho, motivos ao passar o rato);
- a caixa «Confiança e papel no plantel» sai do fundo do Plantel e passa a sub-separador Plantel › Estatuto e felicidade;
- no perfil, «Forma e confiança» passa a «Felicidade» com os motivos escritos."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# Plantel: sub-separador novo
once("<button data-squad-sub=\"numeros\">Numeração e capitães</button><button data-squad-sub=\"promessas\">Promessas</button>",
     "<button data-squad-sub=\"estatuto\">Estatuto e felicidade</button><button data-squad-sub=\"numeros\">Numeração e capitães</button><button data-squad-sub=\"promessas\">Promessas</button>", "sqbtn")
once("[['numeros','Numeração'],['capitaes','Capitães'],['promessas','Promessas']]",
     "[['estatuto','Estatuto e felicidade'],['numeros','Numeração'],['capitaes','Capitães'],['promessas','Promessas']]", "sqsw")
once("(squadSub==='capitaes'?captainsPage():squadSub==='promessas'?promisesPage():numbersPage())",
     "(squadSub==='capitaes'?captainsPage():squadSub==='promessas'?promisesPage():squadSub==='estatuto'?statusPage():numbersPage())", "sqpage")
once("'+(squadSub==='promessas'?'Plantel · Promessas':'Plantel · Numeração e capitães')+'",
     "'+(squadSub==='promessas'?'Plantel · Promessas':squadSub==='estatuto'?'Plantel · Estatuto e felicidade':'Plantel · Numeração e capitães')+'", "sqkick")

JS = r"""
// ===== V3.96 · Estatuto e felicidade =====
const ST_ROLES={chave:'Peça-chave',titular:'Titular',rotacao:'Rotação',suplente:'Suplente',promessa:'Promessa',jovem:'Jovem',dispensavel:'Dispensável'};
const ST_ORDER=['chave','titular','rotacao','suplente','promessa','jovem','dispensavel'];
const ST_TO_ROLE={chave:'starter',titular:'starter',rotacao:'rotation',suplente:'rotation',promessa:'prospect',jovem:'prospect',dispensavel:'rotation'};
function stDerived(p){
  let pref=[];try{pref=naturalStarters();}catch{}
  const role=expectedSquadRole(p,pref);
  const same=squad().filter(q=>!q.retired&&(q.role==='GR')===(p.role==='GR')).sort((a,b)=>b.rating-a.rating),k=same.indexOf(p);
  if(role==='starter')return k===0||(p.role!=='GR'&&k===1)?'chave':'titular';
  if(role==='prospect')return (p.age??20)<=19?'jovem':'promessa';
  return k>=(p.role==='GR'?2:8)?'suplente':'rotacao';
}
function stOf(p){return ST_ROLES[p.ctRole]&&(!p.squadRole||ST_TO_ROLE[p.ctRole]===p.squadRole)?p.ctRole:stDerived(p);}
function stSet(p,k){
  if(!ST_ROLES[k]||p.team!==state.team)return;
  const before=ST_ORDER.indexOf(stOf(p)),after=ST_ORDER.indexOf(k);
  p.ctRole=k;p.squadRole=ST_TO_ROLE[k];
  if(k==='dispensavel'&&(!p.tStatus||p.tStatus==='none'))trSetStatus(p,'dispensavel');
  if(after>before&&before<=2&&after>=3){moodShift(p,{unrest:8,confidence:-4});pushNews({kind:'unrest',mine:true,team:state.team,pid:p.id,text:p.name+' não gostou de passar a '+ST_ROLES[k].toLowerCase()+'.'});}
  else if(after<before)moodShift(p,{confidence:3,unrest:-3});
}
// felicidade com motivos
function hapOf(p){
  const m=state.playerMood?.[p.id]??{},R=[];let s=60;
  const conf=p.confidence??70;s+=(conf-70)*.5;s-=(m.unrest??0)*.4;
  if(m.wantsOut){R.push(['-','Quer sair do clube'+(clubs[m.rumourClub]?' (interesse do '+club(m.rumourClub)+')':'')]);s-=10;}
  else if(m.rumourClub!=null&&clubs[m.rumourClub]&&(m.unrest??0)>=20)R.push(['-','Inquieto com o interesse do '+club(m.rumourClub)]);
  const st=stOf(p),bench=p.benchStreak??0;
  if((st==='chave'||st==='titular')&&bench>=2){R.push(['-','Quer jogar mais: ficou de fora nos últimos '+bench+' jogos']);s-=8;}
  else if(st==='chave'||st==='titular'){R.push(['+','Contente com o papel de '+ST_ROLES[st].toLowerCase()]);s+=6;}
  else if((st==='promessa'||st==='jovem')&&(p.age??20)<=21){R.push(['+','Motivado por ter espaço para crescer']);s+=4;}
  if(st==='suplente'||st==='dispensavel'){const avg=squad().reduce((a,q)=>a+q.rating,0)/Math.max(1,squad().length);if(p.rating>=avg+2){R.push(['-','Acha que merece mais do que ser '+ST_ROLES[st].toLowerCase()]);s-=6;}}
  if(p.tStatus==='lista'&&!m.wantsOut){R.push(['-','Magoado por estar na lista de transferências']);s-=6;}
  const log=(state.promiseLog??[]).filter(x=>x.pid===p.id);
  if(p.promise)R.push(['~','À espera que cumpras a promessa: '+(IX_PROM[p.promise.type]??'').toLowerCase()]);
  if(log.some(x=>x.status==='broken'&&state.today-(x.end??0)<=60*DAY)){R.push(['-','Sente-se enganado: quebraste uma promessa']);s-=10;}
  else if(log.some(x=>x.status==='kept'&&state.today-(x.end??0)<=60*DAY)){R.push(['+','Cumpriste o que lhe prometeste']);s+=5;}
  if(p.contractEnd===state.year&&p.preAgreed==null&&new Date(state.today).getUTCMonth()<=5)R.push(['~','Quer saber se vai renovar o contrato']);
  if(p.wage){const peers=squad().filter(q=>q!==p&&Math.abs(q.rating-p.rating)<=3&&q.wage);if(peers.length){const avg=peers.reduce((a,q)=>a+q.wage,0)/peers.length;if(avg>p.wage*1.3){R.push(['-','Quer ganhar como os colegas do mesmo nível']);s-=5;}}}
  if(p.rivalArrived&&state.today-p.rivalArrived.day<=60*DAY)R.push(['-','Preocupado com a chegada de '+p.rivalArrived.name]);
  if(state.lastStarSale&&state.today-state.lastStarSale.day<=30*DAY&&state.lastStarSale.pid!==p.id)R.push(['-','Abalado com a venda de '+state.lastStarSale.name]);
  if((m.rel??0)>=4){R.push(['+','Boa relação contigo']);s+=5;}else if((m.rel??0)<=-3){R.push(['-','Relação tensa contigo']);s-=8;}
  if((m.form??0)>=2)R.push(['+','Em boa forma']);else if((m.form??0)<=-2)R.push(['-','Anda em baixo de forma']);
  try{if(injuredOn(p,healthDay()))R.push(['-','Frustrado com a lesão']);}catch{}
  if(!R.length){R.push(['+','Sem queixas']);s+=5;}
  const tone=s>=65?'g':s>=45?'y':'r';
  return {s:Math.round(s),tone,label:tone==='g'?'Contente':tone==='y'?'Normal':'Descontente',reasons:R};
}
function hapDot(p,withLabel=true){const h=hapOf(p);return '<span class="hap hap-'+h.tone+'" title="'+esc(h.reasons.map(r=>(r[0]==='+'?'✓ ':r[0]==='-'?'✗ ':'• ')+r[1]).join('\n'))+'"><i></i>'+(withLabel?h.label:'')+'</span>';}
// registos para os motivos
trNewRival=(prev=>function(p){
  prev(p);
  for(const q of ixSquad())if(q.id!==p.id&&(q.role==='GR')===(p.role==='GR')&&q.rating<=p.rating+2&&q.rating>=p.rating-6)q.rivalArrived={day:state.today,name:p.name};
})(trNewRival);
completeTransfer=(prev=>function(p,buyer,fee,years){
  const seller=p.team;let star=false;
  if(seller===state.team&&owningClub(buyer)!==owningClub(state.team)){const sq=squad().filter(q=>!q.retired).sort((a,b)=>b.rating-a.rating);star=sq.indexOf(p)>=0&&sq.indexOf(p)<3;}
  prev(p,buyer,fee,years);
  if(star)state.lastStarSale={day:state.today,name:p.name,pid:p.id};
  if(owningClub(buyer)!==owningClub(state.team))p.rivalArrived=undefined;
})(completeTransfer);
// tabela do Plantel com Estatuto e Felicidade (só no teu clube)
squadTable=(prev=>function(list,opts={}){
  const mine=list.length&&list.every(p=>owningClub(p.team)===owningClub(state.team));
  if(!mine)return prev(list,opts);
  const {star=null,action=null}=opts;
  const order={GR:0,DefesaMedio:1,Avancado:2};
  const rows=[...list].filter(p=>!p.retired).sort((a,b)=>order[a.role]-order[b.role]||b.rating-a.rating||a.name.localeCompare(b.name,'pt'));
  const own=list.some(p=>p.team===state.team);
  return '<div class="scroll"><table class="squad-roster sq-table"><thead><tr><th>Jogador</th><th>Posição</th><th>Nacionalidade</th><th>Idade</th><th>Potencial</th>'+(own?'<th>Estatuto</th><th>Felicidade</th>':'')+'<th>Jogos</th><th>Golos</th><th>Contrato até</th>'+(action?'<th></th>':'')+'</tr></thead><tbody>'+
    rows.map(p=>'<tr'+(p===star?' class="star"':'')+'><td>'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+playerLink(p)+medicalBadge(p)+'</td><td>'+roles[p.role]+'</td><td>'+natCell(p.nationality)+'</td><td>'+
      (Number.isFinite(p.age)?p.age:'—')+'</td><td>'+potentialStars(p)+'</td>'+
      (own?(p.team===state.team?'<td><select class="st-sel" data-st-set="'+p.id+'">'+ST_ORDER.map(k=>'<option value="'+k+'"'+(stOf(p)===k?' selected':'')+'>'+ST_ROLES[k]+'</option>').join('')+'</select></td><td>'+hapDot(p)+'</td>':'<td>—</td><td>—</td>'):'')+
      '<td>'+(p.gamesPlayed??0)+'</td><td>'+(p.goals??0)+'</td><td>'+
      (p.team===freeAgent?'Livre':p.contractEnd?p.contractEnd+'/'+String(p.contractEnd+1).slice(-2):'—')+'</td>'+(action?'<td>'+action(p)+'</td>':'')+'</tr>').join('')+
    '</tbody></table></div>';
})(squadTable);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.dataset?.stSet)return;
  const p=state.players[Number(el.dataset.stSet)];if(!p)return;
  stSet(p,el.value);commit(p.name+' passa a '+ST_ROLES[el.value]+'.');
},true);
// a caixa grande sai do fundo do Plantel
plantelTv=function(){
  const day=healthDay(),hasPatients=squad().some(p=>injuredOn(p,day)||returningOn(p,day));
  return transferProposal()+(hasPatients?medicalPanel():'')+squadTableBlock()+retiredPlayerHistory();
};
// sub-separador Plantel › Estatuto e felicidade
function statusPage(){
  const list=squad().filter(p=>!p.retired);
  const cnt={g:0,y:0,r:0};const haps=new Map(list.map(p=>{const h=hapOf(p);cnt[h.tone]++;return [p.id,h];}));
  const cols=ST_ORDER.map(k=>{
    const ps=list.filter(p=>stOf(p)===k).sort((a,b)=>b.rating-a.rating);
    if(!ps.length)return '';
    return '<div class="st-col"><h4>'+ST_ROLES[k]+' <small>'+ps.length+'</small></h4>'+ps.map(p=>{const h=haps.get(p.id),c=p.confidence??70;
      const ask=h.tone==='r'||((k==='chave'||k==='titular')&&(p.benchStreak??0)>=3);
      return '<div class="st-card st-'+h.tone+'"><div class="st-top"><span class="cr-ring" style="--v:'+c+'"><b>'+c+'</b></span><div>'+playerLink(p)+'<small>'+esc(roles[p.role])+' · '+(p.gamesPlayed??0)+' jogos</small></div>'+hapDot(p,false)+'</div>'+
        '<ul>'+h.reasons.slice(0,3).map(r=>'<li class="r'+(r[0]==='+'?'p':r[0]==='-'?'n':'m')+'">'+esc(r[1])+'</li>').join('')+'</ul>'+
        (ask?'<button class="mk-mini" data-act="talk-player" data-id="'+p.id+'">Conversar</button>':'')+'</div>';}).join('')+'</div>';
  }).join('');
  return '<section class="fx-month st-sec"><header><span>Estatuto e felicidade</span><small>'+cnt.g+' contentes · '+cnt.y+' normais · '+cnt.r+' descontentes · o anel é a confiança</small></header>'+
    '<div class="st-grid">'+cols+'</div><p class="tr-how">O estatuto muda-se na tabela do Plantel. Quem é titular ou peça-chave e fica no banco perde confiança; descer o estatuto de um titular deixa-o descontente. Passa o rato pela felicidade para ver todos os motivos.</p></section>'+
    confidenceRoles();
}
// tarefas «pede uma conversa» abrem o sub-separador
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-act="open-pending"][data-view="confidence"]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();tab='Plantel';squadSub='estatuto';playerPageId=null;render();scrollTo(0,0);
},true);
// perfil: «Forma e confiança» passa a «Felicidade»
playerPage=(prev=>function(p){
  let html=prev(p);
  if(!p||p.team!==state.team||playerPageTab!=='overview')return html;
  const h=hapOf(p),conf=p.confidence??70,m=state.playerMood?.[p.id]??{},formV=m.form??0;
  const box='<section class="fx-month pp-card pp-hap"><header><span>Felicidade</span></header><p class="pp-big hap-'+h.tone+'-t">'+h.label+'</p>'+
    '<ul class="hap-list">'+h.reasons.slice(0,5).map(r=>'<li class="r'+(r[0]==='+'?'p':r[0]==='-'?'n':'m')+'">'+esc(r[1])+'</li>').join('')+'</ul>'+
    '<small class="muted">Confiança '+conf+' · '+(formV>=1.5?'em boa forma':formV<=-1.5?'fora de forma':'forma normal')+' · estatuto: '+ST_ROLES[stOf(p)]+'</small></section>';
  return html.replace(/<section class="fx-month pp-card"><header><span>Forma e confiança<\/span><\/header>[\s\S]*?<\/section>/,box);
})(playerPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
CSS = r"""
/* ===== V3.96 · estatuto e felicidade ===== */
.hap{display:inline-flex;align-items:center;gap:6px;font-size:.8rem;font-weight:700;white-space:nowrap;cursor:help}
.hap i{width:11px;height:11px;border-radius:50%;display:inline-block}
.hap-g i{background:#7be0a0;box-shadow:0 0 6px #7be0a0}.hap-y i{background:#ffd56e}.hap-r i{background:#ff8f8f;box-shadow:0 0 6px #ff8f8f}
.hap-g{color:#7be0a0}.hap-y{color:#ffd56e}.hap-r{color:#ff8f8f}
.st-sel{padding:4px 8px;border-radius:8px;font-size:.8rem}
.st-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;padding:12px 16px}
.st-col h4{margin:0 0 8px;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:#ffd56e}
.st-col h4 small{color:var(--muted);margin-left:4px}
.st-card{padding:10px 12px;border-radius:12px;background:#ffffff08;border:1px solid #ffffff12;margin-bottom:8px;box-shadow:inset 3px 0 0 #ffffff22}
.st-card.st-g{box-shadow:inset 3px 0 0 #7be0a0}.st-card.st-y{box-shadow:inset 3px 0 0 #ffd56e}.st-card.st-r{box-shadow:inset 3px 0 0 #ff8f8f}
.st-top{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:10px}
.st-top div{display:flex;flex-direction:column}.st-top small{color:var(--muted)}
.st-card ul,.hap-list{list-style:none;margin:8px 0 6px;padding:0;display:grid;gap:3px;font-size:.8rem}
.rp::before{content:'✓ ';color:#7be0a0}.rn::before{content:'✗ ';color:#ff8f8f}.rm::before{content:'• ';color:#ffd56e}
.hap-g-t{color:#7be0a0}.hap-y-t{color:#ffd56e}.hap-r-t{color:#ff8f8f}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
