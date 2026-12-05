"""V5.59 · Itália: Serie A1, Serie A2 e Serie B (prévia `versoes/previa_italia.html` aprovada pelo utilizador a 05/12/2026, «Aprovo tudo»).
Dados: FISR hockeypista.fisr.it 2026/27 → `base/italia/` → `ferramentas/italia_dados.py` → `base/italia/italia.json`
→ `ferramentas/build_db.py` (57 clubes novos no fim da lista, grupos 27–34; Giovinazzo passa da A1 à Serie B Grupo F; 61 árbitros reais;
emblemas do site em `base/emblemas/`). Regras: «Norme Organizzative 2026/27» cap. 14 com a revisão de setembro.
- Serie A1 (13 equipas, 26 jornadas reais). Play-off do título 1.º–10.º: pré-eliminatória a duas mãos 7.º×10.º e 8.º×9.º (21 e 24/04;
  agregado, depois o mais bem classificado), quartos à melhor de 3 (28/04, 01/05, 05/05), meias e final à melhor de 5
  (08–22/05 e 29/05–12/06); jogos 1, 3 e 5 em casa do mais bem classificado. Play-out 11.º–último com metade dos pontos (arredondado
  para cima), duas voltas a partir de 24/04; o 11.º fica de fora se tiver mais de 6 pontos de avanço sobre o 12.º; descem
  (equipas − 12) entre 1 e 2 (13 → 1, 14 → 2).
- Coppa Italia: 8 primeiros no fim da 1.ª volta da A1; quartos num só jogo em casa do mais bem classificado (19, 20, 26 e 27/01);
  Final Four em Lodi (meias 06/03, final 07/03). Supercoppa: campeão × vencedor da Coppa (finalista se for o mesmo), 27/12 em casa do
  vencedor da Coppa e 03/01 em casa do campeão; agregado, prolongamento e penáltis na 2.ª mão. 2026/27: Bassano × Trissino.
- Serie A2 (2 grupos de 10, 18 jornadas reais). Play-off de subida: 4 primeiros elegíveis de cada grupo (sem equipas B); quartos à
  melhor de 3 (24/04, 01/05, 05/05: 1A×4B, 2A×3B, 1B×4A, 2B×3A), meias à melhor de 3 (08, 15, 19/05), final num só jogo (22/05);
  os dois finalistas sobem. Play-out: 8A×9B e 8B×9A à melhor de 3; os vencidos jogam com os 10.ºs (08, 15, 19/05); os 2 vencidos descem.
- Serie B (6 grupos regionais com as datas reais; o Grupo F, de 3 equipas, joga 4 voltas). Final Six com o 1.º elegível de cada grupo,
  todos contra todos num só jogo (12–16/05, Bassano del Grappa); sobem as que forem precisas para a A2 ficar com 20 (3 em 2026/27).
- Equipas B e C: nunca sobem para a divisão da equipa principal (nem acima); se a principal descer para a divisão da B, a B desce.
- Fim da época (`it59Next` embrulha `nextPortugueseGroups`): A2 refeita em norte/sul pela latitude; quem desce à Serie B vai para o
  grupo mais perto. Os grupos italianos podem mudar de tamanho (`validate` aceita, `it59Flex`).
- Gravações antigas recebem os clubes novos (`it59Migrate`); o Giovinazzo fica na A1 delas."""
import json, pathlib, sys, collections

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

IT = json.loads((ROOT / 'base' / 'italia' / 'italia.json').read_text(encoding="utf-8"))
# --- datas reais por jornada (data mais frequente de cada jornada no calendário da federação) ---
rounds = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for l in open(ROOT / 'base' / 'italia' / 'fisr_calendario_2026-27.txt', encoding='utf-8'):
    f = l.rstrip('\n').split('|')
    if len(f) < 6 or not f[3][:2].isdigit(): continue
    t = f[2]
    if t.startswith('T'): k = int(t[1:])
    elif t.startswith('GIORNATA'): k = None
    else: continue
    dd, mm, yy = f[3].split()[0].split('/')
    iso = f"{yy}-{mm}-{dd}"
    if k is None: rounds[(f[0], 'F')]['x'][iso] += 1
    else: rounds[(f[0], f[1])][k][iso] += 1
def dates(key):
    r = rounds[key]
    return [r[k].most_common(1)[0][0] for k in sorted(r)]
cal = {
    'Serie A1': dates(('1896', 'A1 - STAGIONE REGOLARE')),
    'Serie A2 · Girone A': dates(('1895', 'A2 - GIRONE A')),
    'Serie A2 · Girone B': dates(('1895', 'A2 - GIRONE B')),
    **{'Serie B · Girone ' + g: dates(('1894', 'B - GIRONE ' + g)) for g in 'ABCDEF'},
}
for k, v in cal.items():
    if not v: raise SystemExit('sem datas: ' + k)
cal = {k: {'jornadas': {str(i + 1): d for i, d in enumerate(v)}, 'total': len(v)} for k, v in cal.items()}
if cal['Serie A1']['total'] != 26: raise SystemExit('A1 devia ter 26 jornadas')

GEO = {'Bassano del Grappa':(45.77,11.73),'Breganze':(45.71,11.56),'Camaiore':(43.94,10.30),'Correggio':(44.77,10.78),
       'Eboli':(40.62,15.06),'Forte dei Marmi':(43.96,10.17),'Follonica':(42.92,10.76),'Scandiano':(44.60,10.69),
       'Montebello Vicentino':(45.46,11.38),'Montecchio Precalcino':(45.67,11.56),'Recoaro Terme':(45.70,11.22),
       'Sandrigo':(45.66,11.60),'Sarzana':(44.11,9.96),'Seregno':(45.65,9.20),'Thiene':(45.71,11.48),'Trissino':(45.56,11.38),
       'Vercelli':(45.32,8.42),'Viareggio':(43.87,10.25),'Lodi':(45.31,9.50),'Giovinazzo':(41.19,16.67),'Agrate Brianza':(45.58,9.35),
       'Castiglione della Pescaia':(42.76,10.88),'Cremona':(45.13,10.02),'Grosseto':(42.76,11.11),'Matera':(40.67,16.60),
       'Mirandola':(44.89,11.07),'Monza':(45.58,9.27),'Modena':(44.65,10.93),'Novara':(45.45,8.62),'Pesaro':(43.91,12.91),
       'Pordenone':(45.96,12.66),'Prato':(43.88,11.10),'Valdagno':(45.65,11.30)}
loc = []
for c in IT['clubes']:
    if c['cidade'] not in GEO: raise SystemExit('sem coordenadas: ' + c['nome'] + ' ' + c['cidade'])
    loc.append([c['nome'], c['cidade'], GEO[c['cidade']][0], GEO[c['cidade']][1]])
