"""V5.69 · Argentina completa (prévia `versoes/previa_argentina.html`, utilizador: «A», «Sim podes ir buscar os emblemas»,
«Procura no site oficial dos clubes essas informações dos jogadores»).
Dados: `ferramentas/argentina_dados.py` → `base/argentina/argentina.json` → `ferramentas/build_db.py` (20 clubes novos, os 20 da
base v9 mudam de grupo por `realDb.regroup`); emblemas da Federación Sanjuanina de Patín (fspatin.com) e da Wikipédia.
- Grupo 2 passa a 'Serie A1 de San Juan' (12); novos grupos 47 'Serie A2 de San Juan' (10), 48 'Liga de Mendoza' (10) e
  49 'Liga de Buenos Aires' (8).
- Cada época do jogo = Clausura (1 volta, setembro a novembro) + Apertura (1 volta, fevereiro/março a junho); cada torneio acaba
  com meias-finais e final num só jogo (os 4 primeiros, em casa do mais bem classificado). Campeão de cada torneio = título.
- Superliga Argentina (setembro a novembro): os 8 primeiros da Serie A1 e os 4 primeiros de Mendoza da época anterior, 3 zonas de 4
  a 2 voltas, fase final dos 8 numa sede (2 zonas de 4, meias-finais) e final à melhor de 3.
- Campeonato Argentino (05 a 10/07): 10 de San Juan, 5 de Mendoza e 5 de Buenos Aires, 5 zonas de 4, quartos, meias e final numa sede.
- Tabela do ano (os dois torneios somados): objetivos, descidas (2 últimos da A1 descem, 2 primeiros da A2 sobem; equipas B não
  sobem para a divisão da principal) e vagas no South American Club Championship (Superliga primeiro).
- Só em épocas começadas com esta versão (`state.ar69s`); gravações antigas recebem os clubes novos (`ar69Migrate`) e o formato
  novo começa na época seguinte.
- Correções: descanso negativo quando o teu jogo do campeonato vinha antes da fase de abertura (energia de todos abaixo de 0 e
  gravação inválida; gravações estragadas ficam com 60%); clube sem emblema nos quadros das finais já não corta o nome."""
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

def every(old, new, n, label):
    global html
    if html.count(old) != n:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes (esperadas " + str(n) + ")")
    html = html.replace(old, new)

AR = json.loads((ROOT / 'base' / 'argentina' / 'argentina.json').read_text(encoding="utf-8"))
# --- datas (Clausura 2026 e Apertura 2027) ---
A1 = ['2026-09-11', '2026-09-18', '2026-09-25', '2026-10-02', '2026-10-09', '2026-10-16', '2026-10-23', '2026-10-30', '2026-11-06',
      '2026-11-13', '2026-11-20',
      '2027-02-26', '2027-03-05', '2027-03-12', '2027-03-19', '2027-04-09', '2027-04-16', '2027-04-30', '2027-05-14', '2027-05-28',
      '2027-06-11', '2027-06-25']
A2 = ['2026-09-11', '2026-09-18', '2026-09-25', '2026-10-02', '2026-10-09', '2026-10-16', '2026-10-23', '2026-10-30', '2026-11-06',
      '2027-02-26', '2027-03-05', '2027-03-19', '2027-04-09', '2027-04-23', '2027-05-07', '2027-05-21', '2027-06-04', '2027-06-18']
MZ = ['2026-09-12', '2026-09-19', '2026-09-26', '2026-10-03', '2026-10-10', '2026-10-17', '2026-10-24', '2026-10-31', '2026-11-07',
      '2027-03-06', '2027-03-13', '2027-03-20', '2027-04-03', '2027-04-10', '2027-04-17', '2027-04-24', '2027-05-08', '2027-05-15']
BA = ['2026-09-12', '2026-09-19', '2026-09-26', '2026-10-03', '2026-10-10', '2026-10-17', '2026-10-24',
      '2027-03-06', '2027-03-13', '2027-03-20', '2027-04-03', '2027-04-10', '2027-04-17', '2027-04-24']
for L, wd in [(A1, 4), (A2, 4), (MZ, 5), (BA, 5)]:
    assert all(date.fromisoformat(x).weekday() == wd for x in L), L
assert len(A1) == 22 and len(A2) == 18 and len(MZ) == 18 and len(BA) == 14
CAL = {'2': A1, '47': A2, '48': MZ, '49': BA}
# meias-finais e final de cada torneio: [Clausura, Apertura]
TD = {'2': [['2026-11-26', '2026-11-29'], ['2027-06-30', '2027-07-03']], '47': [['2026-11-12', '2026-11-17'], ['2027-06-23', '2027-06-27']],
      '48': [['2026-11-14', '2026-11-21'], ['2027-05-22', '2027-05-29']], '49': [['2026-10-31', '2026-11-07'], ['2027-05-08', '2027-05-15']]}
SL_Z = ['2026-09-13', '2026-09-20', '2026-09-27', '2026-10-04', '2026-10-11', '2026-10-18']
assert all(date.fromisoformat(x).weekday() == 6 for x in SL_Z)
OLD_LOC = {'Richet Zapata': ['San Juan', -31.537, -68.525], 'UVT': ['Trinidad', -31.548, -68.522], 'Valenciano': ['San Juan', -31.533, -68.530],
           'Olimpia': ['San Juan', -31.530, -68.540], 'Bancaria': ['San Juan', -31.526, -68.518], 'CPC': ['Concepción', -31.515, -68.520],
           'Lomas': ['Rivadavia', -31.540, -68.600], 'Hispano': ['San Juan', -31.538, -68.527], 'Altos': ['San Juan', -31.545, -68.560],
           'Social': ['San Juan', -31.535, -68.533], 'A. Talleres': ['Godoy Cruz', -32.925, -68.845], 'San Martín': ['Mendoza', -32.890, -68.840],
           'Impsa': ['Godoy Cruz', -32.935, -68.830], 'Casa de Italia': ['Mendoza', -32.885, -68.835], 'Murialdo': ['Villa Nueva', -32.897, -68.780],
           'B. Rivadavia': ['Mendoza', -32.895, -68.850], 'River Plate': ['Buenos Aires', -34.545, -58.449],
           'Geba Bs As': ['Buenos Aires', -34.570, -58.420], 'Arg. Juniors': ['Buenos Aires', -34.598, -58.472],
           'Huracan': ['Buenos Aires', -34.643, -58.397]}
