"""V5.56 · OK Liga Plata e OK Liga Bronce (Espanha), proposta aprovada pelo utilizador a 05/12/2026
(prévia `versoes/previa_plata_bronce.html`, «aceito tudo»; emblemas descarregados do site da RFEP com autorização).
- Dados: RFEP hockeypatines.fep.es 2026/27 → `base/plata/` → `ferramentas/plata_dados.py` → `base/plata/plata_bronce.json`
  → `ferramentas/build_db.py` (54 clubes novos no fim da lista, grupos 23–26; equipas B com 1 GR recebem 1 GR jovem gerado).
- Ligas novas: 'OK Liga Plata · Norte/Sul' (14+14) e 'OK Liga Bronce · Norte/Sul' (13+13), com as datas reais por jornada.
- Subidas e descidas (fim da época, `nextPortugueseGroups` embrulhado por `es56Next`):
  OK Liga: 12.º–14.º descem à Plata. Plata: sobe o 1.º elegível de cada zona + vencedor da eliminatória a duas mãos entre os
  2.ºs elegíveis (agregado; empate → prolongamento 2×5 e penáltis; datas estimadas 05/06 e 12/06); descem à Bronce os 2 últimos de
  cada zona (equipas B cuja equipa principal desce para a mesma divisão descem primeiro). Bronce: sobem os 2 primeiros elegíveis
  de cada zona (a eliminatória dos 2.ºs, 20/06 e 27/06, decide a 3.ª vaga; o vencido fica com a vaga catalã); não há descidas.
  Equipa B só sobe se a equipa principal ficar numa divisão acima. Zonas refeitas em cada época pela geografia (`ES56_ZONE`).
- Carreira nova: escolha da divisão também em Espanha (`SU56`). Gravações antigas recebem os clubes novos (`es56Migrate`)."""
import json, pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

PB = json.loads((ROOT / 'base' / 'plata' / 'plata_bronce.json').read_text(encoding="utf-8"))
CAT = {'Girona','Palafrugell',"Sant Sadurní d'Anoia",'Barcelona','Igualada','Tordera','Vilanova i la Geltrú','Reus','Olot',
       'Mollerussa','Mataró','Vic','Vila-seca','Sant Just Desvern','Sant Cugat del Vallès','Cerdanyola del Vallès','Manlleu','El Vendrell'}
# Coordenadas aproximadas (viagens e dérbis). Urdaneta e Patinalón sem cidade no site: Loiu e Langreo pelos pavilhões.
GEO = {'Girona':(41.98,2.82),'Getxo':(43.36,-3.01),'Ordes':(43.08,-8.41),'Oviedo':(43.36,-5.85),'Palafrugell':(41.92,3.16),
       'Ferrol':(43.48,-8.24),'Alcoi':(38.70,-0.47),"Sant Sadurní d'Anoia":(41.43,1.79),'Barcelona':(41.39,2.17),
       'Igualada':(41.58,1.62),'A Coruña':(43.36,-8.41),'Tordera':(41.70,2.72),'Vilanova i la Geltrú':(41.22,1.73),
       'Reus':(41.15,1.11),'Olot':(42.18,2.49),'Mollerussa':(41.63,0.89),'Mataró':(41.54,2.44),'Vic':(41.93,2.25),
       'Vila-seca':(41.11,1.15),'Sant Just Desvern':(41.38,2.07),'Sant Cugat del Vallès':(41.47,2.08),'Alcobendas':(40.54,-3.64),
       'Cerdanyola del Vallès':(41.49,2.14),'Manlleu':(42.00,2.28),'El Vendrell':(41.22,1.53),'Pamplona':(42.81,-1.64),
       'Mieres':(43.25,-5.78),'Oleiros':(43.33,-8.31),'Vigo':(42.24,-8.72),'Gijón':(43.54,-5.66),
       'Santiago de Compostela':(42.88,-8.54),'Las Rozas':(40.49,-3.87),'Alcorcón':(40.35,-3.82),'Cájar':(37.13,-3.57),
       'Madrid':(40.42,-3.70),'Sant Vicent del Raspeig':(38.40,-0.53),'Coslada':(40.43,-3.56),'Sevilla':(37.39,-5.98),
       'Rivas-Vaciamadrid':(40.33,-3.52),'Cocentaina':(38.75,-0.44),'Loiu':(43.31,-2.94),'Langreo':(43.30,-5.69)}