# treinadores reais da A2 e da B (o primeiro treinador com o curso mais alto inscrito no clube; só na equipa principal do clube)
coaches, seen = {}, set()
for c in IT['clubes']:
    if c['clube_mae'] or not c['treinadores']: continue
    n = c['treinadores'][0]
    if n in seen or ' ' not in n: continue
    seen.add(n); first, last = n.split(' ', 1)
    coaches[c['nome']] = {'first': first, 'last': last, 'nationality': 'Itália', 'titles': []}

# --- texto do jogo ---
NEWL = ["Serie A2 · Girone A", "Serie A2 · Girone B"] + ["Serie B · Girone " + g for g in 'ABCDEF']
once("'OK Liga Bronce · Norte','OK Liga Bronce · Sul'];",
     "'OK Liga Bronce · Norte','OK Liga Bronce · Sul'," + ",".join("'" + n + "'" for n in NEWL) + "];", 'leagues')
once("const division=group=>group===0||group===1?1:second.includes(group)||group===23||group===24?2:3;",
     "const division=group=>group===0||group===1||group===4?1:second.includes(group)||group===23||group===24||group===27||group===28?2:3;", 'division')
once("return clubs[id].country<=1?division(group):1;", "return clubs[id].country<=1||clubs[id].country===4?division(group):1;", 'clubTier')
once("const movement=clubs[state.team].country<=1?Math.sign", "const movement=clubs[state.team].country<=1||clubs[state.team].country===4?Math.sign", 'movement')
once("const survival=division(membership(s.groups,s.team))!==3&&clubs[s.team].country<=1&&",
     "const survival=division(membership(s.groups,s.team))!==3&&(clubs[s.team].country<=1||clubs[s.team].country===4)&&", 'survival')
once("const status=c.country<=1?(tier===1?", "const status=c.country<=1||c.country===4?(tier===1?", 'status')
once("function trTier(team){try{return clubs[team]?.country<=1?clubTier", "function trTier(team){try{return clubs[team]?.country<=1||clubs[team]?.country===4?clubTier", 'trTier')
once("else if(seller!==freeAgent&&clubs[buyer].country<=1&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier",
     "else if(seller!==freeAgent&&(clubs[buyer].country<=1||clubs[buyer].country===4)&&clubs[seller]?.country===clubs[buyer].country&&myTier>hisTier", 'block-desce')
once("const movesDown=clubs[buyer].country<=1&&seller!==freeAgent&&clubs[seller].country===clubs[buyer].country&&",
     "const movesDown=(clubs[buyer].country<=1||clubs[buyer].country===4)&&seller!==freeAgent&&clubs[seller].country===clubs[buyer].country&&", 'movesDown')
once("(clubs[state.team].country<=1?' · '+leagues[teamGroup()]:'')", "(clubs[state.team].country<=1||clubs[state.team].country===4?' · '+leagues[teamGroup()]:'')", 'identity')
once("Clubes reais, plantéis atualizados e três divisões em Portugal e em Espanha.",
     "Clubes reais, plantéis atualizados e três divisões em Portugal, Espanha e Itália.", 'setup-texto')
# grupos italianos podem mudar de tamanho de época para época
once("g.length===initialGroups[i].length&&g.every(id=>validTeam(id)",
     "(g.length===initialGroups[i].length||it59Flex(i))&&g.every(id=>validTeam(id)", 'validate-flex')
# gravações antigas: só a migração de Espanha nos grupos de Espanha
once("if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==initialGroups.length-4)return;",
     "if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==23)return;", 'es56-len')
once("const first=initialGroups[23][0],newIds=initialGroups.slice(23).flat();",
     "const first=initialGroups[23][0],newIds=initialGroups.slice(23,27).flat();", 'es56-ids')
once("s.groups.push(...initialGroups.slice(23).map(g=>[...g]));", "s.groups.push(...initialGroups.slice(23,27).map(g=>[...g]));", 'es56-push')
once("(s.es56mig!==undefined||(i>=playerCount?", "(s.es56mig!==undefined||s.it59mig!==undefined||(i>=playerCount?", 'academy-check')
once("if(game.label===spanishCup.label)return 'Barcelona';",
     "if(game.label===spanishCup.label)return 'Barcelona';\n  if(game.label==='Coppa Italia')return 'Lodi';\n  if(game.label==='Final Six da Serie B')return 'Bassano del Grappa';", 'neutral')

