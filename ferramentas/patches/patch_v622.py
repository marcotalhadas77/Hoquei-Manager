"""V6.22 · Jogos da tua seleção ao vivo (fim da prévia aprovada `versoes/previa_selecionadores.html`).
- No dia de um jogo da tua seleção o botão passa a «JOGO» e o jogo é jogado ao vivo, no mesmo ecrã dos clubes:
  durante o encontro a tua seleção e o adversário jogam como dois clubes provisórios (nome do país, bandeira como
  emblema, camisola da seleção), com os convocados da prova; jogadores inventados dos convocados entram como cópias
  provisórias. No fim tudo volta ao lugar (clubes, números, estatísticas dos clubes, castigos), fica o cansaço e as
  lesões, e o resultado, os marcadores, as internacionalizações, a reputação e a confiança da federação entram na prova.
- Enquanto decorre o jogo da seleção não se grava (a carreira fica gravada antes do jogo e outra vez no fim).
- Se o teu clube joga no mesmo dia, o adjunto orienta o clube (jogo simulado) e chega uma notícia com o resultado.
- Se o dia passar sem jogares (por exemplo com a simulação automática), o jogo é simulado no dia seguinte."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


JS = r"""
// ===== V6.22 · Jogos da tua seleção ao vivo =====
const NT22={on:false,x:null,clash:null,last:null};
const NT22_SYS={'2-2':'square','1-2-1':'diamond','3-1':'perimeter','4-0':'rotation'};
const NT22_KEEP=['lineup','bench','tactic','mentality','instructions','tqSlots','clubSeasonGoals','playerMood','fam','famAI','staff','teamRoles','roles'];
function nt22DayN(t){return Math.floor(t/calendarDay);}
function nt22Fix(){
  if(!state?.nt92?.e||state.match||state.matchSummary||NT22.on)return null;
  const c=nt21C();if(!c)return null;
  const d=nt22DayN(state.today);
  for(const E of Object.values(state.nt92.e)){
    if(E.ch)continue;
    const f=E.fx.find(f=>f.A==null&&nt22DayN(f.d)===d&&(f.h===c||f.a===c)&&E.ro?.[f.h]&&E.ro?.[f.a]);
    if(f)return {E,f,c};
  }
  return null;
}
function nt22Stage(E,f){
  if(f.ph==='g')return (E.G.length>1?'Grupo '+'AB'[f.gi]+' · ':'')+'Jornada '+(f.r+1);
  return NT21_PH[f.ph]??'';
}
function nt22Flag(c){
  const def=FLAG_DEF[c];if(!def)return null;
  return 'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18"><rect width="18" height="18" rx="3" fill="#1b2433"/><g transform="translate(0,3)">'+def+'</g></svg>');
}
function nt22Tint(c){
  const h=NT607_COL?.[c]?.[0];if(!h)return null;
  const n=parseInt(h.slice(1),16);try{return tintFromRgb([n>>16&255,n>>8&255,n&255]);}catch{return null;}
}
function nt22Venue(E){
  if(NT22.vk===E.k+E.y)return NT22.v;
  const s=String(E.venue??E.host??''),[name,city]=s.includes(', ')?[s.slice(0,s.lastIndexOf(', ')),s.slice(s.lastIndexOf(', ')+2)]:[null,s];
  let v={name,city:city||E.host||null,capacity:2500};
  try{for(const x of clubs)if(countries[x.country]===E.host){const g=gameVenue({home:x.id,away:x.id,label:''});if(g?.name&&g.name===name){v={...g};break;}}}catch{}
  NT22.vk=E.k+E.y;NT22.v=v;return v;
}
// cópia provisória de um convocado inventado (o jogador real mais parecido, com o nome e a nacionalidade do convocado)
function nt22Clone(x,c,team){
  const pool=state.players.filter(p=>!p.retired&&p.role===x.role&&p.rating>0);
  let best=pool[0],bd=1e9;for(const p of pool){const d=Math.abs(p.rating-x.rating);if(d<bd){bd=d;best=p;}}
  const p=JSON.parse(JSON.stringify(best));
  Object.assign(p,{id:state.players.length,name:x.name,team,nationality:c,injury:null,fitness:92,goals:0,assists:0,saves:0,minutes:0,gamesPlayed:0,
    directAttempts:0,directGoals:0,teamStats:{},competitionBans:{},retired:false,nt22tmp:1});
  delete p.db;delete p.loan;delete p.b86;
  state.players.push(p);return p;
}
function nt22Start(x){
  const {E,f,c}=x,i=E.fx.indexOf(f);
  // grava antes de começar: se o jogo for interrompido, a carreira volta ao dia do jogo
  try{savePending=true;void flushSave();}catch(e){console.error(e);}
  const X={np:state.players.length,nc:clubs.length,team:state.team,snap:{},inj:{},tmp:{},kits:{},st:{},news:state.newsSeq??0,ids:[]};
  for(const k of NT22_KEEP)X.st[k]=state[k]===undefined?undefined:JSON.stringify(state[k]);
  const sides=[f.h,f.a].map(n=>{
    const id=clubs.length,ci=countries.indexOf(n);
    clubs.push({country:ci>=0?ci:99,name:n,roster:[],seed:0,group:clubs[X.team]?.group??0,geo:5,id,nt22:1});
    const fl=n===NT92_MHC?crestFor(NT92_MHCID):nt22Flag(n);if(fl)clubCrests[id]=fl;
    const t=nt22Tint(n);if(t)clubTints.set(id,t);
    if(NT607_IMG?.[n]&&!(n in X.kits)){X.kits[n]=clubKits[n];clubKits[n]=NT607_IMG[n];}
    X.ids.push(id);return id;
  });
  const used={};
  [f.h,f.a].forEach((n,s)=>{
    const team=sides[s],ro=E.ro[n]??[];used[team]=new Set();
    let gk=0,fp=2;
    for(const x of ro){
      let p=Number.isInteger(x.id)?state.players[x.id]:null;
      if(p&&p.team===team)continue;
      if(p&&!X.snap[p.id]){X.snap[p.id]=JSON.stringify(p);X.inj[p.id]=JSON.stringify(p.injury??null);}
      if(!p){p=nt22Clone(x,n,team);X.tmp[p.id]={n,x};}
      p.team=team;
      p.shirt=p.role==='GR'?[1,12,13][gk++]??(20+gk):fp++;
      p.fitness=p.nt22tmp?92:Math.max(p.fitness??70,Math.min(92,(p.fitness??70)+30));
    }
  });
  state.team=sides[0]===undefined?X.team:(f.h===c?sides[0]:sides[1]);
  state.lineup=[];state.bench=[];
  const S=nt21S();
  state.tactic={...(state.tactic??{}),organizedAttack:NT22_SYS[S.sys]??'square'};
  state.mentality=S.ment??'eq';
  (state.instructions??={})[state.team]={};
  state.tqSlots=undefined;
  NT22.on=true;NT22.x=X;
  const fixture={home:sides[0],away:sides[1],label:NT92_C[E.k].n,stage:nt22Stage(E,f),round:state.round,knockout:f.ph!=='g',neutral:true,day:f.d,
    nt22:{k:E.k,y:E.y,i,c,dp:!!f.dp}};
  try{
    state.match=createLiveMatch(fixture);
  }catch(e){
    console.error(e);nt22Restore();
    return commit('Não foi possível começar o jogo da seleção; vai ser simulado.');
  }
  playerPageId=null;window.scrollTo?.(0,0);
  commit();
}
function nt22Restore(){
  const X=NT22.x;if(!X){NT22.on=false;return;}
  for(const [id,js] of Object.entries(X.snap)){
    const p=state.players[id];if(!p)continue;
    const fit=p.fitness,inj=JSON.stringify(p.injury??null),o=JSON.parse(js);
    for(const k of Object.keys(p))if(!(k in o))delete p[k];
    Object.assign(p,o);
    p.fitness=Math.max(12,Math.min(100,fit??o.fitness??70));
    if(inj!==X.inj[id])p.injury=JSON.parse(inj);
  }
  state.players.length=X.np;
  for(const id of X.ids){delete clubCrests[id];clubTints.delete(id);}
  for(const [n,v] of Object.entries(X.kits)){if(v===undefined)delete clubKits[n];else clubKits[n]=v;}
  clubs.length=X.nc;
  for(const [k,v] of Object.entries(X.st)){if(v===undefined)delete state[k];else state[k]=JSON.parse(v);}
  state.team=X.team;
  if(Array.isArray(state.clubReputations)&&state.clubReputations.length>X.nc)state.clubReputations.length=X.nc;
  for(const n of state.dailyNews??[])if(n.id>X.news){if(n.team>=X.nc)n.team=X.team;if(n.pid>=X.np)delete n.pid;}
  NT22.on=false;NT22.x=null;
}
function nt22Finish(live){
  const X=NT22.x,{k,y,i,c}=live.nt22,E=state.nt92?.e?.[k+y],f=E?.fx?.[i];
  if(!E||!f){nt22Restore();state.match=null;return commit();}
  const et=live.et,A=live.a+(et?.a??0),B=live.b+(et?.b??0);
  const nation=id=>id===live.home?f.h:f.a;
  // quem é quem: id do jogo → convocado da prova
  const who=(id,name,n)=>{
    if(Number.isInteger(id)&&id>=X.np){const t=X.tmp[id];return t?{n:t.n,x:t.x}:null;}
    const ro=E.ro[n]??[];
    const x=ro.find(r=>Number.isInteger(id)&&r.id===id)??ro.find(r=>r.name===name);
    return x?{n,x}:null;
  };
  const sc=[],cnt={[f.h]:0,[f.a]:0},want={[f.h]:A,[f.a]:B},seen=new Set();
  const add=(n,w,name)=>{if(cnt[n]>=want[n])return;cnt[n]++;sc.push([n,w?.x?.id??null,w?.x?.name??name]);};
  for(const e of live.events??[])if(e.type==='goal'){const n=nation(e.team);add(n,who(e.scorerId,e.name,n),e.name);}
  for(const e of et?.log??[])if(e.scored){const key=e.minute+'|'+e.team+'|'+e.name;if(seen.has(key))continue;seen.add(key);const n=nation(e.team);add(n,who(null,e.name,n),e.name);}
  // golos sem marcador registado: escolhe pelos convocados de campo (como nos jogos simulados)
  for(const n of [f.h,f.a]){
    const on=(E.ro[n]??[]).filter(x=>x.role!=='GR');if(!on.length)continue;
    const w=on.map(x=>Math.max(1,x.rating-30)*(x.role==='Avancado'?1.7:1)),tot=w.reduce((s,v)=>s+v,0);
    while(cnt[n]<want[n]){let r=Math.random()*tot,j=0;while(j<w.length-1&&(r-=w[j])>=0)j++;add(n,{x:on[j]},on[j].name);}
  }
  const apps=[...new Set(live.appearances??[])].filter(id=>Number.isInteger(id)&&id<X.np);
  const won=live.so?.done?live.so.winner:null;
  nt22Restore();
  state.match=null;
  f.A=A;f.B=B;f.sc=sc;f.live22=1;
  if(f.ph!=='g'){
    if(A===B){f.pen=1;f.w=won!=null?nation(won):(Math.random()<.5?f.h:f.a);if(et)f.et=1;}
    else{f.w=A>B?f.h:f.a;if(et)f.et=1;}
  }
  // internacionalizações e golos (o Montreux HC é um clube: não conta)
  const fam=owningClub(state.team);
  for(const id of apps){
    const p=state.players[id];if(!p)continue;
    const n=(E.ro[f.h]??[]).some(r=>r.id===id)?f.h:(E.ro[f.a]??[]).some(r=>r.id===id)?f.a:null;
    if(!n||n===NT92_MHC)continue;
    const opp=n===f.h?f.a:f.h,r=p.nt91??={c:0,g:0};r.c++;
    if(r.c===1){r.d=[E.y,opp,p.age??30];
      if((p.age??30)<=23&&clubs[p.team]&&owningClub(p.team)===fam)pushNews({kind:'nt91',mine:true,team:state.team,pid:p.id,text:p.name+' estreou-se pela seleção '+nt91De(n)+', frente a '+(opp===NT92_MHC?'o Montreux HC':opp)+' ('+nt92Lab(E)+'), com '+p.age+' anos.'});}
  }
  for(const [n,id] of sc){if(n===NT92_MHC||!Number.isInteger(id))continue;const p=state.players[id];if(p)(p.nt91??={c:0,g:0}).g++;}
  try{for(const n of [f.h,f.a]){const co=nt20Coach(n);if(!co)continue;const r=nt20Res(f,n);co.rep=rp68Clamp((co.rep??0)+rp68Gain(co.rep,RP68[r]));}}catch(e){console.error(e);}
  try{nt21After(E,f,c);}catch(e){console.error(e);}
  try{nt92Run(state.today);}catch(e){console.error(e);}
  NT22.last={k,y,i,day:state.today};
  NT21V.on=true;NT21V.sub='games';tab='Gabinete';playerPageId=null;
  const me=f.h===c?A:B,op=f.h===c?B:A;
  commit('Fim do jogo: '+f.h+' '+nt92Sc(f)+' '+f.a+'.'+(me>op||f.w===c?' Vitória da seleção!':me<op?'':' Empate.'));
}
finishLive=(prev=>function(){const live=state.match;if(!live?.nt22)return prev();return nt22Finish(live);})(finishLive);
tieRules=(prev=>function(live){if(!live?.nt22)return prev(live);return {first:null,agg:[live.a,live.b],extra:!!live.knockout&&!live.nt22.dp,pens:!!live.knockout};})(tieRules);
prepareMatchEnergy=(prev=>function(fixture){if(fixture?.nt22)return;return prev(fixture);})(prepareMatchEnergy);
ld52Cup=(prev=>function(game,year,t){if(game?.nt22)return game.day;return prev(game,year,t);})(ld52Cup);
gameVenue=(prev=>function(game){
  if(game?.nt22){const E=state.nt92?.e?.[game.nt22.k+game.nt22.y];if(E)return nt22Venue(E);}
  return prev(game);
})(gameVenue);
clubCoach=(prev=>function(team){
  if(NT22.on&&NT22.x){const i=NT22.x.ids.indexOf(team);if(i>=0){const n=clubs[team]?.name;const co=n===nt21C()?userCoach():nt20Coach(n);if(co)return co;}}
  return prev(team);
})(clubCoach);
// durante o jogo da seleção os convocados estão «na seleção» mas podem jogar este jogo
nt92AwayOn=(prev=>function(p,day){return NT22.on?null:prev(p,day);})(nt92AwayOn);
// o jogo do dia fica para ti (ao vivo); se o dia passar, é simulado
nt92Play=(prev=>function(E,f){
  const c=nt21C();
  if(c&&f.A==null&&(f.h===c||f.a===c)&&state&&nt22DayN(f.d)>=nt22DayN(state.today)&&!state.match)return;
  return prev(E,f);
})(nt92Play);
// gravações paradas durante o jogo da seleção
storeCareer=(prev=>async function(kind){if(NT22.on)return;return prev(kind);})(storeCareer);
saveLocal=(prev=>function(){if(NT22.on)return true;return prev();})(saveLocal);
setCareer=(prev=>function(...a){if(NT22.on){try{nt22Restore();}catch{}NT22.on=false;NT22.x=null;}return prev(...a);})(setCareer);
window.addEventListener('click',e=>{
  if(!NT22.on)return;
  const t=e.target.closest?.('#saveGame,#hmSaveAs,[data-hmf]');if(!t)return;
  e.preventDefault();e.stopImmediatePropagation();
  message('Durante o jogo da seleção não se grava. A carreira foi gravada antes do jogo e volta a ser gravada no fim.');
},true);
// botão JOGO
dayButtonLabel=(prev=>function(){return nt22Fix()?'JOGO':prev();})(dayButtonLabel);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('#advanceDay');if(!b||!state||careerMenuOpen)return;
  if(!/JOGO/i.test(b.textContent??''))return;
  const x=nt22Fix();if(!x)return;
  e.preventDefault();e.stopImmediatePropagation();
  nt22Start(x);
},true);
// dia com jogo do clube e da seleção: o adjunto orienta o clube
managedFixtures=(prev=>function(){
  const r=prev();
  if(!r.length||NT22.on||!nt21C())return r;
  const x=nt22Fix();if(!x)return r;
  NT22.clash={day:state.today,team:state.team,lab:nt92Lab(x.E),games:r.map(g=>({home:g.home,away:g.away,label:g.label}))};
  return [];
})(managedFixtures);
function nt22ClashNews(){
  const K=NT22.clash;if(!K||K.day!==state.today||K.done)return false;
  const cal=teamCalendar();let n=0;
  for(const g of K.games){
    const r=cal.find(x=>x.home===g.home&&x.away===g.away&&x.label===g.label&&x.a!=null);if(!r)continue;
    const a0=staffOf(K.team)?.adj,adj=a0?{name:a0.name??[a0.first,a0.last].filter(Boolean).join(' ')}:null,opp=g.home===K.team?g.away:g.home;
    const me=g.home===K.team?r.a:r.b,op=g.home===K.team?r.b:r.a;
    pushNews({kind:'nt22',mine:true,team:K.team,text:'Com o selecionador no '+K.lab+', '+(adj?.name?'o adjunto '+adj.name:'o adjunto')+' orientou o '+club(K.team)+' frente ao '+club(opp)+' ('+g.label+'): '+club(r.home)+' '+r.a+'–'+r.b+' '+club(r.away)+(me>op?'. Vitória.':me<op?'. Derrota.':'. Empate.')});
    n++;
  }
  K.done=true;return n>0;
}
dayAction=(prev=>function(){
  if(!NT22.on){const x=nt22Fix();if(x)return nt22Start(x);}
  const r=prev();
  try{if(nt22ClashNews())commit();}catch(e){console.error(e);}
  return r;
})(dayAction);
// página da seleção: aviso do jogo de hoje e último resultado ao vivo
nt21Page=(prev=>function(){
  let h=prev();
  try{
    const c=nt21C();if(!c)return h;
    let box='';
    const x=nt22Fix();
    if(x)box+='<section class="fx-month nt22-today"><header><span>Hoje há jogo</span><small>'+esc(nt92Lab(x.E))+' · '+esc(nt22Stage(x.E,x.f))+'</small></header><p><b>'+esc(x.f.h)+' × '+esc(x.f.a)+'</b> · '+esc(x.E.venue??'')+'</p><p class="tr-how">Carrega em <b>JOGO</b> para orientares a seleção ao vivo. A convocatória e a tática da seleção são as desta página; durante o jogo usa o botão Tática para substituições.</p></section>';
    const L=NT22.last,E=L?state.nt92?.e?.[L.k+L.y]:null,f=E?.fx?.[L.i];
    if(f&&f.A!=null&&L.day===state.today){
      const g=(f.sc??[]).filter(s=>s[0]===c).map(s=>s[2]),o=(f.sc??[]).filter(s=>s[0]!==c).map(s=>s[2]);
      const cnt=l=>{const m=new Map();for(const n of l)m.set(n,(m.get(n)??0)+1);return [...m].map(([n,v])=>esc(n)+(v>1?' ('+v+')':'')).join(', ');};
      box+='<section class="fx-month nt22-res"><header><span>Resultado de hoje</span><small>'+esc(nt92Lab(E))+' · '+esc(nt22Stage(E,f))+'</small></header><p class="nt22-sc"><b>'+esc(f.h)+'</b> '+nt92Sc(f)+' <b>'+esc(f.a)+'</b></p>'+
        (g.length?'<p>Golos '+esc(nt91De(c))+': '+cnt(g)+'</p>':'')+(o.length?'<p class="muted">Golos do adversário: '+cnt(o)+'</p>':'')+'</section>';
    }
    if(box)h=h.replace(/(<div class="pp-nav">)/,box+'$1');
  }catch(e){console.error(e);}
  return h;
})(nt21Page);
"""

CSS = r"""
#app .nt22-today{border-left:3px solid #ffd56e}
#app .nt22-sc{font-size:1.3rem;margin:4px 0}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.22 aplicado: jogos da seleção ao vivo")
