"""V5.79 · Taças europeias de clubes como na World Skate Europe (prévia aprovada versoes/previa_europa.html,
«Sim, só vais fazer a europa agora? certo?»). Dados verificados em europe.worldskate.org (regulamentos 2026/27,
«Men's Rankings and Quotas 2026/27», tabela de pontos, calendário das taças, notícias até 06/12/2026).
1. Vagas por país (`w79Quotas`): pontos de cada país nas taças das últimas 4 épocas (`W79_HC` = pontos reais 2021/22 a
   2025/26; depois os pontos ganhos no jogo, `state.wse79.pts[ano]` = pontos de cada clube). Método de Hondt: 12 na Liga
   dos Campeões; 16 na WSE Cup (cada país que ainda não tem vaga e tem 50+ pontos recebe uma; máximo 9 por país nas
   duas); 16 no Trophy (cada país com pontos recebe uma; máximo 10 no total e 5 no Trophy). 2026/27 = vagas oficiais.
   Suíça e Áustria contam juntas. Cada país preenche pela classificação do campeonato (`rankedLeague`), depois a 2.ª
   divisão; equipas B não entram; vagas por usar passam aos países com mais pontos.
2. Liga dos Campeões (`clubCups[0]` com `v79`): 12 clubes numa só tabela, 6 jogos (36 jogos reais em 2026/27; depois
   3 potes de 4 pelo ranking dos clubes, cada clube joga com 2 de cada pote, um em casa e outro fora: `w79ClSchedule`).
   Play-in a duas mãos 5.º–12.º, 6.º–11.º, 7.º–10.º, 8.º–9.º (2.ª mão em casa do mais bem classificado), Final Eight
   num só pavilhão (`cup.host`, escolhido no fim da fase de liga entre os pavilhões grandes dos clubes da prova, sem
   repetir o país da anterior): quartos 26–27/05, meias 29/05, final 30/05. Datas pelo LD53 (getters `slots`/`d`/`adv`).
3. WSE Cup (`clubCups[1]` com `v79`): oitavos reais em 2026/27; depois 2 potes pelo ranking (o do pote 2 recebe a
   1.ª mão). Quartos sorteados; Final Four 08–09/05 em casa de um dos 4, meias sorteadas.
4. WSE Trophy (motor IT59, chave `wtr`): 11 inscritos reais em 2026/27 (pré-eliminatória e quartos com os jogos reais),
   depois 16 vagas (com menos, os de melhor ranking ficam isentos da 1.ª eliminatória). Final Four 03–04/04.
5. Continental Cup (motor IT59, `wcc`): campeão e finalista da Liga dos Campeões e da WSE Cup da época anterior, Final
   Four em novembro em casa de um dos 4 (2026: Porto, Barcelona, Lleida e Calafell em Calafell, 14–15/11).
6. Menu Europa com as 4 provas e «Ranking WSE» (pontos por país e por clube, vagas da época seguinte); histórico de cada
   prova com os vencedores reais antes do jogo. Gravações antigas acabam a época como estão e passam ao formato novo
   na época seguinte (`state.wse79s` = ano em que começou o formato novo)."""
import pathlib, sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")

def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)

# --- validação: Liga dos Campeões e WSE Cup no formato novo ---
once("c.entrants.length===(i===3?8:16)", "(c.v79?c.entrants.length>=2:c.entrants.length===(i===3?8:16))", "val-entrants")
once("c.groups.length===clubCupRules[i].groups", "(c.v79||c.groups.length===clubCupRules[i].groups)", "val-groups")
once("Array.isArray(g)&&g.length===4&&g.every(id=>c.entrants.includes(id))",
     "Array.isArray(g)&&(c.v79||g.length===4)&&g.every(id=>c.entrants.includes(id))", "val-group4")
# --- menu e botões da Europa: 4 provas + ranking ---
once("cups.map((n,i)=>'<button data-nav-euro=\"'+i+'\">'+esc(n)+'</button>').join('')",
     "W79_MENU.map((n,i)=>'<button data-nav-euro=\"'+i+'\">'+esc(n)+'</button>').join('')", "menu-europa")
once("case 'euro-cup':if([0,1].includes(id))", "case 'euro-cup':if([0,1,2,3,4].includes(id))", "euro-cup")
once("cups.forEach((c,i)=>map.set(c,{euro:i}));", "[...cups,'WSE Trophy','Continental Cup'].forEach((c,i)=>map.set(c,{euro:i}));", "comp-links")

