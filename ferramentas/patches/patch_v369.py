"""V3.69 · Datas do hoqueipatins.pt (Elite Cup 29/10–01/11, Supertaça 07/11, Placard 08/11), menu Países ao centro,
expectativa do próximo jogo (Adeptos), equipas B sem contratações (prodígios vão para a B), numeração 1–99 e capitães."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] expected 1 match, found {n}")
    html = html.replace(old, new)

# --- datas: Elite Cup 29/10 (QF), 31/10 (MF), 01/11 (F); Supertaça 07/11; ligas a partir de 08/11 ---
once("{label:'Elite Cup',country:0,days:[1,2,3]", "{label:'Elite Cup',country:0,days:[1,3,4]", "elite")
once("{label:'Supertaça António Livramento',country:0,days:[5]", "{label:'Supertaça António Livramento',country:0,days:[10]", "super")
once("s.round===0&&openingDaysFor(s.year).includes(s.openingDay)", "s.round===0&&Number.isInteger(s.openingDay)", "valopen1")
once("cup.schedule.every(g=>openingStageDays(rule,s.year).includes(g.openingDay)&&", "cup.schedule.every(g=>Number.isInteger(g.openingDay)&&", "valopen2")
once("const openingDelay=round===1&&state?.year===year&&state.openingCups?.length?Math.max(...openingDaysFor(year)):0;",
     "const openingDelay=round>=1&&state?.year===year&&state.openingCups?.length?Math.round(Math.max(...openingDaysFor(year))*(seasonLength-round)/(seasonLength-1)):0;", "delay")
# --- equipas B não contratam; prodígios comprados pela A vão rodar na B ---
once("const buyers=shuffled(clubs.filter(c=>c.id!==state.team&&rosters.get(c.id).length<22));",
     "const buyers=shuffled(clubs.filter(c=>c.id!==state.team&&!parentOf.has(c.id)&&rosters.get(c.id).length<22));", "bbuy")
once("    completeTransfer(selected,buyer.id,fee,years);", "    completeTransfer(selected,buyer.id,fee,years);routeProdigy(selected,buyer.id);", "prodigy")

JS = r"""
// ===== V3.69 =====
// --- prodígios para a equipa B ---
function isProdigy(p,team){
  if(!p||p.age==null||p.age>20||((p.potential??p.rating)-p.rating)<12)return false;
  const ranked=squad(team).filter(q=>!q.retired).sort((a,b)=>b.rating-a.rating);
  return ranked.indexOf(p)>=7||ranked.length>=12;
}
function routeProdigy(p,team){
  const res=reserveTeams(team).slice(1);
  if(!res.length||!isProdigy(p,team))return false;
  p.team=res[0];assignShirt(p);
  if(owningClub(team)===owningClub(state.team))pushNews({kind:'transfer',mine:true,team:state.team,text:p.name+' é um jovem prodígio: vai rodar na '+club(res[0])+' para ganhar minutos.'});
  return true;
}
deal=(prev=>function(){
  const id=negotiation?.id,buy=negotiation?.buy;
  if(buy&&parentOf.has(state.team))return message('As equipas B não fazem contratações. Os reforços são contratados pela equipa A.');
  const before=state.players[id]?.team;
  prev();
  const p=state.players[id];
  if(buy&&p&&p.team===state.team&&before!==state.team){assignShirt(p);routeProdigy(p,state.team);render();}
})(deal);

