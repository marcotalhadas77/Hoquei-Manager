"""V5.74 · Suíça: Harvest National League nas datas reais, play-off e play-out, Taça da Suíça e NLB (2.ª divisão)
(prévia `versoes/previa_suica.html`; utilizador: «Sim, A e emblemas»).
Dados: rollhockey.ch (federação) → `base/suica/calendario_2026-27.txt` (calendário e resultados) e `base/suica/planteis_2026-27.txt`
(fichas dos jogos) → `ferramentas/suica_dados.py` → `base/suica/suica.json` → `ferramentas/build_db.py` (bloco V5.74: 8 clubes da NLB
no grupo 51, 111 jogadores; emblemas da federação em `base/emblemas/`).
- Harvest National League (grupo 5; o jogo tinha «Nationale»): os 56 jogos de 2026/27, cada um no seu dia (19/09/2026–20/03/2027);
  épocas seguintes nas mesmas datas deslocadas (`ld52Shift`), a equipa que sobe fica com os jogos da que desceu.
  Sem empates (prolongamento e penáltis), pontos 3 / 2 / 1 / 0 (`de62Table`).
- Play-off do título (`hpo`): 1.º×4.º e 2.º×3.º, meias e final à melhor de 5 (jogos 1, 3 e 5 em casa do mais bem classificado);
  play-out (`hpt`): 5.º×8.º e 6.º×7.º à melhor de 5, os vencidos jogam outra série à melhor de 5 e quem perde desce à NLB.
  Datas estimadas: sábados de 10/04 a 12/06/2027.
- NLB (grupo 51): 56 jogos nas datas reais (17/09/2026–13/03/2027), sem empates; play-off (`npo`) 1.º a 4.º à melhor de 5;
  o vencedor sobe (se for equipa B, sobe o finalista); não há descidas.
- Taça da Suíça (`stc`): 16 clubes (8 + 8), jogo único; 2026/27 com a 1.ª eliminatória e os quartos reais (datas reais);
  depois sorteio. Final Four a 27–28/03/2027 em campo neutro (Biel), nos anos seguintes no pavilhão de um clube da liga principal.
- Histórico com os campeões suíços desde 1924/25 e a Taça de 2025 e 2026; Taças › Suíça.
- Só em épocas começadas com esta versão (`state.sw74s`); gravações antigas recebem a NLB parada até à época seguinte (`sw74Migrate`,
  `state.sw74late`)."""
import json, pathlib, sys
from datetime import date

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

SW = json.loads((ROOT / 'base' / 'suica' / 'suica.json').read_text(encoding="utf-8"))
NAME = {'RHC Wolfurt NLB': 'RHC Wolfurt B'}
gname = lambda n: NAME.get(n, n)
sec, cal = None, {'HNL': [], 'NLB': [], 'TAÇA': []}
for ln in (ROOT / 'base' / 'suica' / 'calendario_2026-27.txt').read_text(encoding='utf-8').splitlines():
    if ln.startswith('['): sec = ln.strip('[]'); continue
    if not ln or ln.startswith('#') or sec not in cal: continue
    d, h, a, r = ln.split(';')
    dd, mm, yy = d.split('.')
    cal[sec].append([date(int(yy), int(mm), int(dd)).isoformat(), gname(h), gname(a)])
assert len(cal['HNL']) == 56 and len(cal['NLB']) == 56, (len(cal['HNL']), len(cal['NLB']))
for k in ('HNL', 'NLB'):
    teams = {t for g in cal[k] for t in g[1:]}
    assert len(teams) == 8, (k, teams)
    for d in {g[0] for g in cal[k]}:
        ts = [t for g in cal[k] if g[0] == d for t in g[1:]]
        assert len(ts) == len(set(ts)), (k, d)
r1, qf = cal['TAÇA'][:8], cal['TAÇA'][8:]
assert len(r1) == 8 and len(qf) == 4
ref = lambda t: 'W:0:' + str(next(i for i, g in enumerate(r1) if t in g[1:]))
DATA = dict(hnl=sorted(cal['HNL']), nlb=sorted(cal['NLB']),
            r1=[[g[1], g[2]] for g in r1], r1d=[g[0] for g in r1],
            qf=[[ref(g[1]), ref(g[2])] for g in qf], qfd=[g[0] for g in qf],
            champs=SW['campeoes'], cup=SW['taca'],
            loc=[[c['nome'], c['cidade'], c['lat'], c['lng']] for c in SW['clubes']] + [['RSC Uttigen', 'Uttigen', 46.795, 7.578]])
COACH = {'RSC Uttigen': ('Sascha', 'Frey', 'Suíça'), 'RHC Diessbach': ('Christine', 'Schneider', 'Suíça'),
         'SC Thunerstern': ('Tiago', 'Sousa', 'Portugal'), 'Pully RHC': ('Mateo', 'De Ramon', 'Espanha'),
         'RHC Wolfurt': ('Héctor', 'Gallego', 'Espanha'), 'RHC Wimmis': ('Rui', 'Ribeiro', 'Portugal'),
         'RC Biasca': ('Sérgio', 'Silva', 'Portugal'), 'RHC Dornbirn': ('Enrique', 'De Casa', 'Espanha'),
         'RHC Vordemwald': ('Patrick', 'Mühlheim', 'Suíça'), 'RHC Uri': ('Ricardo', 'Figueiredo', 'Portugal'),
         'RHC Gipf-Oberfrick': ('Carlos', 'Silva', 'Portugal'), 'RCV White Sox': ('Levin', 'Müller', 'Suíça'),
         'HC Münsingen Wölfe': ('João', 'Monteiro', 'Portugal')}
