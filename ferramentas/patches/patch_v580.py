"""V5.80 · Taças americanas de clubes (prévia `versoes/previa_america.html`; utilizador: «2027»).

A antiga «South American Club Championship» (16 clubes, inventada, espalhada de novembro a janeiro) dá lugar a 3 provas reais,
todas numa só cidade e no motor IT59 (como os torneios da Colômbia e dos EUA):

1. Pan-Americano de Clubes (World Skate America): todos os anos, a partir de novembro de 2027 (em 2026 não houve). 24 clubes:
   detentor + Chile 4 (Liga de Honor anterior) + Colômbia 2 (Ranking Nacional anterior) + Argentina o resto (`ar69Am`:
   Superliga, Campeonato Argentino, San Juan/Mendoza/Buenos Aires); o país da sede recebe mais 2 (Argentina: 6 clubes da
   região da sede). Brasil, EUA e México só com o clube do utilizador, se for campeão/vice (Brasil) ou campeão. Lista feita no
   início da época (`initializeClubCups` embrulhado → `state.am80.pan`). Sede pela ordem `AM80_PH` (ano % 4: Colômbia,
   San Juan, Chile, Mendoza; 2027 = Mendoza), pavilhão maior da região. 6 grupos de 4 por potes (`pa1`–`pa6`, 09–11/11 em
   2026, deslocado como as ligas), Copa de Oro (6 primeiros + 2 melhores segundos), Plata e Bronce (`pao`/`pap`/`pab`:
   quartos, meias, final; 3.º lugar da Oro `pao3`). Campeão e finalista da Oro → Mundial de Clubes (`previous[2]`/`[4]`
   pelo `am80Prev`; `clubCups[2]` passa a lugar vazio com `v80`).
2. Sul-Americano de Clubes: épocas cujo julho é ano par (1.ª em julho de 2028). 8 clubes: Argentina 3, Brasil 2, Chile 1,
   Colômbia 1 e +1 para o país da sede (`AM80_SH`: Argentina, Chile, Brasil). 2 grupos de 4, meias, 3.º lugar e final.
3. Copa do Brasil Internacional (Sertãozinho, todos os anos em julho): 6 primeiros do Brasileiro + o 1.º da Colômbia + o
   campeão argentino (julho de ano ímpar) ou chileno (ano par). 2 grupos de 4, meias e final.

Páginas no menu América, histórico com os vencedores reais antes do jogo; troféus, castigos, energia entre jogos seguidos,
datas fora das outras provas (`ld53TeamDays`). Só em épocas começadas com esta versão (`state.am80s`)."""
import json, pathlib, sys
from datetime import date

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    if html.count(old) != 1:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes")
    html = html.replace(old, new)

def times(old, new, label, n):
    global html
    if html.count(old) != n:
        raise SystemExit("[" + label + "] âncora encontrada " + str(html.count(old)) + " vezes (esperado " + str(n) + ")")
    html = html.replace(old, new)

PAN = ['2026-11-09', '2026-11-10', '2026-11-11', '2026-11-12', '2026-11-13', '2026-11-14']
SA = ['2027-07-12', '2027-07-13', '2027-07-14', '2027-07-16', '2027-07-17']
CB = ['2027-07-19', '2027-07-20', '2027-07-21', '2027-07-23', '2027-07-24']
for d in (PAN, SA, CB):
    assert date.fromisoformat(d[0]).weekday() == 0 and date.fromisoformat(d[-1]).weekday() == 5, d