// --- numeração 1–99 ---
const shirtOk=(p,n)=>Number.isInteger(n)&&n>=1&&n<=99&&(n!==1||p.role==='GR');
function teamShirts(team,except=null){const m=new Map();for(const q of squad(team))if(q!==except&&!q.retired&&Number.isInteger(q.shirt))m.set(q.shirt,q);return m;}
function freeShirt(p,team=p.team){
  const used=teamShirts(team,p);
  const pref=p.role==='GR'?[1,12,13,16,20,25,30,31,33,99]:[...Array(98)].map((_,i)=>i+2);
  for(const n of [p.shirt,...pref])if(shirtOk(p,n)&&!used.has(n))return n;
  for(let n=2;n<=99;n++)if(!used.has(n))return n;
  return null;
}
function assignShirt(p){
  if(!p||p.team<0)return;
  const used=teamShirts(p.team,p);
  if(!shirtOk(p,p.shirt)||used.has(p.shirt))p.shirt=freeShirt(p);
  if(state.numbersYear===state.year&&p.numberLock!==state.year)p.numberLock=null;
}
function normalizeShirts(team){
  const list=squad(team).filter(q=>!q.retired).sort((a,b)=>(b.numberLock===state.year)-(a.numberLock===state.year)||(a.role==='GR')-(b.role==='GR')||b.rating-a.rating);
  const used=new Set();
  for(const q of list){if(shirtOk(q,q.shirt)&&!used.has(q.shirt))used.add(q.shirt);else q.shirt=null;}
  for(const q of list)if(q.shirt==null){q.shirt=freeShirt(q,team);used.add(q.shirt);}
}
completeTransfer=(prev=>function(p,buyer,fee,years){prev(p,buyer,fee,years);try{assignShirt(p);}catch{}})(completeTransfer);
internalSquadMove=(prev=>function(id,dest){prev(id,dest);try{assignShirt(state.players[id]);}catch{}})(internalSquadMove);
function numbersDeadline(){const f=firstOfficialDay();return f==null?null:f-DAY;}
function numbersOpen(){const d=numbersDeadline();return state.numbersYear!==state.year&&d!=null&&state.today<=d;}
function lockNumbers(){
  state.numbersYear=state.year;
  for(const c of clubs)normalizeShirts(c.id);
  for(const p of state.players)if(!p.retired&&p.team>=0)p.numberLock=state.year;
  const own=reserveTeams(state.team);
  pushNews({kind:'club',mine:true,team:state.team,text:'Numeração fechada para a época '+state.year+'/'+String(state.year+1).slice(-2)+'. Os outros clubes também já escolheram os números dos seus jogadores.'});
}
updateCondition=(prev=>function(){
  prev();
  if(!state?.players)return;
  const d=numbersDeadline();if(d==null)return;
  if(state.numbersNewsYear!==state.year&&state.today>=d-DAY&&state.today<=d){
    state.numbersNewsYear=state.year;
    pushNews({kind:'club',mine:true,team:state.team,text:'Amanhã ('+shortDate(d)+') é o último dia para escolher a numeração da época. Plantel › Numeração e capitães.'});
  }
  if(state.numbersYear!==state.year&&state.today>d)lockNumbers();
})(updateCondition);
portalTasks=(prev=>function(){
  const rows=prev();
  const d=numbersDeadline();
  if(numbersOpen()&&state.numbersConfirmed!==state.year)rows.unshift({text:'Escolher a numeração da época',due:'Prazo: '+shortDate(d)+' (véspera do primeiro jogo oficial)',urgent:state.today>=d-DAY,target:'numbers'});
  return rows;
})(portalTasks);
document.addEventListener('click',e=>{const t=e.target.closest?.('[data-act="open-pending"][data-view="numbers"]');if(!t||!state)return;e.preventDefault();e.stopImmediatePropagation();tab='Plantel';squadSub='numeros';render();window.scrollTo(0,0);},true);

