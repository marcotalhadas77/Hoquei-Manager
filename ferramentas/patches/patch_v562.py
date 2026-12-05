"""V5.62 · Alemanha: 1. Bundesliga, 2. Bundesliga, Regionalliga West, DRIV-Pokal e Supercup (prévia `versoes/previa_alemanha.html`
aprovada pelo utilizador a 05/12/2026, «Aprovo tudo»; Supercup: «Sim, pôr»).
Dados: plataforma da federação (DRIV, spielplan.rollhockey.de) → `ferramentas/alemanha_baixar.py` → `base/alemanha/driv_jogos.json`
→ `ferramentas/alemanha_dados.py` → `base/alemanha/alemanha.json` → `ferramentas/build_db.py` (15 clubes novos no fim da lista, grupos
41 '2. Bundesliga' e 42 'Regionalliga West'; 189 jogadores das fichas dos jogos; emblemas em `base/emblemas/`). Os 13 árbitros ficam.
- 1. Bundesliga (grupo 6, 6 equipas): 3 voltas, 15 jornadas nas datas reais. Sem empates: prolongamento e penáltis; vitória 3 pontos,
  vitória no prolongamento/penáltis 2, derrota no prolongamento/penáltis 1. Play-off do título (`dpo`): 1.º e 2.º diretos às meias,
  quartos 3.º×6.º e 4.º×5.º; tudo à melhor de 3, jogo 1 em casa do pior classificado, jogos 2 e 3 em casa do melhor. O 6.º desce.
- 2. Bundesliga (grupo 41, 4 equipas): 3 voltas, 9 jornadas reais, mesmos pontos. Final Four (`df4`) em casa do 1.º, meias 1.º×4.º e
  2.º×3.º e final. O vencedor sobe (equipas B nunca sobem à 1.ª; se não puder, sobe a melhor equipa principal). O 4.º desce.
- Regionalliga West (grupo 42, 11 equipas, 7 equipas B): 2 voltas, datas reais (12/09–05/06), com empates. Sobe a melhor equipa que
  possa subir (uma equipa B só se a principal estiver na 1.ª). Não há descidas.
- DRIV-Pokal (`dpk`): 2026/27 com o quadro real (1.ª eliminatória 14/11, quartos 05/12, meias a duas mãos 13 e 14/03, final a duas
  mãos 10 e 11/04). Épocas seguintes: as 6 da 1.ª, as 2 primeiras da 2.ª e as 2 primeiras da Regionalliga; as 4 mais fracas jogam a
  1.ª eliminatória; jogo único em casa da divisão mais baixa; 2.ª mão em casa da divisão mais alta.
- Supercup (`dsc`): Final Four. 2026/27 real em Walsum (06, 07 e 08/11: Cronenberg–Walsum, Düsseldorf-Nord–Herringen). Épocas
  seguintes: campeão e finalista do play-off + finalistas da Pokal (vagas livres para os melhores da fase regular), no pavilhão de um
  dos participantes.
- Motor: o das provas de Itália (`IT59_*`, patch v559), com chaves novas. Jogos do campeonato no dia de taça de uma equipa passam
  para o dia livre seguinte. Gravações antigas recebem os clubes novos (`de62Migrate`); as provas novas começam na época seguinte."""
import json, pathlib, re, sys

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

DE = json.loads((ROOT / 'base' / 'alemanha' / 'alemanha.json').read_text(encoding="utf-8"))
def dates(lst):
    return {'jornadas': {str(i + 1): d for i, d in enumerate(lst)}, 'total': len(lst)}
cal = {
    '1. Bundesliga': dates(['2026-10-03', '2026-10-10', '2026-10-17', '2026-10-24', '2026-10-31', '2026-11-21', '2026-12-12',
                            '2027-01-16', '2027-01-23', '2027-01-30', '2027-02-13', '2027-02-27', '2027-04-03', '2027-04-17',
                            '2027-04-24']),
    '2. Bundesliga': dates(['2026-10-10', '2026-10-17', '2026-11-21', '2027-01-16', '2027-01-30', '2027-02-13', '2027-03-20',
                            '2027-04-17', '2027-05-08']),
    # 11 equipas = 22 jornadas: os 22 fins de semana com mais jogos no calendário real (12/09/2026–05/06/2027)
    'Regionalliga West': dates(['2026-09-12', '2026-09-26', '2026-10-10', '2026-10-17', '2026-11-14', '2026-11-21', '2026-12-05',
                                '2026-12-19', '2027-01-09', '2027-01-23', '2027-01-30', '2027-02-06', '2027-02-20', '2027-03-06',
                                '2027-03-20', '2027-04-03', '2027-04-10', '2027-04-24', '2027-05-01', '2027-05-08', '2027-05-22',
                                '2027-06-05']),
}
NAT = {'Jordi Molet': 'Espanha', 'José Aleixo': 'Portugal', 'Johan van Diejen': 'Países Baixos',
       'Sjef J.F. van Pruissen': 'Países Baixos', 'Paolo Nicolai': 'Itália'}