LOC = [[c['nome'], c['cidade'], c['lat'], c['lng']] for c in AR['clubes']] + [[n, *v] for n, v in OLD_LOC.items()]
DATA = dict(cal=CAL, td=TD,
            sl26=dict(a1=['Richet Zapata', 'UVT', 'Atlético Argentino', 'Valenciano', 'Olimpia', 'Aberastain', 'Bancaria', 'CPC'],
                      mz=['A. Talleres', 'Casa de Italia', 'Impsa', 'San Martín']),
            cnHosts=['UVT', 'A. Talleres', 'Vélez Sarsfield'],
            hist={'Superliga Argentina': [['2025', 'Richet Zapata', 'Valenciano'], ['2024', 'Valenciano', None]],
                  'Campeonato Argentino': [['2026', 'UVT', 'Valenciano']],
                  'Liga de Mendoza': [['Apertura 2026', 'Casa de Italia', 'Palmira']]})

# --- texto do jogo ---
once("'Campeonato Argentino','Nationale 1 Élite'", "'Serie A1 de San Juan','Nationale 1 Élite'", 'leagues-a1')
once("'Liga Regular','Northern Counties','Eastern Counties','South Eastern Counties'];",
     "'Liga Regular','Northern Counties','Eastern Counties','South Eastern Counties','Serie A2 de San Juan','Liga de Mendoza','Liga de Buenos Aires'];", 'leagues')
once("const division=group=>group===0||group===1||group===3||",
     "const division=group=>group===2||group===0||group===1||group===3||", 'division-1')
once("group===44||group===45||group===46?2:3;", "group===44||group===45||group===46||group===47||group===48||group===49?2:3;", 'division-2')
once("league===2?'Campeonato Argentino · 20 clubes · 19 jornadas.'", "league===2?'Serie A1 de San Juan · 12 clubes.'", 'nota-2')
once("várias divisões em Portugal, Espanha, França, Itália, Alemanha, Chile e Inglaterra.",
     "várias divisões em Portugal, Espanha, França, Itália, Alemanha, Chile, Inglaterra e Argentina.", 'setup-texto')
# os 20 clubes argentinos da base v9 mudam de grupo antes de se fazerem os grupos iniciais
once("for(const c of clubs)c.roster=realDb.rosters[c.id]??[];",
     "for(const c of clubs)c.roster=realDb.rosters[c.id]??[];\nfor(const [id,g] of Object.entries(realDb.regroup??{}))clubs[id].group=g;", 'regroup')
every("initialGroups.slice(44)", "initialGroups.slice(44,47)", 2, 'en66-slice')
once("s.ch63mig!==undefined||s.en66mig!==undefined||", "s.ch63mig!==undefined||s.en66mig!==undefined||s.ar69mig!==undefined||", 'academy-check')
once("  try{en66Migrate(s);}catch(e){console.error(e);}\n", "  try{en66Migrate(s);}catch(e){console.error(e);}\n  try{ar69Migrate(s);}catch(e){console.error(e);}\n  try{for(const p of s.players??[])if(p&&Number.isFinite(p.fitness)&&p.fitness<0)p.fitness=60;}catch(e){console.error(e);}\n", 'validate')
# correção: jogo do campeonato antes da fase de abertura (ex.: Serie A1 a 11/09, Clausura do Chile a 18/09) contava o descanso
# a partir de um dia de abertura ainda no futuro → descanso negativo e energia de todos os jogadores abaixo de zero
once("const rest=openingIndex>0?Math.min(55,(day-previous)/calendarDay*12)", "const rest=openingIndex>0&&day>=previous?Math.min(55,(day-previous)/calendarDay*12)", 'descanso-negativo')
every("[0,1,3,4,6,7,10]", "[0,1,2,3,4,6,7,10]", 11, 'paises-tacas')