// --- Plantel › Numeração e capitães ---
let squadSub=null;
squadTableBlock=(prev=>function(){
  return prev().replace('</header>','</header><div class="sq-sub"><button data-squad-sub="numeros">Numeração e capitães</button></div>');
})(squadTableBlock);
function numbersPage(){
  const team=reserveTeams(state.team).includes(squadTeamView)?squadTeamView:state.team;
  const list=squad(team).filter(p=>!p.retired).sort((a,b)=>(a.shirt??100)-(b.shirt??100));
  const used=teamShirts(team);
  const open=numbersOpen(),d=numbersDeadline();
  const rows=list.map(p=>{
    const editable=open||p.numberLock!==state.year;
    const opts=['<option value="">—</option>'].concat([...Array(99)].map((_,i)=>{const n=i+1,h=used.get(n),dis=n===1&&p.role!=='GR';
      return '<option value="'+n+'"'+(p.shirt===n?' selected':'')+(dis?' disabled':'')+'>'+n+(h?'. '+esc(h.name):n===1?' (só guarda-redes)':'')+'</option>';})).join('');
    return '<tr><td><select class="shirt-sel" data-shirt="'+p.id+'"'+(editable?'':' disabled')+'>'+opts+'</select></td><td>'+roles[p.role]+'</td><td>'+(p.shirt?'<b class="pc-num">'+p.shirt+'</b> ':'')+playerLink(p)+'</td><td>'+(p.age??'—')+'</td><td>'+(editable?'<span class="g">Pode escolher</span>':'<span class="muted">Fechado</span>')+'</td></tr>';
  }).join('');
  return '<section class="fx-month"><header><span>Numeração · '+esc(club(team))+'</span><small>'+(open?'Escolhe até '+shortDate(d)+' (véspera do primeiro jogo oficial). O n.º 1 é sempre de um guarda-redes.':
      'Numeração da época fechada. Só os jogadores que chegaram depois podem escolher um número livre.')+'</small></header>'+
    '<div class="scroll"><table class="fx-table num-table"><thead><tr><th>N.º</th><th>Posição</th><th>Jogador</th><th>Idade</th><th>Estado</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    (open?'<div class="num-actions"><button data-num="auto">Atribuir automaticamente</button><button class="primary" data-num="confirm">Confirmar numeração</button></div>':'')+'</section>';
}
function captainsPage(){
  let panel='';try{panel=teamRolesPanel();}catch{}
  return '<section class="fx-month cap-sec"><header><span>Capitães e especialistas</span><small>Escolhe o capitão, o vice-capitão e os especialistas, como na Tática</small></header><div class="cap-body">'+panel+'</div></section>';
}
squadPage=(prev=>function(){
  if(!squadSub)return prev();
  const sw='<div class="fx-switch vs-switch"><button data-squad-sub="close">← Plantel</button>'+[['numeros','Numeração'],['capitaes','Capitães']].map(([k,v])=>'<button data-squad-sub="'+k+'"'+(squadSub===k?' class="on" aria-pressed="true"':'')+'>'+v+'</button>').join('')+'</div>';
  const tint=crestTint(state.team).club;
  const hero='<section class="fx-hero" style="--h:'+tint+'"><div class="fx-hero-id">'+crestBadge(state.team,64)+'<div><span class="fx-kicker">Plantel · Numeração e capitães</span><h2>'+esc(club(state.team))+'</h2>'+sw+'</div></div></section>';
  return '<div class="fx-page">'+hero+(squadSub==='capitaes'?captainsPage():numbersPage())+'</div>';
})(squadPage);
document.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-squad-sub],[data-num]');
  if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.squadSub){squadSub=t.dataset.squadSub==='close'?null:t.dataset.squadSub;render();window.scrollTo(0,0);return;}
  const team=reserveTeams(state.team).includes(squadTeamView)?squadTeamView:state.team;
  if(t.dataset.num==='auto'){for(const p of squad(team))if(!p.retired)p.shirt=null;normalizeShirts(team);commit('Números atribuídos automaticamente.');return;}
  if(t.dataset.num==='confirm'){state.numbersConfirmed=state.year;commit('Numeração confirmada. Ainda podes mudar até '+shortDate(numbersDeadline())+'.');}
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.dataset?.shirt)return;
  e.stopImmediatePropagation();
  const p=state.players[Number(el.dataset.shirt)],n=Number(el.value);
  if(!p||!el.value)return;
  if(!shirtOk(p,n))return message('O número 1 é sempre de um guarda-redes.');
  const holder=teamShirts(p.team,p).get(n);
  if(holder){if(holder.numberLock===state.year&&!numbersOpen())return message('Esse número já está atribuído a '+holder.name+'.');holder.shirt=p.shirt&&shirtOk(holder,p.shirt)?p.shirt:null;}
  p.shirt=n;if(holder&&holder.shirt==null)holder.shirt=freeShirt(holder);
  commit(holder?p.name+' fica com o n.º '+n+' e '+holder.name+' com o n.º '+holder.shirt+'.':p.name+' passa a usar o n.º '+n+'.');
},true);

