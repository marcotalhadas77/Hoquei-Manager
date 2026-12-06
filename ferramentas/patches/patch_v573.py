"""V5.73 · Estados Unidos como na realidade (prévia `versoes/previa_eua.html`; utilizador: «B, 13–16/07»).
Dados: `ferramentas/eua_dados.py` → `base/eua/eua.json` → `ferramentas/build_db.py` (Bedford Bandits no grupo 21; Mark Reed,
James Felts, Jack Callahan e Treven James da lista pública da federação; idade e nível novos do Crusaders e do Boyertown).
- Grupo 21 passa de 'Colorado Cup · Gold' a 'Nacional USARS' (5 clubes): uma volta em 3 dias em Bedford (Pensilvânia), 13/07 (2
  jornadas), 14/07 (2) e 15/07/2027 (1), e final entre o 1.º e o 2.º a 16/07 (`usf`). O vencedor da final é campeão dos EUA
  (real: 11–14/07; passado para depois do Nacional Mexicano, que o Colorado Stallions joga a 10–11/07).
- Colorado Cup (Taça, motor de Itália `IT59_*`) no Pepsi Roller Sports Arena (Colorado Springs), 13–14/02/2027: os clubes dos
  EUA + Pee Wees (México), todos contra todos (`usc`: 3 jornadas no sábado, 2 no domingo) e final 1.º × 2.º no domingo (`ucf`).
- Tom Osborne Invitational, Colorado Springs, 30/05–02/06/2027: os clubes dos EUA + Pee Wees + Súper Patín e Élite Cundinamarca
  (Colômbia); 2 grupos de 4 em serpentina pela força (`uta`/`utb`), quartos 01/06, meias, 3.º lugar (`ut3`) e final 02/06 (`utk`).
- Só em épocas começadas com esta versão (`state.us73s`); gravações antigas recebem o Bedford Bandits (só entra no Nacional na
  época seguinte, `state.us73late`) e os jogadores novos; os rótulos 'Colorado Cup · Gold' passam a 'Nacional USARS'."""
import json, pathlib, sys
from datetime import date

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

USD = json.loads((ROOT / 'base' / 'eua' / 'eua.json').read_text(encoding="utf-8"))
NAC = ['2027-07-13', '2027-07-14', '2027-07-15']; FIN = '2027-07-16'
CC = ['2027-02-13', '2027-02-14']
TO = ['2027-05-30', '2027-05-31', '2027-06-01', '2027-06-02']
assert date.fromisoformat(CC[0]).weekday() == 5 and date.fromisoformat(TO[0]).weekday() == 6
DATA = dict(nac=NAC, fin=FIN, cc=CC, to=TO, ord=USD['ordem_2026'], champs=USD['campeoes'], hist=USD['historico'],
            loc=[[n, *v] for n, v in USD['cidades'].items()] + [[c['nome'], c['cidade'], c['lat'], c['lng']] for c in USD['clubes']])

once("'Colorado Cup · Gold','Japan League'", "'Nacional USARS','Japan League'", 'leagues-21')
once("s.mx72mig!==undefined||", "s.mx72mig!==undefined||s.us73mig!==undefined||", 'academy-check')
once("  try{mx72Migrate(s);}catch(e){console.error(e);}\n", "  try{mx72Migrate(s);}catch(e){console.error(e);}\n  try{us73Migrate(s);}catch(e){console.error(e);}\n", 'validate')
n_cups = html.count("[0,1,2,3,4,6,7,10,12,14]")
if n_cups < 10: raise SystemExit("[paises-tacas] âncora encontrada " + str(n_cups) + " vezes")
html = html.replace("[0,1,2,3,4,6,7,10,12,14]", "[0,1,2,3,4,6,7,10,12,13,14]")