NOCITY = {'CD Urdaneta':'Loiu','Patinalón':'Langreo'}
zone, loc = {}, []
for c in PB['clubes']:
    city = c['cidade'] or NOCITY.get(c['nome'])
    if city not in GEO: raise SystemExit('sem coordenadas: ' + c['nome'] + ' ' + str(city))
    zone[c['nome']] = 2 if city in CAT else (1 if c['liga'].endswith('Norte') else 3)
    loc.append([c['nome'], city, GEO[city][0], GEO[city][1]])
for n in ['HC Liceo','Hockey Club Liceo']: zone[n] = 1
for n in ['PAS Alcoi','Patín Alcodiam Salesiano','Rivas Las Lagunas','Club Patines Rivas Las Lagunas']: zone[n] = 3

PLATA = ['2026-09-26','2026-10-03','2026-10-10','2026-10-17','2026-10-24','2026-10-31','2026-11-14','2026-11-21','2026-11-28',
         '2026-12-12','2026-12-19','2027-01-09','2027-01-16','2027-01-23','2027-01-30','2027-02-06','2027-02-13','2027-02-20',
         '2027-02-27','2027-03-06','2027-04-03','2027-04-10','2027-04-17','2027-04-24','2027-05-15','2027-05-29']
BRONCE = ['2026-09-26','2026-10-03','2026-10-10','2026-10-17','2026-10-24','2026-10-31','2026-11-14','2026-11-21','2026-11-28',
          '2026-12-12','2027-01-09','2027-01-16','2027-01-30','2027-02-06','2027-02-13','2027-02-20','2027-03-06','2027-03-13',
          '2027-04-03','2027-04-10','2027-04-17','2027-04-24','2027-05-15','2027-05-29','2027-06-05','2027-06-13']
cal = {}
for name, dates in [('OK Liga Plata · Norte', PLATA), ('OK Liga Plata · Sul', PLATA),
                    ('OK Liga Bronce · Norte', BRONCE), ('OK Liga Bronce · Sul', BRONCE)]:
    cal[name] = {'jornadas': {str(i + 1): d for i, d in enumerate(dates)}, 'total': len(dates)}

# --- texto do jogo ---
once("'Campeonato do Japão'];", "'Campeonato do Japão','OK Liga Plata · Norte','OK Liga Plata · Sul','OK Liga Bronce · Norte','OK Liga Bronce · Sul'];", 'leagues')
once("const division=group=>group===0?1:second.includes(group)?2:3;",
     "const division=group=>group===0||group===1?1:second.includes(group)||group===23||group===24?2:3;", 'division')
once("return clubs[id].country===0?division(group):1;", "return clubs[id].country<=1?division(group):1;", 'clubTier')
once("const movement=clubs[state.team].country===0?Math.sign", "const movement=clubs[state.team].country<=1?Math.sign", 'movement')
once("const survival=division(membership(s.groups,s.team))!==3&&clubs[s.team].country===0&&", "const survival=division(membership(s.groups,s.team))!==3&&clubs[s.team].country<=1&&", 'survival')
once("const status=c.country===0?(tier===1?", "const status=c.country<=1?(tier===1?", 'status')
once("function trTier(team){try{return clubs[team]?.country===0?clubTier", "function trTier(team){try{return clubs[team]?.country<=1?clubTier", 'trTier')
once("else if(seller!==freeAgent&&clubs[buyer].country===0&&clubs[seller]?.country===0&&myTier>hisTier",
     "else if(seller!==freeAgent&&clubs[buyer].country<=1&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier", 'block-desce')
once("const movesDown=clubs[buyer].country===0&&seller!==freeAgent&&clubs[seller].country===0&&",
     "const movesDown=clubs[buyer].country<=1&&seller!==freeAgent&&clubs[seller].country===clubs[buyer].country&&", 'movesDown')
once("(clubs[state.team].country===0?' · '+leagues[teamGroup()]:'')", "(clubs[state.team].country<=1?' · '+leagues[teamGroup()]:'')", 'identity')
# carreira nova: divisão também em Espanha
once("clubs.filter(c=>c.country===setupCountry&&(setupCountry!==0||c.group===setupGroup))",
     "clubs.filter(c=>c.country===setupCountry&&(!SU56[setupCountry]||c.group===setupGroup))", 'setup-list')