JS = r"""
// ===== V5.79 · Taças europeias de clubes como na World Skate Europe =====
const W79_TR='WSE Trophy',W79_CC='Continental Cup';
const W79_MENU=['WSE Champions League','WSE Cup',W79_TR,W79_CC,'Ranking WSE'];
const W79_C=[0,1,3,4,5,6,7];
const W79_CN={0:'Portugal',1:'Espanha',3:'França',4:'Itália',5:'Suíça/Áustria',6:'Alemanha',7:'Inglaterra'};
const W79_DIV2={0:[9,10],1:[23,24],3:[35],4:[27,28],5:[51],6:[41],7:[44,45,46]};
const W79S=new Set(['wtr','wcc']);
// pontos reais de cada país (época que começa no ano indicado; tabela oficial 2021/22–2024/25 e resultados de 2025/26)
const W79_HC={2021:{0:195,1:90,4:275,3:115,5:55,6:0,7:0},2022:{0:485,1:370,4:260,3:95,5:15,6:25,7:5},
  2023:{0:540,1:320,4:260,3:85,5:25,6:20,7:5},2024:{0:470,1:375,4:105,3:130,5:45,6:35,7:0},
  2025:{0:443,1:334,4:143,3:101,5:28,6:5,7:0}};
// vagas oficiais 2026/27: Liga dos Campeões, WSE Cup, Trophy
const W79_Q26=[{0:5,1:4,4:2,3:1},{1:5,0:4,4:3,3:2,5:1,6:1},{3:5,4:4,5:3,0:1,1:1,6:1,7:1}];
// pontos dos clubes: total oficial 2021/22–2024/25 (repartido pelas 4 épocas) e 2025/26
const W79_D=[['Hockey Trissino',290],['FC Porto',275],['AD Valongo',270],['OC Barcelos',235],['UD Oliveirense',235],['Sporting',200],['Benfica',195],
  ['FC Barcelona',175],['SC Tomar',155],['HC Liceo',150],['Reus Deportiu',150],['Hockey Sarzana',150],['Amatori Lodi',150],['CP Calafell',145],
  ['CE Noia',135],['SCRA Saint-Omer',130],['CE Lleida',110],['Igualada HC',105],['CP Voltregà',100],['Follonica',100],['Forte dei Marmi',100],
  ['US Coutras',95],['RHC Diessbach',80],['La Vendéenne',75],['Dinan Quévert HC',60],['HC Braga',60],['Valdagno',55],['PAS Alcoi',50],
  ['Herringen',30],['CS Noisy Le Grand',30],['Caldes',25],["Riba d'Ave",20],['Walsum',20],['Grosseto',20],['RSC Cronenberg',15],['RSC Uttigen',15],
  ['Biasca',15],['Murches',15],['HRC Monza',15],['Lyon',15],['Genève',15],['Hockey Bassano',15],['Juventude Pacense',10],['Sant Just',10],
  ['CP Roubaix',10],['Thunerstern',10],['Lynn',10],['Remscheid',10],['Dusseldorf-Nord',5],['RHC Wimmis',5],['Vercelli',5],['Ploufragan',5],
  ['AD Sanjoanense',5],['Poiré Roller',5]];
const W79_P25=[['FC Porto',110],['OC Barcelos',90],['FC Barcelona',85],['Benfica',75],['HC Liceo',60],['Reus Deportiu',60],['Sporting',60],
  ['Hockey Trissino',60],['Igualada HC',50],['UD Oliveirense',50],['SCRA Saint-Omer',40],['Hockey Bassano',40],['CE Lleida',40],['AD Valongo',30],
  ['CS Noisy Le Grand',25],['CP Calafell',15],['Hockey Sarzana',15],['Giovinazzo',15],['Juventude Pacense',10],['HRC Monza',10],['RHC Wimmis',10],
  ['Mérignac',10],['Sant Just',10],['Pully',10],['HC Braga',5],['Caldes',5],['AD Sanjoanense',5],["Riba d'Ave",5],['Poiré Roller',5],['CP Roubaix',5],
  ['Roche',5],['Walsum',5],['Biasca',5],['Ploufragan',5],['SC Tomar',3],['Amatori Lodi',3],['CE Noia',3],['PAS Alcoi',3],['Dinan Quévert HC',3],
  ['US Coutras',3],['CP Voltregà',3],['RHC Diessbach',3]];
// 2026/27 real
const W79_CL26=[
  [['CP Calafell','HC Liceo'],['FC Porto','Benfica'],['Sporting','OC Barcelos'],['Igualada HC','Hockey Trissino'],['SCRA Saint-Omer','FC Barcelona'],['Hockey Bassano','HC Braga']],
  [['HC Braga','Sporting'],['Hockey Trissino','FC Porto'],['HC Liceo','Benfica'],['FC Barcelona','CP Calafell'],['Hockey Bassano','OC Barcelos'],['SCRA Saint-Omer','Igualada HC']],
  [['FC Porto','Sporting'],['HC Braga','HC Liceo'],['Benfica','FC Barcelona'],['CP Calafell','Hockey Trissino'],['OC Barcelos','SCRA Saint-Omer'],['Igualada HC','Hockey Bassano']],
  [['Sporting','Igualada HC'],['HC Liceo','FC Porto'],['FC Barcelona','HC Braga'],['CP Calafell','SCRA Saint-Omer'],['Benfica','Hockey Bassano'],['OC Barcelos','Hockey Trissino']],
  [['Sporting','HC Liceo'],['SCRA Saint-Omer','FC Porto'],['Hockey Trissino','HC Braga'],['Igualada HC','Benfica'],['FC Barcelona','OC Barcelos'],['Hockey Bassano','CP Calafell']],
  [['HC Braga','SCRA Saint-Omer'],['FC Porto','Hockey Bassano'],['HC Liceo','Igualada HC'],['Benfica','Sporting'],['Hockey Trissino','FC Barcelona'],['OC Barcelos','CP Calafell']]];
const W79_CUP26=[['Juventude Pacense','UD Oliveirense'],[['RC Biasca','Biasca'],'Hockey Sarzana'],['HRC Monza','CP Voltregà'],['La Vendéenne','CE Noia'],
  ['PAS Alcoi','AD Valongo'],['RSC Cronenberg','CE Lleida'],['Dinan Quévert HC','Amatori Lodi'],['AD Sanjoanense','Reus Deportiu']];
const W79_TR26={pre:[['RHC Wimmis',['Dusseldorf-Nord','TuS Düsseldorf-Nord']],['Poiré Roller','CP Roubaix'],['RHC Wolfurt',['King´s Lynn RHC',"King's Lynn RHC"]]],
  qf:[['RSC Uttigen','W:2'],['CS Noisy Le Grand','W:1'],['RHC Diessbach','W:0'],['US Coutras','SC Tomar']]};
const W79_CLS=[5,8,11,14,17,20,21,22,24,25,27,30];
const W79_CLD=['2026-11-26','2026-12-10','2027-01-07','2027-01-21','2027-02-11','2027-02-25','2027-04-08','2027-04-22','2027-05-26','2027-05-27','2027-05-29','2027-05-30'];
// --- nomes → clubes ---
function w79Norm(t){return String(t).normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[´'’`]/g,'').toLowerCase().trim();}
const W79N=new Map();
function w79By(n){
  if(typeof n==='number')return clubs[n]?n:null;
  if(Array.isArray(n)){for(const x of n){const id=w79By(x);if(id!=null)return id;}return null;}
  if(W79N.has(n))return W79N.get(n);
  let c=clubs.find(c=>c.name===n)??clubs.find(c=>w79Norm(c.name)===w79Norm(n));
  if(!c){
    const k=w79Norm(n),re=new RegExp('(^|[^a-z0-9])'+k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'([^a-z0-9]|$)');
    const L=clubs.filter(c=>W79_C.includes(c.country)&&!parentOf.has(c.id)&&re.test(w79Norm(c.name))).sort((a,b)=>a.name.length-b.name.length);
    c=L[0];
  }
  const id=c?.id??null;W79N.set(n,id);return id;
}
function w79S(s=state){return s.wse79??={pts:{},hist:{},tr:{},cc:{},q:{}};}
function w79On(){return state?.wse79s!=null&&state.wse79s===state.year;}
function w79Ctry(id,s=state){
  const c=clubs[id]?.country;if(W79_C.includes(c))return c;
  const G=s?.groups;if(G&&((G[5]??[]).includes(id)||(G[51]??[]).includes(id)))return 5;
  return c;
}
function w79Base(id){try{return clubBase(clubs[id]);}catch{return 0;}}
function w79Loser(g){return g.winner===g.home?g.away:g.home;}
function w79Dd(t){return calendarFormat.format(t).slice(0,5);}
// --- pontos ---
function w79ClubPts(y,s=state){
  const m=new Map(),add=(id,v)=>{if(id!=null)m.set(id,(m.get(id)??0)+v);};
  if(y>=2021&&y<=2024)for(const [n,v] of W79_D)add(w79By(n),v/4);
  else if(y===2025)for(const [n,v] of W79_P25)add(w79By(n),v);
  else if(s&&y===s.year&&s===state)for(const [id,v] of Object.entries(w79Compute()))add(Number(id),v);
  else for(const [id,v] of Object.entries(w79S(s).pts?.[y]??{}))add(Number(id),v);
  return m;
}
function w79CtryPts(y,s=state){
  if(W79_HC[y])return W79_HC[y];
  const out={};for(const [id,v] of w79ClubPts(y,s)){const c=w79Ctry(id,s);out[c]=(out[c]??0)+v;}
  return out;
}
function w79CtryTot(Y,s=state){const t={};for(const c of W79_C)t[c]=0;for(let y=Y-4;y<Y;y++){const p=w79CtryPts(y,s);for(const c of W79_C)t[c]+=p[c]??0;}return t;}
function w79ClubRank(Y,s=state){const t=new Map();for(let y=Y-4;y<Y;y++)for(const [id,v] of w79ClubPts(y,s))t.set(id,(t.get(id)??0)+v);return t;}
function w79Quotas(Y,s=state){
  if(Y===2026)return W79_Q26.map(q=>Object.fromEntries(W79_C.map(c=>[c,q[c]??0])));
  const P=w79CtryTot(Y,s),tot={},res=[];for(const c of W79_C)tot[c]=0;
  const order=[...W79_C].sort((a,b)=>P[b]-P[a]);
  for(const [n,T,C,mn] of [[12,99,99,0],[16,9,99,50],[16,10,5,-1]]){
    const got={};for(const c of W79_C)got[c]=0;
    const sum=()=>W79_C.reduce((a,c)=>a+got[c],0),give=c=>{got[c]++;tot[c]++;};
    if(mn>0)for(const c of order)if(P[c]>=mn&&!tot[c]&&sum()<n)give(c);
    if(mn<0)for(const c of order)if(P[c]>0&&!got[c]&&tot[c]<T&&sum()<n)give(c);
    while(sum()<n){
      let best=null,bv=-1;
      for(const c of W79_C){if(P[c]<=0||tot[c]>=T||got[c]>=C)continue;const v=P[c]/(tot[c]+1);if(v>bv){bv=v;best=c;}}
      if(best==null)break;give(best);
    }
    res.push(got);
  }
  return res;
}
// pontos ganhos na época em curso (tabela oficial)
function w79Compute(){
  const out={},add=(id,v)=>{if(id!=null&&clubs[id])out[id]=(out[id]??0)+v;};
  const [cl,cup]=state?.clubCups??[];
  if(cl){
    const fin=cl.games.find(g=>g.stage==='Final');
    if(cl.champion!=null){add(cl.champion,100);if(fin)add(w79Loser(fin),85);}
    for(const g of cl.games){
      if(g.stage==='Meias-finais'&&g.winner!=null)add(w79Loser(g),75);
      if(/^Quartos de final/.test(g.stage)&&g.winner!=null&&!/1\.ª mão/.test(g.stage))add(w79Loser(g),60);
      if(g.stage==='Play-in · 2.ª mão'&&g.winner!=null){const l=w79Loser(g),i=(cl.lg??[]).indexOf(l);add(l,i>=0&&i<8?50:40);}
    }
    if(!cl.v79&&cl.groups?.length&&cl.games.some(g=>!/^Grupo/.test(g.stage))){
      for(const grp of cl.groups){const r=competitionTable(grp,cl.games.filter(g=>/^Grupo/.test(g.stage))).map(x=>x.id);add(r[2],50);add(r[3],40);}
    }
  }
  if(cup){
    const fin=cup.games.find(g=>g.stage==='Final');
    if(cup.champion!=null){add(cup.champion,40);if(fin)add(w79Loser(fin),15);}
    for(const g of cup.games){
      if(g.winner==null)continue;
      if(g.stage==='Meias-finais')add(w79Loser(g),10);
      if(g.stage==='Quartos de final · 2.ª mão')add(w79Loser(g),5);
      if(g.stage==='Oitavos de final · 2.ª mão')add(w79Loser(g),3);
    }
  }
  for(const [k,P] of [['wtr',[5,10,15,25,30]],['wcc',[5,10,15]]]){
    const o=it59Get(k);if(!o||o.none)continue;
    const n=IT59_S[k].length;
    o.st.forEach((ser,st)=>{for(const s of ser??[])if(s.l!=null)add(s.l,P[P.length-1-(n-st)]);});
    if(o.champion!=null)add(o.champion,P[P.length-1]);
  }
  return out;
}
// --- entradas de cada época ---
function w79Cands(s,ranks,c,used){
  const out=[];
  for(const g of [c,...(W79_DIV2[c]??[])]){
    if(!Array.isArray(s.groups[g]))continue;
    let L=[];try{L=rankedLeague(s,g,ranks);}catch{L=[...s.groups[g]];}
    for(const id of L)if(clubs[id]&&!parentOf.has(id)&&!used.has(id)&&!out.includes(id)&&s.groups.some(G=>G.includes(id)))out.push(id);
  }
  return out;
}
function w79Entrants(s,ranks){
  if(s.year===2026&&!ranks){
    const cl=startingCups[0].map(w79By),cup=W79_CUP26.flat().map(w79By);
    const tr=[...W79_TR26.pre.flat(),...W79_TR26.qf.flat().filter(x=>!String(x).startsWith('W:'))].map(w79By);
    const all=[...cl,...cup,...tr];
    if(all.every(id=>id!=null)&&new Set(all).size===all.length)return {cl,cup,tr,real:true};
  }
  const Q=w79Quotas(s.year,s),used=new Set(),R=w79ClubRank(s.year,s),P=w79CtryTot(s.year,s);
  const order=[...W79_C].sort((a,b)=>P[b]-P[a]),out=[[],[],[]];
  for(let k=0;k<3;k++){
    let spare=0;
    for(const c of W79_C){
      const L=w79Cands(s,ranks,c,used),n=Q[k][c]??0;
      for(let i=0;i<n;i++){if(L[i]==null){spare++;continue;}out[k].push(L[i]);used.add(L[i]);}
    }
    for(const c of order)while(spare>0){const id=w79Cands(s,ranks,c,used)[0];if(id==null)break;out[k].push(id);used.add(id);spare--;}
    out[k].sort((a,b)=>(R.get(b)??0)-(R.get(a)??0)||w79Base(b)-w79Base(a)||a-b);
  }
  return {cl:out[0],cup:out[1],tr:out[2],real:false};
}
// --- Liga dos Campeões: fase de liga ---
function w79Rounds(games,R){
  const teams=[...new Set(games.flat())];
  for(let t=0;t<60;t++){
    const used=new Set(),rounds=[];let ok=true,steps=0;
    const idx=shuffled(games.map((g,i)=>i));
    for(let r=0;r<R&&ok;r++){
      const busy=new Set(),round=[];
      const go=()=>{
        if(++steps>40000)return false;
        const x=teams.find(id=>!busy.has(id));if(x===undefined)return true;
        for(const i of idx){
          if(used.has(i))continue;const [h,a]=games[i];if(h!==x&&a!==x)continue;const o=h===x?a:h;if(busy.has(o))continue;
          used.add(i);busy.add(h);busy.add(a);round.push(games[i]);
          if(go())return true;
          used.delete(i);busy.delete(h);busy.delete(a);round.pop();
        }
        return false;
      };
      if(go())rounds.push(round.slice());else ok=false;
    }
    if(ok&&rounds.length===R)return rounds;
  }
  return null;
}
function w79ClSchedule(s,ids){
  if(ids.length===12){
    const base=[0,1,2].map(i=>calendarDraw(s,'cl79-pote-'+i,ids.slice(i*4,i*4+4)));
    for(let t=0;t<40;t++){
      const P=t?base.map(p=>shuffled(p)):base,games=[];
      for(const p of P)for(let i=0;i<4;i++)games.push([p[i],p[(i+1)%4]]);
      for(const [x,y] of [[0,1],[0,2],[1,2]])for(let i=0;i<4;i++){games.push([P[x][i],P[y][i]]);games.push([P[y][i],P[x][(i+1)%4]]);}
      const r=w79Rounds(games,6);if(r)return {rounds:r,pots:base};
    }
  }
  return {rounds:fixtures(calendarDraw(s,'cl79',ids),false).slice(0,6),pots:null};
}
function w79ClCreate(s,ids,real){
  const rule=clubCupRules[0];
  let rounds=null,pots=null;
  if(real){
    const r=W79_CL26.map(md=>md.map(([h,a])=>[w79By(h),w79By(a)]));
    if(r.flat(2).every(id=>id!=null&&ids.includes(id)))rounds=r;
  }
  if(!rounds)({rounds,pots}=w79ClSchedule(s,ids));
  const schedule=rounds.flatMap((md,j)=>md.map(p=>cupFixture(p,rule,W79_CLS[j],'Fase de liga · Jornada '+(j+1))));
  return {label:rule.label,entrants:ids.slice(),groups:[ids.slice()],schedule,games:[],champion:null,v79:1,pots,host:null,lg:null};
}
function w79ClTable(cup){return competitionTable(cup.entrants,cup.games.filter(g=>/^Fase de liga/.test(g.stage)));}
function w79F8Host(cup){
  const W=w79S(),last=W.f8c;
  let L=cup.entrants.filter(id=>travelLocations.has(id)&&w79Ctry(id)!==last);
  if(!L.length)L=cup.entrants.filter(id=>travelLocations.has(id));
  L.sort((a,b)=>(clubArenas.get(b)?.capacity??0)-(clubArenas.get(a)?.capacity??0));
  const h=de62Host(L.slice(0,5));if(h!=null)W.f8c=w79Ctry(h);
  return h;
}
function w79ClAdv(cup,slot,fx,games){
  const rule=clubCupRules[0],me=state.team;
  if(slot===20){
    const r=w79ClTable(cup).map(x=>x.id);cup.lg=r;
    for(const [x,y] of [[4,11],[5,10],[6,9],[7,8]]){
      cup.schedule.push(cupFixture([r[y],r[x]],rule,21,'Play-in · 1.ª mão'),cupFixture([r[x],r[y]],rule,22,'Play-in · 2.ª mão',{firstLeg:22}));
    }
    cup.host=w79F8Host(cup);
    const pos=r.indexOf(me),hv=w79VenueText(cup.host);
    w79News('WSE Champions League: acabou a fase de liga',
      'Vão diretos à Final Eight: '+r.slice(0,4).map(id=>club(id)).join(', ')+'. Play-in a duas mãos (08/04 e 22/04): '+
      [[4,11],[5,10],[6,9],[7,8]].map(([x,y])=>club(r[x])+' – '+club(r[y])).join(', ')+'. A Final Eight joga-se de 26 a 30/05'+(hv?' no '+hv:'')+'.',
      pos>=0,pos>=0?me:r[0]);
    return;
  }
  if(slot===22){
    const r=cup.lg??w79ClTable(cup).map(x=>x.id);
    const pi=[4,5,6,7].map(x=>{const g=games.find(g=>g.home===r[x]||g.away===r[x]);return g?.winner??r[x];});
    const qf=[[r[0],pi[3]],[r[1],pi[2]],[r[2],pi[1]],[r[3],pi[0]]];
    qf.forEach((p,i)=>cup.schedule.push(cupFixture(p,rule,i<2?24:25,'Quartos de final',{knockout:true,neutral:true})));
    const mine=qf.find(p=>p.includes(me));
    if(mine)w79News('WSE Champions League: '+club(me)+' na Final Eight','Quartos de final frente '+jrAo(mine[0]===me?mine[1]:mine[0])+' a '+(qf.indexOf(mine)<2?'26/05':'27/05')+(w79VenueText(cup.host)?', no '+w79VenueText(cup.host):'')+'.',true,me);
    return;
  }
  if(slot===25){
    const W=cup.schedule.filter(g=>g.stage==='Quartos de final').map(f=>cup.games.find(g=>compareCupGame(g,f))?.winner);
    for(const p of [[W[0],W[3]],[W[1],W[2]]])cup.schedule.push(cupFixture(p,rule,27,'Meias-finais',{knockout:true,neutral:true}));
    return;
  }
  if(slot===27){
    const W=games.map(g=>g.winner);
    cup.schedule.push(cupFixture([W[0],W[1]],rule,30,'Final',{knockout:true,neutral:true}));
    return;
  }
  if(slot===30){
    const g=games.find(g=>g.stage==='Final')??games[0];cup.champion=g?.winner??null;
    if(cup.champion!=null&&cup.champion!==me)w79News(club(cup.champion)+' ganha a WSE Champions League',jrO(cup.champion,true)+' venceu a final '+jrAo(w79Loser(g))+'.',w79Loser(g)===me,cup.champion);
  }
}
// Sorteio com potes: clubes do mesmo país (ou do mesmo clube) não se defrontam na 1.ª ronda, quando há troca possível
function w79Avoid(t,b,s=state){
  const fam=id=>clubs[id]?.name.replace(/\s+(B|C)$/,'');
  const bad=(x,y)=>w79Ctry(x,s)===w79Ctry(y,s)||fam(x)===fam(y);
  for(let i=0;i<t.length;i++){
    if(!bad(t[i],b[i]))continue;
    for(let j=0;j<b.length;j++){if(j!==i&&!bad(t[i],b[j])&&!bad(t[j],b[i])){[b[i],b[j]]=[b[j],b[i]];break;}}
  }
  return b;
}
// --- WSE Cup ---
function w79CupCreate(s,ids,real){
  const rule=clubCupRules[1];let pairs=null;
  if(real){const r=W79_CUP26.map(([a,b])=>[w79By(a),w79By(b)]);if(r.flat().every(id=>id!=null&&ids.includes(id)))pairs=r;}
  if(!pairs){
    const n=ids.length-ids.length%2,h=n/2;
    const p1=calendarDraw(s,'wc79-p1',ids.slice(0,h)),p2=calendarDraw(s,'wc79-p2',ids.slice(h,n));
    w79Avoid(p1,p2,s);pairs=p1.map((a,i)=>[p2[i],a]);
  }
  const cup={label:rule.label,entrants:pairs.flat(),groups:[],schedule:[],games:[],champion:null,v79:1,host:null};
  addCupLegs(cup,rule,pairs,0);
  return cup;
}
function w79CupAdv(cup,slot,fx,games){
  const rule=clubCupRules[1],me=state.team;
  if(slot===9){
    const W=games.map(g=>g.winner),d=calendarDraw(state,'wc79-qf',W),pairs=[];
    for(let i=0;i+1<d.length;i+=2)pairs.push([d[i],d[i+1]]);
    addCupLegs(cup,rule,pairs,2);
    const mine=pairs.find(p=>p.includes(me));
    if(mine)w79News('WSE Cup: sorteio dos quartos de final',club(me)+' defronta '+jrO(mine[0]===me?mine[1]:mine[0])+': 1.ª mão a 27/02 '+(mine[0]===me?'em casa':'fora')+', 2.ª mão a 13/03.',true,me);
    return;
  }
  if(slot===16){
    const W=games.map(g=>g.winner);cup.host=de62Host(W);
    const d=calendarDraw(state,'wc79-sf',W);
    for(const p of [[d[0],d[1]],[d[2],d[3]]])cup.schedule.push(cupFixture(p,rule,23,'Meias-finais',{knockout:true,neutral:true}));
    w79News('WSE Cup: Final Four '+(cup.host!=null?'em casa '+jrDo(cup.host):'definida'),
      'Meias-finais a 08/05'+(w79VenueText(cup.host)?' no '+w79VenueText(cup.host):'')+': '+club(d[0])+' – '+club(d[1])+' e '+club(d[2])+' – '+club(d[3])+'. A final é no dia seguinte.',W.includes(me),W.includes(me)?me:W[0]);
    return;
  }
  if(slot===23){
    const W=games.map(g=>g.winner);
    cup.schedule.push(cupFixture([W[0],W[1]],rule,28,'Final',{knockout:true,neutral:true}));
    return;
  }
  if(slot===28){
    const g=games.find(g=>g.stage==='Final')??games[0];cup.champion=g?.winner??null;
    if(cup.champion!=null&&cup.champion!==me)w79News(club(cup.champion)+' ganha a WSE Cup',jrO(cup.champion,true)+' venceu a final '+jrAo(w79Loser(g))+'.',w79Loser(g)===me,cup.champion);
  }
}
// datas e avanço pelo LD53 (formato novo só nas épocas com v79)
{
  const c=LD53.find(x=>x.k==='cl'),S0=c.slots,D0=c.d;
  Object.defineProperty(c,'slots',{get(){return state?.clubCups?.[0]?.v79?W79_CLS:S0;},configurable:true});
  Object.defineProperty(c,'d',{get(){return state?.clubCups?.[0]?.v79?W79_CLD:D0;},configurable:true});
  Object.defineProperty(c,'adv',{get(){return state?.clubCups?.[0]?.v79?w79ClAdv:undefined;},configurable:true});
  const w=LD53.find(x=>x.k==='wc');
  Object.defineProperty(w,'adv',{get(){return state?.clubCups?.[1]?.v79?w79CupAdv:undefined;},configurable:true});
}
// --- Trophy e Continental Cup (motor das provas de Itália) ---
Object.assign(IT59_LBL,{wtr:W79_TR,wcc:W79_CC});
IT59_K[W79_TR]='wtr';IT59_K[W79_CC]='wcc';
IT59_ORDER.push('wcc','wtr');
IT59_S.wtr=[{t:'agg',et:true,H:[0,1],D:['2026-11-28','2027-01-09'],get name(){return state?.it59?.wtr?.n16?'Oitavos de final':'Pré-eliminatória';}},
  {name:'Quartos de final',t:'agg',et:true,H:[0,1],D:['2027-02-13','2027-03-06']},
  {name:'Meias-finais',t:'one',neutral:true,D:['2027-04-03']},{name:'Final',t:'one',neutral:true,D:['2027-04-04']}];
IT59_S.wcc=[{name:'Meias-finais',t:'one',neutral:true,D:['2026-11-14']},{name:'Final',t:'one',neutral:true,D:['2026-11-15']}];
function w79Ref(o,x){if(typeof x==='string'&&x.startsWith('W:'))return o.st[0][Number(x.slice(2))]?.w??null;return x;}
function w79TrCreate(){
  const W=w79S(),ids=(W.tr[state.year]??[]).filter(id=>clubs[id]);
  if(ids.length<4)return it59Put('wtr',{y:state.year,k:'wtr',none:true,done:true});
  let o=null;
  if(state.year===2026&&W.real26){
    const pre=W79_TR26.pre.map(([a,b])=>[w79By(a),w79By(b)]),qf=W79_TR26.qf.map(([a,b])=>[w79By(a),String(b).startsWith('W:')?b:w79By(b)]);
    if([...pre.flat(),...qf.flat()].every(x=>x!=null)){
      o=it59Make('wtr',ids,pre.map(([a,b],i)=>it59Ser(0,i,b,a)));o.qf26=qf;o.carry=[];
    }
  }
  if(!o){
    const n=Math.min(16,ids.length),E=ids.slice(0,n);
    if(n>=16){
      const t=calendarDraw(state,'wtr-p1',E.slice(0,8)),b=calendarDraw(state,'wtr-p2',E.slice(8,16));w79Avoid(t,b);
      o=it59Make('wtr',E,t.map((a,i)=>it59Ser(0,i,a,b[i])));o.n16=1;o.carry=[];
    }else if(n>8){
      const nb=16-n,byes=E.slice(0,nb),rest=E.slice(nb),h=rest.length/2;
      const t=calendarDraw(state,'wtr-p1',rest.slice(0,h)),b=calendarDraw(state,'wtr-p2',rest.slice(h));w79Avoid(t,b);
      o=it59Make('wtr',E,t.map((a,i)=>it59Ser(0,i,a,b[i])));o.carry=byes;
    }else if(n===8){
      const d=calendarDraw(state,'wtr-qf',E);o=it59Make('wtr',E,[]);o.st=[[],[0,1,2,3].map(i=>it59Ser(1,i,d[2*i+1],d[2*i]))];
    }else{
      const F=E.slice(0,4),d=calendarDraw(state,'wtr-sf',F);o=it59Make('wtr',F,[]);o.host=de62Host(F);
      o.st=[[],[],[it59Ser(2,0,d[0],d[1]),it59Ser(2,1,d[2],d[3])]];
    }
  }
  const first=o.st.findIndex(x=>x.length);
  o.sh=it59Shift(o,IT59_S.wtr[first].D[0]);
  return it59Put('wtr',o);
}
function w79CcCreate(){
  const W=w79S(),p=W.cc[state.year];
  if(!p||!Array.isArray(p.sf)||p.sf.flat().some(id=>id==null||!clubs[id]))return it59Put('wcc',{y:state.year,k:'wcc',none:true,done:true});
  const o=it59Make('wcc',p.sf.flat(),p.sf.map(([a,b],i)=>it59Ser(0,i,a,b)));o.host=p.host;
  o.sh=it59Shift(o,IT59_S.wcc[0].D[0]);
  return it59Put('wcc',o);
}
it59Create=(prev=>function(k){
  if(!W79S.has(k))return prev(k);
  if(!w79On())return null;
  try{return k==='wtr'?w79TrCreate():w79CcCreate();}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59Advance=(prev=>function(k,o){
  if(k!=='wtr'||o?.k!=='wtr')return prev(k,o);
  const st=o.st.length-1,W=o.st[st].map(s=>s.w);
  if(st>=2)return prev(k,o);
  if(st===0){
    let pairs;
    if(o.qf26)pairs=o.qf26.map(([a,b])=>[w79Ref(o,a),w79Ref(o,b)]);
    else{const d=calendarDraw(state,'wtr-qf',[...W,...(o.carry??[])]);pairs=[];for(let i=0;i+1<d.length;i+=2)pairs.push([d[i],d[i+1]]);}
    o.st.push(pairs.map(([a,b],i)=>it59Ser(1,i,b,a)));
    w79TrDrawNews(o);
    return;
  }
  o.host=de62Host(W);
  const d=calendarDraw(state,'wtr-sf',W);
  o.st.push([it59Ser(2,0,d[0],d[1]),it59Ser(2,1,d[2],d[3])]);
  const me=state.team,v=w79VenueText(o.host);
  w79News(W79_TR+': Final Four '+(o.host!=null?'em casa '+jrDo(o.host):'definida'),'Meias-finais a 03/04'+(v?' no '+v:'')+': '+club(d[0])+' – '+club(d[1])+' e '+club(d[2])+' – '+club(d[3])+'. A final é no dia seguinte.',W.includes(me),W.includes(me)?me:W[0]);
})(it59Advance);
it59Done=(prev=>function(){
  if(!prev())return false;
  if(!w79On())return true;
  for(const k of W79S){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}
  return true;
})(it59Done);
it59Near=(prev=>function(o){
  if(o&&W79S.has(o.k))return (o.seeds??[]).includes(state.team)||W79_C.includes(clubs[state.team]?.country);
  return prev(o);
})(it59Near);
// 2.ª mão do Trophy ao vivo: agregado, prolongamento e penáltis
function w79Leg2(live){
  if(IT59_K[live?.label]!=='wtr'||!it59Get('wtr'))return null;
  const sp=IT59_S.wtr[Math.floor(live.round/10)-1];
  if(!sp||sp.t!=='agg'||live.round%10!==2)return null;
  return it59Get('wtr').games.find(g=>g.round===live.round-1&&g.home===live.away&&g.away===live.home)??null;
}
tieRules=(prev=>function(live){const f=w79Leg2(live);if(!f)return prev(live);return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};})(tieRules);
finishLive=(prev=>function(...a){const l=state?.match;if(l&&w79Leg2(l))IT59C.live=l;return prev.apply(this,a);})(finishLive);
// --- pavilhões das fases finais ---
function w79HostOf(game){
  if(!game?.neutral)return null;
  const k=IT59_K[game.label];
  if(k==='wtr'||k==='wcc')return it59Get(k)?.host??null;
  if(game.label===cups[0]){const c=state?.clubCups?.[0];return c?.v79&&game.slot>=24?c.host??null:null;}
  if(game.label===cups[1]){const c=state?.clubCups?.[1];return c?.v79&&game.slot>=23?c.host??null:null;}
  return null;
}
function w79VenueText(id){if(id==null)return null;const a=clubArenas.get(id)?.name;return a?a+' (pavilhão '+jrDo(id)+')':'pavilhão '+jrDo(id);}
gameVenue=(prev=>function(game){
  const h=w79HostOf(game);
  if(h!=null&&travelLocations.has(h)){const a=clubArenas.get(h);return {...travelLocations.get(h),name:a?.name??null,capacity:a?.capacity??null};}
  return prev(game);
})(gameVenue);
neutralVenue=(prev=>function(game){const h=w79HostOf(game),c=h!=null?travelLocations.get(h)?.city:null;return c||prev(game);})(neutralVenue);
// --- notícias ---
function w79News(subj,text,mine,team){
  try{if(mine||W79_C.includes(clubs[state.team]?.country))pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function w79TrDrawNews(o){
  const me=state.team,s=o.st[1]?.find(x=>x.a===me||x.b===me);if(!s)return;
  const f=it59Next('wtr',s);if(!f)return;
  w79News(W79_TR+': '+club(me)+' defronta '+jrO(f.home===me?f.away:f.home)+' nos quartos','1.ª mão a '+w79Dd(it59FixDay(f))+' '+(f.home===me?'em casa':'fora')+', 2.ª mão a '+w79Dd(it59FixDay({...f,round:f.round+1}))+'.',true,me);
}
function w79SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    if(sp.t!=='agg')return;
    const f=it59Next(k,s);if(!f)return;
    const g=o.games.at(-1),mg=g.home===me?g.a:g.b,og=g.home===me?g.b:g.a;
    w79News(L+': '+club(me)+' '+(mg>og?'vence':mg===og?'empata':'perde')+' a 1.ª mão','1.ª mão frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+w79Dd(it59FixDay(f))+', '+(f.home===me?'em casa':'fora')+'.',true,me);
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(won&&last){subj=club(me)+' ganha a '+L+'!';text='Venceu '+jrO(opp)+' na final.';}
  else if(won){subj=club(me)+' passa '+de62StageObj(sp.name)+' ('+L+')';text='Afastou '+jrO(opp)+'.';}
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.';}
  w79News(subj,text,true,me);
}
function w79CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=(o.seeds??[]).includes(me),yy=state.year+'/'+String(state.year+1).slice(-2);
  if(k==='wcc'){
    const ser=o.st[0],f=it59Next('wcc',ser[0]),v=w79VenueText(o.host);
    w79News(W79_CC+' '+state.year+': Final Four '+(o.host!=null?'em casa '+jrDo(o.host):'definida'),'Campeões e finalistas da WSE Champions League e da WSE Cup da época passada. Meias-finais a '+w79Dd(it59FixDay(f))+(v?' no '+v:'')+': '+ser.map(s=>club(s.b)+' – '+club(s.a)).join(' e ')+'. A final é no dia seguinte.',mine,o.seeds[0]);
    return;
  }
  const s0=o.st.find(x=>x.length)??[],f0=s0[0]&&it59Next('wtr',s0[0]);
  w79News(W79_TR+' '+yy+': quadro definido',(o.st[0].length?IT59_S.wtr[0].name+' a duas mãos ('+(f0?w79Dd(it59FixDay(f0)):'')+'): ':'Quartos de final a duas mãos: ')+s0.map(s=>club(s.b)+' – '+club(s.a)).join(', ')+'.'+
    ((o.carry??[]).length||o.qf26?' Os clubes de melhor ranking entram nos quartos de final.':'')+' Final Four a 03–04/04.',mine,o.seeds[0]);
}
function w79EndNews(k,o){
  if(!o||o.none||o.champion==null||o.champion===state.team)return;
  w79News(club(o.champion)+' ganha a '+IT59_LBL[k],jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(W79S.has(k))return w79SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(W79S.has(k))return w79CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(W79S.has(k))return w79EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- dias do Trophy e da Continental Cup: o jogo do campeonato e as eliminatórias nacionais mudam de dia ---
const W79T={st:null,key:"",m:new Map(),busy:false,self:false};
function w79TeamDays(team){
  if(!w79On()||W79T.busy)return null;
  const key=state.year+'|'+[...W79S].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??0):'-';}).join(',');
  if(W79T.st!==state||W79T.key!==key){
    W79T.busy=true;
    try{
      W79T.st=state;W79T.key=key;W79T.m=new Map();
      const add=(id,d)=>{if(d==null||id==null)return;if(!W79T.m.has(id))W79T.m.set(id,new Set());W79T.m.get(id).add(d);};
      for(const k of W79S){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
      for(const f of it59Pending())if(W79S.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
    }finally{W79T.busy=false;}
  }
  return W79T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team),x=team==null||!state?null:w79TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// os dias do próprio Trophy/Continental não contam para empurrar os jogos dessas provas
it59FixDay=(prev=>function(f,...a){
  if(!f||!W79S.has(IT59_K[f.label]))return prev.call(this,f,...a);
  const b=W79T.self;W79T.self=true;
  try{return prev.call(this,f,...a);}finally{W79T.self=b;}
})(it59FixDay);
eu75Days=(prev=>function(team){
  const s=prev(team);
  if(team==null||!state||W79T.busy||W79T.self)return s;
  const x=w79TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(eu75Days);
// --- histórico ---
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!w79On())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of W79S){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// fim da época: guarda os pontos e os finalistas (Continental Cup e ranking da época seguinte)
function w79SeasonEnd(){
  const W=w79S(),y=state.year;
  W.pts[y]=w79Compute();
  const fin=c=>{const g=c?.games?.find(g=>g.stage==='Final');return g?[g.winner,w79Loser(g)]:[c?.champion??null,null];};
  const [cl,cup]=state.clubCups??[];
  const a=fin(cl),b=fin(cup),sfl=c=>(c?.games??[]).filter(g=>g.stage==='Meias-finais'&&g.winner!=null).map(w79Loser);
  W.hist[y]={clW:a[0]??null,clF:a[1]??null,cupW:b[0]??null,cupF:b[1]??null,clS:sfl(cl),cupS:sfl(cup)};
  for(const k of Object.keys(W.tr))if(Number(k)<y)delete W.tr[k];
  for(const k of Object.keys(W.cc))if(Number(k)<y)delete W.cc[k];
  for(const k of Object.keys(W.pts))if(Number(k)<y-6)delete W.pts[k];
}
advanceSeason=(prev=>function(...a){
  try{if(state)w79SeasonEnd();}catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
function w79CcPlan(s){
  if(s.year===2026)return {sf:[[w79By('CE Lleida'),w79By('FC Barcelona')],[w79By('FC Porto'),w79By('CP Calafell')]].map(([a,b])=>[b,a]),host:w79By('CP Calafell')};
  const h=w79S(s).hist[s.year-1];if(!h)return null;
  const four=[h.clW,h.cupF,h.cupW,h.clF];
  const pool=[...h.clS??[],...h.cupS??[]];
  for(let i=0;i<4;i++)if(four[i]==null||four.indexOf(four[i])!==i){four[i]=pool.find(id=>!four.includes(id))??null;}
  if(four.some(id=>id==null||!clubs[id]))return null;
  return {sf:[[four[1],four[0]],[four[3],four[2]]],host:de62Host(four)};
}
// início de cada época: vagas, Liga dos Campeões, WSE Cup, Trophy e Continental Cup
function w79Init(s,ranks){
  const W=w79S(s);s.wse79s=s.year;
  const E=w79Entrants(s,ranks);
  W.real26=!!E.real;W.q[s.year]=E.real?null:w79Quotas(s.year,s);
  if(E.cl.length>=4)s.clubCups[0]=w79ClCreate(s,E.cl,E.real);
  if(E.cup.length>=4)s.clubCups[1]=w79CupCreate(s,E.cup,E.real);
  W.tr[s.year]=E.tr;
  W.cc[s.year]=w79CcPlan(s);
  if(s===state&&state.team!=null){
    const me=state.team,comp=E.cl.includes(me)?cups[0]:E.cup.includes(me)?cups[1]:E.tr.includes(me)?W79_TR:null;
    if(comp)w79News(club(me)+' joga a '+comp+' '+s.year+'/'+String(s.year+1).slice(-2),'Pelos pontos do país nas taças europeias das últimas 4 épocas e pela classificação do campeonato, o '+club(me)+' tem lugar na '+comp+'.',true,me);
  }
}
initializeClubCups=(prev=>function(s,ranks,...a){
  const r=prev.call(this,s,ranks,...a);
  try{w79Init(s,ranks);}catch(e){console.error(e);}
  return r;
})(initializeClubCups);
// --- páginas ---
const W79_TXT={
  cl:'12 clubes numa só tabela. Cada clube joga 6 jogos (3 em casa, 3 fora), contra 2 clubes de cada pote do ranking. Os 4 primeiros vão diretos à Final Eight; do 5.º ao 12.º jogam o play-in a duas mãos (5.º–12.º, 6.º–11.º, 7.º–10.º, 8.º–9.º; a 2.ª mão é em casa do mais bem classificado). Final Eight num só pavilhão: 1.º contra o vencedor de 8.º/9.º, 2.º contra 7.º/10.º, 3.º contra 6.º/11.º, 4.º contra 5.º/12.º; meias 1–4 e 2–3; final a 30/05.',
  cup:'16 clubes. Oitavos e quartos a duas mãos, pelo resultado agregado (prolongamento e penáltis na 2.ª mão). Sorteio dos oitavos em 2 potes pelo ranking dos clubes (o do pote mais fraco recebe a 1.ª mão); quartos sorteados. Final Four num só pavilhão (em casa de um dos 4), com as meias sorteadas.',
  tr:'3.ª prova europeia, desde 2024/25. 16 vagas; com menos clubes, os de melhor ranking entram diretamente nos quartos de final. Eliminatórias a duas mãos; Final Four em casa de um dos 4, com as meias sorteadas.',
  cc:'Joga-se desde 1980: campeão e finalista da WSE Champions League e da WSE Cup da época anterior, numa Final Four em novembro, em casa de um dos 4. Meias-finais: campeão europeu contra o finalista da WSE Cup e vencedor da WSE Cup contra o finalista europeu.'};
const W79_HIST={
  cl:"1965-66|Voltregà|HC Monza;1966-67|Reus Deportiu|HC Monza;1967-68|Reus Deportiu|Triestina;1968-69|Reus Deportiu|Benfica;1969-70|Reus Deportiu|Voltregà;1970-71|Reus Deportiu|Novara;1971-72|Reus Deportiu|Novara;1972-73|Barcelona|Benfica;1973-74|Barcelona|Lourenço Marques;1974-75|Voltregà|Barcelona;1975-76|Voltregà|Barcelona;1976-77|Sporting|Vilanova;1977-78|Barcelona|Royal Sunday;1978-79|Barcelona|Reus Deportiu;1979-80|Barcelona|Benfica;1980-81|Barcelona|Giovinazzo;1981-82|Barcelona|Amatori Lodi;1982-83|Barcelona|Sentmenat;1983-84|Barcelona|Liceo;1984-85|Barcelona|FC Porto;1985-86|FC Porto|Novara;1986-87|Liceo|FC Porto;1987-88|Liceo|Novara;1988-89|Noia|Sporting;1989-90|FC Porto|Noia;1990-91|OC Barcelos|Monza;1991-92|Liceo|Seregno;1992-93|Igualada|Benfica;1993-94|Igualada|OC Barcelos;1994-95|Igualada|Benfica;1995-96|Igualada|Barcelona;1996-97|Barcelona|FC Porto;1997-98|Igualada|Amatori Vercelli;1998-99|Igualada|FC Porto;1999-00|Barcelona|FC Porto;2000-01|Barcelona|Liceo;2001-02|Barcelona|OC Barcelos;2002-03|Liceo|Igualada;2003-04|Barcelona|FC Porto;2004-05|Barcelona|FC Porto;2005-06|Follonica|FC Porto;2006-07|Barcelona|Bassano;2007-08|Barcelona|Reus Deportiu;2008-09|Reus Deportiu|Vic;2009-10|Barcelona|Vic;2010-11|Liceo|Reus Deportiu;2011-12|Liceo|Barcelona;2012-13|Benfica|FC Porto;2013-14|Barcelona|FC Porto;2014-15|Barcelona|Vic;2015-16|Benfica|Oliveirense;2016-17|Reus Deportiu|Oliveirense;2017-18|Barcelona|FC Porto;2018-19|Sporting|FC Porto;2019-20|Não se jogou (pandemia)|;2020-21|Sporting|FC Porto;2021-22|Trissino|AD Valongo;2022-23|FC Porto|AD Valongo;2023-24|Sporting|Oliveirense;2024-25|OC Barcelos|FC Porto;2025-26|FC Porto|Barcelona",
  cup:"1980-81|Sesimbra|Lichtstad;1981-82|Liceo|Monza;1982-83|Amatori Vercelli|Giovinazzo;1983-84|Sporting|Novara;1984-85|Novara|Cerdanyola;1985-86|Tordera|Bassano;1986-87|Amatori Lodi|Noia;1987-88|Amatori Vercelli|Paço de Arcos;1988-89|Monza|Igualada;1989-90|Seregno|Barcelona;1990-91|Benfica|Reus Deportiu;1991-92|Novara|Igualada;1992-93|Novara|Thiene;1993-94|FC Porto|Vic;1994-95|OC Barcelos|Tordera;1995-96|FC Porto|Tordera;1996-97|Oliveirense|Gulpilhares;1997-98|Noia|Paço de Arcos;1998-99|Liceo|OC Barcelos;1999-00|Paço de Arcos|Voltregà;2000-01|Vic|Noia;2001-02|Voltregà|FC Porto;2002-03|Reus Deportiu|Lleida;2003-04|Reus Deportiu|Bassano;2004-05|Follonica|Bassano;2005-06|Barcelona|Vilanova;2006-07|Vilanova|Candelária;2007-08|Tenerife|Valdagno;2008-09|Mataró|Lloret;2009-10|Liceo|Blanes;2010-11|Benfica|Vilanova;2011-12|Bassano|HC Braga;2012-13|Vendrell|Vic;2013-14|Noia|Breganze;2014-15|Sporting|Reus Deportiu;2015-16|OC Barcelos|Vilafranca;2016-17|OC Barcelos|Viareggio;2017-18|Lleida|OC Barcelos;2018-19|Lleida|Sarzana;2019-20|Não se jogou (pandemia)|;2020-21|Lleida|Sarzana;2021-22|Calafell|Follonica;2022-23|Voltregà|HC Braga;2023-24|Igualada|Follonica;2024-25|Igualada|SC Tomar;2025-26|Lleida|Calafell",
  cc:"1980|Barcelona|Giovinazzo;1981|Barcelona|Sporting;1982|Barcelona|FC Porto;1983|Barcelona|FC Porto;1984|Barcelona|Reus Deportiu;1985|Barcelona|Sporting;1986|FC Porto|Sanjoanense;1987|Liceo|Barcelona;1988|Liceo|Noia;1989|Noia|Monza;1990|Liceo|FC Porto;1991|OC Barcelos|Sporting;1992|Liceo|Monza;1993|Igualada|OC Barcelos;1994|Igualada|Amatori Lodi;1995|Igualada|Monza;1996|Não se jogou|;1997|Barcelona|Oliveirense;1998|Igualada|Noia;1999|Igualada|Liceo;2000|Barcelona|Paço de Arcos;2001|Barcelona|Vic;2002|Barcelona|Voltregà;2003|Liceo|Reus Deportiu;2004|Barcelona|Reus Deportiu;2005|Barcelona|Follonica;2006|Barcelona|Follonica;2007|Barcelona|Vilanova;2008|Barcelona|Tenerife;2009|Reus Deportiu|Mataró;2010|Barcelona|Liceo;2011|Benfica|Liceo;2012|Liceo|Bassano;2013|Benfica|Vendrell;2014|Noia|Barcelona;2015|Barcelona|Sporting;2016|Benfica|OC Barcelos;2017|Oliveirense|Reus Deportiu;2018|Barcelona|FC Porto;2019|Sporting|FC Porto;2020|Não se jogou (pandemia)|;2021|Sporting|Lleida;2022|AD Valongo|Trissino;2023|FC Porto|Voltregà;2024|Oliveirense|Sporting;2025|OC Barcelos|FC Porto",
  tr:"2024-25|PAS Alcoi|US Coutras;2025-26|AD Valongo|CS Noisy Le Grand"};
function w79HistTable(key,label){
  const rows=W79_HIST[key].split(';').map(r=>r.split('|')).reverse();
  const cell=n=>{if(!n)return '<td>—</td>';const id=/^Não se jogou/.test(n)?null:w79By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
  return '<section class="fx-month"><header><span>'+esc(label)+' antes do jogo</span><small>World Skate Europe · '+rows.length+' edições</small></header>'+
    '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Época</th><th>🏆 Vencedor</th><th>Finalista vencido</th></tr></thead><tbody>'+
    rows.map(r=>'<tr><td>'+esc(r[0].replace('-','/'))+'</td>'+cell(r[1])+cell(r[2])+'</tr>').join('')+'</tbody></table></div></section>';
}
function w79Sel(i){
  return '<section class="fx-round-bar"><span class="fx-kicker">Europa-WSE</span><div class="fx-switch">'+
    W79_MENU.map((n,id)=>'<button data-act="euro-cup" data-id="'+id+'"'+(id===i?' class="on" aria-pressed="true"':'')+'>'+esc(n)+'</button>').join('')+'</div></section>';
}
function w79Season(){return 'Taça · Época '+state.year+'/'+String(state.year+1).slice(-2);}
function w79Later(label){
  return compHero(label,w79Season())+'<section class="fx-month"><p class="fx-empty">Esta prova entra no jogo na época seguinte (a gravação começou antes do formato novo das taças europeias).</p></section>';
}
function w79ClPage(cup){
  const rule={...clubCupRules[0],title:W79_TXT.cl};
  const rows=w79ClTable(cup);
  const host=cup.host!=null?'<p class="fx-empty">Final Eight (26–30/05) no '+esc(w79VenueText(cup.host))+'.</p>':'<p class="fx-empty">A sede da Final Eight é escolhida no fim da fase de liga.</p>';
  const tab='<section class="fx-month"><header><span>Fase de liga</span><small>1.º–4.º Final Eight · 5.º–12.º play-in</small></header>'+
    fxTable(rows,{full:true,zones:i=>i<4?'z-top':'z-po'})+host+'</section>';
  const html=renderClubCup({...cup,groups:[]},rule);
  const k=html.indexOf('</section>')+10;
  return html.slice(0,k)+tab+html.slice(k);
}
function w79CupPage(cup){
  const rule={...clubCupRules[1],title:W79_TXT.cup};
  const html=renderClubCup(cup,rule);
  if(cup.host==null)return html;
  const k=html.indexOf('</section>')+10;
  return html.slice(0,k)+'<section class="fx-month"><p class="fx-empty">Final Four (08–09/05) no '+esc(w79VenueText(cup.host))+'.</p></section>'+html.slice(k);
}
function w79It59Page(k){
  const label=IT59_LBL[k];
  if(!w79On())return w79Later(label);
  const o=it59Get(k),champ=o?.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Vencedor · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const v=o?.host!=null?' Final Four no '+w79VenueText(o.host)+'.':'';
  const info=k==='wtr'?'Eliminatórias a duas mãos; Final Four a 03–04/04.'+v:'Meias-finais e final num fim de semana de novembro.'+v;
  return compHero(label,w79Season(),'',champ)+it59BracketSection(k,label,info,'O quadro fica definido ao fim do primeiro dia da época (depois de avançares o dia).')+
    '<section class="fx-month comp-note"><header><span>Sobre a competição</span></header><div class="comp-text"><p>'+(k==='wtr'?W79_TXT.tr:W79_TXT.cc)+'</p></div></section>';
}
function w79RankPage(){
  const Y=state.year,yrs=[Y-3,Y-2,Y-1,Y],yy=y=>String(y).slice(-2)+'/'+String(y+1).slice(-2);
  const P=Object.fromEntries(yrs.map(y=>[y,w79CtryPts(y)]));
  const tot=c=>yrs.reduce((a,y)=>a+(P[y][c]??0),0);
  const Q=w79Quotas(Y+1);
  const fmt=v=>(Math.round(v*10)/10).toLocaleString('pt-PT');
  const ctry=[...W79_C].sort((a,b)=>tot(b)-tot(a));
  const t1='<section class="fx-month"><header><span>Ranking dos países</span><small>Pontos nas taças europeias das últimas 4 épocas ('+yy(Y)+' em curso) e vagas para '+(Y+1)+'/'+String(Y+2).slice(-2)+'</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>País</th>'+
    yrs.map(y=>'<th>'+yy(y)+'</th>').join('')+'<th>Total</th><th>Liga dos Campeões</th><th>WSE Cup</th><th>Trophy</th></tr></thead><tbody>'+
    ctry.map((c,i)=>'<tr'+(clubs[state.team]&&w79Ctry(state.team)===c?' class="mine"':'')+'><td><span class="pos">'+(i+1)+'</span></td><td>'+esc(W79_CN[c])+'</td>'+yrs.map(y=>'<td>'+fmt(P[y][c]??0)+'</td>').join('')+'<td><b>'+fmt(tot(c))+'</b></td>'+
      Q.map(q=>'<td>'+(q[c]||'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+
    '<p class="fx-empty">Vagas pelo método de Hondt: 12 na Liga dos Campeões, 16 na WSE Cup e 16 no Trophy. Cada país preenche-as pela classificação do campeonato; equipas B não entram.</p></section>';
  const R=w79ClubRank(Y+1),last=w79ClubPts(Y);
  const rows=[...R.entries()].filter(([id,v])=>v>0&&clubs[id]).sort((a,b)=>b[1]-a[1]).slice(0,40);
  const t2='<section class="fx-month"><header><span>Ranking dos clubes</span><small>Pontos das últimas 4 épocas · decide os potes dos sorteios</small></header><div class="scroll"><table class="fx-table"><thead><tr><th>#</th><th>Clube</th><th>País</th><th>'+yy(Y)+'</th><th>Total</th></tr></thead><tbody>'+
    rows.map(([id,v],i)=>'<tr'+(id===state.team?' class="mine"':'')+'><td><span class="pos">'+(i+1)+'</span></td><td><span class="fx-club">'+crestBadge(id,22)+esc(club(id))+'</span></td><td>'+esc(W79_CN[w79Ctry(id)]??'')+'</td><td>'+fmt(last.get(id)??0)+'</td><td><b>'+fmt(v)+'</b></td></tr>').join('')+'</tbody></table></div>'+
    '<p class="fx-empty">Pontos: Liga dos Campeões 100 (campeão), 85, 75, 60, play-in 50/40 · WSE Cup 40, 15, 10, 5, 3 · Trophy 30, 25, 15, 10, 5 · Continental Cup 15, 10, 5.</p></section>';
  return compHero('Ranking WSE','Europa · Época '+state.year+'/'+String(state.year+1).slice(-2))+t1+t2;
}
europa=function(){
  const i=Math.max(0,Math.min(4,Number(europeanCupSelection)||0));
  if(i===4)return w79Sel(i)+w79RankPage();
  const label=W79_MENU[i],key=['cl','cup','tr','cc'][i];
  if(compView==='hist')return compSwitch()+w79Sel(i)+compHistoryView(label,'cup')+w79HistTable(key,label);
  let body;
  if(i<2){const c=state.clubCups?.[i];body=!c?'':c.v79?(i===0?w79ClPage(c):w79CupPage(c)):renderClubCup(c,clubCupRules[i]);}
  else body=w79It59Page(i===2?'wtr':'wcc');
  return compSwitch()+w79Sel(i)+body;
};
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
OUT.write_text(html, encoding="utf-8")
print("V5.79 aplicado: taças europeias como na World Skate Europe (Liga dos Campeões, WSE Cup, Trophy, Continental Cup, ranking)")
