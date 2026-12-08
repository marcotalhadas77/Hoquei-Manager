"""V6.17 · Desempate por confronto direto (prévia aprovada `versoes/previa_desempate.html`, «Aprovo, A e A»).
Equipas com os mesmos pontos passam a ser ordenadas pelas regras de cada país (folha «Critérios de desempate» do
Excel Mestre): Portugal (FPP 7.4–7.6), Espanha (RFEP HP-31), Brasil (CBHP art. 13), Argentina (CAP 12.V); os outros
países, França, Europa/América/Mundial e seleções pelo art. 33.º da World Skate. Último recurso = sorteio fixo.
Pergunta 1 = A: o confronto direto só conta quando as empatadas já jogaram entre si todos os jogos marcados (até lá
fica como antes: diferença de golos e golos marcados). Pergunta 2 = A: etiqueta «CD» junto ao nome de quem fica à
frente pelo confronto direto, com a explicação ao passar o rato.
Aplica-se em `competitionTable` (ligas, grupos das taças, Colômbia, Brasil, Chile/Argentina por torneio, Liga dos
Campeões…), `de62Table` (sem empates: 3/2/1/0 também no confronto), `it59MLTable` (mini-ligas, com o calendário
`o.rounds`) e `nt92Tab` (seleções). O apuramento da Copa del Rey (critério próprio da RFEP) não muda."""
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
html = SRC.read_text(encoding="utf-8")


def once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        raise SystemExit(f"[{label}] âncora encontrada {n} vezes")
    html = html.replace(old, new)


once("  if(x.table&&!x.noTie)add('Critérios de desempate',['1. Pontos','2. Diferença de golos','3. Golos marcados']);",
     "  if(x.table&&!x.noTie)add('Critérios de desempate',tb617Lines(tb617PageSet()));", 'fr87')
once("    blk('Critérios de desempate',['1. Pontos','2. Diferença de golos','3. Golos marcados'])+",
     "    blk('Critérios de desempate',tb617Lines('ws'))+", 'nt95')

