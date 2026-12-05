"""V5.61 · França: Nationale 2, Nationale 3, Coupe de France e Supercoupe (prévia `versoes/previa_franca.html` aprovada pelo
utilizador a 05/12/2026, «Aprovo tudo»).
Dados: Rolskanet (rolskanet.fr, «compétitions Rink Hockey» 2026/27) → `base/franca/` → `ferramentas/franca_dados.py`
→ `base/franca/franca.json` → `ferramentas/build_db.py` (56 clubes novos no fim da lista, grupos 35–40; 600 jogadores; emblemas do
site em `base/emblemas/`; a N1 Élite fica com os plantéis da base v9 + 1 jogador novo das fichas). Os 18 árbitros franceses da base ficam.
- Nationale 1 Élite (grupo 3, 12 equipas, 22 jornadas reais): sem play-off, o 1.º é campeão de França; 11.º e 12.º descem à N2.
- Nationale 2 (grupo 35, 12 equipas, 22 jornadas reais 03/10–22/05): 1.º e 2.º sobem; 11.º e 12.º descem à N3, para o grupo
  regional mais perto. Sem equipas B (regra da federação).
- Nationale 3 (grupos 36–40: Pays de la Loire, Bretagne, Sud-Est, Nouvelle-Aquitaine, HDF/Île-de-France com 26 sábados estimados).
  Fase final (27–30/05, estimada, na Nouvelle-Aquitaine): o 1.º de cada região (o grupo HDF/IDF manda o melhor de cada uma das duas
  regiões, pela latitude 49,5) → 2 poules de 3 (HDF e IDF separados), todos contra todos num só jogo, final entre os 1.ºs.
  Sobem à N2 os 2 melhores da fase final que possam subir (equipas B e C nunca); se faltar, a melhor equipa principal da fase regular.
  Sem descidas.
- Coupe de France (`cdf`): N1 + N2 + equipas principais da N3. 2026/27 com o quadro real (1.ª pré-eliminatória 26/09, 2.ª 11/11,
  16 avos 28/11 com 5 clubes da N1; os outros 7 entram nos oitavos). Épocas seguintes: os 7 primeiros da N1 anterior nos oitavos,
  os outros 5 nos 16 avos; N2 e N3 pelas pré-eliminatórias por proximidade, jogo único em casa da divisão mais baixa. Oitavos
  (16/01, 30/01) e quartos (20/02, 27/03) a duas mãos, prolongamento e penáltis na 2.ª mão; Final Four neutra 24–25/04.
- Supercoupe de France (`sf`, nova): Final Four neutra 21–22/11; campeão da N1 + vencedor da Coupe + seguintes da N1 até 4.
  2026/27: SCRA Saint-Omer × CS Noisy Le Grand e La Vendéenne × Dinan Quévert HC.
- Motor: o mesmo das provas de Itália (`IT59_*`, patch v559), com chaves novas; a Coupe de France antiga (`state.frenchCup`) fica vazia
  (`fr61`) para a validação das gravações continuar igual. Jogos do campeonato no dia da taça de uma equipa passam para o dia livre
  seguinte (`ld53TeamDays` embrulhado).
- Gravações antigas recebem os clubes novos (`fr61Migrate`); a taça nova começa na época seguinte."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

FR = json.loads((ROOT / 'base' / 'franca' / 'franca.json').read_text(encoding="utf-8"))
NAMES = {'N2': 'Nationale 2', 'N3 · Pays de la Loire': 'Nationale 3 · Pays de la Loire', 'N3 · Bretagne': 'Nationale 3 · Bretagne',
         'N3 · Sud-Est': 'Nationale 3 · Sud-Est', 'N3 · Nouvelle-Aquitaine': 'Nationale 3 · Nouvelle-Aquitaine',
         'N3 · HDF/Île-de-France': 'Nationale 3 · HDF/Île-de-France'}
cal = {}
for k, v in FR['datas'].items():
    if k == 'N1': continue                       # a N1 Élite já tem as datas reais em base/calendario_ligas.json
    cal[NAMES[k]] = {'jornadas': {str(i + 1): d for i, d in enumerate(v)}, 'total': len(v)}
if len(cal) != 6: raise SystemExit('datas em falta')
loc, coaches, seen = [], {}, set()
for c in FR['clubes']:
    if c['lat'] is None: raise SystemExit('sem coordenadas: ' + c['nome'])
    loc.append([c['nome'], c['cidade'], round(c['lat'], 5), round(c['lng'], 5)])
    n = (c.get('treinador') or '').strip()
    if n and ' ' in n and n not in seen:
        seen.add(n); first, last = n.split(' ', 1)
        coaches[c['nome']] = {'first': first, 'last': last, 'nationality': 'França', 'titles': []}
# quadro real da Coupe de France 2026/27: todos os clubes têm de existir
names = {c['nome'] for c in FR['clubes']} | {c['nome'] for c in FR['n1']}
REAL = ['Biarritz Olympique', 'RS Gujan-Mestras', 'AL Saint-Sébastien', 'ALC Bouguenais', 'LGRH La Garnache', 'ASTA Nantes',
        'RC Sevran', 'RSC Wasquehal', 'US Châteaugiron', 'RAC Saint-Brieuc', 'Tourcoing RH', 'SC Briard', 'SA Gazinet-Cestas',
        'ROC Vaulx-en-Velin', 'RH Gleizé', 'US Avon', 'HC Linas-Montlhéry', 'US Villejuif', 'SPRS Ploufragan', 'CO Pacé',
        'RHPB Plonéour', 'Quintin RC', 'PA Créhen', 'RHC Lyon', 'SA Mérignac', 'Nantes ARH', 'HC Voiron', 'HR Aix-les-Bains',
        'SCRA Saint-Omer', 'Dinan Quévert HC', 'La Vendéenne', 'US Coutras', 'CS Noisy Le Grand', 'CP Roubaix', 'Poiré Roller']
miss = [n for n in REAL if n not in names]
if miss: raise SystemExit('clubes do quadro real em falta: ' + ', '.join(miss))

# --- texto do jogo ---
NEWL = list(NAMES.values())
once("'Serie B · Girone E','Serie B · Girone F'];",
     "'Serie B · Girone E','Serie B · Girone F'," + ",".join("'" + n + "'" for n in NEWL) + "];", 'leagues')
once("const division=group=>group===0||group===1||group===4?1:second.includes(group)||group===23||group===24||group===27||group===28?2:3;",
     "const division=group=>group===0||group===1||group===3||group===4?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35?2:3;", 'division')
once("return clubs[id].country<=1||clubs[id].country===4?division(group):1;",
     "return clubs[id].country<=1||clubs[id].country===3||clubs[id].country===4?division(group):1;", 'clubTier')
once("const movement=clubs[state.team].country<=1||clubs[state.team].country===4?Math.sign",
     "const movement=clubs[state.team].country<=1||clubs[state.team].country===3||clubs[state.team].country===4?Math.sign", 'movement')
once("(clubs[s.team].country<=1||clubs[s.team].country===4)&&", "(clubs[s.team].country<=1||clubs[s.team].country===3||clubs[s.team].country===4)&&", 'survival')
once("const status=c.country<=1||c.country===4?(tier===1?", "const status=c.country<=1||c.country===3||c.country===4?(tier===1?", 'status')
once("clubs[team]?.country<=1||clubs[team]?.country===4?clubTier", "clubs[team]?.country<=1||clubs[team]?.country===3||clubs[team]?.country===4?clubTier", 'trTier')
once("(clubs[buyer].country<=1||clubs[buyer].country===4)&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier",
     "(clubs[buyer].country<=1||clubs[buyer].country===3||clubs[buyer].country===4)&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier", 'block-desce')
once("const movesDown=(clubs[buyer].country<=1||clubs[buyer].country===4)&&seller!==freeAgent",
     "const movesDown=(clubs[buyer].country<=1||clubs[buyer].country===3||clubs[buyer].country===4)&&seller!==freeAgent", 'movesDown')
once("(clubs[state.team].country<=1||clubs[state.team].country===4?' · '+leagues[teamGroup()]:'')",
     "(clubs[state.team].country<=1||clubs[state.team].country===3||clubs[state.team].country===4?' · '+leagues[teamGroup()]:'')", 'identity')
once("três divisões em Portugal, Espanha e Itália.", "três divisões em Portugal, Espanha, França e Itália.", 'setup-texto')
once("(s.es56mig!==undefined||s.it59mig!==undefined||(i>=playerCount?",
     "(s.es56mig!==undefined||s.it59mig!==undefined||s.fr61mig!==undefined||(i>=playerCount?", 'academy-check')
# migração de Itália: só os grupos de Itália (a França tem a sua)
once("const newIds=initialGroups.slice(27).flat().filter(id=>!s.groups.some(g=>g.includes(id)));",
     "const newIds=initialGroups.slice(27,35).flat().filter(id=>!s.groups.some(g=>g.includes(id)));", 'it59-ids')
once("s.groups.push(...initialGroups.slice(27).map(g=>g.filter(id=>newIds.includes(id))));",
     "s.groups.push(...initialGroups.slice(27,35).map(g=>g.filter(id=>newIds.includes(id))));", 'it59-push')
# 2.ª mão ao vivo: com várias eliminatórias no mesmo dia, o jogo ao vivo só conta para a sua
once("const L=IT59C.live&&IT59C.live.label===f.label&&IT59C.live.round===f.round?IT59C.live:null;IT59C.live=null;",
     "const L=IT59C.live&&IT59C.live.label===f.label&&IT59C.live.round===f.round&&(IT59C.live.home==null||IT59C.live.home===f.home&&IT59C.live.away===f.away)?IT59C.live:null;if(L)IT59C.live=null;", 'it59-live')
# antevisão e resumo da jornada: «da Nationale 2», «da OK Liga», «da Serie A1» (antes era sempre «do»)
once("'.ª jornada do '+label", "'.ª jornada '+fr61Do(label)", 'jr-do-1')
once("'.ª jornada do '+P0.label", "'.ª jornada '+fr61Do(P0.label)", 'jr-do-2')
# mini-campeonatos: quantos ficam a dourado
once(":(i,n)=>i<3?'z-top':'';", ":(i,n)=>i<(IT59_ML[k]?.top??3)?'z-top':'';", 'ml-top')

JS = r"""
// ===== V5.61 · França: Nationale 2, Nationale 3, Coupe de France e Supercoupe =====
SU56[3]=[3,35,36,37,38,39,40];
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===3&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(3)});
}
Object.assign(realCoaches,__COACH__);
const FR61_N3=[36,37,38,39,40],FR61_ALL=[3,35,36,37,38,39,40],FR61_K=new Set(['sf','cdf','n3a','n3b','n3f']);
it59Flex=(prev=>function(i){return prev(i)||i===3||(i>=35&&i<=40);})(it59Flex);
function fr61On(){return Array.isArray(state?.groups?.[40]);}
function fr61Active(){return fr61On()&&state.frenchCup?.fr61===true;}
function fr61Tier(id,G=state.groups){const g=membership(G,id);return g===3?1:g===35?2:FR61_N3.includes(g)?3:9;}
function fr61Lat(id){return travelLocations.get(id)?.lat??47;}
function fr61Lng(id){return travelLocations.get(id)?.lng??2;}
function fr61Hist(){return state.fr61h??={};}
function fr61By(n){return clubs.find(c=>c.country===3&&c.name===n)?.id;}
function fr61Do(label){return (/^(OK Liga|Serie|Nationale|Liga|Premier|1\. Bundesliga|Bundesliga|\d\.ª Divisão|Divisão|Superliga)/.test(String(label))?'da ':'do ')+label;}
// provas novas no motor das provas de Itália
Object.assign(IT59_LBL,{sf:'Supercoupe de France',cdf:'Coupe de France',n3a:'Fase final da N3 · Poule A',n3b:'Fase final da N3 · Poule B',n3f:'Fase final da N3 · Final'});
for(const k of FR61_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('sf','cdf','n3a','n3b','n3f');
Object.assign(IT59_S,{
  sf:[{name:'Meias-finais',t:'one',neutral:true,D:['2026-11-21']},{name:'Final',t:'one',neutral:true,D:['2026-11-22']}],
  cdf:[{name:'1.ª pré-eliminatória',t:'one',D:['2026-09-26']},{name:'2.ª pré-eliminatória',t:'one',D:['2026-11-11']},
       {name:'16 avos de final',t:'one',D:['2026-11-28']},{name:'Oitavos de final',t:'agg',et:true,H:[0,1],D:['2027-01-16','2027-01-30']},
       {name:'Quartos de final',t:'agg',et:true,H:[0,1],D:['2027-02-20','2027-03-27']},
       {name:'Meias-finais',t:'one',neutral:true,D:['2027-04-24']},{name:'Final',t:'one',neutral:true,D:['2027-04-25']}],
  n3f:[{name:'Final',t:'one',neutral:true,D:['2027-05-30']}]
});
Object.assign(IT59_ML,{n3a:{D:['2027-05-27','2027-05-28','2027-05-29'],home:false,top:1},n3b:{D:['2027-05-27','2027-05-28','2027-05-29'],home:false,top:1}});
// a Coupe de France antiga fica vazia (a validação das gravações continua a mesma); a nova joga-se pelo motor
createFrenchCup=(prev=>function(s){
  const cup=prev(s);
  if(Array.isArray(s?.groups?.[40])){cup.schedule=[];cup.fr61=true;}
  return cup;
})(createFrenchCup);
finishFrenchCupRound=(prev=>function(...a){if(state?.frenchCup?.fr61)return;return prev.apply(this,a);})(finishFrenchCupRound);
// --- Coupe de France ---
const FR61_REAL={p:[
  [['Biarritz Olympique','RS Gujan-Mestras'],['AL Saint-Sébastien','ALC Bouguenais'],['LGRH La Garnache','ASTA Nantes']],
  [['RC Sevran','RSC Wasquehal'],['US Châteaugiron','RAC Saint-Brieuc'],['Tourcoing RH','SC Briard'],['W:0:0','SA Gazinet-Cestas'],
   ['ROC Vaulx-en-Velin','RH Gleizé'],['W:0:2','W:0:1'],['US Avon','HC Linas-Montlhéry']],
  [['W:1:0','US Villejuif'],['W:1:1','SPRS Ploufragan'],['CO Pacé','RHPB Plonéour'],['Quintin RC','PA Créhen'],['W:1:2','W:1:6'],
   ['W:1:4','RHC Lyon'],['W:1:3','SA Mérignac'],['W:1:5','Nantes ARH'],['HC Voiron','HR Aix-les-Bains']]],
  e3:['SCRA Saint-Omer','Dinan Quévert HC','La Vendéenne','US Coutras','CS Noisy Le Grand','CP Roubaix','Poiré Roller']};
function fr61Pairs(list,near){
  const L=[...list],out=[];
  while(L.length>1){
    const x=L.shift();let bi=0;
    if(near){let bd=Infinity;L.forEach((y,i)=>{const d=Math.hypot(fr61Lat(x)-fr61Lat(y),(fr61Lng(x)-fr61Lng(y))*.7);if(d<bd){bd=d;bi=i;}});}
    out.push([x,L.splice(bi,1)[0]]);
  }
  return out;
}
// uma eliminatória: jogam as equipas das divisões mais baixas, as outras passam diretamente
function fr61Stage(o,st,teams){
  const sp=IT59_S.cdf[st],out=o.out?.[st]??Math.ceil(teams.length/2);
  const m=Math.max(0,Math.min(Math.floor(teams.length/2),teams.length-out));
  const ord=shuffled(teams).sort((a,b)=>fr61Tier(b)-fr61Tier(a));
  const play=ord.slice(0,2*m),bye=ord.slice(2*m);
  const ser=fr61Pairs(shuffled(play),st<=2).map(([x,y],i)=>{
    const tx=fr61Tier(x),ty=fr61Tier(y),coin=Math.random()<.5;
    if(sp.neutral)return it59Ser(st,i,x,y);
    if(sp.t==='one')return tx>ty||tx===ty&&coin?it59Ser(st,i,x,y):it59Ser(st,i,y,x);   // em casa da divisão mais baixa
    return tx<ty||tx===ty&&coin?it59Ser(st,i,x,y):it59Ser(st,i,y,x);                   // 2.ª mão em casa da divisão mais alta
  });
  return {ser,bye};
}
function fr61CdfCreate(){
  const G=state.groups,N1=[...G[3]],pool=[...G[35],...FR61_N3.flatMap(g=>G[g])].filter(id=>!parentOf.has(id));
  const o=it59Make('cdf',[],[]);o.st=[];o.lab={};o.carry={};o.entry={};o.out=[0,0,0,8,4,2,1];
  for(const id of [...N1,...pool])o.lab[id]=['','N1','N2','N3'][fr61Tier(id)]??'';
  let real=null;
  if(state.year===2026){
    try{
      const all=new Set([...N1,...pool]),r=x=>typeof x==='string'&&x.startsWith('W:')?x:fr61By(x);
      const plan=FR61_REAL.p.map(st=>st.map(([a,b])=>[r(a),r(b)])),e3=FR61_REAL.e3.map(fr61By);
      const ids=[...plan.flat(2).filter(x=>typeof x!=='string'),...e3];
      if(ids.every(id=>id!=null&&all.has(id))&&new Set(ids).size===ids.length)real={plan,e3};
    }catch(e){console.error(e);}
  }
  if(real){
    o.plan=real.plan;o.entry[3]=real.e3;
    o.st.push(real.plan[0].map(([a,b],i)=>it59Ser(0,i,a,b)));
  }else{
    const prevN1=fr61Hist()[state.year-1]?.n1??[],rk=id=>{const i=prevN1.indexOf(id);return i<0?99:i;};
    const n1=N1.sort((a,b)=>rk(a)-rk(b)||clubBase(clubs[b])-clubBase(clubs[a])||a-b);
    const e3=n1.slice(0,Math.min(7,n1.length)),e2=n1.slice(e3.length);
    o.entry[3]=e3;o.entry[2]=e2;
    const Q=Math.max(0,2*(16-e3.length)-e2.length);
    o.out=[2*Q,Q,16-e3.length,8,4,2,1];
    const r=fr61Stage(o,0,pool);o.st.push(r.ser);o.carry[1]=r.bye;
  }
  o.sh=it59Shift(o,IT59_S.cdf[0].D[0]);
  return it59Put('cdf',o);
}
function fr61Ref(o,x){if(typeof x==='string'&&x.startsWith('W:')){const [,st,i]=x.split(':').map(Number);return o.st[st]?.[i]?.w??null;}return x;}
it59Advance=(prev=>function(k,o){
  if(k!=='cdf'||!FR61_K.has(o?.k))return prev(k,o);
  const st=o.st.length-1,ser=o.st[st],S=IT59_S.cdf;
  if(st>=S.length-1){o.champion=ser[0]?.w??null;o.finalist=ser[0]?.l??null;o.done=true;return;}
  const nx=st+1;let next;
  if(o.plan?.[nx])next=o.plan[nx].map(([a,b],i)=>it59Ser(nx,i,fr61Ref(o,a),fr61Ref(o,b)));
  else{
    const teams=[...ser.map(s=>s.w),...(o.carry?.[nx]??[]),...(o.entry?.[nx]??[])].filter(x=>x!=null);
    const r=fr61Stage(o,nx,teams);next=r.ser;
    if(r.bye.length){o.carry??={};o.carry[nx+1]=[...(o.carry[nx+1]??[]),...r.bye];}
  }
  o.st.push(next);
  fr61DrawNews(o,nx);
})(it59Advance);
// --- Supercoupe e fase final da N3 ---
function fr61Create(k){
  const G=state.groups;
  if(k==='cdf')return fr61CdfCreate();
  if(k==='sf'){
    let pairs=null;
    if(state.year===2026){const s=['SCRA Saint-Omer','CS Noisy Le Grand','La Vendéenne','Dinan Quévert HC'].map(fr61By);if(s.every(id=>id!=null&&G[3].includes(id)))pairs=[[s[0],s[1]],[s[2],s[3]]];}
    if(!pairs){
      const h=fr61Hist()[state.year-1],list=[];
      const add=(id,n1)=>{if(Number.isInteger(id)&&clubs[id]&&!list.includes(id)&&(!n1||G[3].includes(id)))list.push(id);};
      add(h?.champ,true);add(h?.cup,false);
      for(const id of (h?.n1??[]))if(list.length<4)add(id,true);
      for(const id of [...G[3]].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(list.length<4)add(id,true);
      if(list.length<4)return it59Put(k,{y:state.year,k,none:true,done:true});
      pairs=[[list[0],list[3]],[list[1],list[2]]];
    }
    const seeds=pairs.flat(),o=it59Make(k,seeds,pairs.map(([a,b],i)=>it59Ser(0,i,a,b)));
    o.lab=Object.fromEntries(seeds.map(id=>[id,'']));
    o.sh=it59Shift(o,IT59_S.sf[0].D[0]);return it59Put(k,o);
  }
  if(k==='n3a'||k==='n3b'){
    if(FR61_N3.some(g=>(G[g]?.length??0)>1&&it59Pend(g)))return null;
    const reps=[36,37,38,39].map(g=>table(g)[0]?.id).filter(x=>x!=null);
    const r40=table(40).map(r=>r.id),hdf=r40.find(id=>fr61Lat(id)>=49.5),idf=r40.find(id=>fr61Lat(id)<49.5);
    const rest=shuffled(reps);
    const mk=(kk,t)=>({y:state.year,k:kk,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:t.length<2,order:t.length<2?t:null,sh:0});
    const a=mk('n3a',[hdf,rest[0],rest[1]].filter(x=>x!=null)),b=mk('n3b',[idf,rest[2],rest[3]].filter(x=>x!=null));
    a.sh=b.sh=it59Shift(a,IT59_ML.n3a.D[0]);
    it59Put('n3a',a);it59Put('n3b',b);
    return k==='n3a'?a:b;
  }
  if(k==='n3f'){
    const a=it59Get('n3a'),b=it59Get('n3b');
    if(!a||!b||!a.done||!b.done)return null;
    const x=a.order?.[0],y=b.order?.[0];
    if(x==null||y==null)return it59Put(k,{y:state.year,k,none:true,done:true});
    const o=it59Make(k,[x,y],[it59Ser(0,0,x,y)]);o.lab={[x]:'',[y]:''};o.sh=a.sh;return it59Put(k,o);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!FR61_K.has(k))return prev(k);
  if(!fr61Active())return null;
  try{return fr61Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
function fr61Done(){if(!fr61Active())return true;for(const k of FR61_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&fr61Done();})(it59Done);
// --- notícias ---
function fr61News(o,subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===3)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function fr61Dd(t){return calendarFormat.format(t).slice(0,5);}
function fr61StageObj(n){return /^\d+\.ª/.test(n)?'a '+n:/^Meias/.test(n)?'as '+n.toLowerCase():'os '+n.replace(/^\w/,c=>c.toLowerCase());}
function fr61DrawNews(o,st){
  const me=state.team,s=o.st[st]?.find(x=>x.a===me||x.b===me);if(!s)return;
  const sp=IT59_S.cdf[st],f=it59Next('cdf',s);if(!f)return;
  const opp=s.a===me?s.b:s.a,d=fr61Dd(it59FixDay(f)),lab=o.lab?.[opp]?' ('+o.lab[opp]+')':'';
  let where;
  if(sp.neutral){const v=fr61VenueName('Coupe de France');where=' a '+d+(v?', no '+v:', num pavilhão neutro')+'.';}
  else if(sp.t==='agg')where=': 1.ª mão a '+d+' '+(f.home===me?'em casa':'fora')+', 2.ª mão a '+fr61Dd(it59FixDay({...f,round:f.round+1}))+' '+(f.home===me?'fora':'em casa')+'.';
  else where=' a '+d+', '+(f.home===me?'em casa':'fora')+'.';
  fr61News(o,'Coupe de France: '+club(me)+' defronta '+jrO(opp)+' ('+sp.name.toLowerCase()+')',sp.name+' frente '+jrAo(opp)+lab+where,true);
}
function fr61SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    if(sp.t!=='agg')return;
    const f=it59Next(k,s);if(!f)return;
    const g=o.games.at(-1),mg=g.home===me?g.a:g.b,og=g.home===me?g.b:g.a;
    fr61News(o,L+': '+club(me)+' '+(mg>og?'vence':mg===og?'empata':'perde')+' a 1.ª mão',
      '1.ª mão dos '+sp.name.toLowerCase()+' frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+fr61Dd(it59FixDay(f))+', '+(f.home===me?'em casa':'fora')+'.',true);
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(won&&last){subj=club(me)+(k==='cdf'?' ganha a Coupe de France!':k==='sf'?' ganha a Supercoupe de France!':' é campeão de França da Nationale 3!');text='Venceu '+jrO(opp)+' na final.';}
  else if(won){subj=club(me)+' passa '+fr61StageObj(sp.name)+' ('+L+')';text='Afastou '+jrO(opp)+'.';}
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.';}
  fr61News(o,subj,text,true);
}
function fr61CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team;
  if(k==='cdf'){
    const yy=state.year+'/'+String(state.year+1).slice(-2),f0=o.st[0]?.[0]&&it59Next('cdf',o.st[0][0]);
    const mine=Object.keys(o.lab??{}).map(Number).includes(me);
    fr61News(o,'Coupe de France '+yy+': '+(o.plan?'quadro das pré-eliminatórias':'começam as pré-eliminatórias'),
      'Entram as equipas da Nationale 1 Élite, da Nationale 2 e as equipas principais da Nationale 3 (as equipas B e C não jogam). '+
      'Pré-eliminatórias e 16 avos num só jogo, em casa da equipa da divisão mais baixa'+(f0?' (1.ª pré-eliminatória a '+fr61Dd(it59FixDay(f0))+')':'')+'. '+
      (o.entry?.[3]?.length?o.entry[3].map(id=>club(id)).join(', ')+' entram nos oitavos. ':'')+'Oitavos e quartos a duas mãos; Final Four num pavilhão neutro.',mine);
    fr61DrawNews(o,0);
    return;
  }
  if(k==='sf'){
    const ser=o.st[0],v=fr61VenueName('Supercoupe de France'),f=it59Next('sf',ser[0]);
    fr61News(o,'Supercoupe de France: Final Four definida','Meias-finais a '+fr61Dd(it59FixDay(f))+(v?', no '+v:'')+': '+ser.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. A final é no dia seguinte.',(o.seeds??[]).includes(me),o.seeds[0]);
    return;
  }
  if(k==='n3a'){
    const b=it59Get('n3b'),v=fr61N3City();
    fr61News(o,'Fase final da Nationale 3: poules definidas','Poule A: '+o.teams.map(id=>club(id)).join(', ')+'. Poule B: '+(b?.teams??[]).map(id=>club(id)).join(', ')+
      '. Todos contra todos num só jogo'+(v?', em '+v:'')+', e final entre os 1.ºs. Sobem à Nationale 2 os 2 melhores que possam subir.',
      o.teams.includes(me)||(b?.teams??[]).includes(me),o.teams[0]);
    return;
  }
  if(k==='n3f'){const s=o.st[0][0];fr61News(o,'Fase final da Nationale 3: '+club(s.a)+' e '+club(s.b)+' na final','Os vencedores das poules jogam a final a '+fr61Dd(it59FixDay(it59Next('n3f',s)))+'. O vencedor é campeão de França da Nationale 3.',s.a===me||s.b===me,s.a);}
}
function fr61EndNews(k,o){
  if(!o||o.none)return;
  const me=state.team;
  if((k==='cdf'||k==='sf'||k==='n3f')&&o.champion!=null&&o.champion!==me){
    const what=k==='cdf'?' ganha a Coupe de France':k==='sf'?' ganha a Supercoupe de France':' é campeão de França da Nationale 3';
    fr61News(o,club(o.champion)+what,jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.',o.finalist===me,o.champion);
  }
}
it59SerNews=(prev=>function(k,o,s){if(FR61_K.has(k))return fr61SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(FR61_K.has(k))return fr61CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(FR61_K.has(k))return fr61EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- pavilhões neutros ---
function fr61N3City(){
  const ids=(state?.groups?.[39]??[]).filter(id=>travelLocations.has(id)).sort((a,b)=>a-b);
  const cities=[...new Set(ids.map(id=>travelLocations.get(id).city))];
  return cities.length?cities[(state.year??2026)%cities.length]:null;
}
// Final Four da Coupe e Supercoupe: pavilhão de um clube da N1 ou da N2 (os maiores têm mais hipóteses), o mesmo toda a época
function fr61Pick(label){
  const map=state.neutralVenues??={},key=label+'|'+state.year;
  if(map[key]!=null&&clubArenas.has(map[key])&&travelLocations.has(map[key]))return map[key];
  const pool=[...state.groups[3],...state.groups[35]].filter(id=>!parentOf.has(id)&&clubArenas.get(id)?.name&&travelLocations.has(id));
  if(!pool.length)return null;
  const w=id=>Math.max(300,clubArenas.get(id).capacity??500);
  let r=Math.random()*pool.reduce((s,id)=>s+w(id),0),pick=pool[0];
  for(const id of pool){r-=w(id);if(r<=0){pick=id;break;}}
  map[key]=pick;
  return pick;
}
function fr61VenueCity(label){
  try{const k=IT59_K[label];if(k==='n3a'||k==='n3b'||k==='n3f')return fr61N3City();const id=fr61Pick(label);return id!=null?travelLocations.get(id)?.city??null:null;}
  catch(e){return null;}
}
// texto do local: pavilhão e clube da casa (o nome da cidade podia ser trocado pelo nome de um clube nas ligações dos nomes)
function fr61VenueName(label){
  try{const k=IT59_K[label];if(k==='n3a'||k==='n3b'||k==='n3f')return fr61N3City();const id=fr61Pick(label);if(id==null)return null;
    const a=clubArenas.get(id)?.name;return a?a+' (pavilhão '+jrDo(id)+')':'pavilhão '+jrDo(id);}
  catch(e){return null;}
}
neutralVenue=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(k&&FR61_K.has(k)&&it59Get(k)){const c=fr61VenueCity(game.label);if(c)return c;}
  return prev(game);
})(neutralVenue);
// --- dias da taça: o jogo do campeonato passa para o dia livre seguinte ---
const FR61T={st:null,key:'',m:new Map()};
function fr61TeamDays(team){
  if(!fr61Active())return null;
  const key=state.year+'|'+[...FR61_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??o.r??0):'-';}).join(',');
  if(FR61T.st!==state||FR61T.key!==key){
    FR61T.st=state;FR61T.key=key;FR61T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!FR61T.m.has(id))FR61T.m.set(id,new Set());FR61T.m.get(id).add(d);};
    for(const k of FR61_K){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(FR61_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return FR61T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:fr61TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// --- jogo ao vivo: 2.ª mão dos oitavos e quartos da Coupe de France ---
function fr61Leg2(live){
  if(IT59_K[live?.label]!=='cdf'||!it59Get('cdf'))return null;
  const sp=IT59_S.cdf[Math.floor(live.round/10)-1];
  if(!sp||sp.t!=='agg'||live.round%10!==2)return null;
  return it59Get('cdf').games.find(g=>g.round===live.round-1&&g.home===live.away&&g.away===live.home)??null;
}
tieRules=(prev=>function(live){const f=fr61Leg2(live);if(!f)return prev(live);return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};})(tieRules);
finishLive=(prev=>function(...a){const l=state?.match;if(l&&fr61Leg2(l))IT59C.live=l;return prev.apply(this,a);})(finishLive);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!FR61_K.has(k))return prev(game);
  if(!it59Get(k)){
    // Coupe de France antiga (gravação que recebeu a França a meio da época)
    const sv=IT59_K[game.label];delete IT59_K[game.label];
    try{return prev(game);}finally{IT59_K[game.label]=sv;}
  }
  if(k!=='cdf'&&k!=='sf')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=[...o.games].reverse()[0];
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:game.label,kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!fr61Active())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['cdf','sf']){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// guarda a classificação da N1 e o vencedor da Coupe para a época seguinte (Supercoupe e entradas na Coupe)
advanceSeason=(prev=>function(...a){
  try{
    if(fr61On()){
      const n1=table(3).map(r=>r.id),c=it59Get('cdf'),old=state.frenchCup&&!state.frenchCup.fr61?state.frenchCup:null;
      const H=fr61Hist();H[state.year]={n1,champ:n1[0]??null,cup:c?c.champion??null:old?.champion??null,cupF:c?.finalist??null};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- fim da época: subidas e descidas ---
function fr61N3Order(){
  const f=it59Get('n3f'),a=it59Get('n3a'),b=it59Get('n3b'),out=[];
  const push=id=>{if(id!=null&&!out.includes(id))out.push(id);};
  if(f&&f.champion!=null){push(f.champion);push(f.finalist);}
  const ra=a&&!a.none?it59MLTable(a):[],rb=b&&!b.none?it59MLTable(b):[];
  for(let i=0;i<3;i++)[ra[i],rb[i]].filter(Boolean).sort((x,y)=>y.p-x.p||(y.f-y.a)-(x.f-x.a)||y.f-x.f).forEach(r=>push(r.id));
  return out;
}
function fr61Plan(){
  const G=state.groups,n1=table(3).map(r=>r.id),n2=table(35).map(r=>r.id),N3=FR61_N3.flatMap(g=>G[g]);
  const down1=n1.slice(-2),up2=n2.filter(id=>!parentOf.has(id)).slice(0,2),down2=n2.filter(id=>!up2.includes(id)).slice(-2);
  let up3=fr61N3Order().filter(id=>!parentOf.has(id)&&N3.includes(id)).slice(0,2);
  if(up3.length<2)up3=up3.concat(N3.filter(id=>!parentOf.has(id)&&!up3.includes(id)).sort(it59Better).slice(0,2-up3.length));
  return {down1,up2,down2,up3};
}
function fr61Season(groups){
  if(!fr61On())return groups;
  try{
    const G=state.groups,pl=fr61Plan();
    const nN1=G[3].filter(id=>!pl.down1.includes(id)).concat(pl.up2);
    const nN2=G[35].filter(id=>!pl.up2.includes(id)&&!pl.down2.includes(id)).concat(pl.down1,pl.up3);
    const newN3=FR61_N3.map(g=>G[g].filter(id=>!pl.up3.includes(id)));
    for(const id of pl.down2){
      let best=0,bd=Infinity;
      newN3.forEach((ids,i)=>{
        if(!ids.length)return;
        const lat=ids.reduce((s,x)=>s+fr61Lat(x),0)/ids.length,lng=ids.reduce((s,x)=>s+fr61Lng(x),0)/ids.length;
        const d=Math.hypot(lat-fr61Lat(id),(lng-fr61Lng(id))*.7)+Math.max(0,ids.length-12)*.5;
        if(d<bd){bd=d;best=i;}
      });
      newN3[best].push(id);
    }
    const before=FR61_ALL.flatMap(g=>G[g]),after=[nN1,nN2,...newN3].flat();
    if(after.length!==before.length||new Set(after).size!==after.length||nN1.length!==G[3].length||nN2.length!==G[35].length){console.error('V5.61: grupos errados',pl);return groups;}
    groups[3]=nN1;groups[35]=nN2;FR61_N3.forEach((g,i)=>groups[g]=newN3[i]);
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return fr61Season(prev());})(nextPortugueseGroups);
// --- classificações: notas, cores e quadros ---
es56Note=(prev=>function(g){
  if(!fr61On())return prev(g);
  const fin='Sobem à Nationale 2 os 2 melhores da fase final que possam subir; as equipas B e C ficam sempre na N3. Não há descidas.';
  if(g===3)return 'O 1.º é campeão de França. 11.º e 12.º descem à Nationale 2.';
  if(g===35)return '1.º e 2.º sobem à Nationale 1 Élite. 11.º e 12.º descem à Nationale 3 (para o grupo regional mais perto).';
  if(g===40)return 'O melhor de Hauts-de-France e o melhor de Île-de-France vão à fase final da N3 (6 equipas, em maio). '+fin;
  if(FR61_N3.includes(g))return 'O 1.º vai à fase final da N3 (6 equipas, em maio). '+fin;
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(!fr61On())return prev(g);
  if(g===3)return (i,n)=>i<1?'z-top':i>=n-2?'z-down':'';
  if(g===35)return (i,n)=>i<2?'z-top':i>=n-2?'z-down':'';
  if(g===40){const rows=table(40).map(r=>r.id),h=rows.findIndex(id=>fr61Lat(id)>=49.5),d=rows.findIndex(id=>fr61Lat(id)<49.5);return (i,n)=>i===h||i===d?'z-top':'';}
  if(FR61_N3.includes(g))return (i,n)=>i<1?'z-top':'';
  return prev(g);
})(es56Zones);
standings=(prev=>function(){
  const out=prev();
  if(!FR61_N3.includes(league)||compView==='hist'||!fr61Active())return out;
  try{
    const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5),v=fr61N3City(),w=v?', em '+v:'';
    return out+
      it59MLSection('n3a','Fase final · Poule A','Todos contra todos num só jogo ('+dd('2027-05-27')+'–'+dd('2027-05-29')+w+'). O 1.º vai à final.','Fica definida quando acabarem todos os grupos da N3.')+
      it59MLSection('n3b','Fase final · Poule B','Todos contra todos num só jogo ('+dd('2027-05-27')+'–'+dd('2027-05-29')+w+'). O 1.º vai à final.','Fica definida quando acabarem todos os grupos da N3.')+
      it59BracketSection('n3f','Fase final · Final','Entre os 1.ºs das poules ('+dd('2027-05-30')+w+'). O vencedor é campeão de França da N3.','Fica definida no fim das poules.');
  }catch(e){console.error(e);return out;}
})(standings);
// --- Taças › França: Coupe de France e Supercoupe ---
const FR61_TXT={cdf:'Equipas da Nationale 1 Élite, da Nationale 2 e as equipas principais da Nationale 3. Pré-eliminatórias e 16 avos num só jogo, em casa da equipa da divisão mais baixa; oitavos e quartos a duas mãos (agregado; se empatar, prolongamento e penáltis na 2.ª mão); Final Four num pavilhão neutro.',
  sf:'Campeão de França, vencedor da Coupe de France e os seguintes da Nationale 1 Élite da época anterior até serem 4. Final Four num pavilhão neutro, jogos únicos.'};
countryCups=(prev=>function(country){
  if(country!==3||!fr61Active())return prev(country);
  return ['cdf','sf'].map(k=>({rule:{label:IT59_LBL[k],title:FR61_TXT[k],country:3},cup:null,intro:''}));
})(countryCups);
function fr61Page(){
  const list=countryCups(3);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick];
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3,4].map(id=>option(id,countries[id],3)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · França · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get(k);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5),v=fr61VenueName(cupPick),w=v?', no '+v:'';
  const sec=k==='cdf'?
    it59BracketSection('cdf','Coupe de France','1.ª pré-eliminatória '+dd('2026-09-26')+', 2.ª '+dd('2026-11-11')+', 16 avos '+dd('2026-11-28')+'; oitavos '+dd('2027-01-16')+' e '+dd('2027-01-30')+'; quartos '+dd('2027-02-20')+' e '+dd('2027-03-27')+'; Final Four '+dd('2027-04-24')+' e '+dd('2027-04-25')+w+'.','O quadro fica definido no início da época.'):
    it59BracketSection('sf','Supercoupe de France','Meias-finais '+dd('2026-11-21')+' e final '+dd('2026-11-22')+w+'.','Fica definida no início da época.');
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(FR61_TXT[k])+'</p>'+sec;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==3||compView==='hist'||!fr61Active())return prev();
  try{return compSwitch()+fr61Page();}catch(e){console.error(e);return prev();}
})(nationalCups);
it59Near=(prev=>function(o){
  if(o&&FR61_K.has(o.k))return clubs[state.team]?.country===3||Object.keys(o.lab??{}).map(Number).includes(state.team)||(o.teams??[]).includes(state.team);
  return prev(o);
})(it59Near);
// --- gravações antigas: entram os clubes novos de França ---
function fr61Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==35)return;
  const newIds=initialGroups.slice(35).flat().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(35).map(g=>g.filter(id=>newIds.includes(id))));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.fr61mig=year;
}
validate=(prev=>function(s,...a){
  try{es56Migrate(s);}catch(e){console.error(e);}
  try{it59Migrate(s);}catch(e){console.error(e);}
  try{fr61Migrate(s);}catch(e){console.error(e);}
  return prev.call(this,s,...a);
})(validate);
"""
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(loc, ensure_ascii=False)) \
       .replace('__COACH__', json.dumps(coaches, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.61 aplicado:", len(loc), "localizações,", len(coaches), "treinadores,", {k: v['total'] for k, v in cal.items()})
