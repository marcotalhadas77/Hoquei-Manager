"""V6.97 — clube e seleção ligados (pergunta do utilizador «os jogadores que estão nas seleções sofrem cansaço e forma?
há um processo seguido entre os jogos dos clubes e seleções?»; prévia aprovada versoes/previa_selecao_clube_cansaco.html,
«Sim opção A a todas»). Vale para todas as seleções e carreiras.

1A Cansaço jogo a jogo: cada jogo da seleção (simulado ou ao vivo, provas e particulares do estágio) gasta energia pelos
   minutos — titular −20, quem roda −10, guarda-redes −8 (× resistência `staminaFactor`, ×1,25 com prolongamento); entre
   jogos recupera +14 por dia; à chegada (1.º jogo da cadeia) +30 até 95. A energia da seleção fica em `p.e97`
   {c: prova da cadeia (particulares contam para a prova a que se destinam), e, d}. No fim da prova cada um volta ao clube
   com a energia que tem (sai o «todos com 72%» do `nt92End`). O teu clube recebe a mensagem do departamento médico
   (`n.md97`): jogos, energia e estado de cada internacional.
2A Moral: `p.m97` [[motivo, valor, de, até]] entra nos motivos da moral (`moraleFactors`, perde metade da força até ao
   fim): campeão +10 (6 semanas), finalista/3.º +4, estreia +5, eliminado na fase de grupos −5, habitual (5+ jogos)
   deixado de fora em boa forma −4 (4 semanas).
3A Notas: cada jogo dá nota a quem jogou (`f.r97`; simulados pelos golos, resultado, nível e cansaço; ao vivo `plRatings`);
   nota pela seleção à parte `p.n97` {n, s, e: {prova: [jogos, soma]}} no perfil, Seleção › Plantel/Observação e
   Convocados; no fim de cada prova Melhor jogador, Melhor guarda-redes e Melhor marcador (`p.prizes`, notícia `n.aw97`).
4A Selecionador: convocatória com prioridade menor para quem está abaixo de 55% ou a voltar de lesão (`nt91Pool`);
   quem joga e a força da equipa usam a energia (`nt92Pow`/`nt92Credit`: valor − (72 − energia) × 0,4); num jogo da fase
   de grupos decidido (lugar já fechado ou adversário 6+ mais fraco) descansa quem está abaixo de 68% (GR abaixo de 60%).
   Coluna «Energia» e «Nota sel.» na tua seleção e aviso do adjunto no Plantel.
"""
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
html = open(SRC, encoding="utf-8").read()


def once(old, new, label, n=1):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit(f"[{label}] esperado {n}, encontrado {c}")
    html = html.replace(old, new)


