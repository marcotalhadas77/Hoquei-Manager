"""V5.71 · Colômbia: Temporada Nacional Interclubes por paradas (prévia `versoes/previa_colombia.html`; utilizador:
«Sim avança - B 10 clubes»).
Dados: `ferramentas/colombia_dados.py` → `base/colombia/colombia.json` → `ferramentas/build_db.py` (Huracanes e Manizales HC no
grupo 19; marcadores reais de 2025 no lugar de jogadores inventados; cidades dos clubes).
- O grupo 19 'Nacional Interclubes' (10 clubes) deixa de ter jornadas: a época são 4 paradas de quinta a domingo, cada uma numa
  cidade (1.ª Copa Invitacional Bogotá 26–29/11/2026, data real; 2.ª Buga 18–21/03; 3.ª Medellín 10–13/06; 4.ª Manizales
  01–04/07/2027 *; épocas seguintes + semanas inteiras).
- Cada parada no motor de Itália (`IT59_*`): grupos A e B de 5 em serpentina (`co{p}a`/`co{p}b`, uma volta: quinta 2 jornadas,
  sexta 2, sábado 1; empate vale 1 ponto) e `co{p}k`: sábado meias-finais (1.º A×2.º B, 1.º B×2.º A) e jogos do 7.º e 9.º lugar,
  domingo final, 3.º e 5.º lugar (num só jogo; empate → prolongamento e penáltis). Grupos da 1.ª parada pelo ranking anterior
  (2026: ordem real), as outras pela classificação final da parada anterior.
- Ranking Nacional (= classificação do grupo 19, `table`): em cada parada média de pontos por jogo + 1 + bónus 1,2/1,0/0,7/0,5 para
  os 4 primeiros; campeão nacional = 1.º depois da 4.ª parada. Vencedores das paradas no histórico (`state.co71h`).
- Só em épocas começadas com esta versão (`state.co71s`); gravações antigas recebem os 2 clubes novos, que só entram na época
  seguinte (`state.co71late`: até lá a liga antiga de 8 continua)."""
import json, pathlib, sys
from datetime import date, timedelta

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

COD = json.loads((ROOT / 'base' / 'colombia' / 'colombia.json').read_text(encoding="utf-8"))
PAR = [  # n.º, nome, cidade, lat, lng, pavilhão, quinta-feira do início
    (1, 'Copa Invitacional Fedepatín', 'Bogotá', 4.66, -74.09, 'Patinódromo do PRD El Salitre', '2026-11-26'),
    (2, '2.ª parada', 'Buga', 3.90, -76.30, 'Patinódromo Indulfo Lozano', '2027-03-18'),
    (3, '3.ª parada', 'Medellín', 6.25, -75.59, 'Unidade Desportiva Atanasio Girardot', '2027-06-10'),
    (4, '4.ª parada', 'Manizales', 5.06, -75.49, 'Unidade Desportiva Palogrande', '2027-07-01'),
]
P = []
for n, name, city, lat, lng, arena, thu in PAR:
    d0 = date.fromisoformat(thu); assert d0.weekday() == 3, thu
    days = [(d0 + timedelta(i)).isoformat() for i in range(4)]
    P.append(dict(n=n, name=name, city=city, lat=lat, lng=lng, arena=arena, d=days))
LOC = {n: list(v) for n, v in COD['cidades'].items()}
for c in COD['clubes']: LOC[c['nome']] = [c['cidade'], c['lat'], c['lng']]
DATA = dict(ord=COD['ordem_2026'], par=COD['paradas'], loc=LOC)

once("s.ar69mig!==undefined||s.jp70mig!==undefined||", "s.ar69mig!==undefined||s.jp70mig!==undefined||s.co71mig!==undefined||", 'academy-check')
once("  try{jp70Migrate(s);}catch(e){console.error(e);}\n", "  try{jp70Migrate(s);}catch(e){console.error(e);}\n  try{co71Migrate(s);}catch(e){console.error(e);}\n", 'validate')

