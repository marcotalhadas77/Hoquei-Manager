"""V6.54 · Lesões como na realidade (prévia aprovada `versoes/previa_lesoes.html`, «Sim, A A A»).
Números de estudos do hóquei em patins (revisão sistemática Apunts Sports Medicine 2022; Mundial 2019; elite
feminina de Espanha; Universidade Católica 2023): 15–27,5 lesões por 1000 horas de jogo, 2,6–3,7 no treino,
≈ 40% de uma equipa lesiona-se numa época, 74% no jogo nos profissionais, gravidade 15/65/20.
- 1A: a mesma regra em todos os jogos e clubes (ao vivo e simulados): risco por minuto em pista, pelo cansaço, Força e
  Resistência, preparação física, idade (31+), regresso de lesão e jogos duros (faltas); ≈ 1 lesão em cada 10 jogos
  por equipa; treino com lesões em todos os clubes (≈ 2 por plantel e por época, pela intensidade do plano);
  jogos das seleções (simulados) e dos Sub-19 também; jogadores lesionados não jogam pela seleção;
- 4 em cada 10 lesões com contacto (falta, choque, stick, bola), 6 sem contacto; tipos novos: pubalgia, tendinite
  rotuliana, corte com pontos, fratura do nariz, pancada da bola na mão; guarda-redes mais joelho e coxa;
- 2A: plantéis curtos também têm lesões (contam os juniores Sub-19 e os jovens da equipa B);
- 3A: preparador físico e condições de treino baixam o risco até 20% e encurtam o regresso até 10%;
- notícias do departamento médico (fora N semanas, onde e quando, ao serviço da seleção), relato ao vivo com a
  jogada e «Lesões» na folha do jogo."""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        sys.exit(f"[{label}] encontrado {n} vezes")
    html = html.replace(old, new)


# jogos simulados: minutos de cada jogador e lesões pela regra nova
once("const returning=new Set();", "const returning=new Set(),m54={};", "play-m54")
once("returning.add(id);", "returning.add(id);m54[id]=(m54[id]??0)+10;", "play-min")
once("""    const candidates=[...returning].map(id=>state.players[id]);
    const casualty=candidates[pick(0,candidates.length-1)];
    if(Math.random()<injuryRisk(casualty,day)*50)registerInjury(casualty,day);""",
     """    try{inj54Sim(m54,day,against,label,attacker.keeper.team===home?away:home);}catch(e){console.error(e);}""", "play-inj")
# notícias das lesões
once("""pushNews({kind:'injury',mine:ours,team:p.team,text:(ours?'Boletim clínico: ':'Baixa no '+club(p.team)+': ')+p.name+' está lesionado. Regresso previsto a '+calendarFormat.format(inj.until)+'.'});""",
     """pushNews(inj54News(p,inj,ours));""", "news")
# os jogos dos outros (e o teu) são jogados depois da notícia do dia: cada lesão é anunciada uma vez (`inj.n54`)
once("if(inj.from>from&&inj.from<=day&&(ours||p.rating>=74))", "if(!inj.n54&&inj.from>from-4*calendarDay&&inj.from<=day&&(inj.n54=1)&&(ours||inj54NewsOk(p,inj)))", "news-ok")
# treino muito pesado: a notícia sai pelo departamento médico (sem repetir)
once("""const r=registerInjury(p,day);if(r)pushNews({kind:'injury',mine:true,team:p.team,pid:p.id,text:p.name+' lesionou-se no treino ('+r.days+' dias). O treino está muito pesado.'});""",
     """registerInjury(p,day,null,{w:'treino',heavy:1});""", "heavy")

