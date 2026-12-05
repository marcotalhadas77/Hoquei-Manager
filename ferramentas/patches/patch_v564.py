"""V5.64 · Angola: Campeonato Nacional com play-off, 3.º lugar, Taça de Angola e Supertaça «João Garcia» (prévia `versoes/previa_angola.html`;
utilizador: «A, até 10/07» e «Supertaça … coloca sempre uma semana antes do início do campeonato»).
Dados: Comunicados Oficiais da FAP n.º 45 (campeonato 2025/26), 49 (Taça) e 53 (época 2026/27) → `base/angola/angola.json`.
- Liga Angolana (grupo 18, 6 equipas): 2 voltas, 10 jornadas aos sábados de 27/03 a 29/05/2027.
- Play-off (`apo`): meias-finais à melhor de 5 (1.º×4.º, 2.º×3.º; jogos 1, 3 e 5 em casa do mais bem classificado) a 18, 19, 22, 23 e 24/06;
  final à melhor de 7 (1, 3, 5, 7 em casa do mais bem classificado) a 26, 27, 29, 30/06, 01, 03 e 04/07. 3.º lugar (`a3l`) à melhor de 5
  entre os vencidos das meias, a 26, 27, 29, 30/06 e 01/07.
- Taça de Angola (`atc`): as 6 equipas; 1.º e 2.º do campeonato anterior isentos; quartos 3.º×5.º e 4.º×6.º e meias a duas mãos
  (05/06 e 08/06; 10/06 e 12/06; 1.ª mão em casa do pior classificado); final num só jogo a 10/07 em Luanda (Cidadela).
- Supertaça João Garcia (`asc`): jogo único em Luanda uma semana antes da 1.ª jornada (20/03/2027): campeão × vencedor da Taça
  (se for o mesmo, contra o finalista do campeonato). 2026/27: DV Sport × Petro de Luanda (real).
- Motor: o das provas de Itália (`IT59_*`, patch v559). Só em épocas começadas com esta versão (`state.an64s`); o calendário da
  liga muda logo. Taças › Angola; histórico real dos campeões (1978–2026) por baixo do histórico da Liga Angolana."""
import json, pathlib, sys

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

AO = json.loads((ROOT / 'base' / 'angola' / 'angola.json').read_text(encoding="utf-8"))
REG = ['2027-03-27', '2027-04-03', '2027-04-10', '2027-04-17', '2027-04-24', '2027-05-01', '2027-05-08', '2027-05-15',
       '2027-05-22', '2027-05-29']
cal = {'Liga Angolana': {'jornadas': {str(i + 1): d for i, d in enumerate(REG)}, 'total': len(REG)}}

# Correção do V5.63: o Clausura do Chile entra no histórico em dezembro e o registo do fim da época saltava todas as ligas
# («já há histórico deste ano»). Agora só salta se as ligas desse ano já estiverem registadas.
once("  if(out.some(h=>h.year===y))return;\n  leagues.forEach(",
     "  if(out.some(h=>h.year===y&&h.kind==='league'&&leagues.includes(h.label)))return;\n  leagues.forEach(", 'hist-guard')

# Angola entra nas listas de países com taças
every("[own,0,1,3,4,6]", "[own,0,1,3,4,6,10]", 1, 'ixCompIndex')
every("[0,1,3,4,6]", "[0,1,3,4,6,10]", 9, 'cup-countries')

