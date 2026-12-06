"""V5.82 · Mundial de Clubes como na realidade (prévia `versoes/previa_mundial.html`; utilizador: «Tudo como propões,
mas a cidade é sempre aleatória pelos países dos clubes que competem»).

O antigo «World Club Championship» (8 clubes espalhados de abril a junho, cada jogo em casa de um deles) dá lugar ao
Mundial de Clubes da World Skate, todos os anos na 1.ª semana de outubro (quarta a domingo; 2026 = 30/09–04/10, depois os
mesmos dias da semana), numa só cidade, no motor IT59:
- 8 clubes (definidos no início da época, `initializeClubCups` embrulhado → `state.mw82`): campeão e finalista da Liga dos
  Campeões anterior (`wse79.hist`; 2026 = FC Porto e FC Barcelona), campeão e finalista do último Pan-Americano (`am80h`;
  antes do jogo = Andes Talleres e Hispano), campeão do Japão (`jp70h`; 2026 = GF Club), o campeão do mundo (`mw82h`;
  2026 = Sporting) e 2 clubes da organização local. Repetidos e equipas B dão o lugar a mais um clube local.
  Se o teu clube for campeão de Angola, recebe o convite de África (fica com um lugar local).
- Sede sorteada entre os países dos 6 apurados diretos (`calendarDraw`, igual probabilidade por país); os 2 lugares locais vão
  para os melhores clubes desse país na época anterior; joga-se no maior pavilhão dos clubes desse país que participam.
- Sorteio 12 dias antes: os 2 europeus, os 2 pan-americanos e os 2 locais em grupos diferentes. Grupos a uma volta
  (quarta–sexta), sábado meias pelo título (1.º A×2.º B, 1.º B×2.º A) e pelo 5.º–8.º (3.º×4.º cruzados), domingo finais do
  1.º, 3.º, 5.º e 7.º lugar (empate → prolongamento e penáltis, V5.81).
- Jogos das outras provas desses clubes nesses dias passam para o dia livre seguinte (ligas pelo `ld53TeamDays`, provas
  IT59 pelo `it59FixDay`; a Superliga Argentina joga ao domingo).
- Título conta como a Liga dos Campeões na reputação do treinador e no ranking de clubes; histórico com os Mundiais de 2006,
  2008, 2025 e a Taça Intercontinental antes do jogo. Só em épocas começadas com esta versão (`state.mw82s`).
"""
import json, pathlib, sys
from datetime import date

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

MW = ['2026-09-30', '2026-10-01', '2026-10-02', '2026-10-03', '2026-10-04']
assert date.fromisoformat(MW[0]).weekday() == 2 and date.fromisoformat(MW[-1]).weekday() == 6

# vencedores antes do jogo: [ano, prova, vencedor, finalista, sede]
HIST = [
    [2025, 'Mundial de Clubes', 'Sporting', 'FC Barcelona', 'San Juan'],
    [2024, 'Taça Intercontinental', 'FC Barcelona', 'FC Porto', 'San Juan'],
    [2022, 'Taça Intercontinental', 'Hockey Trissino', 'AD Valongo', 'Valongo'],
    [2021, 'Taça Intercontinental', 'FC Porto', 'Sporting', 'Porto / Lisboa'],
    [2018, 'Taça Intercontinental', 'FC Barcelona', 'FC Porto', 'San Juan'],
    [2017, 'Taça Intercontinental', 'Benfica', 'Reus Deportiu', 'Reus'],
    [2016, 'Taça Intercontinental', 'CP Vic', 'Huracan', 'Vic'],
    [2014, 'Taça Intercontinental', 'FC Barcelona', 'Petroleros', 'Barcelona'],
    [2013, 'Taça Intercontinental', 'Benfica', 'Sport', 'Torres Novas'],
    [2012, 'Taça Intercontinental', 'HC Liceo', 'Huracan', 'A Coruña'],
    [2010, 'Taça Intercontinental', 'Reus Deportiu', 'Petroleros', 'Reus'],
    [2008, 'Mundial de Clubes', 'Reus Deportiu', 'FC Barcelona', 'Reus'],
    [2008, 'Taça Intercontinental', 'FC Barcelona', 'CPC', 'Molins de Rei'],
    [2007, 'Taça Intercontinental', 'Follonica Hockey', 'CPC', 'Follonica'],
    [2006, 'Mundial de Clubes', 'Hockey Bassano', 'Reus Deportiu', 'Luanda'],
    [2006, 'Taça Intercontinental', 'FC Barcelona', 'Olimpia', 'Alcoi'],
    [2004, 'Taça Intercontinental', 'HC Liceo', 'Estudiantil', 'Santiago de Compostela'],
    [1998, 'Taça Intercontinental', 'FC Barcelona', 'UVT', 'Barcelona'],
    [1993, 'Taça Intercontinental', 'HC Liceo', 'Estudiantil', 'A Coruña'],
    [1992, 'Taça Intercontinental', 'OC Barcelos', 'Sertãozinho HC', 'Sertãozinho'],
    [1989, 'Taça Intercontinental', 'HC Liceo', 'Estudiantil', 'A Coruña'],
    [1987, 'Taça Intercontinental', 'HC Liceo', 'CPC', 'A Coruña'],
    [1986, 'Taça Intercontinental', 'UVT', 'FC Barcelona', 'San Juan'],
    [1983, 'Taça Intercontinental', 'FC Barcelona', 'FC Porto', 'Sertãozinho'],
]
DATA = dict(d=MW, hist=HIST)

