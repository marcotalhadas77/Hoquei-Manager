"""V6.24 · Particulares das seleções (prévia aprovada `versoes/previa_particulares_selecoes.html`, «1A, 2A, 3A»).
- Estágio antes de cada grande prova (Mundial, Intercontinental, Europeu, Africano, Pan-Americano; Montreux não):
  2 particulares nas 3 semanas antes do 1.º jogo (3 antes do Mundial), só em dias sem jogos oficiais dos clubes da
  1.ª divisão do país (o Mundial de Clubes tem prioridade). O Europeu começa a 1/9: o estágio passa para o fim da
  época anterior (a partir de 10/07, depois da final do play-off do Placard).
- Adversários: seleções da mesma prova ou do mesmo continente, de nível parecido ou acima, vizinhos primeiro, nunca o
  mesmo duas vezes no estágio; 1.º em casa, 2.º fora, 3.º em casa (maior pavilhão do país da casa). As outras
  seleções também fazem estágios (simulados).
- A federação marca (mensagem uns 20 dias antes, com «Escolher convocados» e «Trocar adversário…»); podes trocar um
  adversário por estágio até 10 dias antes do jogo (Seleção › Jogos e provas). A convocatória da prova vale para o
  estágio. Jogas os da tua seleção ao vivo (JOGO, como na V6.22).
- Contam: internacionalizações e golos, entrosamento (+6), cansaço e lesões; confiança da federação pouco (vitória +1,
  derrota −1, goleada sofrida −3). Não contam: reputação, títulos, recordes de resultados, castigos.
- Convocados indisponíveis para os clubes da véspera do 1.º particular até ao fim da prova; por isso o estágio só começa depois do
  último jogo oficial dos clubes da 1.ª divisão do país antes da prova (ex.: Mundial de Clubes).
Dados em `state.nt24` {e: jogos (um por particular, com a forma das provas), st: estágios}.
Choques de calendário (época 2026/27 simulada, «aceito tudo»):
- os dias do estágio contam também os clubes dos convocados noutros países (`nt24Busy`);
- eliminatórias com várias mãos: se uma mão empurrada por um jogo europeu cair em cima de outra, a eliminatória inteira
  passa uma semana (`it59FixDay`; ex.: meias da DRIV-Pokal 2027 com o RSC Cronenberg, as duas mãos a 14/03);
- Superliga Argentina nos anos de Mundial: as jornadas das zonas entre a véspera e a final do Mundial passam para
  quartas-feiras antes (2026: 23/09 e 07/10, fora do Mundial de Clubes) (`x624Sz`)."""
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
// ===== V6.24 · Particulares das seleções (estágio antes de cada grande prova) =====
NT92_C.pf={n:'Jogo particular',s:'Jogo particular'};
const NT24={busy:false,fin:false,cur:null,last:null,aw:{key:'',m:new Map()},vc:new Map(),bz:new Map(),cb:new Map()};
const NT24_NB=[['Portugal','Espanha'],['Espanha','França'],['Espanha','Andorra'],['França','Andorra'],['França','Itália'],['Itália','Suíça'],['Suíça','Alemanha'],['França','Suíça'],['Alemanha','Áustria'],['Itália','Áustria'],['Suíça','Áustria'],
  ['Inglaterra','França'],['Argentina','Chile'],['Argentina','Brasil'],['Colômbia','Brasil'],['Estados Unidos','México'],['Colômbia','México'],['Angola','Moçambique'],['Moçambique','África do Sul'],['Egito','África do Sul'],['Austrália','Japão'],['Portugal','Angola']];