once("(setupCountry===0?'<label class=\"su-division\">Divisão e zona <select id=\"setupGroup\">'+[0,...second,...third].map(",
     "(SU56[setupCountry]?'<label class=\"su-division\">Divisão e zona <select id=\"setupGroup\">'+SU56[setupCountry].map(", 'setup-select')
once("Clubes reais, plantéis atualizados e três divisões em Portugal.", "Clubes reais, plantéis atualizados e três divisões em Portugal e em Espanha.", 'setup-texto')
once("case 'setup-country':setupCountry=id;setupClub=null;render();break;",
     "case 'setup-country':setupCountry=id;setupGroup=SU56[id]?.[0]??0;setupClub=null;render();break;", 'setup-click')
once("if(el.id==='setupCountry'){setupCountry=Number(el.value);render();}",
     "if(el.id==='setupCountry'){setupCountry=Number(el.value);setupGroup=SU56[setupCountry]?.[0]??0;render();}", 'setup-change')
# gravações antigas: os jogadores novos ficam depois dos jovens da formação já criados
once("typeof p.academy==='boolean'&&(i>=playerCount?p.academy:i<playerCount&&(!p.academy||p.role==='GR'&&!p.real))&&",
     "typeof p.academy==='boolean'&&(s.es56mig!==undefined||(i>=playerCount?p.academy:i<playerCount&&(!p.academy||p.role==='GR'&&!p.real)))&&", 'academy-check')
# classificação: notas e zonas das ligas espanholas
once("'<div class=\"comp-grid\"><section class=\"fx-month\"><header><span>Classificação</span><small>'+esc(note)+'</small></header>'+fxTable(rows,{zones})+'</section>'+",
     "'<div class=\"comp-grid\"><section class=\"fx-month\"><header><span>Classificação</span><small>'+esc(es56Note(league)??note)+'</small></header>'+fxTable(rows,{zones:es56Zones(league)??zones})+'</section>'+", 'standings')