JS = r"""
// ===== V6.17 · desempate por confronto direto =====
const TB617={ctx:null,memo:new Map(),busy:new Set()};
const TB617_R={
  por:{two:['hP','hD','aD','aQ'],many:['hP','hD','aD','hQ','aQ']},
  esp:{two:['hP','hD','aD','aQ','aF'],many:['hP','hD','aD','aQ','aF']},
  bra:{two:['hP','hD','aD','aQ','aF8'],many:['hP','hD','aD','aQ','aF8']},
  arg:{two:['hP','hD','hQ','aD','aQ'],many:['hP','hD','hQ','aD','aQ']},
  ws:{two:['hP','hD','hQ','aD','aQ'],many:['hP','hD','hQ','aD','aQ']}
};
function tb617Set(c){return c===0?'por':c===1?'esp':c===9?'bra':c===2?'arg':'ws';}
function tb617CountryOf(ids){let c=null;for(const id of ids??[]){const x=clubs[id]?.country;if(x==null)continue;if(c==null)c=x;else if(c!==x)return -1;}return c??-1;}
function tb617Hash(k){let h=((state?.calendarSeed??7)^(state?.year??0))|0;for(const ch of String(k))h=Math.imul(h^ch.charCodeAt(0),16777619);return h>>>0;}
function tb617Norm(games,teams){
  const set=new Set(teams??[]),G=[];
  for(const g of games??[]){if(!set.has(g.home)||!set.has(g.away))continue;
    G.push({h:g.home,a:g.away,x:g.a,y:g.b,ph:g.a>g.b?3:g.a===g.b?1:0,pa:g.b>g.a?3:g.a===g.b?1:0});}
  return G;
}
// jogos marcados da liga (para saber se as empatadas já jogaram todos os jogos entre si)
function tb617Sched(teams,games){
  if(TB617.ctx?.sched)return TB617.ctx.sched;
  const lab=(games??[]).find(g=>g&&g.label!=null)?.label,g=lab!=null?leagues.indexOf(lab):-1;
  if(g<0)return null;
  const key=lab+'|'+state.year+'|'+(teams?.length??0);
  if(TB617.memo.has(key))return TB617.memo.get(key);
  if(TB617.busy.has(key))return null;
  TB617.busy.add(key);let s=null;
  try{s=leagueSchedule(g).flat();}catch(e){s=null;}finally{TB617.busy.delete(key);}
  s=s&&s.length?s:null;TB617.memo.set(key,s);return s;
}
// reordena, dentro da lista já ordenada, cada bloco de equipas com os mesmos pontos
function tb617Apply(rows,G,o){
  for(const r of rows)delete r.cd617;
  if(rows.length<2)return rows;
  const K=r=>String(o.key(r)),pk=(a,b)=>a<b?a+'|'+b:b+'|'+a,meet=new Map();
  for(const g of G){const k=pk(String(g.h),String(g.a));meet.set(k,(meet.get(k)??0)+1);}
  let exp=null;
  if(o.sched){exp=new Map();for(const [h,a] of o.sched){const k=pk(String(h),String(a));exp.set(k,(exp.get(k)??0)+1);}}
  const maxM=Math.max(0,...meet.values()),allJ=rows.every(r=>r.j===rows[0].j);
  const complete=S=>{
    for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
      const k=pk(K(S[i]),K(S[j])),m=meet.get(k)??0;
      if(exp){const e=exp.get(k)??0;if(!e||m<e)return false;}
      else if(!m||m<maxM||!allJ)return false;
    }
    return true;
  };
  const R=TB617_R[o.set]??TB617_R.ws;
  const f8=new Map();
  if(o.set==='bra')for(const g of G){const H=String(g.h),A=String(g.a);f8.set(H,(f8.get(H)??0)+Math.min(8,g.x));f8.set(A,(f8.get(A)??0)+Math.min(8,g.y));}
  const q=(f,a)=>a?f/a:(f?1e9:1);
  const mini=S=>{const ks=new Set(S.map(K)),v=new Map(S.map(r=>[K(r),{p:0,f:0,a:0}])),L=[];
    for(const g of G){const H=String(g.h),A=String(g.a);if(!ks.has(H)||!ks.has(A))continue;
      const a=v.get(H),b=v.get(A);a.p+=g.ph;b.p+=g.pa;a.f+=g.x;a.a+=g.y;b.f+=g.y;b.a+=g.x;L.push(g);}
    return {v,L};};
  const val=(c,r,M)=>{const k=K(r),h=M.v.get(k);
    switch(c){case 'hP':return h.p;case 'hD':return h.f-h.a;case 'hQ':return q(h.f,h.a);
      case 'aD':return o.F(r)-o.A(r);case 'aQ':return q(o.F(r),o.A(r));case 'aF':return o.F(r);case 'aF8':return f8.get(k)??0;}
    return 0;};
  const note=(r,below,M,S)=>{
    try{
      if(S.length===2){const ot=below[0],res=M.L.map(g=>String(g.h)===K(r)?g.x+'-'+g.y:g.y+'-'+g.x);
        r.cd617='À frente '+o.de(o.key(ot))+' pelo confronto direto ('+res.join(' e ')+')';}
      else r.cd617='À frente '+below.map(x=>o.de(o.key(x))).join(', ').replace(/, ([^,]*)$/,' e $1')+' pelos jogos entre as equipas empatadas';
    }catch(e){r.cd617='À frente pelo confronto direto';}
  };
  const resolve=S=>{
    if(S.length<2||!complete(S))return S;   // até jogarem todos os jogos entre si fica como antes
    const M=mini(S),list=S.length===2?R.two:R.many;
    for(const c of list){
      const vals=S.map(r=>[r,val(c,r,M)]),ds=[...new Set(vals.map(x=>x[1]))].sort((a,b)=>b-a);
      if(ds.length<2)continue;
      const parts=ds.map(d=>vals.filter(x=>x[1]===d).map(x=>x[0]));
      if(c[0]==='h')parts.forEach((P,i)=>{if(i<parts.length-1){const below=parts.slice(i+1).flat();for(const r of P)note(r,below,M,S);}});
      return parts.flatMap(P=>resolve(P));
    }
    return [...S].sort((a,b)=>tb617Hash(K(a))-tb617Hash(K(b)));   // sorteio (sempre o mesmo nesta carreira e época)
  };
  let i=0;
  while(i<rows.length){
    let j=i;while(j+1<rows.length&&rows[j+1].p===rows[i].p)j++;
    if(j>i){const S=resolve(rows.slice(i,j+1));for(let k=0;k<S.length;k++)rows[i+k]=S[k];}
    i=j+1;
  }
  return rows;
}
function tb617Club(rows,G,teams,sched){
  return tb617Apply(rows,G,{key:r=>r.id,F:r=>r.f,A:r=>r.a,set:tb617Set(tb617CountryOf(teams)),sched,de:id=>jrDo(Number(id))});
}
competitionTable=(prev=>function(teams,games,tiebreak){
  const rows=prev.apply(this,arguments);
  if(arguments.length>=3&&typeof tiebreak==='function')return rows;   // apuramento da Copa del Rey: critério próprio
  try{tb617Club(rows,tb617Norm(games,teams),teams,tb617Sched(teams,games));}catch(e){console.error(e);}
  return rows;
})(competitionTable);
de62Table=(prev=>function(teams,games){
  const rows=prev(teams,games);
  try{
    const set=new Set(teams),G=[];
    for(const g of games){if(!set.has(g.home)||!set.has(g.away))continue;
      const x=g.a+(g.extraTime?.[0]??0),y=g.b+(g.extraTime?.[1]??0),w=x>y?g.home:y>x?g.away:(g.winner??null);
      let ph=1,pa=1;
      if(w!=null){const ot=!!(g.extraTime||g.penalties||g.penaltyScore),wp=ot?2:3,lp=ot?1:0;ph=w===g.home?wp:lp;pa=w===g.home?lp:wp;}
      G.push({h:g.home,a:g.away,x,y,ph,pa});}
    tb617Apply(rows,G,{key:r=>r.id,F:r=>r.f,A:r=>r.a,set:'ws',sched:tb617Sched(teams,games),de:id=>jrDo(Number(id))});
  }catch(e){console.error(e);}
  return rows;
})(de62Table);
it59MLTable=(prev=>function(o){
  const rows=prev(o);
  try{const s=(o.rounds??[]).flat();tb617Club(rows,tb617Norm(o.games,o.teams),o.teams,s.length?s:null);}catch(e){console.error(e);}
  return rows;
})(it59MLTable);
ch63Table=(prev=>function(g,half){
  const n=ch63N(g),old=TB617.ctx;let s=null;try{s=leagueSchedule(g).slice(half?n:0,half?2*n:n).flat();}catch{}
  TB617.ctx=s&&s.length?{sched:s}:null;try{return prev(g,half);}finally{TB617.ctx=old;}
})(ch63Table);
ar69Table=(prev=>function(g,half){
  const n=ar69N(g),old=TB617.ctx;let s=null;try{s=leagueSchedule(g).slice(half?n:0,half?2*n:n).flat();}catch{}
  TB617.ctx=s&&s.length?{sched:s}:null;try{return prev(g,half);}finally{TB617.ctx=old;}
})(ar69Table);
nt92Tab=(prev=>function(E,gi){
  const rows=prev(E,gi);
  try{
    const G=[],sch=[];
    for(const f of E.fx){if(f.ph!=='g'||f.gi!==gi)continue;sch.push([f.h,f.a]);if(f.A==null)continue;
      G.push({h:f.h,a:f.a,x:f.A,y:f.B,ph:f.A>f.B?3:f.A===f.B?1:0,pa:f.B>f.A?3:f.A===f.B?1:0});}
    tb617Apply(rows,G,{key:r=>r.c,F:r=>r.gf,A:r=>r.ga,set:'ws',sched:sch.length?sch:null,de:c=>nt91De(c)});
  }catch(e){console.error(e);}
  return rows;
})(nt92Tab);
// «Fases e regras»: fica com a arrumação mais baixa (a primeira que cabia podia não ser a melhor depois de a página acabar)
u616Fr=function(c,w,fr){
  const chains=[...fr[0].querySelectorAll('.fr87-chain')].filter(ch=>ch.querySelectorAll('.fr87-ph').length>=3);
  const flow=fr[0].querySelector('.fr87-flow'),rules=fr[1].querySelector('.fr87-rules');
  const set=o=>{
    w.style.gridTemplateColumns=o?o[0]+'px minmax(0,1fr)':'';
    for(const ch of chains)ch.style.gridTemplateColumns=o?'repeat('+o[1]+',minmax(0,1fr))':'';
    if(rules)rules.style.columnCount=o?String(o[2]):'';
    if(flow)flow.style.gap=o?o[3]:'';
  };
  const hw=()=>Math.max(...[...w.children].map(x=>x.offsetHeight));
  set(null);let best=null,bh=hw();
  for(const o of [[480,3,3,'6px'],[520,3,3,'6px'],[440,3,3,'6px'],[480,3,2,'6px'],[520,3,2,'6px'],[640,3,2,'6px']]){
    set(o);const h=hw();if(h<bh-1){bh=h;best=o;}
  }
  set(best);
};
// e volta a escolher depois de a página estar acabada (a largura final só se conhece no fim)
frFit=(prev=>function(...a){
  const r=prev.apply(this,a);
  try{const c=document.querySelector('#app .app-content'),w=c?.querySelector(':scope>.u615-fr');
    if(w&&c.scrollHeight>c.clientHeight&&w.children.length===2)u616Fr(c,w,[...w.children]);}catch(e){console.error(e);}
  return r;
})(frFit);
// etiqueta «CD» junto ao nome
function tb617Badge(t){return '<span class="cd617" title="'+esc(t)+'">CD</span>';}
fxTable=(prev=>function(rows,opts){
  const h=prev(rows,opts);
  if(!rows?.some(r=>r&&r.cd617))return h;
  const parts=h.split('<tr class="');
  rows.forEach((r,i)=>{const p=parts[i+1];if(!r?.cd617||p==null)return;
    const a=p.indexOf('class="fx-club"'),b=a<0?-1:p.indexOf('</span></td>',a);
    if(b>0)parts[i+1]=p.slice(0,b)+tb617Badge(r.cd617)+p.slice(b);});
  return parts.join('<tr class="');
})(fxTable);
nt92GroupTable=(prev=>function(E,gi){
  const h=prev(E,gi);
  try{
    const rows=nt92Tab(E,gi);if(!rows.some(r=>r.cd617))return h;
    const parts=h.split('<tr><td class="');
    rows.forEach((r,i)=>{const p=parts[i+1];if(!r.cd617||p==null)return;const b=p.indexOf('</td><td class="c">');
      if(b>0)parts[i+1]=p.slice(0,b)+tb617Badge(r.cd617)+p.slice(b);});
    return parts.join('<tr><td class="');
  }catch(e){return h;}
})(nt92GroupTable);
// «Fases e regras» › Critérios de desempate
function tb617PageSet(){
  try{if(typeof tab!=='undefined'){if(tab==='Ligas')return tb617Set(standingCountry(league));if(tab==='Taças')return tb617Set(nationalCupCountry);}}catch{}
  return 'ws';
}
const TB617_TXT={
  por:{c:'1. Pontos · 2. Pontos entre as empatadas · 3. Diferença de golos entre elas · 4. Diferença geral · 5. Quociente geral · 6. Sorteio',
    x:'Três ou mais: mini-liga entre elas (pontos, diferença), diferença geral, quociente na mini-liga, quociente geral.',s:'FPP, 7.4 a 7.6.'},
  esp:{c:'1. Pontos · 2. Pontos entre as empatadas · 3. Diferença de golos entre elas · 4. Diferença geral · 5. Quociente geral · 6. Golos marcados · 7. Sorteio',
    x:'Três ou mais: a mesma ordem na mini-liga; se ficarem duas, recomeça pelo confronto entre elas.',s:'RFEP, HP-31.'},
  bra:{c:'1. Pontos · 2. Confronto direto · 3. Saldo no confronto · 4. Saldo geral · 5. Goal average · 6. Golos marcados (máx. 8 por jogo) · 7. Sorteio',s:'CBHP, art. 13.'},
  arg:{c:'1. Pontos · 2. Pontos na mini-liga · 3. Saldo na mini-liga · 4. Quociente na mini-liga · 5. Saldo geral · 6. Quociente geral · 7. Sorteio',s:'CAP, 12.V.'},
  ws:{c:'1. Pontos · 2. Pontos entre as empatadas · 3. Diferença de golos entre elas · 4. Quociente entre elas · 5. Diferença geral · 6. Quociente geral · 7. Sorteio',s:'World Skate, art. 33.º.'}
};
function tb617Lines(set){
  const T=TB617_TXT[set]??TB617_TXT.ws;
  return [T.c,T.x,'O confronto direto só conta depois de as empatadas jogarem todos os jogos entre si. '+T.s].filter(Boolean);
}
"""
CSS = """
#app .cd617{display:inline-block;margin-left:6px;padding:0 5px;border-radius:4px;background:#ffd56e;color:#1a1200;font-size:11px;font-weight:800;line-height:1.5;vertical-align:1px;cursor:help}
"""
once("\n// ===== V3.1 · Menu lateral", JS + "\n// ===== V3.1 · Menu lateral", 'js')
once("</style>\n</head>", CSS + "</style>\n</head>", 'css')
OUT.write_text(html, encoding="utf-8")
print("V6.17 aplicado: desempate por confronto direto com as regras de cada país")