JS = r"""
// ===== V5.64 · Angola: play-off, 3.º lugar, Taça de Angola e Supertaça João Garcia =====
for(const [name,data] of Object.entries(__CAL__))LD52.ligas[name]=data;
LD52C.clear();LD52E.clear();
const AN64_G=18,AN64_K=new Set(['asc','atc','apo','a3l']),AN64_DATA=__DATA__;
function an64On(){return Array.isArray(state?.groups?.[AN64_G])&&state.groups[AN64_G].length>=4;}
function an64Active(){return an64On()&&state.an64s===state.year;}
function an64By(n){return clubs.find(c=>c.country===10&&c.name===n)?.id;}
function an64H(){return state.an64h??={};}
function an64Dd(t){return calendarFormat.format(t).slice(0,5);}
startSeason=(prev=>function(s,...a){
  const r=prev.call(this,s,...a);
  try{if(Array.isArray(s?.groups?.[AN64_G]))s.an64s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
Object.assign(IT59_LBL,{asc:'Supertaça João Garcia',atc:'Taça de Angola',apo:'Play-off da Liga Angolana',a3l:'3.º lugar da Liga Angolana'});
for(const k of AN64_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('asc','atc','apo','a3l');
Object.assign(IT59_S,{
  asc:[{name:'Final',t:'one',neutral:true,D:['2027-03-20']}],
  atc:[{name:'Quartos de final',t:'agg',et:true,H:[0,1],D:['2027-06-05','2027-06-08']},
       {name:'Meias-finais',t:'agg',et:true,H:[0,1],D:['2027-06-10','2027-06-12']},
       {name:'Final',t:'one',neutral:true,D:['2027-07-10']}],
  apo:[{name:'Meias-finais',t:'bo',W:3,H:[1,0,1,0,1],D:['2027-06-18','2027-06-19','2027-06-22','2027-06-23','2027-06-24']},
       {name:'Final',t:'bo',W:4,H:[1,0,1,0,1,0,1],D:['2027-06-26','2027-06-27','2027-06-29','2027-06-30','2027-07-01','2027-07-03','2027-07-04']}],
  a3l:[{name:'3.º lugar',t:'bo',W:3,H:[1,0,1,0,1],D:['2027-06-26','2027-06-27','2027-06-29','2027-06-30','2027-07-01']}]
});
// classificação final da época anterior (para a Taça e a Supertaça)
function an64Prev(){
  const h=an64H()[state.year-1];
  if(h?.ord?.length)return h;
  if(state.year===2026){
    const ord=AN64_DATA.ord.map(an64By).filter(id=>id!=null&&state.groups[AN64_G].includes(id));
    const cup=AN64_DATA.cup.map(an64By).filter(x=>x!=null);
    return {ord,cup};
  }
  return {ord:[...state.groups[AN64_G]].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b),cup:[]};
}
function an64Seeds(){
  const p=an64Prev(),G=state.groups[AN64_G];
  const ord=p.ord.filter(id=>G.includes(id));
  for(const id of [...G].sort((a,b)=>clubBase(clubs[b])-clubBase(clubs[a])||a-b))if(!ord.includes(id))ord.push(id);
  return {ord,cup:p.cup??[]};
}
function an64Create(k){
  const G=state.groups[AN64_G];
  if(k==='asc'){
    const {ord,cup}=an64Seeds();
    const a=ord[0];let b=cup[0]!=null&&cup[0]!==a&&G.includes(cup[0])?cup[0]:ord[1];
    if(a==null||b==null)return it59Put(k,{y:state.year,k,none:true,done:true});
    const o=it59Make(k,[a,b],[it59Ser(0,0,a,b,1,2)]);o.lab={[a]:'Campeão',[b]:cup[0]===b?'Taça':'2.º'};
    o.sh=it59Shift(o,IT59_S.asc[0].D[0]);return it59Put(k,o);
  }
  if(k==='atc'){
    const {ord}=an64Seeds();if(ord.length<6)return it59Put(k,{y:state.year,k,none:true,done:true});
    const s=ord.slice(0,6),o=it59Make(k,s,[it59Ser(0,0,s[2],s[4],3,5),it59Ser(0,1,s[3],s[5],4,6)]);
    o.lab=Object.fromEntries(s.map((id,i)=>[id,(i+1)+'.º']));
    o.sh=it59Shift(o,IT59_S.atc[0].D[0]);return it59Put(k,o);
  }
  if(k==='apo'){
    if(it59Pend(AN64_G))return null;
    const s=an64Raw().slice(0,4);if(s.length<4)return it59Put(k,{y:state.year,k,none:true,done:true});
    const o=it59Make(k,s,[it59Ser(0,0,s[0],s[3],1,4),it59Ser(0,1,s[1],s[2],2,3)]);
    o.lab=Object.fromEntries(s.map((id,i)=>[id,(i+1)+'.º']));
    o.sh=it59Shift(o,IT59_S.apo[0].D[0]);return it59Put(k,o);
  }
  if(k==='a3l'){
    const po=it59Get('apo');if(!po)return null;
    if(po.none)return it59Put(k,{y:state.year,k,none:true,done:true});
    if(!po.st[0]||po.st[0].some(s=>s.w==null))return null;
    const L=po.st[0].map(s=>s.l).sort((x,y)=>(po.seed[x]??9)-(po.seed[y]??9));
    const o=it59Make(k,L,[it59Ser(0,0,L[0],L[1],po.seed[L[0]],po.seed[L[1]])]);
    o.seed=Object.fromEntries(L.map(id=>[id,po.seed[id]]));o.lab=Object.fromEntries(L.map(id=>[id,po.seed[id]+'.º']));
    o.sh=Math.max(po.sh??0,it59Shift(o,IT59_S.a3l[0].D[0]));return it59Put(k,o);
  }
  return null;
}
it59Create=(prev=>function(k){
  if(!AN64_K.has(k))return prev(k);
  if(!an64Active())return null;
  try{return an64Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
// Taça: 1.º e 2.º isentos entram nas meias-finais
it59Advance=(prev=>function(k,o){
  if(k==='atc'&&o?.k==='atc'&&o.st.length===1){
    const W=o.st[0].map(s=>s.w);
    o.st.push([it59Pair(o,o.seeds[0],W[0],1,0),it59Pair(o,o.seeds[1],W[1],1,1)]);
    return;
  }
  return prev(k,o);
})(it59Advance);
function an64Done(){if(!an64Active())return true;for(const k of AN64_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&an64Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&AN64_K.has(o.k))return clubs[state.team]?.country===10||(o.seeds??[]).includes(state.team);
  return prev(o);
})(it59Near);
// Supertaça e final da Taça: Pavilhão Principal da Cidadela, em Luanda (a cidade no jogo chama-se «Luanda e Viana»)
gameVenue=(prev=>function(game){
  const k=IT59_K[game?.label];
  if(game?.neutral&&(k==='asc'||k==='atc')){
    const base=[...travelLocations.values()].find(l=>/^Luanda/.test(l.city??''));
    if(base)return {...base,city:'Luanda',name:'Pavilhão Principal da Cidadela',capacity:null};
  }
  return prev(game);
})(gameVenue);
// --- classificação: o play-off decide os 4 primeiros ---
let AN64_RAW=null;
function an64Raw(){return (AN64_RAW??table)(AN64_G).map(r=>r.id);}
table=(prev=>{
  AN64_RAW=prev;
  return function(group){
    const rows=prev(group);
    if(group!==AN64_G||!an64Active())return rows;
    const po=it59Get('apo');if(!po||po.champion==null)return rows;
    const t3=it59Get('a3l');
    const top=[po.champion,po.finalist,...(t3&&t3.champion!=null?[t3.champion,t3.finalist]:[])];
    return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
  };
})(table);
// --- jogo ao vivo: 2.ª mão da Taça com agregado, prolongamento e penáltis ---
function an64Leg2(live){
  if(IT59_K[live?.label]!=='atc'||!it59Get('atc'))return null;
  const sp=IT59_S.atc[Math.floor(live.round/10)-1];
  if(!sp||sp.t!=='agg'||live.round%10!==2)return null;
  return it59Get('atc').games.find(g=>g.round===live.round-1&&g.home===live.away&&g.away===live.home)??null;
}
tieRules=(prev=>function(live){
  const f=an64Leg2(live);if(!f)return prev(live);
  return {first:f,agg:[live.a+f.b,live.b+f.a],extra:true,pens:true};
})(tieRules);
finishLive=(prev=>function(...a){const l=state?.match;if(l&&an64Leg2(l))IT59C.live=l;return prev.apply(this,a);})(finishLive);
// --- notícias ---
function an64News(o,subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===10)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function an64SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    const f=it59Next(k,s);if(!f)return;
    const d=an64Dd(it59FixDay(f));
    if(sp.t==='agg'){
      const g=o.games.at(-1),mg=g.home===me?g.a:g.b,og=g.home===me?g.b:g.a;
      an64News(o,L+': '+club(me)+' '+(mg>og?'vence':mg===og?'empata':'perde')+' a 1.ª mão',
        '1.ª mão '+(sp.name==='Quartos de final'?'dos quartos de final':'das meias-finais')+' frente '+jrAo(opp)+': '+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+'. A 2.ª mão é a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
      return;
    }
    if(sp.t==='bo'){
      const my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
      an64News(o,L+': '+(my===op?'série empatada '+my+'–'+op+' com '+jrO(opp):my>op?club(me)+' lidera a série por '+my+'–'+op:club(me)+' perde a série por '+my+'–'+op),
        sp.name+' frente '+jrAo(opp)+' (à melhor de '+(sp.W*2-1)+'). Próximo jogo a '+d+', '+(f.home===me?'em casa':'fora')+'.',true);
    }
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1;
  let subj,text;
  if(k==='a3l'){subj=club(me)+(won?' fica em 3.º lugar':' fica em 4.º lugar');text=(won?'Venceu':'Perdeu')+' a série do 3.º lugar frente '+jrAo(opp)+'.';}
  else if(won&&last){
    subj=club(me)+(k==='apo'?' é campeão de Angola!':k==='atc'?' ganha a Taça de Angola!':' ganha a Supertaça João Garcia!');
    text='Venceu '+jrO(opp)+(k==='apo'?' na final do play-off.':' na final, em Luanda.');
  }else if(won){subj=club(me)+' passa '+(sp.name==='Meias-finais'?'as meias-finais':'os quartos de final')+' ('+L+')';text='Afastou '+jrO(opp)+'.';}
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+'.';}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+'.'+(k==='apo'?' Vai jogar a série do 3.º lugar.':'');}
  an64News(o,subj,text,true);
}
function an64CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=(o.seeds??[]).includes(me),s0=o.st[0],f=s0&&s0[0]&&it59Next(k,s0[0]);
  const d=f?an64Dd(it59FixDay(f)):'';
  if(k==='asc')return an64News(o,'Supertaça João Garcia: '+club(s0[0].a)+' – '+club(s0[0].b),
    'A Supertaça abre a época angolana a '+d+', no Pavilhão Principal da Cidadela, em Luanda, uma semana antes da 1.ª jornada do campeonato. Jogo único entre '+jrO(s0[0].a)+' e '+jrO(s0[0].b)+'.',mine,s0[0].a);
  if(k==='atc')return an64News(o,'Taça de Angola '+state.year+'/'+String(state.year+1).slice(-2)+': quadro definido',
    club(o.seeds[0])+' e '+club(o.seeds[1])+' entram nas meias-finais. Quartos de final a duas mãos, a '+d+': '+s0.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. A final é num só jogo, em Luanda.',mine,o.seeds[0]);
  if(k==='apo')return an64News(o,'Play-off da Liga Angolana: quadro definido','Acabou a fase regular. Meias-finais à melhor de 5, a partir de '+d+': '+s0.map(s=>club(s.a)+' – '+club(s.b)).join(' e ')+'. A final é à melhor de 7.',mine,o.seeds[0]);
  if(k==='a3l')return an64News(o,'3.º lugar da Liga Angolana: '+club(s0[0].a)+' – '+club(s0[0].b),'Os vencidos das meias-finais jogam o 3.º lugar à melhor de 5, a partir de '+d+'.',mine,s0[0].a);
}
function an64EndNews(k,o){
  if(!o||o.none||o.champion==null||o.champion===state.team||k==='a3l')return;
  const what=k==='apo'?' é campeão de Angola':k==='atc'?' ganha a Taça de Angola':' ganha a Supertaça João Garcia';
  an64News(o,club(o.champion)+what,jrO(o.champion,true)+' venceu a final '+jrAo(o.finalist)+'.',o.finalist===state.team,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(AN64_K.has(k))return an64SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(AN64_K.has(k))return an64CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(AN64_K.has(k))return an64EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- dias das taças: o jogo do campeonato passa para o dia livre seguinte ---
const AN64T={st:null,key:'',m:new Map()};
function an64TeamDays(team){
  if(!an64Active())return null;
  const key=state.year+'|'+[...AN64_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??0):'-';}).join(',');
  if(AN64T.st!==state||AN64T.key!==key){
    AN64T.st=state;AN64T.key=key;AN64T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!AN64T.m.has(id))AN64T.m.set(id,new Set());AN64T.m.get(id).add(d);};
    for(const k of AN64_K){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(AN64_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return AN64T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:an64TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// --- troféus e histórico ---
trophyFor=(prev=>function(game){
  if(an64Active()&&game?.label===leagues[AN64_G])return null;
  const k=IT59_K[game?.label];
  if(!k||!AN64_K.has(k))return prev(game);
  if(k==='a3l')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=[...o.games].reverse()[0];
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:k==='apo'?leagues[AN64_G]:game.label,kind:k==='apo'?'league':'cup'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!an64Active())return;
    const out=state.compHistory??=[],y=state.year;
    for(const k of ['atc','asc']){
      const o=it59Get(k);if(!o||o.champion==null)continue;
      if(!out.some(h=>h.year===y&&h.label===IT59_LBL[k]))out.push({year:y,kind:'cup',label:IT59_LBL[k],podium:[o.champion,o.finalist].filter(x=>x!=null)});
    }
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
advanceSeason=(prev=>function(...a){
  try{
    if(an64On()){
      const tc=it59Get('atc'),H=an64H();
      H[state.year]={ord:table(AN64_G).map(r=>r.id),cup:tc&&tc.champion!=null?[tc.champion,tc.finalist]:[]};
      for(const y of Object.keys(H))if(Number(y)<state.year-3)delete H[y];
    }
  }catch(e){console.error(e);}
  return prev.apply(this,a);
})(advanceSeason);
// carreira do treinador: jogos e títulos das provas do motor de Itália (taças, supertaças e play-offs de Itália, França,
// Alemanha e Angola) não entravam no resumo da época
coachSeasonSummary=(prev=>function(){
  const r=prev();
  try{
    const year=state.year,pm=new Set((state.playedMatches??[]).filter(g=>Array.isArray(g.events)).map(g=>[g.label,g.round,g.home,g.away].join('|')));
    for(const k of IT59_ORDER){
      const o=it59Get(k);if(!o?.games?.length)continue;
      for(const g of o.games){
        if(!Array.isArray(g.events)||pm.has([g.label,g.round,g.home,g.away].join('|')))continue;
        const team=coachAt(year,coachMatchSlot(g));if(team!==g.home&&team!==g.away)continue;
        const a=g.a+(g.extraTime?.[0]??0),b=g.b+(g.extraTime?.[1]??0);
        const w=a>b?g.home:b>a?g.away:g.penalties&&!g.aggregate?g.winner:null;
        r[w===null?'draws':w===team?'wins':'losses']++;
      }
      if(o.champion==null)continue;
      const last=o.games.at(-1),tr=trophyFor(last);
      if(tr&&tr.kind==='cup'&&tr.team===o.champion&&coachAt(year,coachMatchSlot(last))===o.champion&&!r.titles.includes(tr.label))r.titles.push(tr.label);
    }
  }catch(e){console.error(e);}
  return r;
})(coachSeasonSummary);
// --- classificação: nota, cores e quadros ---
es56Note=(prev=>function(g){
  if(g!==AN64_G||!an64On())return prev(g);
  return 'Duas voltas. Os 4 primeiros jogam o play-off: meias-finais à melhor de 5 (1.º×4.º e 2.º×3.º), 3.º lugar à melhor de 5 e final à melhor de 7. Uma só divisão: não há descidas.';
})(es56Note);
es56Zones=(prev=>function(g){
  if(g!==AN64_G||!an64On())return prev(g);
  return (i,n)=>i<4?'z-po':'';
})(es56Zones);
standings=(prev=>function(){
  const out=prev();
  if(league!==AN64_G||compView==='hist'||!an64Active())return out;
  try{
    const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
    return out+it59BracketSection('apo','Play-off do título','Meias-finais '+dd('2027-06-18')+'–'+dd('2027-06-24')+' (à melhor de 5), final '+dd('2027-06-26')+'–'+dd('2027-07-04')+' (à melhor de 7). O mais bem classificado joga em casa os jogos 1, 3, 5 e 7.','Fica definido no fim da fase regular.')+
      it59BracketSection('a3l','3.º lugar','Vencidos das meias-finais, à melhor de 5, '+dd('2027-06-26')+'–'+dd('2027-07-01')+'.','Fica definido no fim das meias-finais.');
  }catch(e){console.error(e);return out;}
})(standings);
// histórico real dos campeões angolanos antes do jogo
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  if(label!==leagues[AN64_G])return out;
  try{
    const cell=n=>{if(!n)return '<td>—</td>';const id=an64By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
    return out+'<section class="fx-month"><header><span>Campeões nacionais antes do jogo</span><small>Federação Angolana de Patinagem · 1978–2026 (2020 não se jogou)</small></header>'+
      '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Época</th><th>🏆 Campeão</th><th>Finalista vencido</th></tr></thead><tbody>'+
      AN64_DATA.champs.map(([y,c,f])=>'<tr><td>'+(y-1)+'/'+String(y).slice(-2)+'</td>'+cell(c)+cell(f)+'</tr>').join('')+'</tbody></table></div></section>';
  }catch(e){console.error(e);return out;}
})(compHistoryView);
// --- Taças › Angola: Taça de Angola e Supertaça ---
const AN64_TXT={atc:'As 6 equipas do campeonato. O campeão e o finalista da época anterior entram nas meias-finais; quartos 3.º×5.º e 4.º×6.º. Quartos e meias a duas mãos (agregado; se empatar, prolongamento e penáltis na 2.ª mão). Final num só jogo no Pavilhão Principal da Cidadela, em Luanda.',
  asc:'Campeão nacional contra o vencedor da Taça de Angola (se for o mesmo clube, contra o finalista do campeonato). Jogo único no Pavilhão Principal da Cidadela, em Luanda, uma semana antes do início do campeonato.'};
countryCups=(prev=>function(country){
  if(country!==10)return prev(country);
  return ['atc','asc'].map(k=>({rule:{label:IT59_LBL[k],title:AN64_TXT[k],country:10},cup:null,intro:''}));
})(countryCups);
function an64Page(){
  const list=countryCups(10);
  if(!list.some(x=>x.rule.label===cupPick))cupPick=list[0].rule.label;
  const k=IT59_K[cupPick];
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,3,4,6,10].map(id=>option(id,countries[id],10)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+list.map(x=>option(x.rule.label,x.rule.label,cupPick)).join('')+'</select>';
  const season='Taças · Angola · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get(k);
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Campeão · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>calendarFormat.format(it59D(iso)).slice(0,5);
  const sec=k==='atc'?
    it59BracketSection('atc','Taça de Angola','Quartos '+dd('2027-06-05')+' e '+dd('2027-06-08')+', meias-finais '+dd('2027-06-10')+' e '+dd('2027-06-12')+', final '+dd('2027-07-10')+' em Luanda.','O quadro fica definido no início da época.'):
    it59BracketSection('asc','Supertaça João Garcia','Jogo único a '+dd('2027-03-20')+', no Pavilhão Principal da Cidadela, em Luanda.','Fica definida no início da época.');
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(AN64_TXT[k])+'</p>'+sec;
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==10||compView==='hist')return prev();
  if(!an64Active())return compSwitch()+compHero('Taça de Angola','Taças · Angola','')+'<section class="fx-month"><header><span>Taça de Angola e Supertaça</span></header><p class="fx-empty">Estas competições entram no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+an64Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
"""
data = {'ord': AO['ordem_2025_26'], 'cup': AO['taca_2025_26'], 'champs': AO['campeoes']}
JS = JS.replace('__CAL__', json.dumps(cal, ensure_ascii=False)).replace('__DATA__', json.dumps(data, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.64 aplicado: Liga Angolana", REG[0], "a", REG[-1])