JS = r"""
// ===== V5.69 · Argentina: San Juan (A1/A2), Mendoza e Buenos Aires com Clausura e Apertura; Superliga; Campeonato Argentino =====
SU56[2]=[2,47,48,49];
const AR69_G=[2,47,48,49],AR69_D=__DATA__,AR69_T=['Clausura','Apertura'];
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===2&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(2)});
}
for(const c of clubs)if(c.country===2&&!travelLocations.has(c.id)&&parentOf.has(c.id)){const l=travelLocations.get(parentOf.get(c.id));if(l)travelLocations.set(c.id,{...l});}
it59Flex=(prev=>function(i){return prev(i)||i===2||(i>=47&&i<=49);})(it59Flex);
function ar69On(s=state){return Array.isArray(s?.groups?.[49]);}
function ar69Active(){return ar69On()&&state.ar69s===state.year;}
function ar69G(g){return AR69_G.includes(g)&&ar69Active();}
function ar69By(n){return clubs.find(c=>c.country===2&&c.name===n)?.id;}
function ar69Dd(t){return calendarFormat.format(t).slice(0,5);}
function ar69DdIso(iso){return ar69Dd(it59D(iso));}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(ar69On(s))s.ar69s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// --- 2 voltas: a 1.ª é o Clausura, a 2.ª o Apertura ---
ld52R=(prev=>function(g){const r=prev(g);return g===2&&ar69Active()?r*2:r;})(ld52R);
leagueSchedule=(prev=>function(g){
  if(g!==2||!ar69Active())return prev(g);
  const teams=groupTeams(g);
  return teams.length>1?fixtures(calendarDraw(state,'liga-2',teams),true,state.year>=(state.alternatingFrom??Infinity)):[];
})(leagueSchedule);
ld52Base=(prev=>function(g,R){
  const L=AR69_D.cal[g];
  if(!L||!ar69Active()||R!==L.length)return prev(g,R);
  return L.map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
function ar69N(g){return ld52R(g)/2;}
function ar69Half(g,round){return round>ar69N(g)?1:0;}
function ar69Lbl(g,half){return AR69_T[half]+' da '+leagues[g];}
function ar69Games(g,half){const n=ar69N(g);return state.games.filter(x=>x.label===leagues[g]&&Number.isInteger(x.round)&&(half?x.round>n:x.round<=n));}
function ar69Table(g,half){return competitionTable(groupTeams(g),ar69Games(g,half));}
function ar69Done(g,half){
  const n=ar69N(g),sch=leagueSchedule(g).slice(half?n:0,half?2*n:n);
  const need=sch.reduce((s,r)=>s+r.length,0);
  return need>0&&ar69Games(g,half).filter(isPlayed).length>=need;
}
function ar69Cur(g){return ld52Played(g)>ar69N(g)?1:0;}
// --- provas no motor de Itália ---
const AR69_TK={};   // chave da fase final de cada torneio → [grupo, metade]
for(const g of AR69_G)for(const h of [0,1]){
  const k='ar'+g+(h?'a':'c'),D=AR69_D.td[g][h];
  AR69_TK[k]=[g,h];IT59_LBL[k]=ar69Lbl(g,h);
  IT59_S[k]=[{name:'Meias-finais',t:'one',D:[D[0]]},{name:'Final',t:'one',D:[D[1]]}];
}
Object.assign(IT59_LBL,{asz1:'Superliga Argentina · Zona 1',asz2:'Superliga Argentina · Zona 2',asz3:'Superliga Argentina · Zona 3',
  asfa:'Superliga Argentina · Fase final A',asfb:'Superliga Argentina · Fase final B',asfn:'Superliga Argentina',
  acn1:'Campeonato Argentino · Zona 1',acn2:'Campeonato Argentino · Zona 2',acn3:'Campeonato Argentino · Zona 3',
  acn4:'Campeonato Argentino · Zona 4',acn5:'Campeonato Argentino · Zona 5',acnk:'Campeonato Argentino'});
const AR69_SZ=['asz1','asz2','asz3'],AR69_SF=['asfa','asfb'],AR69_CZ=['acn1','acn2','acn3','acn4','acn5'];
const AR69_K=new Set([...Object.keys(AR69_TK),...AR69_SZ,...AR69_SF,'asfn',...AR69_CZ,'acnk']);
for(const k of AR69_K)IT59_K[IT59_LBL[k]]=k;
for(const k of AR69_SZ)IT59_ML[k]={D:__SLZ__,home:true,top:2};
for(const k of AR69_SF)IT59_ML[k]={D:['2026-10-19','2026-10-20','2026-10-21'],home:false,top:2};
for(const k of AR69_CZ)IT59_ML[k]={D:['2027-07-05','2027-07-06','2027-07-07'],home:false,top:1};
Object.assign(IT59_S,{
  asfn:[{name:'Meias-finais',t:'one',neutral:true,D:['2026-10-22']},{name:'Final',t:'bo',W:2,H:[1,0,1],D:['2026-11-01','2026-11-04','2026-11-08']}],
  acnk:[{name:'Quartos de final',t:'one',neutral:true,D:['2027-07-08']},{name:'Meias-finais',t:'one',neutral:true,D:['2027-07-09']},
        {name:'Final',t:'one',neutral:true,D:['2027-07-10']}]
});
IT59_ORDER.push(...AR69_SZ,...AR69_SF,'asfn',...Object.keys(AR69_TK),...AR69_CZ,'acnk');
function ar69H(){return state.ar69h??={};}
function ar69NotB(id){return !parentOf.has(id);}
function ar69ML(k,teams,home,first){
  const o={y:state.year,k,teams,start:{},reg:{},rounds:fixtures(teams,home),games:[],r:0,done:false,sh:0};
  // fica definida na véspera (ex.: zonas da Superliga acabam a 18/10, fase final a 19/10): mantém as datas reais
  o.sh=(state.today??0)<it59D(first,o)?0:it59Shift(o,first);return o;
}
function ar69Rank(rows){return [...rows].sort((x,y)=>y.p-x.p||(y.f-y.a)-(x.f-x.a)||y.f-x.f||x.id-y.id);}
// Superliga: 8 primeiros da Serie A1 e 4 primeiros de Mendoza da época anterior, em serpentina por 3 zonas
function ar69Superliga(){
  if(state.ar69sl?.y===state.year)return state.ar69sl;
  const h=ar69H()[state.year-1],G=state.groups;
  const pick=(list,g,n)=>{
    const out=(list??[]).filter(id=>id!=null&&G[g].includes(id)&&ar69NotB(id)).slice(0,n);
    for(const id of [...G[g]].filter(ar69NotB).sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(out.length<n&&!out.includes(id))out.push(id);
    return out;
  };
  const a1=pick(h?.a1??AR69_D.sl26.a1.map(ar69By),2,8),mz=pick(h?.mz??AR69_D.sl26.mz.map(ar69By),48,4);
  const seeds=[a1[0],a1[1],mz[0],a1[2],a1[3],mz[1],a1[4],a1[5],mz[2],a1[6],a1[7],mz[3]].filter(x=>x!=null);
  const zones=[[],[],[]];
  seeds.forEach((id,i)=>{const r=Math.floor(i/3),c=i%3;zones[r%2?2-c:c].push(id);});
  return state.ar69sl={y:state.year,seeds,zones};
}
function ar69Host(list){const ids=list.map(ar69By).filter(id=>id!=null);return ids.length?ids[(state.year-2026)%ids.length]:null;}
function ar69Create(k){
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(AR69_TK[k]){
    const [g,h]=AR69_TK[k];
    if(!ar69Done(g,h))return null;
    const s=ar69Table(g,h).map(r=>r.id).slice(0,4);if(s.length<4)return none();
    const o=it59Make(k,s,[it59Ser(0,0,s[0],s[3],1,4),it59Ser(0,1,s[1],s[2],2,3)]);
    o.sh=it59Shift(o,IT59_S[k][0].D[0]);return it59Put(k,o);
  }
  if(AR69_SZ.includes(k)){
    const z=ar69Superliga().zones[AR69_SZ.indexOf(k)];if(!z||z.length<2)return none();
    const o=ar69ML(k,z,true,IT59_ML[k].D[0]);o.seed=Object.fromEntries(ar69Superliga().seeds.map((id,i)=>[id,i+1]));return it59Put(k,o);
  }
  if(AR69_SF.includes(k)){
    const Z=AR69_SZ.map(it59Get);if(Z.some(o=>!o))return null;if(Z.every(o=>o.none))return none();if(Z.some(o=>!(o.done||o.none)))return null;
    const T=Z.filter(o=>!o.none).map(o=>it59MLTable(o));
    const W=ar69Rank(T.map(t=>t[0]).filter(Boolean)),R=ar69Rank(T.map(t=>t[1]).filter(Boolean)),B=ar69Rank(T.map(t=>t[2]).filter(Boolean)).slice(0,2);
    const q=[...W,...R,...B].map(r=>r.id);if(q.length<8)return none();
    state.ar69q={y:state.year,q,host:q[0]};
    const t=k==='asfa'?[q[0],q[3],q[4],q[7]]:[q[1],q[2],q[5],q[6]];
    const o=ar69ML(k,t,false,IT59_ML[k].D[0]);o.host=q[0];o.seed=Object.fromEntries(q.map((id,i)=>[id,i+1]));return it59Put(k,o);
  }
  if(k==='asfn'){
    const A=it59Get('asfa'),B=it59Get('asfb');if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
    const a=it59MLTable(A).map(r=>r.id),b=it59MLTable(B).map(r=>r.id),q=state.ar69q?.q??[...a,...b];
    const o=it59Make(k,q,[]);
    o.st[0]=[it59Ser(0,0,a[0],b[1],o.seed[a[0]],o.seed[b[1]]),it59Ser(0,1,b[0],a[1],o.seed[b[0]],o.seed[a[1]])];
    o.lab=Object.fromEntries([[a[0],'1.º A · '],[a[1],'2.º A · '],[b[0],'1.º B · '],[b[1],'2.º B · ']]);
    o.host=A.host;o.sh=Math.max(A.sh??0,B.sh??0);return it59Put(k,o);
  }
  if(AR69_CZ.includes(k)){
    const G=state.groups;
    if(AR69_G.some(g=>!ar69Done(g,1)))return null;
    if(!(state.ar69cn?.y===state.year)){
      const top=(g,n)=>table(g).map(r=>r.id).filter(ar69NotB).slice(0,n);
      const t=[...top(2,10),...top(48,5),...top(49,5)].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b);
      const zones=[[],[],[],[],[]];
      t.forEach((id,i)=>{const r=Math.floor(i/5),c=i%5;zones[r%2?4-c:c].push(id);});
      state.ar69cn={y:state.year,zones,host:ar69Host(AR69_D.cnHosts)};
    }
    const z=state.ar69cn.zones[AR69_CZ.indexOf(k)];if(!z||z.length<2)return none();
    const o=ar69ML(k,z,false,IT59_ML[k].D[0]);o.host=state.ar69cn.host;return it59Put(k,o);
  }
  if(k==='acnk'){
    const Z=AR69_CZ.map(it59Get);if(Z.some(o=>!o))return null;if(Z.every(o=>o.none))return none();if(Z.some(o=>!(o.done||o.none)))return null;
    const T=Z.filter(o=>!o.none).map(o=>it59MLTable(o));
    const W=ar69Rank(T.map(t=>t[0]).filter(Boolean)),R=ar69Rank(T.map(t=>t[1]).filter(Boolean)).slice(0,3);
    const q=[...W,...R].map(r=>r.id);if(q.length<8)return none();
    const o=it59Make(k,q,[0,1,2,3].map(i=>it59Ser(0,i,q[i],q[7-i],i+1,8-i)));
    o.host=state.ar69cn?.host??q[0];o.sh=Math.max(...Z.map(z=>z.sh??0));return it59Put(k,o);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!AR69_K.has(k))return prev(k);
  if(!ar69Active())return null;
  try{return ar69Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
function ar69Done2(){if(!ar69Active())return true;for(const k of AR69_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&ar69Done2();})(it59Done);
function ar69Parts(o){return o?.seeds??o?.teams??[];}
it59Near=(prev=>function(o){
  if(o&&AR69_K.has(o.k))return clubs[state.team]?.country===2||ar69Parts(o).includes(state.team);
  return prev(o);
})(it59Near);
// zonas, fase final e Campeonato Argentino: no pavilhão do clube-sede
gameVenue=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(game?.neutral&&AR69_K.has(k)){
    const host=it59Get(k)?.host;if(host!=null){const loc=travelLocations.get(host),arena=clubArenas.get(host);
      if(loc)return {...loc,name:arena?.name??('Pavilhão '+club(host)),capacity:arena?.capacity??null};}
  }
  return prev(game);
})(gameVenue);
// os jogos destas provas tiram os jogos do campeonato desse dia
const AR69T={st:null,key:'',m:new Map()};
function ar69TeamDays(team){
  if(!ar69Active())return null;
  const key=state.year+'|'+[...AR69_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??o.r??0):'-';}).join(',');
  if(AR69T.st!==state||AR69T.key!==key){
    AR69T.st=state;AR69T.key=key;AR69T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!AR69T.m.has(id))AR69T.m.set(id,new Set());AR69T.m.get(id).add(d);};
    for(const k of AR69_K){
      const o=it59Get(k);if(!o||o.none)continue;
      for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}
      if(IT59_ML[k]&&!o.done)for(let r=o.r;r<o.rounds.length;r++)for(const f of it59MLFix(k,o,r)){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
    }
    for(const f of it59Pending())if(AR69_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return AR69T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:ar69TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// castigos: a fase final do torneio conta para a liga; zonas e final da Superliga/Argentino são a mesma prova
function ar69BanLabel(label){
  const k=IT59_K[label];if(!k||!AR69_K.has(k))return label;
  if(AR69_TK[k])return leagues[AR69_TK[k][0]];
  return k[1]==='s'?IT59_LBL.asfn:IT59_LBL.acnk;
}
banPlayer=(prev=>function(p,label){return prev(p,ar69BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,ar69BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,ar69BanLabel(label),day);})(kickoffBans);
// --- troféus: campeão de cada torneio na final; Superliga e Campeonato Argentino ---
trophyFor=(prev=>function(game){
  if(game&&AR69_G.includes(leagues.indexOf(game.label))&&ar69Active())return null;
  const k=IT59_K[game?.label];
  if(!k||!AR69_K.has(k))return prev(game);
  if(!AR69_TK[k]&&k!=='asfn'&&k!=='acnk')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:IT59_LBL[k],kind:AR69_TK[k]?'league':'cup'};
})(trophyFor);
// valor dos títulos na reputação do treinador: torneio = liga dessa divisão; Superliga = 1.ª divisão; Argentino = prova nacional
rp68TitleValue=(prev=>function(t){
  const m=/^(Clausura|Apertura) da (.+)$/.exec(t??'');
  if(m){const g=leagues.indexOf(m[2]);if(g>=0)return division(g)===1?RP68.div1:RP68.divN;}
  if(t===IT59_LBL.asfn)return RP68.div1;
  if(t===IT59_LBL.acnk)return RP68.intl;
  return prev(t);
})(rp68TitleValue);
coachSeasonSummary=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{
    if(!ar69Active()||!r||!Array.isArray(r.titles))return r;
    const names=AR69_G.map(g=>leagues[g]);
    r.titles=r.titles.filter(t=>!names.includes(t));
    for(const k of Object.keys(AR69_TK)){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      const last=o.games.at(-1);
      if(last&&coachAt(state.year,coachMatchSlot(last))===o.champion&&!r.titles.includes(IT59_LBL[k]))r.titles.push(IT59_LBL[k]);
    }
  }catch(e){console.error(e);}
  return r;
})(coachSeasonSummary);
// --- histórico: uma linha por torneio; Superliga e Argentino pelo ano em que se jogam ---
function ar69Hist(k,o){
  try{
    const out=state.compHistory??=[],L=IT59_LBL[k];
    if(o.champion==null||out.some(h=>h.year===state.year&&h.label===L))return;
    let third=null;
    const semi=o.st[o.st.length-2];
    if(semi){const ls=semi.map(s=>s.l).filter(x=>x!=null);third=ls.sort((x,y)=>(o.seed?.[x]??99)-(o.seed?.[y]??99))[0]??null;}
    out.push({year:state.year,kind:AR69_TK[k]?'league':'cup',label:L,podium:[o.champion,o.finalist,third].filter(x=>x!=null)});
  }catch(e){console.error(e);}
}
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!ar69Active())return;
    const y=state.year,names=AR69_G.map(g=>leagues[g]);
    state.compHistory=(state.compHistory??[]).filter(h=>!(h.year===y&&names.includes(h.label)));
    for(const k of [...Object.keys(AR69_TK),'asfn','acnk']){const o=it59Get(k);if(o&&!o.none)ar69Hist(k,o);}
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    // só épocas jogadas com o formato novo (na época de transição das gravações antigas a Superliga seguinte usa a ordem real de 2026)
    if(ar69On()&&ar69Active()){
      const H=ar69H(),sl=it59Get('asfn');
      H[state.year]={a1:table(2).map(r=>r.id),mz:table(48).map(r=>r.id),ba:table(49).map(r=>r.id),sl:sl&&sl.champion!=null?[sl.champion,sl.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
compHistoryView=(prev=>function(label,kind){
  const g=leagues.indexOf(label),k=IT59_K[label];
  const cell=id=>id==null?'<td>—</td>':'<td>'+crestBadge(id,22)+' '+esc(club(id))+'</td>';
  const named=n=>{if(!n)return '<td>—</td>';const id=ar69By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  const before=list=>list?.length?'<section class="fx-month"><header><span>Antes do jogo</span><small>Títulos reais recentes</small></header><div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Torneio</th><th>🏆 Vencedor</th><th>Finalista vencido</th></tr></thead><tbody>'+
    list.map(([y,c,f])=>'<tr><td>'+esc(y)+'</td>'+named(c)+named(f)+'</tr>').join('')+'</tbody></table></div></section>':'';
  try{
    if(AR69_G.includes(g)&&ar69On()){
      const L=[ar69Lbl(g,0),ar69Lbl(g,1)];
      const rows=(state.compHistory??[]).filter(h=>h.label===label||L.includes(h.label)).map(h=>({h,half:L.indexOf(h.label)})).sort((a,b)=>b.h.year-a.h.year||b.half-a.half);
      const name=x=>x.half<0?x.h.year+'/'+String(x.h.year+1).slice(-2):AR69_T[x.half]+' '+(x.h.year+x.half);
      return '<section class="fx-month"><header><span>Histórico · '+esc(label)+'</span><small>'+rows.length+(rows.length===1?' torneio registado':' torneios registados')+'</small></header>'+
        (rows.length?'<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Torneio</th><th>🏆 Campeão</th><th>Finalista</th><th>3.º</th></tr></thead><tbody>'+
          rows.map(x=>'<tr><td>'+name(x)+'</td>'+[0,1,2].map(i=>cell(x.h.podium[i])).join('')+'</tr>').join('')+'</tbody></table></div>':
          '<p class="fx-empty">Ainda sem histórico. O primeiro registo entra quando acabar a final do Clausura.</p>')+'</section>'+before(AR69_D.hist[label]);
    }
    if(k==='asfn'||k==='acnk'){
      const off=k==='acnk'?1:0;
      const rows=(state.compHistory??[]).filter(h=>h.label===label).sort((a,b)=>b.year-a.year);
      return '<section class="fx-month"><header><span>Histórico · '+esc(label)+'</span><small>'+rows.length+(rows.length===1?' edição registada':' edições registadas')+'</small></header>'+
        (rows.length?'<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Ano</th><th>🏆 Vencedor</th><th>Finalista vencido</th></tr></thead><tbody>'+
          rows.map(h=>'<tr><td>'+(h.year+off)+'</td>'+[0,1].map(i=>cell(h.podium[i])).join('')+'</tr>').join('')+'</tbody></table></div>':
          '<p class="fx-empty">Ainda sem histórico. O primeiro registo entra quando acabar a final.</p>')+'</section>'+before(AR69_D.hist[label]);
    }
  }catch(e){console.error(e);}
  return prev(label,kind);
})(compHistoryView);
// --- notícias ---
function ar69TxtList(ids){return ids.map(id=>club(id)).join(', ');}
function ar69CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=ar69Parts(o).includes(me);
  if(AR69_TK[k]){
    const [g,h]=AR69_TK[k],s=o.st[0];
    it59News(k,o,IT59_LBL[k]+': meias-finais definidas','Acabou a fase regular do '+AR69_T[h]+'. Meias-finais num só jogo, em casa do mais bem classificado, a '+ar69DdIso(IT59_S[k][0].D[0])+': '+
      s.map(x=>club(x.a)+' – '+club(x.b)).join(' e ')+'. Final a '+ar69DdIso(IT59_S[k][1].D[0])+'.',mine);
    return;
  }
  if(k==='asz1'){
    const z=ar69Superliga().zones;
    it59News(k,o,'Superliga Argentina: zonas definidas','Os 8 primeiros da Serie A1 e os 4 primeiros de Mendoza da época passada. '+z.map((t,i)=>'Zona '+(i+1)+': '+ar69TxtList(t)).join('. ')+
      '. Duas voltas aos domingos a partir de '+ar69DdIso(IT59_ML.asz1.D[0])+'; os dois primeiros de cada zona e os dois melhores terceiros vão à fase final.',z.flat().includes(me));
    return;
  }
  if(k==='asfa'){
    const B=it59Get('asfb'),city=travelLocations.get(o.host)?.city??club(o.host),all=[...o.teams,...(B?.teams??[])];
    it59News(k,o,'Superliga Argentina: fase final em '+city,'Fase final no pavilhão '+jrDo(o.host)+'. Zona A: '+ar69TxtList(o.teams)+'. Zona B: '+ar69TxtList(B?.teams??[])+
      '. Meias-finais a '+ar69DdIso(IT59_S.asfn[0].D[0])+' e final à melhor de 3 a partir de '+ar69DdIso(IT59_S.asfn[1].D[0])+'.',all.includes(me));
    return;
  }
  if(k==='acn1'){
    const z=state.ar69cn?.zones??[],city=travelLocations.get(o.host)?.city??club(o.host);
    it59News(k,o,'Campeonato Argentino: semana em '+city,'De '+ar69DdIso(IT59_ML.acn1.D[0])+' a '+ar69DdIso(IT59_S.acnk[2].D[0])+', no pavilhão '+jrDo(o.host)+'. 10 clubes de San Juan, 5 de Mendoza e 5 de Buenos Aires. '+
      z.map((t,i)=>'Zona '+(i+1)+': '+ar69TxtList(t)).join('. ')+'. Os 5 vencedores e os 3 melhores segundos vão aos quartos de final.',z.flat().includes(me));
    return;
  }
  if(k==='acnk'){
    it59News(k,o,'Campeonato Argentino: quartos de final','Quartos de final a '+ar69DdIso(IT59_S.acnk[0].D[0])+': '+o.st[0].map(x=>club(x.a)+' – '+club(x.b)).join(', ')+'. Meias-finais e final nos dois dias seguintes.',mine);
  }
}
function ar69SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,last=s.st===IT59_S[k].length-1,L=IT59_LBL[k];
  if(s.w==null){
    if(sp.t!=='bo')return;
    const f=it59Next(k,s);if(!f)return;
    const my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
    it59News(k,o,L+': '+(my===op?'final empatada '+my+'–'+op:my>op?club(me)+' lidera a final por '+my+'–'+op:club(me)+' perde a final por '+my+'–'+op),
      'Final à melhor de 3 frente '+jrAo(opp)+'. Próximo jogo a '+ar69Dd(it59FixDay(f))+', '+(f.home===me?'em casa':'fora')+'.',true);
    return;
  }
  const won=s.w===me;let subj,text;
  if(won&&last){
    subj=club(me)+(AR69_TK[k]?' é campeão do '+L+'!':k==='asfn'?' ganha a Superliga Argentina!':' é campeão argentino!');
    text='Venceu '+jrO(opp)+(sp.t==='bo'?' na final à melhor de 3 ('+(s.a===me?s.wa:s.wb)+'–'+(s.a===me?s.wb:s.wa)+').':' na final.');
  }else if(won){subj=club(me)+' passa '+(sp.name==='Meias-finais'?'as meias-finais':'os '+sp.name.toLowerCase())+' ('+L+')';text='Afastou '+jrO(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.'+(last?' Fica em 2.º lugar.':'');}
  it59News(k,o,subj,text,true);
}
function ar69EndNews(k,o){
  if(!o||o.none)return;
  if(AR69_TK[k]||k==='asfn'||k==='acnk')ar69Hist(k,o);
  if(o.champion==null||o.champion===state.team)return;
  if(AR69_TK[k])it59News(k,o,club(o.champion)+' é campeão do '+IT59_LBL[k],jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.',o.finalist===state.team);
  else if(k==='asfn')it59News(k,o,club(o.champion)+' ganha a Superliga Argentina',jrO(o.champion,true)+' venceu a final à melhor de 3 '+jrAo(o.finalist)+'.',o.finalist===state.team);
  else if(k==='acnk')it59News(k,o,club(o.champion)+' é campeão argentino',jrO(o.champion,true)+' venceu a final do Campeonato Argentino '+jrAo(o.finalist)+'.',o.finalist===state.team);
}
it59SerNews=(prev=>function(k,o,s){if(AR69_K.has(k))return ar69SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(AR69_K.has(k))return ar69CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(AR69_K.has(k))return ar69EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- classificação: Clausura · Apertura · Tabela do ano, com as meias e a final de cada torneio ---
const AR69V={g:null,t:null};
es56Note=(prev=>function(g){
  if(!AR69_G.includes(g)||!ar69On())return prev(g);
  if(!ar69Active())return 'Esta época mantém o formato antigo. O Clausura, o Apertura e as ligas de San Juan, Mendoza e Buenos Aires começam na próxima época.';
  if(g===2)return 'Tabela do ano (Clausura + Apertura). Os 2 últimos descem à Serie A2; os 8 primeiros jogam a Superliga da próxima época.';
  if(g===47)return 'Tabela do ano (Clausura + Apertura). Sobem à Serie A1 os 2 primeiros (as equipas B não sobem para a divisão da principal).';
  if(g===48)return 'Tabela do ano (Clausura + Apertura). Os 4 primeiros jogam a Superliga da próxima época; os 5 primeiros vão ao Campeonato Argentino.';
  return 'Tabela do ano (Clausura + Apertura). Os 5 primeiros vão ao Campeonato Argentino.';
})(es56Note);
es56Zones=(prev=>function(g){
  if(!AR69_G.includes(g)||!ar69Active())return prev(g);
  if(g===2)return (i,n)=>i>=n-2?'z-down':i<8?'z-po':'';
  if(g===47){const rows=table(47).map(r=>r.id),ok=rows.filter(ar69Up).slice(0,2);return (i)=>ok.includes(rows[i])?'z-top':'';}
  if(g===48)return (i)=>i<4?'z-po':'';
  return (i)=>i<5?'z-po':'';
})(es56Zones);
function ar69Note(g,half){
  const y=state.year,d=ar69N(g),D=AR69_D.td[g][half];
  return AR69_T[half]+' '+(y+half)+': jornadas '+(half?(d+1)+' a '+(2*d):'1 a '+d)+'. Os 4 primeiros jogam as meias-finais ('+ar69DdIso(D[0])+') e a final ('+ar69DdIso(D[1])+'), num só jogo.';
}
standings=(prev=>function(){
  const out=prev();
  if(!ar69G(league)||compView==='hist')return out;
  try{
    const g=league,cur=ar69Cur(g),tab=AR69V.g===g&&AR69V.t!=null?AR69V.t:cur;
    const names=['Clausura '+state.year,'Apertura '+(state.year+1),'Tabela do ano'];
    const rows=tab===2?table(g):ar69Table(g,tab);
    const sw='<div class="fx-switch" data-nolink>'+names.map((n,i)=>'<button data-ar69="'+i+'"'+(i===tab?' class="on" aria-pressed="true"':'')+'>'+n+'</button>').join('')+'</div>';
    const sec='<section class="fx-month"><header><span>Classificação</span><small>'+esc(tab===2?es56Note(g):ar69Note(g,tab))+'</small></header>'+sw+
      fxTable(rows,{zones:tab===2?es56Zones(g):(i)=>i<4&&rows[0]?.j>0?'z-po':''})+'</section>';
    const a=out.indexOf('<section class="fx-month"><header><span>Classificação</span>'),b=out.indexOf('<section class="fx-month"><header><span>Jornadas</span>');
    if(a<0||b<a)return out;
    const h=tab===2?cur:tab,k='ar'+g+(h?'a':'c');
    const br=it59BracketSection(k,'Meias-finais e final · '+AR69_T[h],'Num só jogo, em casa do mais bem classificado. Empate: prolongamento e penáltis.','Ficam definidas quando acabar a fase regular do '+AR69_T[h]+'.');
    return out.slice(0,a)+sec+br+out.slice(b);
  }catch(e){console.error(e);return out;}
})(standings);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-ar69]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  AR69V.g=league;AR69V.t=Number(b.dataset.ar69);render();
},true);
resultTabs=(prev=>function(scope,entries,...a){
  const m=/^liga-(\d+)$/.exec(scope),g=m?Number(m[1]):-1;
  if(!ar69G(g)||!Array.isArray(entries))return prev(scope,entries,...a);
  const n=ar69N(g);
  return prev(scope,entries.map((e,i)=>({...e,label:(i<n?'Clausura · J':'Apertura · J')+(i<n?i+1:i-n+1)})),...a);
})(resultTabs);
fxStage=(prev=>function(g){
  const grp=leagues.indexOf(g?.label);
  if(g?.stage||!ar69G(grp)||!Number.isInteger(g.round))return prev(g);
  const n=ar69N(grp);return g.round>n?'Apertura · J'+(g.round-n):'Clausura · J'+g.round;
})(fxStage);
// --- Taças › Argentina: Superliga e Campeonato Argentino ---
const AR69_TXT={'Superliga Argentina':'Os 8 primeiros da Serie A1 de San Juan e os 4 primeiros de Mendoza da época anterior. 3 zonas de 4 a duas voltas (domingos, setembro e outubro); os dois primeiros de cada zona e os dois melhores terceiros vão à fase final numa sede: 2 zonas de 4, meias-finais e final à melhor de 3 (jogos 1 e 3 em casa do mais bem classificado).',
  'Campeonato Argentino':'Uma semana numa sede, no fim da época: 10 clubes de San Juan, 5 de Mendoza e 5 de Buenos Aires (os primeiros da tabela do ano), 5 zonas de 4, depois quartos de final (os 5 vencedores e os 3 melhores segundos), meias-finais e final.'};
countryCups=(prev=>function(country){
  if(country!==2||!ar69On())return prev(country);
  return ['Superliga Argentina','Campeonato Argentino'].map(l=>({rule:{label:l,title:AR69_TXT[l],country:2},cup:null,intro:''}));
})(countryCups);
function ar69Page(){
  const list=countryCups(2);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick];
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,2,3,4,6,7,10].map(id=>option(id,countries[id],2)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Argentina · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get(k);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  let secs;
  if(k==='asfn'){
    const host=it59Get('asfa')?.host,city=host!=null?(travelLocations.get(host)?.city??club(host)):null;
    secs=AR69_SZ.map((z,i)=>it59MLSection(z,'Zona '+(i+1),'Duas voltas, domingos de '+ar69DdIso(IT59_ML[z].D[0])+' a '+ar69DdIso(IT59_ML[z].D.at(-1))+'. Os 2 primeiros e os 2 melhores terceiros vão à fase final.','As zonas ficam definidas no início da época.')).join('')+
      AR69_SF.map((z,i)=>it59MLSection(z,'Fase final · Zona '+(i?'B':'A'),(city?'Em '+city+'. ':'')+'Uma volta, '+ar69DdIso(IT59_ML[z].D[0])+' a '+ar69DdIso(IT59_ML[z].D.at(-1))+'. Os 2 primeiros vão às meias-finais.','Fica definida quando acabarem as zonas.')).join('')+
      it59BracketSection('asfn','Meias-finais e final','Meias-finais a '+ar69DdIso(IT59_S.asfn[0].D[0])+' na sede; final à melhor de 3 ('+IT59_S.asfn[1].D.map(ar69DdIso).join(', ')+'), jogos 1 e 3 em casa do mais bem classificado.','Fica definido depois da fase final.');
  }else{
    const host=state.ar69cn?.y===state.year?state.ar69cn.host:null,city=host!=null?(travelLocations.get(host)?.city??club(host)):null;
    secs=AR69_CZ.map((z,i)=>it59MLSection(z,'Zona '+(i+1),(city?'Em '+city+'. ':'')+'Uma volta, '+ar69DdIso(IT59_ML[z].D[0])+' a '+ar69DdIso(IT59_ML[z].D.at(-1))+'. O 1.º vai aos quartos de final (e os 3 melhores segundos).','As zonas ficam definidas quando acabarem as ligas.')).join('')+
      it59BracketSection('acnk','Quartos, meias-finais e final','Quartos '+ar69DdIso(IT59_S.acnk[0].D[0])+', meias-finais '+ar69DdIso(IT59_S.acnk[1].D[0])+', final '+ar69DdIso(IT59_S.acnk[2].D[0])+'. Empate: prolongamento e penáltis.','Fica definido depois das zonas.');
  }
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(AR69_TXT[cupPick])+'</p>'+secs;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==2||compView==='hist')return prev();
  if(!ar69Active())return compSwitch()+compHero('Superliga Argentina','Taças · Argentina','')+'<section class="fx-month"><header><span>Superliga e Campeonato Argentino</span></header><p class="fx-empty">Estas competições entram no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+ar69Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- South American Club Championship: a Argentina entra pela Superliga e pelo Campeonato Argentino ---
function ar69Am(s){
  const G=s.groups,h=s.ar69h?.[s.year]??s.ar69h?.[s.year-1],sl=h?.sl??[];
  const cn=(s.compHistory??[]).filter(x=>x.label==='Campeonato Argentino'&&x.year>=s.year-1).sort((a,b)=>b.year-a.year)[0]?.podium??[];
  const base=[...G[2],...G[48],...G[49]].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b);
  return [...new Set([...sl,...cn,...(h?.a1??[]),...base])].filter(id=>id!=null&&ar69NotB(id));
}
rankedLeague=(prev=>function(s,group,ranks){
  if(group!==2||!ar69On(s))return prev(s,group,ranks);
  return ranks?.[2]??ar69Am(s);
})(rankedLeague);
initializeClubCups=(prev=>function(s,ranks,...a){
  try{if(ranks&&ar69On(s)){ranks=Array.isArray(ranks)?ranks.slice():{...ranks};ranks[2]=ar69Am(s);}}catch(e){console.error(e);}
  return prev(s,ranks,...a);
})(initializeClubCups);
// --- fim da época: San Juan sobe e desce; época antiga → grupos novos ---
function ar69Up(id){return !parentOf.has(id)||!state.groups[2].includes(parentOf.get(id));}
function ar69Season(groups){
  if(!ar69On())return groups;
  try{
    if(!ar69Active()){
      // época no formato antigo: os clubes argentinos passam às ligas novas
      const all=new Set(AR69_G.flatMap(g=>groups[g]));
      for(const g of AR69_G)groups[g]=initialGroups[g].filter(id=>all.has(id));
      const left=[...all].filter(id=>!AR69_G.some(g=>groups[g].includes(id)));
      for(const id of left)(groups[clubs[id].group]??groups[47]).push(id);
      return groups;
    }
    const r1=table(2).map(r=>r.id),r2=table(47).map(r=>r.id);
    const up=r2.filter(id=>!parentOf.has(id)||!r1.slice(0,-2).includes(parentOf.get(id))).slice(0,2),down=r1.slice(-up.length);
    if(!up.length)return groups;
    groups[2]=groups[2].filter(id=>!down.includes(id)).concat(up);
    groups[47]=groups[47].filter(id=>!up.includes(id)).concat(down);
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return ar69Season(prev());})(nextPortugueseGroups);
// --- gravações antigas: entram os clubes novos (época atual com o formato antigo) ---
function ar69Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==47)return;
  const newIds=AR69_G.flatMap(g=>initialGroups[g]).filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  // até ao fim da época: os 3 novos da A1 jogam com os da A2
  s.groups.push([...initialGroups[2],...initialGroups[47]].filter(id=>newIds.includes(id)),initialGroups[48].filter(id=>newIds.includes(id)),initialGroups[49].filter(id=>newIds.includes(id)));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  // o antigo «Campeonato Argentino» passa a chamar-se Serie A1 de San Juan (os títulos antigos ficam com o nome antigo)
  const OLD='Campeonato Argentino',NEW=leagues[2],fix=g=>{if(g&&g.label===OLD)g.label=NEW;};
  for(const list of [s.games,s.playedMatches,s.latest])if(Array.isArray(list))list.forEach(fix);
  fix(s.match);fix(s.live);
  for(const p of s.players)if(p?.competitionBans&&Object.hasOwn(p.competitionBans,OLD)){p.competitionBans[NEW]=p.competitionBans[OLD];delete p.competitionBans[OLD];}
  s.ar69mig=year;
}
"""
JS = (JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)).replace('__LOC__', json.dumps(LOC, ensure_ascii=False))
      .replace('__SLZ__', json.dumps(SL_Z)))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
# quadros das finais: clube sem emblema (círculo com as iniciais) não pode esticar e cortar o nome
once("</style>\n</head>", ".po54-r .crest-fallback{flex:none}\n</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.69 aplicado: Argentina —", len(AR['clubes']), "clubes novos; Clausura", A1[0], "…", A1[10], "; Apertura", A1[11], "…", A1[-1])