# vencedores reais antes do jogo: [ano, vencedor, finalista, sede]
HIST = {
    'pan': [[2025, 'Andes Talleres', 'Hispano', 'San Juan'], [2024, 'HC San Jorge', 'Andes Talleres', 'Ibagué']],
    'sa': [[2022, 'Unión Vecinal Trinidad', '', ''], [2019, 'L. Murialdo Guaymallén', 'Centro Valenciano', 'San Juan'],
           [2018, 'L. Murialdo Guaymallén', 'Concepción Patín Club', 'Santos'], [2017, 'Concepción Patín Club', 'Centro Valenciano', 'Recife'],
           [2016, 'Andes Talleres', 'Estudiantil Porteño', 'Mendoza'], [2015, 'Club Atlético Huracán', 'CA Unión Villa Krause', 'Buenos Aires'],
           [2014, 'C Ciudad de Buenos Aires', 'Club Atlético Huracán', 'Buenos Aires'], [2013, 'Club Petroleros YPF', 'CA Unión Villa Krause', 'Santiago'],
           [2012, 'Sport Club do Recife', 'CA San Lorenzo', 'Buenos Aires'], [2011, 'Club Atlético Huracán', 'Olimpia PC Trinidad', 'Sertãozinho'],
           [2010, 'Olimpia PC Trinidad', 'Universidad Católica', 'Santiago'], [2009, 'Unión Estudiantil', 'Concepción Patín Club', 'San Juan'],
           [2008, 'Club Petroleros YPF', 'Concepción Patín Club', 'Recife'], [2007, 'Concepción Patín Club', 'Centro Valenciano', 'Malargüe'],
           [2006, 'Concepción Patín Club', 'Olimpia PC Trinidad', 'Recife'], [2005, 'Olimpia PC Trinidad', 'Unión Estudiantil', 'Mendoza'],
           [2004, 'Unión Vecinal Trinidad', 'Concepción Patín Club', 'Teresópolis'], [2001, 'Unión Estudiantil', 'Club Atlético Palmira', 'Mendoza'],
           [2000, 'Unión Estudiantil', 'Clube Português do Recife', 'Santiago'], [1999, 'Concepción Patín Club', 'Sertãozinho HC', 'Sertãozinho'],
           [1998, 'Unión Vecinal Trinidad', 'Olimpia PC Trinidad', 'Sertãozinho'], [1997, 'Unión Vecinal Trinidad', 'Casa de Italia San Martín', 'Talcahuano'],
           [1996, 'Unión Estudiantil', 'Concepción Patín Club', 'Buenos Aires'], [1994, 'Unión Estudiantil', 'Unión Vecinal Trinidad', 'Sertãozinho'],
           [1993, 'Unión Estudiantil', 'Olimpia PC Trinidad', 'Buenos Aires'], [1992, 'Unión Estudiantil', 'Unión Social San Juan', 'Argentina'],
           [1991, 'Sertãozinho HC', 'Unión Social San Juan', 'Recife'], [1990, 'Unión Vecinal Trinidad', 'Sertãozinho HC', 'Santiago'],
           [1989, 'Unión Vecinal Trinidad', 'Unión Estudiantil', 'Buenos Aires'], [1988, 'Unión Estudiantil', 'Sertãozinho HC', 'Sertãozinho'],
           [1987, 'Unión Vecinal Trinidad', 'Unión Estudiantil', 'Santiago'], [1986, 'Concepción Patín Club', 'Unión Vecinal Trinidad', 'San Juan'],
           [1985, 'Sertãozinho HC', 'Unión Vecinal Trinidad', 'Sertãozinho'], [1984, 'Unión Vecinal Trinidad', 'Concepción Patín Club', 'San Juan'],
           [1983, 'Concepción Patín Club', 'CE Manuel de Salas', 'Sertãozinho'], [1982, 'Sertãozinho HC', 'Atlético Club San Martín', 'San Juan']],
    'cb': [[2025, 'Mogiana HC', 'Sertãozinho HC', 'Sertãozinho'], [2024, 'Mogiana HC', 'Sertãozinho HC', 'Sertãozinho']],
}
# nomes das fontes → nome do clube no jogo (para o emblema)
NOMES = {'Andes Talleres': 'A. Talleres', 'Unión Vecinal Trinidad': 'UVT', 'Concepción Patín Club': 'CPC', 'Olimpia PC Trinidad': 'Olimpia',
         'Club Atlético Huracán': 'Huracan', 'L. Murialdo Guaymallén': 'Murialdo', 'Club Petroleros YPF': 'Petroleros',
         'Sport Club do Recife': 'Sport', 'Centro Valenciano': 'Valenciano', 'CA San Lorenzo': 'San Lorenzo', 'C Ciudad de Buenos Aires': 'Ciudad',
         'Clube Português do Recife': 'Clube Português', 'Casa de Italia San Martín': 'Casa de Italia'}
DATA = dict(pan=PAN, sa=SA, cb=CB, hist=HIST, nomes=NOMES)

# --- validação: o lugar vazio da taça americana antiga (formato novo) ---
once("(c.v79?c.entrants.length>=2:c.entrants.length===(i===3?8:16))", "(c.v79?c.entrants.length>=2:c.v80?true:c.entrants.length===(i===3?8:16))", "val-entrants")
once("(c.v79||c.groups.length===clubCupRules[i].groups)", "(c.v79||c.v80||c.groups.length===clubCupRules[i].groups)", "val-groups")
# --- Mundial de Clubes: campeão e finalista da Copa de Oro do Pan-Americano ---
once("  if(americanFinal)previous.push(americanFinal.winner===americanFinal.home?americanFinal.away:americanFinal.home);\n",
     "  if(americanFinal)previous.push(americanFinal.winner===americanFinal.home?americanFinal.away:americanFinal.home);\n  try{am80Prev(previous);}catch(e){console.error(e);}\n", "previous")
once("regionalChampions:previous.slice(2,4),competition:leagues[group],movement});",
     "regionalChampions:previous.slice(2,4),competition:leagues[group],movement,...(am80PanDone()?{pan80:1}:{})});", "history-flag")
# --- nomes dos títulos guardados no histórico (Pan-Americano em vez do nome antigo) ---
once("if(champion===team)titles.push([...cups,...regionalLabels][i]);", "if(champion===team)titles.push(am80RL(i,entry));", "coach-titles")
times("clubs[id]?([...cups,...regionalLabels][i])+' — '", "clubs[id]?(am80RL(i,h))+' — '", "history-labels", 2)
once("if(winner===id&&regionalLabels[i])titles.push({year:h.year,label:regionalLabels[i]});",
     "if(winner===id&&regionalLabels[i])titles.push({year:h.year,label:am80RL(cups.length+i,h)});", "club-titles")
# --- reputação do treinador: o Pan-Americano conta como prova internacional ---
once("WSE|Continental|Sul-?[Aa]meric|Sudameric|Europ", "WSE|Continental|Sul-?[Aa]meric|Pan-?[Aa]meric|Sudameric|Europ", "rp68")