coaches = {k: {'first': f, 'last': l, 'nationality': n, 'titles': [], 'source': 'https://www.rollhockey.ch/meisterschaft/'}
           for k, (f, l, n) in COACH.items()}

# --- texto do jogo ---
once("'Serie A1','Harvest Nationale League','1. Bundesliga'", "'Serie A1','Harvest National League','1. Bundesliga'", 'leagues-5')
once("'Liga de Buenos Aires','Liga do Oeste'];", "'Liga de Buenos Aires','Liga do Oeste','NLB'];", 'leagues')
once("group===2||group===0||group===1||group===3||group===4||group===6||group===7||group===8?1:",
     "group===2||group===0||group===1||group===3||group===4||group===5||group===6||group===7||group===8?1:", 'division-1')
once("||group===47||group===48||group===49?2:3;", "||group===47||group===48||group===49||group===51?2:3;", 'division-2')
for pre, n in [('clubs[id].', 1), ('clubs[state.team].', 2), ('clubs[s.team].', 1), ('c.', 1), ('clubs[team]?.', 1), ('clubs[buyer].', 2)]:
    old = pre + 'country===8||' + pre + 'country===7'
    every(old, old + '||' + pre + 'country===5', n, 'pais-' + pre)
once("várias divisões em Portugal, Espanha, França, Itália, Alemanha, Chile, Inglaterra e Argentina.",
     "várias divisões em Portugal, Espanha, França, Itália, Alemanha, Suíça, Chile, Inglaterra e Argentina.", 'setup-texto')
once("s.us73mig!==undefined||(i>=playerCount?", "s.us73mig!==undefined||s.sw74mig!==undefined||(i>=playerCount?", 'academy-check')
# a Suíça entra antes das conversões que exigem o nº de grupos certo (Colômbia, México, EUA)
once("  try{jp70Migrate(s);}catch(e){console.error(e);}\n", "  try{jp70Migrate(s);}catch(e){console.error(e);}\n  try{sw74Migrate(s);}catch(e){console.error(e);}\n", 'validate')
n_cups = html.count("[0,1,2,3,4,6,7,10,12,13,14]")
every("[0,1,2,3,4,6,7,10,12,13,14]", "[0,1,2,3,4,5,6,7,10,12,13,14]", 15, 'paises-tacas')