JS = r"""
// ===== V5.73 · Estados Unidos: Nacional USARS (liga em 3 dias + final), Colorado Cup e Tom Osborne Invitational =====
const US73_G=21,US73_D=__DATA__,US73_K=new Set(['usc','ucf','uta','utb','utk','ut3','usf']);
const US73_CC='Colorado Cup',US73_TO='Tom Osborne Invitational',US73_REC=24;
const US73_COS={city:'Colorado Springs',lat:38.834,lng:-104.821,island:'',continent:'América do Norte',name:'Pepsi Roller Sports Arena',capacity:null};
for(const [name,city,lat,lng] of US73_D.loc){
  const c=clubs.find(x=>x.country===13&&x.name===name);
  if(c)travelLocations.set(c.id,{city,lat,lng,island:'',continent:'América do Norte'});
}
Object.assign(IT59_LBL,{usc:US73_CC,ucf:US73_CC+' · Final',uta:US73_TO+' · Grupo A',utb:US73_TO+' · Grupo B',utk:US73_TO,ut3:US73_TO+' · 3.º lugar',usf:'Final do Nacional USARS'});
for(const k of US73_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('usc','ucf','uta','utb','utk','ut3','usf');
IT59_ML.usc={D:[US73_D.cc[0],US73_D.cc[0],US73_D.cc[0],US73_D.cc[1],US73_D.cc[1]],home:false};
IT59_ML.uta={D:[US73_D.to[0],US73_D.to[1],US73_D.to[1]],home:false};
IT59_ML.utb={D:[US73_D.to[0],US73_D.to[1],US73_D.to[1]],home:false};
IT59_S.ucf=[{name:'Final',t:'one',neutral:true,D:[US73_D.cc[1]]}];
IT59_S.utk=[{name:'Quartos de final',t:'one',neutral:true,D:[US73_D.to[2]]},{name:'Meias-finais',t:'one',neutral:true,D:[US73_D.to[3]]},
            {name:'Final',t:'one',neutral:true,D:[US73_D.to[3]]}];
IT59_S.ut3=[{name:'3.º lugar',t:'one',neutral:true,D:[US73_D.to[3]]}];
IT59_S.usf=[{name:'Final',t:'one',neutral:true,D:[US73_D.fin]}];
it59Flex=(prev=>function(i){return prev(i)||i===US73_G;})(it59Flex);
function us73New(){return initialGroups[US73_G]??[];}
function us73On(s=state){const G=s?.groups?.[US73_G];return Array.isArray(G)&&!s.us73late&&us73New().every(id=>G.includes(id));}
function us73Active(){return us73On()&&state.us73s===state.year;}
function us73By(n){return clubs.find(c=>c.name===n)?.id;}
function us73Bed(){return clubs.find(c=>c.country===13&&c.name==='Bedford Bandits')?.id;}
function us73H(){return state.us73h??={};}
function us73Dd(t){return calendarFormat.format(t).slice(0,5);}
function us73DdIso(iso,o){return us73Dd(it59D(iso,o));}
function us73CcK(k){return k==='usc'||k==='ucf';}
function us73ToK(k){return k==='uta'||k==='utb'||k==='utk'||k==='ut3';}
startSeason=(prev=>function(s,...a){
  try{if(s&&s.us73late)delete s.us73late;}catch(e){console.error(e);}
  const r=prev.call(this,s,...a);
  try{if(us73On(s))s.us73s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// gravações antigas: o Bedford Bandits fica no grupo mas fora do Nacional até à época seguinte
groupTeams=(prev=>function(group){
  const t=prev(group);
  if(group===US73_G&&state?.us73late&&Array.isArray(t))return t.filter(id=>!state.us73late.includes(id));
  return t;
})(groupTeams);
// --- Nacional USARS: uma volta em 3 dias (2 jornadas nos 2 primeiros) ---
ld52R=(prev=>function(g){
  if(g!==US73_G)return prev(g);
  if(us73Active()){const n=state?.groups?.[g]?.length??0;return n<2?0:(n%2?n:n-1);}
  if(state?.us73late){const n=groupTeams(g).length;return n<2?0:(n%2?n:n-1)*2;}
  return prev(g);
})(ld52R);
leagueSchedule=(prev=>function(g){
  if(g!==US73_G||!us73Active())return prev(g);
  const teams=groupTeams(g);
  return teams.length>1?fixtures(calendarDraw(state,'liga-'+g,teams),false,state.year>=(state.alternatingFrom??Infinity)):[];
})(leagueSchedule);
function us73Days(R){
  const D=US73_D.nac,out=[];
  D.forEach((d,i)=>{const n=Math.floor(R/D.length)+(i<R%D.length?1:0);for(let k=0;k<n;k++)out.push(d);});
  return out;
}
ld52Base=(prev=>function(g,R){
  if(g!==US73_G||!us73Active()||R<1)return prev(g,R);
  return us73Days(R).map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// Nacional (fase de grupo e final) no pavilhão do Bedford; Colorado Cup e Tom Osborne no Pepsi Roller Sports Arena
function us73BedVenue(game){
  const bed=us73Bed();if(bed==null)return null;
  const v=gameVenue({...game,home:bed,away:game.away===bed?game.home:game.away,neutral:false,label:'__us73'});
  return {...v,city:'Bedford',name:v?.name||'Pavilhão do Bedford Bandits'};
}
gameVenue=(prev=>function(game){
  try{
    const k=IT59_K[game?.label];
    if(game?.neutral&&k&&US73_K.has(k))return k==='usf'?(us73BedVenue(game)??prev(game)):{...US73_COS};
    if(game&&!game.neutral&&!game.friendly&&game.label===leagues[US73_G]&&us73Active())return us73BedVenue(game)??prev(game);
  }catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
// jogos de 2×20 minutos e vários no mesmo dia (como na realidade): entre jogos do mesmo dia os jogadores recuperam parte da energia
prepareMatchEnergy=(prev=>function(f,...a){
  const r=prev.call(this,f,...a);
  try{
    if(f&&us73Active()&&(US73_K.has(IT59_K[f.label])||f.label===leagues[US73_G]))
      for(const team of [f.home,f.away])for(const p of squad(team))if(p.fitness<90)p.fitness=Math.min(90,p.fitness+US73_REC);
  }catch(e){console.error(e);}
  return r;
})(prepareMatchEnergy);
// torneios com vários jogos seguidos no mesmo pavilhão: a viagem conta uma vez (dia seguinte = mais uma noite de hotel e refeições)
gameEconomics=(prev=>function(game,actual=false,...a){
  const r=prev.call(this,game,actual,...a);
  try{
    if(actual&&r&&r.costs&&!game.friendly){
      const day=Math.floor(+fixtureDay(game)/DAY52),T=state.tr73??={};
      [game.home,game.away].forEach((id,i)=>{
        if(!r.costs[i])return;
        const last=T[id],gap=last&&last[0]===r.venue?day-last[1]:-1,local=r.costs[i].nights===0&&r.costs[i].km<10;
        if(!local&&gap>=0&&gap<=1)r.costs[i]={km:0,mode:'Mesma deslocação (torneio)',nights:gap,travel:0,tolls:0,hotel:gap*860,meals:gap*350};
        T[id]=[r.venue,day];
      });
    }
  }catch(e){console.error(e);}
  return r;
})(gameEconomics);
// o teu jogo ao vivo em campo neutro (torneios): as contas do jogo eram feitas como se fosse em casa do adversário
matchFinances=(prev=>function(game,...a){
  try{
    const L=state.match;
    if(game&&!game.finance&&!game.neutral&&L&&L.neutral&&L.home===game.home&&L.away===game.away&&L.label===game.label)game.neutral=true;
  }catch(e){console.error(e);}
  return prev.call(this,game,...a);
})(matchFinances);
// --- convidados e ordem ---
function us73Guests(k){
  const n=us73CcK(k)?['Pee Wees']:['Pee Wees','Súper Patín','Élite Cundinamarca'];
  return n.map(x=>clubs.find(c=>c.name===x&&c.country!==13)?.id).filter(x=>x!=null);
}
// ordem dos clubes dos EUA: Nacional da época anterior (1.ª época: Colorado Cup 2026), os que faltam pela força
function us73Ord(){
  const G=groupTeams(US73_G),h=us73H()[state.year-1]?.nac;
  const src=h??(state.year===2026?US73_D.ord.map(us73By):[]);
  const ord=src.filter(id=>id!=null&&G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  return ord;
}
function us73Teams(k){
  const us=us73Ord(),gu=us73Guests(k);
  if(us73CcK(k))return [...us,...gu];
  return [...us,...gu].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||us.indexOf(a)-us.indexOf(b));
}
function us73Groups(){
  const c=state.us73g;if(c&&c.y===state.year)return c;
  const ord=us73Teams('uta'),A=[],B=[];
  ord.forEach((id,i)=>{const r=Math.floor(i/2);((r%2)?(i%2?A:B):(i%2?B:A)).push(id);});
  return state.us73g={y:state.year,ord,A,B};
}
let US73_RAW=null;
function us73Raw(){return (US73_RAW??table)(US73_G).map(r=>r.id);}
function us73ML(k,t,ord,first){
  const o={y:state.year,k,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:false,sh:0};
  o.seed=Object.fromEntries(ord.map((id,i)=>[id,i+1]));
  o.sh=it59Shift(o,first);return it59Put(k,o);
}
function us73Create(k){
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(k==='usc'){const t=us73Teams(k);if(t.length<3)return none();return us73ML(k,t,t,US73_D.cc[0]);}
  if(k==='ucf'){
    const c=it59Get('usc');if(!c)return null;if(c.none)return none();if(!c.done)return null;
    const r=it59MLTable(c).map(x=>x.id);if(r.length<2)return none();
    const o=it59Make(k,[r[0],r[1]],[it59Ser(0,0,r[0],r[1],1,2)]);o.lab={[r[0]]:'1.º',[r[1]]:'2.º'};
    o.sh=c.sh??0;return it59Put(k,o);
  }
  if(k==='uta'||k==='utb'){
    const S=us73Groups(),t=k==='uta'?S.A:S.B;if(t.length<2)return none();
    return us73ML(k,t,S.ord,US73_D.to[0]);
  }
  if(k==='utk'){
    const A=it59Get('uta'),B=it59Get('utb');
    if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
    const a=it59MLTable(A).map(r=>r.id),b=it59MLTable(B).map(r=>r.id);
    if(a.length<4||b.length<4)return none();
    const o=it59Make(k,[a[0],b[0],a[1],b[1],a[2],b[2],a[3],b[3]],[]);
    o.lab=Object.fromEntries([...a.slice(0,4).map((id,i)=>[id,(i+1)+'.º A']),...b.slice(0,4).map((id,i)=>[id,(i+1)+'.º B'])]);
    // quartos: 1.º A–4.º B, 1.º B–4.º A, 2.º A–3.º B, 2.º B–3.º A (meias: vencedores 1–4 e 2–3 da lista)
    o.st=[[it59Ser(0,0,a[0],b[3],1,8),it59Ser(0,1,b[0],a[3],2,7),it59Ser(0,2,a[1],b[2],3,6),it59Ser(0,3,b[1],a[2],4,5)]];
    o.sh=Math.max(A.sh??0,B.sh??0);return it59Put(k,o);
  }
  if(k==='ut3'){
    const K=it59Get('utk');if(!K)return null;if(K.none)return none();
    const sf=K.st[1];if(!sf||sf.some(s=>s.w==null))return null;
    const L=sf.map(s=>s.l).sort((x,y)=>(K.seed[x]??9)-(K.seed[y]??9));
    const o=it59Make(k,L,[it59Ser(0,0,L[0],L[1],K.seed[L[0]],K.seed[L[1]])]);
    o.seed=Object.fromEntries(L.map(id=>[id,K.seed[id]]));o.lab={};
    o.sh=K.sh??0;return it59Put(k,o);
  }
  if(k==='usf'){
    if(it59Pend(US73_G))return null;
    const s=us73Raw().slice(0,2);if(s.length<2)return none();
    const o=it59Make(k,s,[it59Ser(0,0,s[0],s[1],1,2)]);o.lab={[s[0]]:'1.º',[s[1]]:'2.º'};
    // a fase de grupo acaba na véspera: a final fica no dia marcado (só passa para a semana seguinte se a fase acabar depois)
    const d=it59D(US73_D.fin,{y:state.year,sh:0}),t=state.today??0;
    o.sh=t<d?0:Math.ceil((t+DAY52-d)/(7*DAY52))*7*DAY52;return it59Put(k,o);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!US73_K.has(k))return prev(k);
  if(!us73Active())return null;
  try{return us73Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59MLFix=(prev=>function(k,o,r){
  const out=prev(k,o,r);
  if(k==='usc')for(const f of out)f.stage='J'+(r+1);
  if(k==='uta'||k==='utb')for(const f of out)f.stage='Grupo '+(k==='uta'?'A':'B')+' · J'+(r+1);
  return out;
})(it59MLFix);
function us73Done(){if(!us73Active())return true;for(const k of US73_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&us73Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&US73_K.has(o.k))return clubs[state.team]?.country===13||(o.seeds??o.teams??[]).includes(state.team);
  return prev(o);
})(it59Near);
// dias dos torneios: as outras provas das equipas que os jogam fogem deles
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{
    if(team!=null&&state&&us73Active()){
      const us=groupTeams(US73_G).includes(team),add=[];
      if(us||us73Guests('usc').includes(team))add.push(...US73_D.cc);
      if(us||us73Guests('uta').includes(team))add.push(...US73_D.to);
      if(us)add.push(US73_D.fin);
      if(add.length){const o=it59Get('usc')??{y:state.year};return new Set([...s,...add.map(d=>it59D(d,o))]);}
    }
  }catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
// castigos: cada torneio conta como uma só prova; a final do Nacional conta como o Nacional
function us73BanLabel(label){
  const k=IT59_K[label];if(!k||!US73_K.has(k))return label;
  return us73CcK(k)?US73_CC:us73ToK(k)?US73_TO:leagues[US73_G];
}
banPlayer=(prev=>function(p,label){return prev(p,us73BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,us73BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,us73BanLabel(label),day);})(kickoffBans);
// --- classificação do Nacional: campeão e finalista da final em cima ---
table=(prev=>{
  US73_RAW=prev;
  return function(group){
    const rows=prev(group);
    if(group!==US73_G||!us73Active())return rows;
    const f=it59Get('usf');if(!f||f.champion==null)return rows;
    const top=[f.champion,f.finalist];
    return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
  };
})(table);
// --- notícias ---
function us73News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===13)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function us73Name(k){return us73CcK(k)?US73_CC:us73ToK(k)?US73_TO:'Nacional USARS';}
function us73CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team;
  if(k==='usc'){
    const mine=o.teams.includes(me);
    us73News('Colorado Cup: '+us73DdIso(US73_D.cc[0],o)+' e '+us73DdIso(US73_D.cc[1],o),
      'A Colorado Cup joga-se no Pepsi Roller Sports Arena, em Colorado Springs. Participantes: '+o.teams.map(id=>club(id)).join(', ')+
      '. Todos jogam contra todos (3 jogos no sábado e 2 no domingo) e os 2 primeiros disputam a final no domingo à noite.',mine,o.teams[0]);
  }
  if(k==='uta'){
    const S=state.us73g,mine=(S?.ord??[]).includes(me);
    us73News(US73_TO+': grupos definidos',
      'O torneio joga-se em Colorado Springs de '+us73DdIso(US73_D.to[0],o)+' a '+us73DdIso(US73_D.to[3],o)+'. Grupo A: '+(S?.A??[]).map(id=>club(id)).join(', ')+
      '. Grupo B: '+(S?.B??[]).map(id=>club(id)).join(', ')+'. Os 4 de cada grupo seguem para os quartos de final; as meias-finais, o 3.º lugar e a final são no último dia.',mine,S?.ord?.[0]);
  }
  if(k==='ucf'&&o.seeds.includes(me))us73News(club(me)+' na final da Colorado Cup','Acabou a fase de todos contra todos. A final, contra '+jrO(o.seeds[0]===me?o.seeds[1]:o.seeds[0])+', é ainda hoje no Pepsi Roller Sports Arena.',true);
  if(k==='usf'){
    const mine=o.seeds.includes(me);
    us73News('Final do Nacional USARS: '+club(o.seeds[0])+' – '+club(o.seeds[1]),'Os dois primeiros da fase de grupo jogam a final a '+us73DdIso(US73_D.fin,o)+', em Bedford. O vencedor é campeão dos Estados Unidos.',mine,o.seeds[0]);
  }
}
function us73SerNews(k,o,s){
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const opp=s.a===me?s.b:s.a,won=s.w===me,N=us73Name(k),fin=s.st===IT59_S[k].length-1;
  if(k==='ut3')return us73News(won?club(me)+' em 3.º lugar no '+N:club(me)+' em 4.º lugar no '+N,(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' no jogo do 3.º lugar.',true);
  if(!fin){
    const nx=IT59_S[k][s.st+1]?.name?.toLowerCase()??'';
    return us73News(won?club(me)+' segue para as '+nx+' do '+N:club(me)+' eliminado do '+N,(won?'Venceu '+jrO(opp)+'.':'Perdeu frente '+jrAo(opp)+'.'),true);
  }
  const what=k==='usf'?' é campeão dos Estados Unidos!':' ganha '+(k==='ucf'?'a ':'o ')+N+'!';
  us73News(won?club(me)+what:club(me)+' perde a final '+(k==='ucf'?'da ':'do ')+N,(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' na final.',true);
}
function us73EndNews(k,o){
  if(!['ucf','utk','usf'].includes(k)||!o||o.none||o.champion==null||o.champion===state.team||o.finalist===state.team)return;
  const N=us73Name(k);
  us73News(club(o.champion)+(k==='usf'?' é campeão dos Estados Unidos':' ganha '+(k==='ucf'?'a ':'o ')+N),
    jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+(k==='usf'?' em Bedford.':' em Colorado Springs.'),false,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(US73_K.has(k))return us73SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(US73_K.has(k))return us73CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(US73_K.has(k))return us73EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  if(us73Active()&&game?.label===leagues[US73_G])return null;
  const k=IT59_K[game?.label];
  if(!k||!US73_K.has(k))return prev(game);
  if(!['ucf','utk','usf'].includes(k))return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:k==='usf'?leagues[US73_G]:us73Name(k),kind:k==='usf'?'league':'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!us73Active())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['ucf','utk']){
      const o=it59Get(k),L=us73Name(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===L))out.push({year:y,kind:'cup',label:L,podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(us73Active()){
      const H=us73H(),c=it59Get('ucf'),t=it59Get('utk');
      H[state.year]={nac:table(US73_G).map(r=>r.id),cc:c&&c.champion!=null?[c.champion,c.finalist]:[],to:t&&t.champion!=null?[t.champion,t.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
es56Note=(prev=>function(g){
  if(g===US73_G&&us73Active())return 'Campeonato nacional da federação (USA Roller Sports), em Bedford (Pensilvânia): uma volta em 3 dias (há dias com 2 jogos da mesma equipa) e final entre o 1.º e o 2.º no 4.º dia. O vencedor da final é campeão dos Estados Unidos. Os clubes jogam também a Colorado Cup e o Tom Osborne Invitational (Taças › Estados Unidos). Não há descidas.';
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(g!==US73_G||!us73Active())return prev(g);
  return (i,n)=>i<2?'z-po':'';
})(es56Zones);
standings=(prev=>function(){
  const out=prev();
  if(league!==US73_G||compView==='hist'||!us73Active())return out;
  try{return out+it59BracketSection('usf','Final do Nacional USARS',us73DdIso(US73_D.fin)+' em Bedford, entre o 1.º e o 2.º da fase de grupo. Empate → prolongamento e penáltis.','Fica definida no fim da fase de grupo.');}
  catch(e){console.error(e);return out;}
})(standings);
// --- histórico real antes do jogo ---
function us73HistTable(title,src,rows,cols){
  const cell=n=>{if(!n)return '<td>—</td>';const id=us73By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  return '<section class="fx-month"><header><span>'+esc(title)+'</span><small>'+esc(src)+'</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr>'+cols.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map(r=>'<tr><td>'+esc(String(r[0]))+'</td>'+r.slice(1).map(cell).join('')+'</tr>').join('')+'</tbody></table></div></section>';
}
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  try{
    if(label===leagues[US73_G])return out+us73HistTable('Campeões nacionais antes do jogo','Wikipédia · USA Rink Hockey National Championship, 1961–2025 (2020 sem prova; 2026 sem resultado publicado)',US73_D.champs,['Ano','🏆 Campeão']);
    if(label===US73_CC)return out+us73HistTable('Colorado Cup antes do jogo','rinkhockeypro.com',US73_D.hist.colorado,['Ano','🏆 Vencedor','Finalista']);
    if(label===US73_TO)return out+us73HistTable('Tom Osborne Invitational antes do jogo','rinkhockeypro.com',US73_D.hist.osborne,['Ano','🏆 Vencedor','Finalista']);
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
// --- Taças › Estados Unidos ---
const US73_TXT={[US73_CC]:'Torneio por convite em fevereiro, no Pepsi Roller Sports Arena (Colorado Springs): os clubes dos Estados Unidos e o Pee Wees (México). Todos contra todos num fim de semana (3 jogos no sábado, 2 no domingo) e final entre o 1.º e o 2.º no domingo à noite.',
  [US73_TO]:'Torneio internacional no fim de maio, em Colorado Springs: os clubes dos Estados Unidos, o Pee Wees (México), o Súper Patín e o Élite Cundinamarca (Colômbia). Dois grupos de 4 pela força das equipas, quartos de final, meias-finais, 3.º lugar e final (num só jogo; empate → prolongamento e penáltis).'};
countryCups=(prev=>function(country){
  if(country!==13)return prev(country);
  return [US73_CC,US73_TO].map(L=>({rule:{label:L,title:US73_TXT[L],country:13},cup:null,intro:''}));
})(countryCups);
function us73Page(){
  const list=countryCups(13);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,2,3,4,6,7,10,12,13,14].map(id=>option(id,countries[id],13)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Estados Unidos · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const cc=cupPick===US73_CC,K=it59Get(cc?'ucf':'utk');
  const champ=K&&K.champion!=null?'<div class="comp-champ">'+crestBadge(K.champion,26)+'<span>Vencedor · <strong>'+esc(club(K.champion))+'</strong></span></div>':'';
  const d=i=>us73DdIso(cc?US73_D.cc[i]:US73_D.to[i]);
  const body=cc?
    it59MLSection('usc','Todos contra todos','Uma volta, '+d(0)+' (3 jornadas) e '+d(1)+' (2 jornadas). Os 2 primeiros jogam a final.','Fica definido no início da época.')+
    it59BracketSection('ucf','Final',d(1)+' · Pepsi Roller Sports Arena, Colorado Springs','Joga-se entre o 1.º e o 2.º.'):
    it59MLSection('uta','Grupo A','Uma volta, '+d(0)+' e '+d(1)+'. Todos seguem para os quartos de final.','Os grupos ficam definidos no início da época.')+
    it59MLSection('utb','Grupo B','Uma volta, '+d(0)+' e '+d(1)+'. Todos seguem para os quartos de final.','Os grupos ficam definidos no início da época.')+
    it59BracketSection('utk','Quartos, meias-finais e final','Quartos '+d(2)+'; meias-finais e final '+d(3)+' · Colorado Springs','Fica definido quando acabarem os grupos.')+
    it59BracketSection('ut3','3.º lugar',d(3)+' · vencidos das meias-finais','Fica definido quando acabarem as meias-finais.');
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(US73_TXT[cupPick])+'</p>'+body;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==13||compView==='hist')return prev();
  if(!us73Active())return compSwitch()+compHero(US73_CC,'Taças · Estados Unidos','')+'<section class="fx-month"><header><span>Colorado Cup e Tom Osborne Invitational</span></header><p class="fx-empty">Estas competições entram no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+us73Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entra o Bedford Bandits (joga a partir da época seguinte), os jogadores novos e o nome novo da liga ---
function us73Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==initialGroups.length||!Array.isArray(s.groups[US73_G]))return;
  const OLD='Colorado Cup · Gold',NEW=leagues[US73_G],fix=g=>{if(g&&g.label===OLD)g.label=NEW;};
  for(const list of [s.games,s.playedMatches,s.latest])if(Array.isArray(list))list.forEach(fix);
  fix(s.match);fix(s.live);
  for(const h of s.compHistory??[])if(h&&h.kind==='league')fix(h);
  for(const p of s.players)if(p?.competitionBans&&Object.hasOwn(p.competitionBans,OLD)){p.competitionBans[NEW]=p.competitionBans[OLD];delete p.competitionBans[OLD];}
  const newIds=us73New().filter(id=>!s.groups.some(g=>g.includes(id)));
  if(!newIds.length)return;
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)?(p.db==null||!have.has(p.db)):clubs[p.team]?.country===13&&p.db!=null&&!have.has(p.db));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups[US73_G]=s.groups[US73_G].concat(newIds);
  s.us73late=newIds.slice();
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.us73mig=year;
}
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.73 aplicado: EUA — Nacional", NAC[0], "…", FIN, "; Colorado Cup", CC, "; Tom Osborne", TO[0], "…", TO[-1], "; países com taças:", n_cups)