# --- validação: lugar vazio do Mundial antigo (formato novo) ---
once("c.v80?true:c.entrants.length===(i===3?8:16)", "c.v80||c.v82?true:c.entrants.length===(i===3?8:16)", "val-entrants")
once("(c.v79||c.v80||c.groups.length===clubCupRules[i].groups)", "(c.v79||c.v80||c.v82||c.groups.length===clubCupRules[i].groups)", "val-groups")
# --- histórico da carreira: nome novo ---
once("movement,...(am80PanDone()?{pan80:1}:{})});", "movement,...(am80PanDone()?{pan80:1}:{}),...(mw82On()?{mw82:1}:{})});", "history-flag")
# --- reputação do treinador e ranking de clubes: o Mundial vale o máximo ---
once("if(/WSE Champions League|Intercontinental/.test(t))return RP68.top;",
     "if(/WSE Champions League|Intercontinental|Mundial de Clubes|World Club/.test(t))return RP68.top;", "rp68")
once("new Map([[regionalLabels[1],100],", "new Map([[regionalLabels[1],100],['Mundial de Clubes',100],", "rank")

JS = r"""
// ===== V5.82 · Mundial de Clubes: 8 clubes, uma semana de outubro, sede sorteada entre os países dos clubes =====
const MW82_D=__DATA__;
const MW82='Mundial de Clubes',MW82_K=new Set(['mwa','mwb','mwk','mw3','mw5','mw7']),MW82_REC=24;
Object.assign(IT59_LBL,{mwa:MW82+' · Grupo A',mwb:MW82+' · Grupo B',mwk:MW82,mw3:MW82+' · 3.º lugar',mw5:MW82+' · 5.º ao 8.º lugar',mw7:MW82+' · 7.º lugar'});
for(const k of MW82_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('mwa','mwb','mwk','mw5','mw3','mw7');
IT59_ML.mwa={D:MW82_D.d.slice(0,3),home:false,top:2};IT59_ML.mwb={D:MW82_D.d.slice(0,3),home:false,top:2};
IT59_S.mwk=[{name:'Meias-finais',t:'one',neutral:true,D:[MW82_D.d[3]]},{name:'Final',t:'one',neutral:true,D:[MW82_D.d[4]]}];
IT59_S.mw3=[{name:'3.º lugar',t:'one',neutral:true,D:[MW82_D.d[4]]}];
IT59_S.mw5=[{name:'Meias-finais (5.º–8.º)',t:'one',neutral:true,D:[MW82_D.d[3]]},{name:'5.º lugar',t:'one',neutral:true,D:[MW82_D.d[4]]}];
IT59_S.mw7=[{name:'7.º lugar',t:'one',neutral:true,D:[MW82_D.d[4]]}];
function mw82On(s=state){return s?.mw82s!=null&&s.mw82s===s.year;}
function mw82S(){const a=state.mw82;return a&&a.y===state.year?a:null;}
function mw82H(s=state){return s.mw82h??={};}
function mw82By(n){const i=clubs.findIndex(c=>c.name===n);return i>=0?i:null;}
function mw82Ok(id){return id!=null&&!!clubs[id]&&!parentOf.has(id);}
// grupos de um país, da divisão mais alta para a mais baixa
function mw82CountryGroups(s,c){
  return (s.groups??[]).map((ids,g)=>[g,ids]).filter(([g,ids])=>ids?.length&&clubs[ids[0]]?.country===c)
    .sort((a,b)=>division(a[0])-division(b[0])||a[0]-b[0]).map(([g])=>g);
}
function mw82Ranked(s,g,ranks){try{return rankedLeague(s,g,ranks);}catch(e){return [...(s.groups?.[g]??[])].sort(am80Str);}}
// os 6 apurados diretos, por lugares (Europa 2, América 2, Ásia 1, detentor 1)
function mw82Direct(s,ranks,previous){
  const y=s.year;
  let eu=[],am=[],jp=null,hold=null;
  const h=s.wse79?.hist?.[y-1];
  if(h&&h.clW!=null)eu=[h.clW,h.clF];
  else if(y===2026)eu=[mw82By('FC Porto'),mw82By('FC Barcelona')];
  else eu=[previous?.[0]];
  const A=s.am80h??{},ys=Object.keys(A).map(Number).filter(x=>x<y&&A[x]?.pan?.[0]!=null).sort((a,b)=>b-a);
  am=ys.length?A[ys[0]].pan:[mw82By('A. Talleres'),mw82By('Hispano')];
  const J=s.jp70h?.[y-1]?.jl;
  jp=J?.length?J[0]:y===2026?mw82By('GF Club'):mw82Ranked(s,22,ranks)[0];
  const H=mw82H(s)[y-1];
  hold=H?.w??(y===2026?mw82By('Sporting'):previous?.[3]??null);
  // completa a Europa com os campeões de Portugal e Espanha
  for(const g of [0,1])for(const id of mw82Ranked(s,g,ranks))if(eu.filter(mw82Ok).length<2&&mw82Ok(id)&&!eu.includes(id))eu.push(id);
  return [eu[0],eu[1],am[0],am[1],jp,hold];
}
function mw82Plan(s,ranks,previous){
  const D=mw82Direct(s,ranks,previous),slots=Array(8).fill(null),used=new Set();
  D.forEach((id,i)=>{if(mw82Ok(id)&&!used.has(id)){slots[i]=id;used.add(id);}});
  const direct=slots.filter(id=>id!=null);
  const C=[...new Set(direct.map(id=>clubs[id].country))];
  if(!C.length)return null;
  const hc=calendarDraw(s,'mw82-sede',C)[0];
  const local=mw82CountryGroups(s,hc).flatMap(g=>mw82Ranked(s,g,ranks)).filter(id=>mw82Ok(id)&&!used.has(id));
  const me=s.team;
  // convite de África: o teu clube, se for campeão de Angola
  if(mw82Ok(me)&&!used.has(me)&&clubs[me]?.country===10&&mw82Ranked(s,18,ranks)[0]===me){slots[7]=me;used.add(me);}
  for(let i=0;i<8;i++)if(slots[i]==null){const id=local.find(x=>!used.has(x));if(id==null)continue;slots[i]=id;used.add(id);}
  if(slots.some(id=>id==null))return null;
  const host=[...slots].filter(id=>clubs[id].country===hc).sort((a,b)=>(clubArenas.get(b)?.capacity??0)-(clubArenas.get(a)?.capacity??0)||am80Str(a,b))[0];
  return {y:s.year,ids:slots,hc,host};
}
initializeClubCups=(prev=>function(s,ranks,previous,...a){
  const r=prev.call(this,s,ranks,previous,...a);
  try{
    if(s&&Array.isArray(s.clubCups)&&s.clubCups[3]){
      s.mw82s=s.year;
      s.clubCups[3]={label:regionalLabels[1],v82:1,entrants:[],groups:[],schedule:[],games:[],champion:null};
      const P=mw82Plan(s,ranks,previous);
      s.mw82=P??{y:s.year};
      if(P)s.clubCups[3].entrants=P.ids.slice();
    }
  }catch(e){console.error(e);}
  return r;
})(initializeClubCups);
advanceClubCup=(prev=>function(cup,...a){if(cup?.v82)return;return prev.call(this,cup,...a);})(advanceClubCup);
// --- criação das fases ---
function mw82Draw(){
  const P=mw82S();if(!P?.ids)return null;if(P.g)return P.g;
  const G=[[],[]];
  for(let i=0;i<8;i+=2){const p=calendarDraw(state,'mw82-pote-'+i,[P.ids[i],P.ids[i+1]]);G[0].push(p[0]);G[1].push(p[1]);}
  return P.g=G;
}
function mw82Make(k,ids,ser,sh){const o=it59Make(k,ids,ser);o.sh=sh??0;return it59Put(k,o);}
function mw82Create(k){
  const y=state.year,P=mw82S(),none=()=>it59Put(k,{y,k,none:true,done:true});
  if(!P?.ids)return none();
  if(k==='mwa'||k==='mwb'){
    if(!am80Gate(MW82_D.d[0],12))return null;
    const t=mw82Draw()[k==='mwa'?0:1];
    const o={y,k,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:false,sh:0};
    o.seed=Object.fromEntries(P.ids.map((id,i)=>[id,i+1]));
    o.sh=it59Shift(o,MW82_D.d[0]);return it59Put(k,o);
  }
  if(k==='mwk'||k==='mw5'){
    const A=it59Get('mwa'),B=it59Get('mwb');
    if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
    const x=it59MLTable(A).map(r=>r.id),z=it59MLTable(B).map(r=>r.id);if(x.length<4||z.length<4)return none();
    const o0=k==='mwk'?0:2,a1=x[o0],a2=x[o0+1],b1=z[o0],b2=z[o0+1],sh=Math.max(A.sh??0,B.sh??0);
    const o=mw82Make(k,[a1,b1,a2,b2],[it59Ser(0,0,a1,b2,1,4),it59Ser(0,1,b1,a2,2,3)],sh);
    o.lab={[a1]:(o0+1)+'.º A',[a2]:(o0+2)+'.º A',[b1]:(o0+1)+'.º B',[b2]:(o0+2)+'.º B'};
    return o;
  }
  if(k==='mw3'||k==='mw7'){
    const K=it59Get(k==='mw3'?'mwk':'mw5');if(!K)return null;if(K.none)return none();
    const sf=K.st[0];if(!sf||sf.some(s=>s.w==null))return null;
    const L=sf.map(s=>s.l).sort((p,q)=>(K.seed[p]??99)-(K.seed[q]??99));
    return mw82Make(k,L,[it59Ser(0,0,L[0],L[1],1,2)],K.sh??0);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!MW82_K.has(k))return prev(k);
  if(!mw82On())return null;
  try{return mw82Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
function mw82Done(){if(!mw82On())return true;for(const k of MW82_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&mw82Done();})(it59Done);
it59Near=(prev=>function(o){if(o&&MW82_K.has(o.k))return true;return prev(o);})(it59Near);
// --- dias do Mundial: as outras provas destes clubes fogem deles ---
function mw82Days(team){
  const P=state&&mw82On()?mw82S():null;
  if(!P?.ids||team==null||!P.ids.includes(team))return null;
  const sh=it59Get('mwa')?.sh??0;
  return MW82_D.d.map(d=>it59D(d,{y:state.year,sh}));
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{const d=mw82Days(team);if(d)return new Set([...s,...d]);}catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
it59FixDay=(prev=>function(f,year){
  const d=prev.apply(this,arguments);
  try{
    if(d==null||!f||(year!==undefined&&year!==state?.year)||!mw82On())return d;
    const k=IT59_K[f.label];if(!k||MW82_K.has(k))return d;
    const P=mw82S();if(!P?.ids)return d;
    const days=mw82Days(P.ids[0]);if(!days)return d;
    const first=days[0],last=days.at(-1);if(d<first||d>last)return d;
    let teams=[f.home,f.away];
    if(IT59_ML[k]){const o=state.it59?.[k];teams=o?.teams??teams;}   // uma jornada inteira anda junta
    if(!teams.some(id=>P.ids.includes(id)))return d;
    return last+DAY52;
  }catch(e){console.error(e);return d;}
})(it59FixDay);
// energia entre jogos seguidos
prepareMatchEnergy=(prev=>function(f,...a){
  const r=prev.call(this,f,...a);
  try{
    if(f&&mw82On()&&MW82_K.has(IT59_K[f.label]))
      for(const team of [f.home,f.away])for(const p of squad(team))if(p.fitness<90)p.fitness=Math.min(90,p.fitness+MW82_REC);
  }catch(e){console.error(e);}
  return r;
})(prepareMatchEnergy);
// pavilhão da sede
gameVenue=(prev=>function(game){
  try{
    const k=IT59_K[game?.label];
    if(k&&MW82_K.has(k)&&game.neutral){
      const h=mw82S()?.host;
      if(h!=null&&travelLocations.has(h)){const a=clubArenas.get(h);return {...travelLocations.get(h),name:a?.name??null,capacity:a?.capacity??null};}
    }
  }catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
// castigos: o Mundial conta como uma só prova
function mw82BanLabel(label){const k=IT59_K[label];return k&&MW82_K.has(k)?MW82:label;}
banPlayer=(prev=>function(p,label){return prev(p,mw82BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,mw82BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,mw82BanLabel(label),day);})(kickoffBans);
// --- classificação final 1.º–8.º ---
function mw82Order(){
  const r=k=>{const o=it59Get(k);return o&&o.champion!=null?[o.champion,o.finalist]:[null,null];};
  const out=[...r('mwk'),...r('mw3'),...r('mw5'),...r('mw7')];
  return out.every(id=>id!=null)?out:null;
}
// --- notícias ---
function mw82News(subj,text,mine,team){try{pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}}
function mw82Where(){const P=mw82S();return am80Where(P?.host)||countries[P?.hc]||'sede única';}
function mw82Dd(i,o){return am80Dd(MW82_D.d[i],o??it59Get('mwa')??{y:state.year,sh:0});}
it59CreateNews=(prev=>function(k,o){
  if(!MW82_K.has(k))return prev(k,o);
  if(!o||o.none)return;
  const P=mw82S(),me=state.team;
  if(k==='mwa'&&P?.g){
    const g=(t,n)=>'Grupo '+n+': '+t.map(id=>club(id)).join(', ');
    mw82News(MW82+': grupos sorteados','O Mundial de Clubes joga-se em '+mw82Where()+' ('+(countries[P.hc]??'')+'), de '+mw82Dd(0,o)+' a '+mw82Dd(4,o)+'. '+g(P.g[0],'A')+'. '+g(P.g[1],'B')+
      '. Os 2 primeiros de cada grupo jogam as meias-finais pelo título; os outros jogam pelo 5.º ao 8.º lugar.',P.ids.includes(me),P.ids[0]);
  }
  if((k==='mwk'||k==='mw5')&&o.seeds.includes(me)){
    const s=o.st[0].find(x=>x.a===me||x.b===me),opp=s?(s.a===me?s.b:s.a):null;
    mw82News(club(me)+(k==='mwk'?' nas meias-finais do Mundial de Clubes':' joga pelo 5.º lugar no Mundial de Clubes'),'Acabou a fase de grupos. '+(opp!=null?'Na meia-final, a '+mw82Dd(3,o)+', o adversário é '+jrO(opp)+'.':''),true);
  }
})(it59CreateNews);
it59SerNews=(prev=>function(k,o,s){
  if(!MW82_K.has(k))return prev(k,o,s);
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const opp=s.a===me?s.b:s.a,won=s.w===me,last=s.st===IT59_S[k].length-1,vs=(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp));
  if(k==='mwk'&&!last)return mw82News(won?club(me)+' na final do Mundial de Clubes':club(me)+' fora da final do Mundial de Clubes',vs+' na meia-final.'+(won?'':' Ainda joga pelo 3.º lugar.'),true);
  if(k==='mwk')return mw82News(won?club(me)+' é campeão do mundo!':club(me)+' perde a final do Mundial de Clubes',vs+' na final, em '+mw82Where()+'.',true);
  if(k==='mw5'&&!last)return mw82News(club(me)+(won?' joga pelo 5.º lugar':' joga pelo 7.º lugar')+' no Mundial de Clubes',vs+'.',true);
  const pl={mw3:[3,4],mw5:[5,6],mw7:[7,8]}[k];
  mw82News(club(me)+' em '+(won?pl[0]:pl[1])+'.º lugar no Mundial de Clubes',vs+' no último jogo.',true);
})(it59SerNews);
it59EndNews=(prev=>function(k,o){
  if(!MW82_K.has(k))return prev(k,o);
  try{
    if(k==='mwk'&&o&&o.champion!=null){
      const c=state.clubCups?.[3];if(c?.v82)c.champion=o.champion;
      if(o.champion!==state.team&&o.finalist!==state.team)mw82News(club(o.champion)+' é campeão do mundo de clubes',jrO(o.champion,true)+' venceu a final do Mundial de Clubes '+jrAo(o.finalist)+', em '+mw82Where()+'.',false,o.champion);
    }
    const ord=mw82Order(),P=mw82S();
    if(ord&&P&&!P.saved){P.saved=1;mw82H()[state.year]={w:ord[0],f:ord[1],ord,host:P.host,hc:P.hc};}
  }catch(e){console.error(e);}
})(it59EndNews);
// aviso no início da época: o teu clube vai ao Mundial
it59CatchUp=(prev=>function(day){
  try{
    const P=mw82On()?mw82S():null;
    if(P?.ids&&!P.told){
      P.told=1;
      if(P.ids.includes(state.team))mw82News(club(state.team)+' no Mundial de Clubes','O clube está entre os 8 apurados para o Mundial de Clubes, de '+mw82Dd(0)+' a '+mw82Dd(4)+
        ' em '+mw82Where()+' ('+(countries[P.hc]??'')+'). Os grupos são sorteados 12 dias antes.',true);
    }
  }catch(e){console.error(e);}
  return prev(day);
})(it59CatchUp);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!MW82_K.has(k))return prev(game);
  if(k!=='mwk')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:MW82,kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!mw82On())return;
    const o=it59Get('mwk');if(!o||o.champion==null)return;
    const out=state.compHistory??=[],y=state.year;
    if(!out.some(h=>h.year===y&&h.label===MW82)){const ord=mw82Order();out.push({year:y,kind:'cup',label:MW82,podium:(ord??[o.champion,o.finalist]).slice(0,3)});}
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{const H=state?.mw82h;if(H)for(const y of Object.keys(H))if(Number(y)<state.year-8)delete H[y];}catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
am80RL=(prev=>function(i,h){const L=prev(i,h);return L===regionalLabels[1]&&h&&h.mw82?MW82:L;})(am80RL);
// --- menu Mundo ---
const MW82_TXT='Prova oficial da World Skate, todos os anos na 1.ª semana de outubro, numa só cidade. 8 clubes: campeão e finalista da Liga dos Campeões, campeão e finalista do Pan-Americano, campeão do Japão, o campeão do mundo e 2 clubes do país da sede (sorteado entre os países dos clubes apurados). 2 grupos de 4 a uma volta; os 2 primeiros de cada grupo jogam as meias-finais e a final, os outros jogam pelo 5.º ao 8.º lugar. Empate nas eliminatórias → prolongamento e penáltis.';
function mw82Note(t){return '<section class="fx-month"><p class="fx-empty">'+esc(t)+'</p></section>';}
function mw82Season(){return 'Mundo · Época '+state.year+'/'+String(state.year+1).slice(-2);}
function mw82Final(){
  const ord=mw82Order();if(!ord)return '';
  return '<section class="fx-month"><header><span>Classificação final</span><small>'+esc(mw82Where())+'</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Clube</th><th>País</th></tr></thead><tbody>'+
    ord.map((id,i)=>'<tr'+(id===state.team?' class="mine"':'')+'><td><span class="pos">'+(i+1)+'</span></td><td><span class="fx-club">'+crestBadge(id,22)+esc(club(id))+'</span></td><td>'+esc(countries[clubs[id]?.country]??'')+'</td></tr>').join('')+
    '</tbody></table></div></section>';
}
function mw82List(P){
  const why=['Campeão europeu','Finalista europeu','Campeão pan-americano','Finalista pan-americano','Campeão do Japão','Campeão do mundo','Organização local','Organização local'];
  const D=mw82Direct(state,null,null);
  return '<section class="fx-month"><header><span>Clubes apurados</span><small>Grupos sorteados 12 dias antes</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>Clube</th><th>País</th><th>Lugar</th></tr></thead><tbody>'+
    P.ids.map((id,i)=>{const w=i<6&&D[i]===id?why[i]:clubs[id]?.country===10&&id===state.team?'Convite de África':'Organização local';
      return '<tr'+(id===state.team?' class="mine"':'')+'><td><span class="fx-club">'+crestBadge(id,22)+esc(club(id))+'</span></td><td>'+esc(countries[clubs[id]?.country]??'')+'</td><td>'+esc(w)+'</td></tr>';}).join('')+
    '</tbody></table></div></section>';
}
function mw82Page(){
  const T='<p class="fx-empty">'+esc(MW82_TXT)+'</p>';
  if(!mw82On()){
    const c=state.clubCups?.[3];
    return compHero(MW82,mw82Season())+(c&&!c.v82?renderRegionalCup(3):mw82Note('O Mundial de Clubes novo entra no jogo na próxima época.'));
  }
  const P=mw82S();
  if(!P?.ids)return compHero(MW82,mw82Season())+T+mw82Note('Não há clubes suficientes para o Mundial de Clubes desta época.');
  const dd=i=>mw82Dd(i);
  const head=mw82Note('Sede: '+mw82Where()+' ('+(countries[P.hc]??'')+') · grupos '+dd(0)+' a '+dd(2)+' · meias-finais '+dd(3)+' · finais '+dd(4)+'.');
  const k=it59Get('mwk'),champ=k&&k.champion!=null?'<div class="comp-champ">'+crestBadge(k.champion,26)+'<span>Campeão do mundo · <strong>'+esc(club(k.champion))+'</strong></span></div>':'';
  const body=P.g?it59MLSection('mwa','Grupo A','Uma volta, '+dd(0)+' a '+dd(2)+'. Os 2 primeiros vão às meias-finais.','Fica definido no sorteio.')+
      it59MLSection('mwb','Grupo B','Uma volta, '+dd(0)+' a '+dd(2)+'. Os 2 primeiros vão às meias-finais.','Fica definido no sorteio.')+
      it59BracketSection('mwk','Meias-finais e final','Meias-finais '+dd(3)+' (1.º A–2.º B e 1.º B–2.º A); final '+dd(4)+'.','Fica definido no fim dos grupos.')+
      it59BracketSection('mw3','3.º lugar',dd(4)+' · vencidos das meias-finais','Fica definido depois das meias-finais.')+
      it59BracketSection('mw5','5.º ao 8.º lugar','Meias-finais '+dd(3)+' (3.º A–4.º B e 3.º B–4.º A); jogo do 5.º lugar '+dd(4)+'.','Fica definido no fim dos grupos.')+
      it59BracketSection('mw7','7.º lugar',dd(4)+' · vencidos das meias-finais do 5.º ao 8.º','Fica definido depois das meias-finais.')+mw82Final():mw82List(P);
  return compHero(MW82,mw82Season(),'',champ)+T+head+body;
}
function mw82HistTable(){
  const cell=n=>{if(!n)return '<td>—</td>';const id=mw82By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  return '<section class="fx-month"><header><span>Antes do jogo</span><small>Mundiais de Clubes (2006, 2008, 2025) e Taça Intercontinental · World Skate, Wikipédia e rinkhockey.net</small></header><div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Ano</th><th>Prova</th><th>🏆 Vencedor</th><th>Finalista</th><th>Sede</th></tr></thead><tbody>'+
    MW82_D.hist.map(r=>'<tr><td>'+r[0]+'</td><td>'+esc(r[1])+'</td>'+cell(r[2])+cell(r[3])+'<td>'+esc(r[4]||'—')+'</td></tr>').join('')+'</tbody></table></div></section>';
}
world=function(){
  if(compView==='hist'){
    let out=compSwitch()+compHistoryView(MW82,'cup');
    if((state.compHistory??[]).some(h=>h.label===regionalLabels[1]))out+=compHistoryView(regionalLabels[1],'cup');
    return out+mw82HistTable();
  }
  let body;
  try{body=mw82Page();}catch(e){console.error(e);body=mw82Note('Não foi possível mostrar o Mundial de Clubes.');}
  return compSwitch()+body;
};
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.82 aplicado: Mundial de Clubes (8 clubes, outubro, sede sorteada entre os países dos clubes)")