JS = r"""
// ===== V5.74 · Suíça: Harvest National League nas datas reais, play-off e play-out, Taça da Suíça e NLB =====
SU56[5]=[5,51];
const SW74_HNL=5,SW74_NLB=51,SW74_D=__DATA__,SW74_K=new Set(['stc','hpo','hpt','npo']);
const SW74_BIEL={city:'Biel/Bienne',lat:47.137,lng:7.247,island:'',continent:'Europa',name:'Pavilhão da Final Four (Biel/Bienne)',capacity:null};
for(const [name,city,lat,lng] of SW74_D.loc){
  const c=clubs.find(x=>x.country===5&&x.name===name);
  if(c&&(!travelLocations.has(c.id)||name==='RSC Uttigen'))travelLocations.set(c.id,{city,lat,lng,island:'',continent:'Europa'});
}
for(const [k,v] of Object.entries(__COACH__))if(!realCoaches[k])realCoaches[k]=v;
function sw74New(){return initialGroups[SW74_NLB]??[];}
function sw74On(s=state){return Array.isArray(s?.groups?.[SW74_NLB])&&!s.sw74late;}
function sw74Active(){return sw74On()&&state.sw74s===state.year;}
function sw74By(n){return clubs.find(c=>c.country===5&&c.name===n)?.id;}
function sw74Dd(t){return calendarFormat.format(t).slice(0,5);}
function sw74DdIso(iso,o){return sw74Dd(it59D(iso,o));}
function sw74ND(label){return label===leagues[SW74_HNL]||label===leagues[SW74_NLB];}
startSeason=(prev=>function(s,...a){
  try{if(s&&s.sw74late)delete s.sw74late;}catch(e){console.error(e);}
  const r=prev.call(this,s,...a);
  try{if(sw74On(s))s.sw74s=s.year;}catch(e){console.error(e);}
  return r;
})(startSeason);
// gravações antigas: a NLB fica parada até à época seguinte
groupTeams=(prev=>function(group){
  const t=prev(group);
  if(group===SW74_NLB&&state?.sw74late)return [];
  return t;
})(groupTeams);
// --- cada jogo no seu dia (uma «jornada» por dia de jogos) ---
const SW74S={};
function sw74Sched(g){
  const list=g===SW74_HNL?SW74_D.hnl:SW74_D.nlb,T=groupTeams(g),key=state.year+'|'+T.join(',');
  const c=SW74S[g];if(c&&c.key===key)return c.v;
  SW74S[g]={key,v:null};
  const names=[...new Set(list.flatMap(x=>[x[1],x[2]]))];
  if(T.length!==names.length)return null;
  const map=new Map(),free=[...T].sort((a,b)=>a-b);
  for(const n of names){const id=sw74By(n);if(id!=null&&T.includes(id)){map.set(n,id);free.splice(free.indexOf(id),1);}}
  for(const n of names)if(!map.has(n))map.set(n,free.shift());
  const days=[...new Set(list.map(x=>x[0]))].sort();
  const rounds=days.map(d=>list.filter(x=>x[0]===d).map(x=>[map.get(x[1]),map.get(x[2])]));
  SW74S[g].v={days,rounds};return SW74S[g].v;
}
function sw74SchOn(g){return (g===SW74_HNL||g===SW74_NLB)&&sw74Active()&&!!sw74Sched(g);}
leagueSchedule=(prev=>function(g){return sw74SchOn(g)?sw74Sched(g).rounds:prev(g);})(leagueSchedule);
ld52R=(prev=>function(g){
  if(g===SW74_NLB&&state?.sw74late)return 0;
  return sw74SchOn(g)?sw74Sched(g).rounds.length:prev(g);
})(ld52R);
ld52Base=(prev=>function(g,R){
  if(!sw74SchOn(g))return prev(g,R);
  const d=sw74Sched(g).days;
  if(R!==d.length)return prev(g,R);
  return d.map(x=>Date.parse(x+'T00:00:00Z'));
})(ld52Base);
// --- sem empates: prolongamento e penáltis; pontos 3 / 2 / 1 / 0 ---
function sw74OT(label){return sw74Active()&&sw74ND(label);}
function sw74Raw(g){return de62Table(groupTeams(g),state.games.filter(x=>x.label===leagues[g]));}
table=(prev=>function(group){
  if((group!==SW74_HNL&&group!==SW74_NLB)||!sw74Active())return prev(group);
  const rows=sw74Raw(group);
  const o=it59Get(group===SW74_HNL?'hpo':'npo');
  if(!o||o.champion==null)return rows;
  const top=[o.champion,o.finalist];
  return [...top.map(id=>rows.find(r=>r.id===id)).filter(Boolean),...rows.filter(r=>!top.includes(r.id))];
})(table);
play=(prev=>function(home,away,label,round,knockout,fixture={}){
  if(!sw74OT(label))return prev.apply(this,arguments);
  const g=prev.call(this,home,away,label,round,false,fixture);
  if(!g||g.sw74||state.playedMatches.includes(g))return g;
  g.sw74=1;
  if(g.a===g.b&&!g.extraTime&&!g.penaltyScore){
    const e=[poisson(.6),poisson(.6)];g.extraTime=e;
    if(e[0]!==e[1])g.winner=e[0]>e[1]?home:away;
    else{g.penalties=true;applyShootout(g);}
  }
  return g;
})(play);
createLiveMatch=(prev=>function(...a){
  const m=prev.apply(this,a);
  try{if(m&&m.slot===undefined&&sw74OT(m.label))m.knockout=true;}catch(e){console.error(e);}
  return m;
})(createLiveMatch);
applyShootout=(prev=>function(game,live){
  if(live?.et&&!game.aggregate&&sw74ND(game.label)){
    const x=live.et.a??0,y=live.et.b??0;game.extraTime=[x,y];
    if(x!==y){game.penalties=false;game.winner=x>y?game.home:game.away;return;}
  }
  return prev(game,live);
})(applyShootout);
tieRules=(prev=>function(live){
  if(live&&live.slot===undefined&&sw74OT(live.label))return {first:null,agg:[live.a,live.b],extra:true,pens:true};
  return prev(live);
})(tieRules);
// --- provas no motor das provas de Itália ---
Object.assign(IT59_LBL,{stc:'Taça da Suíça',hpo:'Play-off da Harvest National League',hpt:'Play-out da Harvest National League',npo:'Play-off da NLB'});
for(const k of SW74_K)IT59_K[IT59_LBL[k]]=k;
IT59_ORDER.push('stc','hpo','hpt','npo');
const SW74_P1=['2027-04-10','2027-04-17','2027-04-24','2027-05-01','2027-05-08'],SW74_P2=['2027-05-15','2027-05-22','2027-05-29','2027-06-05','2027-06-12'],SW74_H5=[1,0,1,0,1];
Object.assign(IT59_S,{
  stc:[{name:'1.ª eliminatória',t:'one',DS:SW74_D.r1d},{name:'Quartos de final',t:'one',DS:SW74_D.qfd},
       {name:'Meias-finais',t:'one',neutral:true,D:['2027-03-27']},{name:'Final',t:'one',neutral:true,D:['2027-03-28']}],
  hpo:[{name:'Meias-finais',t:'bo',W:3,H:SW74_H5,D:SW74_P1},{name:'Final',t:'bo',W:3,H:SW74_H5,D:SW74_P2}],
  hpt:[{name:'1.ª ronda',t:'bo',W:3,H:SW74_H5,D:SW74_P1},{name:'Série dos vencidos',t:'bo',W:3,H:SW74_H5,D:SW74_P2}],
  npo:[{name:'Meias-finais',t:'bo',W:3,H:SW74_H5,D:SW74_P1},{name:'Final',t:'bo',W:3,H:SW74_H5,D:SW74_P2}]
});
// dia de cada jogo da Taça pela dupla de equipas (o jogo ao vivo gravado não guarda o n.º da série)
it59FixDay=(prev=>function(f,year){
  if(!f||IT59_K[f.label]!=='stc'||f.ser!=null||!Number.isInteger(f.round))return prev(f,year);
  const st=Math.floor(f.round/10)-1,i=(state?.it59?.stc?.st?.[st]??[]).findIndex(z=>z.a===f.home&&z.b===f.away||z.a===f.away&&z.b===f.home);
  return prev(i<0?f:{...f,ser:i},year);
})(it59FixDay);
function sw74Draw(list,tag){
  const d=calendarDraw(state,'stc-'+state.year+'-'+tag,list);
  const out=[];for(let i=0;i+1<d.length;i+=2)out.push([d[i],d[i+1]]);return out;
}
// Final Four: Biel em 2027, depois no pavilhão de um clube da liga principal (roda pela ordem dos clubes)
function sw74Host(){
  if(state.year<=2026)return null;
  const L=[...state.groups[SW74_HNL]].filter(id=>travelLocations.has(id)).sort((a,b)=>a-b);
  return L.length?L[(state.year-2027)%L.length]:null;
}
function sw74CupCreate(){
  const G=state.groups,P=[...G[SW74_HNL],...groupTeams(SW74_NLB)];
  if(P.length!==16)return it59Put('stc',{y:state.year,k:'stc',none:true,done:true});
  const o=it59Make('stc',P,[]);o.st=[];o.seed={};o.host=sw74Host();
  o.lab=Object.fromEntries(P.map(id=>[id,G[SW74_HNL].includes(id)?'HNL':'NLB']));
  if(state.year===2026){
    try{
      const r1=SW74_D.r1.map(([a,b])=>[sw74By(a),sw74By(b)]),ids=r1.flat();
      if(ids.every(id=>id!=null&&P.includes(id))&&new Set(ids).size===16){
        o.plan=[r1,SW74_D.qf];
        o.st.push(r1.map(([a,b],i)=>it59Ser(0,i,a,b)));
      }
    }catch(e){console.error(e);}
  }
  if(!o.st.length)o.st.push(sw74Draw(P,'r1').map(([x,y],i)=>it59Ser(0,i,x,y)));
  o.sh=it59Shift(o,IT59_S.stc[0].DS[0]);
  return it59Put('stc',o);
}
function sw74Create(k){
  if(k==='stc')return sw74CupCreate();
  const g=k==='npo'?SW74_NLB:SW74_HNL;
  if(it59Pend(g))return null;
  const s=sw74Raw(g).map(r=>r.id);
  if(s.length<8&&k==='hpt'||s.length<4)return it59Put(k,{y:state.year,k,none:true,done:true});
  const t=k==='hpt'?s.slice(4,8):s.slice(0,4),off=k==='hpt'?4:0;
  const o=it59Make(k,t,[it59Ser(0,0,t[0],t[3],1,4),it59Ser(0,1,t[1],t[2],2,3)]);
  o.lab=Object.fromEntries(t.map((id,i)=>[id,(i+1+off)+'.º']));
  o.sh=it59Shift(o,IT59_S[k][0].D[0]);
  return it59Put(k,o);
}
it59Create=(prev=>function(k){
  if(!SW74_K.has(k))return prev(k);
  if(!sw74Active())return null;
  try{return sw74Create(k);}catch(e){console.error(e);return it59Put(k,{y:state.year,k,none:true,done:true});}
})(it59Create);
it59Advance=(prev=>function(k,o){
  if(k==='hpt'&&o?.k==='hpt'){
    const st=o.st.length-1,ser=o.st[st];
    if(st===0){o.st.push([it59Pair(o,ser[0].l,ser[1].l,1,0)]);return;}
    o.safe=ser[0].w;o.down=ser[0].l;o.done=true;return;
  }
  if(k!=='stc'||o?.k!=='stc')return prev(k,o);
  const st=o.st.length-1,ser=o.st[st];
  if(st>=IT59_S.stc.length-1){o.champion=ser[0].w;o.finalist=ser[0].l;o.done=true;return;}
  const nx=st+1;let next;
  if(o.plan?.[nx])next=o.plan[nx].map(([a,b],i)=>it59Ser(nx,i,fr61Ref(o,a),fr61Ref(o,b)));
  else next=sw74Draw(ser.map(s=>s.w),'r'+(nx+1)).map(([x,y],i)=>it59Ser(nx,i,x,y));
  o.st.push(next);
  sw74DrawNews(o,nx);
})(it59Advance);
function sw74Done(){if(!sw74Active())return true;for(const k of SW74_K){const o=it59Get(k);if(!o||!(o.none||o.done))return false;}return true;}
it59Done=(prev=>function(){return prev()&&sw74Done();})(it59Done);
it59Near=(prev=>function(o){
  if(o&&SW74_K.has(o.k))return clubs[state.team]?.country===5||Object.keys(o.lab??{}).map(Number).includes(state.team);
  return prev(o);
})(it59Near);
// --- Final Four da Taça em campo neutro ---
gameVenue=(prev=>function(game){
  if(game?.neutral&&IT59_K[game?.label]==='stc'){
    const o=state?.it59?.stc,id=o?.host;
    if(id!=null&&travelLocations.has(id)){const a=clubArenas.get(id);return {...travelLocations.get(id),name:a?.name??('Pavilhão '+jrDo(id)),capacity:a?.capacity??null};}
    return {...SW74_BIEL};
  }
  return prev(game);
})(gameVenue);
function sw74VenueTxt(o){const id=o?.host;return id!=null?'no pavilhão '+jrDo(id):'em Biel/Bienne';}
// --- notícias ---
function sw74News(subj,text,mine,team){
  try{if(mine||clubs[state.team]?.country===5)pushNews({kind:'club',mine:!!mine,team:mine?state.team:(team??state.team),subj,text});}catch(e){console.error(e);}
}
function sw74DrawNews(o,st){
  const me=state.team,s=o.st[st]?.find(x=>x.a===me||x.b===me);if(!s)return;
  const sp=IT59_S.stc[st],f=it59Next('stc',s);if(!f)return;
  const opp=s.a===me?s.b:s.a,lab=o.lab?.[opp]?' ('+o.lab[opp]+')':'';
  sw74News('Taça da Suíça: '+club(f.home)+' – '+club(f.away),sp.name+' frente '+jrAo(opp)+lab+' a '+sw74Dd(it59FixDay(f))+', '+(f.neutral?'em campo neutro, '+sw74VenueTxt(o):f.home===me?'em casa':'fora')+'.',true);
}
function sw74SerNews(k,o,s){
  const me=state.team;if(s.a!==me&&s.b!==me)return;
  const sp=IT59_S[k][s.st],opp=s.a===me?s.b:s.a,L=IT59_LBL[k];
  if(s.w==null){
    if(sp.t!=='bo')return;
    const f=it59Next(k,s);if(!f)return;
    const my=s.a===me?s.wa:s.wb,op=s.a===me?s.wb:s.wa;
    sw74News(L+': '+(my===op?'série empatada '+my+'–'+op+' com '+jrO(opp):my>op?club(me)+' lidera a série por '+my+'–'+op:club(me)+' perde a série por '+my+'–'+op),
      sp.name+' frente '+jrAo(opp)+' (à melhor de 5). Próximo jogo a '+sw74Dd(it59FixDay(f))+', '+(f.home===me?'em casa':'fora')+'.',true);
    return;
  }
  const won=s.w===me,last=s.st===IT59_S[k].length-1,g=o.games.at(-1);
  const sc=k==='stc'&&g?' ('+club(g.home)+' '+g.a+'–'+g.b+' '+club(g.away)+(g.penalties?', nos penáltis':g.extraTime?', após prolongamento':'')+')':'';
  let subj,text;
  if(k==='hpt'){
    if(s.st===0){subj=won?club(me)+' salva-se no play-out':club(me)+' vai à série dos vencidos do play-out';text=(won?'Venceu':'Perdeu')+' a série frente '+jrAo(opp)+'.'+(won?' Fica na Harvest National League.':' Joga agora outra série à melhor de 5; quem perder desce à NLB.');}
    else{subj=won?club(me)+' garante a Harvest National League':club(me)+' desce à NLB';text=(won?'Venceu':'Perdeu')+' a série dos vencidos frente '+jrAo(opp)+'.'+(won?'':' Joga a NLB na próxima época.');}
  }else if(won&&last){
    subj=club(me)+(k==='hpo'?' é campeão da Suíça!':k==='npo'?' ganha o play-off da NLB!':' ganha a Taça da Suíça!');
    text='Venceu '+jrO(opp)+' na final'+sc+'.'+(k==='npo'?(parentOf.has(me)?' As equipas B não sobem.':' Sobe à Harvest National League.'):'');
  }else if(won){subj=club(me)+' passa '+(sp.name==='Meias-finais'?'as meias-finais':sp.name==='Quartos de final'?'os quartos de final':'a 1.ª eliminatória')+' ('+L+')';text='Afastou '+jrO(opp)+sc+'.';}
  else if(last){subj=club(me)+' perde a final ('+L+')';text='Perdeu frente '+jrAo(opp)+sc+'.'+(k==='npo'&&!parentOf.has(me)&&parentOf.has(opp)?' Como o vencedor é uma equipa B, sobe o finalista.':'');}
  else{subj=club(me)+' eliminado ('+L+', '+sp.name.toLowerCase()+')';text='Perdeu frente '+jrAo(opp)+sc+'.';}
  sw74News(subj,text,true);
}
function sw74CreateNews(k,o){
  if(!o||o.none)return;
  const me=state.team,mine=Object.keys(o.lab??{}).map(Number).includes(me),s0=o.st[0],f0=s0[0]&&it59Next(k,s0[0]);
  const list=s0.map(s=>club(s.a)+' – '+club(s.b)).join(', '),d=f0?sw74Dd(it59FixDay(f0)):'';
  if(k==='stc'){
    sw74News('Taça da Suíça '+state.year+'/'+String(state.year+1).slice(-2)+': quadro da 1.ª eliminatória',
      'Jogam os 8 clubes da Harvest National League e os 8 da NLB, num só jogo. 1.ª eliminatória a partir de '+d+': '+list+'. Meias-finais e final na Final Four de '+sw74DdIso('2027-03-27',o)+' e '+sw74DdIso('2027-03-28',o)+', '+sw74VenueTxt(o)+'.',mine,s0[0].a);
    sw74DrawNews(o,0);
    return;
  }
  const what=k==='hpo'?'Acabou a fase regular da Harvest National League. Play-off do título (meias-finais à melhor de 5): ':
    k==='hpt'?'Play-out da Harvest National League (à melhor de 5; os dois vencidos jogam outra série e quem a perder desce à NLB): ':
    'Acabou a fase regular da NLB. Play-off (meias-finais à melhor de 5; o vencedor sobe, se não for equipa B): ';
  sw74News(IT59_LBL[k]+': quadro definido',what+list+'. Primeiro jogo a '+d+'.',mine,o.seeds[0]);
}
function sw74EndNews(k,o){
  if(!o||o.none)return;
  const me=state.team;
  if(k==='hpt'){if(o.down!=null&&o.down!==me&&o.safe!==me)sw74News(club(o.down)+' desce à NLB','Perdeu a série dos vencidos do play-out frente '+jrAo(o.safe)+'.',false,o.down);return;}
  if(o.champion==null||o.champion===me)return;
  const what=k==='hpo'?' é campeão da Suíça':k==='npo'?' ganha o play-off da NLB':' ganha a Taça da Suíça';
  sw74News(club(o.champion)+what,jrO(o.champion,true)+' venceu a final frente '+jrAo(o.finalist)+(k==='stc'?', '+sw74VenueTxt(o):'')+'.',o.finalist===me,o.champion);
}
it59SerNews=(prev=>function(k,o,s){if(SW74_K.has(k))return sw74SerNews(k,o,s);return prev(k,o,s);})(it59SerNews);
it59CreateNews=(prev=>function(k,o){if(SW74_K.has(k))return sw74CreateNews(k,o);return prev(k,o);})(it59CreateNews);
it59EndNews=(prev=>function(k,o){if(SW74_K.has(k))return sw74EndNews(k,o);return prev(k,o);})(it59EndNews);
// --- dias da Taça e dos play-offs: o jogo do campeonato passa para o dia livre seguinte ---
const SW74T={st:null,key:'',m:new Map()};
function sw74TeamDays(team){
  if(!sw74Active())return null;
  const key=state.year+'|'+[...SW74_K].map(k=>{const o=it59Get(k);return o?(o.games?.length??0)+'.'+(o.st?.length??0):'-';}).join(',');
  if(SW74T.st!==state||SW74T.key!==key){
    SW74T.st=state;SW74T.key=key;SW74T.m=new Map();
    const add=(id,d)=>{if(d==null||id==null)return;if(!SW74T.m.has(id))SW74T.m.set(id,new Set());SW74T.m.get(id).add(d);};
    for(const k of SW74_K){const o=it59Get(k);if(!o||o.none)continue;for(const g of o.games??[]){const d=it59FixDay(g);add(g.home,d);add(g.away,d);}}
    for(const f of it59Pending())if(SW74_K.has(IT59_K[f.label])){const d=it59FixDay(f);add(f.home,d);add(f.away,d);}
  }
  return SW74T.m.get(team)??null;
}
ld53TeamDays=(prev=>function(team){
  const s=prev(team);
  const x=team==null||!state?null:sw74TeamDays(team);
  if(!x||!x.size)return s;
  return new Set([...s,...x]);
})(ld53TeamDays);
// --- troféus e histórico: o campeão é quem ganha a final do play-off ---
trophyFor=(prev=>function(game){
  if(sw74Active()&&sw74ND(game?.label))return null;
  const k=IT59_K[game?.label];
  if(!k||!SW74_K.has(k))return prev(game);
  if(k==='hpt')return null;
  const o=it59Get(k);if(!o||o.champion==null)return null;
  const last=o.games.at(-1);
  if(!last||last.round!==game.round||last.home!==game.home||last.away!==game.away)return null;
  return {team:o.champion,loser:o.finalist,label:k==='hpo'?leagues[SW74_HNL]:k==='npo'?leagues[SW74_NLB]:game.label,kind:k==='stc'?'cup':'league'};
})(trophyFor);
recordCompetitionHistory=(prev=>function(){
  prev();
  try{
    if(!state||!sw74Active())return;
    const out=state.compHistory??=[],y=state.year,o=it59Get('stc');
    if(o&&o.champion!=null&&!out.some(h=>h.year===y&&h.label===IT59_LBL.stc))out.push({year:y,kind:'cup',label:IT59_LBL.stc,podium:[o.champion,o.finalist].filter(x=>x!=null)});
  }catch(e){console.error(e);}
})(recordCompetitionHistory);
// --- fim da época: quem perde o play-out desce, o vencedor do play-off da NLB sobe ---
function sw74Plan(){
  const G=state.groups,pt=it59Get('hpt'),po=it59Get('npo');
  const down=pt&&!pt.none&&pt.down!=null?pt.down:(sw74Raw(SW74_HNL).at(-1)?.id??null);
  let up=null;
  if(po&&!po.none&&po.champion!=null)up=[po.champion,po.finalist].find(id=>id!=null&&!parentOf.has(id))??null;
  else up=sw74Raw(SW74_NLB).map(r=>r.id).find(id=>!parentOf.has(id))??null;
  if(up==null||down==null||!G[SW74_HNL].includes(down)||!G[SW74_NLB].includes(up))return null;
  return {up,down};
}
function sw74Season(groups){
  if(!sw74Active())return groups;
  try{
    const G=state.groups,pl=sw74Plan();if(!pl)return groups;
    groups[SW74_HNL]=(groups[SW74_HNL]??G[SW74_HNL]).filter(id=>id!==pl.down).concat(pl.up);
    groups[SW74_NLB]=(groups[SW74_NLB]??G[SW74_NLB]).filter(id=>id!==pl.up).concat(pl.down);
  }catch(e){console.error(e);}
  return groups;
}
nextPortugueseGroups=(prev=>function(){return sw74Season(prev());})(nextPortugueseGroups);
// --- classificações: notas, cores e quadros ---
const SW74_PTS='Sem empates: vitória 3 pontos; vitória no prolongamento ou nos penáltis 2; derrota no prolongamento ou nos penáltis 1.';
es56Note=(prev=>function(g){
  if(!sw74Active())return prev(g);
  if(g===SW74_HNL)return 'Duas voltas, cada jogo no dia marcado pela federação. 1.º a 4.º jogam o play-off do título (à melhor de 5); 5.º a 8.º jogam o play-out e quem o perde desce à NLB. '+SW74_PTS;
  if(g===SW74_NLB)return 'Duas voltas, cada jogo no dia marcado pela federação. 1.º a 4.º jogam o play-off; o vencedor sobe à Harvest National League (se for equipa B, sobe o finalista). Não há descidas. '+SW74_PTS;
  return prev(g);
})(es56Note);
es56Zones=(prev=>function(g){
  if(!sw74Active()||(g!==SW74_HNL&&g!==SW74_NLB))return prev(g);
  return (i,n)=>i<4?'z-po':'';
})(es56Zones);
standings=(prev=>function(){
  const out=prev();
  if((league!==SW74_HNL&&league!==SW74_NLB)||compView==='hist'||!sw74Active())return out;
  try{
    const dd=iso=>sw74DdIso(iso);
    const info='Meias-finais '+dd(SW74_P1[0])+'–'+dd(SW74_P1[4])+', final '+dd(SW74_P2[0])+'–'+dd(SW74_P2[4])+'. À melhor de 5: jogos 1, 3 e 5 em casa do mais bem classificado.';
    if(league===SW74_NLB)return out+it59BracketSection('npo','Play-off da NLB',info+' O vencedor sobe.','Fica definido no fim da fase regular.');
    return out+it59BracketSection('hpo','Play-off do título',info,'Fica definido no fim da fase regular.')+
      it59BracketSection('hpt','Play-out','1.ª ronda '+dd(SW74_P1[0])+'–'+dd(SW74_P1[4])+' (5.º×8.º e 6.º×7.º), série dos vencidos '+dd(SW74_P2[0])+'–'+dd(SW74_P2[4])+'. Quem perde a série dos vencidos desce à NLB.','Fica definido no fim da fase regular.');
  }catch(e){console.error(e);return out;}
})(standings);
// --- histórico: campeões antes do jogo ---
compHistoryView=(prev=>function(label,kind){
  const out=prev(label,kind);
  try{
    const cell=n=>{const id=sw74By(n);return '<td>'+(id!=null?crestBadge(id,22)+' ':'')+esc(n)+'</td>';};
    if(label===leagues[SW74_HNL]){
      const by=new Map();for(const [y,n] of SW74_D.champs){if(!by.has(n))by.set(n,[]);by.get(n).push(y);}
      const rows=[...by.entries()].sort((a,b)=>b[1].length-a[1].length||Math.max(...b[1])-Math.max(...a[1]));
      return out+'<section class="fx-month"><header><span>Campeões antes do jogo</span><small>Federação suíça e Wikipédia · campeonato desde 1924/25</small></header>'+
        '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Clube</th><th>🏆 Títulos</th><th>Último</th></tr></thead><tbody>'+
        rows.map(([n,ys])=>{const y=Math.max(...ys);return '<tr>'+cell(n)+'<td>'+ys.length+'</td><td>'+(y-1)+'/'+String(y).slice(-2)+'</td></tr>';}).join('')+'</tbody></table></div></section>';
    }
    if(label===IT59_LBL.stc){
      return out+'<section class="fx-month"><header><span>Antes do jogo</span><small>Federação suíça</small></header>'+
        '<div class="scroll"><table class="fx-table ch-table"><thead><tr><th>Época</th><th>🏆 Vencedor</th><th>Finalista</th><th>Final Four</th></tr></thead><tbody>'+
        SW74_D.cup.map(([y,w,f,v])=>'<tr><td>'+(y-1)+'/'+String(y).slice(-2)+'</td>'+cell(w)+cell(f)+'<td>'+esc(v)+'</td></tr>').join('')+'</tbody></table></div></section>';
    }
  }catch(e){console.error(e);}
  return out;
})(compHistoryView);
// --- Taças › Suíça ---
const SW74_TXT='Os 8 clubes da Harvest National League e os 8 da NLB, sempre num só jogo (empate: prolongamento e penáltis). 1.ª eliminatória e quartos de final em casa do primeiro sorteado; meias-finais e final numa Final Four, num só fim de semana, em campo neutro.';
countryCups=(prev=>function(country){
  if(country!==5)return prev(country);
  return [{rule:{label:IT59_LBL.stc,title:SW74_TXT,country:5},cup:null,intro:''}];
})(countryCups);
function sw74Page(){
  cupPick=IT59_LBL.stc;
  const controls='<select id="cupCountry" aria-label="País">'+[0,1,2,3,4,5,6,7,10,12,13,14].map(id=>option(id,countries[id],5)).join('')+'</select>'+
    '<select id="cupPick" aria-label="Competição">'+option(cupPick,cupPick,cupPick)+'</select>';
  const season='Taças · Suíça · Época '+state.year+'/'+String(state.year+1).slice(-2);
  const o=it59Get('stc');
  const champ=o&&o.champion!=null?'<div class="comp-champ">'+crestBadge(o.champion,26)+'<span>Vencedor · <strong>'+esc(club(o.champion))+'</strong></span></div>':'';
  const dd=iso=>sw74DdIso(iso,o);
  return compHero(cupPick,season,controls,champ)+'<p class="fx-empty">'+esc(SW74_TXT)+'</p>'+
    it59BracketSection('stc','Taça da Suíça','1.ª eliminatória '+dd(SW74_D.r1d[0])+', quartos de final a partir de '+dd(SW74_D.qfd[0])+', Final Four '+dd('2027-03-27')+'–'+dd('2027-03-28')+' '+sw74VenueTxt(o??{})+'.','O quadro fica definido no início da época.');
}
nationalCups=(prev=>function(){
  if(nationalCupCountry!==5||compView==='hist')return prev();
  if(!sw74Active())return compSwitch()+compHero(IT59_LBL.stc,'Taças · Suíça','')+'<section class="fx-month"><header><span>Taça da Suíça</span></header><p class="fx-empty">A Taça da Suíça entra no calendário no início da próxima época.</p></section>';
  try{return compSwitch()+sw74Page();}catch(e){console.error(e);nationalCupCountry=0;return prev();}
})(nationalCups);
// --- gravações antigas: entra a NLB (parada até à época seguinte) e a liga muda de nome ---
function sw74Migrate(s){
  if(!s||!Array.isArray(s.groups)||!Array.isArray(s.players)||s.groups.length!==SW74_NLB)return;
  const OLD='Harvest Nationale League',NEW=leagues[SW74_HNL],fix=g=>{if(g&&g.label===OLD)g.label=NEW;};
  for(const list of [s.games,s.playedMatches,s.latest])if(Array.isArray(list))list.forEach(fix);
  fix(s.match);fix(s.live);
  for(const h of s.compHistory??[])if(h)fix(h);
  for(const p of s.players)if(p?.competitionBans&&Object.hasOwn(p.competitionBans,OLD)){p.competitionBans[NEW]=p.competitionBans[OLD];delete p.competitionBans[OLD];}
  const newIds=sw74New().filter(id=>!s.groups.some(g=>g.includes(id)));
  const year=Number.isInteger(s.year)?s.year:2026;
  const have=new Set(s.players.filter(p=>!p.retired&&p.db!=null).map(p=>p.db));
  const ref=initialPlayers().filter(p=>newIds.includes(p.team)&&(p.db==null||!have.has(p.db)));
  const tmp={players:ref,year};
  let id=s.players.length;
  for(const p of ref)p.id=id++;
  try{initializeContracts(tmp);}catch(e){console.error(e);}
  for(const p of ref){if(Number.isInteger(p.contractEnd)&&p.contractEnd<year)p.contractEnd=year;s.players.push(p);}
  s.groups.push(newIds);
  s.sw74late=true;
  if(Array.isArray(s.finances))while(s.finances.length<clubs.length){const c=s.finances.length;s.finances.push({balance:0,years:{}});try{postFinance(s,c,'opening',realDb.info[c]?.[5]??20000,'Capital inicial');}catch(e){console.error(e);}}
  if(Array.isArray(s.clubReputations))while(s.clubReputations.length<clubs.length)s.clubReputations.push(clubBase(clubs[s.clubReputations.length]));
  if(Array.isArray(s.sponsorships))while(s.sponsorships.length<clubs.length)s.sponsorships.push({});
  s.sw74mig=year;
}
"""
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)).replace('__COACH__', json.dumps(coaches, ensure_ascii=False))
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
OUT.write_text(html, encoding="utf-8")
print("V5.74 aplicado: Suíça — HNL", DATA['hnl'][0][0], "…", DATA['hnl'][-1][0], "em", len({g[0] for g in DATA['hnl']}), "dias; NLB",
      DATA['nlb'][0][0], "…", DATA['nlb'][-1][0], "em", len({g[0] for g in DATA['nlb']}), "dias; quartos da Taça", DATA['qf'], "; listas de países com taças:", n_cups)