JS = r"""
// ===== V6.97 · clube e seleção ligados: cansaço, moral, notas e selecionador =====
const NT97={rec:14,loss:{t:20,r:10,g:8},et:1.25,f:null,plan:null,live:null};
// cadeia = prova (os particulares do estágio contam para a prova a que se destinam)
function nt97Ck(E){return E?.t?E.t.k+E.t.y:(E?E.k+E.y:'');}
function nt97Key(E){return E?.pf&&E.t?'pf'+E.t.y:E.k+E.y;}
function nt97KeyLab(key){
  if(/^pf/.test(key))return 'Particulares '+key.slice(2);
  const k=key.replace(/\d+$/,''),y=key.slice(k.length);return (NT92_C[k]?.s??k)+' '+y;
}
// energia antes de um jogo da seleção
function nt97En(p,ck,day){
  const r=p.e97,f=p.fitness??80;
  let e=r&&r.c===ck?r.e+NT97.rec*Math.max(0,(day-r.d)/NT92_D):Math.max(f,Math.min(95,f+30));
  try{e=Math.min(e,medicalEnergyCap(p,day));}catch{}
  return Math.max(12,Math.min(100,e));
}
// energia a mostrar (na seleção durante a prova, senão a do clube)
function nt97Now(p){
  if(!p)return null;const r=p.e97,day=healthDay();
  if(r&&day-r.d<=40*NT92_D)return nt97En(p,r.c,day);
  return p.fitness??null;
}
function nt97Eff(x,e){return (x.rating??50)-Math.max(0,72-e)*.4;}
function nt97Base(E,c){
  const ro=E.ro?.[c]??[],l=[...ro.filter(x=>x.role==='GR').slice(0,2),...ro.filter(x=>x.role!=='GR').slice(0,8)];
  return l.length?l.reduce((a,x)=>a+x.rating,0)/l.length:40;
}
// lugar no grupo já fechado (ninguém o pode passar nem ser passado)
function nt97Locked(E,f,c){
  if(f.ph!=='g')return false;
  const T=nt92Tab(E,f.gi);if(!T?.length)return false;
  const rem=c2=>E.fx.filter(g=>g.ph==='g'&&g.gi===f.gi&&g.A==null&&(g.h===c2||g.a===c2)).length;
  const me=T.find(r=>r.c===c);if(!me)return false;
  const mx=r=>r.p+3*rem(r.c);
  return T.every(r=>r.c===c||mx(r)<me.p||mx(me)<r.p);
}
// quem joga (a mesma regra do nt92Credit, com a energia) e a força da equipa
function nt97Plan(E,f,c){
  const P=NT97.plan??={};if(P[c])return P[c];
  const ck=nt97Ck(E),ro=E.ro?.[c]??[];
  let lock=false;
  try{if(f.ph==='g'){const opp=f.h===c?f.a:f.h;lock=nt97Locked(E,f,c)||(opp!==NT92_MHC&&nt97Base(E,c)-nt97Base(E,opp)>=6);}}catch(e){console.error(e);}
  const cl=x=>{
    const p=Number.isInteger(x.id)?state.players[x.id]:null,e=p?nt97En(p,ck,f.d):92,eS=nt97Eff(x,e);
    let r=eS;if(lock&&x.role!=='GR'&&e<68)r-=12;
    return {...x,rating:Math.round(r*10)/10,eS,e97:e,r0:x.rating};
  };
  let gks=ro.filter(x=>x.role==='GR').map(cl);
  const fp=ro.filter(x=>x.role!=='GR').map(cl).sort((a,b)=>b.rating-a.rating);
  if(lock&&gks.length>1&&gks[0].e97<60&&gks[1].e97>gks[0].e97)gks=[gks[1],gks[0],...gks.slice(2)];
  const fpS=[...fp].sort((a,b)=>b.eS-a.eS),l=[...gks.slice(0,2),...fpS.slice(0,8)];
  const pow=l.length?l.reduce((a,x)=>a+x.eS,0)/l.length:40;
  const gk=gks[f.ph==='g'&&f.r===2&&gks[1]?1:0];
  const out=fp.length>8?(f.ph==='g'?8-(f.r%3):8):-1,on=fp.filter((_,i)=>i!==out).slice(0,8);
  return P[c]={ord:[...gks,...fp],pow,gk,t:on.slice(0,4),r:on.slice(4),lock};
}
nt92Play=(prev=>function(E,f){
  const o=NT97.f,op=NT97.plan;NT97.f=f;NT97.plan={};
  try{return prev(E,f);}finally{NT97.f=o;NT97.plan=op;}
})(nt92Play);
nt92Pow=(prev=>function(E,c){
  const f=NT97.f;
  if(!f||c===NT92_MHC||!E?.ro?.[c]?.length||(f.h!==c&&f.a!==c))return prev(E,c);
  try{return nt97Plan(E,f,c).pow;}catch(e){console.error(e);return prev(E,c);}
})(nt92Pow);
nt92Credit=(prev=>function(E,f){
  const keep={},plans={},before=new Map();
  if(NT97.f===f)for(const c of [f.h,f.a]){
    if(c===NT92_MHC||!E.ro?.[c]?.length)continue;
    try{const P=nt97Plan(E,f,c);plans[c]=P;keep[c]=E.ro[c];E.ro[c]=P.ord;}catch(e){console.error(e);}
    for(const x of keep[c]??[]){const p=Number.isInteger(x.id)?state.players[x.id]:null;if(p)before.set(p.id,p.nt91?.c??0);}
  }
  let r;
  try{r=prev(E,f);}finally{for(const c in keep)E.ro[c]=keep[c];}
  try{nt97After(E,f,plans,before);}catch(e){console.error(e);}
  return r;
})(nt92Credit);
function nt97Noise(){return (Math.random()+Math.random()-1)*.6;}
function nt97Note(p,key,r){
  const N=p.n97??={n:0,s:0,e:{}};N.n++;N.s=Math.round((N.s+r)*10)/10;
  const e=N.e[key]??=[0,0];e[0]++;e[1]=Math.round((e[1]+r)*10)/10;
  const ks=Object.keys(N.e);if(ks.length>8)delete N.e[ks[0]];
}
function nt97Avg(p,key){const N=p?.n97;if(!N)return null;const v=key?N.e?.[key]:[N.n,N.s];return v&&v[0]?v[1]/v[0]:null;}
function nt97Cell(p,key){const v=nt97Avg(p,key);if(v==null)return '<span class="muted">—</span>';return '<b class="pl-r '+(v>=7.2?'g':v>=6.2?'y':'r')+'">'+v.toFixed(2).replace('.',',')+'</b>';}
function nt97EnCell(p){
  const e=nt97Now(p);if(e==null)return '<span class="muted">—</span>';
  const v=Math.round(e);return '<span class="nt97-e '+(v>=85?'g':v>=70?'y':v>=55?'o':'r')+'">'+v+'%</span>';
}
// moral: motivos ligados à seleção (perdem metade da força até ao fim)
function nt97Mood(p,t,v,days){
  const d0=state.today,L=(p.m97??[]).filter(m=>m[3]>d0&&m[0]!==t);
  L.push([t,v,d0,d0+days*NT92_D]);p.m97=L.slice(-5);
}
moraleFactors=(prev=>function(p,ctx){
  const f=prev(p,ctx);
  try{const t=state.today;for(const m of p?.m97??[]){if(t<m[2]||t>=m[3])continue;const v=Math.round(m[1]*(.5+.5*(m[3]-t)/Math.max(1,m[3]-m[2])));if(v)f.push([m[0],v]);}}catch(e){console.error(e);}
  return f;
})(moraleFactors);
function nt97Do(E){return nt92O(E)==='a'?'da':'do';}
function nt97No(E){return nt92O(E)==='a'?'na':'no';}
// habitual deixado de fora (1.º jogo da seleção na prova)
function nt97Left(E,c,day){
  if(E.pf||c===NT92_MHC)return;
  const M=E.m97??={};if(M[c])return;M[c]=1;
  const cur=new Set((E.ro?.[c]??[]).map(x=>x.id).filter(Number.isInteger));
  let pE=null,pd=-Infinity;
  for(const X of Object.values(nt92S().e)){if(X===E||!X.ch||!X.ro?.[c]?.length)continue;const d=Math.max(...X.fx.map(g=>g.d));if(d<day&&d>pd){pE=X;pd=d;}}
  if(!pE)return;
  const roC=[...cur].map(id=>state.players[id]).filter(Boolean);
  const minR=gr=>{const l=roC.filter(q=>(q.role==='GR')===gr).map(q=>q.rating);return l.length?Math.min(...l):99;};
  for(const x of pE.ro[c]){
    const p=Number.isInteger(x.id)?state.players[x.id]:null;
    if(!p||cur.has(p.id)||p.retired||p.nationality!==c||injuredOn(p,day)||(p.age??30)>35||(p.nt91?.c??0)<5)continue;
    if(p.rating>=minR(p.role==='GR')-2)nt97Mood(p,'Ficou fora da convocatória para '+nt92O(E)+' '+nt92Lab(E),-4,28);
  }
}
// depois de um jogo simulado: cansaço, notas, estreias
function nt97After(E,f,plans,before){
  if(f.A==null)return;
  const ck=nt97Ck(E),key=nt97Key(E),day=f.d;
  f.p97={};f.r97=[];
  for(const [c,P] of Object.entries(plans)){
    const gf=c===f.h?f.A:f.B,ga=c===f.h?f.B:f.A,res=gf>ga?1:gf<ga?-1:f.w?(f.w===c?.5:-.5):0,w=res*.3+Math.max(-.4,Math.min(.4,(gf-ga)*.1));
    const tid=new Set(P.t.map(x=>x.id)),rid=new Set(P.r.map(x=>x.id)),gid=P.gk?.id;
    f.p97[c]={g:gid??null,t:[...tid].filter(i=>i!=null),r:[...rid].filter(i=>i!=null)};
    const goals={};for(const s of f.sc??[])if(s[0]===c&&s[1]!=null)goals[s[1]]=(goals[s[1]]??0)+1;
    const on=[...P.t,...P.r],avg=on.reduce((a,x)=>a+(x.r0??x.rating),0)/Math.max(1,on.length);
    for(const x of P.ord){
      const p=Number.isInteger(x.id)?state.players[x.id]:null;if(!p)continue;
      const isG=gid!=null&&x.id===gid,isT=tid.has(x.id),isR=rid.has(x.id);
      let loss=isG?NT97.loss.g:isT?NT97.loss.t:isR?NT97.loss.r:0;
      if(loss)loss*=staminaFactor(p)*(f.et?NT97.et:1);
      p.e97={c:ck,e:Math.max(12,Math.round((x.e97-loss)*10)/10),d:day};
      if(!isG&&!isT&&!isR)continue;
      let r;
      if(p.role==='GR')r=6.3-.25*(ga-3)+(ga===0?.6:0)+w+(goals[p.id]??0)*.7+nt97Noise()*.8;
      else r=6+(goals[p.id]??0)*.7+w+((x.r0??x.rating)-avg)/20+(x.e97<55?-.2:0)+(isR?-.1:0)+nt97Noise();
      r=Math.round(Math.max(3,Math.min(10,r))*10)/10;
      f.r97.push([p.id,r]);nt97Note(p,key,r);
      if((before.get(p.id)??0)===0&&(p.nt91?.c??0)>=1)nt97Mood(p,'Estreou-se pela seleção '+nt91De(c),5,28);
    }
    nt97Left(E,c,day);
  }
}
// lesões: os minutos de quem jogou mesmo (titulares mais do que quem roda) e a energia da seleção
inj54Nt=(prev=>function(E,f){
  if(!f?.p97)return prev(E,f);
  if(f.A==null)return;
  const mins=f.et?60:matchLength;let lab='';try{lab=nt92Lab(E);}catch{}
  for(const [c,opp] of [[f.h,f.a],[f.a,f.h]]){
    const P=f.p97[c];if(!P||c===NT92_MHC)continue;
    for(const [id,mn] of [[P.g,mins],...P.t.map(i=>[i,mins*.6]),...P.r.map(i=>[i,mins*.4])]){
      const p=id!=null?state.players[id]:null;if(!p||injuredOn(p,f.d))continue;
      const fit=p.fitness;if(p.e97)p.fitness=p.e97.e;
      let hz=0;try{hz=inj54Haz(p,f.d,{nt:1});}finally{p.fitness=fit;}
      if(Math.random()<1-Math.exp(-hz*mn))registerInjury(p,f.d,inj54Kind(p,inj54How(1)),{w:'selecao',c,vs:opp,lab,pf:E.pf?1:0});
    }
  }
})(inj54Nt);
// jogos ao vivo da tua seleção: a energia vem da seleção; depois do jogo fica guardada
createLiveMatch=(prev=>function(fixture){
  try{
    const X=NT22.x;
    if(fixture?.nt22&&X){
      const E=fixture.nt22.k==='pf'?NT24.cur:state.nt92?.e?.[fixture.nt22.k+fixture.nt22.y],ck=E?nt97Ck(E):null;
      if(ck)for(const p of state.players){
        if(p.id>=X.np)break;
        if(p.team!==fixture.home&&p.team!==fixture.away)continue;
        const now=p.fitness;let f0=now;try{const o=JSON.parse(X.snap[p.id]);if(o&&o.fitness!=null)f0=o.fitness;}catch{}
        p.fitness=f0;let e=now;try{e=nt97En(p,ck,fixture.day??state.today);}catch{}
        p.fitness=Math.round(e);
      }
    }
  }catch(e){console.error(e);}
  return prev(fixture);
})(createLiveMatch);
finishLive=(prev=>function(){
  const live=state.match;
  if(!live?.nt22||!NT22.x)return prev();
  let ctx=null;
  try{
    const X=NT22.x,pf=live.nt22.k==='pf',E=pf?(NT24.cur??state.nt24?.e?.[live.nt22.pf]):state.nt92?.e?.[live.nt22.k+live.nt22.y];
    const f=pf?E?.fx?.[0]:E?.fx?.[live.nt22.i];
    if(E&&f){
      let rt=[];try{rt=plRatings(live).filter(x=>x.id<X.np);}catch(e){console.error(e);}
      const apps=new Set((live.appearances??[]).filter(id=>Number.isInteger(id)&&id<X.np));
      const ids=[];for(const c of [f.h,f.a])if(c!==NT92_MHC)for(const x of E.ro?.[c]??[])if(Number.isInteger(x.id)&&state.players[x.id])ids.push([x.id,c]);
      const before=new Map(ids.map(([id])=>[id,state.players[id].nt91?.c??0]));
      ctx={E,f,pf,rt,apps,ids,before};
    }
  }catch(e){console.error(e);}
  // guardado logo a seguir ao jogo (antes do nt92Run, que pode fechar a prova)
  NT97.live=ctx;
  let r;
  try{r=prev();}
  finally{if(NT97.live===ctx){NT97.live=null;try{if(ctx)nt97LiveAfter(ctx);}catch(e){console.error(e);}}}
  return r;
})(finishLive);
nt92Run=(prev=>function(day){
  const c=NT97.live;
  if(c){NT97.live=null;try{nt97LiveAfter(c);}catch(e){console.error(e);}}
  return prev(day);
})(nt92Run);
function nt97LiveAfter({E,f,pf,rt,apps,ids,before}){
  if(f.A==null)return;
  const ck=nt97Ck(E),key=nt97Key(E),day=f.d,mine=new Set(ids.map(([id])=>id));
  f.p97=f.p97??{};f.r97=f.r97??[];
  for(const [id,c] of ids){
    const p=state.players[id];if(!p)continue;
    p.e97={c:ck,e:Math.max(12,p.fitness??70),d:day};
    if(!apps.has(id))continue;
    const P=f.p97[c]??={g:null,t:[],r:[]};if(p.role==='GR'&&P.g==null)P.g=id;else P.t.push(id);
    if((before.get(id)??0)===0&&(p.nt91?.c??0)>=1)nt97Mood(p,'Estreou-se pela seleção '+nt91De(c),5,28);
  }
  for(const x of rt){const p=state.players[x.id];if(!p||!mine.has(x.id))continue;f.r97.push([x.id,x.r]);nt97Note(p,key,x.r);}
  if(!pf)for(const c of [f.h,f.a])if(c!==NT92_MHC)nt97Left(E,c,day);
}
// fim da prova: energia real, moral, prémios e mensagem do departamento médico
nt92End=(prev=>function(E){
  const snap=new Map();
  try{for(const [c,ro] of Object.entries(E.ro??{}))if(c!==NT92_MHC)for(const x of ro){const p=Number.isInteger(x.id)?state.players[x.id]:null;if(p)snap.set(p.id,p.fitness??80);}}catch(e){console.error(e);}
  const r=prev(E);
  try{nt97End(E,snap);}catch(e){console.error(e);}
  return r;
})(nt92End);
function nt97End(E,snap){
  const ck=nt97Ck(E),key=nt97Key(E),end=Math.max(...E.fx.map(f=>f.d)),lab=nt92Lab(E),o=nt92O(E);
  const all=[];
  for(const [c,ro] of Object.entries(E.ro??{})){
    if(c===NT92_MHC)continue;
    for(const x of ro){
      const p=Number.isInteger(x.id)?state.players[x.id]:null;if(!p||p.retired)continue;
      let e;
      if(p.e97?.c===ck)e=nt97En(p,ck,end);
      else{const f=snap.get(p.id)??p.fitness??80;e=Math.max(f,Math.min(95,f+30));try{e=Math.min(e,medicalEnergyCap(p,end));}catch{}}
      p.fitness=Math.round(Math.max(12,Math.min(100,e)));all.push([p,c]);
    }
  }
  for(const p of state.players)if(p.e97?.c===ck)delete p.e97;
  // moral pela classificação
  const ord=E.ord??[],hasQf=E.fx.some(f=>f.ph==='qf'),ko=new Set(E.fx.filter(f=>f.ph===(hasQf?'qf':'sf')).flatMap(f=>[f.h,f.a]));
  for(const [p,c] of all){
    const i=ord.indexOf(c);
    if(i===0)nt97Mood(p,'Campeão '+nt97Do(E)+' '+lab+' com a seleção '+nt91De(c),10,42);
    else if(i===1)nt97Mood(p,'Finalista '+nt97Do(E)+' '+lab+' com a seleção '+nt91De(c),4,28);
    else if(i===2)nt97Mood(p,'3.º lugar '+nt97No(E)+' '+lab+' com a seleção '+nt91De(c),4,28);
    else if(ko.size&&!ko.has(c))nt97Mood(p,'Eliminado na fase de grupos '+nt97Do(E)+' '+lab,-5,28);
  }
  // prémios da prova
  const games=c=>E.fx.filter(f=>f.A!=null&&(f.h===c||f.a===c)).length;
  const ev=p=>p.n97?.e?.[key];
  const ok=([p,c])=>(ev(p)?.[0]??0)>=Math.max(2,Math.ceil(games(c)*.5));
  const av=([p])=>ev(p)[1]/ev(p)[0];
  const pick=gr=>all.filter(x=>(x[0].role==='GR')===gr&&ok(x)).sort((a,b)=>av(b)-av(a)||ev(b[0])[0]-ev(a[0])[0])[0];
  const best=pick(false),bgk=pick(true);
  const sc=new Map();
  for(const f of E.fx)for(const s of f.sc??[]){if(s[0]===NT92_MHC)continue;const k2=s[1]!=null?'i'+s[1]:'n'+s[2];const q=sc.get(k2)??{id:s[1],name:s[2],c:s[0],g:0};q.g++;sc.set(k2,q);}
  const top=[...sc.values()].sort((a,b)=>b.g-a.g||(a.id==null)-(b.id==null))[0];
  const y=state.year;
  if(best)(best[0].prizes??=[]).push({y,t:'Melhor jogador · '+lab});
  if(bgk)(bgk[0].prizes??=[]).push({y,t:'Melhor guarda-redes · '+lab});
  const tp=top?.id!=null?state.players[top.id]:null;
  if(tp)(tp.prizes??=[]).push({y,t:'Melhor marcador · '+lab});
  try{
    const myc=countries[clubs[state.team]?.country],nc=nt21C(),fam=clubs[state.team]&&!unemp()?owningClub(state.team):null;
    const ofMine=p=>p&&fam!=null&&clubs[p.team]&&owningClub(p.team)===fam;
    const mine=[best?.[0],bgk?.[0],tp].some(ofMine)||(nc&&E.teams.includes(nc));
    if(best&&(E.k==='wm'||E.k==='eu'||E.teams.includes(myc)||(nc&&E.teams.includes(nc))||mine)){
      const nm=v=>v.toFixed(1).replace('.',',');
      const txt='A organização '+nt97Do(E)+' '+lab+' escolheu '+best[0].name+' ('+best[1]+', nota média '+nm(av(best))+') como melhor jogador'+
        (bgk?' e '+bgk[0].name+' ('+bgk[1]+', nota '+nm(av(bgk))+') como melhor guarda-redes':'')+'.'+
        (top?' O melhor marcador foi '+top.name+' ('+top.c+'), com '+top.g+' golos.':'');
      pushNews({kind:'nt91',mine:!!mine,team:state.team,pid:best[0].id,subj:best[0].name+' eleito melhor jogador '+nt97Do(E)+' '+lab,text:txt,
        aw97:{lab,b:[best[0].id,Math.round(av(best)*10)/10,best[1]],g:bgk?[bgk[0].id,Math.round(av(bgk)*10)/10,bgk[1]]:null,t:top?[top.id,top.name,top.g,top.c]:null}});
    }
  }catch(e){console.error(e);}
  // o teu clube: os internacionais voltaram
  try{
    if(clubs[state.team]&&!unemp()){
      const fam=owningClub(state.team),day=state.today;
      const played=(p,c)=>E.fx.filter(f=>{const P=f.p97?.[c];return P&&(P.g===p.id||P.t.includes(p.id)||P.r.includes(p.id));}).length;
      const rows=all.filter(([p])=>clubs[p.team]&&owningClub(p.team)===fam).map(([p,c])=>[p.id,c,played(p,c),p.fitness,injuredOn(p,day)?Math.max(1,Math.ceil((p.injury.until-day)/NT92_D)):0]);
      if(rows.length){
        rows.sort((a,b)=>b[2]-a[2]||a[3]-b[3]);
        const tired=rows.filter(r=>!r[4]&&r[3]<65).length,inj=rows.filter(r=>r[4]).length;
        const txt=(rows.length===1?'O único internacional do '+club(state.team)+' voltou ':'Os '+rows.length+' internacionais do '+club(state.team)+' voltaram ')+nt97Do(E)+' '+lab+'. '+
          (tired?(tired===1?'Um chega':'Chegam '+tired)+' muito cansado'+(tired===1?'':'s')+': convém poupá-lo'+(tired===1?'':'s')+' no próximo jogo. ':'Ninguém chega muito cansado. ')+
          (inj?(inj===1?'Um voltou lesionado.':inj+' voltaram lesionados.'):'');
        pushNews({kind:'club',mine:true,team:state.team,subj:'Os internacionais voltaram '+nt97Do(E)+' '+lab,text:txt,md97:{lab,rows}});
      }
    }
  }catch(e){console.error(e);}
}
function nt97Wk(d){return d>=14?Math.round(d/7)+' semanas':d+(d===1?' dia':' dias');}
function nt97MdHtml(n){
  const M=n.md97;if(!M?.rows?.length)return '';
  const rows=M.rows.map(([id,c,g,e,inj])=>{
    const p=state.players[id];if(!p)return '';
    const st=inj?'<span class="tag no">Lesionado · '+nt97Wk(inj)+'</span>':e<65?'<span class="tag warn">Poupar no próximo jogo</span>':'<span class="tag ok">Pronto</span>';
    const v=Math.round(e);
    return '<tr><td>'+flagIcon(c)+' '+playerLink(p)+'</td><td>'+esc(roles[p.role]??p.role)+'</td><td class="c">'+g+(g===1?' jogo':' jogos')+'</td><td class="c"><span class="nt97-e '+(v>=85?'g':v>=70?'y':v>=55?'o':'r')+'">'+v+'%</span></td><td>'+st+'</td></tr>';
  }).join('');
  return '<div class="nt97-md"><table class="fx-table"><thead><tr><th>Jogador</th><th>Posição</th><th class="c">Na prova</th><th class="c">Energia</th><th>Estado</th></tr></thead><tbody>'+rows+'</tbody></table>'+
    '<p class="muted">Cada dia de descanso até ao próximo jogo recupera energia, como de costume.</p></div>';
}
function nt97AwHtml(n){
  const A=n.aw97;if(!A)return '';
  const pl=(id,name)=>{const p=id!=null?state.players[id]:null;return p?playerLink(p):esc(name??'—');};
  const ln=(t,c,who,v)=>'<div class="row"><span>'+t+'</span><span>'+(c?flagIcon(c)+' ':'')+who+(v?' · <b>'+v+'</b>':'')+'</span></div>';
  const nm=v=>String(v).replace('.',',');
  return '<div class="nt97-aw">'+ln('Melhor jogador',A.b[2],pl(A.b[0]),'nota '+nm(A.b[1]))+(A.g?ln('Melhor guarda-redes',A.g[2],pl(A.g[0]),'nota '+nm(A.g[1])):'')+
    (A.t?ln('Melhor marcador',A.t[3],pl(A.t[0],A.t[1]),A.t[2]+' golos'):'')+'</div>';
}
ibCard=(prev=>function(n){
  try{if(n?.md97)return nt97MdHtml(n);if(n?.aw97)return nt97AwHtml(n)+prev(n);}catch(e){console.error(e);}
  return prev(n);
})(ibCard);
// convocatória: menos prioridade para quem está muito cansado ou a voltar de lesão
nt91Pool=(prev=>function(c){
  const R=prev(c);
  try{const day=R.day,sc=p=>p.rating-((p.fitness??80)<55?3+(55-(p.fitness??80))*.25:0)-(returningOn(p,day)?3:0);R.real.sort((a,b)=>sc(b)-sc(a)||a.id-b.id);}catch(e){console.error(e);}
  return R;
})(nt91Pool);
// a tua seleção: colunas «Nota sel.» e «Energia» e aviso do adjunto
function nt97Cols(fn){
  return function(...a){
    const mc=mrCell;mrCell=p=>mc(p)+'</td><td>'+nt97Cell(p)+'</td><td>'+nt97EnCell(p);
    let h;try{h=fn.apply(this,a);}finally{mrCell=mc;}
    return String(h).replace('<th>Nota</th>','<th title="Nota média da época no clube">Nota</th><th title="Nota média pela seleção">Nota sel.</th><th title="Energia de cada jogador">Energia</th>')
      .replace(/(Fora do jogo<\/td><td>[\s\S]*?<\/td>)<td>—<\/td>/g,'$1<td>—</td><td>—</td><td>—</td>');
  };
}
function nt97Adv(c){
  try{
    const {st,ro}=nt30Roster(c),day=healthDay();
    // só perto da prova (3 semanas antes) ou durante
    if(!st?.x||(!st.started&&st.x.d0-day>21*NT92_D))return '';
    const L=ro.map(x=>Number.isInteger(x.id)?state.players[x.id]:null).filter(p=>p&&!injuredOn(p,day)).map(p=>[p,nt97Now(p)]).filter(([,e])=>e!=null&&e<65).sort((a,b)=>a[1]-b[1]);
    if(!L.length)return '';
    const [p,e]=L[0];
    return '<p class="nt97-adv"><b>Adjunto:</b> «'+esc(p.name)+' está com '+Math.round(e)+'% de energia. Se jogar todos os jogos, chega ao fim da prova muito cansado: convém poupá-lo num jogo já decidido.»'+
      (L.length>1?' <span class="muted">Há mais '+(L.length-1)+' abaixo de 65%.</span>':'')+'</p>';
  }catch(e){console.error(e);return '';}
}
nt21Call=(prev=>{const g=nt97Cols(prev);return function(c){const h=g(c);const a=nt97Adv(c);if(!a)return h;const i=h.indexOf('<div class="scroll">');return i<0?h:h.slice(0,i)+a+h.slice(i);};})(nt21Call);
nt23Obs=nt97Cols(nt23Obs);
// página da seleção (Convocados): nota pela seleção
nt91Rows=function(list,{short=false}={}){
  if(!list.length)return '<p class="fx-empty">Sem jogadores.</p>';
  return '<div class="scroll"><table class="fx-table nt91-t"><thead><tr><th>Jogador</th><th>Clube</th><th>Pos.</th>'+(short?'':'<th class="c">Idade</th><th class="c">Nível</th>')+'<th class="c">Jogos</th><th class="c">Golos</th>'+(short?'':'<th class="c" title="Nota média pela seleção">Nota sel.</th>')+'</tr></thead><tbody>'+
    list.map(x=>{const p=Number.isInteger(x.id)?state.players[x.id]:null;const r=p?.nt91;
      return '<tr><td>'+nt91Pl(x)+'</td><td>'+(p?nt91Club(p):'<span class="muted">—</span>')+'</td><td>'+(roles[x.role]??'')+'</td>'+
        (short?'':'<td class="c">'+(p?.age??'—')+'</td><td class="c">'+(p?starText(p.rating):'—')+'</td>')+'<td class="c">'+(r?.c??0)+'</td><td class="c">'+(r?.g??0)+'</td>'+
        (short?'':'<td class="c">'+nt97Cell(p)+'</td>')+'</tr>';}).join('')+'</tbody></table></div>';
};
// perfil: nota pela seleção
nt91Prof=(prev=>function(p){const h=prev(p);const v=nt97Avg(p);return h&&v!=null?h+' · nota média '+v.toFixed(1).replace('.',','):h;})(nt91Prof);
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'JS')

CSS = r"""
/* V6.97 · energia e nota pela seleção */
.nt97-e{display:inline-block;min-width:40px;text-align:center;border-radius:5px;padding:1px 5px;font-weight:800;font-size:.8rem}
.nt97-e.g{background:#1f6f43;color:#d8ffe8}.nt97-e.y{background:#55701c;color:#f1ffd8}.nt97-e.o{background:#8a6a00;color:#fff3c4}.nt97-e.r{background:#9a4a12;color:#ffe6d2}
.nt97-adv{margin:6px 0 8px;background:#2a2410;border:1px solid #ffd56e55;border-radius:8px;padding:7px 10px}
.nt97-adv b{color:#ffd56e}
.nt97-md{margin-top:10px}.nt97-md .tag{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.72rem;font-weight:800;white-space:nowrap}
.nt97-md .tag.ok{background:#1f6f43;color:#d8ffe8}.nt97-md .tag.warn{background:#8a6a00;color:#fff3c4}.nt97-md .tag.no{background:#8e1d1d;color:#ffe0e0}
.nt97-aw{margin:10px 0;background:#ffffff08;border:1px solid #ffffff14;border-radius:10px;padding:4px 12px}
.nt97-aw .row{display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-bottom:1px solid #ffffff0d}.nt97-aw .row:last-child{border:0}
.nt97-aw .row b{color:#ffd56e}
"""
once("</style>\n</head>", CSS + "</style>\n</head>", 'CSS')

open(OUT, "w", encoding="utf-8").write(html)
print("ok")