loc, coaches = [], {}
for c in DE['bl1'] + DE['clubes']:
    if c['lat'] is None: raise SystemExit('sem coordenadas: ' + c['nome'])
    loc.append([c['nome'], c['cidade'], round(c['lat'], 5), round(c['lng'], 5)])
    n = (c.get('treinador') or '').strip()
    if n and ' ' in n:
        first, last = n.split(' ', 1)
        coaches[c['nome']] = {'first': first, 'last': last, 'nationality': NAT.get(n, 'Alemanha'), 'titles': []}
names = {c['nome'] for c in DE['clubes']} | {c['nome'] for c in DE['bl1']}
REAL = ['IGR Remscheid', 'RESG Walsum', 'HSV Krefeld', 'RSC Gera', 'RSC Darmstadt', 'RHC Recklinghausen', 'Germania Herringen',
        'Dusseldorf-Nord B', 'RSC Cronenberg', 'Dusseldorf-Nord']
miss = [n for n in REAL if n not in names]
if miss: raise SystemExit('clubes do quadro real em falta: ' + ', '.join(miss))

# --- texto do jogo ---
once("'Nationale 3 · HDF/Île-de-France'];", "'Nationale 3 · HDF/Île-de-France','2. Bundesliga','Regionalliga West'];", 'leagues')
once("const division=group=>group===0||group===1||group===3||group===4?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35?2:3;",
     "const division=group=>group===0||group===1||group===3||group===4||group===6?1:second.includes(group)||group===23||group===24||group===27||group===28||group===35||group===41?2:3;", 'division')
for old, label in [
        ("return clubs[id].country<=1||clubs[id].country===3||clubs[id].country===4?division(group):1;", 'clubTier'),
        ("const movement=clubs[state.team].country<=1||clubs[state.team].country===3||clubs[state.team].country===4?Math.sign", 'movement'),
        ("(clubs[s.team].country<=1||clubs[s.team].country===3||clubs[s.team].country===4)&&", 'survival'),
        ("const status=c.country<=1||c.country===3||c.country===4?(tier===1?", 'status'),
        ("clubs[team]?.country<=1||clubs[team]?.country===3||clubs[team]?.country===4?clubTier", 'trTier'),
        ("(clubs[buyer].country<=1||clubs[buyer].country===3||clubs[buyer].country===4)&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier", 'block-desce'),
        ("const movesDown=(clubs[buyer].country<=1||clubs[buyer].country===3||clubs[buyer].country===4)&&seller!==freeAgent", 'movesDown'),
        ("(clubs[state.team].country<=1||clubs[state.team].country===3||clubs[state.team].country===4?' · '+leagues[teamGroup()]:'')", 'identity')]:
    pre = re.search(r'\|\|([^|]*?)country===4', old).group(1)
    once(old, old.replace(pre + 'country===4', pre + 'country===4||' + pre + 'country===6'), label)
once("três divisões em Portugal, Espanha, França e Itália.", "três divisões em Portugal, Espanha, França, Itália e Alemanha.", 'setup-texto')
once("(s.es56mig!==undefined||s.it59mig!==undefined||s.fr61mig!==undefined||(i>=playerCount?",
     "(s.es56mig!==undefined||s.it59mig!==undefined||s.fr61mig!==undefined||s.de62mig!==undefined||(i>=playerCount?", 'academy-check')
# migração de França: só os grupos de França (a Alemanha tem a sua)
once("const newIds=initialGroups.slice(35).flat().filter(id=>!s.groups.some(g=>g.includes(id)));",
     "const newIds=initialGroups.slice(35,41).flat().filter(id=>!s.groups.some(g=>g.includes(id)));", 'fr61-ids')
once("s.groups.push(...initialGroups.slice(35).map(g=>g.filter(id=>newIds.includes(id))));",
     "s.groups.push(...initialGroups.slice(35,41).map(g=>g.filter(id=>newIds.includes(id))));", 'fr61-push')
# Alemanha entra nas listas de países com taças
every("[0,1,3,4].map(id=>option(id,countries[id],", "[0,1,3,4,6].map(id=>option(id,countries[id],", 4, 'cup-select')
every("[0,1,3,4].includes(Number(el.value))", "[0,1,3,4,6].includes(Number(el.value))", 2, 'cup-country')
every("[0,1,3,4].includes(i)?countryCups(i)", "[0,1,3,4,6].includes(i)?countryCups(i)", 2, 'menu')
once("for(const i of [own,0,1,3,4].filter(", "for(const i of [own,0,1,3,4,6].filter(", 'ixCompIndex')