JS = r"""
// ===== V5.59 · Itália: Serie A1, Serie A2 e Serie B =====
SU56[4]=[4,27,28,29,30,31,32,33,34];
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
for(const [name,city,lat,lng] of __LOC__){
  const c=clubs.find(x=>x.country===4&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:clubContinent(4)});
}
Object.assign(realCoaches,__COACH__);
const IT59_A2=[27,28],IT59_B=[29,30,31,32,33,34],IT59_ALL=[4,27,28,29,30,31,32,33,34];
function it59RelTxt(){const n=Math.max(1,Math.min(2,(state?.groups?.[4]?.length??13)-12));return n>1?'descem os '+n+' últimos':'desce o último';}
function it59Flex(i){return i===4||(i>=27&&i<=34);}
function it59On(){return Array.isArray(state?.groups?.[34]);}
function it59Quad(g){return IT59_B.includes(g)&&(state?.groups?.[g]?.length??0)>=2&&state.groups[g].length<=4;}
ld52R=(prev=>function(g){const r=prev(g);return it59Quad(g)?r*2:r;})(ld52R);
leagueSchedule=(prev=>function(g){const s=prev(g);return it59Quad(g)?s.concat(s.map(r=>r.map(([h,a])=>[h,a]))):s;})(leagueSchedule);
function it59D(iso,o){return Date.parse(iso+'T00:00:00Z')+ld52Shift(o?.y??state.year)+(o?.sh??0);}
function it59Ser(st,i,a,b,sa,sb){return {st,i,a,b,sa,sb,wa:0,wb:0,n:0,w:null,l:null,ga:0,gb:0};}
function it59Row(id){const g=membership(state.groups,id);const rows=table(g);const i=rows.findIndex(r=>r.id===id);const r=rows[i]??{p:0,j:0,f:0,a:0};return {pos:i+1,ppg:r.j?r.p/r.j:0,gd:r.f-r.a,g};}
function it59Better(x,y){const a=it59Row(x),b=it59Row(y);return a.pos-b.pos||b.ppg-a.ppg||b.gd-a.gd||x-y;}
function it59Pend(g){return ld52Played(g)<ld52R(g)||(ld52S().pp??[]).some(x=>x[0]===g);}
function it59Tier(id,G=state.groups){const g=membership(G,id);return g===4?1:g===27||g===28?2:IT59_B.includes(g)?3:9;}
// equipa B/C: só pode estar numa divisão abaixo das equipas mais velhas do clube (principal > B > C)
function it59Rank(id){return parentOf.has(id)?(/\sC$/.test(clubs[id]?.name??'')?2:1):0;}
function it59Seniors(id){return reserveTeams(id).filter(t=>t!==id&&it59Rank(t)<it59Rank(id));}
function it59CanGo(id,div,G=state.groups){return it59Seniors(id).every(t=>it59Tier(t,G)<div);}
const IT59_LBL={a1po:'Play-off da Serie A1',a1pt:'Play-out da Serie A1',ci:'Coppa Italia',sc:'Supercoppa Italiana',
  a2po:'Play-off da Serie A2',a2pt:'Play-out da Serie A2',f6:'Final Six da Serie B'};
const IT59_K=Object.fromEntries(Object.entries(IT59_LBL).map(([k,v])=>[v,k]));
// especificações das eliminatórias: tipo bo (à melhor de), agg (duas mãos), one (jogo único); H = em casa do mais bem classificado
const IT59_S={
  a1po:[{name:'Pré-eliminatória',t:'agg',H:[0,1],D:['2027-04-21','2027-04-24']},
        {name:'Quartos de final',t:'bo',W:2,H:[1,0,1],D:['2027-04-28','2027-05-01','2027-05-05']},
        {name:'Meias-finais',t:'bo',W:3,H:[1,0,1,0,1],D:['2027-05-08','2027-05-12','2027-05-15','2027-05-19','2027-05-22']},
        {name:'Final',t:'bo',W:3,H:[1,0,1,0,1],D:['2027-05-29','2027-06-02','2027-06-05','2027-06-09','2027-06-12']}],
  ci:[{name:'Quartos de final',t:'one',DS:['2027-01-19','2027-01-20','2027-01-26','2027-01-27']},
      {name:'Meias-finais',t:'one',neutral:true,D:['2027-03-06']},{name:'Final',t:'one',neutral:true,D:['2027-03-07']}],
  sc:[{name:'Final',t:'agg',et:true,H:[0,1],D:['2026-12-27','2027-01-03']}],
  a2po:[{name:'Quartos de final',t:'bo',W:2,H:[1,0,1],D:['2027-04-24','2027-05-01','2027-05-05']},
        {name:'Meias-finais',t:'bo',W:2,H:[1,0,1],D:['2027-05-08','2027-05-15','2027-05-19']},
        {name:'Final',t:'one',D:['2027-05-22']}],
  a2pt:[{name:'1.ª ronda',t:'bo',W:2,H:[1,0,1],D:['2027-04-24','2027-05-01','2027-05-05']},
        {name:'2.ª ronda',t:'bo',W:2,H:[1,0,1],D:['2027-05-08','2027-05-15','2027-05-19']}]
};
const IT59_ML={a1pt:{D:['2027-04-24','2027-05-01','2027-05-08','2027-05-15','2027-05-22','2027-05-29'],home:true},
  f6:{D:['2027-05-12','2027-05-13','2027-05-14','2027-05-15','2027-05-16'],home:false}};
const IT59C={hide:false,live:null,days:new Map()};
function it59Get(k){const o=state?.it59?.[k];return o&&o.y===state.year?o:null;}
function it59Put(k,o){(state.it59??={})[k]=o;return o;}
function it59Hist(){return state.it59h??={};}
// --- dias dos jogos ---
function it59FixDay(f,year=state?.year){
  const k=f&&IT59_K[f.label];if(!k||!Number.isInteger(f.round))return null;
  const o=state?.it59?.[k];if(!o)return null;
  const oo=o.y===year?o:{...o,y:year};
  if(IT59_ML[k]){const d=IT59_ML[k].D,i=f.round-1;return i<d.length?it59D(d[i],oo):it59D(d.at(-1),oo)+(i-d.length+1)*7*DAY52;}
  const st=Math.floor(f.round/10)-1,s=IT59_S[k][st];if(!s)return null;
  if(s.DS)return it59D(s.DS[f.ser??0]??s.DS.at(-1),oo);
  const g=f.round%10;return it59D(s.D[g-1]??s.D.at(-1),oo);
}
// atrasa tudo em semanas inteiras quando a prova só fica definida depois da data prevista
function it59Shift(o,first){const t=state.today??0,d=it59D(first,o);if(t+2*DAY52<=d)return 0;return Math.ceil((t+2*DAY52-d)/(7*DAY52))*7*DAY52;}
// --- eliminatórias ---
function it59Next(k,s){
  const sp=IT59_S[k][s.st];if(s.w!=null)return null;
  const g=s.n+1;
  let home=s.a,away=s.b;
  if(sp.t!=='one'||sp.neutral){const top=sp.t==='one'?1:sp.H[g-1];if(!top){home=s.b;away=s.a;}}
  return {home,away,label:IT59_LBL[k],round:(s.st+1)*10+g,ser:s.i,knockout:sp.t!=='agg',neutral:!!sp.neutral,
    stage:sp.name+(sp.t==='bo'?' · Jogo '+g:sp.t==='agg'?' · '+g+'.ª mão':''),it59:k};
}
function it59Resolve(o,s,g,live){
  const f=o.games.find(x=>x.it59s===s.st*10+s.i&&x.round%10===1);if(!f)return;
  let a=g.a+f.b,b=g.b+f.a;g.aggregate=[a,b];g.penalties=false;
  if(a===b){const extra=live?.et?[live.et.a??0,live.et.b??0]:[poisson(.6),poisson(.6)];g.extraTime=extra;a+=extra[0];b+=extra[1];g.aggregate=[a,b];}
  if(a===b){g.penalties=true;applyShootout(g,live?.so?.done?live:null);}else g.winner=a>b?g.home:g.away;
}
function it59Score(k,o,s,g){
  const sp=IT59_S[k][s.st];
  s.n++;
  const ga=g.home===s.a?g.a:g.b,gb=g.home===s.a?g.b:g.a;s.ga+=ga;s.gb+=gb;
  if(sp.t==='agg'){
    if(s.n<2)return;
    if(sp.et){const w=g.winner??(g.aggregate?(g.aggregate[0]>g.aggregate[1]?g.home:g.away):null);s.w=w??(s.ga>=s.gb?s.a:s.b);}
    else s.w=s.ga>s.gb?s.a:s.gb>s.ga?s.b:s.a;
  }else{
    const w=g.winner??(g.a>g.b?g.home:g.away);
    if(w===s.a)s.wa++;else s.wb++;
    const need=sp.t==='one'?1:sp.W;
    if(s.wa>=need)s.w=s.a;else if(s.wb>=need)s.w=s.b;
  }
  if(s.w!=null)s.l=s.w===s.a?s.b:s.a;
}
function it59Order(x,y,o){const sx=o.seed?.[x]??99,sy=o.seed?.[y]??99;return sx-sy||it59Better(x,y);}
function it59Pair(o,x,y,st,i){const [a,b]=it59Order(x,y,o)<=0?[x,y]:[y,x];return it59Ser(st,i,a,b,o.seed?.[a],o.seed?.[b]);}
function it59Advance(k,o){
  const st=o.st.length-1,ser=o.st[st],W=ser.map(s=>s.w),L=ser.map(s=>s.l),last=st===IT59_S[k].length-1;
  if(last){
    if(k==='a2pt'){o.down=L.slice();o.done=true;return;}
    const f=ser[0];o.champion=f.w;o.finalist=f.l;o.done=true;return;
  }
  let pairs;
  if(k==='a1po'&&st===0)pairs=[[o.seeds[0],W[1]],[o.seeds[1],W[0]],[o.seeds[2],o.seeds[5]],[o.seeds[3],o.seeds[4]]];
  else if(k==='a2pt')pairs=[[L[1],o.t10[0]],[L[0],o.t10[1]]];
  else if(k==='a2po'&&st===0)pairs=[[W[0],W[3]],[W[2],W[1]]];
  else if(ser.length===4)pairs=[[W[0],W[3]],[W[1],W[2]]];
  else pairs=[[W[0],W[1]]];
  o.st.push(pairs.map(([x,y],i)=>it59Pair(o,x,y,st+1,i)));
}
// --- criação de cada prova ---
function it59Make(k,seedList,first){
  const o={y:state.year,k,seeds:seedList,seed:Object.fromEntries(seedList.map((id,i)=>[id,i+1])),st:[first],games:[],champion:null,finalist:null,done:false,sh:0};
  return o;
}
function it59Create(k){
  const G=state.groups;
  if(k==='a1po'){
    if(it59Pend(4))return null;
    const s=table(4).slice(0,10).map(r=>r.id);if(s.length<10)return it59Put(k,{y:state.year,none:true,done:true});
    const o=it59Make(k,s,[]);o.st[0]=[it59Ser(0,0,s[6],s[9],7,10),it59Ser(0,1,s[7],s[8],8,9)];
    o.sh=it59Shift(o,IT59_S.a1po[0].D[0]);return it59Put(k,o);
  }
  if(k==='ci'){
    const R=ld52R(4),half=Math.ceil(R/2);
    if(ld52Played(4)<half||(ld52S().pp??[]).some(x=>x[0]===4&&x[1]<=half))return null;
    const s=table(4).slice(0,8).map(r=>r.id);if(s.length<8)return it59Put(k,{y:state.year,none:true,done:true});
    const o=it59Make(k,s,[0,1,2,3].map(i=>it59Ser(0,i,s[i],s[7-i],i+1,8-i)));
    o.sh=it59Shift(o,IT59_S.ci[0].DS[0]);return it59Put(k,o);
  }
  if(k==='sc'){
    const h=it59Hist()[state.year-1];
    let champ,cup;
    if(h){champ=h.champ;cup=h.cup!=null&&h.cup!==h.champ?h.cup:h.cupF;}
    else if(state.year===2026){const by=n=>clubs.find(c=>c.country===4&&c.name===n)?.id;champ=by('Hockey Trissino');cup=by('Hockey Bassano');}
    if(champ==null||cup==null||champ===cup)return it59Put(k,{y:state.year,none:true,done:true});
    const o=it59Make(k,[champ,cup],[it59Ser(0,0,champ,cup,1,2)]);
    o.sh=it59Shift(o,IT59_S.sc[0].D[0]);return it59Put(k,o);
  }
  if(k==='a2po'||k==='a2pt'){
    if(IT59_A2.some(it59Pend))return null;
    const [A,B]=IT59_A2.map(g=>table(g).map(r=>r.id));
    if(k==='a2po'){
      const ok=id=>!parentOf.has(id);
      const a=A.filter(ok).slice(0,4),b=B.filter(ok).slice(0,4);
      if(a.length<4||b.length<4)return it59Put(k,{y:state.year,none:true,done:true});
      const seeds=[a[0],b[0],a[1],b[1],a[2],b[2],a[3],b[3]];
      const o=it59Make(k,seeds,[it59Ser(0,0,a[0],b[3]),it59Ser(0,1,a[1],b[2]),it59Ser(0,2,b[0],a[3]),it59Ser(0,3,b[1],a[2])]);
      o.lab=Object.fromEntries([...a.map((id,i)=>[id,(i+1)+'.º A']),...b.map((id,i)=>[id,(i+1)+'.º B'])]);
      o.sh=it59Shift(o,IT59_S.a2po[0].D[0]);return it59Put(k,o);
    }
    if(A.length<10||B.length<10)return it59Put(k,{y:state.year,none:true,done:true});
    const seeds=[A[7],B[7],A[8],B[8],A[9],B[9]];
    const o=it59Make(k,seeds,[it59Ser(0,0,A[7],B[8]),it59Ser(0,1,B[7],A[8])]);
    o.t10=[A[9],B[9]];
    o.lab=Object.fromEntries([[A[7],'8.º A'],[A[8],'9.º A'],[A[9],'10.º A'],[B[7],'8.º B'],[B[8],'9.º B'],[B[9],'10.º B']]);
    o.sh=it59Shift(o,IT59_S.a2pt[0].D[0]);return it59Put(k,o);
  }
  if(k==='a1pt'){
    if(it59Pend(4))return null;
    const rows=table(4);let t=rows.slice(10).map(r=>r.id);
    if(t.length<2)return it59Put(k,{y:state.year,none:true,done:true,down:t});
    const P=new Map(rows.map(r=>[r.id,r.p]));
    let free=null;
    if(t.length>=3&&P.get(t[0])-P.get(t[1])>6){free=t[0];t=t.slice(1);}
    const start=Object.fromEntries(t.map(id=>[id,Math.ceil(P.get(id)/2)]));
    const o={y:state.year,k,teams:t,free,start,reg:Object.fromEntries(rows.map((r,i)=>[r.id,i+1])),rounds:fixtures(t,true),games:[],r:0,done:false,sh:0};
    o.sh=it59Shift(o,IT59_ML.a1pt.D[0]);return it59Put(k,o);
  }
  if(k==='f6'){
    if(IT59_B.some(g=>(state.groups[g]?.length??0)>1&&it59Pend(g)))return null;
    const ok=id=>it59CanGo(id,2);
    const firsts=[],rest=[];
    for(const g of IT59_B){const ids=table(g).map(r=>r.id).filter(ok);if(ids[0]!=null)firsts.push(ids[0]);rest.push(...ids.slice(1));}
    rest.sort(it59Better);
    const t=[...firsts,...rest].slice(0,6);
    if(t.length<2)return it59Put(k,{y:state.year,none:true,done:true,up:t});
    const o={y:state.year,k,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:false,sh:0};
    o.sh=it59Shift(o,IT59_ML.f6.D[0]);return it59Put(k,o);
  }
  return null;
}
// --- mini-campeonatos (play-out da A1 e Final Six) ---
function it59MLTable(o){
  const rows=competitionTable(o.teams,o.games);
  for(const r of rows){r.p+=o.start?.[r.id]??0;}
  return rows.sort((x,y)=>y.p-x.p||(y.f-y.a)-(x.f-x.a)||y.f-x.f||(o.reg?.[x.id]??0)-(o.reg?.[y.id]??0));
}
function it59MLFix(k,o,r){const pairs=o.rounds[r]??[];const n=IT59_ML[k].home;return pairs.map(([h,a])=>({home:h,away:a,label:IT59_LBL[k],round:r+1,knockout:false,neutral:!n,stage:'Jornada '+(r+1),it59:k}));}
function it59MLEnd(k,o){
  const rows=it59MLTable(o).map(r=>r.id);
  if(k==='a1pt'){const n=state.groups[4].length,rel=Math.max(1,Math.min(2,n-12));o.down=rows.slice(-rel);o.order=rows;}
  else o.order=rows;
  o.done=true;
}
// --- notícias ---
function it59Near(o){
  const me=state.team,ids=o.seeds??o.teams??[];
  return ids.includes(me)||clubs[me]?.country===4;
}
function it59News(k,o,subj,text,mine){try{if(mine||it59Near(o))pushNews({kind:'club',mine:!!mine,team:mine?state.team:(o.seeds??o.teams)[0],subj,text});}catch(e){console.error(e);}}
function it59SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    if(sp.t==='one')return;
    const f=it59Next(k,s);if(!f)return;
    const d=calendarFormat.format(it59FixDay(f)).slice(0,5);
    if(sp.t==='agg'){const g=o.games.at(-1);it59News(k,o,L+': '+club(me)+' '+(g.winner===me||((g.home===me?g.a:g.b)>(g.home===me?g.b:g.a))?'vence':(g.a===g.b?'empata':'perde'))+' a 1.ª mão',
      '1.ª mão frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);return;}
    const my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
    it59News(k,o,L+': '+(my===op?'série empatada '+my+'–'+op+' com '+jrO(opp):my>op?club(me)+' lidera a série por '+my+'–'+op:club(me)+' perde a série por '+my+'–'+op),
      sp.name+' frente '+jrAo(opp)+' (à melhor de '+(sp.W*2-1)+'). Próximo jogo a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(k==='a2pt'){
    subj=won?club(me)+' '+(last?'garante a Serie A2':'vence a 1.ª ronda do play-out'):club(me)+' '+(last?'desce à Serie B':'vai à 2.ª ronda do play-out');
    text=(won?'Venceu':'Perdeu')+' a série frente '+jrAo(opp)+'.'+(last?(won?' Fica na Serie A2.':' Joga a Serie B na próxima época.'):(won?' Está salvo.':' Ainda pode salvar-se na 2.ª ronda.'));
  }else if(won&&last){
    const what=k==='a1po'?' é campeão de Itália!':k==='ci'?' ganha a Coppa Italia!':k==='sc'?' ganha a Supercoppa Italiana!':' vence o play-off da Serie A2!';
    subj=club(me)+what;text='Venceu '+jrO(opp)+(k==='a2po'?'. Os dois finalistas sobem à Serie A1.':'.');
  }else if(won){subj=club(me)+' passa '+(sp.name==='Pré-eliminatória'?'a pré-eliminatória':'os '+sp.name.toLowerCase()).replace('os meias-finais','as meias-finais')+' ('+L+')';text='Afastou '+jrO(opp)+'.'+(k==='a2po'&&s.st===1?' Sobe à Serie A1!':'');}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.'+(k==='a2po'&&last?' Mesmo assim sobe à Serie A1 como finalista.':'');}
  it59News(k,o,subj,text,true);
}
function it59CreateNews(k,o){
  if(o.none)return;
  const L=IT59_LBL[k],dd=t=>calendarFormat.format(t).slice(0,5);
  if(o.st){
    const s0=o.st[0],f0=it59Next(k,s0[0]);
    const list=s0.map(s=>club(s.a)+' – '+club(s.b)).join(', ');
    const what=k==='a1po'?'Acabou a fase regular da Serie A1. Pré-eliminatória (duas mãos): ':k==='ci'?'Acabou a 1.ª volta da Serie A1. Quartos de final da Coppa Italia, num só jogo: ':
      k==='sc'?'A Supercoppa Italiana joga-se a duas mãos entre ':k==='a2po'?'Acabou a fase regular da Serie A2. Quartos de final do play-off de subida (à melhor de 3): ':'Play-out da Serie A2, 1.ª ronda (à melhor de 3): ';
    it59News(k,o,L+': '+(k==='sc'?'datas marcadas':'quadro definido'),what+list+'. Primeiro jogo a '+dd(it59FixDay(f0))+'.',(o.seeds??[]).includes(state.team));
  }else{
    const what=k==='a1pt'?'O play-out da Serie A1 junta '+o.teams.map(id=>club(id)).join(', ')+', cada um com metade dos pontos da fase regular. '+(o.free!=null?club(o.free)+' ficou de fora por ter mais de 6 pontos de avanço. ':'')+'O último desce à Serie A2.':
      'A Final Six da Serie B, em Bassano del Grappa, junta '+o.teams.map(id=>club(id)).join(', ')+'. Todos jogam contra todos e os primeiros sobem à Serie A2.';
    it59News(k,o,L+': equipas definidas',what,o.teams.includes(state.team));
  }
}
function it59EndNews(k,o){
  if(o.none)return;
  const me=state.team;
  if(k==='a1po'&&o.champion!=null&&o.champion!==me)it59News(k,o,club(o.champion)+' é campeão de Itália',jrO(o.champion,true)+' ganhou a final do play-off '+jrAo(o.finalist)+'.',o.finalist===me);
  if(k==='ci'&&o.champion!=null&&o.champion!==me)it59News(k,o,club(o.champion)+' ganha a Coppa Italia',jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+' em Lodi.',o.finalist===me);
  if(k==='sc'&&o.champion!=null&&o.champion!==me)it59News(k,o,club(o.champion)+' ganha a Supercoppa Italiana',jrO(o.champion,true)+' venceu '+jrO(o.finalist)+' no agregado das duas mãos.',o.finalist===me);
  if(k==='a1pt'&&o.down)it59News(k,o,'Play-out da Serie A1: '+o.down.map(id=>club(id)).join(' e ')+' desce'+(o.down.length>1?'m':'')+' à Serie A2','Acabou o play-out. '+o.down.map(id=>club(id)).join(' e ')+' joga'+(o.down.length>1?'m':'')+' a Serie A2 na próxima época.',o.down.includes(me)||o.teams.includes(me));
  if(k==='f6'&&o.order)it59News(k,o,'Final Six da Serie B: '+club(o.order[0])+' vence','Classificação final: '+o.order.map((id,i)=>(i+1)+'.º '+club(id)).join(', ')+'.',o.teams.includes(me));
}
// --- jogar ---
function it59PlayedMine(f){return (state.playedMatches??[]).some(m=>m.label===f.label&&m.round===f.round&&m.home===f.home&&m.away===f.away);}
function it59Play(k,o,f){
  const g=play(f.home,f.away,f.label,f.round,f.knockout,f);
  g.stage??=f.stage;
  if(f.neutral)g.neutral=true;
  if(f.home===state.team||f.away===state.team)state.latest.push(g);
  return g;
}
const IT59_ORDER=['sc','ci','a1po','a1pt','a2po','a2pt','f6'];
function it59CatchUp(day){
  if(!it59On())return 0;
  const me=ld52Me();let n=0;
  for(const k of IT59_ORDER){
    let o=it59Get(k);
    if(!o){o=it59Create(k);if(!o)continue;it59CreateNews(k,o);}
    if(o.none||o.done)continue;
    if(IT59_ML[k]){
      for(let guard=0;guard<12&&!o.done;guard++){
        const fx=it59MLFix(k,o,o.r);
        if(!fx.length){it59MLEnd(k,o);it59EndNews(k,o);break;}
        if(it59FixDay(fx[0])>day)break;
        if(me!=null&&fx.some(f=>(f.home===me||f.away===me)&&!it59PlayedMine(f)))break;
        for(const f of fx){const g=it59Play(k,o,f);o.games.push(g);}
        o.r++;n++;
        if(o.r>=o.rounds.length){it59MLEnd(k,o);it59EndNews(k,o);}
      }
      continue;
    }
    for(let guard=0;guard<60&&!o.done;guard++){
      let moved=false;
      const st=o.st.length-1,ser=o.st[st];
      for(const s of ser){
        const f=it59Next(k,s);if(!f||it59FixDay(f)>day)continue;
        if(me!=null&&(f.home===me||f.away===me)&&!it59PlayedMine(f))continue;
        const g=it59Play(k,o,f);g.it59s=s.st*10+s.i;
        if(IT59_S[k][s.st].t==='agg'&&IT59_S[k][s.st].et&&s.n===1){
          const L=IT59C.live&&IT59C.live.label===f.label&&IT59C.live.round===f.round?IT59C.live:null;IT59C.live=null;
          it59Resolve(o,s,g,L);
        }
        o.games.push(g);it59Score(k,o,s,g);it59SerNews(k,o,s);n++;moved=true;
      }
      if(ser.every(s=>s.w!=null)){it59Advance(k,o);if(o.done){it59EndNews(k,o);break;}moved=true;}
      if(!moved)break;
    }
  }
  return n;
}
function it59Own(){
  if(typeof unemp==='function'&&unemp())return [];
  if(!it59On())return [];
  const me=state.team,out=[];
  for(const k of IT59_ORDER){
    const o=it59Get(k);if(!o||o.none||o.done)continue;
    if(IT59_ML[k]){const f=it59MLFix(k,o,o.r).find(f=>f.home===me||f.away===me);if(f)out.push(f);continue;}
    const s=o.st.at(-1).find(x=>x.w==null&&(x.a===me||x.b===me));const f=s&&it59Next(k,s);if(f)out.push(f);
  }
  return out;
}
function it59Done(){
  if(!it59On())return true;
  for(const k of ['a1po','a1pt','a2po','a2pt','f6']){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}
  return true;
}
function it59Pending(){
  const out=[];
  for(const k of IT59_ORDER){
    const o=it59Get(k);if(!o||o.none||o.done)continue;
    if(IT59_ML[k]){out.push(...it59MLFix(k,o,o.r));continue;}
    for(const s of o.st.at(-1)){const f=it59Next(k,s);if(f)out.push(f);}
  }
  return out;
}
function it59TeamDays(team){
  const out=new Set();
  for(const f of it59Pending())if(f.home===team||f.away===team)out.add(it59FixDay(f));
  return out;
}
ld52CatchUp=(prev=>function(day){return prev(day)+it59CatchUp(day);})(ld52CatchUp);
ld52OwnLeague=(prev=>function(){return prev().concat(it59Own());})(ld52OwnLeague);
ld52AllDone=(prev=>function(){return prev()&&it59Done();})(ld52AllDone);
ld52Key=(prev=>function(){return prev()+'|i'+IT59_ORDER.map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??o.r??0):'-';}).join(',');})(ld52Key);
ld52Idle=(prev=>function(){
  const t=prev();
  if(!it59On()||it59Done())return t;
  let m=Infinity;
  for(const f of it59Pending())m=Math.min(m,it59FixDay(f));
  if(!Number.isFinite(m))return t;
  return Math.min(t,Math.max(m,state.today??m));
})(ld52Idle);
ld52Cup=(prev=>function(game,year,t){
  const p=it59FixDay(game,year);if(p!=null)return p;
  return prev(game,year,t);
})(ld52Cup);
// --- jogo ao vivo: 2.ª mão da Supercoppa com agregado, prolongamento e penáltis ---
tieRules=(prev=>function(live){
  const k=IT59_K[live?.label];
  if(k!=='sc'||live.round%10!==2)return prev(live);
  const f=it59Get('sc')?.games?.find(g=>g.round%10===1);
  if(!f)return prev(live);
  return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};
})(tieRules);
finishLive=(prev=>function(...a){
  const l=state?.match;
  if(l&&IT59_K[l.label]==='sc'&&l.round%10===2)IT59C.live=l;
  return prev.apply(this,a);
})(finishLive);
// --- classificação: campeão e finalista do play-off no topo da A1 ---
table=(prev=>function(group){
  const rows=prev(group);
  if(group!==4||!state?.it59)return rows;
  const o=it59Get('a1po');if(!o||o.champion==null)return rows;
  const top=[o.champion,o.finalist];
  return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
})(table);
trophyFor=(prev=>function(game){
  if(game?.label==='Serie A1')return null;
  const k=IT59_K[game?.label];
  if(!k)return prev(game);
  if(!['a1po','ci','sc'].includes(k))return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=[...o.games].reverse()[0];
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:k==='a1po'?'Serie A1':game.label,kind:k==='a1po'?'league':'cup'};
})(trophyFor);
teamCalendar=(prev=>function(){
  const list=prev();
  if(IT59C.hide||!state?.it59)return list;
  const own=g=>g.home===state.team||g.away===state.team;
  const add=[];
  for(const k of IT59_ORDER){const o=it59Get(k);if(o?.games)add.push(...o.games.filter(own));}
  add.push(...it59Own());
  const extra=add.filter(g=>!list.some(x=>x.label===g.label&&x.round===g.round&&x.home===g.home));
  return extra.length?[...list,...extra].sort((a,b)=>fixtureDay(a)-fixtureDay(b)):list;
})(teamCalendar);
competitionGoals=(prev=>function(){IT59C.hide=true;try{return prev();}finally{IT59C.hide=false;}})(competitionGoals);
othComps=(prev=>function(live){
  const out=prev(live);
  try{
    const day=fixtureDay(live);
    for(const f of it59Pending()){
      if(it59FixDay(f)!==day||(f.home===live.home&&f.away===live.away&&f.label===live.label))continue;
      if(!out.has(f.label))out.set(f.label,[]);out.get(f.label).push([f.home,f.away,f.label,f.round,f.knockout,f]);
    }
  }catch(e){console.error(e);}
  return out;
})(othComps);
play=(prev=>function(...a){
  const g=prev.apply(this,a);
  if(g&&IT59_K[g.label]&&typeof JR!=='undefined'){if(JR.col&&JR.col.at(-1)===g)JR.col.pop();if(JR.tor)delete JR.tor[g.label];}
  return g;
})(play);
// --- fim da época: subidas, descidas e grupos novos ---
function it59Lat(id){return travelLocations.get(id)?.lat??44;}
function it59Lng(id){return travelLocations.get(id)?.lng??11;}
function it59Plan(){
  const G=state.groups,A1=[...G[4]],A2=[...G[27],...G[28]];
  const n1=A1.length,rel=Math.max(1,Math.min(2,n1-12));
  const pt=it59Get('a1pt'),po=it59Get('a2po'),pt2=it59Get('a2pt'),f6=it59Get('f6');
  let down1=pt?.down?.length?pt.down:table(4).slice(-rel).map(r=>r.id);
  let up2=po&&!po.none&&po.champion!=null?[po.champion,po.finalist]:[...A2].filter(id=>!parentOf.has(id)).sort(it59Better).slice(0,2);
  let down2=pt2&&!pt2.none&&pt2.down?pt2.down:IT59_A2.flatMap(g=>table(g).slice(-1).map(r=>r.id));
  const nA1=A1.filter(id=>!down1.includes(id)).concat(up2);
  let nA2=A2.filter(id=>!up2.includes(id)&&!down2.includes(id)).concat(down1);
  // equipas B na A2 com a principal na A2 ou abaixo descem à Serie B
  const T=new Map();for(const id of nA1)T.set(id,1);for(const id of nA2)T.set(id,2);
  const tier=id=>T.get(id)??3;
  const forced=nA2.filter(id=>parentOf.has(id)&&it59Seniors(id).some(t=>tier(t)>=2));
  nA2=nA2.filter(id=>!forced.includes(id));
  const need=Math.max(0,20-nA2.length);
  const okUp=id=>it59Seniors(id).every(t=>(T.get(t)??3)<2);
  const Bteams=IT59_B.flatMap(g=>G[g]);
  let cand=(f6&&f6.order?f6.order:[]).filter(okUp);
  if(cand.length<need)cand=cand.concat(Bteams.filter(id=>!cand.includes(id)&&okUp(id)).sort(it59Better));
  const up3=cand.slice(0,need);
  nA2=nA2.concat(up3);
  return {down1,up2,down2,forced,up3,nA1,nA2};
}
function it59Season(groups){
  if(!it59On())return groups;
  try{
    const G=state.groups,pl=it59Plan();
    if(pl.nA2.length!==20||new Set([...pl.nA1,...pl.nA2]).size!==pl.nA1.length+20){console.error('V5.59: A2 incompleta',pl);return groups;}
    const byLat=[...pl.nA2].sort((x,y)=>it59Lat(y)-it59Lat(x)||x-y);
    groups[4]=pl.nA1;groups[27]=byLat.slice(0,10);groups[28]=byLat.slice(10);
    const newB=IT59_B.map(g=>G[g].filter(id=>!pl.up3.includes(id)));
    const arrivals=[...pl.down2,...pl.forced];
    for(const id of arrivals){
      let best=0,bd=Infinity;
      newB.forEach((ids,i)=>{
        if(!ids.length)return;
        const lat=ids.reduce((s,x)=>s+it59Lat(x),0)/ids.length,lng=ids.reduce((s,x)=>s+it59Lng(x),0)/ids.length;
        const d=Math.hypot(lat-it59Lat(id),(lng-it59Lng(id))*.75)+Math.max(0,ids.length-8)*.6;
        if(d<bd){bd=d;best=i;}
      });
      newB[best].push(id);
    }
    // grupo com menos de 2 equipas junta-se ao mais perto
    newB.forEach((ids,i)=>{
      if(ids.length===0||ids.length>=2)return;
      let best=-1,bd=Infinity;
      newB.forEach((o,j)=>{if(j===i||!o.length)return;const d=Math.hypot(it59Lat(o[0])-it59Lat(ids[0]),it59Lng(o[0])-it59Lng(ids[0]));if(d<bd){bd=d;best=j;}});
      if(best>=0){newB[best].push(...ids);newB[i]=[];}
    });
    IT59_B.forEach((g,i)=>groups[g]=newB[i]);
    const all=IT59_ALL.flatMap(g=>groups[g]);
    const before=IT59_ALL.flatMap(g=>G[g]);
    if(all.length!==before.length||new Set(all).size!==all.length){console.error('V5.59: grupos errados',groups);return groups;}
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return it59Season(prev());})(nextPortugueseGroups);
// guarda campeão e vencedor da Coppa para a Supercoppa da época seguinte
advanceSeason=(prev=>function(...a){
  try{
    if(it59On()){
      const po=it59Get('a1po'),ci=it59Get('ci');
      const champ=po?.champion??table(4)[0]?.id??null;
      const H=it59Hist();H[state.year]={champ,cup:ci?.champion??null,cupF:ci?.finalist??null};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// histórico das provas: Coppa Italia e Supercoppa como as outras taças
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!it59On())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['ci','sc']){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// --- classificação: notas, cores e quadros ---
es56Note=(prev=>function(g){
  if(g===4)return 'Os 10 primeiros vão ao play-off do título (7.º–10.º jogam uma pré-eliminatória). Do 11.º para baixo jogam o play-out com metade dos pontos; '+it59RelTxt()+'. Os 8 primeiros no fim da 1.ª volta jogam a Coppa Italia.';
  if(g===27||g===28)return 'Os 4 primeiros elegíveis de cada grupo jogam o play-off de subida: os dois finalistas sobem à Serie A1. As equipas B não sobem. 8.º, 9.º e 10.º jogam o play-out: descem 2 à Serie B.';
  if(IT59_B.includes(g))return 'O primeiro elegível de cada grupo vai à Final Six (todos contra todos, em maio): os primeiros sobem à Serie A2. Uma equipa B ou C só sobe se as outras equipas do clube estiverem acima. Não há descidas.';
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(g===4)return (i,n)=>i<6?'z-top':i<10?'z-po':i>=10?'z-down':'';
  if(g===27||g===28)return (i,n)=>i<4?'z-top':i>=7?'z-down':'';
  if(IT59_B.includes(g))return (i,n)=>i<1?'z-top':'';
  return prev(g);
})(es56Zones);
function it59Box(o,s){
  const lab=id=>o.lab?.[id]??((o.seed?.[id]??'')?(o.seed[id]+'.º '):'');
  const sp=IT59_S[o.k][s.st],sc=sp.t==='agg'?[s.ga,s.gb]:sp.t==='one'?[s.n?(s.w===s.a?'✓':''):'',s.n?(s.w===s.b?'✓':''):'']:[s.wa,s.wb];
  const row=(id,lb,w)=>'<div class="po54-r'+(s.w===id?' win':s.w!=null?' out':'')+'">'+crestBadge(id,20)+'<span>'+esc(lb)+(lb&&!/\s$/.test(lb)?' ':'')+esc(club(id))+'</span><b>'+w+'</b></div>';
  return '<div class="po54-s">'+row(s.a,lab(s.a),sc[0])+row(s.b,lab(s.b),sc[1])+'</div>';
}
function it59BracketSection(k,title,info,empty){
  const o=it59Get(k),head='<header><span>'+esc(title)+'</span><small>'+esc(info)+'</small></header>';
  if(!o)return '<section class="fx-month po54">'+head+'<p class="fx-empty">'+esc(empty)+'</p></section>';
  if(o.none)return '<section class="fx-month po54">'+head+'<p class="fx-empty">Não se joga esta época.</p></section>';
  const S=IT59_S[k];
  const cols=S.map((sp,st)=>'<div class="po54-col"><h4>'+esc(sp.name)+'</h4>'+(o.st[st]?o.st[st].map(s=>it59Box(o,s)).join(''):'<p class="fx-empty">—</p>')+'</div>').join('');
  const champ=o.champion!=null&&k!=='a2pt'?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>'+(k==='a2po'?'Vence o play-off':'Vencedor')+' · <strong>'+esc(club(o.champion))+'</strong></span></div>':
    o.down?'<div class="comp-champ"><span>Descem à Serie B · <strong>'+esc(o.down.map(id=>club(id)).join(' e '))+'</strong></span></div>':'';
  const entries=o.st.map((ser,st)=>({label:S[st].name,played:o.games.some(g=>Math.floor(g.round/10)===st+1),
    games:[...o.games.filter(g=>Math.floor(g.round/10)===st+1),...ser.map(s=>it59Next(k,s)).filter(Boolean)].sort((a,b)=>a.round-b.round)}));
  return '<section class="fx-month po54">'+head+champ+'<div class="po54-grid">'+cols+'</div>'+resultTabs('it59-'+k,entries)+'</section>';
}
function it59MLSection(k,title,info,empty){
  const o=it59Get(k),head='<header><span>'+esc(title)+'</span><small>'+esc(info)+'</small></header>';
  if(!o)return '<section class="fx-month">'+head+'<p class="fx-empty">'+esc(empty)+'</p></section>';
  if(o.none)return '<section class="fx-month">'+head+'<p class="fx-empty">Não se joga esta época.</p></section>';
  const rows=it59MLTable(o);
  const zones=k==='a1pt'?(i,n)=>i>=n-(o.down?.length??Math.max(1,Math.min(2,state.groups[4].length-12)))?'z-down':'':(i,n)=>i<3?'z-top':'';
  const entries=o.rounds.map((pairs,r)=>{const fx=it59MLFix(k,o,r);return {label:'Jornada '+(r+1),played:o.games.some(g=>g.round===r+1),
    games:fx.map(f=>o.games.find(g=>g.round===f.round&&g.home===f.home&&g.away===f.away)??f)};});
  const free=o.free!=null?'<p class="fx-empty">'+esc(club(o.free))+' ficou de fora do play-out (mais de 6 pontos de avanço).</p>':'';
  return '<section class="fx-month">'+head+free+fxTable(rows,{zones})+resultTabs('it59-'+k,entries)+'</section>';
}
standings=(prev=>function(){
  const out=prev();
  if(!IT59_ALL.includes(league)||compView==='hist'||!it59On())return out;
  try{
    const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
    if(league===4)return out+
      it59BracketSection('a1po','Play-off do título','Pré-eliminatória a duas mãos 7.º×10.º e 8.º×9.º ('+dd('2027-04-21')+' e '+dd('2027-04-24')+'); quartos à melhor de 3; meias e final à melhor de 5. Jogos 1, 3 e 5 em casa do mais bem classificado.','Os 10 primeiros da fase regular jogam o play-off. O quadro fica definido no fim da fase regular.')+
      it59MLSection('a1pt','Play-out','Do 11.º para baixo, com metade dos pontos da fase regular, duas voltas a partir de '+dd('2027-04-24')+'. '+it59RelTxt().replace(/^d/,'D')+'.','Fica definido no fim da fase regular.')+
      it59BracketSection('ci','Coppa Italia','8 primeiros no fim da 1.ª volta. Quartos num só jogo em casa do mais bem classificado ('+dd('2027-01-19')+'–'+dd('2027-01-27')+'); Final Four em Lodi ('+dd('2027-03-06')+' e '+dd('2027-03-07')+').','Fica definida no fim da 1.ª volta.')+
      it59BracketSection('sc','Supercoppa Italiana','Campeão contra o vencedor da Coppa Italia, a duas mãos ('+dd('2026-12-27')+' e '+dd('2027-01-03')+'). Agregado; se empatar, prolongamento e penáltis.','—');
    if(league===27||league===28)return out+
      it59BracketSection('a2po','Play-off de subida','Quartos e meias à melhor de 3, final num só jogo ('+dd('2027-05-22')+'). Os dois finalistas sobem à Serie A1.','Fica definido no fim da fase regular.')+
      it59BracketSection('a2pt','Play-out','8.º A×9.º B e 8.º B×9.º A à melhor de 3; os vencidos jogam com os 10.ºs. Os 2 vencidos da 2.ª ronda descem à Serie B.','Fica definido no fim da fase regular.');
    return out+it59MLSection('f6','Final Six','O primeiro elegível de cada grupo; todos contra todos em Bassano del Grappa ('+dd('2027-05-12')+'–'+dd('2027-05-16')+'). Os primeiros sobem à Serie A2.','Fica definida quando acabarem todos os grupos.');
  }catch(e){console.error(e);return out;}
})(standings);
// --- gravações antigas: entram os clubes novos de Itália ---
function it59Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==27)return;
  const newIds=initialGroups.slice(27).flat().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(...initialGroups.slice(27).map(g=>g.filter(id=>newIds.includes(id))));
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.it59mig=year;
}
validate=(prev=>function(s,...a){
  try{es56Migrate(s);}catch(e){console.error(e);}
  try{it59Migrate(s);}catch(e){console.error(e);}
  return prev.call(this,s,...a);
})(validate);
"""
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__LOC__', json.dumps(loc, ensure_ascii=False)) \
       .replace('__COACH__', json.dumps(coaches, ensure_ascii=False))
CSS = ".fx-table tr.z-po .pos{background:#b8892c;color:#fff}\n" if ".fx-table tr.z-po .pos" not in html else ""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
if CSS: once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.59 aplicado:", len(loc), "localizações,", len(coaches), "treinadores,", {k: v['total'] for k, v in cal.items()})