JS = r"""
// ===== V5.71 · Colômbia: Temporada Nacional Interclubes por paradas (grupos, meias, final, Ranking Nacional) =====
const CO71_G=19,CO71_P=__PAR__,CO71_D=__DATA__,CO71_BONUS=[1.2,1,.7,.5];
const CO71_K=new Set();
for(const P of CO71_P){
  const p=P.n,pre='Nacional Interclubes · '+(p===1?'Copa Invitacional':p+'.ª parada');
  IT59_LBL['co'+p+'a']=pre+' · Grupo A';IT59_LBL['co'+p+'b']=pre+' · Grupo B';IT59_LBL['co'+p+'k']=pre;
  for(const x of 'abk'){CO71_K.add('co'+p+x);IT59_K[IT59_LBL['co'+p+x]]='co'+p+x;}
  IT59_ML['co'+p+'a']=IT59_ML['co'+p+'b']={D:[P.d[0],P.d[0],P.d[1],P.d[1],P.d[2]],home:false,top:2};
  IT59_S['co'+p+'k']=[{name:'Sábado',t:'one',neutral:true,D:[P.d[2]]},{name:'Domingo',t:'one',neutral:true,D:[P.d[3]]}];
  IT59_ORDER.push('co'+p+'a','co'+p+'b','co'+p+'k');
}
for(const [name,[city,lat,lng]] of Object.entries(CO71_D.loc)){
  const c=clubs.find(x=>x.country===11&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:'América do Sul'});
}
it59Flex=(prev=>function(i){return prev(i)||i===CO71_G;})(it59Flex);
function co71New(){return initialGroups[CO71_G]??[];}
function co71On(s=state){const G=s?.groups?.[CO71_G];return Array.isArray(G)&&!s.co71late&&co71New().every(id=>G.includes(id));}
function co71Active(){return co71On()&&state.co71s===state.year;}
function co71By(n){return clubs.find(c=>c.country===11&&c.name===n)?.id;}
function co71H(){return state.co71h??={};}
function co71Dd(t){return calendarFormat.format(t).slice(0,5);}
function co71DdIso(iso,o){return co71Dd(it59D(iso,o));}
function co71Pk(k){return Number(k[2]);}
function co71Name(p){return p===1?'Copa Invitacional':p+'.ª parada';}
startSeason=(prev=>function(s,...a){
  try{if(s&&s.co71late)delete s.co71late;}catch(e){console.error(e);}
  const r=prev.call(this,s,...a);
  try{if(co71On(s))s.co71s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// gravações antigas: os 2 clubes novos ficam no grupo mas fora da liga até à época seguinte
groupTeams=(prev=>function(group){
  const t=prev(group);
  if(group===CO71_G&&state?.co71late&&Array.isArray(t))return t.filter(id=>!state.co71late.includes(id));
  return t;
})(groupTeams);
// sem jornadas: a época são as 4 paradas
ld52R=(prev=>function(g){
  if(g!==CO71_G)return prev(g);
  if(co71Active())return 0;
  if(state?.co71late){const n=groupTeams(g).length;return n<2?0:(n%2?n:n-1)*2;}
  return prev(g);
})(ld52R);
leagueSchedule=(prev=>function(g){if(g===CO71_G&&co71Active())return [];return prev(g);})(leagueSchedule);
// --- cada parada: grupos de 5 em serpentina ---
function co71Prev(){
  const G=groupTeams(CO71_G)??[],h=co71H()[state.year-1]?.rank;
  const src=h??(state.year===2026?CO71_D.ord.map(co71By):[]);
  const ord=src.filter(id=>id!=null&&G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  return ord;
}
function co71Seeds(p){
  const c=state.co71g;if(c&&c.y===state.year&&c.p===p)return c;
  let ord;
  if(p===1)ord=co71Prev();
  else{const K=it59Get('co'+(p-1)+'k');if(!K||!K.done)return null;ord=(K.order??[]).slice();for(const id of co71Prev())if(!ord.includes(id))ord.push(id);}
  const A=[],B=[];
  ord.forEach((id,i)=>{const r=Math.floor(i/2);((r%2)?(i%2?A:B):(i%2?B:A)).push(id);});
  return state.co71g={y:state.year,p,ord,A,B};
}
function co71ML(k,teams,first){
  const o={y:state.year,k,teams,start:{},reg:{},rounds:fixtures(teams,false),games:[],r:0,done:false,sh:0};
  o.sh=(state.today??0)<it59D(first,o)?0:it59Shift(o,first);return o;
}
function co71Ser(o,st,i,a,b,nm){if(a==null||b==null)return null;const s=it59Ser(st,i,a,b,o.seed?.[a],o.seed?.[b]);s.nm=nm;return s;}
function co71Create(k){
  const p=co71Pk(k),x=k[3],P=CO71_P[p-1];
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(x==='a'||x==='b'){
    const S=co71Seeds(p);if(!S)return null;
    const t=x==='a'?S.A:S.B;if(t.length<2)return none();
    const o=co71ML(k,t,P.d[0]);o.seed=Object.fromEntries(S.ord.map((id,i)=>[id,i+1]));return it59Put(k,o);
  }
  const A=it59Get('co'+p+'a'),B=it59Get('co'+p+'b');
  if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
  const a=it59MLTable(A).map(r=>r.id),b=it59MLTable(B).map(r=>r.id);
  const o=it59Make(k,[...a,...b],[]);
  o.ga=a;o.gb=b;o.lab={};a.forEach((id,i)=>o.lab[id]=(i+1)+'.º A');b.forEach((id,i)=>o.lab[id]=(i+1)+'.º B');
  const ser=[co71Ser(o,0,0,a[0],b[1],'Meia-final'),co71Ser(o,0,1,b[0],a[1],'Meia-final'),co71Ser(o,0,2,a[3],b[3],'7.º lugar'),co71Ser(o,0,3,a[4],b[4],'9.º lugar')].filter(Boolean);
  ser.forEach((s,i)=>s.i=i);
  o.st=[ser];o.sh=Math.max(A.sh??0,B.sh??0);
  return it59Put(k,o);
}
it59Create=(prev=>function(k){
  if(!CO71_K.has(k))return prev(k);
  if(!co71Active())return null;
  try{return co71Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59Advance=(prev=>function(k,o){
  if(!CO71_K.has(k))return prev(k,o);
  const st=o.st.length-1,ser=o.st[st],by=nm=>ser.filter(s=>s.nm===nm);
  if(st===0){
    const sf=by('Meia-final');
    const n=[co71Ser(o,1,0,sf[0]?.w,sf[1]?.w,'Final'),co71Ser(o,1,1,sf[0]?.l,sf[1]?.l,'3.º lugar'),co71Ser(o,1,2,o.ga[2],o.gb[2],'5.º lugar')].filter(Boolean);
    n.forEach((s,i)=>s.i=i);o.st.push(n);
    if(!n.length)o.done=true;
    return;
  }
  const all=o.st.flat(),one=nm=>all.find(s=>s.nm===nm),ord=[];
  for(const nm of ['Final','3.º lugar','5.º lugar','7.º lugar','9.º lugar']){const s=one(nm);if(s)ord.push(s.w,s.l);}
  for(const id of [...o.ga,...o.gb])if(!ord.includes(id))ord.push(id);
  o.order=ord;o.champion=one('Final')?.w??ord[0];o.finalist=one('Final')?.l??ord[1]??null;o.done=true;
})(it59Advance);
it59Next=(prev=>function(k,s){const f=prev(k,s);if(f&&s?.nm&&CO71_K.has(k))f.stage=s.nm;return f;})(it59Next);
it59MLFix=(prev=>function(k,o,r){
  const out=prev(k,o,r);
  if(CO71_K.has(k))for(const f of out)f.stage='Grupo '+k[3].toUpperCase()+' · J'+(r+1);
  return out;
})(it59MLFix);
function co71Done(){if(!co71Active())return true;for(const k of CO71_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&co71Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&CO71_K.has(o.k))return clubs[state.team]?.country===11||(o.seeds??o.teams??[]).includes(state.team);
  return prev(o);
})(it59Near);
// pavilhão da parada
gameVenue=(prev=>function(game){
  try{
    const k=IT59_K[game?.label];
    if(game?.neutral&&CO71_K.has(k)){const P=CO71_P[co71Pk(k)-1];return {city:P.city,lat:P.lat,lng:P.lng,island:'',continent:'América do Sul',name:P.arena,capacity:null};}
  }catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
// dias das paradas: as outras provas fogem deles
function co71Days(){
  const out=new Set();
  for(const P of CO71_P)for(const d of P.d){const o=it59Get('co'+P.n+'a');out.add(it59D(d,o??{y:state.year}));}
  return out;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{if(team!=null&&state&&co71Active()&&groupTeams(CO71_G).includes(team))return new Set([...s,...co71Days()]);}catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
// castigos: tudo conta como Nacional Interclubes
function co71BanLabel(label){const k=IT59_K[label];return k&&CO71_K.has(k)?leagues[CO71_G]:label;}
banPlayer=(prev=>function(p,label){return prev(p,co71BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,co71BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,co71BanLabel(label),day);})(kickoffBans);
// --- Ranking Nacional ---
const CO71R={key:'',v:null};
function co71Par(p){
  const K=it59Get('co'+p+'k');if(!K||!K.done||!K.order)return null;
  const games=[...(it59Get('co'+p+'a')?.games??[]),...(it59Get('co'+p+'b')?.games??[]),...K.games],m=new Map();
  const row=id=>{if(!m.has(id))m.set(id,{j:0,pts:0});return m.get(id);};
  for(const g of games){
    const h=row(g.home),a=row(g.away);h.j++;a.j++;
    if(g.a===g.b){h.pts++;a.pts++;}else (g.a>g.b?h:a).pts+=3;
  }
  K.order.forEach((id,i)=>{const r=row(id);r.place=i+1;r.sc=(r.j?r.pts/r.j:0)+1+(CO71_BONUS[i]??0);});
  return m;
}
function co71Rank(){
  const key=state.year+'|'+[...CO71_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+(o.done?'d':''):'-';}).join(',');
  if(CO71R.key===key&&CO71R.st===state)return CO71R.v;
  const teams=groupTeams(CO71_G)??[],pars=CO71_P.map(P=>co71Par(P.n)),prevOrd=co71Prev();
  const rows=teams.map(id=>{
    const per=pars.map(m=>m?.get(id)??null);
    return {id,per,tot:per.reduce((s,x)=>s+(x?.sc??0),0),wins:per.filter(x=>x?.place===1).length,last:[...per].reverse().find(Boolean)?.place??99};
  });
  rows.sort((x,y)=>y.tot-x.tot||y.wins-x.wins||x.last-y.last||prevOrd.indexOf(x.id)-prevOrd.indexOf(y.id));
  CO71R.key=key;CO71R.st=state;CO71R.v={rows,pars};
  return CO71R.v;
}
function co71Games(){const out=[];for(const k of CO71_K){const o=it59Get(k);if(o?.games)out.push(...o.games);}return out;}
table=(prev=>function(group){
  if(group!==CO71_G||!state||!co71Active())return prev(group);
  const R=co71Rank(),rows=competitionTable(groupTeams(group),co71Games()),by=new Map(rows.map(r=>[r.id,r]));
  return R.rows.map(x=>Object.assign(by.get(x.id)??{id:x.id,j:0,v:0,e:0,d:0,f:0,a:0,p:0},{rk:x.tot,pw:x.wins}));
})(table);
// --- notícias ---
function co71News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===11)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function co71Where(p){const P=CO71_P[p-1];return P.arena+', em '+P.city;}
function co71Dates(p,o){const P=CO71_P[p-1];return co71DdIso(P.d[0],o)+' a '+co71DdIso(P.d[3],o);}
function co71CreateNews(k,o){
  if(!o||o.none)return;
  const p=co71Pk(k),me=state.team;
  if(k[3]==='a'){
    const S=state.co71g,B=it59Get('co'+p+'b')??null,mine=(S?.ord??[]).includes(me);
    co71News('Nacional Interclubes: grupos da '+co71Name(p),
      (p===1?'A época começa com a Copa Invitacional Fedepatín':'A '+co71Name(p)+' joga-se')+' de '+co71Dates(p,o)+' no '+co71Where(p)+'. Grupo A: '+(S?.A??[]).map(id=>club(id)).join(', ')+
      '. Grupo B: '+(S?.B??[]).map(id=>club(id)).join(', ')+'. Os dois primeiros de cada grupo jogam as meias-finais no sábado; final no domingo.',mine,S?.ord?.[0]);
  }
  if(k[3]==='k'){
    if(!(o.seeds??[]).includes(me))return;
    const s=o.st[0].find(x=>x.a===me||x.b===me);if(!s)return;
    const opp=s.a===me?s.b:s.a;
    co71News(club(me)+' joga '+(s.nm==='Meia-final'?'as meias-finais':'o jogo do '+s.nm)+' ('+co71Name(p)+')',
      (s.nm==='Meia-final'?'Passou a fase de grupos. ':'')+'Defronta '+jrO(opp)+' no sábado, '+co71DdIso(CO71_P[p-1].d[2],o)+'.',true);
  }
}
function co71SerNews(k,o,s){
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const p=co71Pk(k),opp=s.a===me?s.b:s.a,won=s.w===me,N=co71Name(p);
  if(s.nm==='Meia-final')return co71News(won?club(me)+' na final da '+N:club(me)+' afastado da final da '+N,(won?'Venceu ':'Perdeu frente ')+(won?jrO(opp):jrAo(opp))+(won?'. A final é no domingo.':'. Joga o 3.º lugar no domingo.'),true);
  if(s.nm==='Final')return co71News(won?club(me)+' ganha a '+N+'!':club(me)+' perde a final da '+N,(won?'Venceu ':'Perdeu frente ')+(won?jrO(opp):jrAo(opp))+' na final, no '+co71Where(p)+'.',true);
}
function co71EndNews(k,o){
  if(k[3]!=='k'||!o||o.none||!o.order)return;
  const p=co71Pk(k),me=state.team,R=co71Rank(),pos=R.rows.findIndex(r=>r.id===me);
  const top=R.rows.slice(0,3).map((r,i)=>(i+1)+'.º '+club(r.id)+' ('+r.tot.toFixed(1).replace('.',',')+')').join(', ');
  if(o.champion!==me)co71News(club(o.champion)+' ganha a '+co71Name(p),jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+' no '+co71Where(p)+'. Classificação: '+o.order.slice(0,4).map((id,i)=>(i+1)+'.º '+club(id)).join(', ')+'. Ranking Nacional: '+top+'.',o.order.includes(me),o.champion);
  if(p===CO71_P.length&&R.rows.length){
    const ch=R.rows[0].id;
    co71News(ch===me?club(me)+' é campeão nacional da Colômbia!':club(ch)+' é campeão nacional da Colômbia',
      jrO(ch,true)+' acaba a época em 1.º do Ranking Nacional ('+R.rows[0].tot.toFixed(1).replace('.',',')+' pontos)'+(R.rows[1]?', à frente '+jrDo(R.rows[1].id)+' ('+R.rows[1].tot.toFixed(1).replace('.',',')+')':'')+'.'+(pos>0&&ch!==me?' '+club(me)+' fica em '+(pos+1)+'.º.':''),ch===me||pos>=0,ch);
  }
}
it59SerNews=(prev=>function(k,o,s){if(CO71_K.has(k))return co71SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(CO71_K.has(k))return co71CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(CO71_K.has(k))return co71EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- troféu: o título nacional no último jogo da 4.ª parada ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!CO71_K.has(k))return prev(game);
  if(k!=='co'+CO71_P.length+'k')return null;
  const o=it59Get(k);if(!o||!o.done)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  const R=co71Rank();if(!R.rows.length)return null;
  return {team:R.rows[0].id,loser:R.rows[1]?.id??null,label:leagues[CO71_G],kind:'league'};
})(trophyFor);
advanceSeason=(prev=>function(...a){
  try{
    if(co71Active()){
      const H=co71H();
      H[state.year]={rank:co71Rank().rows.map(r=>r.id),par:CO71_P.map(P=>{const o=it59Get('co'+P.n+'k');return o?.done?[o.champion,o.finalist]:null;})};
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- página da liga: Ranking Nacional e quadro de cada parada ---
const CO71V={p:null};
function co71Cur(){for(const P of CO71_P){const o=it59Get('co'+P.n+'k');if(!o||!o.done)return P.n;}return CO71_P.length;}
function co71Num(x){return x==null?'—':x.toFixed(1).replace('.',',');}
function co71RankSection(){
  const R=co71Rank(),rows=table(CO71_G),by=new Map(rows.map(r=>[r.id,r]));
  const head='<tr><th>#</th><th>Clube</th>'+CO71_P.map(P=>'<th title="'+esc(P.name+' · '+P.city)+'">'+(P.n===1?'CI':P.n+'.ª')+'</th>').join('')+'<th>Total</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GM</th><th>GS</th></tr>';
  const body=R.rows.map((x,i)=>{
    const r=by.get(x.id)??{};
    return '<tr class="'+(i===0&&x.tot>0?'z-top':'')+(x.id===state.team?' mine':'')+'"><td>'+(i+1)+'</td><td>'+crestBadge(x.id,20)+' '+esc(club(x.id))+'</td>'+
      x.per.map(v=>'<td title="'+(v?esc(v.place+'.º lugar · '+v.pts+' pts em '+v.j+' jogos'):'')+'">'+(v?co71Num(v.sc)+(v.place===1?' 🏆':''):'—')+'</td>').join('')+
      '<td><b>'+co71Num(x.tot)+'</b></td><td>'+(r.j??0)+'</td><td>'+(r.v??0)+'</td><td>'+(r.e??0)+'</td><td>'+(r.d??0)+'</td><td>'+(r.f??0)+'</td><td>'+(r.a??0)+'</td></tr>';
  }).join('');
  return '<section class="fx-month"><header><span>Ranking Nacional</span><small>'+esc(es56Note(CO71_G))+'</small></header>'+
    '<div class="scroll"><table class="fx-table co71-rk"><thead>'+head+'</thead><tbody>'+body+'</tbody></table></div></section>';
}
function co71KSection(p){
  const k='co'+p+'k',o=it59Get(k),P=CO71_P[p-1];
  const head='<header><span>Meias-finais, final e lugares</span><small>'+esc('Sábado '+co71DdIso(P.d[2],o)+': meias-finais (1.º A × 2.º B, 1.º B × 2.º A), 7.º e 9.º lugar. Domingo '+co71DdIso(P.d[3],o)+': final, 3.º e 5.º lugar. Num só jogo; empate → prolongamento e penáltis.')+'</small></header>';
  if(!o)return '<section class="fx-month po54">'+head+'<p class="fx-empty">Fica definido quando acabarem os grupos.</p></section>';
  if(o.none)return '<section class="fx-month po54">'+head+'<p class="fx-empty">Não se joga esta época.</p></section>';
  const cols=['Sábado','Domingo'].map((d,st)=>'<div class="po54-col"><h4>'+d+'</h4>'+(o.st[st]?o.st[st].map(s=>'<div class="co71-nm">'+esc(s.nm)+'</div>'+it59Box(o,s)).join(''):'<p class="fx-empty">—</p>')+'</div>').join('');
  const champ=o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Vencedor · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const ord=o.order?'<div class="co71-ord">'+o.order.map((id,i)=>'<span>'+(i+1)+'.º '+crestBadge(id,18)+' '+esc(club(id))+'</span>').join('')+'</div>':'';
  const entries=o.st.map((ser,st)=>({label:st?'Domingo':'Sábado',played:o.games.some(g=>Math.floor(g.round/10)===st+1),
    games:[...o.games.filter(g=>Math.floor(g.round/10)===st+1),...ser.map(s=>it59Next(k,s)).filter(Boolean)]}));
  return '<section class="fx-month po54">'+head+champ+'<div class="po54-grid co71-grid">'+cols+'</div>'+ord+resultTabs('it59-'+k,entries)+'</section>';
}
function co71ParSections(p){
  const P=CO71_P[p-1],o=it59Get('co'+p+'a');
  const sw='<div class="fx-switch" data-nolink>'+CO71_P.map(x=>'<button data-co71="'+x.n+'"'+(x.n===p?' class="on" aria-pressed="true"':'')+'>'+esc(x.n===1?'Copa Invitacional':x.n+'.ª parada')+' · '+esc(x.city)+'</button>').join('')+'</div>';
  const info=P.name+' · '+co71Dates(p,o)+' · '+co71Where(p);
  const g=x=>it59MLSection('co'+p+x,'Grupo '+x.toUpperCase(),'Uma volta: quinta '+co71DdIso(P.d[0],o)+' (2 jornadas), sexta (2) e sábado (1). Os 2 primeiros vão às meias-finais.',p===1?'Os grupos ficam definidos no início da época.':'Os grupos ficam definidos no fim da parada anterior.');
  return '<section class="fx-month"><header><span>Paradas</span><small>'+esc(info)+'</small></header>'+sw+'</section>'+g('a')+g('b')+co71KSection(p);
}
standings=(prev=>function(){
  const out=prev();
  if(league!==CO71_G||compView==='hist'||!co71Active())return out;
  try{
    const a=out.indexOf('<section class="fx-month"><header><span>Classificação</span>');
    if(a<0)return out;
    const b=out.indexOf('<section class="fx-month"><header><span>Jornadas</span>');
    const p=CO71V.p??co71Cur();
    const e=b>a?out.indexOf('</section>',b):-1;   // sem jornadas: sai a secção «Jornadas» vazia
    return out.slice(0,a)+co71RankSection()+co71ParSections(p)+(e>0?out.slice(e+10):b>a?out.slice(b):'');
  }catch(e){console.error(e);return out;}
})(standings);
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-co71]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  CO71V.p=Number(b.dataset.co71);render();
},true);
es56Note=(prev=>function(g){
  if(g===CO71_G&&co71Active())return 'A época são 4 paradas de quinta a domingo, cada uma numa cidade. Em cada parada: média de pontos por jogo + 1 por participar + bónus para os 4 primeiros (1,2 · 1,0 · 0,7 · 0,5). O 1.º do ranking depois da 4.ª parada é campeão nacional. Não há descidas.';
  return prev(g);
})(es56Note);
// --- histórico: vencedores das paradas (os do jogo e os reais antes do jogo) ---
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  try{
    if(label!==leagues[CO71_G])return out;
    const cell=(id,name)=>id!=null?'<td>'+crestBadge(id,22)+' '+esc(club(id))+'</td>':name?'<td>'+((x=>x!=null?crestBadge(x,22)+' ':'')(co71By(name)))+esc(name)+'</td>':'<td>—</td>';
    const rows=[];
    for(const [y,h] of Object.entries(state.co71h??{}).sort((a,b)=>b[0]-a[0]))(h.par??[]).forEach((x,i)=>{if(x)rows.push('<tr><td>'+y+'/'+String(Number(y)+1).slice(-2)+'</td><td>'+esc(co71Name(i+1)+' · '+CO71_P[i].city)+'</td>'+cell(x[0])+cell(x[1])+'</tr>');});
    for(const [y,n,city,w] of CO71_D.par)rows.push('<tr><td>'+y+'</td><td>'+esc(n+'.ª parada · '+city)+'</td>'+cell(null,w)+'<td>—</td></tr>');
    return out+'<section class="fx-month"><header><span>Vencedores das paradas</span><small>No jogo e, antes, as paradas reais (Federación Colombiana de Patinaje, Abierta Varones)</small></header>'+
      '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Época</th><th>Parada</th><th>🏆 Vencedor</th><th>Finalista</th></tr></thead><tbody>'+rows.join('')+'</tbody></table></div></section>';
  }catch(e){console.error(e);return out;}
})(compHistoryView);
// --- gravações antigas: entram Huracanes e Manizales HC (jogam a partir da época seguinte) ---
function co71Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==initialGroups.length||!Array.isArray(s.groups[CO71_G]))return;
  const newIds=co71New().filter(id=>!s.groups.some(g=>g.includes(id)));
  if(!newIds.length)return;
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  // jogadores dos 2 clubes novos e os reais que a V5.71 juntou aos clubes colombianos que já existiam
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)?(p.db==null||!have.has(p.db)):clubs[p.team]?.country===11&&p.db!=null&&!have.has(p.db));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups[CO71_G]=s.groups[CO71_G].concat(newIds);
  s.co71late=newIds.slice();
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.co71mig=year;
}
"""
JS = (JS.replace('__PAR__', json.dumps(P, ensure_ascii=False)).replace('__DATA__', json.dumps(DATA, ensure_ascii=False)))
CSS = """
.co71-nm{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:#9aa7b5;margin:6px 0 3px}
.co71-grid{grid-template-columns:repeat(2,1fr)}
.co71-ord{display:flex;flex-wrap:wrap;gap:6px 14px;margin:4px 0 10px;font-size:.85rem}
.co71-ord span{display:inline-flex;align-items:center;gap:5px}
.co71-rk td:nth-child(n+3),.co71-rk th:nth-child(n+3){text-align:center}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V5.71 aplicado: Colômbia —", len(COD['clubes']), "clubes novos; paradas", ', '.join(p['city'] + ' ' + p['d'][0] for p in P))