JS = r"""
// ===== V5.62 · Alemanha: 1. Bundesliga, 2. Bundesliga, Regionalliga West, DRIV-Pokal e Supercup =====
SU56[6]=[6,41,42];
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
LD52C.clear();LD52E.clear();
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===6&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(6)});
}
for(const [k,v] of Object.entries(__COACH__))if(!realCoaches[k])realCoaches[k]=v;
const DE62_ND=[6,41],DE62_K=new Set(['dsc','dpk','dpo','df4']);
function de62On(){return Array.isArray(state?.groups?.[42]);}
function de62Active(){return de62On()&&state.de62s===state.year;}
function de62ND(label){return label===leagues[6]||label===leagues[41];}
function de62By(n){return clubs.find(c=>c.country===6&&c.name===n)?.id;}
function de62Tier(id,G=state.groups){const g=membership(G,id);return g===6?1:g===41?2:g===42?3:9;}
function de62H(){return state.de62h??={};}
function de62Dd(t){return calendarFormat.format(t).slice(0,5);}
// as provas novas só começam numa época que já começou com a Alemanha completa
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(Array.isArray(s?.groups?.[42]))s.de62s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
fr61Do=(prev=>function(label){return /^(2\. Bundesliga|Regionalliga)/.test(String(label))?'da '+label:prev(label);})(fr61Do);
// --- 3 voltas na 1. e na 2. Bundesliga ---
ld52R=(prev=>function(g){const r=prev(g);return DE62_ND.includes(g)&&de62On()&&r%2===0?r/2*3:r;})(ld52R);
leagueSchedule=(prev=>function(g){
  const s=prev(g);
  if(!DE62_ND.includes(g)||!de62On()||!s.length)return s;
  return s.concat(s.slice(0,s.length/2).map(r=>r.map(([h,a])=>[h,a])));
})(leagueSchedule);
// --- sem empates: prolongamento e penáltis; pontos 3 / 2 / 1 / 0 ---
function de62Table(teams,games){
  const rows=teams.map(id=>({id,j:0,v:0,e:0,d:0,f:0,a:0,p:0})),by=new Map(rows.map(r=>[r.id,r]));
  for(const g of games){
    const h=by.get(g.home),a=by.get(g.away);if(!h||!a)continue;
    const x=g.a+(g.extraTime?.[0]??0),y=g.b+(g.extraTime?.[1]??0);
    h.j++;a.j++;h.f+=x;h.a+=y;a.f+=y;a.a+=x;
    const w=x>y?g.home:y>x?g.away:(g.winner??null);
    if(w==null){h.e++;a.e++;h.p++;a.p++;continue;}
    const W=w===g.home?h:a,L=w===g.home?a:h;
    W.v++;L.d++;
    if(g.extraTime||g.penalties||g.penaltyScore){W.p+=2;L.p+=1;}else W.p+=3;
  }
  return rows.sort((a,b)=>b.p-a.p||(b.f-b.a)-(a.f-a.a)||b.f-a.f||a.id-b.id);
}
function de62Raw(g){return de62Table(groupTeams(g),state.games.filter(x=>x.label===leagues[g]));}
table=(prev=>function(group){
  if(!DE62_ND.includes(group)||!de62On())return prev(group);
  const rows=de62Raw(group);
  const o=de62Active()?it59Get(group===6?'dpo':'df4'):null;
  if(!o||o.champion==null)return rows;
  const top=[o.champion,o.finalist];
  return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
})(table);
function de62OT(label,knockout){return de62On()&&(de62ND(label)||Boolean(knockout)&&DE62_K.has(IT59_K[label]));}
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  if(!de62OT(label,knockout))return prev.apply(this,arguments);
  const g=prev.call(this,home,away,label,round,false,fixture);
  if(!g||g.de62||state.playedMatches.includes(g))return g;
  g.de62=1;
  if(knockout)g.knockout=true;
  if(g.a===g.b&&!g.extraTime&&!g.penaltyScore){
    const e=[poisson(.6),poisson(.6)];g.extraTime=e;
    if(e[0]!==e[1])g.winner=e[0]>e[1]?home:away;
    else{g.penalties=true;applyShootout(g);}
  }
  return g;
})(play);
// jogo ao vivo: prolongamento (2×5 min) e penáltis
createLiveMatch=(prev=>function(...a){
  const m=prev.apply(this,a);
  try{if(m&&m.slot===undefined&&de62On()&&de62ND(m.label))m.knockout=true;}catch(e){console.error(e);}
  return m;
})(createLiveMatch);
applyShootout=(prev=>function(game,live){
  if(live?.et&&!game.aggregate&&(de62ND(game.label)||DE62_K.has(IT59_K[game.label]))){
    const x=live.et.a??0,y=live.et.b??0;game.extraTime=[x,y];
    if(x!==y){game.penalties=false;game.winner=x>y?game.home:game.away;return;}
  }
  return prev(game,live);
})(applyShootout);
function de62Leg2(live){
  if(IT59_K[live?.label]!=='dpk'||!it59Get('dpk'))return null;
  const sp=IT59_S.dpk[Math.floor(live.round/10)-1];
  if(!sp||sp.t!=='agg'||live.round%10!==2)return null;
  return it59Get('dpk').games.find(g=>g.round===live.round-1&&g.home===live.away&&g.away===live.home)??null;
}
tieRules=(prev=>function(live){
  if(live&&live.slot===undefined&&de62OT(live.label,live.knockout))return {first:null,agg:[live.a,live.b],extra:true,pens:true};
  const f=de62Leg2(live);if(!f)return prev(live);
  return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};
})(tieRules);
finishLive=(prev=>function(...a){const l=state?.match;if(l&&de62Leg2(l))IT59C.live=l;return prev.apply(this,a);})(finishLive);
// --- provas no motor das provas de Itália ---
Object.assign(IT59_LBL,{dsc:'DRIV-Supercup',dpk:'DRIV-Pokal',dpo:'Play-off da 1. Bundesliga',df4:'Final Four da 2. Bundesliga'});
for(const k of DE62_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('dsc','dpk','dpo','df4');
Object.assign(IT59_S,{
  dsc:[{name:'Meias-finais',t:'one',neutral:true,D:['2026-11-06']},{name:'Final',t:'one',neutral:true,D:['2026-11-08']}],
  dpk:[{name:'1.ª eliminatória',t:'one',D:['2026-11-14']},{name:'Quartos de final',t:'one',D:['2026-12-05']},
       {name:'Meias-finais',t:'agg',et:true,H:[0,1],D:['2027-03-13','2027-03-14']},
       {name:'Final',t:'agg',et:true,H:[0,1],D:['2027-04-10','2027-04-11']}],
  dpo:[{name:'Quartos de final',t:'bo',W:2,H:[0,1,1],D:['2027-05-01','2027-05-08','2027-05-09']},
       {name:'Meias-finais',t:'bo',W:2,H:[0,1,1],D:['2027-05-15','2027-05-22','2027-05-23']},
       {name:'Final',t:'bo',W:2,H:[0,1,1],D:['2027-05-29','2027-06-05','2027-06-06']}],
  df4:[{name:'Meias-finais',t:'one',neutral:true,D:['2027-05-15']},{name:'Final',t:'one',neutral:true,D:['2027-05-16']}]
});
// a 2.ª meia-final da Supercup é no dia seguinte à 1.ª
it59FixDay=(prev=>function(f,year){
  const d=prev(f,year);
  if(d==null||!f||IT59_K[f.label]!=='dsc'||f.round!==11)return d;
  // pela dupla de equipas (o jogo ao vivo gravado não guarda o n.º da série)
  const i=(state?.it59?.dsc?.st?.[0]??[]).findIndex(z=>z.a===f.home&&z.b===f.away||z.a===f.away&&z.b===f.home);
  return (i<0?f.ser:i)===1?d+DAY52:d;
})(it59FixDay);
// --- DRIV-Pokal ---
const DE62_REAL=[
  [['IGR Remscheid','RESG Walsum'],['HSV Krefeld','RSC Gera']],
  [['RSC Darmstadt','RHC Recklinghausen'],['Germania Herringen','W:0:0'],['Dusseldorf-Nord B','W:0:1'],['RSC Cronenberg','Dusseldorf-Nord']],
  [['W:1:1','W:1:2'],['W:1:0','W:1:3']],
  [['W:2:0','W:2:1']]];
// jogo único em casa da divisão mais baixa; a duas mãos, a 2.ª em casa da divisão mais alta
function de62Ser(st,i,x,y){
  const sp=IT59_S.dpk[st],tx=de62Tier(x),ty=de62Tier(y),coin=Math.random()<.5;
  if(sp.t==='one')return tx>ty||tx===ty&&coin?it59Ser(st,i,x,y):it59Ser(st,i,y,x);
  return tx<ty||tx===ty&&coin?it59Ser(st,i,x,y):it59Ser(st,i,y,x);
}
function de62Rank(id){
  const h=de62H()[state.year-1],t=de62Tier(id),L=t===1?h?.bl1:t===2?h?.bl2:h?.rl;
  const i=(L??[]).indexOf(id);
  return t*100+(i<0?50:i);
}
function de62PkCreate(){
  const G=state.groups,o=it59Make('dpk',[],[]);o.st=[];o.lab={};o.carry={};
  const lab=id=>['','1. BL','2. BL','RL'][de62Tier(id)]??'';
  if(state.year===2026){
    try{
      const r=x=>typeof x==='string'&&x.startsWith('W:')?x:de62By(x);
      const plan=DE62_REAL.map(st=>st.map(([a,b])=>[r(a),r(b)]));
      const ids=plan.flat(2).filter(x=>typeof x!=='string');
      if(ids.every(id=>id!=null&&de62Tier(id)<9)&&new Set(ids).size===ids.length){
        o.plan=plan;for(const id of ids)o.lab[id]=lab(id);
        o.st.push(plan[0].map(([a,b],i)=>it59Ser(0,i,a,b)));
        o.sh=it59Shift(o,IT59_S.dpk[0].D[0]);
        return it59Put('dpk',o);
      }
    }catch(e){console.error(e);}
  }
  const h=de62H()[state.year-1];
  const top2=(g,L)=>[...G[g]].sort((a,b)=>{const ia=(L??[]).indexOf(a),ib=(L??[]).indexOf(b);return (ia<0?99:ia)-(ib<0?99:ib)||clubBase(clubs[b])-clubBase(clubs[a])||a-b;}).slice(0,2);
  const P=[...G[6],...top2(41,h?.bl2),...top2(42,h?.rl)];
  for(const id of P)o.lab[id]=lab(id);
  const ord=[...P].sort((a,b)=>de62Rank(b)-de62Rank(a));
  const nw=Math.max(0,Math.min(ord.length,2*(P.length-8)));
  const weak=ord.slice(0,nw),strong=ord.slice(nw);
  o.st.push(fr61Pairs(shuffled(weak),false).map(([x,y],i)=>de62Ser(0,i,x,y)));
  o.carry[1]=strong;
  o.sh=it59Shift(o,IT59_S.dpk[0].D[0]);
  return it59Put('dpk',o);
}
it59Advance=(prev=>function(k,o){
  if(k==='dpo'&&o?.k==='dpo'&&o.st.length===1){
    const W=o.st[0].map(s=>s.w).sort((x,y)=>(o.seed[x]??99)-(o.seed[y]??99));
    o.st.push([it59Pair(o,o.seeds[0],W[1],1,0),it59Pair(o,o.seeds[1],W[0],1,1)]);
    return;
  }
  if(k!=='dpk'||o?.k!=='dpk')return prev(k,o);
  const st=o.st.length-1,ser=o.st[st];
  if(st>=IT59_S.dpk.length-1)return prev(k,o);
  const nx=st+1;let next;
  if(o.plan?.[nx])next=o.plan[nx].map(([a,b],i)=>it59Ser(nx,i,fr61Ref(o,a),fr61Ref(o,b)));
  else{
    const teams=[...ser.map(s=>s.w),...(o.carry?.[nx]??[])].filter(x=>x!=null);
    next=fr61Pairs(shuffled(teams),false).map(([x,y],i)=>de62Ser(nx,i,x,y));
  }
  o.st.push(next);
  de62DrawNews(o,nx);
})(it59Advance);
// --- Supercup, play-off e Final Four ---
function de62Host(list){
  const pool=list.filter(id=>travelLocations.has(id));if(!pool.length)return list[0]??null;
  const w=id=>Math.max(150,clubArenas.get(id)?.capacity??300);
  let r=Math.random()*pool.reduce((s,id)=>s+w(id),0);
  for(const id of pool){r-=w(id);if(r<=0)return id;}
  return pool[0];
}
function de62Create(k){
  const G=state.groups;
  if(k==='dpk')return de62PkCreate();
  if(k==='dsc'){
    let pairs=null,host=null;
    if(state.year===2026){
      const s=['RSC Cronenberg','RESG Walsum','Dusseldorf-Nord','Germania Herringen'].map(de62By);
      if(s.every(id=>id!=null&&G[6].includes(id))){pairs=[[s[0],s[1]],[s[2],s[3]]];host=s[1];}
    }
    if(!pairs){
      const h=de62H()[state.year-1],list=[];
      const add=id=>{if(Number.isInteger(id)&&clubs[id]&&!parentOf.has(id)&&!list.includes(id))list.push(id);};
      for(const id of [...(h?.po??[]),...(h?.pk??[]),...(h?.bl1??[])])if(list.length<4)add(id);
      for(const id of [...G[6]].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(list.length<4)add(id);
      if(list.length<4)return it59Put(k,{y:state.year,k,none:true,done:true});
      pairs=[[list[0],list[3]],[list[1],list[2]]];host=de62Host(list);
    }
    const seeds=pairs.flat(),o=it59Make(k,seeds,pairs.map(([a,b],i)=>it59Ser(0,i,a,b)));
    o.lab=Object.fromEntries(seeds.map(id=>[id,'']));o.host=host;
    o.sh=it59Shift(o,IT59_S.dsc[0].D[0]);return it59Put(k,o);
  }
  if(k==='dpo'){
    if(it59Pend(6))return null;
    const s=de62Raw(6).map(r=>r.id).slice(0,6);if(s.length<6)return it59Put(k,{y:state.year,k,none:true,done:true});
    const o=it59Make(k,s,[it59Ser(0,0,s[2],s[5],3,6),it59Ser(0,1,s[3],s[4],4,5)]);
    o.lab=Object.fromEntries(s.map((id,i)=>[id,(i+1)+'.º']));
    o.sh=it59Shift(o,IT59_S.dpo[0].D[0]);return it59Put(k,o);
  }
  if(k==='df4'){
    if(it59Pend(41))return null;
    const s=de62Raw(41).map(r=>r.id).slice(0,4);if(s.length<4)return it59Put(k,{y:state.year,k,none:true,done:true});
    const o=it59Make(k,s,[it59Ser(0,0,s[0],s[3],1,4),it59Ser(0,1,s[1],s[2],2,3)]);
    o.lab=Object.fromEntries(s.map((id,i)=>[id,(i+1)+'.º']));o.host=s[0];
    o.sh=it59Shift(o,IT59_S.df4[0].D[0]);return it59Put(k,o);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!DE62_K.has(k))return prev(k);
  if(!de62Active())return null;
  try{return de62Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
function de62Done(){if(!de62Active())return true;for(const k of DE62_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&de62Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&DE62_K.has(o.k))return clubs[state.team]?.country===6||Object.keys(o.lab??{}).map(Number).includes(state.team)||(o.seeds??[]).includes(state.team);
  return prev(o);
})(it59Near);
// --- locais: Supercup e Final Four no pavilhão do clube anfitrião ---
function de62HostOf(k){const o=it59Get(k);return o?.host??null;}
function de62VenueName(k){
  const id=de62HostOf(k);if(id==null)return null;
  const a=clubArenas.get(id)?.name;return a?a+' (pavilhão '+jrDo(id)+')':'pavilhão '+jrDo(id);
}
neutralVenue=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(k==='dsc'||k==='df4'){const id=de62HostOf(k);const c=id!=null?travelLocations.get(id)?.city:null;if(c)return c;}
  return prev(game);
})(neutralVenue);
// --- notícias ---
function de62News(o,subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===6)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function de62StageObj(n){return /^\d+\.ª/.test(n)?'a '+n:/^Meias/.test(n)?'as '+n.toLowerCase():'os '+n.replace(/^\w/,c=>c.toLowerCase());}
function de62DrawNews(o,st){
  const me=state.team,s=o.st[st]?.find(x=>x.a===me||x.b===me);if(!s)return;
  const sp=IT59_S.dpk[st],f=it59Next('dpk',s);if(!f)return;
  const opp=s.a===me?s.b:s.a,d=de62Dd(it59FixDay(f)),lab=o.lab?.[opp]?' ('+o.lab[opp]+')':'';
  const where=sp.t==='agg'?': 1.ª mão a '+d+' '+(f.home===me?'em casa':'fora')+', 2.ª mão a '+de62Dd(it59FixDay({...f,round:f.round+1}))+' '+(f.home===me?'fora':'em casa')+'.':
    ' a '+d+', '+(f.home===me?'em casa':'fora')+'.';
  de62News(o,'DRIV-Pokal: '+club(me)+' defronta '+jrO(opp)+' ('+sp.name.toLowerCase()+')',sp.name+' frente '+jrAo(opp)+lab+where,true);
}
function de62SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    const f=it59Next(k,s);if(!f)return;
    const d=de62Dd(it59FixDay(f));
    if(sp.t==='agg'){
      const g=o.games.at(-1),mg=g.home===me?g.a:g.b,og=g.home===me?g.b:g.a;
      de62News(o,L+': '+club(me)+' '+(mg>og?'vence':mg===og?'empata':'perde')+' a 1.ª mão',
        '1.ª mão '+(sp.name==='Final'?'da final':'das '+sp.name.toLowerCase())+' frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
      return;
    }
    if(sp.t==='bo'){
      const my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
      de62News(o,L+': '+(my===op?'série empatada '+my+'–'+op+' com '+jrO(opp):my>op?club(me)+' lidera a série por '+my+'–'+op:club(me)+' perde a série por '+my+'–'+op),
        sp.name+' frente '+jrAo(opp)+' (à melhor de 3). Próximo jogo a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
    }
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(won&&last){
    subj=club(me)+(k==='dpo'?' é campeão da Alemanha!':k==='df4'?' ganha a Final Four da 2. Bundesliga!':k==='dpk'?' ganha a DRIV-Pokal!':' ganha a DRIV-Supercup!');
    text='Venceu '+jrO(opp)+' na final.'+(k==='df4'?(parentOf.has(me)?' As equipas B não sobem à 1. Bundesliga.':' Sobe à 1. Bundesliga.'):'');
  }else if(won){subj=club(me)+' passa '+de62StageObj(sp.name)+' ('+L+')';text='Afastou '+jrO(opp)+'.';}
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.';}
  de62News(o,subj,text,true);
}
function de62CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=(o.seeds??[]).includes(me)||Object.keys(o.lab??{}).map(Number).includes(me);
  if(k==='dpk'){
    const yy=state.year+'/'+String(state.year+1).slice(-2),s0=o.st[0]??[],f0=s0[0]&&it59Next('dpk',s0[0]);
    de62News(o,'DRIV-Pokal '+yy+': quadro da 1.ª eliminatória',
      '1.ª eliminatória'+(f0?' a '+de62Dd(it59FixDay(f0)):'')+': '+s0.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. '+
      'Jogo único em casa da equipa da divisão mais baixa; as outras equipas entram nos quartos de final. Meias-finais e final a duas mãos.',mine);
    de62DrawNews(o,0);
    return;
  }
  if(k==='dsc'){
    const ser=o.st[0],v=de62VenueName('dsc'),f=it59Next('dsc',ser[0]);
    de62News(o,'DRIV-Supercup: Final Four definida','Meias-finais a '+de62Dd(it59FixDay(f))+' e no dia seguinte'+(v?', no '+v:'')+': '+ser.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. A final é a '+de62Dd(it59FixDay({...f,round:21,ser:0}))+'.',mine,o.seeds[0]);
    return;
  }
  if(k==='dpo'){
    const s0=o.st[0],f=it59Next('dpo',s0[0]);
    de62News(o,'Play-off da 1. Bundesliga: quadro definido','Acabou a fase regular. '+club(o.seeds[0])+' e '+club(o.seeds[1])+' vão diretos às meias-finais. Quartos de final (à melhor de 3, o 1.º jogo em casa do pior classificado): '+
      s0.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. Primeiro jogo a '+de62Dd(it59FixDay(f))+'.',mine,o.seeds[0]);
    return;
  }
  if(k==='df4'){
    const s0=o.st[0],f=it59Next('df4',s0[0]),v=de62VenueName('df4');
    de62News(o,'Final Four da 2. Bundesliga: '+club(o.host)+' recebe','Acabou a fase regular. Meias-finais a '+de62Dd(it59FixDay(f))+(v?' no '+v:'')+': '+s0.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+
      '. A final é no dia seguinte; o vencedor sobe à 1. Bundesliga.',mine,o.seeds[0]);
  }
}
function de62EndNews(k,o){
  if(!o||o.none||o.champion==null||o.champion===state.team)return;
  const what=k==='dpo'?' é campeão da Alemanha':k==='df4'?' ganha a Final Four da 2. Bundesliga':k==='dpk'?' ganha a DRIV-Pokal':' ganha a DRIV-Supercup';
  de62News(o,club(o.champion)+what,jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(DE62_K.has(k))return de62SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(DE62_K.has(k))return de62CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(DE62_K.has(k))return de62EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- dias das taças: o jogo do campeonato passa para o dia livre seguinte ---
const DE62T={st:null,key:'',m:new Map()};
function de62TeamDays(team){
  if(!de62Active())return null;
  const key=state.year+'|'+[...DE62_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??0):'-';}).join(',');
  if(DE62T.st!==state||DE62T.key!==key){
    DE62T.st=state;DE62T.key=key;DE62T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!DE62T.m.has(id))DE62T.m.set(id,new Set());DE62T.m.get(id).add(d);};
    for(const k of DE62_K){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(DE62_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return DE62T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:de62TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  if(de62Active()&&de62ND(game?.label))return null;
  const k=IT59_K[game?.label];
  if(!k||!DE62_K.has(k))return prev(game);
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=[...o.games].reverse()[0];
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:k==='dpo'?leagues[6]:k==='df4'?leagues[41]:game.label,kind:k==='dpo'||k==='df4'?'league':'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!de62Active())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['dpk','dsc']){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// guarda as classificações e os finalistas para a época seguinte (Supercup e entradas na Pokal)
advanceSeason=(prev=>function(...a){
  try{
    if(de62On()){
      const po=it59Get('dpo'),pk=it59Get('dpk'),H=de62H();
      H[state.year]={bl1:table(6).map(r=>r.id),bl2:de62Raw(41).map(r=>r.id),rl:table(42).map(r=>r.id),
        po:po&&po.champion!=null?[po.champion,po.finalist]:[],pk:pk&&pk.champion!=null?[pk.champion,pk.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- fim da época: subidas e descidas ---
function de62Plan(){
  const G=state.groups,r1=de62Raw(6).map(r=>r.id),r2=de62Raw(41).map(r=>r.id),r3=table(42).map(r=>r.id);
  const f4=it59Get('df4');
  let up2=f4&&!f4.none&&f4.champion!=null&&!parentOf.has(f4.champion)?f4.champion:null;
  if(up2==null)up2=r2.find(id=>!parentOf.has(id))??null;
  const down1=up2==null?[]:r1.slice(-1);
  const nB1=G[6].filter(id=>!down1.includes(id)).concat(up2==null?[]:[up2]);
  let nB2=G[41].filter(id=>id!==up2);
  const down2=up2==null?[]:[r2.filter(id=>nB2.includes(id)).at(-1)].filter(x=>x!=null);
  nB2=nB2.filter(id=>!down2.includes(id)).concat(down1);
  const tier=id=>nB1.includes(id)?1:nB2.includes(id)?2:3;
  // equipa B nunca na mesma divisão da principal (nem acima)
  const forced=nB2.filter(id=>parentOf.has(id)&&tier(parentOf.get(id))>=2);
  nB2=nB2.filter(id=>!forced.includes(id));
  const need=G[41].length-nB2.length;
  const okUp=id=>!parentOf.has(id)||tier(parentOf.get(id))<2;
  const up3=r3.filter(id=>okUp(id)&&!nB2.includes(id)).slice(0,need);
  nB2=nB2.concat(up3);
  const nRL=G[42].filter(id=>!up3.includes(id)).concat(down2,forced);
  return {up2,down1,down2,forced,up3,nB1,nB2,nRL};
}
function de62Season(groups){
  if(!de62On())return groups;
  try{
    const G=state.groups,pl=de62Plan();
    const before=[...G[6],...G[41],...G[42]],after=[...pl.nB1,...pl.nB2,...pl.nRL];
    if(after.length!==before.length||new Set(after).size!==after.length||pl.nB1.length!==G[6].length||pl.nB2.length!==G[41].length||!after.every(id=>before.includes(id))){console.error('V5.62: grupos errados',pl);return groups;}
    groups[6]=pl.nB1;groups[41]=pl.nB2;groups[42]=pl.nRL;
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return de62Season(prev());})(nextPortugueseGroups);
// --- classificações: notas, cores e quadros ---
const DE62_PTS='Sem empates: vitória 3 pontos; vitória no prolongamento ou nos penáltis 2; derrota no prolongamento ou nos penáltis 1.';
es56Note=(prev=>function(g){
  if(!de62On())return prev(g);
  if(g===6)return '3 voltas. 1.º e 2.º vão diretos às meias-finais do play-off do título; 3.º a 6.º jogam os quartos. O 6.º desce à 2. Bundesliga. '+DE62_PTS;
  if(g===41)return '3 voltas. Os 4 jogam a Final Four em casa do 1.º; o vencedor sobe à 1. Bundesliga (se for equipa B, sobe a melhor equipa principal). O 4.º desce à Regionalliga. '+DE62_PTS;
  if(g===42)return 'Sobe à 2. Bundesliga a melhor equipa que possa subir (uma equipa B só se a principal do clube estiver na 1. Bundesliga). Não há descidas.';
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(!de62On())return prev(g);
  if(g===6)return (i,n)=>i<2?'z-top':i===n-1?'z-down':'z-po';
  if(g===41)return (i,n)=>i===0?'z-top':i===n-1?'z-down':'';
  if(g===42){const rows=table(42).map(r=>r.id),ok=rows.find(id=>!parentOf.has(id)||de62Tier(parentOf.get(id))===1);return (i,n)=>rows[i]===ok?'z-top':'';}
  return prev(g);
})(es56Zones);
standings=(prev=>function(){
  const out=prev();
  if((league!==6&&league!==41)||compView==='hist'||!de62Active())return out;
  try{
    const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
    if(league===6)return out+it59BracketSection('dpo','Play-off do título','Quartos '+dd('2027-05-01')+'–'+dd('2027-05-09')+', meias '+dd('2027-05-15')+'–'+dd('2027-05-23')+', final '+dd('2027-05-29')+'–'+dd('2027-06-06')+'. À melhor de 3: o 1.º jogo em casa do pior classificado, o 2.º e o 3.º em casa do melhor.','Fica definido no fim da fase regular.');
    const v=de62VenueName('df4');
    return out+it59BracketSection('df4','Final Four','Meias-finais '+dd('2027-05-15')+' e final '+dd('2027-05-16')+(v?', no '+v:', em casa do 1.º')+'. O vencedor sobe à 1. Bundesliga.','Fica definida no fim da fase regular.');
  }catch(e){console.error(e);return out;}
})(standings);
// --- Taças › Alemanha: DRIV-Pokal e Supercup ---
const DE62_TXT={dpk:'As 6 equipas da 1. Bundesliga, as 2 primeiras da 2. Bundesliga e as 2 primeiras da Regionalliga. As 4 mais fracas jogam a 1.ª eliminatória; jogo único em casa da equipa da divisão mais baixa. Meias-finais e final a duas mãos (agregado; se empatar, prolongamento e penáltis na 2.ª mão, em casa da divisão mais alta).',
  dsc:'Campeão e finalista do play-off da 1. Bundesliga e os finalistas da DRIV-Pokal da época anterior (vagas livres para os melhores da 1. Bundesliga). Final Four no pavilhão de um dos participantes.'};
countryCups=(prev=>function(country){
  if(country!==6||!de62Active())return prev(country);
  return ['dpk','dsc'].map(k=>({rule:{label:IT59_LBL[k],title:DE62_TXT[k],country:6},cup:null,intro:''}));
})(countryCups);
function de62Page(){
  const list=countryCups(6);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick];
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3,4,6].map(id=>option(id,countries[id],6)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Alemanha · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get(k);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
  const sec=k==='dpk'?
    it59BracketSection('dpk','DRIV-Pokal','1.ª eliminatória '+dd('2026-11-14')+', quartos '+dd('2026-12-05')+'; meias-finais '+dd('2027-03-13')+' e '+dd('2027-03-14')+'; final '+dd('2027-04-10')+' e '+dd('2027-04-11')+'.','O quadro fica definido no início da época.'):
    it59BracketSection('dsc','DRIV-Supercup','Meias-finais '+dd('2026-11-06')+' e '+dd('2026-11-07')+', final '+dd('2026-11-08')+(de62VenueName('dsc')?', no '+de62VenueName('dsc'):'')+'.','Fica definida no início da época.');
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(DE62_TXT[k])+'</p>'+sec;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==6||compView==='hist')return prev();
  if(!de62Active())return compSwitch()+compHero('DRIV-Pokal','Taças · Alemanha','')+'<section class="fx-month"><header><span>DRIV-Pokal e Supercup</span></header><p class="fx-empty">Estas competições entram no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+de62Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entram os clubes novos da Alemanha ---
function de62Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==41)return;
  const newIds=initialGroups.slice(41).flat().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(41).map(g=>g.filter(id=>newIds.includes(id))));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.de62mig=year;
}
validate=(prev=>function(s,...a){
  try{es56Migrate(s);}catch(e){console.error(e);}
  try{it59Migrate(s);}catch(e){console.error(e);}
  try{fr61Migrate(s);}catch(e){console.error(e);}
  try{de62Migrate(s);}catch(e){console.error(e);}
  return prev.call(this,s,...a);
})(validate);
"""
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(loc, ensure_ascii=False)) \
       .replace('__COACH__', json.dumps(coaches, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.62 aplicado:", len(loc), "localizações,", len(coaches), "treinadores,", {k: v['total'] for k, v in cal.items()})