JS = r"""
// ===== V5.80 · Taças americanas de clubes: Pan-Americano, Sul-Americano e Copa do Brasil Internacional =====
const AM80_D=__DATA__;
const AM80_PAN='Pan-Americano de Clubes',AM80_SA='Sul-Americano de Clubes',AM80_CB='Copa do Brasil Internacional';
const AM80_GK=['pa1','pa2','pa3','pa4','pa5','pa6'],AM80_CK=['pao','pap','pab'];
const AM80_K=new Set([...AM80_GK,...AM80_CK,'pao3','sa1','sa2','sak','sa3','cb1','cb2','cbk']);
const AM80_COPA={pao:'Copa de Oro',pap:'Copa de Plata',pab:'Copa de Bronce'};
const AM80_PH=[19,2,8,48];   // sede do Pan-Americano pelo ano % 4: Colômbia, San Juan, Chile, Mendoza (2024 Ibagué, 2025 San Juan)
const AM80_SH=[2,8,17];      // sede do Sul-Americano (julho de 2028, 2030, 2032…): Argentina, Chile, Brasil (2026 foi no Brasil)
const AM80_REC=24;
AM80_GK.forEach((k,i)=>{IT59_LBL[k]=AM80_PAN+' · Grupo '+'ABCDEF'[i];});
Object.assign(IT59_LBL,{pao:AM80_PAN+' · Copa de Oro',pap:AM80_PAN+' · Copa de Plata',pab:AM80_PAN+' · Copa de Bronce',pao3:AM80_PAN+' · 3.º lugar',
  sa1:AM80_SA+' · Grupo A',sa2:AM80_SA+' · Grupo B',sak:AM80_SA,sa3:AM80_SA+' · 3.º lugar',cb1:AM80_CB+' · Grupo A',cb2:AM80_CB+' · Grupo B',cbk:AM80_CB});
for(const k of AM80_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push(...AM80_GK,...AM80_CK,'pao3','sa1','sa2','sak','sa3','cb1','cb2','cbk');
for(const k of AM80_GK)IT59_ML[k]={D:AM80_D.pan.slice(0,3),home:false,top:1};
for(const k of AM80_CK)IT59_S[k]=[{name:'Quartos de final',t:'one',neutral:true,D:[AM80_D.pan[3]]},
  {name:'Meias-finais',t:'one',neutral:true,D:[AM80_D.pan[4]]},{name:'Final',t:'one',neutral:true,D:[AM80_D.pan[5]]}];
IT59_S.pao3=[{name:'3.º lugar',t:'one',neutral:true,D:[AM80_D.pan[5]]}];
IT59_ML.sa1={D:AM80_D.sa.slice(0,3),home:false,top:2};IT59_ML.sa2={D:AM80_D.sa.slice(0,3),home:false,top:2};
IT59_S.sak=[{name:'Meias-finais',t:'one',neutral:true,D:[AM80_D.sa[3]]},{name:'Final',t:'one',neutral:true,D:[AM80_D.sa[4]]}];
IT59_S.sa3=[{name:'3.º lugar',t:'one',neutral:true,D:[AM80_D.sa[4]]}];
IT59_ML.cb1={D:AM80_D.cb.slice(0,3),home:false,top:2};IT59_ML.cb2={D:AM80_D.cb.slice(0,3),home:false,top:2};
IT59_S.cbk=[{name:'Meias-finais',t:'one',neutral:true,D:[AM80_D.cb[3]]},{name:'Final',t:'one',neutral:true,D:[AM80_D.cb[4]]}];
function am80On(s=state){return s?.am80s!=null&&s.am80s===s.year;}
function am80PanYear(y){return y>=2027;}
function am80SaYear(y){return y>=2027&&(y+1)%2===0;}
function am80S(){const a=state.am80;return a&&a.y===state.year?a:(state.am80={y:state.year});}
function am80NotB(id){return id!=null&&!!clubs[id]&&!parentOf.has(id);}
function am80Str(a,b){return clubBase(clubs[b])-clubBase(clubs[a])||a-b;}
function am80Dd(iso,o){return calendarFormat.format(it59D(iso,o??{y:state.year,sh:0})).slice(0,5);}
function am80Ctry(id){return clubs[id]?.country;}
function am80By(n){return clubs.find(c=>c.name===n)?.id;}
function am80PanDone(){return am80On()&&it59Get('pao')?.champion!=null;}
function am80RL(i,h){const L=[...cups,...regionalLabels][i];return L===regionalLabels[0]&&h&&h.pan80?AM80_PAN:L;}
function am80Prev(prev){
  if(!am80On())return;
  const o=it59Get('pao');
  if(o&&o.champion!=null){prev[2]=o.champion;prev[4]=o.finalist;}
}
// pavilhão maior da região (sede)
function am80Host(g,s=state){
  const ids=(s.groups?.[g]??[]).filter(am80NotB);
  return ids.sort((a,b)=>(clubArenas.get(b)?.capacity??0)-(clubArenas.get(a)?.capacity??0)||am80Str(a,b))[0]??null;
}
function am80Where(id){
  if(id==null)return '';
  const a=clubArenas.get(id)?.name,c=travelLocations.get(id)?.city;
  return (c?c:'')+(a?(c?' · ':'')+a:'');
}
// ordem de um campeonato: classificação dada (época anterior) e depois a força
function am80Order(g,s,rows){
  const G=s.groups?.[g]??[],base=[...G].sort(am80Str);
  return [...new Set([...(rows??[]).filter(id=>G.includes(id)),...base])].filter(am80NotB);
}
function am80Now(g){let r=[];try{r=table(g).map(x=>x.id);}catch(e){console.error(e);}return am80Order(g,state,r);}
function am80Holder(s){
  const H=s.am80h??{},ys=Object.keys(H).map(Number).filter(y=>y<s.year&&H[y]?.pan?.[0]!=null).sort((a,b)=>b-a);
  return ys.length?H[ys[0]].pan[0]:am80By('A. Talleres')??null;
}
function am80Arg(s){
  const out=[];
  try{
    if(s===state){
      const k=it59Get('acnk'),l=it59Get('asfn');
      out.push(l?.champion,k?.champion,k?.finalist);
    }
    if(typeof ar69Am==='function')out.push(...ar69Am(s));
  }catch(e){console.error(e);}
  for(const g of [2,48,49,47])out.push(...am80Order(g,s,null));
  return [...new Set(out)].filter(am80NotB);
}
// --- Pan-Americano: 24 clubes, definidos no início da época ---
function am80PanIds(s,ranks){
  const y=s.year,hg=AM80_PH[y%4],hc=clubs[(s.groups?.[hg]??[])[0]]?.country;
  const L=[],add=id=>{if(am80NotB(id)&&!L.includes(id)&&L.length<24)L.push(id);};
  const take=(list,n)=>{let k=0;for(const id of list){if(k>=n||L.length>=24)break;if(am80NotB(id)&&!L.includes(id)){add(id);k++;}}};
  const prevTab=g=>am80Order(g,s,Array.isArray(ranks?.[g])?ranks[g]:null);
  add(am80Holder(s));
  take(prevTab(8),4+(hc===8?2:0));
  take(prevTab(19),2+(hc===11?2:0));
  const me=s.team,mc=am80Ctry(me);
  if(mc===9&&prevTab(17).slice(0,2).includes(me))add(me);
  if(mc===13&&prevTab(21)[0]===me)add(me);
  if(mc===12&&prevTab(20)[0]===me)add(me);
  const arg=am80Arg(s);
  if(hc===2)take(arg.filter(id=>(s.groups[hg]??[]).includes(id)),6);
  for(const id of arg)add(id);
  return L;
}
initializeClubCups=(prev=>function(s,ranks,...a){
  const r=prev.call(this,s,ranks,...a);
  try{
    if(s&&Array.isArray(s.clubCups)&&s.clubCups[2]){
      s.am80s=s.year;
      s.clubCups[2]={label:regionalLabels[0],v80:1,entrants:[],groups:[],schedule:[],games:[],champion:null};
      const A=s.am80={y:s.year};
      if(am80PanYear(s.year)){
        const hg=AM80_PH[s.year%4],ids=am80PanIds(s,ranks);
        if(ids.length>=24)A.pan={ids,hg,host:am80Host(hg,s)};
      }
    }
  }catch(e){console.error(e);}
  return r;
})(initializeClubCups);
advanceClubCup=(prev=>function(cup,...a){if(cup?.v80)return;return prev.call(this,cup,...a);})(advanceClubCup);
// --- grupos ---
function am80ML(k,t,ord,first){
  const o={y:state.year,k,teams:t,start:{},reg:{},rounds:fixtures(t,false),games:[],r:0,done:false,sh:0};
  o.seed=Object.fromEntries(ord.map((id,i)=>[id,i+1]));
  o.sh=it59Shift(o,first);return it59Put(k,o);
}
function am80PanDraw(){
  const P=am80S().pan;if(!P)return null;if(P.g)return P.g;
  const ids=[...P.ids].sort(am80Str),G=Array.from({length:6},()=>[]);
  for(let p=0;p*6<ids.length;p++)calendarDraw(state,'pan80-pote-'+p,ids.slice(p*6,p*6+6)).forEach((id,i)=>G[i].push(id));
  P.seed=ids;return P.g=G;
}
function am80Snake(ids){
  const ord=[...ids].sort(am80Str),A=[],B=[];
  ord.forEach((id,i)=>{const r=Math.floor(i/2);((r%2)?(i%2?A:B):(i%2?B:A)).push(id);});
  return {ord,A,B};
}
function am80SaIds(){
  const J=state.year+1,hg=AM80_SH[(((J-2028)/2)%3+3)%3],hc=clubs[(state.groups[hg]??[])[0]]?.country;
  const L=[],take=(list,n)=>{let k=0;for(const id of list){if(k>=n)break;if(am80NotB(id)&&!L.includes(id)){L.push(id);k++;}}};
  take(am80Arg(state),3+(hc===2?1:0));
  take(am80Now(17),2+(hc===9?1:0));
  take(am80Now(8),1+(hc===8?1:0));
  take(am80Now(19),1);
  return {ids:L,hg,host:am80Host(hg)};
}
function am80CbIds(){
  const J=state.year+1,L=[],take=(list,n)=>{let k=0;for(const id of list){if(k>=n)break;if(am80NotB(id)&&!L.includes(id)){L.push(id);k++;}}};
  take(am80Now(17),6);take(am80Now(19),1);
  take(J%2?am80Arg(state):am80Now(8),1);
  return {ids:L,host:am80By('Sertãozinho HC')??null,guest:J%2?2:8};
}
function am80Gate(iso,days){return (state.today??0)>=it59D(iso,{y:state.year,sh:0})-days*DAY52;}
function am80Pair(k,a,b,first,thirdOf){
  const none=()=>it59Put(k,{y:state.year,k,none:true,done:true});
  if(thirdOf){
    const K=it59Get(thirdOf);if(!K)return null;if(K.none)return none();
    const sf=K.st[thirdOf==='pao'?1:0];if(!sf||sf.some(s=>s.w==null))return null;
    const L=sf.map(s=>s.l).sort((x,y)=>(K.seed[x]??99)-(K.seed[y]??99));
    const o=it59Make(k,L,[it59Ser(0,0,L[0],L[1],1,2)]);o.sh=K.sh??0;return it59Put(k,o);
  }
  const A=it59Get(a),B=it59Get(b);
  if(!A||!B)return null;if(A.none||B.none)return none();if(!A.done||!B.done)return null;
  const x=it59MLTable(A).map(r=>r.id),y=it59MLTable(B).map(r=>r.id);if(x.length<2||y.length<2)return none();
  const o=it59Make(k,[x[0],y[0],x[1],y[1]],[it59Ser(0,0,x[0],y[1],1,4),it59Ser(0,1,y[0],x[1],2,3)]);
  o.lab={[x[0]]:'1.º A',[x[1]]:'2.º A',[y[0]]:'1.º B',[y[1]]:'2.º B'};
  o.sh=Math.max(A.sh??0,B.sh??0);return it59Put(k,o);
}
// Copa de Oro / Plata / Bronce: 1.os, 2.os, 3.os e 4.os ordenados entre si
function am80Split(){
  const P=am80S().pan;if(P.split)return P.split;
  const T=AM80_GK.map(k=>it59MLTable(it59Get(k)));
  const rank=rows=>rows.filter(Boolean).sort((x,y)=>y.p-x.p||(y.f-y.a)-(x.f-x.a)||y.f-x.f||am80Str(x.id,y.id)).map(r=>r.id);
  const [w,s2,t3,f4]=[0,1,2,3].map(i=>rank(T.map(t=>t[i])));
  return P.split={pao:[...w,...s2.slice(0,2)],pap:[...s2.slice(2),...t3.slice(0,4)],pab:[...t3.slice(4),...f4]};
}
function am80Create(k){
  const y=state.year,A=am80S(),none=()=>it59Put(k,{y,k,none:true,done:true});
  if(AM80_GK.includes(k)){
    if(!am80PanYear(y)||!A.pan)return none();
    if(!am80Gate(AM80_D.pan[0],12))return null;
    const G=am80PanDraw(),t=G?.[AM80_GK.indexOf(k)]??[];if(t.length<2)return none();
    return am80ML(k,t,A.pan.seed,AM80_D.pan[0]);
  }
  if(AM80_CK.includes(k)){
    if(!am80PanYear(y)||!A.pan)return none();
    const G=AM80_GK.map(it59Get);
    if(G.some(o=>!o))return null;if(G.some(o=>o.none))return none();if(G.some(o=>!o.done))return null;
    const ids=am80Split()[k];if(ids.length<8)return none();
    const o=it59Make(k,ids,[0,1,2,3].map(i=>it59Ser(0,i,ids[i],ids[7-i],i+1,8-i)));
    o.sh=Math.max(...G.map(g=>g.sh??0));return it59Put(k,o);
  }
  if(k==='pao3')return am80Pair(k,null,null,null,'pao');
  if(k==='sa1'||k==='sa2'){
    if(!am80SaYear(y))return none();
    if(!am80Gate(AM80_D.sa[0],7))return null;
    if(!A.sa){const S=am80SaIds();if(S.ids.length<8){A.sa={...S,ids:[]};return none();}A.sa={...S,...am80Snake(S.ids)};}
    if(!A.sa.ids.length)return none();
    return am80ML(k,k==='sa1'?A.sa.A:A.sa.B,A.sa.ord,AM80_D.sa[0]);
  }
  if(k==='sak')return am80Pair(k,'sa1','sa2');
  if(k==='sa3')return am80Pair(k,null,null,null,'sak');
  if(k==='cb1'||k==='cb2'){
    if(!am80Gate(AM80_D.cb[0],7))return null;
    if(!A.cb){const S=am80CbIds();if(S.ids.length<8){A.cb={...S,ids:[]};return none();}A.cb={...S,...am80Snake(S.ids)};}
    if(!A.cb.ids.length)return none();
    return am80ML(k,k==='cb1'?A.cb.A:A.cb.B,A.cb.ord,AM80_D.cb[0]);
  }
  if(k==='cbk')return am80Pair(k,'cb1','cb2');
  return null;
}
it59Create=(prev=>function(k){
  if(!AM80_K.has(k))return prev(k);
  if(!am80On())return null;
  try{return am80Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59MLFix=(prev=>function(k,o,r){
  const out=prev(k,o,r);
  if(AM80_K.has(k))for(const f of out)f.stage=IT59_LBL[k].split(' · ').pop()+' · J'+(r+1);
  return out;
})(it59MLFix);
function am80Done(){if(!am80On())return true;for(const k of AM80_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&am80Done();})(it59Done);
function am80Mine(o){return (o?.seeds??o?.teams??[]).includes(state.team);}
it59Near=(prev=>function(o){
  if(o&&AM80_K.has(o.k))return am80Mine(o)||[2,8,9,11].includes(am80Ctry(state.team));
  return prev(o);
})(it59Near);
// dias das provas: as outras provas destes clubes fogem deles
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  try{
    if(team!=null&&state&&am80On()){
      const A=state.am80;if(!A||A.y!==state.year)return s;
      const add=[];
      const put=(key,list,g)=>{if(A[key]?.ids?.includes(team))add.push(...list.map(d=>it59D(d,{y:state.year,sh:it59Get(g)?.sh??0})));};
      put('pan',AM80_D.pan,'pa1');put('sa',AM80_D.sa,'sa1');put('cb',AM80_D.cb,'cb1');
      if(add.length)return new Set([...s,...add]);
    }
  }catch(e){console.error(e);}
  return s;
})(ld53TeamDays);
// jogos em dias seguidos: os jogadores recuperam parte da energia entre jogos (como nos torneios dos EUA)
prepareMatchEnergy=(prev=>function(f,...a){
  const r=prev.call(this,f,...a);
  try{
    if(f&&am80On()&&AM80_K.has(IT59_K[f.label]))
      for(const team of [f.home,f.away])for(const p of squad(team))if(p.fitness<90)p.fitness=Math.min(90,p.fitness+AM80_REC);
  }catch(e){console.error(e);}
  return r;
})(prepareMatchEnergy);
// pavilhão: sede de cada prova
function am80HostOf(game){
  const k=IT59_K[game?.label];if(!k||!AM80_K.has(k)||!game.neutral)return null;
  const A=state?.am80;if(!A||A.y!==state.year)return null;
  return k[0]==='p'?A.pan?.host??null:k[0]==='s'?A.sa?.host??null:A.cb?.host??null;
}
gameVenue=(prev=>function(game){
  try{
    const h=am80HostOf(game);
    if(h!=null&&travelLocations.has(h)){const a=clubArenas.get(h);return {...travelLocations.get(h),name:a?.name??null,capacity:a?.capacity??null};}
  }catch(e){console.error(e);}
  return prev(game);
})(gameVenue);
// castigos: cada prova conta como uma só
function am80Name(k){return k[0]==='p'?AM80_PAN:k[0]==='s'?AM80_SA:AM80_CB;}
function am80BanLabel(label){const k=IT59_K[label];return k&&AM80_K.has(k)?am80Name(k):label;}
banPlayer=(prev=>function(p,label){return prev(p,am80BanLabel(label));})(banPlayer);
bannedFor=(prev=>function(p,label){return prev(p,am80BanLabel(label));})(bannedFor);
kickoffBans=(prev=>function(home,away,label,day){return prev(home,away,am80BanLabel(label),day);})(kickoffBans);
// --- notícias ---
function am80News(subj,text,mine,team){
  try{if(mine||[2,8,9,11].includes(am80Ctry(state.team)))pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function am80Groups(G){return G.map((t,i)=>'Grupo '+'ABCDEF'[i]+': '+t.map(id=>club(id)).join(', ')).join('. ');}
function am80CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,A=am80S();
  if(k==='pa1'&&A.pan?.g){
    const mine=A.pan.ids.includes(me),dd=i=>am80Dd(AM80_D.pan[i],o);
    am80News(AM80_PAN+': grupos sorteados','O Pan-Americano joga-se em '+(am80Where(A.pan.host)||'sede única')+', de '+dd(0)+' a '+dd(5)+'. '+am80Groups(A.pan.g)+
      '. Os 6 vencedores dos grupos e os 2 melhores segundos jogam a Copa de Oro; os outros a Copa de Plata e a Copa de Bronce. Campeão e finalista vão ao Mundial de Clubes.',mine,A.pan.ids[0]);
  }
  if(AM80_CK.includes(k)&&o.seeds.includes(me)){
    const s=o.st[0].find(x=>x.a===me||x.b===me),opp=s?(s.a===me?s.b:s.a):null;
    am80News(club(me)+' na '+AM80_COPA[k]+' do Pan-Americano','Acabou a fase de grupos. '+(opp!=null?'Nos quartos de final, a '+am80Dd(AM80_D.pan[3],o)+', o adversário é '+jrO(opp)+'.':''),true);
  }
  if(k==='sa1'&&A.sa?.A){
    const mine=A.sa.ids.includes(me),dd=i=>am80Dd(AM80_D.sa[i],o);
    am80News(AM80_SA+': grupos definidos','O Sul-Americano joga-se em '+(am80Where(A.sa.host)||'sede única')+', de '+dd(0)+' a '+dd(4)+'. '+am80Groups([A.sa.A,A.sa.B])+
      '. Os 2 primeiros de cada grupo jogam as meias-finais; a final e o jogo do 3.º lugar são no último dia.',mine,A.sa.ids[0]);
  }
  if(k==='cb1'&&A.cb?.A){
    const mine=A.cb.ids.includes(me),dd=i=>am80Dd(AM80_D.cb[i],o);
    am80News(AM80_CB+': grupos definidos','A Copa do Brasil Internacional, organizada pela Mogiana, joga-se em '+(am80Where(A.cb.host)||'Sertãozinho')+', de '+dd(0)+' a '+dd(4)+'. '+am80Groups([A.cb.A,A.cb.B])+
      '. Os 2 primeiros de cada grupo jogam as meias-finais.',mine,A.cb.ids[0]);
  }
}
function am80SerNews(k,o,s){
  const me=state.team;if((s.a!==me&&s.b!==me)||s.w==null)return;
  const opp=s.a===me?s.b:s.a,won=s.w===me,N=am80Name(k),C=AM80_COPA[k],what=C?C+' do Pan-Americano':N,fin=s.st===IT59_S[k].length-1;
  if(k==='pao3'||k==='sa3')return am80News(won?club(me)+' em 3.º lugar no '+N:club(me)+' em 4.º lugar no '+N,(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' no jogo do 3.º lugar.',true);
  if(!fin){
    const nx=IT59_S[k][s.st+1]?.name?.toLowerCase()??'';
    return am80News(won?club(me)+' segue para as '+nx+' ('+what+')':club(me)+' eliminado ('+what+')',won?'Venceu '+jrO(opp)+'.':'Perdeu frente '+jrAo(opp)+'.',true);
  }
  if(k==='pap'||k==='pab')return am80News(won?club(me)+' ganha a '+what:club(me)+' perde a final da '+what,(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' na final.',true);
  const t=k==='pao'?' é campeão pan-americano!':k==='sak'?' é campeão sul-americano!':' ganha a Copa do Brasil Internacional!';
  am80News(won?club(me)+t:club(me)+' perde a final '+(k==='cbk'?'da ':'do ')+N,(won?'Venceu '+jrO(opp):'Perdeu frente '+jrAo(opp))+' na final.'+(k==='pao'?' '+(won?'Está':'Mesmo assim, está')+' apurado para o Mundial de Clubes.':''),true);
}
function am80EndNews(k,o){
  if(!['pao','sak','cbk'].includes(k)||!o||o.none||o.champion==null||o.champion===state.team||o.finalist===state.team)return;
  const t=k==='pao'?' é campeão pan-americano':k==='sak'?' é campeão sul-americano':' ganha a Copa do Brasil Internacional';
  am80News(club(o.champion)+t,jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.'+(k==='pao'?' Os dois finalistas vão ao Mundial de Clubes.':''),false,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(AM80_K.has(k))return am80SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(AM80_K.has(k))return am80CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(AM80_K.has(k))return am80EndNews(k,o);return prev(k,o);})(it59EndNews);
// aviso no início da época: o teu clube vai ao Pan-Americano
it59CatchUp=(prev=>function(day){
  try{
    if(am80On()){
      const P=state.am80?.pan;
      if(P&&state.am80.y===state.year&&!P.told&&P.ids.includes(state.team)){
        P.told=1;
        am80News(club(state.team)+' no '+AM80_PAN,'O clube está entre os 24 apurados para o Pan-Americano de Clubes, de '+am80Dd(AM80_D.pan[0])+' a '+am80Dd(AM80_D.pan[5])+
          ' em '+(am80Where(P.host)||'sede única')+'. Os grupos são sorteados 12 dias antes. Campeão e finalista vão ao Mundial de Clubes.',true);
      }
    }
  }catch(e){console.error(e);}
  return prev(day);
})(it59CatchUp);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(!k||!AM80_K.has(k))return prev(game);
  if(!['pao','sak','cbk'].includes(k))return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:am80Name(k),kind:'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!am80On())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['pao','sak','cbk']){
      const o=it59Get(k),L=am80Name(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===L))out.push({year:y,kind:'cup',label:L,podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(am80On()){
      const H=state.am80h??={},r=k=>{const o=it59Get(k);return o&&o.champion!=null?[o.champion,o.finalist]:null;};
      H[state.year]={pan:r('pao'),sa:r('sak'),cb:r('cbk')};
      for(const y of Object.keys(H))if(Number(y)<state.year-8)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// --- menu América ---
let AM80V=0;
const AM80_TXT=[
  'Prova oficial da World Skate America, numa só cidade durante uma semana. 24 clubes: o detentor, 4 do Chile (Liga de Honor), 2 da Colômbia (Ranking Nacional) e os outros da Argentina (Superliga, Campeonato Argentino e campeonatos regionais); o país da sede recebe mais 2. Brasil, EUA e México têm vagas mas não costumam ir. 6 grupos de 4 a uma volta; os vencedores dos grupos e os 2 melhores segundos jogam a Copa de Oro, os outros a Copa de Plata e a Copa de Bronce (quartos, meias-finais e final; empate → prolongamento e penáltis). O vencedor da Copa de Oro é campeão pan-americano; campeão e finalista vão ao Mundial de Clubes.',
  'Prova da Confederação Sul-Americana, nos anos pares, numa só cidade em meados de julho. 8 clubes: 3 da Argentina (Superliga e Campeonato Argentino), 2 do Brasil (campeão e vice do Brasileiro), 1 do Chile, 1 da Colômbia e mais 1 do país da sede. 2 grupos de 4, meias-finais, 3.º lugar e final. Não dá vaga no Mundial de Clubes.',
  'Torneio por convite da Mogiana, em Sertãozinho, no fim de julho. 8 clubes: os 6 primeiros do Campeonato Brasileiro, o 1.º da Colômbia e o campeão argentino (anos ímpares) ou chileno (anos pares). 2 grupos de 4, meias-finais e final.'];
function am80Sel(i){
  return '<section class="fx-round-bar"><span class="fx-kicker">América-CPRS</span><div class="fx-switch" data-nolink>'+
    [AM80_PAN,AM80_SA,AM80_CB].map((n,id)=>'<button data-am80="'+id+'"'+(id===i?' class="on" aria-pressed="true"':'')+'>'+esc(n)+'</button>').join('')+'</div></section>';
}
window.addEventListener('click',e=>{
  const b=e.target.closest?.('[data-am80]');if(!b)return;
  e.preventDefault();e.stopPropagation();
  AM80V=Math.max(0,Math.min(2,Number(b.dataset.am80)||0));render();
},true);
function am80Season(){return 'América · Época '+state.year+'/'+String(state.year+1).slice(-2);}
function am80Champ(o){return o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Vencedor · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';}
function am80Note(t){return '<section class="fx-month"><p class="fx-empty">'+esc(t)+'</p></section>';}
function am80List(title,ids,info){
  return '<section class="fx-month"><header><span>'+esc(title)+'</span><small>'+esc(info)+'</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Clube</th><th>País</th></tr></thead><tbody>'+
    ids.map((id,i)=>'<tr'+(id===state.team?' class="mine"':'')+'><td><span class="pos">'+(i+1)+'</span></td><td><span class="fx-club">'+crestBadge(id,22)+esc(club(id))+'</span></td><td>'+esc(countries[am80Ctry(id)]??'')+'</td></tr>').join('')+
    '</tbody></table></div></section>';
}
function am80PanPage(){
  const y=state.year,T='<p class="fx-empty">'+esc(AM80_TXT[0])+'</p>';
  if(!am80On()){
    const c=state.clubCups?.[2];
    return compHero(AM80_PAN,am80Season())+(c&&!c.v80?renderClubCup(c,clubCupRules[2]):am80Note('O formato novo das taças americanas entra no jogo na próxima época.'));
  }
  const P=am80S().pan;
  if(!P)return compHero(AM80_PAN,am80Season())+T+am80Note(am80PanYear(y)?'Não há clubes suficientes para o Pan-Americano desta época.':
    'Em 2026 não houve Pan-Americano de clubes. A primeira edição no jogo é em novembro de 2027.');
  const o0=it59Get('pa1')??{y,sh:0},dd=i=>am80Dd(AM80_D.pan[i],o0);
  const where=am80Where(P.host);
  const head=am80Note('Sede: '+(where||'—')+(P.host!=null?' (pavilhão '+jrDo(P.host)+')':'')+' · grupos '+dd(0)+' a '+dd(2)+' · quartos '+dd(3)+' · meias-finais '+dd(4)+' · finais '+dd(5)+'.');
  const body=P.g?AM80_GK.map((k,i)=>it59MLSection(k,'Grupo '+'ABCDEF'[i],'Uma volta, '+dd(0)+' a '+dd(2)+'. O 1.º vai à Copa de Oro.','Os grupos são sorteados 12 dias antes.')).join('')+
      it59BracketSection('pao','Copa de Oro','6 vencedores dos grupos + 2 melhores segundos · quartos '+dd(3)+', meias '+dd(4)+', final '+dd(5),'Fica definida no fim dos grupos.')+
      it59BracketSection('pao3','Copa de Oro · 3.º lugar',dd(5)+' · vencidos das meias-finais','Fica definido depois das meias-finais.')+
      it59BracketSection('pap','Copa de Plata','4 segundos + 4 melhores terceiros','Fica definida no fim dos grupos.')+
      it59BracketSection('pab','Copa de Bronce','2 terceiros + os 6 quartos','Fica definida no fim dos grupos.'):
    am80List('Clubes apurados',P.ids,'Grupos sorteados 12 dias antes, por potes pela força dos clubes');
  return compHero(AM80_PAN,am80Season(),'',am80Champ(it59Get('pao')))+T+head+body;
}
function am80SmallPage(i){
  const y=state.year,L=i===1?AM80_SA:AM80_CB,T='<p class="fx-empty">'+esc(AM80_TXT[i])+'</p>';
  if(!am80On())return compHero(L,am80Season())+T+am80Note('Esta prova entra no jogo na próxima época.');
  if(i===1&&!am80SaYear(y)){
    let n=y+1;while(!am80SaYear(n-1))n++;
    return compHero(L,am80Season())+T+am80Note('Joga-se nos anos pares, em julho. A próxima edição é em julho de '+n+'.');
  }
  const key=i===1?'sa':'cb',D=AM80_D[key],A=am80S()[key],g1=i===1?'sa1':'cb1',g2=i===1?'sa2':'cb2',ko=i===1?'sak':'cbk';
  const o0=it59Get(g1)??{y,sh:0},dd=j=>am80Dd(D[j],o0);
  const where=A?.host!=null?am80Where(A.host):(i===2?'Sertãozinho':'');
  const head=am80Note((where?'Sede: '+where+' · ':'')+'grupos '+dd(0)+' a '+dd(2)+' · meias-finais '+dd(3)+' · final '+dd(4)+'. Os clubes ficam definidos uma semana antes.');
  const body=it59MLSection(g1,'Grupo A','Uma volta, '+dd(0)+' a '+dd(2)+'. Os 2 primeiros vão às meias-finais.','Fica definido uma semana antes.')+
    it59MLSection(g2,'Grupo B','Uma volta, '+dd(0)+' a '+dd(2)+'. Os 2 primeiros vão às meias-finais.','Fica definido uma semana antes.')+
    it59BracketSection(ko,'Meias-finais e final','Meias-finais '+dd(3)+' (1.º A–2.º B e 1.º B–2.º A); final '+dd(4)+'.','Fica definido no fim dos grupos.')+
    (i===1?it59BracketSection('sa3','3.º lugar',dd(4)+' · vencidos das meias-finais','Fica definido depois das meias-finais.'):'');
  return compHero(L,am80Season(),'',am80Champ(it59Get(ko)))+T+head+body;
}
function am80HistTable(key){
  const rows=AM80_D.hist[key]??[];if(!rows.length)return '';
  const cell=n=>{if(!n)return '<td>—</td>';const id=am80By(AM80_D.nomes[n]??n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  const src=key==='pan'?'World Skate America (resoluções 012/2024 e 017/2025) e resultados do Governo de San Juan':key==='sa'?'Wikipédia · Campeonato Sul-Americano de Clubes (edições até 2019) e imprensa argentina (2022); 2026 sem resultado publicado':'Imprensa brasileira; 2026 sem resultado publicado';
  return '<section class="fx-month"><header><span>Vencedores antes do jogo</span><small>'+esc(src)+'</small></header><div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Ano</th><th>🏆 Vencedor</th><th>Finalista</th><th>Sede</th></tr></thead><tbody>'+
    rows.map(r=>'<tr><td>'+r[0]+'</td>'+cell(r[1])+cell(r[2])+'<td>'+esc(r[3]||'—')+'</td></tr>').join('')+'</tbody></table></div></section>';
}
america=function(){
  const i=Math.max(0,Math.min(2,AM80V)),L=[AM80_PAN,AM80_SA,AM80_CB][i];
  if(compView==='hist'){
    let out=compSwitch()+am80Sel(i)+compHistoryView(L,'cup');
    if(i===0&&(state.compHistory??[]).some(h=>h.label===regionalLabels[0]))out+=compHistoryView(regionalLabels[0],'cup');
    return out+am80HistTable(['pan','sa','cb'][i]);
  }
  let body;
  try{body=i===0?am80PanPage():am80SmallPage(i);}catch(e){console.error(e);body=am80Note('Não foi possível mostrar esta prova.');}
  return compSwitch()+am80Sel(i)+body;
};
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.80 aplicado: taças americanas de clubes (Pan-Americano, Sul-Americano, Copa do Brasil Internacional)")