JS = r"""
// ===== V6.54 · Lesões como na realidade =====
const INJ54={base:.00042,contact:.4,train:.00042,pn:null,tl:null};
Object.assign(injuryTypes,{
  pubalgia:{label:'Pubalgia',days:[21,42],weight:4},
  patellar:{label:'Tendinite rotuliana',days:[7,21],weight:3},
  cut:{label:'Corte com pontos',days:[3,7],weight:6},
  nose:{label:'Fratura do nariz',days:[14,28],weight:2},
  handBall:{label:'Pancada da bola na mão',days:[5,12],weight:5}
});
for(const k of ['pubalgia','patellar','cut','nose','handBall'])for(let i=0;i<injuryTypes[k].weight;i++)injuryDraw.push(k);
// com contacto (c) e sem contacto (n); peso e multiplicador para guarda-redes
const INJ54_K={
  c:{bruise:[8],hipBruise:[5,1.3],kneeBruise:[5,2],wristSprain:[4],thumbSprain:[4,.6],shoulder:[2],concussion:[2],fingerFracture:[2,.4],wristFracture:[1,.4],collarbone:[1],kneeLigament:[2,1.5],cut:[7,.6],nose:[2,.5],handBall:[6,.3]},
  n:{ankleSprain:[7],severeAnkle:[2],hamstring:[7,1.6],adductor:[6,1.5],calf:[4],quadriceps:[4],lumbar:[4],meniscus:[1,3],acl:[1],pubalgia:[4,1.3],patellar:[3]}
};
const INJ54_Z={hamstring:'à parte de trás da coxa',quadriceps:'à coxa',adductor:'à virilha',pubalgia:'à virilha',calf:'à perna',ankleSprain:'ao tornozelo',severeAnkle:'ao tornozelo',lumbar:'às costas',patellar:'ao joelho',meniscus:'ao joelho',acl:'ao joelho'};
function inj54Kind(p,how){
  const G=INJ54_K[how==='c'?'c':'n'],gk=p?.role==='GR',L=Object.entries(G).map(([k,[w,m]])=>[k,w*(gk?(m??1):1)]);
  let r=Math.random()*L.reduce((s,x)=>s+x[1],0);for(const [k,w] of L){if((r-=w)<0)return k;}
  return L[0][0];
}
function inj54Pn(){
  if(INJ54.pn)return INJ54.pn;let s=0,n=0;
  for(const p of state.players){if(p.retired||!clubs[p.team])continue;s+=injuryProneness(p);if(++n>=3000)break;}
  return INJ54.pn=n?s/n:.85;
}
// preparador físico e condições de treino: 0 (fraco) a 1 (o melhor)
function inj54Q(team,C){
  if(C?.has(team))return C.get(team);
  let q=0;try{if(clubs[team]&&!clubs[team].nt22){const t=owningClub(team);
    const a=Math.max(0,Math.min(1,(stAreaQ(t,'fis')-6)/12)),b=Math.max(0,Math.min(1,(facilOf(t)-1)/4));q=(a+b)/2;}}catch{}
  C?.set(team,q);return q;
}
function inj54Mods(p,day,o={},C){
  let m=Math.max(.45,Math.min(1.8,injuryProneness(p)/inj54Pn()));
  const e=p.fitness??80;if(e<60)m*=1+(60-e)/40;
  const a=p.age??25;if(a>=31)m*=Math.min(1.45,1+.06*(a-30));
  if(returningOn(p,day))m*=2;
  if(!o.nt)m*=1-.2*inj54Q(p.team,C);
  return m;
}
function inj54Haz(p,day,o={},C){return INJ54.base*inj54Mods(p,day,o,C)*((1-INJ54.contact)+INJ54.contact*(o.foul??1));}
function inj54How(foul){const c=INJ54.contact*(foul??1);return Math.random()<c/((1-INJ54.contact)+c)?'c':'n';}
function inj54FoulAvg(){try{return INJ54.fa??=Math.max(1,foulRate(standardPlan));}catch{return 12;}}
// plantel curto: contam os juniores Sub-19 e os jovens das equipas B (2A)
function inj54Alt(p,day){
  let ro=[];try{ro=squad(p.team);}catch{}
  try{if(clubs[p.team]&&!clubs[p.team].nt22){const m=owningClub(p.team);if(m===p.team){
    ro=ro.concat(state.players.filter(q=>q.u19&&q.team===m&&!q.b86&&!q.retired));try{ro=ro.concat(b86Pool(m));}catch{}}}}catch{}
  const gk=p.role==='GR',ids=new Set();
  for(const q of ro)if(q&&q.id!==p.id&&(q.role==='GR')===gk&&!playerUnavailable(q,day))ids.add(q.id);
  return ids.size;
}
registerInjury=function(p,day,kind,src){
  if(!p||p.team===freeAgent||injuredOn(p,day)||p.injury?.from>day)return null;
  if(inj54Alt(p,day)<(p.role==='GR'?1:4))return null;
  if(!kind||!injuryTypes[kind])kind=inj54Kind(p,Math.random()<.15?'c':'n');
  const q=src?.w==='selecao'?0:inj54Q(p.team);
  const days=Math.max(1,Math.round(pick(...injuryTypes[kind].days)*(1-.1*q)));
  p.injury={kind,from:day,until:day+days*calendarDay,games:0};
  if(src)p.injury.src=src;
  delete p.returnLimit;
  return {kind,days};
};
// jogos simulados: cada jogador pelos minutos que jogou (1A)
function inj54Sim(m,day,against,label,vs){
  const foul=Math.max(.6,Math.min(1.8,(against??inj54FoulAvg())/inj54FoulAvg())),C=new Map();
  for(const id in m){
    const p=state.players[id];if(!p)continue;
    const h=inj54Haz(p,day,{foul},C);
    if(Math.random()<1-Math.exp(-h*m[id]))registerInjury(p,day,inj54Kind(p,inj54How(foul)),{w:'jogo',vs,lab:label});
  }
}
// jogo ao vivo: a mesma regra, minuto a minuto, com a jogada no relato
liveInjury=function(live,team){
  const own=team===state.team,five=own?live.five:live.opponent;
  const active=activeFive(live,team),extra=own?extraSkater(live):null;
  const cands=(extra?[...active.slice(1),extra.id]:active).map(id=>state.players[id]).filter(Boolean);
  if(!cands.length)return;
  const day=fixtureDay(live),ot=team===live.home?live.away:live.home;
  const fo=live.events.filter(e=>e.type==='foul'&&e.team===ot).length,mn=Math.max(10,live.minute??10);
  const foul=Math.max(.6,Math.min(1.8,(fo/mn)/(inj54FoulAvg()/matchLength)));
  const nt=!!live.nt22,H=cands.map(p=>inj54Haz(p,day,{foul,nt})),tot=H.reduce((a,b)=>a+b,0);
  if(Math.random()>=1-Math.exp(-tot))return;
  let r=Math.random()*tot,i=0;while(i<H.length-1&&(r-=H[i])>=0)i++;
  const p=cands[i];
  const replacement=p.id===extra?.id?null:liveBenchReplacement(live,team,five,p);
  if(!replacement&&p.id!==extra?.id)return;
  const how=inj54How(foul);
  const src=nt?{w:'selecao',c:club(team),vs:club(ot),lab:live.label??'',min:Math.ceil(live.minute??0)}:{w:'jogo',vs:ot,lab:live.label??'',min:Math.ceil(live.minute??0)};
  const injury=registerInjury(p,day,inj54Kind(p,how),src);
  if(!injury)return;
  let by=null;if(how==='c'){try{const o=activeFive(live,ot).slice(1).map(id=>state.players[id]).filter(Boolean);if(o.length)by=o[Math.floor(Math.random()*o.length)].name;}catch{}}
  live.events.push({type:'injury',minute:live.minute,team,name:p.name,...injury,how,...(by?{by}:{})});
  if(replacement)substituteLive(live,five,five.indexOf(p.id),replacement);
  else manageEmptyNet(live);
};
// treino: todos os clubes, todos os dias menos domingo e julho (pela intensidade do plano)
function inj54Train(day){
  const d=new Date(day);if(d.getUTCMonth()===6||d.getUTCDay()===0)return;
  if(INJ54.tl==null){try{INJ54.tl=Math.max(1,tpLoad(TP_AI.F));}catch{INJ54.tl=4;}}
  const C=new Map();
  for(const p of state.players){
    if(p.retired||p.team<0||!clubs[p.team]||clubs[p.team].nt22||injuredOn(p,day))continue;
    let I=1;if(p.team===state.team){try{I=Math.max(.3,Math.min(1.8,Object.values(tpIntensities(p)).reduce((s,x)=>s+x,0)/INJ54.tl));}catch{}}
    if(Math.random()<INJ54.train*I*inj54Mods(p,day,{},C))registerInjury(p,day,inj54Kind(p,Math.random()<.15?'c':'n'),{w:'treino'});
  }
}
tpDay=(prev=>function(day){const r=prev(day);try{if(state)inj54Train(day);}catch(e){console.error(e);}return r;})(tpDay);
// seleções: lesionados ficam de fora; quem joga pode lesionar-se
nt92Play=(prev=>function(E,f){
  const keep={},day=f.d;
  for(const c of [f.h,f.a]){const ro=E.ro?.[c];if(!Array.isArray(ro))continue;keep[c]=ro;
    E.ro[c]=ro.filter(x=>{const p=Number.isInteger(x.id)?state.players[x.id]:null;return !p||!injuredOn(p,day);});}
  let r;
  try{r=prev(E,f);}finally{for(const c in keep)E.ro[c]=keep[c];}
  try{inj54Nt(E,f);}catch(e){console.error(e);}
  return r;
})(nt92Play);
function inj54Nt(E,f){
  if(f.A==null)return;
  const mins=f.et?60:matchLength;
  for(const [c,opp] of [[f.h,f.a],[f.a,f.h]]){
    if(c===NT92_MHC)continue;
    const ro=(E.ro?.[c]??[]).filter(x=>{const p=Number.isInteger(x.id)?state.players[x.id]:null;return p&&!injuredOn(p,f.d);});
    const gks=ro.filter(x=>x.role==='GR'),fp=ro.filter(x=>x.role!=='GR').sort((a,b)=>b.rating-a.rating);
    const gk=gks[f.ph==='g'&&f.r===2&&gks[1]?1:0],out=fp.length>8?(f.ph==='g'?8-(f.r%3):8):-1,on=fp.filter((_,i)=>i!==out).slice(0,8);
    let lab='';try{lab=nt92Lab(E);}catch{}
    for(const [x,mn] of [[gk,mins],...on.map(x=>[x,mins*4/Math.max(4,on.length)])]){
      const p=x?state.players[x.id]:null;if(!p)continue;
      if(Math.random()<1-Math.exp(-inj54Haz(p,f.d,{nt:1})*mn))registerInjury(p,f.d,inj54Kind(p,inj54How(1)),{w:'selecao',c,vs:opp,lab,pf:E.pf?1:0});
    }
  }
}
// Sub-19
u35Play=(prev=>function(f,ko){
  let H=null,A=null;try{H=u35Str(f.h,f.d);A=u35Str(f.a,f.d);}catch{}
  const r=prev(f,ko);
  try{if(H&&A&&f.A!=null)for(const [T,vs] of [[H,f.a],[A,f.h]])for(const [p,mn] of [[T.gk,matchLength],...T.fl.map(q=>[q,matchLength*4/Math.max(4,T.fl.length)])]){
    if(!p)continue;if(Math.random()<1-Math.exp(-inj54Haz(p,f.d)*mn))registerInjury(p,f.d,inj54Kind(p,inj54How(1)),{w:'sub19',vs});}}catch(e){console.error(e);}
  return r;
})(u35Play);
// notícias do departamento médico
function inj54Dur(d){const w=Math.round(d/7),m=Math.round(d/30);return d<=10?d+' dias':d<60?'cerca de '+w+' semana'+(w>1?'s':''):'cerca de '+m+' meses';}
function inj54NewsOk(p,inj){
  if(!clubs[p.team]||clubs[p.team].nt22||p.u19)return false;
  if(inj&&(inj.until-inj.from)/calendarDay<8)return false;
  if(p.rating>=84)return true;
  const me=clubs[state.team];
  return p.rating>=76&&me&&clubs[p.team].country===me.country&&!parentOf.has(p.team);
}
function inj54News(p,inj,ours){
  const T=injuryTypes[inj.kind]?.label??'Lesão',t=T.charAt(0).toLowerCase()+T.slice(1),d=Math.max(1,Math.round((inj.until-inj.from)/calendarDay)),s=inj.src??{};
  const back='Regresso previsto a '+calendarFormat.format(inj.until)+'.';
  if(!ours)return {kind:'injury',mine:false,team:p.team,pid:p.id,text:'Baixa n'+(()=>{try{return jrO(p.team);}catch{return 'o '+club(p.team);}})()+': '+p.name+' está lesionado ('+t+', '+inj54Dur(d)+'). '+back};
  const vsC=v=>{try{return clubs[v]?' com '+jrO(v):'';}catch{return '';}};
  let subj=p.name+' fora '+inj54Dur(d),where='';
  if(s.w==='selecao'){let de='';try{de=nt91De(s.c);}catch{de='da seleção';}
    subj=p.name+' lesionou-se ao serviço '+de;where=(s.min?' aos '+s.min+'′':'')+' do jogo'+(s.lab?' do '+s.lab:'')+(s.vs?' com '+(typeof cf50CO==='function'?cf50CO(s.vs):s.vs):'')+'. A federação já informou o clube';}
  else if(s.w==='treino')where=' no treino'+(s.heavy?'. O treino está muito pesado':'');
  else if(s.w==='sub19')where=' num jogo dos Sub-19'+vsC(s.vs);
  else if(s.w==='jogo')where=(s.min?' aos '+s.min+'′':'')+' do jogo'+vsC(s.vs);
  return {kind:'injury',mine:true,team:p.team,pid:p.id,subj,text:'O exame confirmou: '+t+(where?', sofrida'+where:'')+'. Deve parar '+inj54Dur(d)+'. '+back};
}
// relato ao vivo com a jogada (o relato e a faixa usavam o playByPlay, que não tinha lesões)
function inj54Say(e){
  const T=injuryTypes[e.kind]?.label??'Lesão',t=T.charAt(0).toLowerCase()+T.slice(1),nm='<strong>'+reportName(e.name)+'</strong>',z=INJ54_Z[e.kind],d=Number.isInteger(e.days)?' ('+inj54Dur(e.days)+')':'';
  const by=e.by?esc(e.by):'';
  if(e.kind==='handBall')return nm+' leva com uma bolada na mão'+(by?' num remate de '+by:'')+' e tem de sair: '+t+d+'.';
  if(e.kind==='cut')return nm+' é atingido pelo stick'+(by?' de '+by:'')+' e sai para levar pontos'+d+'.';
  if(e.kind==='nose')return nm+' leva uma pancada na cara'+(by?' num choque com '+by:'')+'. Sai lesionado: '+t+d+'.';
  if(e.kind==='concussion')return nm+' fica no chão depois de um choque de cabeça'+(by?' com '+by:'')+'. Sai lesionado: '+t+d+'.';
  if(e.how==='c')return nm+(by?' fica caído depois da carga de '+by:' fica caído depois de um choque')+'. Sai lesionado: '+t+d+'.';
  if(e.how==='n')return nm+(z?' agarra-se '+z:' sente uma dor')+' e pede para sair: '+t+d+'.';
  return nm+' sai lesionado: '+t+d+'.';
}
playByPlay=(prev=>function(e,index){
  if(e?.type==='injury'){try{return inj54Say(e);}catch(err){console.error(err);}}
  return prev(e,index);
})(playByPlay);
matchEvents=(prev=>function(game,events,withGoalHeading){
  const h=prev.apply(this,arguments);
  try{const L=(events??game?.events??[]).filter(e=>e?.type==='injury'&&e.how),used=new Set();if(!L.length)return h;
    return h.replace(/<strong>([^<]*)<\/strong> · [^<]*? · \d+ dias de paragem/g,(m,nm)=>{
      const e=L.find(x=>!used.has(x)&&reportName(x.name)===nm);if(!e)return m;used.add(e);return inj54Say(e);});}catch(err){console.error(err);}
  return h;
})(matchEvents);
// «Lesões» na folha do jogo (clube e seleção)
function inj54Line(evs){
  const L=(evs??[]).filter(e=>e&&e.type==='injury');if(!L.length)return '';
  return '<p class="fm inj54">'+medicalCross()+' Lesões: '+L.map(e=>{const T=injuryTypes[e.kind]?.label??'lesão';return '<b>'+esc(e.name)+'</b> ('+Math.max(1,Math.ceil(e.minute??0))+'′, '+esc(T.charAt(0).toLowerCase()+T.slice(1))+', '+inj54Dur(e.days)+')';}).join(' · ')+'</p>';
}
d51Folha=(prev=>function(g){const h=prev(g);try{const x=inj54Line(g?.events);if(x)return h.replace(/(<p class="fm">[\s\S]*?<\/p>)/,'$1'+x);}catch(e){console.error(e);}return h;})(d51Folha);
nt51Snap=(prev=>function(live){const P=prev(live);try{if(P)P.inj=(live.events??[]).filter(e=>e.type==='injury').map(e=>({...e}));}catch{}return P;})(nt51Snap);
nt51Folha=(prev=>function(P){const h=prev(P);try{const x=inj54Line(P?.inj);if(x)return h.replace(/(<p class="fm">[\s\S]*?<\/p>)/,'$1'+x);}catch(e){console.error(e);}return h;})(nt51Folha);
"""

CSS = r"""
/* ===== V6.54 · lesões ===== */
#app .folha .fm.inj54{color:#ffb3b3;margin-top:-4px}
#app .folha .fm.inj54 b{color:#fff}
"""

once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", "js")
once("</style>\n</head>", CSS + "</style>\n</head>", "css")
open(OUT, "w", encoding="utf-8").write(html)
print("ok", len(html))
