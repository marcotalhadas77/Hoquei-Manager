"""V5.72 · México como na realidade (prévia `versoes/previa_mexico.html`; utilizador: «Sim, opção A» e «Joga a liga» para o Cuervos).
Dados: `ferramentas/mexico_dados.py` → `base/mexico/mexico.json` → `ferramentas/build_db.py` (Cuervos no grupo 20; Andrik González
de Rosas no Pee Wees; idades e nacionalidade dos jogadores da seleção).
- Liga Mexicana (grupo 20, 8 clubes): uma volta, 7 jornadas em 4 domingos — 18/04 (2), 16/05 (2), 20/06 (2) e 04/07/2027 (1; o
  real é 08/08, fora da época do jogo) — há dias com 2 jogos da mesma equipa, como na realidade. Campeão = 1.º.
- Nacional Mexicano (taça, motor de Itália `IT59_*`) no Deportivo Margarita Maza de Juárez (Cidade do México), 10–11/07/2027 *
  (real: 22–23/08): as 8 da liga + Colorado Stallions (convidado dos EUA, campeão em 2026); grupos A (5) e B (4) em serpentina
  pela classificação da liga dessa época (`mxa`/`mxb`, sábado e domingo), domingo meias-finais (1.º A × 2.º B, 1.º B × 2.º A) e
  final (`mxk`, num só jogo; empate → prolongamento e penáltis). Taças › México.
- Só em épocas começadas com esta versão (`state.mx72s`); gravações antigas recebem o Cuervos (só entra na liga na época
  seguinte, `state.mx72late`) e os jogadores novos."""
import json, pathlib, sys, re
from datetime import date

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
ROOT = pathlib.Path(__file__).resolve().parents[2]
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

MXD = json.loads((ROOT / 'base' / 'mexico' / 'mexico.json').read_text(encoding="utf-8"))
LIGA = ['2027-04-18', '2027-05-16', '2027-06-20', '2027-07-04']
NAC = ['2027-07-10', '2027-07-11']
assert all(date.fromisoformat(x).weekday() == 6 for x in LIGA)
assert date.fromisoformat(NAC[0]).weekday() == 5 and date.fromisoformat(NAC[1]).weekday() == 6
DATA = dict(liga=LIGA, nac=NAC, ord=MXD['ordem_2026'], hist=MXD['historico'],
            loc=[[c['nome'], c['cidade'], c['lat'], c['lng']] for c in MXD['clubes']])

once("s.jp70mig!==undefined||s.co71mig!==undefined||", "s.jp70mig!==undefined||s.co71mig!==undefined||s.mx72mig!==undefined||", 'academy-check')
once("  try{co71Migrate(s);}catch(e){console.error(e);}\n", "  try{co71Migrate(s);}catch(e){console.error(e);}\n  try{mx72Migrate(s);}catch(e){console.error(e);}\n", 'validate')
n_cups = html.count("[0,1,2,3,4,6,7,10,14]")
if n_cups < 12: raise SystemExit("[paises-tacas] âncora encontrada " + str(n_cups) + " vezes")
html = html.replace("[0,1,2,3,4,6,7,10,14]", "[0,1,2,3,4,6,7,10,12,14]")