function nt24S(s=state){const N=s.nt24??={e:{},st:{}};N.e??={};N.st??={};return N;}
function nt24NB(a,b){return NT24_NB.some(([x,y])=>x===a&&y===b||x===b&&y===a);}
function nt24Lab(t){return (NT92_C[t.k]?.s??t.k)+' '+t.y;}
// estágios das provas da época S (provas que começam no mesmo dia partilham o estágio)
function nt24Stages(S){
  const by=new Map();
  for(const [k,y] of nt92Plan(S)){if(k==='mon')continue;const d0=nt92Start(k,y);let g=by.get(d0);if(!g)by.set(d0,g={d0,P:[]});g.P.push([k,y]);}
  return [...by.values()].map(g=>{
    const [k,y]=g.P[0],eu=k==='eu';
    const a=eu?Date.UTC(y,6,10)+ld52Shift(y-1):g.d0-21*NT92_D,b=eu?a+6*NT92_D:g.d0-3*NT92_D;
    return {sid:'pf'+k+y,k,y,P:g.P,d0:g.d0,a,b,eu};
  });
}
function nt24In(k,y,c){const E=state.nt92?.e?.[k+y];return (E?E.teams:nt92Teams(k,y).G.flat()).includes(c);}
function nt24Teams(st){
  const L=[];
  for(const [k,y] of st.P){const E=state.nt92?.e?.[k+y];for(const c of (E?E.teams:nt92Teams(k,y).G.flat()))if(c!==NT92_MHC&&nt92Ok(c)&&!L.includes(c))L.push(c);}
  return L;
}
// dias com jogos oficiais dos clubes da 1.ª divisão do país (campeonato, taças, Europa, Mundial de Clubes)
function nt24Busy(c){
  const key=c+'|'+state.year+'|'+state.today;let s=NT24.bz.get(key);if(s&&NT24.bz.st===state)return s;
  if(NT24.bz.st!==state||NT24.bz.size>400){NT24.bz.clear();NT24.bz.st=state;}
  s=new Set();const ci=countries.indexOf(c),seen=new Set();
  const club=id=>{
    if(seen.has(id)||!clubs[id])return;seen.add(id);
    try{for(const t of ld52Busy(id,state.year))s.add(t);}catch{}
    NT92OFF=true;try{for(const t of ld53TeamDays(id))s.add(t);}catch{}finally{NT92OFF=false;}
  };
  // clubes da 1.ª divisão do país
  if(ci>=0)state.groups.forEach((g,gi)=>{
    let d=0;try{d=division(gi);}catch{}
    if(d!==1||!g?.length||clubs[g[0]]?.country!==ci)return;
    for(const id of g)club(id);
  });
  // clubes dos convocados, seja em que país for (ex.: italianos no Sporting e no FC Barcelona no Mundial de Clubes)
  try{
    const T=Object.values(state.nt92?.e??{}).find(E=>E.ro?.[c]&&E.fx.some(f=>f.A==null));
    const ro=T?T.ro[c]:nt92Roster(c,state.today);
    for(const x of ro??[])if(Number.isInteger(x.id)){const p=state.players[x.id];if(p&&!p.retired)club(p.team);}
  }catch(e){console.error(e);}
  NT24.bz.set(key,s);return s;
}
function nt24Ven(c){
  if(NT24.vc.has(c))return NT24.vc.get(c);
  let best=null,top=null,tr=-1;
  for(const x of clubs)if(countries[x.country]===c&&!x.nt22){try{const v=gameVenue({home:x.id,away:x.id,label:''});if(v?.name&&(!best||(v.capacity??0)>(best.capacity??0)))best=v;
    const r=clubReputation(state,x.id);if(v?.city&&r>tr){tr=r;top=v;}}catch{}}
  if(!best&&top)best={name:null,city:top.city,capacity:2000};
  const r=best?.name?{name:best.name,city:best.city??c,capacity:best.capacity??2000}:best?.city?best:NT92_VEN[c]?{name:NT92_VEN[c].split(', ')[0],city:NT92_VEN[c].split(', ')[1]??c,capacity:2000}:{name:null,city:c,capacity:2000};
  NT24.vc.set(c,r);return r;
}
function nt24VenStr(v){return v.name&&v.city?v.name+', '+v.city:v.city??v.name??'';}
// adversários: mesma prova ou mesmo continente, nível parecido ou acima, vizinhos primeiro
function nt24Pair(P,need){
  const pool=[...P];
  for(const c of nt91All())if(!pool.includes(c)&&c!==NT92_MHC&&nt92Ok(c)&&P.some(x=>NT91_CONT[x]===NT91_CONT[c]))pool.push(c);
  const cap=c=>need.get(c)??2,cnt=new Map(pool.map(c=>[c,0])),pairs=[];
  const has=(a,b)=>pairs.some(p=>p[0]===a&&p[1]===b||p[0]===b&&p[1]===a);
  const score=(a,b)=>{const d=nt92Str(b)-nt92Str(a);let v=d<0?-d*1.6:d*.6;if(nt24NB(a,b))v-=d>=-15?40:8;
    if(NT91_CONT[a]!==NT91_CONT[b])v+=P.includes(b)?18:999;if(!P.includes(b))v+=8;return v;};
  const order=[...P].sort((a,b)=>nt92Str(b)-nt92Str(a));
  for(let r=0;r<3;r++)for(const a of order){
    if(cnt.get(a)>r||cnt.get(a)>=cap(a))continue;
    let best=null,bv=1e9;
    for(const b of pool){if(b===a||has(a,b)||cnt.get(b)>=cap(b))continue;const v=score(a,b);if(v<bv){bv=v;best=b;}}
    if(best&&bv<900){pairs.push([a,best]);cnt.set(a,cnt.get(a)+1);cnt.set(best,cnt.get(best)+1);}
  }
  return pairs;
}
// dias: só dias livres dos dois países, 3 dias entre jogos da mesma seleção (2 se não houver)
function nt24Days(st,pairs){
  const days=new Map(),t0=Math.max(st.a,state.today+2*NT92_D),L=[];
  for(let t=t0;t<=st.b;t+=NT92_D)L.push(t);
  if(!st.eu)L.reverse();
  // o estágio só começa depois do último jogo oficial dos clubes do país antes da prova (os convocados ficam indisponíveis o tempo todo)
  const end=st.eu?st.b:st.d0-NT92_D,first=new Map();
  const from=c=>{if(first.has(c))return first.get(c);let m=-Infinity;for(const x of nt24Busy(c))if(x>=st.a-NT92_D&&x<=end&&x>m)m=x;const v=m+2*NT92_D;first.set(c,v);return v;};
  const ok=(c,t,gap)=>t>=from(c)&&!(days.get(c)??[]).some(x=>Math.abs(x-t)<gap*NT92_D)&&!nt24Busy(c).has(t);
  const out=[];
  for(const gap of [3,2])for(const p of pairs){
    if(out.includes(p))continue;
    for(const t of L)if(ok(p[0],t,gap)&&ok(p[1],t,gap)){p.t=t;out.push(p);for(const c of p){if(!days.has(c))days.set(c,[]);days.get(c).push(t);}break;}
  }
  return out.sort((x,y)=>x.t-y.t);
}
function nt24Create(st){
  const N=nt24S();if(N.st[st.sid])return;
  const P=nt24Teams(st),need=new Map(P.map(c=>[c,!st.eu&&st.P.some(([k,y])=>k==='wm'&&nt24In(k,y,c))?3:2]));
  const games=nt24Days(st,nt24Pair(P,need)),seq=new Map(),homes=new Map(),ids=[];
  games.forEach((p,i)=>{
    const [a,b]=p,ia=seq.get(a)??0,ib=seq.get(b)??0,wa=ia%2===0,wb=ib%2===0;
    let h=wa!==wb?(wa?a:b):(homes.get(a)??0)!==(homes.get(b)??0)?((homes.get(a)??0)<(homes.get(b)??0)?a:b):(nt92Str(a)>=nt92Str(b)?a:b);
    const w=h===a?b:a;seq.set(a,ia+1);seq.set(b,ib+1);homes.set(h,(homes.get(h)??0)+1);
    const id=st.sid+'-'+i,v=nt24Ven(h);
    N.e[id]={pf:1,k:'pf',y:st.y,id,sid:st.sid,t:{k:st.k,y:st.y},d0:p.t,teams:[h,w],G:[[h,w]],fx:[{ph:'g',gi:0,r:Math.max(ia,ib),st:0,d:p.t,h,a:w}],ro:{},venue:nt24VenStr(v),host:h,ch:null,ord:null};
    ids.push(id);
  });
  N.st[st.sid]={k:st.k,y:st.y,d0:st.d0,a:st.a,b:st.b,eu:st.eu?1:0,p:P,ids,nw:{},sw:{}};
  nt24Ro(state.today);
  const c=nt21C();
  if(c){
    const mine=ids.map(i=>N.e[i]).filter(E=>E.teams.includes(c));
    if(mine.length){
      const lab=nt24Lab(st);
      pushNews({kind:'nt91',mine:true,team:state.team,nt23:1,nt24:st.sid,subj:'Estágio de preparação para o '+lab,
        text:'A '+nt21Fed(c)+' marcou '+(mine.length===3?'três':mine.length===2?'dois':String(mine.length))+' jogos de preparação para o '+lab+': '+
          nt92List(mine.map(E=>{const f=E.fx[0];return shortDate(f.d)+' '+f.h+' × '+f.a+' ('+E.venue+')';}))+'. A convocatória da prova vale para o estágio. Podes trocar um adversário até 10 dias antes do jogo.'});
    }
  }
}
// convocatórias dos particulares: as da prova (ou a lista do selecionador), até ao dia do jogo
function nt24Ro(day){
  const N=state?.nt24;if(!N)return;
  for(const E of Object.values(N.e)){
    const f=E.fx[0];if(f.A!=null||f.d<day||f.d-day>30*NT92_D)continue;
    const T=state.nt92?.e?.[E.t.k+E.t.y];
    for(const c of E.teams){try{E.ro[c]=T?.ro?.[c]?T.ro[c].map(x=>({...x})):nt92Roster(c,f.d);}catch(e){console.error(e);}}
  }
  NT24.aw.key='';
}
function nt24Tick(day){
  if(!state||!nt92On(state))return;
  const N=nt24S();
  for(const S of [state.year,state.year+1])for(const st of nt24Stages(S))
    if(!N.st[st.sid]&&state.today>=st.a-12*NT92_D&&state.today<st.b-2*NT92_D){try{nt24Create(st);}catch(e){console.error(e);}}
  nt24Ro(state.today);
  for(const E of Object.values(N.e)){
    const f=E.fx[0];if(f.A!=null||f.d>day)continue;
    NT24.busy=true;try{nt92Play(E,f);}catch(e){console.error(e);}finally{NT24.busy=false;}
    if(f.A!=null)NT24.aw.key='';
  }
  try{nt24StageNews();}catch(e){console.error(e);}
  // guardar só as últimas 6 épocas
  const old=Date.UTC(state.year-6,8,1);
  for(const [id,E] of Object.entries(N.e))if(E.fx[0].d<old){delete N.e[id];}
  for(const [sid,st] of Object.entries(N.st))if((st.d0??0)<old)delete N.st[sid];
}
// clube: quem do teu clube vai para o estágio
function nt24StageNews(){
  const N=nt24S(),fam=owningClub(state.team);
  if(!clubs[state.team]||unemp())return;
  for(const [sid,st] of Object.entries(N.st)){
    const G=st.ids.map(i=>N.e[i]).filter(Boolean);
    for(const c of new Set(G.flatMap(E=>E.teams))){
      if(st.nw[c])continue;
      const mine=G.filter(E=>E.teams.includes(c)).sort((a,b)=>a.fx[0].d-b.fx[0].d);if(!mine.length)continue;
      const a=mine[0].fx[0].d;if(state.today<a-NT92_D)continue;
      st.nw[c]=1;if(state.today>mine.at(-1).fx[0].d)continue;
      const ids=new Set();for(const E of mine)for(const x of E.ro[c]??[])if(Number.isInteger(x.id))ids.add(x.id);
      const L=[...ids].map(i=>state.players[i]).filter(p=>p&&clubs[p.team]&&owningClub(p.team)===fam);
      if(!L.length)continue;
      const to=st.eu||!st.p.includes(c)?mine.at(-1).fx[0].d:st.d0-2*NT92_D;
      pushNews({kind:'nt91',mine:true,team:state.team,text:'Convocatória '+nt91De(c)+' para o estágio de preparação ('+nt24Lab(st)+'): '+nt92List(L.map(p=>p.name))+(L.length>1?' são chamados':' é chamado')+
        ' para '+(mine.length===1?'um particular':mine.length+' particulares')+' e '+(L.length>1?'ficam':'fica')+' indisponíve'+(L.length>1?'is':'l')+' para o clube de '+nt92Fd(a-NT92_D)+(st.eu||!st.p.includes(c)?' a '+nt92Fd(to):' até ao fim do '+nt24Lab(st))+'.'});
    }
  }
}
nt92Tick=(prev=>function(day){const r=prev(day);try{nt24Tick(day);}catch(e){console.error(e);}return r;})(nt92Tick);
// sem reputação nos particulares
nt20Coach=(prev=>function(c){if(NT24.busy)return null;return prev(c);})(nt20Coach);
nt92Lab=(prev=>function(E){if(E?.pf)return 'particular de preparação para o '+nt24Lab(E.t);return prev(E);})(nt92Lab);
nt22Stage=(prev=>function(E,f){return E?.pf?'Preparação para o '+nt24Lab(E.t):prev(E,f);})(nt22Stage);
// resultado: confiança pouco, entrosamento como um jogo oficial
nt21After=(prev=>function(E,f,c){
  if(!E?.pf)return prev(E,f,c);
  if(f.A==null)return;
  const S=nt21S(),k=nt20Res(f,c),me=f.h===c?f.A:f.B,them=f.h===c?f.B:f.A,opp=f.h===c?f.a:f.h;
  S.conf=Math.max(0,Math.min(100,S.conf+(k==='w'?1:k==='l'?(them-me>=4?-3:-1):0)));
  for(const [s] of NT21_SYS)S.fam[s]=Math.max(30,Math.min(100,(S.fam[s]??50)+(s===S.sys?6:-2)));
  const res=k==='w'?'Vitória':k==='l'?'Derrota':'Empate';
  try{const cf=nt23Cf();cf.L.push({d:f.d,t:'Particular: '+c+' '+me+'–'+them+' '+opp+'.'});if(cf.L.length>30)cf.L.splice(0,cf.L.length-30);}catch{}
  const cnt={};for(const x of f.sc??[])if(x[0]===c)cnt[x[2]]=(cnt[x[2]]??0)+1;
  const sc=Object.entries(cnt);
  pushNews({kind:'nt91',mine:true,team:state.team,nt23:1,subj:'Particular: '+c+' '+me+'–'+them+' '+opp,
    text:res+' '+nt91De(c)+' no jogo de preparação para o '+nt24Lab(E.t)+' ('+E.venue+'): '+f.h+' '+f.A+'–'+f.B+' '+f.a+'. '+(sc.length?'Marcadores: '+sc.map(([n,v])=>n+(v>1?' ('+v+')':'')).join(', ')+'. ':'')+
      'Entrosamento do '+S.sys+': '+Math.round(S.fam[S.sys]??50)+'/100. Confiança da federação: '+nt21Word(S.conf).toLowerCase()+' ('+Math.round(S.conf)+'/100).'});
})(nt21After);
// convocados: indisponíveis para os clubes desde a véspera do 1.º particular até ao fim da prova
function nt24AwayMap(){
  const N=state?.nt24;if(!N)return null;
  const key=state.today+'|'+Object.keys(N.e).length;
  if(NT24.aw.key===key&&NT24.aw.st===state)return NT24.aw.m;
  const m=new Map(),win=new Map();
  for(const E of Object.values(N.e)){
    const st=N.st[E.sid];if(!st)continue;const d=E.fx[0].d;
    for(const c of E.teams){
      const k=E.sid+'|'+c;let w=win.get(k);if(!w)win.set(k,w={a:d,b:d,E,st,c,ids:new Set()});
      w.a=Math.min(w.a,d);w.b=Math.max(w.b,d);for(const x of E.ro[c]??[])if(Number.isInteger(x.id))w.ids.add(x.id);
    }
  }
  for(const w of win.values()){
    const a=w.a-NT92_D,b=w.st.eu||!w.st.p?.includes(w.c)?w.b:Math.max(w.b,w.st.d0-2*NT92_D);
    if(state.today>b+NT92_D||state.today<a-40*NT92_D)continue;
    for(const id of w.ids){if(!m.has(id))m.set(id,[]);m.get(id).push([a,b,w.E]);}
  }
  NT24.aw={key,st:state,m};return m;
}
nt92AwayOn=(prev=>function(p,day){
  const r=prev(p,day);if(r||!p||NT22.on)return r;
  try{
    const l=nt24AwayMap()?.get(p.id);if(!l)return null;
    const x=l.find(([a,b])=>day>=a&&day<=b);if(!x)return null;
    return x;
  }catch(e){console.error(e);return null;}
})(nt92AwayOn);
// ---- jogo ao vivo (o da V6.22) ----
nt22Fix=(prev=>function(){
  const r=prev();if(r)return r;
  if(!state?.nt24?.e||state.match||state.matchSummary||NT22.on)return null;
  const c=nt21C();if(!c)return null;
  const d=nt22DayN(state.today);
  for(const E of Object.values(state.nt24.e)){
    const f=E.fx[0];
    if(f.A==null&&nt22DayN(f.d)===d&&(f.h===c||f.a===c)&&E.ro?.[f.h]?.length&&E.ro?.[f.a]?.length)return {E,f,c};
  }
  return null;
})(nt22Fix);
nt22Start=(prev=>function(x){
  if(!x?.E?.pf)return prev(x);
  NT24.cur=x.E;
  const r=prev(x);
  if(state.match?.nt22)state.match.nt22.pf=x.E.id;else NT24.cur=null;
  return r;
})(nt22Start);
gameVenue=(prev=>function(game){
  if(game?.nt22?.k==='pf'){const E=NT24.cur??state?.nt24?.e?.[game.nt22.pf];if(E){const v=nt24Ven(E.host);return {name:v.name,city:v.city,capacity:v.capacity};}}
  return prev(game);
})(gameVenue);
storeCareer=(prev=>async function(kind){if(NT24.fin)return;return prev(kind);})(storeCareer);
saveLocal=(prev=>function(){if(NT24.fin)return true;return prev();})(saveLocal);
finishLive=(prev=>function(){
  const live=state.match;
  if(live?.nt22?.k!=='pf')return prev();
  const E=NT24.cur??state.nt24?.e?.[live.nt22.pf];
  if(!E)return prev();
  const N=nt92S(),key='pf'+live.nt22.y,had=N.e[key];
  N.e[key]=E;E.ch='pf';NT24.busy=true;NT24.fin=true;
  try{return prev();}
  finally{
    if(had)N.e[key]=had;else delete N.e[key];
    E.ch=null;NT24.busy=false;NT24.fin=false;NT24.last={id:E.id,day:state.today};NT24.cur=null;NT24.aw.key='';
    try{savePending=true;void flushSave();}catch(e){console.error(e);}
    try{render();}catch(e){console.error(e);}
  }
})(finishLive);
// ---- choques de calendário (análise da época 2026/27) ----
const X624={noEu:false};
eu75Days=(prev=>function(team){if(X624.noEu)return new Set();return prev(team);})(eu75Days);
// Superliga Argentina nos anos de Mundial: as jornadas das zonas entre a véspera do Mundial e a final passam para quartas-feiras antes
function x624Sz(k,year){
  // devolve, por jornada, {j} = dia original da jornada j ou {t} = quarta-feira nova; null = nada muda
  try{
    if(!nt92On(state)||year%2)return null;
    const o=state.it59?.[k],oo=o?(o.y===year?o:{...o,y:year}):{y:year};
    const D=IT59_ML[k].D.map(x=>it59D(x,oo));
    const w0=nt92Start('wm',year)-NT92_D,w1=nt92Start('wm',year)+6*NT92_D;
    const nIn=D.filter(t=>t>=w0&&t<=w1).length;if(!nIn)return null;
    let mw=[0,-1];try{const M=MW82_D.d.map(x=>it59D(x,{y:year}));mw=[M[0],M.at(-1)];}catch{}
    const wed=[];
    for(let t=w0-NT92_D;t>D[0]&&wed.length<nIn;t-=NT92_D)
      if(new Date(t).getUTCDay()===3&&!(t>=mw[0]&&t<=mw[1])&&!D.includes(t))wed.push(t);
    if(wed.length<nIn)return null;
    return [...D.map((t,j)=>({j,t})).filter(x=>x.t<w0||x.t>w1),...wed.map(t=>({t}))].sort((a,b)=>a.t-b.t);
  }catch(e){console.error(e);return null;}
}
// eliminatórias com várias mãos: se uma mão empurrada (dia europeu) cair em cima de outra, a eliminatória inteira passa uma semana
it59FixDay=(prev=>function(f,year){
  const d=prev.apply(this,arguments);
  try{
    if(d==null||!f||!Number.isInteger(f.round))return d;
    if(year!==undefined&&year!==state?.year)return d;
    const k=IT59_K[f.label];if(!k)return d;
    if(IT59_ML[k]){
      if(!AR69_SZ.includes(k))return d;
      const M=x624Sz(k,year??state.year),m=M?.[f.round-1];if(!m)return d;
      return m.j==null?m.t:m.j===f.round-1?d:prev.call(this,{...f,round:m.j+1},year);
    }
    const st=Math.floor(f.round/10)-1,s=IT59_S[k]?.[st];if(!s||s.DS||!(s.D?.length>=2))return d;
    const g=f.round%10,n=s.D.length;if(g<1||g>n)return d;
    const leg=i=>i===g?d:prev.call(this,{...f,round:(st+1)*10+i},year);
    const L=[];for(let i=1;i<=n;i++)L.push(leg(i));
    let bad=false;for(let i=1;i<n;i++)if(L[i]!=null&&L[i-1]!=null&&L[i]<=L[i-1])bad=true;
    if(!bad)return d;
    X624.noEu=true;const B=[];
    try{for(let i=1;i<=n;i++)B.push(prev.call(this,{...f,round:(st+1)*10+i},year));}finally{X624.noEu=false;}
    const A1=eu75Days(f.home),A2=eu75Days(f.away);
    for(let w=1;w<=4;w++){const sh=w*7*DAY52;if(B.every(t=>t==null||!(A1.has(t+sh)||A2.has(t+sh))))return B[g-1]+sh;}
    return B[g-1]+7*DAY52;
  }catch(e){console.error(e);return d;}
})(it59FixDay);
// ---- páginas ----
function nt24Of(c){return Object.values(state.nt24?.e??{}).filter(E=>E.teams.includes(c)).sort((a,b)=>a.fx[0].d-b.fx[0].d);}
function nt24Alt(E,c){
  const f=E.fx[0],opp=E.teams.find(x=>x!==c),st=state.nt24.st[E.sid],taken=new Set(st.ids.map(i=>state.nt24.e[i]).filter(x=>x&&x.teams.includes(c)).flatMap(x=>x.teams));
  const near=t=>Object.values(state.nt24.e).some(x=>x!==E&&Math.abs(x.fx[0].d-f.d)<2*NT92_D&&x.teams.includes(t));
  return nt91All().filter(t=>t!==c&&t!==opp&&t!==NT92_MHC&&!taken.has(t)&&nt92Ok(t)&&!near(t)&&!nt24Busy(t).has(f.d)).sort((a,b)=>nt92Str(b)-nt92Str(a)).slice(0,14);
}
function nt24Rows(c,L,edit,card){
  return '<div class="scroll"><table class="fx-table nt24-t"><thead><tr><th>Data</th><th>Jogo</th><th>Local</th>'+(card?'':'<th>Resultado</th>')+'</tr></thead><tbody>'+L.map(E=>{
    const f=E.fx[0],st=state.nt24.st[E.sid],can=edit&&f.A==null&&f.d-state.today>=10*NT92_D&&!st?.sw?.[c];
    const nm=t=>t===c?'<b>'+esc(t)+'</b>':esc(t);
    let res=f.A!=null?'<b>'+f.A+'–'+f.B+'</b>':nt22DayN(f.d)===nt22DayN(state.today)?'<span class="nt24-today">hoje · JOGO</span>':'—';
    if(can){const opp=E.teams.find(x=>x!==c);res+=' <select class="nt24-sw" data-nt24-sw="'+esc(E.id)+'" aria-label="Trocar adversário"><option value="">Trocar '+esc(opp)+' por…</option>'+nt24Alt(E,c).map(t=>'<option value="'+esc(t)+'">'+esc(t)+'</option>').join('')+'</select>';}
    return '<tr><td>'+shortDate(f.d)+'</td><td>'+nm(f.h)+' – '+nm(f.a)+'</td><td>'+esc(card?nt24Ven(E.host).city??E.venue:E.venue)+'</td>'+(card?'':'<td>'+res+'</td>')+'</tr>';}).join('')+'</tbody></table></div>';
}
function nt24Section(c,edit){
  const all=nt24Of(c);if(!all.length)return '';
  const open=all.filter(E=>E.fx[0].A==null),sid=(open[0]??all.at(-1)).sid,st=state.nt24.st[sid];
  const L=all.filter(E=>E.sid===sid),past=all.filter(E=>E.sid!==sid&&E.fx[0].A!=null).slice(-6).reverse();
  return '<section class="fx-month nt24"><header><span>Jogos particulares · estágio para o '+esc(nt24Lab(st))+'</span><small>'+(edit&&open.some(E=>E.sid===sid)?(st.sw?.[c]?'já trocaste um adversário neste estágio':'podes trocar um adversário até 10 dias antes do jogo'):'marcados pela federação')+'</small></header>'+
    nt24Rows(c,L,edit)+(past.length?'<details class="nt24-past"><summary>Particulares anteriores</summary>'+nt24Rows(c,past,false)+'</details>':'')+
    '<p class="tr-how">Os particulares contam para as internacionalizações, os golos e o entrosamento da tática; a confiança da federação mexe pouco. Não contam para títulos, recordes de resultados nem castigos.</p></section>';
}
nt21Games=(prev=>function(c){let s='';try{s=nt24Section(c,c===nt21C());}catch(e){console.error(e);}return s+prev(c);})(nt21Games);
nt91Page=(prev=>function(c){
  let h=prev(c);
  try{if(NT91.sub==='jogos'){const s=nt24Section(c,false);if(s)h=h.replace(/<\/div>$/,s+'</div>');}}catch(e){console.error(e);}
  return h;
})(nt91Page);
// resultado de hoje (particular jogado ao vivo)
nt21Page=(prev=>function(){
  let h=prev();
  try{
    const c=nt21C(),L=NT24.last,E=L?state.nt24?.e?.[L.id]:null,f=E?.fx?.[0];
    if(c&&f&&f.A!=null&&L.day===state.today&&!h.includes('nt22-res')){
      const cnt=l=>{const m=new Map();for(const n of l)m.set(n,(m.get(n)??0)+1);return [...m].map(([n,v])=>esc(n)+(v>1?' ('+v+')':'')).join(', ');};
      const g=(f.sc??[]).filter(s=>s[0]===c).map(s=>s[2]);
      h=h.replace(/(<div class="pp-nav">)/,'<section class="fx-month nt22-res"><header><span>Resultado de hoje</span><small>Jogo particular · '+esc(E.venue)+'</small></header><p class="nt22-sc"><b>'+esc(f.h)+'</b> '+f.A+'–'+f.B+' <b>'+esc(f.a)+'</b></p>'+(g.length?'<p>Golos '+esc(nt91De(c))+': '+cnt(g)+'</p>':'')+'</section>$1');
    }
  }catch(e){console.error(e);}
  return h;
})(nt21Page);
// próximo compromisso no cabeçalho da seleção
nt23NextLine=(prev=>function(c){
  const p=prev(c);
  try{const E=nt24Of(c).find(E=>E.fx[0].A==null&&E.fx[0].d>=state.today-NT92_D);
    if(E){const f=E.fx[0],T=state.nt92?.e?.[E.t.k+E.t.y],nx=T?T.fx.filter(x=>(x.h===c||x.a===c)&&x.A==null).sort((a,b)=>a.d-b.d)[0]:null;
      if(!nx||f.d<nx.d)return 'Próximo jogo: particular com '+E.teams.find(x=>x!==c)+' ('+shortDate(f.d)+', '+E.venue+') · estágio para o '+nt24Lab(E.t);}}catch(e){console.error(e);}
  return p;
})(nt23NextLine);
// correção da V6.23: na caixa de correio da seleção a mensagem escolhida perdia-se (o correio do clube é desenhado primeiro)
dailyFeed=(prev=>function(){
  let keep=null;
  try{if(NT23.feed!=='nt'&&nt21C()&&nt23Dual()&&nt23Side()==='nt'&&NT23.on&&NT23.pg==='mail')keep=[ibSel,ibUserPick];}catch{}
  const h=prev();
  if(keep){ibSel=keep[0];ibUserPick=keep[1];}
  return h;
})(dailyFeed);
// mensagem da federação: tabela dos jogos e botões
ibCard=(prev=>function(n){
  const h=prev(n);
  try{
    if(!n?.nt24)return h;
    const c=nt21C(),st=state.nt24?.st?.[n.nt24];if(!c||!st)return h;
    const L=st.ids.map(i=>state.nt24.e[i]).filter(E=>E&&E.teams.includes(c));if(!L.length)return h;
    return h+'<div class="nt24-card">'+nt24Rows(c,L,false,true)+'<div class="news-actions"><button class="primary" data-nt21="call">Escolher convocados ›</button><button data-nt24="games">Trocar adversário…</button></div></div>';
  }catch(e){console.error(e);return h;}
})(ibCard);
function nt24Swap(E,c,to){
  const f=E.fx[0],opp=E.teams.find(x=>x!==c),st=state.nt24.st[E.sid];
  if(!opp||!to||f.A!=null||f.d-state.today<10*NT92_D||st.sw?.[c])return;
  if(f.h===opp){f.h=to;E.host=to;E.venue=nt24VenStr(nt24Ven(to));}else f.a=to;
  E.teams=[f.h,f.a];E.G=[[f.h,f.a]];delete E.ro[opp];
  (st.sw??={})[c]=1;nt24Ro(state.today);
  pushNews({kind:'nt91',mine:true,team:state.team,nt23:1,text:'A '+nt21Fed(c)+' trocou o adversário do particular de '+shortDate(f.d)+': '+f.h+' × '+f.a+' ('+E.venue+'), em vez do jogo com '+opp+'.'});
  commit('Particular de '+shortDate(f.d)+': '+to+' em vez de '+opp+'.');
}
window.addEventListener('click',e=>{
  const t=e.target.closest?.('[data-nt24]');if(!t||!state)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(t.dataset.nt24==='games'){NT23.side='nt';NT23.on=true;NT23.pg='games';playerPageId=null;coachPageId=null;render();document.querySelector('.app-content')?.scrollTo?.(0,0);}
},true);
document.addEventListener('change',e=>{
  const el=e.target;if(!state||!el?.dataset?.nt24Sw)return;
  e.stopImmediatePropagation();
  const E=state.nt24?.e?.[el.dataset.nt24Sw],c=nt21C();if(!E||!c||!el.value)return;
  nt24Swap(E,c,el.value);
},true);
"""

CSS = r"""
/* ===== V6.24 · Particulares das seleções ===== */
#app .nt24-t select.nt24-sw{margin-left:8px;max-width:220px}
#app .nt24-today{color:#ffd56e;font-weight:700}
#app .nt24-past summary{cursor:pointer;margin:8px 0 4px;color:#d4dae5}
#app .nt24-card{margin-top:10px}
#app .nt24-card .news-actions{margin-top:8px}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.24 aplicado: particulares das seleções")