JS = r"""
// ===== V5.56 · OK Liga Plata e OK Liga Bronce =====
const SU56={0:[0,...second,...third],1:[1,23,24,25,26]};
const ES56_ZONE=__ZONE__;
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===1&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(1)});
}
const ES56_T={
  P:{z:[23,24],label:'Promoção à OK Liga',lig:'OK Liga Plata',to:'OK Liga',D:['2027-06-05','2027-06-12']},
  B:{z:[25,26],label:'Promoção à OK Liga Plata',lig:'OK Liga Bronce',to:'OK Liga Plata',D:['2027-06-20','2027-06-27']}
};
const ES56C={hide:false,live:null};
function es56Tier(g){return g===1?1:g===23||g===24?2:g===25||g===26?3:0;}
function es56Kind(label){return label===ES56_T.P.label?'P':label===ES56_T.B.label?'B':null;}
function es56On(){return Array.isArray(state?.groups?.[26]);}
function es56Get(k){const o=state?.es56;return o&&o.y===state.year?o[k]??null:null;}
function es56Date(k,leg,year=state?.year){return Date.parse(ES56_T[k].D[leg-1]+'T00:00:00Z')+ld52Shift(year);}
function es56Day(game,year=state?.year){
  const k=game&&es56Kind(game.label);
  return k&&(game.round===1||game.round===2)?es56Date(k,game.round,year):null;
}
function es56Row(id){const g=membership(state.groups,id);return table(g).find(r=>r.id===id)??{p:0,f:0,a:0};}
function es56Cmp(x,y){const a=es56Row(x),b=es56Row(y);return b.p-a.p||(b.f-b.a)-(a.f-a.a)||b.f-a.f||x-y;}
function es56Cands(k,tierOf){
  const target=k==='P'?1:2;
  const ok=id=>!parentOf.has(id)||(tierOf.get(parentOf.get(id))??9)<target;
  const el=ES56_T[k].z.map(g=>table(g).map(r=>r.id).filter(ok));
  return {up:el.map(e=>e[0]).filter(x=>x!=null),run:el.map(e=>e[1]).filter(x=>x!=null)};
}
function es56Plan(){
  const G=state.groups,tierOf=new Map();
  for(const g of [1,23,24,25,26])for(const id of G[g])tierOf.set(id,es56Tier(g));
  const drop1=table(1).slice(-3).map(r=>r.id);
  drop1.forEach(id=>tierOf.set(id,2));
  const candP=es56Cands('P',tierOf),oP=es56Get('P');
  let upP;
  if(oP&&!oP.none)upP=[...oP.up,oP.w??[oP.a,oP.b].sort(es56Cmp)[0]];
  else upP=[...candP.up,candP.run.length?[...candP.run].sort(es56Cmp)[0]:null];
  upP=upP.filter(x=>x!=null);
  upP.forEach(id=>tierOf.set(id,1));
  const downP=[];
  for(const z of [23,24]){
    const ranked=table(z).map(r=>r.id).reverse().filter(id=>!upP.includes(id));
    const forced=ranked.filter(id=>parentOf.has(id)&&(tierOf.get(parentOf.get(id))??9)>=2);
    downP.push(...[...forced,...ranked.filter(id=>!forced.includes(id))].slice(0,2));
  }
  downP.forEach(id=>tierOf.set(id,3));
  const candB=es56Cands('B',tierOf),oB=es56Get('B');
  const upB=(oB&&!oB.none?[...oB.up,oB.a,oB.b]:[...candB.up,...candB.run]).filter(x=>x!=null);
  return {drop1,upP,downP,upB,candP,candB};
}
function es56Next(groups){
  if(!es56On())return groups;
  try{
    const G=state.groups,pl=es56Plan();
    const okSizes=pl.drop1.length===3&&pl.upP.length===3&&pl.downP.length===4&&pl.upB.length===4;
    if(!okSizes){console.error('V5.56: subidas/descidas incompletas',pl);return groups;}
    const ok=G[1].filter(id=>!pl.drop1.includes(id)).concat(pl.upP);
    const plata=[...G[23],...G[24]].filter(id=>!pl.upP.includes(id)&&!pl.downP.includes(id)).concat(pl.drop1,pl.upB);
    const bronce=[...G[25],...G[26]].filter(id=>!pl.upB.includes(id)).concat(pl.downP);
    const prevN=id=>{const g=membership(G,id);return g===23||g===25?0:1;};
    const zone=id=>ES56_ZONE[clubs[id].name]??2;
    const split=(ids,a,b)=>{
      ids.sort((x,y)=>zone(x)-zone(y)||prevN(x)-prevN(y)||x-y);
      const n=initialGroups[a].length;return [ids.slice(0,n),ids.slice(n)];
    };
    const [pN,pS]=split(plata,23,24),[bN,bS]=split(bronce,25,26);
    const out=[[1,ok],[23,pN],[24,pS],[25,bN],[26,bS]];
    if(out.some(([g,ids])=>ids.length!==initialGroups[g].length||new Set(ids).size!==ids.length)){console.error('V5.56: tamanhos errados',out);return groups;}
    for(const [g,ids] of out)groups[g]=ids;
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return es56Next(prev());})(nextPortugueseGroups);

// --- eliminatórias de subida a duas mãos ---
function es56Ready(k){
  if(!es56On())return false;
  const z=ES56_T[k].z;
  if(z.some(g=>ld52Played(g)<ld52R(g)))return false;
  if((ld52S().pp??[]).some(x=>z.includes(x[0])))return false;
  return k==='P'||es56Get('P')?.w!=null||es56Get('P')?.none===true;
}
function es56Fix(k,o,leg){
  const home=leg===1?o.a:o.b,away=leg===1?o.b:o.a;
  return {home,away,label:ES56_T[k].label,round:leg,knockout:false,neutral:false,stage:'Eliminatória · '+leg+'.ª mão',es56:k};
}
function es56Mine(k,o){const me=state.team,z=ES56_T[k].z;return o&&(o.a===me||o.b===me||o.up?.includes(me)||z.includes(membership(state.groups,me)));}
function es56Create(k){
  const pl=es56Plan(),c=k==='P'?pl.candP:pl.candB,T=ES56_T[k];
  const S=(state.es56&&state.es56.y===state.year)?state.es56:(state.es56={y:state.year});
  if(c.run.length<2){S[k]={none:true,up:c.up,games:[]};return S[k];}
  const [better,worse]=[...c.run].sort(es56Cmp);
  const o=S[k]={up:c.up,a:worse,b:better,games:[],w:null,l:null};
  try{
    if(es56Mine(k,o)){
      const dd=leg=>calendarFormat.format(es56Date(k,leg)).slice(0,5);
      const ups=c.up.map(id=>club(id)).join(' e ');
      const text=k==='P'?
        'Acabou a fase regular da '+T.lig+'. '+ups+' sobem diretamente à OK Liga. A terceira vaga joga-se a duas mãos entre '+club(worse)+' e '+club(better)+
          ': 1.ª mão a '+dd(1)+' em casa '+jrDo(worse)+', 2.ª mão a '+dd(2)+' em casa '+jrDo(better)+'. Em caso de empate no agregado há prolongamento e penáltis.':
        'Acabou a fase regular da '+T.lig+'. Sobem à OK Liga Plata '+ups+', '+club(better)+' e '+club(worse)+'. Os dois segundos jogam ainda a eliminatória a duas mãos ('+dd(1)+' e '+dd(2)+
          '): o vencedor fica com a vaga da Bronce e o vencido com a vaga da Federação Catalana.';
      pushNews({kind:'club',mine:[worse,better,...c.up].includes(state.team),team:[worse,better].includes(state.team)?state.team:better,
        subj:T.lig+': '+(k==='P'?'eliminatória de subida definida':'subidas à OK Liga Plata definidas'),text});
    }
  }catch(e){console.error(e);}
  return o;
}
function es56Resolve(o,g,live){
  const f=o.games[0];if(!f)return g;
  let a=g.a+f.b,b=g.b+f.a;
  g.aggregate=[a,b];g.penalties=false;
  if(a===b){
    const extra=live?.et?[live.et.a??0,live.et.b??0]:[poisson(.6),poisson(.6)];
    g.extraTime=extra;a+=extra[0];b+=extra[1];g.aggregate=[a,b];
  }
  if(a===b){g.penalties=true;applyShootout(g,live?.so?.done?live:null);}
  else g.winner=a>b?g.home:g.away;
  return g;
}
function es56News(k,o,leg){
  const me=state.team,T=ES56_T[k];
  if(o.a!==me&&o.b!==me){
    if(leg===2&&es56Mine(k,o))try{pushNews({kind:'club',mine:false,team:o.w,subj:club(o.w)+' vence a eliminatória '+(k==='P'?'e sobe à OK Liga':'da '+T.lig),
      text:jrO(o.w,true)+' afastou '+jrO(o.l)+' no agregado ('+o.games[1].aggregate.join('–')+(o.games[1].penaltyScore?', '+o.games[1].penaltyScore.join('–')+' nos penáltis':'')+')'+
        (k==='P'?' e joga a OK Liga na próxima época.':'. Os dois sobem à OK Liga Plata.')});}catch(e){console.error(e);}
    return;
  }
  const opp=o.a===me?o.b:o.a,g=o.games[leg-1];
  let subj,text;
  if(leg===1){
    const mine=g.home===me?g.a:g.b,their=g.home===me?g.b:g.a;
    subj=T.label+': '+club(me)+' '+(mine>their?'vence':mine<their?'perde':'empata')+' a 1.ª mão';
    text='1.ª mão frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+calendarFormat.format(es56Date(k,2)).slice(0,5)+', '+(o.b===me?'em casa':'fora')+'.';
  }else{
    const won=o.w===me,ag=g.aggregate.join('–')+(g.penaltyScore?', '+g.penaltyScore.join('–')+' nos penáltis':'');
    subj=won?(k==='P'?club(me)+' sobe à OK Liga!':club(me)+' vence a eliminatória da Bronce'):(k==='P'?club(me)+' falha a subida à OK Liga':club(me)+' perde a eliminatória da Bronce');
    text=(won?'Afastou '+jrO(opp)+' no agregado ('+ag+')':'Foi afastado pel'+(jrFem(opp)?'a ':'o ')+club(opp)+' no agregado ('+ag+')')+
      (k==='P'?(won?' e joga a OK Liga na próxima época.':'. Fica na OK Liga Plata.'):'. Sobe à OK Liga Plata na mesma'+(won?'.':', com a vaga da Federação Catalana.'));
  }
  try{pushNews({kind:'club',mine:true,team:me,subj,text});}catch(e){console.error(e);}
}
function es56CatchUp(day){
  if(!es56On())return 0;
  const me=ld52Me();let n=0;
  for(const k of ['P','B']){
    let o=es56Get(k);
    if(!o){if(!es56Ready(k))continue;o=es56Create(k);if(!o)continue;}
    if(o.none||o.w!=null)continue;
    for(let leg=o.games.length+1;leg<=2;leg++){
      const f=es56Fix(k,o,leg);
      if(es56Date(k,leg)>day)break;
      if(me!=null&&(f.home===me||f.away===me)&&!(state.playedMatches??[]).some(m=>m.label===f.label&&m.round===f.round&&m.home===f.home&&m.away===f.away))break;
      const g=play(f.home,f.away,f.label,f.round,false,f);
      g.stage??=f.stage;
      if(leg===2){
        const L=ES56C.live&&ES56C.live.label===f.label&&ES56C.live.round===2?ES56C.live:null;ES56C.live=null;
        es56Resolve(o,g,L);
      }
      o.games.push(g);
      if(f.home===state.team||f.away===state.team)state.latest.push(g);
      if(leg===2){o.w=g.winner;o.l=o.w===o.a?o.b:o.a;}
      es56News(k,o,leg);n++;
    }
  }
  return n;
}
function es56Own(){
  if(typeof unemp==='function'&&unemp())return [];
  const out=[];
  for(const k of ['P','B']){const o=es56Get(k);if(o&&!o.none&&o.w==null&&(o.a===state.team||o.b===state.team))out.push(es56Fix(k,o,o.games.length+1));}
  return out;
}
function es56Done(){
  if(!es56On())return true;
  for(const k of ['P','B']){const o=es56Get(k);if(!o||(!o.none&&o.w==null))return false;}
  return true;
}
ld52CatchUp=(prev=>function(day){return prev(day)+es56CatchUp(day);})(ld52CatchUp);
ld52OwnLeague=(prev=>function(){return prev().concat(es56Own());})(ld52OwnLeague);
ld52AllDone=(prev=>function(){return prev()&&es56Done();})(ld52AllDone);
ld52Key=(prev=>function(){return prev()+'|e'+['P','B'].map(k=>{const o=es56Get(k);return o?o.games.length:'-';}).join(',');})(ld52Key);
ld52Idle=(prev=>function(){
  const t=prev();
  if(state.round<seasonLength||es56Done())return t;
  let m=Infinity;
  for(const k of ['P','B']){
    const o=es56Get(k);
    if(!o)m=Math.min(m,es56Date(k,1));
    else if(!o.none&&o.w==null)m=Math.min(m,es56Date(k,o.games.length+1));
  }
  return Number.isFinite(m)?Math.min(t,Math.max(m,state.today??m)):t;
})(ld52Idle);
ld52Cup=(prev=>function(game,year,t){const p=es56Day(game,year);return p!=null?p:prev(game,year,t);})(ld52Cup);
teamCalendar=(prev=>function(){
  const list=prev();
  if(ES56C.hide)return list;
  const own=g=>g.home===state.team||g.away===state.team,add=[];
  for(const k of ['P','B']){const o=es56Get(k);if(o?.games)add.push(...o.games.filter(own));}
  add.push(...es56Own());
  const extra=add.filter(g=>!list.some(x=>x.label===g.label&&x.round===g.round&&x.home===g.home));
  return extra.length?[...list,...extra].sort((a,b)=>fixtureDay(a)-fixtureDay(b)):list;
})(teamCalendar);
competitionGoals=(prev=>function(){ES56C.hide=true;try{return prev();}finally{ES56C.hide=false;}})(competitionGoals);
play=(prev=>function(...a){
  const g=prev.apply(this,a);
  if(g&&es56Kind(g.label)&&typeof JR!=='undefined'){if(JR.col&&JR.col.at(-1)===g)JR.col.pop();if(JR.tor)delete JR.tor[g.label];}
  return g;
})(play);
tieRules=(prev=>function(live){
  const k=es56Kind(live?.label);
  if(!k||live.round!==2)return prev(live);
  const f=es56Get(k)?.games?.[0];
  if(!f)return prev(live);
  return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};
})(tieRules);
finishLive=(prev=>function(...a){
  const l=state?.match;
  if(l&&es56Kind(l.label)&&l.round===2)ES56C.live=l;
  return prev.apply(this,a);
})(finishLive);

// --- classificação: notas, cores e quadro da eliminatória ---
function es56Note(g){
  if(g===1)return 'Os 8 primeiros vão ao play-off do título. Os três últimos descem à OK Liga Plata.';
  if(g===23||g===24)return 'Sobe à OK Liga o primeiro de cada zona. Os segundos jogam uma eliminatória a duas mãos pela terceira vaga. Uma equipa B só sobe se a equipa principal estiver numa divisão acima. Descem à OK Liga Bronce os dois últimos de cada zona.';
  if(g===25||g===26)return 'Sobem à OK Liga Plata os dois primeiros de cada zona; os segundos jogam ainda uma eliminatória a duas mãos. Uma equipa B só sobe se a equipa principal estiver numa divisão acima. Não há descidas.';
  return null;
}
function es56Zones(g){
  if(g===1)return (i,n)=>i<8?'z-top':i>=n-3?'z-down':'';
  if(g===23||g===24)return (i,n)=>i<1?'z-top':i===1?'z-po':i>=n-2?'z-down':'';
  if(g===25||g===26)return (i,n)=>i<1?'z-top':i===1?'z-po':'';
  return null;
}
function es56Section(g){
  const k=g<=24?'P':'B',T=ES56_T[k],o=es56Get(k),dd=leg=>calendarFormat.format(es56Date(k,leg)).slice(0,5);
  const head='<header><span>Eliminatória de subida</span><small>Segundos das duas zonas · 1.ª mão a '+dd(1)+' em casa do pior classificado, 2.ª mão a '+dd(2)+'. Agregado; se empatar, prolongamento (2×5 min) e penáltis.'+
    (k==='B'?' Os dois sobem: o vencido fica com a vaga da Federação Catalana.':' O vencedor sobe à OK Liga.')+'</small></header>';
  if(!o)return '<section class="fx-month">'+head+'<p class="fx-empty">Fica definida no fim da fase regular.</p></section>';
  if(o.none)return '<section class="fx-month">'+head+'<p class="fx-empty">Sem eliminatória esta época (faltam equipas elegíveis).</p></section>';
  const entries=[1,2].map(leg=>{const g0=o.games[leg-1];return {label:leg+'.ª mão',played:!!g0,games:[g0?{...g0,label:T.label}:es56Fix(k,o,leg)]};});
  const champ=o.w!=null?'<div class="comp-champ">'+crestBadge(o.w,26)+'<span>'+(k==='P'?'Sobe à OK Liga':'Vence a eliminatória')+' · <strong>'+esc(club(o.w))+'</strong></span></div>':'';
  return '<section class="fx-month">'+head+champ+resultTabs('es56-'+k,entries)+'</section>';
}
standings=(prev=>function(){
  const out=prev();
  if(![23,24,25,26].includes(league)||compView==='hist')return out;
  try{return out+es56Section(league);}catch(e){console.error(e);return out;}
})(standings);

// --- gravações antigas: entram os 54 clubes novos ---
function es56Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==initialGroups.length-4)return;
  const first=initialGroups[23][0],newIds=initialGroups.slice(23).flat();
  if(newIds.some(id=>id<first)||s.groups.flat().some(id=>newIds.includes(id)))return;
  const year=Number.isInteger(s.year)?s.year:2026;
  const ref=initialPlayers().filter(p=>newIds.includes(p.team));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(23).map(g=>[...g]));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.es56mig=year;
}
validate=(prev=>function(s,...a){try{es56Migrate(s);}catch(e){console.error(e);}return prev.call(this,s,...a);})(validate);
"""
JS = JS.replace('__ZONE__', json.dumps(zone, ensure_ascii=False)).replace('__CAL__', json.dumps(cal, ensure_ascii=False)) \
       .replace('__LOC__', json.dumps(loc, ensure_ascii=False))
CSS = ".fx-table tr.z-po .pos{background:#b8892c;color:#fff}\n"

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.56 aplicado:", len(zone), "zonas,", len(loc), "localizações")