JS = r"""
// ===== V5.72 · México: Liga Mexicana em 4 domingos e Nacional Mexicano (grupos, meias-finais e final) =====
const MX72_G=20,MX72_D=__DATA__,MX72_K=new Set(['mxa','mxb','mxk']),MX72_LBL='Nacional Mexicano';
const MX72_VEN={city:'Cidade do México',lat:19.49,lng:-99.11,island:'',continent:'América do Norte',name:'Deportivo Margarita Maza de Juárez',capacity:null};
for(const [name,city,lat,lng] of MX72_D.loc){
  const c=clubs.find(x=>x.country===12&&x.name===name);
  if(c&&!travelLocations.has(c.id))travelLocations.set(c.id,{city,lat,lng,island:'',continent:'América do Norte'});
}
Object.assign(IT59_LBL,{mxa:MX72_LBL+' · Grupo A',mxb:MX72_LBL+' · Grupo B',mxk:MX72_LBL});
for(const k of MX72_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('mxa','mxb','mxk');
IT59_ML.mxa={D:[MX72_D.nac[0],MX72_D.nac[0],MX72_D.nac[0],MX72_D.nac[0],MX72_D.nac[1],MX72_D.nac[1]],home:false};
IT59_ML.mxb={D:[MX72_D.nac[0],MX72_D.nac[0],MX72_D.nac[1],MX72_D.nac[1],MX72_D.nac[1]],home:false};
IT59_S.mxk=[{name:'Meias-finais',t:'one',neutral:true,D:[MX72_D.nac[1]]},{name:'Final',t:'one',neutral:true,D:[MX72_D.nac[1]]}];
it59Flex=(prev=>function(i){return prev(i)||i===MX72_G;})(it59Flex);
function mx72New(){return initialGroups[MX72_G]??[];}
function mx72On(s=state){const G=s?.groups?.[MX72_G];return Array.isArray(G)&&!s.mx72late&&mx72New().every(id=>G.includes(id));}
function mx72Active(){return mx72On()&&state.mx72s===state.year;}
function mx72By(n){return clubs.find(c=>c.country===12&&c.name===n)?.id;}
function mx72Guest(){return clubs.find(c=>c.country===13&&c.name==='Colorado Stallions')?.id;}
function mx72H(){return state.mx72h??={};}
function mx72Dd(t){return calendarFormat.format(t).slice(0,5);}
function mx72DdIso(iso,o){return mx72Dd(it59D(iso,o));}
startSeason=(prev=>function(s,...a){
  try{if(s&&s.mx72late)delete s.mx72late;}catch(e){console.error(e);}
  const r=prev.call(this,s,...a);
  try{if(mx72On(s))s.mx72s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// gravações antigas: o Cuervos fica no grupo mas fora da liga até à época seguinte
groupTeams=(prev=>function(group){
  const t=prev(group);
  if(group===MX72_G&&state?.mx72late&&Array.isArray(t))return t.filter(id=>!state.mx72late.includes(id));
  return t;
})(groupTeams);
// --- Liga Mexicana: uma volta em 4 domingos (2 jornadas por dia nos 3 primeiros) ---
ld52R=(prev=>function(g){
  if(g!==MX72_G)return prev(g);
  if(mx72Active()){const n=state?.groups?.[g]?.length??0;return n<2?0:(n%2?n:n-1);}
  if(state?.mx72late){const n=groupTeams(g).length;return n<2?0:(n%2?n:n-1)*2;}
  return prev(g);
})(ld52R);
leagueSchedule=(prev=>function(g){
  if(g!==MX72_G||!mx72Active())return prev(g);
  const teams=groupTeams(g);
  return teams.length>1?fixtures(calendarDraw(state,'liga-'+g,teams),false,state.year>=(state.alternatingFrom??Infinity)):[];
})(leagueSchedule);
function mx72Days(R){
  const D=MX72_D.liga,out=[];
  D.forEach((d,i)=>{const n=Math.floor(R/D.length)+(i<R%D.length?1:0);for(let k=0;k<n;k++)out.push(d);});
  return out;
}
ld52Base=(prev=>function(g,R){
  if(g!==MX72_G||!mx72Active()||R<1)return prev(g,R);
  return mx72Days(R).map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// --- Nacional Mexicano: grupos em serpentina pela liga, o convidado pela força ---
function mx72Seeds(){
  const c=state.mx72g;if(c&&c.y===state.year)return c;
  const ord=table(MX72_G).map(r=>r.id),gu=mx72Guest();
  if(gu!=null&&!ord.includes(gu)){
    let i=0;while(i<ord.length&&clubBase(clubs[ord[i]])>=clubBase(clubs[gu]))i++;
    ord.splice(i,0,gu);
  }
  const A=[],B=[];
  ord.forEach((id,i)=>{const r=Math.floor(i/2);((r%2)?(i%2?A:B):(i%2?B:A)).push(id);});
  return state.mx72g={y:state.year,ord,A,B};
}
function mx72Create(k){
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(k==='mxa'||k==='mxb'){
    if(it59Pend(MX72_G))return null;
    const S=mx72Seeds(),t=k==='mxa'?S.A:S.B;if(t.length<2)return none();
    const o={y:state.year,k,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:false,sh:0};
    o.seed=Object.fromEntries(S.ord.map((id,i)=>[id,i+1]));
    o.sh=it59Shift(o,MX72_D.nac[0]);return it59Put(k,o);
  }
  const A=it59Get('mxa'),B=it59Get('mxb');
  if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
  const a=it59MLTable(A).map(r=>r.id),b=it59MLTable(B).map(r=>r.id);
  if(a.length<2||b.length<2)return none();
  const o=it59Make(k,[a[0],b[0],a[1],b[1]],[]);
  o.lab={[a[0]]:'1.º A',[a[1]]:'2.º A',[b[0]]:'1.º B',[b[1]]:'2.º B'};
  o.st=[[it59Ser(0,0,a[0],b[1],1,4),it59Ser(0,1,b[0],a[1],2,3)]];
  o.sh=Math.max(A.sh??0,B.sh??0);
  return it59Put(k,o);
}
it59Create=(prev=>function(k){
  if(!MX72_K.has(k))return prev(k);
  if(!mx72Active())return null;
  try{return mx72Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59MLFix=(prev=>function(k,o,r){
  const out=prev(k,o,r);
  if(MX72_K.has(k))for(const f of out)f.stage='Grupo '+k[2].toUpperCase()+' · J'+(r+1);
  return out;
})(it59MLFix);
function mx72Done(){if(!mx72Active())return true;for(const k of MX72_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&mx72Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&MX72_K.has(o.k))return clubs[state.team]?.country===12||(o.seeds??o.teams??[]).includes(state.team);
  return prev(o);
})(it59Near);
gameVenue=(prev=>function(game){
  try{if(game?.neutral&&MX72_K.has(IT59_K[game?.label]))return {...MX72_VEN};}catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
// dias do Nacional: as outras provas das equipas que o jogam fogem deles
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{
    if(team!=null&&state&&mx72Active()&&(groupTeams(MX72_G).includes(team)||team===mx72Guest())){
      const o=it59Get('mxa')??{y:state.year};
      return new Set([...s,...MX72_D.nac.map(d=>it59D(d,o))]);
    }
  }catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
// castigos: grupos e eliminatórias contam como uma só prova
function mx72BanLabel(label){const k=IT59_K[label];return k&&MX72_K.has(k)?MX72_LBL:label;}
banPlayer=(prev=>function(p,label){return prev(p,mx72BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,mx72BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,mx72BanLabel(label),day);})(kickoffBans);
// --- notícias ---
function mx72News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===12)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function mx72CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team;
  if(k==='mxa'){
    const S=state.mx72g,mine=(S?.ord??[]).includes(me),gu=mx72Guest();
    mx72News('Nacional Mexicano: grupos definidos',
      'O Nacional joga-se a '+mx72DdIso(MX72_D.nac[0],o)+' e '+mx72DdIso(MX72_D.nac[1],o)+' no Deportivo Margarita Maza de Juárez, na Cidade do México. Grupo A: '+(S?.A??[]).map(id=>club(id)).join(', ')+
      '. Grupo B: '+(S?.B??[]).map(id=>club(id)).join(', ')+'. Os dois primeiros de cada grupo jogam as meias-finais no domingo, e a final é no mesmo dia.'+(gu!=null&&(S?.ord??[]).includes(gu)?' '+club(gu)+' entra como convidado dos Estados Unidos.':''),mine,S?.ord?.[0]);
  }
  if(k==='mxk'){
    const s=o.st[0].find(x=>x.a===me||x.b===me);if(!s)return;
    mx72News(club(me)+' nas meias-finais do Nacional Mexicano','Passou a fase de grupos. Defronta '+jrO(s.a===me?s.b:s.a)+' no domingo, '+mx72DdIso(MX72_D.nac[1],o)+'; a final é no mesmo dia.',true);
  }
}
function mx72SerNews(k,o,s){
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const opp=s.a===me?s.b:s.a,won=s.w===me,fin=s.st===IT59_S.mxk.length-1;
  if(!fin)return mx72News(won?club(me)+' na final do Nacional Mexicano':club(me)+' afastado da final do Nacional Mexicano',(won?'Venceu '+jrO(opp)+'. A final é ainda hoje.':'Perdeu frente '+jrAo(opp)+'.'),true);
  mx72News(won?club(me)+' ganha o Nacional Mexicano!':club(me)+' perde a final do Nacional Mexicano',(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' na final, no Deportivo Margarita Maza de Juárez.',true);
}
function mx72EndNews(k,o){
  if(k!=='mxk'||!o||o.none||o.champion==null||o.champion===state.team||o.finalist===state.team)return;   // o finalista já teve «perde a final»
  mx72News(club(o.champion)+' ganha o Nacional Mexicano',jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+' no Deportivo Margarita Maza de Juárez, na Cidade do México.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(MX72_K.has(k))return mx72SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(MX72_K.has(k))return mx72CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(MX72_K.has(k))return mx72EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- troféu e histórico ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!MX72_K.has(k))return prev(game);
  if(k!=='mxk')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:MX72_LBL,kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!mx72Active())return;
    const o=it59Get('mxk'),out=state.compHistory??=[],y=state.year;
    if(o&&o.champion!=null&&!out.some(h=>h.year===y&&h.label===MX72_LBL))out.push({year:y,kind:'cup',label:MX72_LBL,podium:[o.champion,o.finalist].filter(x=>x!=null)});
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(mx72Active()){
      const o=it59Get('mxk'),H=mx72H();
      H[state.year]={liga:table(MX72_G).map(r=>r.id),nac:o&&o.champion!=null?[o.champion,o.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
es56Note=(prev=>function(g){
  if(g===MX72_G&&mx72Active())return 'Uma volta, jogada em 4 domingos (abril, maio, junho e julho): nos 3 primeiros dias cada equipa pode jogar 2 vezes. O 1.º é campeão do México. Todos jogam depois o Nacional Mexicano (Taças › México). Não há descidas.';
  return prev(g);
})(es56Note);
// --- histórico real antes do jogo ---
function mx72HistTable(title,rows,cols){
  const cell=n=>{if(!n)return '<td>—</td>';const id=mx72By(n)??clubs.find(c=>c.name===n)?.id;return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  return '<section class="fx-month"><header><span>'+esc(title)+'</span><small>rinkhockeypro.com · Federación Mexicana de Patines sobre Ruedas</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr>'+cols.map(c=>'<th>'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map(r=>'<tr><td>'+esc(String(r[0]))+'</td>'+r.slice(1).map(cell).join('')+'</tr>').join('')+'</tbody></table></div></section>';
}
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  try{
    if(label===leagues[MX72_G])return out+mx72HistTable('Liga Mexicana antes do jogo',MX72_D.hist.map(r=>[r[0],r[1]]),['Ano','🏆 Campeão']);
    if(label===MX72_LBL)return out+mx72HistTable('Nacional Mexicano antes do jogo',MX72_D.hist.map(r=>[r[0],r[2],r[3]]),['Ano','🏆 Vencedor','Finalista']);
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
// --- Taças › México ---
const MX72_TXT='As 8 equipas da Liga Mexicana e um convidado dos Estados Unidos (Colorado Stallions, vencedor em 2026), num fim de semana de julho no Deportivo Margarita Maza de Juárez, na Cidade do México. Dois grupos pela classificação da liga; os 2 primeiros de cada grupo jogam as meias-finais e a final no domingo (num só jogo; empate → prolongamento e penáltis).';
countryCups=(prev=>function(country){
  if(country!==12)return prev(country);
  return [{rule:{label:MX72_LBL,title:MX72_TXT,country:12},cup:null,intro:''}];
})(countryCups);
function mx72Page(){
  cupPick=MX72_LBL;
  const o=it59Get('mxa');
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,2,3,4,6,7,10,12,14].map(id=>option(id,countries[id],12)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+option(MX72_LBL,MX72_LBL,MX72_LBL)+'</select>';
  const season='Taças · México · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const K=it59Get('mxk');
  const champ=K&&K.champion!=null?'<div class="comp-champ">'+crestBadge(K.champion,26)+'<span>Vencedor · <strong>'+esc(club(K.champion))+'</strong></span></div>':'';
  const d0=mx72DdIso(MX72_D.nac[0],o),d1=mx72DdIso(MX72_D.nac[1],o);
  const g=x=>it59MLSection('mx'+x,'Grupo '+x.toUpperCase(),'Uma volta, '+d0+' e '+d1+'. Os 2 primeiros vão às meias-finais.','Os grupos ficam definidos no fim da Liga Mexicana.');
  return compHero(MX72_LBL,season,controls,champ)+'<p class="fx-empty">'+esc(MX72_TXT)+'</p>'+g('a')+g('b')+
    it59BracketSection('mxk','Meias-finais e final','Domingo '+d1+' · Deportivo Margarita Maza de Juárez, Cidade do México','Fica definido quando acabarem os grupos.');
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==12||compView==='hist')return prev();
  if(!mx72Active())return compSwitch()+compHero(MX72_LBL,'Taças · México','')+'<section class="fx-month"><header><span>Nacional Mexicano</span></header><p class="fx-empty">Esta competição entra no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+mx72Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entra o Cuervos (joga a partir da época seguinte) e os jogadores novos dos clubes mexicanos ---
function mx72Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==initialGroups.length||!Array.isArray(s.groups[MX72_G]))return;
  const newIds=mx72New().filter(id=>!s.groups.some(g=>g.includes(id)));
  if(!newIds.length)return;
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)?(p.db==null||!have.has(p.db)):clubs[p.team]?.country===12&&p.db!=null&&!have.has(p.db));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups[MX72_G]=s.groups[MX72_G].concat(newIds);
  s.mx72late=newIds.slice();
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.mx72mig=year;
}
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.72 aplicado: México — Liga Mexicana", LIGA[0], "…", LIGA[-1], "; Nacional", NAC[0], "e", NAC[1], "; países com taças:", n_cups)