// --- Adeptos: expectativa para o próximo jogo ---
function fanExpectation(){
  const next=teamCalendar().filter(g=>!isPlayed(g)).sort((a,b)=>fixtureDay(a)-fixtureDay(b))[0];
  if(!next)return '';
  const home=next.home===state.team,opp=home?next.away:next.home;
  let form=0;try{const pl=teamCalendar().filter(g=>isPlayed(g)&&!g.friendly).slice(-5);form=pl.reduce((s,g)=>{const gf=g.home===state.team?g.a:g.b,ga=g.home===state.team?g.b:g.a;return s+(gf>ga?.15:gf<ga?-.15:0);},0);}catch{}
  const diff=clubStarValue(state.team)-clubStarValue(opp)+(home?.4:-.3)+form;
  const [label,cls,txt]=diff>=1.5?['Vitória obrigatória','g','Os adeptos não aceitam outro resultado que não a vitória.']:diff>=.5?['Favoritos','g','Os adeptos esperam uma vitória, mas pedem atenção.']:
    diff>-.5?['Jogo equilibrado','y','Os adeptos esperam um jogo dividido e muito disputado.']:diff>-1.5?['Jogo difícil','r','Os adeptos sabem que um empate já seria um bom resultado.']:['Missão quase impossível','r','Os adeptos pedem garra frente a um adversário bem mais forte.'];
  let att='';if(home){try{const e=gameEconomics(next);att='<div class="fx-tile"><b>'+e.attendance.toLocaleString('pt-PT')+'</b><small>Espectadores previstos</small></div>';}catch{}}
  const left=Math.max(0,Math.round((fixtureDay(next)-state.today)/DAY));
  return '<section class="fx-month fan-exp"><header><span>Expectativa para o próximo jogo</span><small>'+esc(next.label)+' · '+shortDate(fixtureDay(next))+' · '+(left===0?'hoje':left===1?'amanhã':'daqui a '+left+' dias')+'</small></header>'+
    '<div class="fe-body"><div class="fe-vs">'+crestBadge(next.home,56)+'<div><b>'+esc(club(next.home))+'</b><span>'+starRow(clubStarValue(next.home))+'</span></div><em>×</em><div><b>'+esc(club(next.away))+'</b><span>'+starRow(clubStarValue(next.away))+'</span></div>'+crestBadge(next.away,56)+'</div>'+
    '<div class="fe-mood"><span class="fe-label '+cls+'">'+label+'</span><p>'+txt+'</p></div><div class="fx-tiles">'+att+'<div class="fx-tile"><b>'+(home?'Casa':next.neutral?'Neutro':'Fora')+'</b><small>Local</small></div></div></div></section>';
}
clubVisionPage=(prev=>function(){
  const html=prev();
  if(visionView!=='adeptos')return html;
  const i=html.indexOf('</section>');
  return html.slice(0,i+10)+fanExpectation()+html.slice(i+10);
})(clubVisionPage);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")

CSS = r"""
/* ===== V3.69 ===== */
.cn-wide{position:fixed!important;top:84px!important;left:50%!important;transform:translateX(-50%);max-width:94vw}
.sq-sub{display:flex;justify-content:flex-end;margin:8px 14px -4px}
.sq-sub button{font-size:.78rem;padding:5px 12px;border-radius:999px}
.num-table td,.num-table th{padding:6px 12px}
.shirt-sel{min-width:200px}
.num-table .g{color:#7be0a0}
.num-actions{display:flex;justify-content:flex-end;gap:10px;padding:10px 14px 14px}
.cap-body{padding:6px 14px 14px}
.cap-body .panel{background:transparent;border:0;box-shadow:none;padding:0;margin:0}
.cap-body .panel>h2{display:none}
.fan-exp{margin:12px 0}
.fe-body{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) auto;gap:16px;align-items:center;padding:14px}
.fe-vs{display:flex;align-items:center;gap:12px}
.fe-vs>div{display:flex;flex-direction:column;gap:2px}
.fe-vs em{font-style:normal;color:#ffd56e;font-weight:900;font-size:1.3rem}
.fe-label{display:inline-block;padding:4px 12px;border-radius:999px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;font-size:.8rem}
.fe-label.g{background:#3ccf7a26;color:#7be0a0}.fe-label.y{background:#c9b23d26;color:#ffd56e}.fe-label.r{background:#ff6b6b22;color:#ff8f8f}
.fe-mood p{margin:6px 0 0;color:var(--muted)}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
OUT.write_text(html, encoding="utf-8")
print("ok", len(html))
